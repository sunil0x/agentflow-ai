"""Dashboard sign-in: exchanges the API key for a cookie that scripts can't read."""

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, Field

from app.security import access

router = APIRouter(prefix="/session", tags=["dashboard"])


class SignIn(BaseModel):
    key: str = Field(min_length=1, max_length=500)


@router.get("")
def session(request: Request):
    required = bool(access.APP_API_KEY)
    cookie = request.cookies.get(access.SESSION_COOKIE)
    return {
        "required": required,
        "signed_in": not required or access.is_valid_session(cookie),
    }


@router.post("", status_code=204)
def sign_in(body: SignIn, request: Request, response: Response):
    if not access.APP_API_KEY:
        return
    if not access.is_valid_key(body.key.strip()):
        raise HTTPException(401, "That key is not correct")
    response.set_cookie(
        access.SESSION_COOKIE,
        access.create_session(),
        max_age=access.SESSION_SECONDS,
        httponly=True,
        samesite="strict",
        secure=request.url.scheme == "https",
    )


@router.delete("", status_code=204)
def sign_out(response: Response):
    response.delete_cookie(access.SESSION_COOKIE)
