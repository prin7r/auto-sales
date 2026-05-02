"""
Seed monitored contacts from exported CSV into the database.
Usage: python scripts/seed_contacts.py --file=contacts.csv
"""
import argparse
import csv
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import asyncpg
from src.config import get_settings

settings = get_settings()


async def seed_contacts(csv_path: str) -> None:
    pool = await asyncpg.create_pool(dsn=settings.database_url, min_size=1, max_size=5)

    inserted = 0
    skipped = 0
    errors = 0

    with open(csv_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    print(f"Processing {len(rows)} contacts from {csv_path}...")

    async with pool.acquire() as conn:
        for row in rows:
            full_name = row.get("full_name", "").strip()
            email = row.get("email", "").strip().lower()

            if not full_name:
                skipped += 1
                continue

            try:
                await conn.execute(
                    """
                    INSERT INTO monitored_contacts (
                        full_name, email, phone, linkedin_url,
                        previous_company, previous_role,
                        relationship_tier, language, crm_contact_id
                    ) VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9)
                    ON CONFLICT DO NOTHING
                    """,
                    full_name,
                    email or None,
                    row.get("phone") or None,
                    row.get("linkedin_url") or None,
                    row.get("previous_company") or None,
                    row.get("previous_role") or None,
                    row.get("relationship_tier", "cold_contact"),
                    row.get("language", "ru"),
                    row.get("crm_contact_id") or None,
                )
                inserted += 1
            except Exception as exc:
                print(f"  ERROR inserting {full_name}: {exc}")
                errors += 1

    await pool.close()

    print(f"\nDone:")
    print(f"  Inserted: {inserted}")
    print(f"  Skipped:  {skipped}")
    print(f"  Errors:   {errors}")
    print(f"\nTotal contacts now being monitored: {inserted}")
    print("\nNext step: configure LeadIQ to monitor these LinkedIn profiles.")
    print("  Go to LeadIQ → Lists → Import → paste LinkedIn URLs from contacts.")


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", default="contacts.csv")
    args = parser.parse_args()

    if not os.path.exists(args.file):
        print(f"ERROR: File not found: {args.file}")
        sys.exit(1)

    await seed_contacts(args.file)


if __name__ == "__main__":
    asyncio.run(main())
