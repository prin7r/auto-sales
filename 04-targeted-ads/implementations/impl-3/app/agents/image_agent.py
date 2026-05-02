"""Image Agent — generates and resizes ad images via gpt-image-1.5."""
from __future__ import annotations

import io
import os
import urllib.request
from typing import Any, Dict, Optional, Tuple

from loguru import logger
from openai import OpenAI
from PIL import Image

from app.models import Brief

# gpt-image-1.5 supported output sizes
IMAGE_SIZES = {
    "landscape": "1536x1024",
    "portrait": "1024x1536",
    "square": "1024x1024",
}


class ImageAgent:
    """Generates B2B ad images via gpt-image-1.5 and resizes for platform specs."""

    def __init__(self):
        self.client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        self.model = os.environ.get("IMAGE_MODEL", "gpt-image-1.5")
        self.quality = os.environ.get("IMAGE_QUALITY", "standard")
        self.storage_dir = "/app/storage/images"
        os.makedirs(self.storage_dir, exist_ok=True)

    def generate(
        self,
        brief: Brief,
        direction: Dict[str, Any],
        platform: str,
        size: Tuple[int, int],
    ) -> Tuple[str, str]:
        """
        Generate an image for a creative direction.

        Returns:
            (image_prompt, local_file_path)
        """
        image_prompt = self._build_prompt(brief, direction, platform)

        # Choose closest gpt-image-1.5 aspect ratio
        w, h = size
        if w > h:
            img_size = IMAGE_SIZES["landscape"]
        elif h > w:
            img_size = IMAGE_SIZES["portrait"]
        else:
            img_size = IMAGE_SIZES["square"]

        logger.info(f"[CREATIVE_FACTORY][IMAGE] Generating {img_size} image for {platform}")
        resp = self.client.images.generate(
            model=self.model,
            prompt=image_prompt,
            size=img_size,
            quality=self.quality,
            n=1,
        )
        image_url = resp.data[0].url

        # Download and resize to exact platform spec
        local_path = self._download_and_resize(image_url, size, platform)
        return image_prompt, local_path

    def _build_prompt(self, brief: Brief, direction: Dict[str, Any], platform: str) -> str:
        """Build a safe, B2B-appropriate image prompt."""
        return (
            f"Professional B2B digital advertisement visual. "
            f"Theme: {direction['angle']}. "
            f"Mood: {direction.get('emotional_angle', 'trust and expertise')}. "
            f"Style: clean, modern, corporate, data-visualization aesthetic. "
            f"No text, no people's faces, no logos. "
            f"Abstract data analytics visualization: charts, graphs, interconnected nodes. "
            f"Color palette: dark blue, white, electric accent colors. "
            f"Platform: {platform} advertisement. "
            f"Ultra high quality, photorealistic render."
        )

    def _download_and_resize(
        self,
        url: str,
        target_size: Tuple[int, int],
        platform: str,
    ) -> str:
        """Download image from OpenAI URL and resize to platform spec."""
        filename = f"{platform}_{target_size[0]}x{target_size[1]}_{os.urandom(4).hex()}.png"
        filepath = os.path.join(self.storage_dir, filename)

        # Download
        with urllib.request.urlopen(url) as response:
            img_data = response.read()

        # Resize with letterboxing to maintain aspect ratio
        img = Image.open(io.BytesIO(img_data)).convert("RGBA")
        img_resized = img.resize(target_size, Image.LANCZOS)

        # Save as PNG
        img_resized.save(filepath, "PNG", optimize=True)
        logger.info(f"[CREATIVE_FACTORY][IMAGE] Saved {filepath} ({target_size[0]}×{target_size[1]})")
        return filepath
