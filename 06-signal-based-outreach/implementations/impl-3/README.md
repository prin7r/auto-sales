# AI-Native Signal-to-Sequence Engine
## Implementation 3: AI-Personalized Multi-Signal Automation Layer (Score 7.90/10)

The connective tissue that supercharges Variants 3 (Hiring Signal Tracker) and 4 (Champion/Job-Change Tracker). Receives any signal event → assembles context → generates bilingual (RU/EN) 5-touch outreach sequences via claude-4.5-haiku → deploys through Instantly.ai (email), Telegram Bot, and HeyReach (LinkedIn). Self-improving A/B feedback loop updates system prompts monthly.

---

## Architecture

```
SIGNAL SOURCES                    PROCESSING ENGINE              EXECUTION
┌─────────────────┐
│  HH.ru API      │──────────────────────────────────────────────────────┐
│  LinkedIn Jobs  │  [V3: Hiring Signal Tracker — impl-1]                │
│  (Apify actor)  │──────────────────┐                                   │
└─────────────────┘                  │                                   │
                                     │ ┌─────────────────────────────┐   │
┌─────────────────┐                  ├─▶ SIGNAL AGGREGATOR (n8n)     │   │
│  LeadIQ alerts  │  [V4:            │ │                             │   │
│  Past contacts  │  Champion Track— │ │  Per-lead context object:   │   │
│  (CRM export)   │  impl-2]  ───────┘ │  - signal type              │   │
└─────────────────┘                    │  - company profile          │   │
                                       │  - persona + language        │   │
                                       │  - relationship tier         │   │
                                       └──────────────┬──────────────┘   │
                                                      │                  │
                                       ┌──────────────▼──────────────┐   │
                                       │  AI ENGINE (this system)    │   │
                                       │  claude-4.5-haiku           │   │
                                       │  → 5-touch sequence (RU/EN) │   │
                                       └──────────────┬──────────────┘   │
                                                      │                  │
                        ┌─────────────────────────────┼──────────────────┘
                        │                             │
                ┌───────▼──────┐           ┌──────────▼──────────┐
                │ Instantly.ai │           │ Telegram + HeyReach │
                │ Email 3-5x   │           │ (if applicable)     │
                └───────┬──────┘           └──────────┬──────────┘
                        │                             │
                ┌───────▼─────────────────────────────▼──────────┐
                │  CRM: HubSpot/Kommo deal + full signal history  │
                │  A/B tracking: DB → Looker Studio               │
                └─────────────────────────────────────────────────┘
```

---

## Quick Start

```bash
git clone <repo>
cd impl-3
cp .env.example .env
# Fill in: ANTHROPIC_API_KEY, INSTANTLY_API_KEY, APOLLO_API_KEY
./scripts/setup.sh
docker-compose up -d
```

### Send your first signal event

```bash
# Trigger a hiring signal (company is hiring analytics roles)
curl -X POST http://localhost:8000/api/signals \
  -H "Content-Type: application/json" \
  -d '{
    "signal_type": "hiring",
    "company_name": "Acme Corp",
    "company_domain": "acme.com",
    "signal_detail": "Hiring Marketing Analytics Manager — 3 open positions",
    "contact_name": "Maria Ivanova",
    "contact_title": "Head of Marketing",
    "contact_email": "m.ivanova@acme.com",
    "language": "ru",
    "relationship_tier": "cold"
  }'

# Check sequence status
curl http://localhost:8000/api/sequences?status=active
```

---

## Stack

| Component | Tool | Cost |
|-----------|------|------|
| AI model | claude-4.5-haiku API | $30–100/mo |
| Orchestration | FastAPI + Celery + n8n | ~$20/mo (VPS) |
| Context enrichment | Apollo.io | $49/mo |
| Email sequences | Instantly.ai | $37/mo |
| LinkedIn | HeyReach | $49/mo |
| Telegram | Aiogram Bot | Free |
| Analytics | PostgreSQL + Looker Studio | Free |
| **Total** | | **$185–255/mo** |

---

## Directory Structure

