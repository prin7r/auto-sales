"""Telegram DM sender for signal-based outreach (T2 touchpoint)."""
from __future__ import annotations

import os

import httpx
from loguru import logger


def send_telegram_dm(username: str, message: str) -> bool:
    """
    Send a Telegram DM to a known username.
    Uses Bot API if username is known; otherwise logs warning.
    """
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not bot_token:
        logger.warning("[TELEGRAM_SENDER] TELEGRAM_BOT_TOKEN not set — skipping TG touch")
        return False

    # Clean username
    clean_username = username.lstrip("@").strip()
    if not clean_username:
        logger.warning("[TELEGRAM_SENDER] Empty username provided")
        return False

    # Telegram Bot API requires chat_id (numeric) or @username
    # For cold DMs, username must have started a conversation first
    # For cold outreach, recommend using CRMchat or manual approach
    crmchat_key = os.environ.get("CRMCHAT_API_KEY")
    if crmchat_key:
        return _send_via_crmchat(clean_username, message, crmchat_key)

    # Direct bot message (only works if user started conversation first)
    try:
        resp = httpx.post(
            f"https://api.telegram.org/bot{bot_token}/sendMessage",
            json={
                "chat_id": f"@{clean_username}",
                "text": message,
                "parse_mode": "Markdown",
            },
            timeout=10,
        )
        if resp.is_success:
            logger.info(f"[TELEGRAM_SENDER] Sent DM to @{clean_username}")
            return True
        logger.warning(f"[TELEGRAM_SENDER] Failed to DM @{clean_username}: {resp.text}")
        return False
    except Exception as e:
        logger.error(f"[TELEGRAM_SENDER] Error sending to @{clean_username}: {e}")
        return False


def _send_via_crmchat(username: str, message: str, api_key: str) -> bool:
    """Send via CRMchat managed Telegram outreach (supports cold DMs)."""
    try:
        resp = httpx.post(
            "https://api.crmchat.io/v1/messages",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "to": username,
                "text": message,
                "platform": "telegram",
            },
            timeout=15,
        )
        if resp.is_success:
            logger.info(f"[TELEGRAM_SENDER][CRMCHAT] Sent to @{username}")
            return True
        logger.warning(f"[TELEGRAM_SENDER][CRMCHAT] Failed: {resp.text}")
        return False
    except Exception as e:
        logger.error(f"[TELEGRAM_SENDER][CRMCHAT] Error: {e}")
        return False
