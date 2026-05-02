"""
Configuration loader for AI Sales Agent.
All settings read from environment variables (loaded from .env via python-dotenv).
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_env: str = "development"
    app_port: int = 8000
    app_host: str = "0.0.0.0"
    app_secret_key: str = "change-me"
    webhook_base_url: str = "https://your-domain.com"
    admin_telegram_ids: str = ""
    notify_channel_id: str = ""

    # Anthropic / LLM
    anthropic_api_key: str
    llm_model: str = "claude-4.5-haiku-20251001"
    llm_max_turns: int = 10

    # Telegram
    telegram_bot_token: str = ""
    telegram_webhook_secret: str = "change-me"

    # WhatsApp
    wa_access_token: str = ""
    wa_phone_number_id: str = ""
    wa_business_account_id: str = ""
    wa_webhook_verify_token: str = "change-me"

    # Redis
    redis_url: str = "redis://localhost:6379"
    redis_ttl_seconds: int = 7200

    # PostgreSQL
    database_url: str = "postgresql://agent:password@localhost:5432/ai_sales_agent"

    # Cal.com
    calcom_api_key: str = ""
    calcom_api_base: str = "https://api.cal.com/v1"
    calcom_event_type_slug: str = "demo-call"
    calcom_username: str = ""

    # Kommo / amoCRM
    kommo_base_url: str = ""
    kommo_access_token: str = ""
    kommo_pipeline_id: int = 0
    kommo_stage_new: int = 0
    kommo_stage_bot_qualified: int = 0
    kommo_stage_demo_booked: int = 0

    # BANT thresholds
    bant_qualification_threshold: int = 3
    bant_min_budget_usd: int = 5000

    # Feature flags
    enable_telegram: bool = True
    enable_whatsapp: bool = True
    ab_test_percentage: int = 50
    log_conversations: bool = True

    @property
    def admin_ids_list(self) -> list[int]:
        if not self.admin_telegram_ids:
            return []
        return [int(i.strip()) for i in self.admin_telegram_ids.split(",") if i.strip()]

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
