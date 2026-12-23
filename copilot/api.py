from collections.abc import Iterable
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from copilot.auth import Authenticator, Credentials, CustomerAccount
from copilot.sessions import Clock, Limited, Limits, LoginGuard, Sessions, utc_now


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
               limits: Limits = Limits(), clock: Clock = utc_now) -> FastAPI:
    app = FastAPI()
    sessions = Sessions(lifetime, clock)
    app.state.sessions = sessions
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

    return app
