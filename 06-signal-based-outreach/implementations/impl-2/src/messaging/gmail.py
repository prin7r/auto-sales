"""
Gmail API email sender using OAuth2.
Sends warm outreach emails to champion contacts.
"""
import base64
import structlog
from email.mime.text import MIMEText
from typing import Optional

from src.config import get_settings

logger = structlog.get_logger(__name__)
settings = get_settings()


class GmailSender:
    """Sends emails via Gmail API using OAuth2 credentials."""

    def __init__(self):
        self._service = None

    def is_configured(self) -> bool:
        return bool(
            settings.gmail_client_id
            and settings.gmail_client_secret
            and settings.gmail_refresh_token
        )

    def _get_service(self):
        if self._service:
            return self._service

        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build

        creds = Credentials(
            token=None,
            refresh_token=settings.gmail_refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=settings.gmail_client_id,
            client_secret=settings.gmail_client_secret,
            scopes=["https://www.googleapis.com/auth/gmail.send"],
        )
        self._service = build("gmail", "v1", credentials=creds, cache_discovery=False)
        return self._service

    async def send(
        self,
        to: str,
        subject: str,
        body: str,
        from_name: Optional[str] = None,
    ) -> bool:
        """
        Send an email. Returns True on success.
        Note: Gmail API is synchronous; run in thread pool for async apps.
        """
        if not self.is_configured():
            logger.warning("[CHAMPION_TRACKER_GMAIL] Not configured, skipping email send", to=to)
            return False

        import asyncio
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._send_sync, to, subject, body)

    def _send_sync(self, to: str, subject: str, body: str) -> bool:
        try:
            service = self._get_service()

            sender = f"{settings.gmail_sender_name} <{settings.gmail_sender_email}>"
            msg = MIMEText(body, "plain", "utf-8")
            msg["to"] = to
            msg["from"] = sender
            msg["subject"] = subject

            raw = base64.urlsafe_b64encode(msg.as_bytes()).decode("utf-8")

            result = service.users().messages().send(
                userId="me",
                body={"raw": raw},
            ).execute()

            logger.info(
                "[CHAMPION_TRACKER_GMAIL] Email sent",
                to=to,
                subject=subject[:50],
                message_id=result.get("id"),
            )
            return True

        except Exception as exc:
            logger.error(
                "[CHAMPION_TRACKER_GMAIL] Send failed",
                to=to,
                error=str(exc),
            )
            return False
