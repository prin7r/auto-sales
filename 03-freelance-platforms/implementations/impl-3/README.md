# Freelance Platforms — Implementation 3: Intelligence Platform (TOP 3, Variant 9)

**Type:** Custom Code + SaaS Hybrid  
**Weighted Score:** 7.95 (tied for 2nd highest, selected as TOP 3 for practicalitiy)  
**Time to Value:** 1–2 weeks  
**Daily Proposals:** 5–10 high-quality (quality over quantity)

## Overview

Intelligence Platform is the most aligned architecture for a B2B marketing analytics company. Instead of volume bidding — precision strikes: 5–10 deeply researched proposals per day, each backed by client analysis and a personalized cover letter.

### What This Builds

```
DATA COLLECTION (continuous)
  Apify actors: Upwork + PeoplePerHour + Freelancer.com → PostgreSQL data warehouse
  WorkSonar.ru: FL.ru + Kwork + Freelance.ru → PostgreSQL (RU track)
  Bright Data proxies: RU platform scraping if WorkSonar insufficient

INTELLIGENCE ENGINE (every 30 min)
  n8n ETL: Apify → PostgreSQL
  PostgreSQL scoring formula: client_spend × (1/bid_count) × budget_realism × freshness
  Daily TOP 10 ranked opportunities → Telegram digest

DEEP RESEARCH LAYER (per top job)
  Tavily API: client company research brief (industry, size, pain points)
  Apify Upwork Client Scraper: history, ratings, past projects

PROPOSAL GENERATION (Claude claude-sonnet-4-6)
  Input: job_desc + client_research + company_KB + portfolio
  Output: 150–250 word cover letter + 2 clarifying questions + recommended rate

HUMAN REVIEW (30–45 min/day)
  Telegram daily digest → Review → Edit → Manual submission

ANALYTICS (Metabase BI)
  Win rate | PVR | Budget map | Trending niches | Blue Ocean opportunities
```

### Why Intelligence Platform

1. **Niche positioning**: Clients seeking marketing analytics expect demonstrated understanding — the research-backed proposal IS the sales pitch
2. **Blue Ocean detection**: Find high-budget + low-competition jobs (<5 bids) — unique competitive advantage
3. **Market Intelligence**: PostgreSQL data warehouse + Metabase shows market trends — strategic value beyond lead generation
4. **Zero compliance risk**: 100% human review before submission — impossible to get banned

## Cost Breakdown

| Component | Cost/mo |
|-----------|---------|
| Apify Scale | $199 |
| Bright Data (RU proxies) | $50–100 |
| VPS: PostgreSQL + n8n + Metabase | $20–40 |
| Tavily Search API | $5–10 |
| Anthropic Claude API | $10–20 |
| WorkSonar.ru | ~$8 |
| HubSpot CRM | $0 |
| **Total** | **$292–377/mo** |

## Quick Start

```bash
cd impl-3

# 1. Install dependencies
npm install  # n8n workflows
pip install -r requirements.txt  # Python ETL and proposal engine

# 2. Configure environment
cp .env.example .env
# Fill in API keys

# 3. Start Docker services
docker compose up -d postgres n8n metabase

# 4. Apply database schema
psql $DATABASE_URL < sql/001-schema.sql
psql $DATABASE_URL < sql/002-views.sql

# 5. Load company knowledge base
python src/intelligence/load_company_kb.py

# 6. Test Apify actors
python src/collectors/apify_collector.py --test

# 7. Import n8n workflows
./scripts/import-workflows.sh

# 8. Start proposal engine API
uvicorn src.api.server:app --port 3002

# 9. Activate n8n workflows (in n8n UI at :5680)
```

## Directory Structure

