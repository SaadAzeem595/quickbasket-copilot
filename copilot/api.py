from collections.abc import AsyncIterator, Awaitable, Callable, Iterable
from contextlib import asynccontextmanager
from functools import partial
from typing import Any, Literal
from pathlib import Path as FilePath
from datetime import datetime
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from copilot.help_search import Evidence, configured_search

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Path, Query, Request, Response
from fastapi.routing import APIRoute
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field

from copilot.auth import Authenticator, Credentials, CustomerAccount
from copilot.chat import ChatAgent, ChatGuard, ChatLimits
from copilot.customer_agent import customer_reply
from copilot.ownership import CustomerOrders
from copilot.store import Store
from copilot.tickets import OrderUnavailable, TicketDetails, TicketService, normalized_details
from copilot.refunds import RefundService
from copilot.sessions import Clock, Limited, Limits, LoginGuard, RequestWindow, Sessions, utc_now


class PublicTicket(BaseModel):
    model_config = ConfigDict(strict=True, json_schema_extra={"examples": [{
        "ticket_id": "T-0001", "summary": "Missing apples", "category": "other",
        "order_id": None, "status": "OPEN", "created_at": "2026-12-21T10:00:00Z"
    }]})
    ticket_id: str
    summary: str
    category: str
    order_id: str | None
    status: str
    created_at: datetime | None = Field(strict=False)


class TicketPage(BaseModel):
    tickets: list[PublicTicket]
    limit: int
    offset: int


class TicketError(BaseModel):
    detail: str


class TicketRoute(APIRoute):
    """Keep ticket responses private, including denials and storage errors."""
    def get_route_handler(self) -> Callable[[Request], Awaitable[Response]]:
        handle = super().get_route_handler()

        async def private(request: Request) -> Response:
            try:
                response = await handle(request)
            except HTTPException as exc:
                response = JSONResponse({"detail": exc.detail}, exc.status_code, headers=exc.headers)
            except RequestValidationError:
                response = JSONResponse({"detail": "Invalid request"}, 422)
            except Limited:
                response = JSONResponse({"detail": "Too many attempts"}, 429)
            except PermissionError:
                response = JSONResponse({"detail": "Invalid authorization"}, 401,
                                        headers={"WWW-Authenticate": "Bearer"})
            except Exception:
                response = JSONResponse({"detail": "Ticket service unavailable"}, 500)
            response.headers["Cache-Control"] = "no-store"
            return response

        return private


class PublicCitation(BaseModel):
    model_config = ConfigDict(from_attributes=True, strict=True)
    title: str
    heading: str
    excerpt: str


class ChatResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, strict=True)
    answer: str = Field(pattern=r"\S")
    citations: tuple[PublicCitation, ...] = Field(max_length=3)


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int


def unauthorized(detail: str = "Invalid authorization") -> HTTPException:
    return HTTPException(401, detail, headers={"WWW-Authenticate": "Bearer"})


def bearer_token(request: Request, auth: HTTPAuthorizationCredentials | None = Depends(
    HTTPBearer(auto_error=False)
)) -> str:
    if auth is None or len(request.headers.getlist("authorization")) != 1:
        raise unauthorized()
    return auth.credentials


def current_customer(request: Request, token: str = Depends(bearer_token)) -> str:
    customer = request.app.state.sessions.resolve(token)
    if customer is None:
        raise unauthorized()
    return customer


