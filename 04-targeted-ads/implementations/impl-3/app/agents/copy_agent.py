"""Copy Agent — generates platform-specific ad copy from a creative direction."""
from __future__ import annotations

import json
import os
from typing import Any, Dict

from loguru import logger
from openai import OpenAI

from app.models import Brief


class CopyAgent:
    """Generates headlines, descriptions, and body copy for each platform/format."""

    def __init__(self):
        self.client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        self.model = os.environ.get("COPY_MODEL", "gpt-4.1-mini")

    def generate(
        self,
        brief: Brief,
        direction: Dict[str, Any],
        platform: str,
        fmt: Dict[str, Any],
    ) -> Dict[str, str]:
        """Generate copy for one creative direction + platform + format combination."""
        is_russian = brief.language in ("ru", "both")
        lang_instruction = (
            "Write all copy in Russian (Cyrillic script). Use professional B2B tone."
            if is_russian
            else "Write all copy in English. Use professional B2B tone."
        )

        platform_spec = self._platform_spec(platform, fmt)

        prompt = f"""You are a B2B ad copywriter for a marketing analytics company.

CREATIVE DIRECTION:
- Angle: {direction['angle']}
- Hook: {direction['hook']}
- Emotional angle: {direction.get('emotional_angle', 'trust')}

CAMPAIGN CONTEXT:
- ICP: {brief.icp}
- Offer: {brief.offer}
- KPI goal: {brief.kpi}
- Brand voice: {brief.brand_voice or "professional, data-driven, direct"}

PLATFORM: {platform.upper()} / {fmt['name']}
{platform_spec}

{lang_instruction}

Return a JSON object with these fields (all required unless noted):
{{
  "headline": "primary headline (follow length limit above)",
  "description": "secondary headline or subtext (if applicable)",
  "body_copy": "main ad body text (if applicable)",
  "cta": "call-to-action button text (short, imperative)"
}}

Return only valid JSON. No markdown. No extra explanation.
"""

        resp = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
        )
        try:
            return json.loads(resp.choices[0].message.content)
        except Exception as e:
            logger.error(f"[CREATIVE_FACTORY][COPY] Failed to parse copy JSON: {e}")
            return {"headline": direction["hook"][:40], "cta": "Learn More"}

    def _platform_spec(self, platform: str, fmt: Dict[str, Any]) -> str:
        if platform == "google":
            return (
                f"Generate {fmt.get('headlines', 15)} unique headlines (max {fmt.get('headline_limit', 30)} chars each) "
                f"and {fmt.get('descriptions', 4)} descriptions (max {fmt.get('desc_limit', 90)} chars each). "
                f"Return as: {{\"headlines\": [...], \"descriptions\": [...], \"cta\": \"...\"}}. "
                f"Do NOT return headline/description/body_copy — use the list format."
            )
        hl = fmt.get("headline_limit", 40)
        cp = fmt.get("copy_limit", 125)
        return f"Headline: max {hl} characters. Body copy: max {cp} characters."
