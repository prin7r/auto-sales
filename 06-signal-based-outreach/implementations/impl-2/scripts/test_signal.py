"""
Test champion signal processing locally.
Usage: python scripts/test_signal.py --contact="John Smith" --new-company="NewCorp"
"""
import argparse
import asyncio
import json
import sys
import os
import uuid

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import httpx
from src.config import get_settings

settings = get_settings()


def build_test_payload(contact_name: str, new_company: str, new_role: str, language: str) -> dict:
    """Build a synthetic LeadIQ job change payload."""
    first, *rest = contact_name.split()
    last = " ".join(rest) if rest else ""

    # Determine previous company from contact name for testing
    domain = new_company.lower().replace(" ", "") + (".ru" if language == "ru" else ".com")

    return {
        "event_id": str(uuid.uuid4()),
        "person": {
            "full_name": contact_name,
            "first_name": first,
            "last_name": last,
            "email": f"{first.lower()}.{last.lower()}@{domain}" if last else f"{first.lower()}@{domain}",
            "linkedin_url": f"https://linkedin.com/in/{first.lower()}-{last.lower()}-test",
        },
        "previous_job": {
            "company_name": "OldCompany Ltd",
            "title": "Marketing Manager",
        },
        "new_job": {
            "company_name": new_company,
            "company_domain": domain,
            "title": new_role,
        },
    }


async def test_signal(
    contact_name: str,
    new_company: str,
    new_role: str,
    language: str,
    base_url: str,
    seed_contact: bool,
) -> None:
    payload = build_test_payload(contact_name, new_company, new_role, language)

    print(f"Test Signal:")
    print(f"  Contact: {contact_name}")
    print(f"  New company: {new_company}")
    print(f"  New role: {new_role}")
    print(f"  Simulated email: {payload['person']['email']}")
    print()

    if seed_contact:
        # Insert test contact into DB so the handler can find it
        print("Seeding test contact into DB...")
        import asyncpg
        pool = await asyncpg.create_pool(dsn=settings.database_url, min_size=1, max_size=2)
        async with pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO monitored_contacts (
                    full_name, email, linkedin_url, relationship_tier, language
                ) VALUES ($1, $2, $3, 'lost_deal', $4)
                ON CONFLICT DO NOTHING
                """,
                contact_name,
                payload["person"]["email"],
                payload["person"]["linkedin_url"],
                language,
            )
        await pool.close()
        print("  Contact seeded as 'lost_deal' tier.")
        print()

    # Send webhook to test endpoint
    url = f"{base_url}/webhook/leadiq/test"
    print(f"Sending to: {url}")
    print(f"Payload: {json.dumps(payload, ensure_ascii=False, indent=2)}")
    print()

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(url, json=payload)
        print(f"Response status: {resp.status_code}")
        print(f"Response body: {json.dumps(resp.json(), ensure_ascii=False, indent=2)}")


async def main():
    parser = argparse.ArgumentParser(description="Test champion signal processing")
    parser.add_argument("--contact", default="Иван Петров", help="Full name of the contact")
    parser.add_argument("--new-company", default="TechCorp", help="New company name")
    parser.add_argument("--new-role", default="Head of Marketing", help="New job title")
    parser.add_argument("--language", default="ru", choices=["ru", "en"])
    parser.add_argument("--base-url", default=f"http://localhost:{settings.app_port}")
    parser.add_argument("--seed-contact", action="store_true", help="Auto-insert contact into DB")
    args = parser.parse_args()

    await test_signal(
        contact_name=args.contact,
        new_company=args.new_company,
        new_role=args.new_role,
        language=args.language,
        base_url=args.base_url,
        seed_contact=args.seed_contact,
    )


if __name__ == "__main__":
    asyncio.run(main())
