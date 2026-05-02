"""Application configuration via pydantic-settings."""
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # App
    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    secret_key: str = "change_me"

    # Database
    database_url: str = "postgresql://cosmos:cosmos_pass@localhost:5432/full_russian_stack"
    redis_url: str = "redis://localhost:6379/0"

    # amoCRM
    amocrm_base_url: str = ""
    amocrm_client_id: str = ""
    amocrm_client_secret: str = ""
    amocrm_redirect_uri: str = ""
    amocrm_access_token: str = ""
    amocrm_refresh_token: str = ""

    # Roistat
    roistat_api_key: str = ""
    roistat_project_id: str = ""
    roistat_counter_id: str = ""

    # Yandex
    yandex_direct_token: str = ""
    yandex_direct_client_login: str = ""
    yandex_metrika_token: str = ""
    yandex_metrika_counter_id: str = ""

    # VK Ads
    vk_ads_access_token: str = ""
    vk_ads_account_id: str = ""
    vk_ads_client_id: str = ""
    vk_ads_client_secret: str = ""

    # Telegram
    telegram_bot_token: str = ""
    telegram_report_chat_id: str = ""

    # eLama
    elama_api_token: str = ""
    elama_client_id: str = ""

    # Calltouch
    calltouch_api_key: str = ""
    calltouch_site_id: str = ""
    calltouch_access_token: str = ""

    # Budget rules
    romi_min_threshold: float = 150.0
    max_budget_shift_pct: float = 20.0
    target_romi: float = 300.0
    min_audience_size: int = 100


@lru_cache
def get_settings() -> Settings:
    return Settings()
