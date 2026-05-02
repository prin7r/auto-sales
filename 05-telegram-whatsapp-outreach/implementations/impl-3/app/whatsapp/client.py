"""WhatsApp Cloud API client — send messages, templates, and flows."""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

import httpx
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential

WA_API_VERSION = "v20.0"
WA_BASE_URL = f"https://graph.facebook.com/{WA_API_VERSION}"


class WhatsAppClient:
    """Wrapper for Meta WhatsApp Business Cloud API."""

    def __init__(self):
        self.phone_number_id = os.environ["META_WHATSAPP_PHONE_NUMBER_ID"]
        self.access_token = os.environ["META_WHATSAPP_ACCESS_TOKEN"]
        self.headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
        }

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def send_text(self, to: str, text: str) -> Dict[str, Any]:
        """Send a plain text message."""
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": to.lstrip("+"),
            "type": "text",
            "text": {"body": text, "preview_url": False},
        }
        return self._post(payload)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def send_template(
        self,
        to: str,
        template_name: str,
        language_code: str = "en",
        components: Optional[List[Dict]] = None,
    ) -> Dict[str, Any]:
        """Send a pre-approved WhatsApp template message."""
        payload = {
            "messaging_product": "whatsapp",
            "to": to.lstrip("+"),
            "type": "template",
            "template": {
                "name": template_name,
                "language": {"code": language_code},
                "components": components or [],
            },
        }
        return self._post(payload)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def send_interactive_flow(
        self,
        to: str,
        flow_id: str,
        header_text: str,
        body_text: str,
        footer_text: str = "",
        cta_text: str = "Start",
    ) -> Dict[str, Any]:
        """Send a WhatsApp Flow (interactive form) message."""
        payload = {
            "messaging_product": "whatsapp",
            "to": to.lstrip("+"),
            "type": "interactive",
            "interactive": {
                "type": "flow",
                "header": {"type": "text", "text": header_text},
                "body": {"text": body_text},
                "footer": {"text": footer_text},
                "action": {
                    "name": "flow",
                    "parameters": {
                        "flow_message_version": "3",
                        "flow_token": f"flow_{to}",
                        "flow_id": flow_id,
                        "flow_cta": cta_text,
                        "flow_action": "navigate",
                        "flow_action_payload": {"screen": "COMPANY_INFO"},
                    },
                },
            },
        }
        return self._post(payload)

    def send_document(
        self,
        to: str,
        doc_url: str,
        filename: str,
        caption: str = "",
    ) -> Dict[str, Any]:
        """Send a document (PDF report, etc.)."""
        payload = {
            "messaging_product": "whatsapp",
            "to": to.lstrip("+"),
            "type": "document",
            "document": {"link": doc_url, "filename": filename, "caption": caption},
        }
        return self._post(payload)

    def mark_as_read(self, message_id: str) -> None:
        """Mark a message as read."""
        payload = {
            "messaging_product": "whatsapp",
            "status": "read",
            "message_id": message_id,
        }
        self._post(payload)

    def _post(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{WA_BASE_URL}/{self.phone_number_id}/messages"
        with httpx.Client(timeout=15) as client:
            resp = client.post(url, json=payload, headers=self.headers)
            if not resp.is_success:
                logger.error(f"[WHATSAPP_CLIENT] API error {resp.status_code}: {resp.text}")
            resp.raise_for_status()
            result = resp.json()
            wamid = result.get("messages", [{}])[0].get("id")
            logger.info(f"[WHATSAPP_CLIENT] Sent message {wamid} to {payload.get('to')}")
            return result
