#!/usr/bin/env python3
"""
Load Company Knowledge Base into PostgreSQL
Run once after setup, then update as portfolio/services evolve
"""

import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

COMPANY_KB = [
    {
        "category": "bio",
        "title": "Company Overview",
        "content": """We are a B2B marketing analytics company helping growth-stage companies
measure and optimize their marketing ROI. Our team has 8+ years of experience building
marketing data infrastructure, attribution models, and BI dashboards for B2B companies.

Core expertise: multi-touch attribution, CAC/LTV analysis, marketing mix modeling,
campaign performance dashboards, data pipeline architecture for marketing data.""",
        "tags": ["overview", "bio", "expertise"],
    },
    {
        "category": "service",
        "title": "Marketing Attribution & ROI Measurement",
        "content": """We build multi-touch attribution models that show exactly which marketing
activities drive revenue. Typical engagement: 4–8 week project, Python/SQL-based model,
connected to your ad accounts (Google, Facebook, LinkedIn) and CRM.

Typical result: 25–35% reduction in CAC within 90 days by identifying wasteful spend.
Example: SaaS client reduced Google Ads spend 30% while maintaining lead volume by
reallocating to high-attribution channels.""",
        "tags": ["attribution", "ROI", "service"],
    },
    {
        "category": "service",
        "title": "Marketing BI Dashboard",
        "content": """We build consolidated marketing dashboards in Metabase, Power BI, or Tableau
that pull from all ad platforms, CRM, and website analytics in one view.

Typical timeline: 2–3 weeks. Stack: Python ETL + PostgreSQL/BigQuery + BI tool.
Result: Marketing team reduces time on manual reporting from 8h/week to 30 min/week.
Example: Fintech client replaced 5 separate ad platform dashboards with one unified view.""",
        "tags": ["dashboard", "BI", "reporting", "service"],
    },
    {
        "category": "service",
        "title": "Marketing Data Infrastructure",
        "content": """We design and implement the data infrastructure that makes marketing
analytics possible: event tracking setup (GA4, Segment, Mixpanel), data warehouse
schema design, ETL pipelines from ad platforms, and automated reporting.

Typical stack: Python, dbt, BigQuery or PostgreSQL, Airflow or Prefect.
For earlier-stage companies: Google Sheets + Python scripts + scheduled jobs.""",
        "tags": ["infrastructure", "data", "ETL", "service"],
    },
    {
        "category": "case_study",
        "title": "B2B SaaS: 32% CAC Reduction",
        "content": """Client: B2B SaaS company (Series A, $15M ARR) with disconnected attribution.
Problem: Could not identify which of 7 marketing channels drove qualified pipeline.
Solution: Built multi-touch attribution model + unified dashboard.
Result: Identified that LinkedIn drove 60% of closed deals (was getting 15% of budget).
Reallocated budget: CAC dropped 32% in 90 days. Client has since scaled LinkedIn spend 3x.""",
        "tags": ["SaaS", "attribution", "CAC", "case_study"],
    },
    {
        "category": "case_study",
        "title": "E-commerce: Marketing Data Warehouse",
        "content": """Client: E-commerce B2B marketplace (100 employees, $5M revenue).
Problem: 6 tools, no unified view. Marketing team spent 12h/week on manual reports.
Solution: Built PostgreSQL data warehouse pulling from Google Ads, Meta, Klaviyo, Shopify.
Built Metabase dashboard for CMO with 8 key metrics updated daily.
Result: Reporting time: 12h → 45min/week. CMO could make channel decisions daily vs monthly.""",
        "tags": ["e-commerce", "dashboard", "reporting", "case_study"],
    },
    {
        "category": "faq",
        "title": "Typical Engagement Structure",
        "content": """We work as specialist contractors for fixed-scope projects or on a retainer
for ongoing analytics work.

Fixed scope: 2–8 week projects. Discovery → Spec → Build → Handoff.
Retainer: Ongoing support, dashboard maintenance, new metric development.
Hourly: $75–150/hr depending on complexity.
Fixed: $2,500–$25,000 depending on scope.""",
        "tags": ["faq", "pricing", "engagement"],
    },
]


def load_kb():
    conn = psycopg2.connect(os.environ["DATABASE_URL"])
    loaded = 0
    try:
        with conn.cursor() as cur:
            for item in COMPANY_KB:
                cur.execute("""
                    INSERT INTO company_kb (category, title, content, tags)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (category, title) DO UPDATE SET
                        content = EXCLUDED.content,
                        tags = EXCLUDED.tags
                """, [item["category"], item["title"], item["content"], item.get("tags", [])])
                loaded += 1
            conn.commit()
    finally:
        conn.close()
    return loaded


if __name__ == "__main__":
    print("Loading company knowledge base...")
    count = load_kb()
    print(f"Loaded {count} KB entries into PostgreSQL")
    print("Update company-kb/services.yaml and case-studies.yaml and re-run to refresh")
