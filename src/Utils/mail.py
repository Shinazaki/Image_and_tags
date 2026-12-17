import os
from email.message import EmailMessage
import aiosmtplib
from dotenv import load_dotenv

load_dotenv()

SMTP_HOST = os.getenv("SMTP_HOST")
SMTP_PORT = int(os.getenv("SMTP_PORT", "465"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
APP_URL = os.getenv("APP_URL", "http://localhost:8000").rstrip("/")


async def send_verification_email(to_email: str, token: str) -> None:
    verify_url = f"{APP_URL}/auth/register/verify?token={token}"

    message = EmailMessage()
    message["From"] = SMTP_USER
    message["To"] = to_email
    message["Subject"] = "Подтверждение регистрации"
    message.set_content(
        f"Для завершения регистрации перейдите по ссылке (действует 30 минут):\n{verify_url}"
    )

    await aiosmtplib.send(
        message,
        hostname=SMTP_HOST,
        port=SMTP_PORT,
        use_tls=True,
        username=SMTP_USER,
        password=SMTP_PASSWORD,
    )