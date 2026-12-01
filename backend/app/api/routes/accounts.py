import os
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from ...services import accounts as service

router = APIRouter(prefix="/api/auth", tags=["customer accounts"])


class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=128)


class Registration(Credentials):
    name: str = Field(min_length=1, max_length=100)
    mobile: str = Field(min_length=8, max_length=25)


def active(request):
    return service.session(request.app.state.repo, request.cookies.get("bt_session", ""))


def response(account, token, status=200):
    result = JSONResponse({"user": service.public_account(account)}, status_code=status)
    result.set_cookie("bt_session", token, httponly=True, secure=os.getenv("SECURE_COOKIES", "false").lower() == "true", samesite="strict", max_age=service.SESSION_SECONDS, path="/")
    return result


def limit_source(request):
    # In Lambda, source IP comes from API Gateway's trusted request context.
    event = request.scope.get("aws.event", {})
    source = event.get("requestContext", {}).get("http", {}).get("sourceIp")
    if not source:
        source = request.client.host if request.client else "local"
    service.throttle(request.app.state.repo, "source:" + source, limit=100)


@router.post("/register", status_code=201)
def register(payload: Registration, request: Request):
    limit_source(request)
    account, token = service.register(request.app.state.repo, payload.name, payload.email, payload.password, active(request), mobile=payload.mobile)
    return response(account, token, 201)


@router.post("/login")
def login(payload: Credentials, request: Request):
    limit_source(request)
    account, token = service.login(request.app.state.repo, payload.email, payload.password, active(request))
    return response(account, token)


@router.get("/me")
def me(request: Request):
    return {"user": service.public_account(service.current_account(request.app.state.repo, active(request)))}


@router.post("/logout")
def logout(request: Request):
    item = active(request)
    if item:
        request.app.state.repo.delete(item["id"])
    result = JSONResponse({"signed_out": True})
    result.delete_cookie("bt_session", path="/")
    return result
