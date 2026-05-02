# WhatsApp-Primary Global Outreach Stack
## Implementation 3: Channel-Specific Global Expansion (Score 3.70/5.00)

WhatsApp-first outreach system for international B2B leads, powered by Meta Business Cloud API, WhatsApp Flows for structured qualification, CTWA (Click-to-WhatsApp) ad integration, and n8n-orchestrated lead routing. Russian leads (+7 prefix) auto-routed to the Telegram AI Sales Agent (impl-2).

---

## Architecture

```
LEAD SOURCES               n8n AUTOMATION HUB             CHANNELS
┌──────────────────┐    ┌────────────────────────┐   ┌──────────────────┐
│ Google CTWA Ads  │───▶│                        │──▶│  WhatsApp API    │
│ Meta Lead Ads    │    │   n8n Workflow Engine  │   │  (Primary)       │
│ Landing page form│    │                        │   │                  │
│ LinkedIn forms   │───▶│  1. Enrich (Apollo)   │   │  - CTWA sessions │
└──────────────────┘    │  2. Segment (ICP score)│   │  - WhatsApp Flows│
                        │  3. Route (RU vs Global│   │  - Drip sequences│
                        │  4. Template select    │   │  - AI chatbot    │
                        │  5. Send + qualify     │   └──────────────────┘
                        │  6. CRM push           │
                        │                        │   ┌──────────────────┐
                        │  Scheduling: n8n cron  │──▶│ Telegram Bot     │
                        └────────────────────────┘   │ (RU routing)     │
                                    │                └──────────────────┘
                          ┌─────────▼──────────┐
                          │  HubSpot CRM       │
                          │  Lead scoring      │
                          │  Pipeline stages   │
                          │  Rep assignment    │
                          └────────────────────┘
```

---

## Quick Start

```bash
git clone <repo>
cd impl-3
cp .env.example .env
# Fill in all values (Meta, HubSpot, Apollo, n8n, Telegram)
./scripts/setup.sh
docker-compose up -d
```

### Test the webhook

```bash
# Simulate a CTWA lead arrival
curl -X POST http://localhost:8000/webhook/whatsapp \
  -H "Content-Type: application/json" \
  -d '{
    "entry": [{
      "changes": [{
        "value": {
          "messages": [{
            "from": "+447911123456",
            "type": "text",
            "text": {"body": "Hi, I am interested in your analytics platform"}
          }],
          "contacts": [{"profile": {"name": "John Smith"}}]
        }
      }]
    }]
  }'
```

---

## Stack

| Component | Tool | Cost |
|-----------|------|------|
| Core backend | Python FastAPI | Free |
| WhatsApp BSP | 360Dialog | €5/mo + Meta fees |
| Automation hub | n8n (self-hosted) | ~$15/mo VPS share |
| CRM | HubSpot Starter | $45/mo |
| Lead enrichment | Apollo.io | $49/mo |
| AI chatbot | claude-4.5-haiku API | ~$15–30/mo |
| Database | PostgreSQL | Free |
| Cache | Redis | Free |
| **Total** | | **~$129–144/mo + ad budget** |

---

## Directory Structure

```
impl-3/
├── app/
│   ├── whatsapp/        # WhatsApp Cloud API client
│   │   ├── client.py            # Meta Cloud API wrapper
│   │   ├── templates.py         # Template message management
│   │   └── flows.py             # WhatsApp Flows webhook handler
│   ├── bot/             # Telegram fallback bot (RU routing)
│   │   └── telegram_router.py   # Routes +7 leads to Telegram
│   ├── agent/           # AI qualification agent
│   │   └── qualification.py     # claude-4.5-haiku BANT qualifier
│   ├── integrations/    # CRM + enrichment
│   │   ├── hubspot.py           # HubSpot deal creation + pipeline
│   │   └── apollo.py            # Contact enrichment
│   ├── models.py        # SQLAlchemy ORM
│   ├── schemas.py       # Pydantic schemas
│   └── main.py          # FastAPI webhooks + API
├── db/
│   └── init.sql         # PostgreSQL schema
├── n8n/
│   └── workflows/       # n8n workflow exports (JSON)
│       └── whatsapp_lead_router.json
├── scripts/
│   ├── setup.sh
│   └── submit_templates.py    # Submit WhatsApp templates to Meta
├── .env.example
└── docker-compose.yml
```