```
impl-3/
├── app/
│   ├── signals/         # Signal event ingestion
│   │   └── router.py            # Signal type router
│   ├── ai_engine/       # AI sequence generation
│   │   ├── sequence_generator.py  # claude-4.5-haiku orchestrator
│   │   └── prompts.py             # System prompts by signal type
│   ├── enrichment/      # Contact enrichment
│   │   └── apollo.py             # Apollo.io enrichment
│   ├── outreach/        # Multi-channel deployment
│   │   ├── instantly.py          # Instantly.ai email sequences
│   │   ├── telegram_sender.py    # Telegram DM delivery
│   │   └── heyreach.py           # LinkedIn InMail
│   ├── feedback/        # A/B loop
│   │   └── ab_tracker.py         # Reply tracking + prompt improvement
│   ├── models.py
│   ├── schemas.py
│   ├── celery_app.py
│   └── main.py
├── db/
│   └── init.sql
├── n8n/
│   └── workflows/
│       └── signal_aggregator.json
├── scripts/
│   ├── setup.sh
│   ├── seed_signals.py          # Test signal events
│   └── prompt_review.py        # Monthly prompt improvement helper
├── .env.example
├── docker-compose.yml
└── requirements.txt
```

---

## Signal Types

| Signal | Source | Priority | Expected Reply Rate |
|--------|--------|---------|-------------------|
| `hiring` | HH.ru + LinkedIn Jobs | High | 8–18% |
| `champion_job_change` | LeadIQ + CRM | Critical | 25–40% |
| `funding` | Crunchbase API | Medium | 12–20% |
| `web_visit` | RB2B/Warmly | Medium | 10–15% |
| `content_engagement` | LinkedIn/Email | Low | 5–10% |

---

## Language Routing

Language is auto-detected from:
1. Phone prefix: +7 → Russian
2. Email domain: .ru → Russian
3. Company country in Apollo enrichment
4. Explicit `language` field in signal event

Russian contacts get Russian-language copy; all others get English.
Expected conversion improvement: +40% reply rate for RU contacts vs. English-only outreach.

---

## 5-Touch Sequence Structure

| Touch | Channel | Timing | Content |
|-------|---------|--------|---------|
| T0 | Email | Day 0 | Signal-anchored opening (reference the specific job posting / congratulation) |
| T1 | Email | Day +4 | Value proposition + relevant case study |
| T2 | Telegram DM | Day +7 | If email opened but no reply — personal touch |
| T3 | Email | Day +10 | Educational content + social proof |
| T4 | LinkedIn / Email | Day +14 | Final: breakup or offer |

---

## A/B Testing Loop

Every 30 days, the feedback loop:

1. Pulls reply rates by prompt variant (A/B) from DB
2. Identifies winning subject line patterns and opening hooks
3. Auto-generates improved system prompt incorporating winners
4. New prompt goes into effect for next month's sequences
5. Winning patterns stored in DB for reference

Run manually:
```bash
docker-compose exec api python scripts/prompt_review.py
```

---

## API Reference

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/signals` | Ingest a new signal event → trigger AI sequence |
| GET | `/api/signals` | List recent signal events |
| GET | `/api/sequences` | List generated sequences with status |
| GET | `/api/sequences/{id}` | Get sequence + all touchpoints |
| PATCH | `/api/sequences/{id}/pause` | Pause a sequence |
| POST | `/api/feedback` | Record reply event (from Instantly webhook) |
| GET | `/api/analytics` | Performance metrics by signal type and language |
| GET | `/api/prompts` | List prompt versions with A/B performance |
| GET | `/health` | Health check |

---

## Environment Variables

See `.env.example`. Key sections:

- **Anthropic**: API key + model selection
- **Instantly.ai**: API key + workspace ID + sending email
- **HeyReach**: API key + LinkedIn account ID
- **Apollo.io**: API key
- **Telegram**: Bot token (for DM delivery)
- **CRM**: HubSpot or Kommo API credentials
- **A/B config**: variant split ratio, review cycle days

---

## Integration with impl-1 and impl-2

This system acts as the AI layer for:
- **impl-1** (Hiring Signal Tracker): Signals flow in via `/api/signals` with `signal_type=hiring`
- **impl-2** (Champion Tracker): Job change events flow in with `signal_type=champion_job_change`

Both upstream systems post to this API; this system handles all AI personalization and multi-channel delivery. No code changes needed in impl-1/impl-2 — just configure the `SIGNAL_ENGINE_URL` env var.
