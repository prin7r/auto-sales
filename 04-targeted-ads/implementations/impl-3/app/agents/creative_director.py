"""Creative Director Agent — orchestrates the full creative pipeline."""
from __future__ import annotations

import json
import os
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List

from loguru import logger
from openai import OpenAI
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models import Brief, Creative, CreativeDirection, CompetitiveIntel
from app.agents.copy_agent import CopyAgent
from app.agents.image_agent import ImageAgent
from app.services.drive import DriveService

DATABASE_URL = os.environ["DATABASE_URL"]
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
Session = sessionmaker(bind=engine)

# Platform-specific format specs
PLATFORM_FORMATS = {
    "meta": [
        {"name": "square", "size": (1080, 1080), "copy_limit": 125, "headline_limit": 40},
        {"name": "landscape", "size": (1200, 628), "copy_limit": 125, "headline_limit": 40},
        {"name": "story", "size": (1080, 1920), "copy_limit": 90, "headline_limit": 40},
    ],
    "google": [
        {"name": "RSA", "size": None, "headlines": 15, "descriptions": 4,
         "headline_limit": 30, "desc_limit": 90},
    ],
    "vk": [
        {"name": "standard", "size": (1080, 607), "copy_limit": 220, "headline_limit": 33},
    ],
    "linkedin": [
        {"name": "landscape", "size": (1200, 627), "copy_limit": 150, "headline_limit": 70},
    ],
}


