"""
AI Sales Agent — Main Entry Point
Wires all components together and starts the FastAPI server.
"""
import structlog
from contextlib import asynccontextmanager
from fastapi import FastAPI

from src.config import get_settings
from src.agent.llm import LLMCore
from src.agent.bant import BANTExtractor
from src.agent.conversation import ConversationManager
from src.storage.redis_memory import RedisMemory
from src.storage.database import Database
from src.integrations.calcom import CalComClient
from src.integrations.kommo import KommoClient
from src.integrations.notifications import NotificationService
from src.channels.telegram_bot import TelegramChannel
from src.channels.whatsapp import WhatsAppChannel
from src.web.webhook import build_app

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ]
)

logger = structlog.get_logger(__name__)
settings = get_settings()

# Shared singletons
_memory = RedisMemory()
_db = Database()
_llm = LLMCore()
_bant = BANTExtractor(min_budget_usd=settings.bant_min_budget_usd)
_conv_manager = ConversationManager(llm=_llm, memory=_memory, db=_db, bant_extractor=_bant)
_calcom = CalComClient()
_kommo = KommoClient()
_notifications = NotificationService()

_tg_channel: TelegramChannel | None = None
_wa_channel: WhatsAppChannel | None = None


@asynccontextmanager
async def lifespan(application: FastAPI):
    global _tg_channel, _wa_channel

    # Connect to persistent stores
    await _db.connect()
    logger.info("[AI_SALES_AGENT_MAIN] Database connected")

    if not await _memory.ping():
        logger.warning("[AI_SALES_AGENT_MAIN] Redis unreachable — conversation memory degraded")

    # Initialize channels
    if settings.enable_telegram and settings.telegram_bot_token:
        _tg_channel = TelegramChannel(
            conversation_manager=_conv_manager,
            calcom=_calcom,
            kommo=_kommo,
            notifications=_notifications,
        )
        if settings.is_production:
            await _tg_channel.set_webhook(settings.webhook_base_url)
        logger.info("[AI_SALES_AGENT_MAIN] Telegram channel initialized")

    if settings.enable_whatsapp and settings.wa_access_token:
        _wa_channel = WhatsAppChannel(
            conversation_manager=_conv_manager,
            calcom=_calcom,
            kommo=_kommo,
            notifications=_notifications,
        )
        logger.info("[AI_SALES_AGENT_MAIN] WhatsApp channel initialized")

    logger.info("[AI_SALES_AGENT_MAIN] AI Sales Agent started", env=settings.app_env)
    yield

    # Cleanup
    if _tg_channel:
        await _tg_channel.close()
    await _memory.close()
    await _db.close()
    logger.info("[AI_SALES_AGENT_MAIN] Shutdown complete")


app = build_app(
    tg_channel=_tg_channel,
    wa_channel=_wa_channel,
    memory=_memory,
    db=_db,
)
app.router.lifespan_context = lifespan
