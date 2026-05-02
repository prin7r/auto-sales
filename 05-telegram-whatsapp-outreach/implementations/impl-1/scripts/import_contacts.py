#!/usr/bin/env python3
"""
Import existing contacts into Kommo CRM from CSV.

Usage:
  python scripts/import_contacts.py contacts.csv

CSV format:
  name,phone,email,company,telegram_username

This script:
  1. Reads CSV
  2. Creates Kommo contacts
  3. Creates deals in pipeline stage "New"
  4. Enrolls in BotHelp welcome sequence if Telegram username provided
"""
import asyncio
import csv
import sys
import os
from pathlib import Path

# Add parent to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.kommo import KommoClient
from app.services.bothelp import BotHelpClient
from app.core.config import get_settings
import structlog

logger = structlog.get_logger(__name__)
settings = get_settings()


async def import_csv(filepath: str) -> dict:
    kommo = KommoClient()
    bothelp = BotHelpClient()

    stats = {"created": 0, "skipped": 0, "errors": 0, "enrolled": 0}

    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            name = (row.get("name") or "").strip()
            phone = (row.get("phone") or "").strip()
            email = (row.get("email") or "").strip()
            company = (row.get("company") or "").strip()
            tg_username = (row.get("telegram_username") or "").strip().lstrip("@")

            if not name and not phone:
                stats["skipped"] += 1
                continue

            try:
                # Create contact
                contact = await kommo.create_contact(
                    name=name or phone,
                    phone=phone or None,
                    email=email or None,
                    company=company or None,
                )
                contact_id = contact.get("id")
                if not contact_id:
                    stats["errors"] += 1
                    continue

                # Create deal
                deal = await kommo.create_deal(
                    contact_id=contact_id,
                    name=f"{name or phone} — {company or 'Import'}",
                )
                stats["created"] += 1

                # Enroll in BotHelp welcome sequence
                if tg_username and settings.bothelp_sequence_welcome:
                    try:
                        await bothelp.subscribe_to_sequence(
                            telegram_user_id=tg_username,
                            sequence_id=settings.bothelp_sequence_welcome,
                        )
                        stats["enrolled"] += 1
                    except Exception as e:
                        logger.warning("bothelp.enroll.error", tg=tg_username, error=str(e))

                if (i + 1) % 10 == 0:
                    print(f"Processed {i + 1} rows...")

            except Exception as e:
                logger.error("import.row.error", row=row, error=str(e))
                stats["errors"] += 1

    return stats


def main():
    if len(sys.argv) < 2:
        print("Usage: python import_contacts.py <contacts.csv>")
        sys.exit(1)

    filepath = sys.argv[1]
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        sys.exit(1)

    print(f"Importing from: {filepath}")
    stats = asyncio.run(import_csv(filepath))
    print(f"\nDone!")
    print(f"  Created: {stats['created']}")
    print(f"  Enrolled in drip: {stats['enrolled']}")
    print(f"  Skipped: {stats['skipped']}")
    print(f"  Errors: {stats['errors']}")


if __name__ == "__main__":
    main()
