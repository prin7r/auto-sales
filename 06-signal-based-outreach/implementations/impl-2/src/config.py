"""Configuration for Champion/Job-Change Tracker."""
from pydantic_settings import BaseSettings, SettingsConfigDict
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
    app_port: int = 8001
    app_host: str = "0.0.0.0"
    webhook_secret: str = "change-me"

    # LLM
    anthropic_api_key: str
    llm_model: str = "claude-4.5-haiku-20251001"

    # LeadIQ
    leadiq_webhook_secret: str = ""
    leadiq_api_key: str = ""

    # Apollo
    apollo_api_key: str = ""
    apollo_api_base: str = "https://api.apollo.io/v1"

    # PostgreSQL
    database_url: str = "postgresql://tracker:password@localhost:5432/champion_tracker"

    # Gmail
    gmail_client_id: str = ""
    gmail_client_secret: str = ""
    gmail_refresh_token: str = ""
    gmail_sender_email: str = ""
    gmail_sender_name: str = "Sales Team"

    # Telegram
    telegram_bot_token: str = ""
    telegram_notify_channel: str = ""

    # HubSpot
    hubspot_access_token: str = ""
    hubspot_pipeline_id: str = "default"

    # Kommo
    kommo_base_url: str = ""
    kommo_access_token: str = ""
    kommo_pipeline_id: int = 0

    # ICP
    icp_min_employees: int = 50
    icp_max_employees: int = 3000
    icp_industries: str = "software,e-commerce,fintech,marketing,advertising,retail"
    icp_min_score: int = 6

    # Outreach
    tier_urgent_types: str = "past_customer"
    tier_high_types: str = "lost_deal"
    tier_medium_types: str = "engaged_prospect,demo_attended"
    tier_low_types: str = "cold_contact"
    rereach_days: int = 60

    @property
    def icp_industries_list(self) -> list[str]:
        return [i.strip() for i in self.icp_industries.split(",") if i.strip()]

    @property
    def urgent_tiers(self) -> list[str]:
        return [t.strip() for t in self.tier_urgent_types.split(",") if t.strip()]

    @property
    def high_tiers(self) -> list[str]:
        return [t.strip() for t in self.tier_high_types.split(",") if t.strip()]

    @property
    def medium_tiers(self) -> list[str]:
        return [t.strip() for t in self.tier_medium_types.split(",") if t.strip()]

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
