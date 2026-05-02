"""Multi-Platform Deployer — deploys approved creatives to ad platforms."""
from __future__ import annotations

import os
from datetime import datetime, timezone

from loguru import logger
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models import Brief, Creative

DATABASE_URL = os.environ["DATABASE_URL"]
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
Session = sessionmaker(bind=engine)


class MultiPlatformDeployer:
    """Deploys approved creatives to each platform via their respective APIs."""

    def deploy_brief(self, brief_id: str):
        with Session() as db:
            brief = db.query(Brief).filter(Brief.id == brief_id).first()
            if not brief:
                logger.error(f"[CREATIVE_FACTORY][DEPLOY] Brief {brief_id} not found")
                return

            approved = [c for c in brief.creatives if c.status == "approved"]
            logger.info(f"[CREATIVE_FACTORY][DEPLOY] Deploying {len(approved)} creatives for brief {brief_id}")

            for creative in approved:
                ad_id = self._deploy_creative(creative)
                if ad_id:
                    creative.platform_ad_id = ad_id
                    creative.status = "active"
                    creative.deployed_at = datetime.now(timezone.utc)
                else:
                    creative.status = "deploy_failed"

            brief.status = "deployed"
            brief.deployed_at = datetime.now(timezone.utc)
            db.commit()
            logger.info(f"[CREATIVE_FACTORY][DEPLOY] Brief {brief_id} deployed")

    def _deploy_creative(self, creative: Creative) -> str | None:
        """Route to platform-specific deploy method."""
        deployers = {
            "meta": self._deploy_meta,
            "google": self._deploy_google,
            "vk": self._deploy_vk,
            "linkedin": self._deploy_linkedin,
        }
        fn = deployers.get(creative.platform)
        if not fn:
            logger.warning(f"[CREATIVE_FACTORY][DEPLOY] Unknown platform: {creative.platform}")
            return None
        try:
            return fn(creative)
        except Exception as e:
            logger.error(f"[CREATIVE_FACTORY][DEPLOY] Failed {creative.platform}/{creative.id}: {e}")
            return None

    def _deploy_meta(self, creative: Creative) -> str | None:
        """Deploy image ad to Meta Ads via facebook-business SDK."""
        from facebook_business.api import FacebookAdsApi
        from facebook_business.adobjects.adaccount import AdAccount
        from facebook_business.adobjects.adimage import AdImage
        from facebook_business.adobjects.adcreative import AdCreative
        from facebook_business.adobjects.ad import Ad

        FacebookAdsApi.init(
            app_id=os.environ["META_APP_ID"],
            app_secret=os.environ["META_APP_SECRET"],
            access_token=os.environ["META_ACCESS_TOKEN"],
        )
        account_id = os.environ["META_AD_ACCOUNT_ID"]

        # Upload image if local path available
        image_hash = None
        if creative.image_url and os.path.exists(creative.image_url):
            img = AdImage(parent_id=account_id)
            img[AdImage.Field.filename] = creative.image_url
            img.remote_create()
            image_hash = img[AdImage.Field.hash]

        # Create ad creative
        ad_creative_params = {
            AdCreative.Field.name: f"Creative_{str(creative.id)[:8]}",
            AdCreative.Field.object_story_spec: {
                "page_id": os.environ.get("META_PAGE_ID", ""),
                "link_data": {
                    "message": creative.body_copy or "",
                    "link": os.environ.get("META_LANDING_URL", ""),
                    "name": creative.headline or "",
                    "description": creative.description or "",
                    "call_to_action": {
                        "type": "LEARN_MORE",
                        "value": {"link": os.environ.get("META_LANDING_URL", "")},
                    },
                    **({"image_hash": image_hash} if image_hash else {}),
                },
            },
        }

        ad_creative = AdCreative(parent_id=account_id)
        ad_creative.update(ad_creative_params)
        ad_creative.remote_create()

        logger.info(f"[CREATIVE_FACTORY][META] Created ad creative: {ad_creative['id']}")
        return str(ad_creative["id"])

    def _deploy_google(self, creative: Creative) -> str | None:
        """Deploy RSA ad to Google Ads via google-ads-python."""
        from google.ads.googleads.client import GoogleAdsClient

        client = GoogleAdsClient.load_from_dict({
            "developer_token": os.environ["GOOGLE_ADS_DEVELOPER_TOKEN"],
            "client_id": os.environ["GOOGLE_ADS_CLIENT_ID"],
            "client_secret": os.environ["GOOGLE_ADS_CLIENT_SECRET"],
            "refresh_token": os.environ["GOOGLE_ADS_REFRESH_TOKEN"],
            "login_customer_id": os.environ.get("GOOGLE_ADS_LOGIN_CUSTOMER_ID", ""),
            "use_proto_plus": True,
        })

        customer_id = os.environ["GOOGLE_ADS_CUSTOMER_ID"]
        ad_group_id = os.environ.get("GOOGLE_ADS_DEFAULT_AD_GROUP_ID", "")
        if not ad_group_id:
            logger.warning("[CREATIVE_FACTORY][GOOGLE] No GOOGLE_ADS_DEFAULT_AD_GROUP_ID set")
            return None

        service = client.get_service("AdGroupAdService")
        op = client.get_type("AdGroupAdOperation")
        ad_group_ad = op.create

        ad_group_ad.ad_group = client.get_service("AdGroupService").ad_group_path(
            customer_id, ad_group_id
        )
        ad_group_ad.status = client.enums.AdGroupAdStatusEnum.PAUSED  # Start paused

        rsa = ad_group_ad.ad.responsive_search_ad
        # Parse headlines (stored as JSON in headline field for Google)
        import json

        try:
            headlines = json.loads(creative.headline or "[]")
        except Exception:
            headlines = [creative.headline or ""]

        for h_text in headlines[:15]:
            h = rsa.headlines.add()
            h.text = h_text[:30]

        try:
            descriptions = json.loads(creative.description or "[]")
        except Exception:
            descriptions = [creative.description or ""]

        for d_text in descriptions[:4]:
            d = rsa.descriptions.add()
            d.text = d_text[:90]

        final_url = os.environ.get("GOOGLE_ADS_FINAL_URL", "")
        ad_group_ad.ad.final_urls.append(final_url)

        response = service.mutate_ad_group_ads(
            customer_id=customer_id, operations=[op]
        )
        resource_name = response.results[0].resource_name
        logger.info(f"[CREATIVE_FACTORY][GOOGLE] Created RSA: {resource_name}")
        return resource_name

    def _deploy_vk(self, creative: Creative) -> str | None:
        """Deploy image ad to VK Ads via vk_api."""
        import vk_api

        session = vk_api.VkApi(
            token=os.environ["VK_ACCESS_TOKEN"],
            api_version=os.environ.get("VK_API_VERSION", "5.131"),
        )
        vk = session.get_api()
        account_id = int(os.environ["VK_AD_ACCOUNT_ID"])

        # Upload image to VK
        photo_id = None
        if creative.image_url and os.path.exists(creative.image_url):
            upload_server = vk.ads.getUploadURL(account_id=account_id)["upload_url"]
            import requests

            with open(creative.image_url, "rb") as f:
                resp = requests.post(upload_server, files={"file": f})
            upload_data = resp.json()
            saved = vk.ads.uploadImage(
                account_id=account_id,
                **upload_data,
            )
            photo_id = saved.get("photo_id")

        ad_params = {
            "account_id": account_id,
            "data": [{
                "campaign_id": int(os.environ.get("VK_CAMPAIGN_ID", "0")),
                "ad_format": 9,  # Carousel / standard
                "cost_type": 0,  # CPM
                "cpm": 100,
                "title": (creative.headline or "")[:33],
                "description": (creative.body_copy or "")[:220],
                "link_url": os.environ.get("VK_LANDING_URL", ""),
                **({"photo_id": photo_id} if photo_id else {}),
            }],
        }

        result = vk.ads.createAds(**ad_params)
        ad_id = result[0].get("id")
        logger.info(f"[CREATIVE_FACTORY][VK] Created ad: {ad_id}")
        return str(ad_id) if ad_id else None

    def _deploy_linkedin(self, creative: Creative) -> str | None:
        """Deploy sponsored content to LinkedIn via REST API."""
        import httpx

        access_token = os.environ["LINKEDIN_ACCESS_TOKEN"]
        account_urn = os.environ["LINKEDIN_AD_ACCOUNT_URN"]

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "X-Restli-Protocol-Version": "2.0.0",
        }

        # Register image upload (if image available)
        image_urn = None
        if creative.image_url and os.path.exists(creative.image_url):
            reg_resp = httpx.post(
                "https://api.linkedin.com/v2/assets?action=registerUpload",
                headers=headers,
                json={
                    "registerUploadRequest": {
                        "owner": account_urn,
                        "recipes": ["urn:li:digitalmediaRecipe:feedshare-image"],
                        "serviceRelationships": [
                            {"identifier": "urn:li:userGeneratedContent", "relationshipType": "OWNER"}
                        ],
                    }
                },
            )
            if reg_resp.is_success:
                upload_data = reg_resp.json()
                upload_url = upload_data["value"]["uploadMechanism"][
                    "com.linkedin.digitalmedia.uploading.MediaUploadHttpRequest"
                ]["uploadUrl"]
                asset_urn = upload_data["value"]["asset"]

                with open(creative.image_url, "rb") as f:
                    httpx.put(upload_url, content=f.read(), headers={"Authorization": f"Bearer {access_token}"})

                image_urn = asset_urn

        # Create sponsored content
        content_resp = httpx.post(
            "https://api.linkedin.com/v2/shares",
            headers=headers,
            json={
                "owner": account_urn,
                "text": {"text": creative.body_copy or creative.headline or ""},
                "content": {
                    "contentEntities": [{
                        "entityLocation": os.environ.get("LINKEDIN_LANDING_URL", ""),
                        "thumbnails": [{"resolvedUrl": image_urn}] if image_urn else [],
                    }],
                    "title": creative.headline or "",
                },
                "distribution": {"linkedInDistributionTarget": {"visibleToGuest": False}},
            },
        )

        if content_resp.is_success:
            share_id = content_resp.json().get("id")
            logger.info(f"[CREATIVE_FACTORY][LINKEDIN] Created share: {share_id}")
            return str(share_id)
        logger.error(f"[CREATIVE_FACTORY][LINKEDIN] Failed: {content_resp.text}")
        return None
