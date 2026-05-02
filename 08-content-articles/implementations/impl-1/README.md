# V10: Hybrid Editorial OS — Content Articles Implementation

**Channel:** 08 — Content Articles  
**Variant:** V10 Hybrid Editorial OS (Tiered Quality Architecture)  
**Score:** 9.10 (highest ranked)  
**Monthly cost:** $880–1,080/mo at full operation

---

## What This Builds

A three-tier content production and distribution system:

- **Tier 1** — Human-led pillar articles (2/month): human writes → Claude expands → human finalizes → published on blog + Habr + VC.ru + LinkedIn + Beehiiv
- **Tier 2** — 4-agent pipeline (8–12/month): Research → Writing → Platform → Publishing, with Telegram approval gate
- **Tier 3** — Repurposing engine: every article → 6+ assets (LinkedIn, Twitter/X, Telegram, newsletter digest, Medium canonical)
- **Revenue attribution** — HubSpot CRM UTM tracking closes the measurement loop

---

## Architecture

```
┌──────────────────────────────────────────────────────────────┐
│  TIER 1: Human Pillar Content (2x/month)                     │
│  Human 300-500w → Claude expand → Human finalize            │
│  → WordPress + Habr (manual) + VC.ru (manual) + LinkedIn    │
│  → YandexGPT 5 Russian adaptation → Dzen + VK + Telegram   │
└──────────────────────────────┬───────────────────────────────┘
                               │
┌──────────────────────────────▼───────────────────────────────┐
│  TIER 2: Multi-Agent Pipeline (8-12x/month)                  │
│  Research Agent (Perplexity + BuzzSumo + Firecrawl)         │
│  → Writing Agent (Claude Sonnet brand-voice)                 │
│  → Platform Agent (LinkedIn/Twitter/Beehiiv/Telegram assets) │
│  → Human Telegram approval gate (15 min)                     │
│  → Publishing Agent (WordPress + Buffer + Beehiiv + Medium)  │
└──────────────────────────────┬───────────────────────────────┘
                               │
┌──────────────────────────────▼───────────────────────────────┐
│  TIER 3: Repurposing Engine (every published article)        │
│  WordPress webhook → Claude extract arguments/stats/frames   │
│  → Buffer (LinkedIn post + Twitter thread)                   │
│  → Beehiiv (newsletter digest)                               │
│  → Telegram (quote/stat card)                                │
│  → Airtable manual queue (Habr/VC.ru adaptation)             │
└──────────────────────────────┬───────────────────────────────┘
                               │
┌──────────────────────────────▼───────────────────────────────┐
│  MEASUREMENT: HubSpot CRM + Semrush + GA4 + Yandex Metrica  │
│  Weekly n8n report → Slack consolidated analytics            │
└──────────────────────────────────────────────────────────────┘
```

---

## File Structure

