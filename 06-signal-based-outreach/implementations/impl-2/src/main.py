"""
Champion/Job-Change Tracker — Main Entry Point
FastAPI server handling LeadIQ webhooks and health checks.
"""
import structlog
import asyncpg
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException, Header
from typing import Optional

from src.config import get_settings
from src.signals.leadiq_handler import LeadIQHandler
from src.enrichment.apollo import ApolloClient
from src.messaging.generator import MessageGenerator
from src.messaging.gmail import GmailSender
from src.messaging.telegram import TelegramSender
from src.crm.hubspot import HubSpotClient
from src.crm.kommo import KommoChampionClient

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ]
)

logger = structlog.get_logger(__name__)
settings = get_settings()

_pool: Optional[asyncpg.Pool] = None
_handler: Optional[LeadIQHandler] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _pool, _handler

    _pool = await asyncpg.create_pool(
        dsn=settings.database_url,
        min_size=2,
        max_size=10,
    )
    logger.info("[CHAMPION_TRACKER_MAIN] DB connected")

    _handler = LeadIQHandler(
        db_pool=_pool,
        apollo=ApolloClient(),
        msg_gen=MessageGenerator(),
        gmail=GmailSender(),
        telegram=TelegramSender(),
        hubspot=HubSpotClient(),
        kommo=KommoChampionClient(),
    )

    logger.info("[CHAMPION_TRACKER_MAIN] Champion Tracker started", env=settings.app_env)
    yield

    await _pool.close()
    logger.info("[CHAMPION_TRACKER_MAIN] Shutdown complete")


app = FastAPI(title="Champion/Job-Change Tracker", version="1.0.0", lifespan=lifespan)


@app.get("/health")
async def health():
    db_ok = False
    if _pool:
        try:
            async with _pool.acquire() as conn:
                await conn.fetchval("SELECT 1")
            db_ok = True
        except Exception:
            pass
    return {
        "status": "ok" if db_ok else "degraded",
        "db": db_ok,
    }


@app.post("/webhook/leadiq")
async def leadiq_webhook(
    request: Request,
    x_leadiq_signature: Optional[str] = Header(default=None),
):
    """LeadIQ job change webhook endpoint."""
    if not _handler:
        raise HTTPException(status_code=503, detail="Handler not initialized")

    # Verify LeadIQ signature
    if settings.leadiq_webhook_secret:
        import hmac
        import hashlib
        body = await request.body()
        expected = hmac.new(
            settings.leadiq_webhook_secret.encode(),
            body,
            hashlib.sha256,
        ).hexdigest()
        if not hmac.compare_digest(x_leadiq_signature or "", expected):
            raise HTTPException(status_code=403, detail="Invalid signature")

    payload = await request.json()
    result = await _handler.handle_webhook(payload)
    return result


@app.post("/webhook/leadiq/test")
async def leadiq_test_webhook(request: Request):
    """Test endpoint — no signature required (development only)."""
    if settings.is_production:
        raise HTTPException(status_code=404)

    if not _handler:
        raise HTTPException(status_code=503)

    payload = await request.json()
    result = await _handler.handle_webhook(payload)
    return result
