# AI Creative Factory — Targeted Ads Automation
## Implementation 3: AI-Native Creative Production Engine (Score 3.50/5.00)

Fully automated AI pipeline for competitive intelligence → creative brief → multi-platform ad creative production and deployment. Serves as the creative scale layer for both V7 (Full Russian Stack) and V5 (Meta+Google n8n), operating across Meta, Google, VK, LinkedIn simultaneously.

---

## Architecture

```
Campaign Brief (ICP + offer + KPI + platform list)
         │
         ▼
Weekly: Apify → Facebook Ad Library → GPT analysis
        → "Top hooks, CTAs, winning formats" report
         │
         ▼
O3/GPT-4.1 Creative Director Agent
  → 3–5 creative directions + copy variants
  │
  ├── Copy Agent (GPT-4.1-mini)        → Headlines + body copy (per platform spec)
  ├── Visual Director (gpt-image-1.5) → Image prompts
  ├── Image Generator (gpt-image-1.5) → 1792×1024 → resized per platform
  └── Video Brief (HeyGen, optional)   → Avatar video scripts
         │
         ▼
Google Drive Staging → Human approval gate (1h SLA)
         │
         ▼
n8n Multi-Platform Deploy (post-approval)
  Meta:    1080×1080, 1200×628, 9:16  → Meta Ads API
  Google:  RSA headlines/descriptions  → Google Ads API
  VK:      1080×607 + RU text (GPT)   → VK Ads API
  LinkedIn: 1200×627                  → LinkedIn API
         │
         ▼
A/B Test Monitor (7-day cycle, n8n cron)
  Winner (best CTR/CPA): +50% budget scale
  Loser (below threshold): pause
  → Creative Library (Google Sheets + Drive)
```

---

## Quick Start

```bash
git clone <repo>
cd impl-3
cp .env.example .env
# Fill in all API keys in .env
./scripts/setup.sh
docker-compose up -d
```

### First creative run

```bash
# 1. Submit a campaign brief
curl -X POST http://localhost:8000/api/briefs \
  -H "Content-Type: application/json" \
  -d '{
    "icp": "CMO at B2B SaaS companies 50-200 employees",
    "offer": "Marketing analytics platform — free 14-day trial",
    "kpi": "demo_booked",
    "platforms": ["meta", "google", "vk"],
    "budget_usd": 5000,
    "language": "ru"
  }'

# 2. Check status
curl http://localhost:8000/api/briefs/{brief_id}

# 3. Approve staged creatives (Google Drive link returned in step 2)
curl -X POST http://localhost:8000/api/briefs/{brief_id}/approve

# 4. Monitor A/B results
curl http://localhost:8000/api/creatives?status=active
```

---

## Stack

| Component | Tool | Cost |
|-----------|------|------|
| Orchestration | FastAPI + Celery + Redis | Free |
| Creative Director | OpenAI GPT-4.1 | ~$20–50/mo |
| Copywriting | GPT-4.1-mini | $10–30/mo |
| Image generation | gpt-image-1.5 | $30–80/mo |
| Competitive intel | Apify (Ad Library actor) | $49/mo |
| Deploy: Meta | facebook-business-sdk v22+ | Free |
| Deploy: Google | google-ads-python v30+ | Free |
| Deploy: VK | vk_api v11.10.0 | Free |
| Deploy: LinkedIn | linkedin-api-python-client | Free |
| Storage | PostgreSQL + Google Drive | Free |
| Hosting | VPS 2 CPU / 4 GB RAM | $15–25/mo |
| **Total** | | **~$124–234/mo** |

---

## Directory Structure

