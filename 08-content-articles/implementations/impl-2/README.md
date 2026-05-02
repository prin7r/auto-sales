# V5: Russian-First Multi-Platform Stack — Content Articles Implementation

**Channel:** 08 — Content Articles  
**Variant:** V5 Russian-First Multi-Platform Stack (Score: 7.50, Rank 2)  
**Monthly cost:** $180–230/mo at full operation  
**Setup time:** 2 weeks to first published article  
**Automation level:** 65%

---

## What This Builds

A content production and distribution pipeline purpose-built for Russian B2B audiences:

1. **Russian content generation** — YandexGPT 5 primary draft + Claude Sonnet expert analysis layer
2. **Trust signal injection** — Named case studies, rekvizity, industry-specific data (human 20-min step)
3. **Automated Russian distribution** — WordPress RU → Dzen (RSS), VK API, Telegram channel
4. **Manual queue for Habr/VC.ru** — AI formats articles, human pastes (15 min/article)
5. **Global syndication** — Claude adapts Russian articles to English → WordPress EN → Medium

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│  PHASE 1: RUSSIAN INTELLIGENCE (weekly)                              │
│  Keys.so + Yandex.Wordstat → topic queue in Airtable                │
│  Spark.ru + Habr monitoring → trending hooks                        │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────────┐
│  PHASE 2: CONTENT GENERATION                                         │
│  YandexGPT 5 → Russian draft (1,500–3,000w)                         │
│  Claude Sonnet → expert analysis layer (frameworks + citations)     │
│  Human trust signal injection (20 min): named clients, rekvizity    │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────────┐
│  PHASE 3: RUSSIAN PLATFORM DISTRIBUTION (automated)                  │
│  WordPress RU → Dzen RSS bridge (automatic 24-48h sync)             │
│  n8n → Telegram Bot API → company channel (teaser + link)           │
│  n8n → VK API → company page (formatted excerpt)                    │
│  Airtable manual queue → Habr + VC.ru (human 15 min/article)       │
│  Airtable manual queue → Spark.ru (monthly)                         │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────────┐
│  PHASE 4: GLOBAL SYNDICATION                                         │
│  Claude → English adaptation (rewrite for global audience)           │
│  WordPress EN → published                                            │
│  Medium → canonical syndication (canonical link to WP EN)           │
│  Human LinkedIn post (personal brand, 1 of 4 articles/month)        │
└──────────────────────────────────────────────────────────────────────┘
```

---

## File Structure

```
impl-2/
├── README.md                          # This file
├── .env.example                       # All required environment variables
├── docker-compose.yml                 # n8n + PostgreSQL
├── requirements.txt                   # Python dependencies
├── schemas/
│   └── russian_stack.sql             # PostgreSQL schema (topics, articles, distribution)
├── n8n-workflows/
│   ├── topic-discovery.json           # Keys.so + Wordstat → Airtable topic queue
│   ├── content-generation.json        # YandexGPT + Claude → article draft
│   ├── russian-distribution.json      # VK + Telegram + manual queue trigger
│   └── global-syndication.json        # English adaptation + WordPress EN + Medium
├── scripts/
│   ├── yandex_gpt.py                  # YandexGPT 5 API client (draft generation)
│   ├── content_enhancer.py            # Claude expert analysis layer
│   ├── trust_signal_injector.py       # Trust signal checklist + validation
│   ├── wordpress_publisher.py         # Dual WordPress (RU + EN) publishing
│   ├── vk_publisher.py                # VK API automated posting
│   ├── telegram_channel.py            # Telegram channel posting
│   ├── medium_syndicator.py           # Medium canonical syndication
│   ├── manual_queue.py                # Airtable manual queue (Habr/VC.ru)
│   ├── topic_research.py              # Keys.so + Wordstat topic discovery
│   └── pipeline.py                    # Full pipeline orchestrator
├── prompts/
│   ├── yandex_gpt_system.txt          # YandexGPT 5 system prompt (Russian)
│   ├── claude_expert_layer.txt        # Claude expert analysis prompt
│   ├── english_adaptation.txt         # Claude English rewrite prompt
│   ├── vk_excerpt.txt                 # VK excerpt generation prompt
│   └── telegram_teaser.txt            # Telegram teaser prompt
└── setup/
    ├── install.sh                     # One-command setup
    └── validate.sh                    # Validate all API connections
