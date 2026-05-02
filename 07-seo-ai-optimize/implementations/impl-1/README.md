# Impl-1: Dual-Market Yandex+Google SEO Stack

**Channel:** 07 — SEO + AI Content Optimization  
**Type:** Parallel dual-market SEO automation (Russian-first)  
**Score:** 7.75 (TOP 1)

## What This Builds

A parallel SEO pipeline that produces Russian-language content for Yandex and English content for Google from a unified keyword queue. Yandex requires genuinely useful, long-form (1,500+ words) Russian-language prose with behavioral signals — this is not translation, it's separate generation using YandexGPT 5. Google gets Claude-generated E-E-A-T optimized content with answer-first intros for GEO/AI overview citations.

Both pipelines publish to separate WordPress instances (RU + EN) with automatic IndexNow submission, Yandex Webmaster API integration, and SE Ranking dual-market dashboards.

## Stack

| Layer | Tool |
|-------|------|
| Orchestration | n8n (self-hosted via Docker) |
| Russian keyword research | Keys.so API + Yandex.Wordstat |
| Global keyword research | DataForSEO API |
| Rank tracking | SE Ranking (Yandex + Google) |
| AI: English content | Claude Sonnet (Anthropic API) |
| AI: Russian content | YandexGPT 5 API |
| CMS (x2) | WordPress (RU instance + EN instance) |
| Indexing | IndexNow API |
| Analytics | Yandex Metrica + GA4 |
| Monitoring | Telegram Bot |

## Monthly Cost

| Item | Cost |
|------|------|
| DataForSEO API | $100–200 |
| Keys.so API | $50 |
| SE Ranking (Yandex plan) | $44 |
| Topvisor | $30 |
| Claude Sonnet API | $100 |
| YandexGPT 5 API | $30–50 |
| n8n Cloud / self-hosted VPS | $50 |
| WordPress hosting x2 | $20 |
| **Total** | **$424–544/mo** |

*Note: Ahrefs Standard ($250/mo) is listed as optional — start without it for first 3 months.*

## Expected Results (Month 3–6)

- 8–12 articles/month (4–6 EN + 4–6 RU)
- First Yandex top-20 positions: Month 2–3
- First Google top-20 positions: Month 3–4
- Organic sessions by Month 6: 500–2,000 Yandex + 300–1,000 Google

## Directory Layout

```
impl-1/
├── README.md                         # this file
├── .env.example                      # all required env variables
├── docker-compose.yml                # n8n + optional WordPress
├── setup.sh                          # one-command setup
├── n8n/
│   └── workflow.json                 # complete n8n workflow (import this)
├── scripts/
│   ├── keyword_research.py           # DataForSEO + Keys.so keyword discovery
│   ├── content_generator_en.py       # Claude Sonnet English content generator
│   ├── content_generator_ru.py       # YandexGPT 5 Russian content generator
│   ├── wordpress_publisher.py        # WordPress REST API publisher (both sites)
│   ├── indexnow_submitter.py         # IndexNow + Yandex Webmaster submission
│   ├── se_ranking_reporter.py        # SE Ranking rank pull + Telegram report
│   └── requirements.txt
├── sql/
│   └── schema.sql                    # content queue + tracking DB
├── wordpress/
│   ├── yoast-schema-template.json    # JSON-LD schema templates
│   └── indexnow-key.txt             # IndexNow verification key (generate once)
└── prompts/
    ├── system_prompt_en.txt          # Claude system prompt (English SEO)
    └── system_prompt_ru.txt          # YandexGPT system prompt (Russian Yandex)
```

## Quick Start

```bash
# 1. Configure environment
cp .env.example .env
nano .env  # fill in all API keys

# 2. Start n8n + DB
docker compose up -d

# 3. Initialize database
docker compose exec postgres psql -U seo_tracker -d seo_tracker \
  -f /docker-entrypoint-initdb.d/01_schema.sql

# 4. Test keyword research
cd scripts && pip install -r requirements.txt
python keyword_research.py --test

# 5. Import n8n workflow
# Open http://localhost:5678
# Settings → Import from file → n8n/workflow.json

# 6. Configure WordPress sites
# EN: install IndexNow plugin + Yoast SEO + get REST API password
# RU: install IndexNow plugin + Yoast SEO + connect Yandex Webmaster
```

## Pipeline Flow

```
Monday 08:00 UTC — Weekly Keyword Discovery
        │
        ├─► DataForSEO: Google keyword clusters (EN)
        └─► Keys.so API: Yandex keyword clusters (RU)
                │
                ▼
        Unified Airtable/DB keyword queue
        (EN keyword ↔ RU keyword ↔ intent ↔ priority)
                │
Wednesday 08:00 UTC — Content Generation
                │
        ┌───────┴───────────────────────────────┐
        │                                       │
        ▼                                       ▼
  ENGLISH LANE                          RUSSIAN LANE
  DataForSEO SERP analysis              Keys.so competitor analysis
  Claude Sonnet:                        YandexGPT 5:
  - 2,000–2,500 words                  - 1,500+ words
  - Answer-first intro (GEO)           - Behavioral signal prose
  - FAQ sections (AEO)                 - Trust signals (rekvizity)
  - JSON-LD: Article + FAQPage         - JSON-LD: Article + FAQPage
  - Internal links                     - Internal links
        │                                       │
        ▼                                       ▼
  Human review gate                     Human review gate
  (Telegram: APPROVE/REJECT)            (Telegram: APPROVE/REJECT)
        │                                       │
        ▼                                       ▼
  WordPress EN                          WordPress RU
  + IndexNow                            + IndexNow + Yandex Webmaster API
  + Google Search Console               + Yandex Metrica tracking
        │                                       │
        └───────────────┬───────────────────────┘
                        │
                SE Ranking: dual rank tracking dashboard
                Weekly Telegram report: Yandex + Google rankings
```
