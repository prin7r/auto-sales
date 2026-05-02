"""
CRM → Platform Audience Sync.

Runs daily (3:00 AM UTC) via Celery beat.
Exports CRM contacts → Yandex Audience + VK Retargeting.
"""
from datetime import datetime
import structlog
from app.core.config import get_settings
from app.services.amocrm import AmoCRMClient
from app.services.yandex_direct import YandexDirectClient
from app.services.vk_ads import VKAdsClient

logger = structlog.get_logger(__name__)
settings = get_settings()


class AudienceSyncService:
    """Syncs amoCRM contacts to ad platform audiences."""

    # Segment definitions: name → CRM pipeline status IDs to include
    SEGMENTS = {
        "all_leads": None,  # None = all contacts
        "hot_leads": [142, 143],  # Won + In-progress
        "lost_leads": [143],  # Lost (for exclusion)
    }

    def __init__(self):
        self.crm = AmoCRMClient()
        self.yandex = YandexDirectClient()
        self.vk = VKAdsClient()

    async def run(self) -> dict:
        """Execute full sync cycle. Returns sync report dict."""
        logger.info("audience_sync.start")
        contacts = await self.crm.get_all_contacts()

        emails = self.crm.extract_audience_emails(contacts)
        phones = self.crm.extract_audience_phones(contacts)

        logger.info("audience_sync.contacts_extracted",
                    total=len(contacts), emails=len(emails), phones=len(phones))

        results = {}

        if len(emails) + len(phones) >= settings.min_audience_size:
            # Yandex Audience
            try:
                yandex_segment_id = await self.yandex.upload_audience(
                    segment_name=f"CRM All Leads {datetime.utcnow().strftime('%Y-%m-%d')}",
                    phones=phones,
                    emails=emails,
                )
                results["yandex"] = {"status": "ok", "segment_id": yandex_segment_id}
                logger.info("audience_sync.yandex.done", segment_id=yandex_segment_id)
            except Exception as e:
                results["yandex"] = {"status": "error", "error": str(e)}
                logger.error("audience_sync.yandex.error", error=str(e))

            # VK Retargeting
            try:
                group_id = self.vk.create_retargeting_group(
                    name=f"CRM All Leads {datetime.utcnow().strftime('%Y-%m-%d')}"
                )
                all_contacts = emails + phones
                self.vk.upload_contacts_to_audience(group_id, all_contacts)
                results["vk"] = {"status": "ok", "group_id": group_id}
                logger.info("audience_sync.vk.done", group_id=group_id)
            except Exception as e:
                results["vk"] = {"status": "error", "error": str(e)}
                logger.error("audience_sync.vk.error", error=str(e))
        else:
            logger.warning("audience_sync.skipped",
                           reason="audience_too_small",
                           min_size=settings.min_audience_size,
                           actual=len(emails) + len(phones))
            results["skipped"] = True

        results["contacts_processed"] = len(contacts)
        results["timestamp"] = datetime.utcnow().isoformat()
        return results