```
impl-3/
├── README.md
├── .env.example
├── docker-compose.yml
├── requirements.txt
│
├── sql/
│   ├── 001-schema.sql              # jobs, clients, proposals, market_trends, results
│   └── 002-views.sql               # scoring formula, analytics views, Metabase queries
│
├── src/
│   ├── collectors/
│   │   ├── apify_collector.py      # Upwork + PPH + Freelancer actors
│   │   ├── worksonar_collector.py  # WorkSonar.ru RU platform integration
│   │   └── brightdata_collector.py # Bright Data proxy scraping for RU platforms
│   │
│   ├── intelligence/
│   │   ├── scorer.py               # PostgreSQL scoring engine (client_spend × competition × budget)
│   │   ├── researcher.py           # Tavily research per top job
│   │   ├── load_company_kb.py      # Load company knowledge base into DB
│   │   └── daily_digest.py         # Generate and send Telegram daily TOP 10
│   │
│   ├── proposals/
│   │   ├── generator.py            # Claude claude-sonnet-4-6 proposal writer
│   │   ├── templates.py            # Prompt templates (EN + RU)
│   │   └── quality_gate.py         # Proposal quality validation
│   │
│   └── api/
│       ├── server.py               # FastAPI server
│       └── analytics.py           # Analytics endpoints for Metabase
│
├── n8n-workflows/
│   ├── 01-apify-etl.json           # Every 30 min: Apify actors → PostgreSQL
│   ├── 02-daily-scoring.json       # 8 AM: Score jobs → Tavily research → Telegram digest
│   └── 03-hubspot-sync.json        # Sync proposal outcomes to HubSpot
│
├── company-kb/
│   ├── services.yaml               # Services description and positioning
│   ├── case-studies.yaml           # Portfolio case studies
│   └── portfolio.md                # Full portfolio narrative
│
└── scripts/
    ├── setup.sh                    # Full environment setup
    ├── import-workflows.sh         # Import n8n workflows
    └── test-actors.sh              # Test Apify actors
```

## Phase 1: Infrastructure (Week 1, 20–25h)

### Day 1–2: VPS + Database

```bash
# VPS: Hetzner CX31 or equivalent ($20/mo)
# Ubuntu 22.04 + Docker
docker compose up -d postgres n8n metabase

# Apply schema
psql $DATABASE_URL < sql/001-schema.sql
psql $DATABASE_URL < sql/002-views.sql
```

### Day 2–3: Apify Setup

1. Sign up at apify.com (Scale plan $199/mo)
2. Find actors in marketplace:
   - `apify/upwork-scraper` — Upwork jobs
   - `trudax/peopleperhour-scraper` — PPH jobs  
   - `apify/freelancer-jobs-scraper` — Freelancer.com
   - `apify/upwork-client-profile-scraper` — Client history
3. Test each actor with your search parameters (see `src/collectors/apify_collector.py`)
4. Configure n8n workflow `01-apify-etl.json` with actor IDs

### Day 3–4: WorkSonar.ru for RU Market

1. Register at worksonar.ru ($8/mo)
2. Configure: Category → IT → Analytics, Marketing → Analytics
3. Keywords: "аналитика, маркетинг, данные, Python, BI, дашборд, Power BI, Tableau"
4. Min budget: 5,000 RUB
5. Connect Telegram alerts

### Day 5–7: Company Knowledge Base

Fill in `company-kb/services.yaml` and `company-kb/case-studies.yaml`, then:
```bash
python src/intelligence/load_company_kb.py
```

## Phase 2: Intelligence Engine (Week 2, 15–20h)

### Scoring Formula

The SQL scoring formula ranks jobs by Blue Ocean opportunity score:

```sql
(client_total_spent > 5000 → 4.0) × 0.40   -- Client quality (40%)
(bid_count < 5 → 3.0) × 0.30                -- Competition (30%, Blue Ocean bonus)
(budget_hourly 30–150 → 2.0) × 0.20         -- Budget realism (20%)
(posted < 1h ago → 1.0) × 0.10              -- Freshness (10%)
```

See full formula in `sql/002-views.sql` → `v_top_opportunities`.

### Claude Proposal Prompt

The prompt instructs Claude to:
1. Show understanding of client's SPECIFIC problem (not generic)
2. Reference 1–2 case studies directly relevant to their need
3. Propose a concrete first step (mini-audit or discovery)
4. End with 2 clarifying expert questions
5. Never: "I am excited", "perfect fit", "I would love to"

## Phase 3: Launch (Week 3, 10–15h)

- Metabase dashboards: connect to PostgreSQL, build win rate + budget map views
- HubSpot pipeline: Lead → Proposal Sent → Reply → Negotiation → Won
- First 5–10 real proposals: calibrate scoring weights from results

## Key Metrics Targets

| Metric | Target (30 days) |
|--------|:---:|
| Proposals sent/day | 5–10 |
| Upwork PVR (Profile View Rate) | > 40% |
| Reply rate | > 20% (2× market average) |
| Blue Ocean jobs found/month | 20–40 |
| Win rate | > 15% at 90 days |

## Intelligence Score Formula (SQL)

```sql
(client_quality × 0.40) + (competition_inverse × 0.30) + (budget_realism × 0.20) + (freshness × 0.10)
-- WHERE: client_total_spent > $1,000, bid_count < 20, budget_hourly > $25
-- ORDER: intelligence_score DESC, posted_at DESC
-- LIMIT: 10
```

See `sql/002-views.sql` for the full executable SQL.