```
impl-3/
├── app/
│   ├── agents/          # AI agent orchestration
│   │   ├── creative_director.py    # Main creative orchestrator
│   │   ├── copy_agent.py           # Headline/copy generation
│   │   └── image_agent.py          # gpt-image-1.5 image generation
│   ├── services/        # Platform integrations
│   │   ├── meta_ads.py             # Meta Ads API client
│   │   ├── google_ads.py           # Google Ads API client
│   │   ├── vk_ads.py               # VK Ads API client
│   │   ├── linkedin_ads.py         # LinkedIn API client
│   │   ├── competitive_intel.py    # Apify + GPT analysis
│   │   └── drive.py                # Google Drive staging
│   ├── deploy/          # Multi-platform deployment logic
│   │   ├── format_converter.py     # Image resize + copy adaptation
│   │   └── deployer.py             # Platform-agnostic deploy orchestrator
│   ├── monitor/         # A/B performance monitoring
│   │   └── ab_monitor.py           # 7-day cycle winner detection
│   ├── models.py        # SQLAlchemy ORM models
│   ├── schemas.py       # Pydantic request/response schemas
│   ├── celery_app.py    # Celery task definitions
│   └── main.py          # FastAPI app entry point
├── db/
│   └── init.sql         # PostgreSQL schema
├── n8n/
│   └── workflows/       # n8n workflow exports (JSON)
├── scripts/
│   ├── setup.sh         # One-command setup
│   └── seed_brief.sh    # Sample brief for testing
├── .env.example
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

---

## API Reference

### POST /api/briefs
Submit a new campaign brief. Returns `brief_id` and triggers the creative pipeline.

**Request body:**
```json
{
  "icp": "string — ideal customer profile description",
  "offer": "string — product/service + CTA",
  "kpi": "demo_booked | lead | purchase | signup",
  "platforms": ["meta", "google", "vk", "linkedin"],
  "budget_usd": 5000,
  "language": "ru | en | both",
  "competitor_brands": ["Competitor1", "Competitor2"],
  "brand_voice": "professional, data-driven, direct"
}
```

### GET /api/briefs/{brief_id}
Returns brief status, staged creative drive links, approval status.

### POST /api/briefs/{brief_id}/approve
Triggers multi-platform deployment for approved creatives.

### POST /api/briefs/{brief_id}/reject
Marks creative batch as rejected, optionally with feedback.

### GET /api/creatives
List all creatives with performance metrics.

**Query params:** `status=staged|active|paused|winner`, `platform=meta|google|vk|linkedin`

### GET /api/competitive-intel
Returns latest weekly competitive intelligence report.

### POST /api/competitive-intel/run
Trigger an immediate competitive intelligence analysis run.

---

## Competitive Intelligence Module

Runs weekly (Sunday 08:00 UTC) via Celery Beat:

1. Apify actor scrapes Facebook Ad Library for configured competitor brands
2. GPT-4.1-mini analyzes scraped ads: extracts top hooks, CTAs, emotional angles, format patterns
3. Structured report delivered to Telegram channel + stored in DB
4. Report feeds next brief's Creative Director prompt as context

Configure competitors in `.env`:
```
COMPETITOR_BRANDS=Competitor1,Competitor2,Competitor3
```

---

## A/B Testing Loop

After creative deployment, the monitor task runs every 24h:

- Pulls CTR, CPA, ROAS from all active platforms via their APIs
- After 7 days: selects winner per platform (best CTR + lowest CPA)
- Winner: scales budget +50% automatically
- Loser (CTR < 50% of winner): pauses creative
- Both outcomes logged to Creative Library (Google Sheets)

The Creative Library auto-feeds context into the next Creative Director prompt cycle, creating a compounding quality advantage.

---

## Environment Variables

See `.env.example` for all required variables. Key sections:

- **OpenAI**: `OPENAI_API_KEY` (GPT-4.1 + gpt-image-1.5)
- **Meta Ads**: App ID, App Secret, Access Token, Ad Account ID
- **Google Ads**: Developer token, Client ID/Secret, Refresh token, Customer ID
- **VK Ads**: Access token, Client ID, Ad account ID
- **LinkedIn**: Client ID/Secret, Access token, Ad account ID
- **Apify**: API token
- **Google Drive**: Service account JSON path
- **Telegram**: Bot token, report channel ID

---

## Deployment Notes

- Celery Beat schedules: competitive intel (weekly), A/B monitor (daily), performance pull (6h)
- Image generation costs: ~$0.04/image (gpt-image-1.5 standard 1024×1024)
- Expected: 15–20 image variants per brief cycle = ~$0.60–0.80 per brief
- Rate-limit briefs to 3/week max to control O3/GPT-4.1 costs
- All creatives require human approval before deployment (mandatory gate)