class CreativeDirectorAgent:
    """Orchestrates the full creative pipeline from brief to staged creatives."""

    def __init__(self):
        self.client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        self.model = os.environ.get("CREATIVE_DIRECTOR_MODEL", "gpt-4.1")
        self.copy_agent = CopyAgent()
        self.image_agent = ImageAgent()
        self.drive = DriveService()

    def run(self, brief_id: str):
        with Session() as db:
            brief = db.query(Brief).filter(Brief.id == brief_id).first()
            if not brief:
                logger.error(f"[CREATIVE_FACTORY] Brief {brief_id} not found")
                return

            brief.status = "generating"
            db.commit()

            # 1. Load latest competitive intel
            intel = (
                db.query(CompetitiveIntel)
                .order_by(CompetitiveIntel.created_at.desc())
                .first()
            )
            intel_context = intel.summary_text if intel else "No competitive intel available yet."

            # 2. Generate creative directions
            logger.info(f"[CREATIVE_FACTORY] Generating directions for brief {brief_id}")
            directions = self._generate_directions(brief, intel_context)

            # 3. Save directions to DB
            db_directions = []
            for i, d in enumerate(directions, 1):
                direction = CreativeDirection(
                    brief_id=brief.id,
                    direction_index=i,
                    angle=d["angle"],
                    hook=d["hook"],
                    emotional_angle=d.get("emotional_angle"),
                    recommended_format=d.get("recommended_format"),
                )
                db.add(direction)
                db_directions.append(direction)
            db.commit()

            # 4. Create Google Drive staging folder
            drive_folder_url = self.drive.create_brief_folder(str(brief_id))
            brief.drive_folder_url = drive_folder_url
            db.commit()

            # 5. Generate creatives for each direction × platform
            for direction, db_dir in zip(directions, db_directions):
                for platform in brief.platforms:
                    formats = PLATFORM_FORMATS.get(platform, [])
                    for fmt in formats:
                        creative = self._generate_creative(brief, direction, platform, fmt, db_dir)
                        if creative:
                            db.add(creative)

            db.commit()

            # 6. Update brief status to staged
            brief.status = "staged"
            db.commit()
            logger.info(f"[CREATIVE_FACTORY] Brief {brief_id} staged — awaiting approval")

            # 7. Send Telegram approval notification
            self._notify_approval(brief, drive_folder_url)

    def _generate_directions(
        self, brief: Brief, intel_context: str
    ) -> List[Dict[str, Any]]:
        """Ask Creative Director model to produce 3–5 creative directions."""
        prompt = f"""You are an expert B2B advertising creative director for a marketing analytics company.

CAMPAIGN BRIEF:
- ICP: {brief.icp}
- Offer: {brief.offer}
- KPI: {brief.kpi}
- Platforms: {", ".join(brief.platforms)}
- Language: {brief.language}
- Brand voice: {brief.brand_voice or "professional, data-driven, direct"}

COMPETITIVE INTELLIGENCE (latest weekly report):
{intel_context}

Generate exactly 4 creative directions. Each direction must be differentiated by angle.

Return a JSON array with this structure:
[
  {{
    "angle": "short angle name",
    "hook": "the opening hook or headline concept (1–2 sentences)",
    "emotional_angle": "primary emotion this triggers (fear, curiosity, FOMO, trust, etc.)",
    "recommended_format": "best performing format for this angle (image | carousel | video | RSA)"
  }}
]

Return only valid JSON. No markdown.
"""
        resp = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
        )
        raw = resp.choices[0].message.content
        parsed = json.loads(raw)
        # Handle both {"directions": [...]} and [...]
        if isinstance(parsed, list):
            return parsed
        return parsed.get("directions", parsed.get("creative_directions", []))

    def _generate_creative(
        self,
        brief: Brief,
        direction: Dict[str, Any],
        platform: str,
        fmt: Dict[str, Any],
        db_direction: CreativeDirection,
    ) -> Creative | None:
        """Generate a single creative: copy + image for one platform/format."""
        try:
            # Generate copy
            copy = self.copy_agent.generate(
                brief=brief,
                direction=direction,
                platform=platform,
                fmt=fmt,
            )

            # Generate image (not for Google RSA text-only)
            image_url = None
            image_prompt = None
            if fmt.get("size") is not None:
                image_prompt, image_url = self.image_agent.generate(
                    brief=brief,
                    direction=direction,
                    platform=platform,
                    size=fmt["size"],
                )

            # Upload image to Drive staging
            drive_file_id = None
            if image_url:
                drive_file_id = self.drive.upload_image(
                    image_url=image_url,
                    folder_url=brief.drive_folder_url or "",
                    filename=f"{platform}_{fmt['name']}_{db_direction.direction_index}.png",
                )

            return Creative(
                brief_id=brief.id,
                direction_id=db_direction.id,
                platform=platform,
                format=fmt["name"],
                headline=copy.get("headline"),
                description=copy.get("description"),
                body_copy=copy.get("body_copy"),
                cta=copy.get("cta"),
                image_prompt=image_prompt,
                image_url=image_url,
                drive_file_id=drive_file_id,
                status="staged",
            )
        except Exception as e:
            logger.error(f"[CREATIVE_FACTORY] Failed to generate creative for {platform}/{fmt['name']}: {e}")
            return None

    def _notify_approval(self, brief: Brief, drive_folder_url: str):
        """Send Telegram notification to approval channel."""
        try:
            import httpx
            bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
            channel_id = os.environ.get("TELEGRAM_APPROVAL_CHANNEL_ID")
            if not bot_token or not channel_id:
                return

            text = (
                f"🎨 *Creative batch ready for approval*\n\n"
                f"Brief ID: `{brief.id}`\n"
                f"ICP: {brief.icp[:80]}...\n"
                f"Platforms: {', '.join(brief.platforms)}\n"
                f"Language: {brief.language}\n\n"
                f"📁 [View in Google Drive]({drive_folder_url})\n\n"
                f"Approve: `POST /api/briefs/{brief.id}/approve`\n"
                f"Reject: `POST /api/briefs/{brief.id}/reject`"
            )

            httpx.post(
                f"https://api.telegram.org/bot{bot_token}/sendMessage",
                json={"chat_id": channel_id, "text": text, "parse_mode": "Markdown"},
                timeout=10,
            )
        except Exception as e:
            logger.warning(f"[CREATIVE_FACTORY] Telegram notification failed: {e}")
