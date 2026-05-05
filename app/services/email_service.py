import os
from email.message import EmailMessage

import aiosmtplib
from dotenv import load_dotenv

load_dotenv()

SMTP_EMAIL = os.getenv("SMTP_EMAIL")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_FROM = os.getenv("SMTP_FROM", SMTP_EMAIL)
SMTP_USE_TLS = os.getenv("SMTP_USE_TLS", "false").lower() == "true"
SMTP_STARTTLS = os.getenv("SMTP_STARTTLS", "true").lower() == "true"


async def send_email(to_email: str, body: str) -> dict:
    if not SMTP_EMAIL or not SMTP_PASSWORD or not SMTP_FROM:
        raise RuntimeError("SMTP no configurado")

    msg = EmailMessage()
    msg["From"] = SMTP_FROM
    msg["To"] = to_email
    msg["Subject"] = "Codigo de inicio de sesion"
    msg.set_content(body)

    await aiosmtplib.send(
        msg,
        hostname=SMTP_HOST,
        port=SMTP_PORT,
        username=SMTP_EMAIL,
        password=SMTP_PASSWORD,
        use_tls=SMTP_USE_TLS,
        start_tls=SMTP_STARTTLS,
    )

    return {"status": "success", "message": f"Correo enviado a {to_email}"}
