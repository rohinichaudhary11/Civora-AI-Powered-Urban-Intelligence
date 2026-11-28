from __future__ import annotations

import smtplib
from email.message import EmailMessage
from pathlib import Path

from .config import settings

def send_email(to: str, subject: str, body: str) -> str:
    if settings.smtp_host and settings.smtp_sender:
        message = EmailMessage()
        message["From"] = settings.smtp_sender
        message["To"] = to
        message["Subject"] = subject
        message.set_content(body)
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as server:
            server.starttls()
            if settings.smtp_username and settings.smtp_password:
                server.login(settings.smtp_username, settings.smtp_password)
            server.send_message(message)
        return "smtp"
    if settings.environment.lower() == "development" and settings.dev_email_outbox:
        outbox = Path(settings.upload_dir).parent / "email-outbox"
        outbox.mkdir(parents=True, exist_ok=True)
        safe_name = f"{to.replace('@', '_at_').replace('/', '_')}-{subject.lower().replace(' ', '-')}.txt"
        (outbox / safe_name).write_text(f"To: {to}\nSubject: {subject}\n\n{body}\n", encoding="utf-8")
        return "development-outbox"
    raise RuntimeError("Email delivery is not configured")
