"""FastAPI application entry point — Russia CRM Stack."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import structlog
from app.api.routes import router
from app.core.config import get_settings

settings = get_settings()
logger = structlog.get_logger(__name__)

app = FastAPI(
    title="Russia CRM Stack — Telegram/WhatsApp Outreach API",
    description="Kommo + Wazzup + BotHelp — B2B Telegram/WhatsApp lead automation",
    version="1.0.0",
    docs_url="/docs" if settings.app_env != "production" else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(router)


@app.on_event("startup")
async def startup():
    logger.info("app.startup", env=settings.app_env)


@app.on_event("shutdown")
async def shutdown():
    logger.info("app.shutdown")
