"""
FastAPI webhook server.
Routes:
  GET  /health                   — health check
  POST /webhook/telegram         — Telegram updates
  GET  /webhook/whatsapp         — Meta webhook verification
  POST /webhook/whatsapp         — WhatsApp incoming messages
"""
import structlog
from fastapi import FastAPI, Request, Response, HTTPException, Header
from typing import Optional

from src.config import get_settings
from src.channels.telegram_bot import TelegramChannel
from src.channels.whatsapp import WhatsAppChannel
from src.storage.redis_memory import RedisMemory
from src.storage.database import Database

logger = structlog.get_logger(__name__)
settings = get_settings()


def build_app(
    tg_channel: Optional[TelegramChannel],
    wa_channel: Optional[WhatsAppChannel],
    memory: RedisMemory,
    db: Database,
) -> FastAPI:
    app = FastAPI(title="AI Sales Agent", version="1.0.0", docs_url=None)

    @app.get("/health")
    async def health():
        redis_ok = await memory.ping()
        db_ok = await db.ping()
        status = "ok" if redis_ok and db_ok else "degraded"
        return {
            "status": status,
            "redis": redis_ok,
            "db": db_ok,
            "telegram_enabled": settings.enable_telegram,
            "whatsapp_enabled": settings.enable_whatsapp,
        }

    @app.post("/webhook/telegram")
    async def telegram_webhook(
        request: Request,
        x_telegram_bot_api_secret_token: Optional[str] = Header(default=None),
    ):
        # Verify secret token
        if x_telegram_bot_api_secret_token != settings.telegram_webhook_secret:
            raise HTTPException(status_code=403, detail="Invalid secret token")

        if not tg_channel:
            raise HTTPException(status_code=503, detail="Telegram channel disabled")

        payload = await request.json()
        await tg_channel.process_update(payload)
        return {"ok": True}

    @app.get("/webhook/whatsapp")
    async def whatsapp_verify(
        hub_mode: str = None,
        hub_verify_token: str = None,
        hub_challenge: str = None,
    ):
        """Meta webhook verification endpoint."""
        if not wa_channel:
            raise HTTPException(status_code=503, detail="WhatsApp channel disabled")

        challenge = wa_channel.verify_webhook(
            mode=hub_mode or "",
            token=hub_verify_token or "",
            challenge=hub_challenge or "",
        )
        if challenge is None:
            raise HTTPException(status_code=403, detail="Verification failed")

        return Response(content=challenge, media_type="text/plain")

    @app.post("/webhook/whatsapp")
    async def whatsapp_webhook(request: Request):
        if not wa_channel:
            raise HTTPException(status_code=503, detail="WhatsApp channel disabled")

        payload = await request.json()
        await wa_channel.process_webhook(payload)
        return {"ok": True}

    return app