```
impl-1/
├── README.md                          # This file
├── .env.example                       # All required environment variables
├── docker-compose.yml                 # n8n + PostgreSQL + Redis
├── schemas/
│   ├── content_pipeline.sql           # PostgreSQL schema (articles, assets, approvals)
│   └── airtable_schema.json           # Airtable base structure
├── n8n-workflows/
│   ├── tier2-research-agent.json      # Research Agent workflow
│   ├── tier2-writing-agent.json       # Writing Agent workflow
│   ├── tier2-platform-agent.json      # Platform Agent workflow
│   ├── tier2-publishing-agent.json    # Publishing Agent workflow
│   ├── tier3-repurposing-engine.json  # Tier 3 repurposing trigger
│   ├── tier3-distribution.json        # Distribution to all channels
│   └── measurement-weekly-report.json # Weekly analytics report
├── scripts/
│   ├── research_agent.py              # Research: Perplexity + BuzzSumo + Firecrawl
│   ├── writing_agent.py               # Writing: Claude Sonnet with brand voice
│   ├── platform_agent.py              # Format: LinkedIn/Twitter/Beehiiv/Telegram
│   ├── publishing_agent.py            # Publish: WordPress + Buffer + Beehiiv + Medium
│   ├── repurposing_engine.py          # Extract intel + generate 6 asset formats
│   ├── russian_adapter.py             # YandexGPT 5 + Dzen/VK/Telegram
│   ├── hubspot_attribution.py         # UTM tracking + CRM sync
│   ├── measurement_report.py          # Weekly consolidated analytics
│   └── telegram_approval_bot.py      # Approval gate bot
├── prompts/
│   ├── brand_voice.txt                # Brand voice system prompt
│   ├── tier2_research.txt             # Research agent prompt
│   ├── tier2_writing.txt              # Writing agent prompt (EN)
│   ├── tier2_writing_ru.txt           # Writing agent prompt (RU, YandexGPT)
│   ├── platform_formatter.txt         # Multi-format generation prompt
│   └── repurposing_extractor.txt      # Content extraction prompt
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
- Google Ads API developer token (apply at ads.google.com/intl/en_us/home/tools/manager-accounts/)

### 1. Clone and configure

```bash
cd /path/to/impl-1
cp .env.example .env
# Edit .env with your API keys
```

### 2. Start infrastructure

```bash
docker compose up -d
```

n8n will be available at http://localhost:5678

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4. Initialize database

```bash
docker compose exec postgres psql -U cosmos -d content_pipeline -f /schemas/content_pipeline.sql
```

### 5. Import n8n workflows

In n8n UI: Settings → Import workflow → select each JSON from `n8n-workflows/`

Or via CLI:
```bash
./setup/install.sh
```

### 6. Validate all connections

```bash
./setup/validate.sh
```

### 7. Send first article through Tier 2 pipeline

```bash
python scripts/writing_agent.py \
  --topic "Marketing analytics ROI: how B2B companies measure what matters" \
  --tier 2
```

---

## Deployment Timeline

| Week | Action |
|------|--------|
| Week 1 | Docker stack up, n8n configured, Beehiiv newsletter created, first Tier 1 pillar article |
| Week 2 | Research Agent + Writing Agent tested with 2 articles |
| Week 3 | Platform Agent + Publishing Agent live |
| Week 4 | Telegram approval gate operational, first complete Tier 2 pipeline run |
| Month 2 | Repurposing engine active, HubSpot CRM attribution |
| Month 2–3 | Semrush AI Visibility tracking, full measurement dashboard |

---

## Tool Stack (Full)

| Tool | Purpose | Cost |
|------|---------|------|
| n8n (Docker self-hosted) | Workflow orchestration | $0 (self-hosted) |
| Claude claude-sonnet-4-6 API | Writing + formatting + repurposing | $200–400/mo |
| YandexGPT 5 API | Russian content generation | $50/mo |
| Perplexity Pro API | Research | $20/mo |
| BuzzSumo API | Content trends | $199/mo |
| Firecrawl API | Competitor content scraping | $16/mo |
| Keys.so | Russian keyword research | $57/mo |
| Buffer Business | Social scheduling (LinkedIn + Twitter) | $50/mo |
| Beehiiv Scale | Newsletter | $84/mo |
| WordPress (Kinsta) | CMS EN + RU | $20/mo |
| HubSpot Starter | CRM + UTM attribution | $50/mo |
| Semrush AI Visibility | AI citation tracking | $99/mo |
| GA4 + Yandex Metrica | Web analytics | $0 |
| **TOTAL** | | **$845–1,025/mo** |

---

## Expected Outcomes

| Metric | Month 3 | Month 6 | Month 12 |
|--------|---------|---------|----------|
| Tier 1 pillar articles | 6 | 12 | 24 |
| Tier 2 cluster articles | 20 | 50 | 120 |
| Habr posts | 3–5 | 8–12 | 20–25 |
| Newsletter subscribers | 200–400 | 500–1,000 | 2,000–5,000 |
| LinkedIn impressions/mo | 5,000–15,000 | 20,000–50,000 | 80,000–200,000 |
| AI citations | 2–5 | 10–25 | 40–80 |
| Pipeline influenced deals | 0–2 | 3–8 | 10–20 |
