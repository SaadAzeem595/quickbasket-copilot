from collections.abc import AsyncIterator, Iterable
from contextlib import asynccontextmanager
from functools import partial
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field

from copilot.auth import Authenticator, Credentials, CustomerAccount
from copilot.chat import ChatAgent, ChatGuard, ChatLimits
from copilot.customer_agent import customer_reply
from copilot.ownership import CustomerOrders
from copilot.store import Store
from copilot.tickets import TicketService
from copilot.refunds import RefundService
from copilot.sessions import Clock, Limited, Limits, LoginGuard, Sessions, utc_now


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
               ticket_store: Store | None = None, ticket_limit: int = 20) -> FastAPI:
    accounts = tuple(accounts)
    links = tuple(ownership)
    orders = CustomerOrders(order_store or Store(), accounts, links) if links else None
    sessions = Sessions(lifetime, clock)
    tickets = TicketService(ticket_store, sessions, orders=orders, limit=ticket_limit) if ticket_store else None
    refunds = (RefundService(order_store, sessions, orders, clock=clock)
               if orders and order_store and order_store._sqlite is not None else None)
    agent = chat_agent or partial(customer_reply, timeout=chat_limits.timeout, orders=orders,
                                  tickets=tickets, refunds=refunds)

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

    return app