---

## WhatsApp Message Templates

Three templates required for compliance (submit before launch):

| Template | Purpose | Trigger |
|----------|---------|---------|
| `wa_welcome_ctwa` | First message after CTWA click | CTWA session opened |
| `wa_followup_24h` | Follow-up for non-responders | 24h after T1, no reply |
| `wa_demo_invite` | Demo booking invitation | BANT qualified lead |

Submit templates via:
```bash
python scripts/submit_templates.py
```

---

## Lead Routing Logic

```
Incoming lead (phone number)
       │
       ▼
Phone prefix check
  +7 (Russia) ──────────────────► Telegram AI Agent (V6/impl-2)
  Other (Global) ───────────────► WhatsApp pipeline
                                      │
                                      ▼
                               Apollo.io enrichment
                                      │
                                      ▼
                               ICP scoring (0–100)
                                 Score ≥ 60 → High priority: immediate T1 + Flow
                                 Score 30–59 → Medium: T1 → nurture sequence
                                 Score < 30 → Low: drip only
```

---

## WhatsApp Flows (Qualification Form)

Built in Meta's WhatsApp Flows builder (no-code). Embedded into the welcome message:

- **Screen 1**: Company info (name, industry dropdown, size range)
- **Screen 2**: Marketing setup (current tools, ad budget range)
- **Screen 3**: Goal (what brings you here — radio buttons)
- **Screen 4**: Contact info (email, preferred call time)

Flow response → webhook → Apollo enrichment → HubSpot deal creation → rep notification.

---

## CTWA Campaign Setup

Create these campaign types in Google Ads and Meta:

**Google Ads CTWA:**
- Campaign type: Performance Max with WhatsApp CTA
- Target: 3 ICP asset groups (CMO, Head of Marketing, Marketing Analyst)
- Budget: $500/mo initial

**Meta Lead Ads → WhatsApp:**
- Destination: WhatsApp Business number
- Lead form: minimized (name + phone only; qualification via Flow)

Track CPQL (cost-per-qualified-lead) per source via UTM + HubSpot source field.

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/webhook/whatsapp` | Meta Cloud API webhook (messages + Flow responses) |
| GET | `/webhook/whatsapp` | Webhook verification (Meta challenge) |
| POST | `/webhook/hubspot` | HubSpot deal update notifications |
| GET | `/api/leads` | List all leads with status |
| GET | `/api/leads/{id}` | Lead detail + conversation history |
| POST | `/api/leads/{id}/qualify` | Manually mark lead as qualified |
| POST | `/api/messages/send` | Send outbound WhatsApp message |
| GET | `/api/analytics` | Outreach performance dashboard |
| GET | `/health` | Health check |

---

## Environment Variables

See `.env.example`. Key sections:

- **Meta/WhatsApp**: Phone number ID, Business Account ID, Access Token, Webhook Verify Token
- **360Dialog**: API key (alternative BSP)
- **HubSpot**: Private app token, Pipeline ID
- **Apollo.io**: API key
- **Anthropic**: API key for AI qualification
- **Telegram**: Bot token + routing to impl-2

---

## Drip Sequence Schedule

After WhatsApp Flow completion (opted-in leads):

| Touchpoint | Timing | Content |
|-----------|--------|---------|
| T0 | Immediate | Welcome + value statement + free insight report |
| T1 | +24h | Case study with metrics |
| T2 | +72h | Educational content (analytics methodology) |
| T3 | +7d | Demo offer with calendar link |
| T4 | +14d | Urgency variant or breakup message |

All templates pre-approved by Meta. Sent Mon–Fri 09:00–17:00 recipient local time.
