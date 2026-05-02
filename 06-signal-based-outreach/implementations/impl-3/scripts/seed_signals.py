#!/usr/bin/env python3
"""Seed test signal events for development and testing."""
import json
import sys
import httpx

BASE_URL = "http://localhost:8000"

TEST_SIGNALS = [
    {
        "signal_type": "hiring",
        "company_name": "ТехноМаркет",
        "company_domain": "technomarket.ru",
        "company_size": "51–200",
        "industry": "E-commerce",
        "country": "RU",
        "signal_detail": "Нанимают аналитика по маркетинговым данным и руководителя по digital-маркетингу",
        "source": "hhru",
        "contact_name": "Мария Петрова",
        "contact_title": "Директор по маркетингу",
        "contact_email": "m.petrova@technomarket.ru",
        "language": "ru",
        "relationship_tier": "cold",
    },
    {
        "signal_type": "champion_job_change",
        "company_name": "GrowthSaaS",
        "company_domain": "growthsaas.com",
        "company_size": "51–200",
        "industry": "SaaS",
        "country": "US",
        "signal_detail": "Alex Johnson (former customer at PrevCo) just became Head of Marketing at GrowthSaaS",
        "source": "leadiq",
        "contact_name": "Alex Johnson",
        "contact_title": "Head of Marketing",
        "contact_email": "alex.johnson@growthsaas.com",
        "contact_linkedin": "https://linkedin.com/in/alexjohnson",
        "language": "en",
        "relationship_tier": "past_customer",
    },
    {
        "signal_type": "funding",
        "company_name": "BrandBoost",
        "company_domain": "brandboost.io",
        "company_size": "11–50",
        "industry": "Marketing Technology",
        "country": "DE",
        "signal_detail": "Raised €5M Series A — scaling marketing operations",
        "source": "crunchbase",
        "contact_name": "Nina Weber",
        "contact_title": "CMO",
        "contact_email": "nina@brandboost.io",
        "language": "en",
        "relationship_tier": "cold",
    },
]


def main():
    print(f"Seeding {len(TEST_SIGNALS)} test signals to {BASE_URL}...")
    for signal in TEST_SIGNALS:
        resp = httpx.post(f"{BASE_URL}/api/signals", json=signal, timeout=30)
        if resp.is_success:
            data = resp.json()
            print(f"  ✓ Created signal {data['id']} — {signal['signal_type']} for {signal['company_name']}")
        else:
            print(f"  ✗ Failed for {signal['company_name']}: {resp.status_code} {resp.text}")

    print("\nCheck sequence generation:")
    print(f"  curl {BASE_URL}/api/sequences")


if __name__ == "__main__":
    main()
