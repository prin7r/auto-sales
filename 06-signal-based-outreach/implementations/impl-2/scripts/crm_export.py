"""
CRM Contact Export — exports and tags contacts from HubSpot or Kommo.
Usage:
  python scripts/crm_export.py --crm=hubspot --output=contacts.csv
  python scripts/crm_export.py --crm=kommo --output=contacts.csv
"""
import argparse
import csv
import sys
import os
import asyncio
import httpx
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from src.config import get_settings

settings = get_settings()

# Map HubSpot lifecycle stages to our relationship tiers
HUBSPOT_TIER_MAP = {
    "customer": "past_customer",
    "opportunity": "lost_deal",
    "salesqualifiedlead": "engaged_prospect",
    "marketingqualifiedlead": "engaged_prospect",
    "lead": "cold_contact",
    "subscriber": "cold_contact",
}


async def export_hubspot(output_path: str) -> int:
    """Export contacts from HubSpot with lifecycle stage."""
    if not settings.hubspot_access_token:
        print("ERROR: HUBSPOT_ACCESS_TOKEN not configured")
        return 0

    headers = {
        "Authorization": f"Bearer {settings.hubspot_access_token}",
        "Content-Type": "application/json",
    }

    properties = [
        "firstname", "lastname", "email", "phone",
        "jobtitle", "company", "linkedinbio",
        "lifecyclestage", "hs_lead_status", "notes_last_contacted",
    ]

    contacts = []
    after = None

    print("Fetching contacts from HubSpot...")
    async with httpx.AsyncClient(timeout=30) as client:
        while True:
            params = {
                "limit": 100,
                "properties": ",".join(properties),
            }
            if after:
                params["after"] = after

            resp = await client.get(
                "https://api.hubapi.com/crm/v3/objects/contacts",
                headers=headers,
                params=params,
            )
            if resp.status_code != 200:
                print(f"ERROR: HubSpot API returned {resp.status_code}")
                break

            data = resp.json()
            results = data.get("results", [])
            contacts.extend(results)
            print(f"  Fetched {len(contacts)} contacts...")

            paging = data.get("paging", {})
            next_page = paging.get("next", {})
            after = next_page.get("after")
            if not after:
                break

    # Write CSV
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "full_name", "email", "phone", "linkedin_url",
            "previous_company", "previous_role", "relationship_tier", "language",
            "crm_contact_id",
        ])
        writer.writeheader()

        for contact in contacts:
            props = contact.get("properties", {})
            lifecycle = props.get("lifecyclestage", "lead").lower()
            tier = HUBSPOT_TIER_MAP.get(lifecycle, "cold_contact")

            # Only export if they have engagement (skip pure subscribers)
            if tier == "cold_contact" and lifecycle == "subscriber":
                continue

            first_name = props.get("firstname", "")
            last_name = props.get("lastname", "")
            full_name = f"{first_name} {last_name}".strip()

            if not full_name or not props.get("email"):
                continue

            # Detect language by email domain
            email = props.get("email", "")
            language = "ru" if (email.endswith(".ru") or ".ru." in email) else "en"

            writer.writerow({
                "full_name": full_name,
                "email": email,
                "phone": props.get("phone", ""),
                "linkedin_url": props.get("linkedinbio", ""),
                "previous_company": props.get("company", ""),
                "previous_role": props.get("jobtitle", ""),
                "relationship_tier": tier,
                "language": language,
                "crm_contact_id": contact["id"],
            })

    print(f"\nExported {len(contacts)} contacts to {output_path}")
    return len(contacts)


async def export_kommo(output_path: str) -> int:
    """Export contacts from Kommo CRM."""
    if not settings.kommo_access_token or not settings.kommo_base_url:
        print("ERROR: KOMMO credentials not configured")
        return 0

    headers = {
        "Authorization": f"Bearer {settings.kommo_access_token}",
        "Content-Type": "application/json",
    }

    contacts = []
    page = 1

    print("Fetching contacts from Kommo...")
    async with httpx.AsyncClient(timeout=30) as client:
        while True:
            resp = await client.get(
                f"{settings.kommo_base_url}/api/v4/contacts",
                headers=headers,
                params={"page": page, "limit": 250},
            )
            if resp.status_code == 204:
                break
            if resp.status_code != 200:
                print(f"ERROR: Kommo API returned {resp.status_code}")
                break

            data = resp.json()
            results = data.get("_embedded", {}).get("contacts", [])
            if not results:
                break
            contacts.extend(results)
            print(f"  Fetched {len(contacts)} contacts...")
            page += 1

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "full_name", "email", "phone", "linkedin_url",
            "previous_company", "previous_role", "relationship_tier", "language",
            "crm_contact_id",
        ])
        writer.writeheader()

        for contact in contacts:
            cf = {f["field_code"]: f["values"][0]["value"] for f in contact.get("custom_fields_values", []) if f.get("values")}

            full_name = f"{contact.get('first_name', '')} {contact.get('last_name', '')}".strip()
            email = cf.get("EMAIL", "")
            phone = cf.get("PHONE", "")

            if not full_name or not email:
                continue

            # Assign tier based on tags
            tags = [t["name"].lower() for t in contact.get("_embedded", {}).get("tags", [])]
            if "customer" in tags or "клиент" in tags:
                tier = "past_customer"
            elif "lost" in tags or "проигран" in tags:
                tier = "lost_deal"
            elif "demo" in tags or "демо" in tags:
                tier = "demo_attended"
            else:
                tier = "engaged_prospect"

            language = "ru" if phone.startswith("+7") or phone.startswith("7") or phone.startswith("8") else "en"

            writer.writerow({
                "full_name": full_name,
                "email": email,
                "phone": phone,
                "linkedin_url": cf.get("LINKEDIN", ""),
                "previous_company": cf.get("COMPANY", ""),
                "previous_role": cf.get("ROLE", ""),
                "relationship_tier": tier,
                "language": language,
                "crm_contact_id": str(contact["id"]),
            })

    print(f"\nExported {len(contacts)} contacts to {output_path}")
    return len(contacts)


async def main():
    parser = argparse.ArgumentParser(description="Export CRM contacts for champion monitoring")
    parser.add_argument("--crm", choices=["hubspot", "kommo"], required=True)
    parser.add_argument("--output", default="contacts.csv")
    args = parser.parse_args()

    if args.crm == "hubspot":
        count = await export_hubspot(args.output)
    else:
        count = await export_kommo(args.output)

    print(f"\nDone. {count} contacts exported to {args.output}")
    print(f"Next step: python scripts/seed_contacts.py --file={args.output}")


if __name__ == "__main__":
    asyncio.run(main())
