"""Application configuration."""
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # App
    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8001
    secret_key: str = "change_me"

    # Database
    database_url: str = "postgresql://crm_user:crm_pass@localhost:5433/russia_crm_stack"
    redis_url: str = "redis://localhost:6380/0"

    # Kommo
    kommo_base_url: str = ""
    kommo_client_id: str = ""
    kommo_client_secret: str = ""
    kommo_redirect_uri: str = ""
    kommo_access_token: str = ""
    kommo_refresh_token: str = ""
    kommo_pipeline_id: int = 0
    kommo_stage_new: int = 0
    kommo_stage_bot_qualified: int = 0
    kommo_stage_demo_booked: int = 0
    kommo_stage_proposal: int = 0
    kommo_stage_won: int = 142
    kommo_stage_lost: int = 143

    # Wazzup
    wazzup_api_key: str = ""
    wazzup_channel_id_tg: str = ""
    wazzup_channel_id_wa: str = ""
    wazzup_webhook_secret: str = ""

    # BotHelp
    bothelp_api_token: str = ""
    bothelp_bot_id: str = ""
    bothelp_sequence_welcome: str = ""
    bothelp_sequence_case_study: str = ""
    bothelp_sequence_educational: str = ""
    bothelp_sequence_demo_offer: str = ""
    bothelp_sequence_breakup: str = ""

    # Telegram
    telegram_bot_token: str = ""
    telegram_sales_channel_id: str = ""

    # Cal.com
    cal_api_key: str = ""
    cal_event_type_id: int = 0
    cal_username: str = ""

    # Qualification
    qualification_min_score_senior: int = 2
    qualification_min_score_nurture: int = 1

    # Drip
    drip_day_welcome: int = 0
    drip_day_case_study: int = 3
    drip_day_educational: int = 7
    drip_day_demo_offer: int = 14
    drip_day_breakup: int = 21

    # Analytics
    report_look_back_days: int = 30


@lru_cache
def get_settings() -> Settings:
    return Settings()
