import asyncio
import logging
import os

import resend
from dotenv import load_dotenv
from resend.exceptions import ResendError

load_dotenv()

logger = logging.getLogger(__name__)

RESEND_API_KEY = os.getenv("RESEND_API_KEY")
RESEND_FROM = os.getenv("RESEND_FROM", "noreply@shinazaki.tech")
APP_URL = os.getenv("APP_URL", "http://localhost:8000").rstrip("/")

if RESEND_API_KEY:
    resend.api_key = RESEND_API_KEY


async def send_verification_email(to_email: str, token: str) -> None:
    if not resend.api_key:
        logger.error("RESEND_API_KEY is not configured")
        raise RuntimeError("RESEND_API_KEY is not configured")

    verify_url = f"{APP_URL}/auth/register/verify?token={token}"
    params: resend.Emails.SendParams = {
        "from": RESEND_FROM,
        "to": [to_email],
        "subject": "Подтверждение регистрации",
        "text": (
            "Для завершения регистрации перейдите по ссылке (действует 30 минут):\n"
            f"{verify_url}"
        ),
        "html": (
            "<p>Для завершения регистрации перейдите по ссылке (действует 30 минут):</p>"
            f'<p><a href="{verify_url}">Подтвердить почту</a></p>'
        ),
    }

    delays = (1, 2)
    for attempt in range(len(delays) + 1):
        try:
            await asyncio.to_thread(resend.Emails.send, params)
            return
        except ResendError as exc:
            code = getattr(exc, "code", None)
            if isinstance(code, int) and 400 <= code < 500:
                logger.error("Resend rejected email to %s (%s): %s", to_email, code, exc)
                raise
            logger.warning(
                "Resend error sending to %s (attempt %s): %s",
                to_email,
                attempt + 1,
                exc,
            )
            if attempt == len(delays):
                raise
        except Exception as exc:
            logger.warning(
                "Failed to send verification email to %s (attempt %s): %s",
                to_email,
                attempt + 1,
                exc,
            )
            if attempt == len(delays):
                raise

        await asyncio.sleep(delays[attempt])
