import html
import os
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Cookie, Form, Response
from fastapi.responses import HTMLResponse

from dependencies.auth import CurrentUserDep
from schemas.user import (
    ChangePasswordScheme,
    ResendVerificationScheme,
    UserAddScheme,
    UserLoginScheme,
)
from services.auth import AuthServiceDep
from utils.jwt import ACCESS_EXPIRE_SECONDS, REFRESH_EXPIRE_SECONDS

COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"
FRONTEND_URL = os.getenv("FRONTEND_URL", "https://shinazaki.tech").rstrip("/")


def _render_verify_page(title: str, body_html: str) -> str:
    return f"""<!doctype html>
<html lang="ru">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="color-scheme" content="light" />
  <title>{html.escape(title)} — Подслушано РАФ</title>
  <style>
    body {{
      margin: 0;
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 16px;
      background: #f4f7f7;
      font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
      color: #08060d;
      box-sizing: border-box;
    }}
    .card {{
      width: 100%;
      max-width: 420px;
      background: #ffffff;
      border-radius: 20px;
      padding: 32px 28px;
      text-align: center;
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.08);
    }}
    h1 {{
      margin: 0 0 12px;
      font-size: 24px;
      color: #3aa7a3;
    }}
    p {{
      margin: 0 0 24px;
      font-size: 16px;
      line-height: 1.5;
      color: #5a5364;
    }}
    .btn {{
      display: inline-block;
      padding: 12px 28px;
      border: none;
      border-radius: 999px;
      background: #3aa7a3;
      color: #ffffff;
      font-size: 16px;
      font-weight: 700;
      text-decoration: none;
      cursor: pointer;
    }}
    .btn:hover {{
      background: #2f8f8b;
    }}
  </style>
</head>
<body>
  <div class="card">
    {body_html}
  </div>
</body>
</html>"""

router = APIRouter(
    prefix="/auth",
    tags=["Auth"],
)


def _set_auth_cookies(response: Response, access_token: str, refresh_token: str) -> None:
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
        max_age=ACCESS_EXPIRE_SECONDS,
        path="/",
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
        max_age=REFRESH_EXPIRE_SECONDS,
        path="/auth",
    )


def _clear_auth_cookies(response: Response) -> None:
    response.delete_cookie(key="access_token", path="/")
    response.delete_cookie(key="refresh_token", path="/auth")


@router.post("/register", summary="Registration")
async def registration(data: UserAddScheme, service: AuthServiceDep, background: BackgroundTasks):
    return await service.register(data, background)


@router.get("/register/verify", response_class=HTMLResponse, summary="Email verification confirmation page")
async def verify_email_page(token: str, service: AuthServiceDep):
    await service.validate_verification_token(token)
    escaped_token = html.escape(token, quote=True)
    content = _render_verify_page(
        "Подтверждение почты",
        f"""
        <h1>Подтверждение почты</h1>
        <p>Нажмите кнопку ниже, чтобы завершить регистрацию аккаунта.</p>
        <form method="post" action="/auth/register/verify">
          <input type="hidden" name="token" value="{escaped_token}" />
          <button type="submit" class="btn">Подтвердить почту</button>
        </form>
        """,
    )
    return HTMLResponse(content=content)


@router.post("/register/verify", response_class=HTMLResponse, summary="Confirm email verification")
async def verify_email_confirm(token: Annotated[str, Form()], service: AuthServiceDep):
    await service.verify_email(token)
    login_url = html.escape(f"{FRONTEND_URL}/login", quote=True)
    content = _render_verify_page(
        "Почта подтверждена",
        f"""
        <h1>Почта подтверждена!</h1>
        <p>Ваш аккаунт активирован. Теперь можно войти на сайт.</p>
        <a href="{login_url}" class="btn">Перейти ко входу</a>
        """,
    )
    return HTMLResponse(content=content)


@router.post("/resend-verification", summary="Resend verification email")
async def resend_verification(
    data: ResendVerificationScheme,
    service: AuthServiceDep,
    background: BackgroundTasks,
):
    return await service.resend_verification(data, background)


@router.post("/login", summary="Login")
async def login(data: UserLoginScheme, response: Response, service: AuthServiceDep):
    access_token, refresh_token = await service.login(data)
    _set_auth_cookies(response, access_token, refresh_token)
    return {"message": "Successfully logged in"}


@router.post("/refresh", summary="Refresh access token")
async def refresh(response: Response,service: AuthServiceDep,refresh_token: Annotated[str | None, Cookie()] = None,):
    new_access_token, new_refresh_token = await service.refresh(refresh_token)
    _set_auth_cookies(response, new_access_token, new_refresh_token)
    return {"message": "Tokens refreshed"}


@router.post("/logout", summary="Logout")
async def logout(response: Response,service: AuthServiceDep,refresh_token: Annotated[str | None, Cookie()] = None,):
    await service.logout(refresh_token)
    _clear_auth_cookies(response)
    return {"message": "Successfully logged out"}


@router.patch("/change-password", summary="Change password")
async def change_password(
    data: ChangePasswordScheme,
    current_user: CurrentUserDep,
    service: AuthServiceDep,
):
    return await service.change_password(current_user, data)
