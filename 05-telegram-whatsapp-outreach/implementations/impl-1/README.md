# Russia CRM Stack — Telegram/WhatsApp Outreach Automation
## Implementation 1: Kommo + Wazzup + BotHelp (Score 4.00/5.00)

B2B Telegram/WhatsApp outreach stack for the Russian market.
Personal Telegram accounts in CRM via Wazzup. Salesbot qualification. BotHelp 5-step drip sequences.

---

## Architecture

```
PROSPECTS (Telegram, WhatsApp)
         │
    ┌────▼────────────────────────────────────┐
    │              KOMMO (amoCRM Russia)       │
    │  Deals Pipeline │ Contact Cards │ Salesbot│
    └──────┬───────────────────────────┬───────┘
           │                           │
    ┌──────▼──────┐             ┌──────▼──────────┐
    │   WAZZUP    │             │    BOTHELP       │
    │  Messenger  │             │  Drip sequences  │
    │  Bridge     │             │  (5 messages,    │
    │  ─────────  │             │   21-day cycle)  │
    │  Telegram   │             │  Broadcasts      │
    │  (personal  │             └──────────────────┘
    │   accounts) │
    │  WhatsApp   │
    └──────┬──────┘
     ┌─────▼──────────────────────┐
     │  FastAPI Backend           │
     │  Salesbot Qualification    │
     │  → 3 BANT questions        │
     │  → Score ≥ 2: senior rep   │
     │  → Score 1: nurture drip   │
     │  → Score 0: archived       │
     └────────────────────────────┘
```

---

## Stack

| Component | Tool | Cost |
|-----------|------|------|
| CRM | Kommo | $75/mo (3 users) |
| Messenger bridge | Wazzup | $20–40/mo |
| Broadcast + drip | BotHelp | $30–60/mo |
| Demo booking | Cal.com | $12/mo |
| Backend | Python FastAPI + Celery | Free |
| n8n (optional automation) | Self-hosted | Free |
| **Total** | | **$125–175/mo** |

---

## Prerequisites

1. **Kommo account** with OAuth app: https://www.kommo.com/developers/
2. **Wazzup** account + connected Telegram/WhatsApp channels: https://wazzup24.com
3. **BotHelp** bot with sequences configured: https://bothelp.io
4. **Cal.com** account with event type for demos: https://cal.com
5. **Docker + Docker Compose** (v2.20+)

---

## Quick Start

```bash
cd 05-telegram-whatsapp-outreach/implementations/impl-1

./setup.sh
```

Or manual:

```bash
cp .env.example .env
# Edit .env

docker compose up -d db redis
sleep 8
docker compose up -d
```

---

## Configuration (.env)

```bash
# Kommo (CRM)
KOMMO_BASE_URL=https://yourdomain.kommo.com
KOMMO_ACCESS_TOKEN=...
KOMMO_REFRESH_TOKEN=...
KOMMO_PIPELINE_ID=12345
KOMMO_STAGE_NEW=111111

# Wazzup (messenger bridge)
WAZZUP_API_KEY=...
WAZZUP_CHANNEL_ID_TG=...    # Telegram channel ID in Wazzup
WAZZUP_CHANNEL_ID_WA=...    # WhatsApp channel ID in Wazzup
WAZZUP_WEBHOOK_SECRET=...

# BotHelp (drip sequences)
BOTHELP_API_TOKEN=...
BOTHELP_BOT_ID=...
BOTHELP_SEQUENCE_WELCOME=seq_001
BOTHELP_SEQUENCE_CASE_STUDY=seq_002
BOTHELP_SEQUENCE_EDUCATIONAL=seq_003
BOTHELP_SEQUENCE_DEMO_OFFER=seq_004
BOTHELP_SEQUENCE_BREAKUP=seq_005

# Telegram (sales alerts)
TELEGRAM_BOT_TOKEN=...
TELEGRAM_SALES_CHANNEL_ID=-100...

# Cal.com
CAL_API_KEY=...
CAL_EVENT_TYPE_ID=123456
CAL_USERNAME=yourname
```

---

## Services

| Service | Port | Purpose |
|---------|------|---------|
| `api` | 8001 | FastAPI: webhooks + admin |
| `worker` | — | Celery worker |
| `beat` | — | Celery beat scheduler |
| `n8n` | 5678 | Visual workflow editor |
| `db` | 5433 | PostgreSQL 16 |
| `redis` | 6380 | Queue |

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| POST | `/webhooks/wazzup` | Wazzup inbound message receiver |
| POST | `/webhooks/kommo` | Kommo deal status webhook |
| GET | `/api/analytics` | Pipeline + drip stats |
| POST | `/api/broadcast` | Send manual broadcast |
| GET | `/api/available-slots` | Cal.com available demo slots |

---

## Drip Sequence Schedule

| Day | Message | Trigger |
|-----|---------|---------|
| D0 | Welcome + free insight report | Lead enrolled |
| D3 | Case study with client metrics | BotHelp auto |
| D7 | Educational: analytics methodology | BotHelp auto |
| D14 | Demo offer + Cal.com link | BotHelp auto |
| D21 | Urgency / breakup message | BotHelp auto |