```

---

## Quick Start

### Prerequisites

- Docker + Docker Compose
- Python 3.12+
- All API keys in `.env` (see `.env.example`)
- YandexGPT 5 API access (via Yandex Cloud — see setup below)

### 1. Configure environment

```bash
cd /path/to/impl-2
cp .env.example .env
# Edit .env with your API keys
```

### 2. Start infrastructure

```bash
docker compose up -d
```

n8n available at http://localhost:5678

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4. Initialize database

```bash
docker compose exec postgres psql -U russia -d russian_stack -f /schemas/russian_stack.sql
```

### 5. Import n8n workflows

```bash
./setup/install.sh
```

### 6. Validate all connections

```bash
./setup/validate.sh
```

### 7. Run first article through full pipeline

```bash
# Discover topics first
python scripts/topic_research.py --populate-queue

# Generate article from topic ID
python scripts/pipeline.py --topic-id 1 --dry-run

# Full run (requires human trust signal step)
python scripts/pipeline.py --topic-id 1
```

---

## Deployment Timeline

| Week | Action |
|------|--------|
| Week 1 | Docker stack up, Keys.so + Wordstat connected, Russian topic queue seeded (20+ topics) |
| Week 1 | YandexGPT 5 API configured, first draft generated, trust signal checklist created |
| Week 2 | WordPress RU → Dzen RSS bridge live, Telegram + VK automated posting live |
| Week 2 | First complete article through full pipeline |
| Week 3 | First Habr post published manually, first VC.ru post |
| Month 1 | 4–6 Russian articles published, first Yandex organic impressions |
| Month 2–3 | 15–20 articles, 100–300 Dzen subscribers, 300–1,000 Yandex blog sessions |

---

## Tool Stack

| Tool | Purpose | Cost/Month |
|------|---------|-----------|
| n8n (Docker self-hosted) | Orchestration | $0 (self-hosted) |
| YandexGPT 5 API (Yandex Cloud) | Russian primary draft | $30–80 |
| Claude claude-sonnet-4-6 API | Expert analysis + EN adaptation | $50 |
| Keys.so API | Russian competitor content analysis | $50 |
| Yandex.Wordstat API | Russian keyword volume | Free |
| VK API | VK company page posting | Free |
| Telegram Bot API | Company Telegram channel | Free |
| WordPress RU + EN (hosting) | CMS dual language | $10–20 |
| Unisender | Russian email newsletter | $20 |
| Airtable | Manual queue + content tracking | $0 (free tier) |
| Yandex Metrica | RU web analytics | Free |
| **TOTAL** | | **$160–220/mo** |

---

## YandexGPT 5 API Setup

1. Create Yandex Cloud account: https://cloud.yandex.com/
2. Create a folder in Yandex Cloud console
3. Enable YandexGPT API in the folder
4. Create IAM service account with `ai.languageModels.user` role
5. Generate IAM token (valid 12h) or API key
6. Set `YANDEX_CLOUD_FOLDER_ID` and `YANDEX_CLOUD_API_KEY` in `.env`

```bash
# Test YandexGPT connection
python scripts/yandex_gpt.py --test
```

---

## Trust Signal Injection — Human Step

Every article requires a 20-minute human review to inject:

1. **Named Russian client references** — "Our client, a federal retailer with 200+ stores..." (anonymized if needed)
2. **Specific data points** — actual conversion rates, budget numbers, timeline from real campaigns
3. **Industry taxonomy** — ОКВЭД codes, sector-specific regulatory context
4. **Yandex quality checklist** (run automatically, human validates):
   - Minimum 1,500 words ✓
   - Problem-solution-outcome structure ✓
   - At least 3 specific data points with sources ✓
   - Actionable conclusion with clear next steps ✓
   - No generic AI phrasing detected ✓

The script `scripts/trust_signal_injector.py` generates a checklist and holds the pipeline at a Telegram approval gate.

---

## Habr/VC.ru Manual Queue Protocol

Habr and VC.ru have no API. The pipeline:

1. AI generates Habr-formatted article (proper markdown, section structure)
2. AI generates VC.ru-formatted version (shorter, more business-focused)
3. Both stored in Airtable `ManualQueue` table with status `Ready to Post`
4. Human receives Telegram notification with direct Airtable link
5. Human logs into Habr/VC.ru, copies content, posts (15 min/article)
6. Human marks Airtable record as `Published` + adds URL
7. n8n webhook updates PostgreSQL with published URL

---

## Expected Outcomes

| Metric | Month 1 | Month 3 |
|--------|---------|---------|
| Articles published (RU) | 4–6 | 15–20 |
| Habr posts | 2–3 | 8–10 |
| VC.ru posts | 2–3 | 6–8 |
| Dzen subscribers (via RSS) | 20–50 | 100–300 |
| VK post reach | 200–500/post | 500–1,500/post |
| Telegram channel growth | +20–50 subscribers | +80–200 subscribers |
| Yandex blog organic sessions | 50–200 | 300–1,000 |
| Habr article views (top articles) | 500–2,000 | 2,000–8,000 |
