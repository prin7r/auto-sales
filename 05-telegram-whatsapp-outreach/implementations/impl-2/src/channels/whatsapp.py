"""
WhatsApp channel handler using Meta Business Cloud API.
Handles incoming webhook events and sends replies.
"""
import structlog
import httpx
from typing import Optional

from src.config import get_settings
from src.agent.conversation import ConversationManager
from src.integrations.calcom import CalComClient
from src.integrations.kommo import KommoClient
from src.integrations.notifications import NotificationService

logger = structlog.get_logger(__name__)
settings = get_settings()

WA_API_BASE = "https://graph.facebook.com/v21.0"


class WhatsAppChannel:
    """Meta WhatsApp Cloud API handler."""

    def __init__(
        self,
        conversation_manager: ConversationManager,
        calcom: CalComClient,
        kommo: KommoClient,
        notifications: NotificationService,
    ):
        self._conv = conversation_manager
        self._calcom = calcom
        self._kommo = kommo
        self._notify = notifications

    def verify_webhook(self, mode: str, token: str, challenge: str) -> Optional[str]:
        """Verify Meta webhook subscription. Returns challenge if valid."""
        if mode == "subscribe" and token == settings.wa_webhook_verify_token:
            logger.info("[AI_SALES_AGENT_WA] Webhook verified")
            return challenge
        logger.warning("[AI_SALES_AGENT_WA] Webhook verification failed", mode=mode)
        return None

    async def process_webhook(self, payload: dict) -> None:
        """Parse and process an incoming WhatsApp webhook payload."""
        try:
            entry = payload.get("entry", [{}])[0]
            changes = entry.get("changes", [{}])[0]
            value = changes.get("value", {})

            messages = value.get("messages", [])
            if not messages:
                return

            for msg in messages:
                await self._handle_message(msg, value)

        except Exception as exc:
            logger.error("[AI_SALES_AGENT_WA] Webhook processing error", error=str(exc))

    async def _handle_message(self, msg: dict, value: dict) -> None:
        msg_type = msg.get("type")
        if msg_type != "text":
            # Handle only text for now
            await self._send_text(
                msg["from"],
                "Please send a text message. / Пожалуйста, отправьте текстовое сообщение."
            )
            return

        user_phone = msg["from"]  # E.164 format e.g. 79991234567
        text = msg["text"]["body"]

        # Get user name from contacts array if available
        contacts = value.get("contacts", [])
        user_name = contacts[0]["profile"]["name"] if contacts else user_phone

        logger.info(
            "[AI_SALES_AGENT_WA] Incoming message",
            user=user_phone,
            text_length=len(text),
        )

        try:
            response, is_newly_qualified = await self._conv.handle_message(
                user_id=user_phone,
                channel="whatsapp",
                text=text,
            )

            if not response:
                return

            await self._send_text(user_phone, response)

            if is_newly_qualified:
                from src.agent.bant import BANTScores
                bant_dict = await self._conv.get_bant_summary(user_phone, "whatsapp")
                bant = BANTScores(**{k: v for k, v in bant_dict.items() if k in BANTScores.__dataclass_fields__})

                # Detect language from phone prefix
                language = "ru" if user_phone.startswith("7") else "en"

                slots = await self._calcom.get_available_slots()
                slots_msg = self._calcom.format_slots_message(slots, language)

                kommo_deal_id = await self._kommo.create_qualified_deal(
                    user_id=user_phone,
                    channel="whatsapp",
                    first_name=user_name,
                    phone=user_phone,
                    bant=bant,
                )

                await self._notify.send_qualified_lead_alert(
                    user_id=user_phone,
                    channel="whatsapp",
                    first_name=user_name,
                    bant=bant,
                    kommo_deal_id=kommo_deal_id,
                )

                await self._send_text(user_phone, slots_msg)

        except Exception as exc:
            logger.error("[AI_SALES_AGENT_WA] Error processing message", error=str(exc), user=user_phone)
            await self._send_text(
                user_phone,
                "Technical error. Please try again later. / Техническая ошибка. Попробуйте позже."
            )

    async def _send_text(self, to: str, text: str) -> bool:
        """Send a text message via WhatsApp Cloud API."""
        url = f"{WA_API_BASE}/{settings.wa_phone_number_id}/messages"
        payload = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "text",
            "text": {"body": text, "preview_url": False},
        }
        headers = {
            "Authorization": f"Bearer {settings.wa_access_token}",
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.post(url, json=payload, headers=headers)
                if resp.status_code != 200:
                    logger.error(
                        "[AI_SALES_AGENT_WA] Send failed",
                        status=resp.status_code,
                        body=resp.text[:200],
                    )
                    return False
                return True
        except Exception as exc:
            logger.error("[AI_SALES_AGENT_WA] Send exception", error=str(exc))
            return False
