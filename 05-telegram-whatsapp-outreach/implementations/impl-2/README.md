# AI Sales Agent — Telegram + WhatsApp (Implementation #2)

**Architecture:** Variant 6 — AI-Native Conversational Lead Qualification  
**Score:** 4.15/5.00  
**Type:** AI-Native Conversational  

## Overview

A 24/7 AI sales agent deployed on Telegram and WhatsApp that autonomously qualifies leads using the BANT framework, handles objections from a knowledge base, and books demos via Cal.com. Built with Python (Aiogram v3 for Telegram, Meta Business Cloud API for WhatsApp), Redis for conversation memory, and claude-4.5-haiku-20251001 as the LLM core.

## Why This Architecture

- Solves the **rep capacity bottleneck**: 50+ replies/week from outreach campaigns become manageable
- Creates a **product alignment story**: the B2B marketing analytics company sells AI, runs on AI
- Handles Russian and English natively (claude-4.5-haiku-20251001 is fully multilingual)
- Reps only see deals that have passed BANT qualification — higher productivity per rep-hour
- Cost: $57–127/mo + usage (lowest viable implementation for 24/7 AI qualification)

## Architecture

```
INBOUND TRIGGER               AI AGENT CORE             INTEGRATIONS
     │                              │
     ▼                              ▼
[Telegram Webhook]     ┌────────────────────────┐    ┌─────────────┐
[WhatsApp Webhook]────▶│  Conversation Manager   │───▶│  Cal.com    │
[Form Submission]      │                         │    │  (booking)  │
                       │  ┌──────────────────┐   │    └─────────────┘
                       │  │  LLM Core        │   │
                       │  │  claude-4.5-haiku│   │    ┌─────────────┐
                       │  │                  │   │───▶│  Kommo CRM  │
                       │  │  System prompt:  │   │    │  deal create│
                       │  │  - Company info  │   │    └─────────────┘
                       │  │  - ICP criteria  │   │
                       │  │  - BANT script   │   │    ┌─────────────┐
                       │  │  - Objections DB │   │───▶│  Rep Alert  │
                       │  │  - RU + EN       │   │    │  (TG notify)│
                       │  └──────────────────┘   │    └─────────────┘
                       │  Memory: Redis (2h TTL)  │
                       └────────────────────────┘
                                   │
                         ┌─────────▼──────────┐
                         │  Qualification DB   │
                         │  PostgreSQL         │
                         │  BANT scores        │
                         │  Conversation logs  │
                         │  Booking status     │
                         └────────────────────┘
```

## Stack

| Component | Tool | Cost |
|-----------|------|------|
| Telegram bot | Aiogram v3 (Python) | Free |
| WhatsApp | Meta Business Cloud API | Free (per-message fees) |
| LLM | claude-4.5-haiku API | $20–80/mo |
| Memory | Redis via Upstash | $10/mo |
| Calendar booking | Cal.com | $12/mo |
| Database | PostgreSQL | $0 (Docker) |
| CRM | Kommo (amoCRM) | Shared |
| Hosting | VPS 2 CPU / 2 GB RAM | $15–25/mo |
| **Total** | | **$57–127/mo + usage** |

## Project Structure

```
impl-2/
├── README.md                    # This file
├── .env.example                 # All environment variables
├── docker-compose.yml           # Full stack deployment
├── requirements.txt             # Python dependencies
├── setup.sh                     # One-command setup
├── src/
│   ├── main.py                  # Entry point
│   ├── config.py                # Configuration loader
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── conversation.py      # Conversation manager
│   │   ├── llm.py               # LLM core (claude-4.5-haiku)
│   │   ├── bant.py              # BANT qualification logic
│   │   ├── prompts.py           # System prompts
│   │   └── knowledge_base.py   # Objections + case studies
│   ├── channels/
│   │   ├── __init__.py
│   │   ├── telegram_bot.py      # Aiogram v3 Telegram handler
│   │   └── whatsapp.py          # Meta Cloud API WhatsApp handler
│   ├── integrations/
│   │   ├── __init__.py
│   │   ├── calcom.py            # Cal.com booking API
│   │   ├── kommo.py             # Kommo CRM API
│   │   └── notifications.py    # Rep alert system
│   ├── storage/
│   │   ├── __init__.py
│   │   ├── redis_memory.py      # Redis conversation context
│   │   └── database.py          # PostgreSQL qualification DB
│   └── web/
│       ├── __init__.py
│       └── webhook.py           # FastAPI webhook server
├── migrations/
│   └── 001_initial.sql          # Database schema
├── prompts/
│   ├── system_ru.txt            # Russian system prompt
│   └── system_en.txt            # English system prompt
└── scripts/
    ├── test_conversations.py    # Synthetic conversation tester
    └── seed_knowledge_base.py  # Load objections + case studies
```

## Quick Start

```bash
# 1. Clone and configure
cp .env.example .env
# Edit .env with your API keys

# 2. Run setup
chmod +x setup.sh && ./setup.sh

# 3. Start all services
docker compose up -d

# 4. Apply database migrations
docker compose exec app python -m src.storage.database migrate

# 5. Seed knowledge base
docker compose exec app python scripts/seed_knowledge_base.py

# 6. Test with synthetic conversations
docker compose exec app python scripts/test_conversations.py

# 7. Set Telegram webhook
curl -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/setWebhook" \
  -d "url=https://YOUR_DOMAIN/webhook/telegram"
```

## Key Features

### BANT Qualification
- **Budget**: Asks about ad spend / marketing budget range
- **Authority**: Confirms decision-maker role
- **Need**: Identifies specific pain (attribution, analytics, reporting)
- **Timeline**: Asks about urgency / when they plan to act

### Human Handoff
- Rep types `/takeover {user_id}` in admin Telegram channel → AI pauses
- Rep types `/release {user_id}` → AI resumes
- Qualified lead alert format: `[QUALIFIED LEAD] Company: X | Budget: Y | Pain: Z | Cal.com: link`

### Conversation Memory
- Redis stores conversation context per user (2h TTL)
- After 10 turns: auto-summarize to prevent context window overflow
- Full conversation log stored in PostgreSQL

## Configuration

All configuration is done via environment variables. See `.env.example` for full reference.

Key variables:
- `ANTHROPIC_API_KEY` — claude-4.5-haiku access
- `TELEGRAM_BOT_TOKEN` — from @BotFather
- `WA_ACCESS_TOKEN` — Meta WhatsApp Cloud API token
- `WA_PHONE_NUMBER_ID` — WhatsApp business phone number ID
- `REDIS_URL` — Upstash or self-hosted Redis
- `CALCOM_API_KEY` — Cal.com booking integration
- `KOMMO_ACCESS_TOKEN` — amoCRM/Kommo API

## Timeline

| Milestone | Deadline |
|-----------|----------|
| System prompt v1 tested (synthetic) | Week 2 |
| Telegram bot live with LLM core | Week 3 |
| WhatsApp channel connected | Week 3 |
| CRM + Cal.com integration | Week 4 |
| Knowledge base loaded | Week 4 |
| A/B test running on real leads | Week 6 |
| Calibration complete, scale up | Week 8 |
