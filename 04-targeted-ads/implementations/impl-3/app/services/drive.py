"""Google Drive service — upload staging creatives and manage creative library."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from loguru import logger

SCOPES = ["https://www.googleapis.com/auth/drive"]


class DriveService:
    """Handles Google Drive operations: folder creation, file upload, link retrieval."""

    def __init__(self):
        sa_json = os.environ.get("GOOGLE_SERVICE_ACCOUNT_JSON", "/run/secrets/google_sa.json")
        creds = Credentials.from_service_account_file(sa_json, scopes=SCOPES)
        self.service = build("drive", "v3", credentials=creds)
        self.staging_folder_id = os.environ.get("GOOGLE_DRIVE_STAGING_FOLDER_ID", "")

    def create_brief_folder(self, brief_id: str) -> str:
        """Create a subfolder in the staging folder for this brief. Returns web URL."""
        if not self.staging_folder_id:
            logger.warning("[CREATIVE_FACTORY][DRIVE] GOOGLE_DRIVE_STAGING_FOLDER_ID not set")
            return ""

        folder_meta = {
            "name": f"Brief_{brief_id[:8]}",
            "mimeType": "application/vnd.google-apps.folder",
            "parents": [self.staging_folder_id],
        }
        folder = self.service.files().create(body=folder_meta, fields="id,webViewLink").execute()
        folder_id = folder["id"]

        # Make viewable by anyone with link
        self.service.permissions().create(
            fileId=folder_id,
            body={"type": "anyone", "role": "reader"},
        ).execute()

        url = folder.get("webViewLink", f"https://drive.google.com/drive/folders/{folder_id}")
        logger.info(f"[CREATIVE_FACTORY][DRIVE] Created folder: {url}")
        return url

    def upload_image(self, image_url: str, folder_url: str, filename: str) -> str:
        """
        Upload a local image file to Drive staging folder.
        image_url here is a local file path (stored by ImageAgent).
        Returns Drive file ID.
        """
        if not self.staging_folder_id:
            return ""

        # Extract folder ID from URL or use default
        folder_id = self._extract_folder_id(folder_url) or self.staging_folder_id

        if not os.path.exists(image_url):
            logger.warning(f"[CREATIVE_FACTORY][DRIVE] File not found: {image_url}")
            return ""

        file_meta = {"name": filename, "parents": [folder_id]}
        media = MediaFileUpload(image_url, mimetype="image/png")
        file = (
            self.service.files()
            .create(body=file_meta, media_body=media, fields="id")
            .execute()
        )
        return file.get("id", "")

    def _extract_folder_id(self, folder_url: str) -> Optional[str]:
        """Extract folder ID from Google Drive web URL."""
        if not folder_url:
            return None
        # URL pattern: https://drive.google.com/drive/folders/FOLDER_ID
        if "/folders/" in folder_url:
            return folder_url.split("/folders/")[-1].split("?")[0]
        return None