Send window: Mon–Thu, 10:00–13:00 Moscow time (highest open rates).

---

## Salesbot Qualification Flow

```
New lead → Wazzup webhook → FastAPI
  ↓
Q1: Main marketing challenge? (3 options, scored 0-1)
  ↓
Q2: Monthly ad budget? (4 ranges, scored 0-1)
  ↓
Q3: Are you the decision maker? (3 options, scored 0-1)
  ↓
Score ≥ 2: → Kommo "Bot Qualified" stage → Sales alert
Score = 1: → BotHelp welcome drip sequence
Score = 0: → Archived
```

Questions (in Russian) are seeded in the database at init.

---

## Database Schema

See `db/init.sql`. Key tables:

- `leads` — all prospects with qualification scores, pipeline stage, drip status
- `messages` — full conversation log per lead
- `drip_events` — drip step schedule + execution status
- `qualification_questions` — configurable BANT questions (seeded on startup)
- `weekly_snapshots` — pipeline analytics for trending

---

## Wazzup Setup Checklist

1. Sign up at https://wazzup24.com
2. Connect Telegram personal account (Settings → Channels → Add Telegram)
3. Connect WhatsApp Business API (Settings → Channels → Add WhatsApp)
4. Install Kommo integration (Settings → Integrations → Kommo)
5. Set webhook URL: `https://your-domain.com/webhooks/wazzup`
6. Copy Channel IDs to `.env`

---

## BotHelp Setup Checklist

1. Sign up at https://bothelp.io
2. Create a new bot (connect your Telegram bot token)
3. Create 5 sequences with the content below:
   - `seq_001`: Welcome + free report PDF link
   - `seq_002`: Case study (Day 3 delay)
   - `seq_003`: Educational content (Day 7 delay from seq_001)
   - `seq_004`: Demo offer + Cal.com link (Day 14)
   - `seq_005`: Breakup message (Day 21)
4. Set drip sequence IDs in `.env`
5. Enable Kommo integration in BotHelp

---

## Kommo Pipeline Setup

Stages to create in Kommo:
1. **New** (default)
2. **Bot Qualified** (after 3-question score ≥ 2)
3. **Demo Booked** (after Cal.com booking)
4. **Proposal Sent**
5. **Won** / **Lost**

Custom fields to add to Contacts:
- `Telegram Username` (text)
- `Ad Budget Range` (select)
- `Pain Point` (select)
- `Qualification Score` (number)
- `Lead Source` (select: Telegram/WhatsApp/Referral)

---

## Import Existing Contacts

```bash
# CSV format: name,phone,email,company,telegram_username
python scripts/import_contacts.py your_contacts.csv
```

This creates Kommo contacts + deals + enrolls Telegram users in welcome drip.

---

## n8n Workflows

Two pre-built workflows in `n8n/workflows/`:

1. **wazzup-lead-intake.json** — Webhook receiver → forward to API
2. **bothelp-drip-sync.json** — Daily analytics report to Telegram

Import at: http://localhost:5678 → Workflows → Import from file

---

## Analytics Reports

Weekly report (auto, via Celery beat on Monday):
- Total deals in pipeline
- Demos booked
- Won deals
- Bot subscriber stats

Monthly manual review:
- BotHelp sequence stats: open rate, click rate, reply rate, unsubscribe rate
- Kommo conversion rates per stage and per lead source
- Rep response time to qualified leads

---

## File Structure

```
impl-1/
├── README.md                        ← This file
├── .env.example                     ← Environment template
├── docker-compose.yml               ← All services
├── Dockerfile                       ← Python 3.12 image
├── requirements.txt
├── setup.sh                         ← One-command setup
├── db/init.sql                      ← PostgreSQL schema + seed data
├── n8n/workflows/
│   ├── wazzup-lead-intake.json      ← n8n: inbound routing
│   └── bothelp-drip-sync.json      ← n8n: daily analytics
├── scripts/
│   └── import_contacts.py           ← CSV → Kommo import tool
└── app/
    ├── main.py                      ← FastAPI app
    ├── celery_app.py                ← Celery + schedule
    ├── core/
    │   ├── config.py                ← Settings
    │   └── database.py              ← SQLAlchemy async
    ├── models/lead.py               ← ORM models
    ├── api/routes.py                ← Endpoints + webhook handlers
    ├── services/
    │   ├── kommo.py                 ← Kommo CRM API client
    │   ├── wazzup.py                ← Wazzup messenger bridge
    │   ├── bothelp.py               ← BotHelp drip API
    │   ├── salesbot.py              ← 3-question BANT qualifier
    │   ├── drip_scheduler.py        ← Drip enrollment lifecycle
    │   └── cal_com.py               ← Cal.com booking
    └── tasks/
        ├── drip_tasks.py            ← Celery: drip analytics
        └── report_tasks.py          ← Celery: weekly report
```