def create_app(*, accounts: Iterable[CustomerAccount] = (), lifetime: int = 3600,
               limits: Limits = Limits(), clock: Clock = utc_now,
               chat_limits: ChatLimits = ChatLimits(), chat_agent: ChatAgent | None = None,
               order_store: Store | None = None, ownership: Iterable[tuple[str, str]] = (),
               ticket_store: Store | None = None, ticket_limit: int = 20,
               ticket_requests: int = 5, ticket_window: int = 60,
               model_for: Callable[[str], Any] | None = None,
               help_search: Callable[[str], Evidence] | None = None, demo: bool = False) -> FastAPI:
    accounts = tuple(accounts)
    links = tuple(ownership)
    orders = CustomerOrders(order_store or Store(), accounts, links) if links else None
    sessions = Sessions(lifetime, clock)
    creation = RequestWindow(ticket_requests, ticket_window, clock)
    tickets = (TicketService(ticket_store, sessions, orders=orders, limit=ticket_limit, creation=creation)
               if ticket_store else None)
    refunds = (RefundService(order_store, sessions, orders, clock=clock)
               if orders and order_store and order_store._sqlite is not None else None)
    agent = chat_agent or partial(customer_reply, timeout=chat_limits.timeout, orders=orders,
                                  tickets=tickets, refunds=refunds, model_for=model_for,
                                  help_search=help_search or partial(configured_search, timeout=chat_limits.timeout))

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        try:
            yield
        finally:
            app.state.chat_guard.close()

    app = FastAPI(lifespan=lifespan)
    app.state.sessions = sessions
    app.state.chat_guard = ChatGuard(chat_limits, clock)
    guard = LoginGuard(Authenticator(accounts), limits, clock)

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse({"detail": "Invalid request"}, status_code=422)

    @app.exception_handler(Limited)
    async def limited(request: Request, exc: Limited) -> JSONResponse:
        return JSONResponse({"detail": "Too many attempts"}, status_code=429)

    @app.get("/api/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    def check_peer(request: Request) -> None:
        guard.check_peer(request.client.host if request.client else "unknown")

    @app.post("/api/login", dependencies=[Depends(check_peer)])
    def login(credentials: Credentials, response: Response) -> TokenResponse:
        customer = guard.authenticate(credentials)
        if customer is None:
            raise unauthorized("Invalid credentials")
        response.headers["Cache-Control"] = "no-store"
        return TokenResponse(access_token=sessions.issue(customer), expires_in=lifetime)

    @app.post("/api/logout", status_code=204)
    def logout(token: str = Depends(bearer_token)) -> Response:
        if not sessions.revoke(token):
            raise unauthorized()
        return Response(status_code=204)

    class ChatRequest(BaseModel):
        model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)
        message: str = Field(pattern=r"\S", max_length=chat_limits.message_length)

    @app.post("/api/chat", responses={
        401: {"description": "Invalid session"}, 429: {"description": "Chat limit exceeded"},
        503: {"description": "Chat unavailable"}, 500: {"description": "Chat failed"},
    })
    async def chat(body: ChatRequest, customer: str = Depends(current_customer),
                   token: str = Depends(bearer_token)) -> ChatResponse:
        try:
            result = await app.state.chat_guard.run(customer, partial(agent, sessions, token, body.message))
            if sessions.resolve(token) != customer:
                raise PermissionError
            return ChatResponse.model_validate(result)
        except Limited:
            raise
        except PermissionError:
            raise unauthorized() from None
        except (TimeoutError, ConnectionError):
            raise HTTPException(503, "Chat unavailable") from None
        except Exception:
            raise HTTPException(500, "Chat failed") from None

    routes = APIRouter(prefix="/api/tickets", tags=["Tickets"], route_class=TicketRoute,
                       responses={code: {"model": TicketError} for code in (401, 422, 500)})

    def ticket_service(customer: str = Depends(current_customer)) -> TicketService:
        if tickets is None:
            raise HTTPException(500, "Ticket service unavailable")
        return tickets

    @routes.post("", status_code=201, response_model=PublicTicket, responses={
        200: {"model": PublicTicket, "description": "Existing active issue"},
        404: {"model": TicketError, "description": "Order unavailable"},
        429: {"model": TicketError, "description": "Creation limit reached"},
    })
    def create_ticket(details: TicketDetails, response: Response,
                      service: TicketService = Depends(ticket_service),
                      token: str = Depends(bearer_token)) -> dict:
        """Submit a confirmed support request. Repeated active issues reuse the existing ticket."""
        try:
            confirmed = normalized_details(details.summary, details.category, details.order_id)
        except ValueError:
            raise HTTPException(422, "Invalid request") from None
        try:
            row, created = service.create_confirmed(token, confirmed)
        except OrderUnavailable:
            raise HTTPException(404, "Order unavailable") from None
        response.status_code = 201 if created else 200
        return row

    @routes.get("")
    def list_tickets(limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0),
                     service: TicketService = Depends(ticket_service),
                     token: str = Depends(bearer_token)) -> TicketPage:
        """List visible tickets newest first."""
        return TicketPage(tickets=service.list_tickets(token, limit=limit, offset=offset),
                          limit=limit, offset=offset)

    @routes.get("/{ticket_id}", response_model=PublicTicket, responses={404: {"model": TicketError}})
    def get_ticket(ticket_id: str = Path(pattern=r"^T-[0-9]{4,}$", examples=["T-0001"]),
                   service: TicketService = Depends(ticket_service),
                   token: str = Depends(bearer_token)) -> dict:
        """Read a ticket belonging to the authenticated customer."""
        row = service.get_ticket(token, ticket_id)
        if row is None:
            raise HTTPException(404, "Ticket unavailable")
        return row

    app.include_router(routes)
    dist = FilePath(__file__).resolve().parents[1] / "frontend" / "dist"
    if (dist / "index.html").is_file():
        app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")

        html = (dist / "index.html").read_text(encoding="utf-8-sig")
        if demo:
            html = html.replace("<html ", '<html data-demo="true" ', 1)

        @app.get("/", include_in_schema=False)
        def home() -> HTMLResponse:
            return HTMLResponse(html, headers={
                "Cache-Control": "no-store",
                "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
                "Referrer-Policy": "no-referrer",
            })
    return app
