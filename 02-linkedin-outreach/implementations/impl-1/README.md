# Implementation 1: n8n + Unipile + Claude AI + Airtable

**Category:** n8n / API-First Architecture  
**Weighted Score:** 4.44 (highest ranked of all 10 variants)  
**Monthly Cost:** $75–100/mo  
**Daily Throughput:** 10–20 LinkedIn invitations/day  
**Target Volume:** 300–600 leads/month  

---

## What This Does

A fully automated LinkedIn outreach pipeline for B2B marketing analytics:

1. **Discovers leads** from LinkedIn post reactions (post engagement intent signal)
2. **Sends personalized connection requests** via Claude claude-4.5-haiku (Russian + English)
3. **Monitors acceptances** every 2 hours and triggers message sequences
4. **Runs 4-step DM sequences** with Claude-generated personalized messages
5. **Classifies replies** (INTERESTED / QUESTION / SCHEDULING / NOT_INTERESTED)
6. **Alerts via Telegram** with approve/edit controls for hot replies

All LinkedIn actions go through Unipile's commercial API — no browser automation, no cookie scraping, minimal ban risk.

---

## Architecture

```
LinkedIn Post Reactions
        ↓
  Unipile API (session manager)
        ↓
    n8n Orchestrator (5 flows)
        ↓
  ┌─────────────────────────────┐
  │ Flow 1: Lead Sourcing       │  → Airtable CRM (Leads table)
  │ Flow 2: Connection Sender   │  → Claude claude-4.5-haiku (personalization)
  │ Flow 3: Acceptance Monitor  │  → Telegram (human approval gate)
  │ Flow 4: Message Sequence    │
  │ Flow 5: Reply Intelligence  │
  └─────────────────────────────┘
```

---

## Prerequisites

### Accounts Required

| Service | Plan | Cost | Sign-Up URL |
|---------|------|------|-------------|
| Unipile | Standard (10 accounts) | $55/mo | https://www.unipile.com |
| Anthropic | Pay-as-you-go | ~$10–15/mo | https://console.anthropic.com |
| Airtable | Free (up to 1,200 rows) | $0 | https://airtable.com |
| Telegram | Any account | $0 | https://t.me/BotFather |
| n8n | Self-hosted | $0 (+ server $4–10/mo) | https://n8n.io |

### Optional Enrichment

| Service | Plan | Cost |
|---------|------|------|
| LinkdAPI | Free (300 req/mo) | $0 |
| Google AI Studio (Gemini 2.5 Flash) | Pay-as-you-go | $3–8/mo |

---

## Setup Guide

### Step 1: Deploy n8n (15 min)

Option A — Docker on any Linux VPS (recommended, Hetzner CX11 = $4.51/mo):

```bash
# Install Docker
curl -fsSL https://get.docker.com | sh

# Clone this repo or upload docker-compose.yml
cp docker-compose.yml /opt/n8n/
cd /opt/n8n

# Copy and fill in environment variables
cp .env.example .env
nano .env

# Start n8n
docker compose up -d

# View logs
docker compose logs -f n8n
```

n8n will be available at `http://your-server-ip:5678`

Option B — n8n Cloud (no server management, $20/mo):
- Sign up at https://app.n8n.cloud
- Skip docker-compose.yml entirely
- Use the cloud credentials manager for all API keys

### Step 2: Configure Airtable Base (20 min)

1. Go to https://airtable.com → Create new base → Name: "LinkedIn Outreach CRM"
2. Create 3 tables using the schema in `airtable-schema.json`

   OR use the quick setup script:
   ```bash
   cd scripts/
   npm install
   AIRTABLE_API_KEY=your_key AIRTABLE_BASE_ID=your_base node setup-airtable.js
   ```

3. Note your Base ID from the URL: `https://airtable.com/appXXXXXXXX/...` → `appXXXXXXXX`

### Step 3: Connect LinkedIn via Unipile (10 min per account)

1. Log in to https://app.unipile.com
2. Go to Accounts → Add Account → LinkedIn
3. Complete OAuth (you may need 2FA code from your phone)
4. Copy your **Account ID** (format: `acc_xxxxxxxxxxxx`) — needed for API calls
5. Copy your **API Key** from Settings → API Keys

Verify the connection:
```bash
curl -X GET "https://api2.unipile.com:13465/api/v1/users/me" \
  -H "X-API-KEY: your_unipile_api_key"
```

Expected response: `{"id": "acc_xxx", "name": "Your Name", "provider": "LINKEDIN"}`

### Step 4: Get Anthropic API Key (5 min)

1. Go to https://console.anthropic.com → API Keys → Create Key
2. Set a usage limit: Settings → Billing → Set monthly limit to $25
3. Test:
   ```bash
   curl https://api.anthropic.com/v1/messages \
     -H "x-api-key: your_key" \
     -H "anthropic-version: 2023-06-01" \
     -H "content-type: application/json" \
     -d '{"model":"claude-haiku-4-5","max_tokens":100,"messages":[{"role":"user","content":"Say hello"}]}'
   ```

### Step 5: Create Telegram Bot (5 min)

1. Open Telegram → search `@BotFather` → `/newbot`
2. Name: `LinkedIn Outreach Bot` → username: `yourname_outreach_bot`
3. Copy the bot token (format: `123456789:AAxxxxxx`)
4. Find your chat ID:
   ```bash
   curl "https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates"
   ```
   Send any message to your bot first, then run this. Find `"chat":{"id":XXXXXX}` in the response.

### Step 6: Import n8n Workflows (10 min)

1. Open n8n → Workflows → Import from File
2. Import `workflow.json`
3. You'll see 5 workflows imported:
   - `LI-01: Lead Sourcing from Post Engagement`
   - `LI-02: Connection Request Sender`
   - `LI-03: Acceptance Monitor`
   - `LI-04: Message Sequence Dispatcher`
   - `LI-05: Reply Intelligence & Telegram Alerts`

4. For each workflow, open it and update the credentials:
   - HTTP Request nodes → select your Unipile credential
   - Airtable nodes → select your Airtable credential
   - Telegram nodes → select your Telegram credential

### Step 7: Configure Environment Variables

Copy `.env.example` to `.env` and fill in all values:

```bash
cp .env.example .env
```

See `.env.example` for full documentation of each variable.

### Step 8: Test with Sandbox Leads (30 min)

Before running on real prospects:

1. In Airtable → Leads table → manually add 3 test records with:
   - LinkedIn URL of people who know you / agreed to test
   - Status: `new`

2. In n8n → open `LI-02: Connection Request Sender` → click "Test Workflow"
3. Verify:
   - Claude generates a personalized note (check n8n execution log)
   - Unipile API call returns 200
   - Airtable record updates to `invite_sent`
   - Telegram notification arrives

---

## Safety Configuration

### Daily Limits (apply in n8n workflow settings)

| Action | New Account (<30 days) | Warmed Account |
|--------|:----------------------:|:--------------:|
| Connection invitations | 10/day | 20/day |
| Direct messages | 20/day | 40/day |
| Profile views | 30/day | 60/day |

### Timing Rules

- Send only: Monday–Friday, 9:00 AM – 6:00 PM (account's local timezone)
- Saturday: 1 batch maximum at 10 AM
- Sunday: no sends
- Between invitations: 3–7 minutes random delay (already configured in workflow)

### Account Warm-Up (first 2 weeks)

Week 1: 5 invitations/day  
Week 2: 10 invitations/day  
Week 3+: 15–20 invitations/day  

Monitor your LinkedIn SSI score weekly: https://www.linkedin.com/sales/ssi

### Red Flags to Monitor

- Acceptance rate drops below 20% → pause, revise message
- Unipile dashboard shows `rate_limit` warnings → reduce volume 50% for 3 days
- LinkedIn asks for phone verification → complete it, reduce volume for 1 week

---

## Message Templates

All templates are in `templates/messages.yaml`. Claude uses these as system context + fills in prospect details.

### Connection Request Template (Russian)
```
Максимум 280 символов. Нет общих фраз ("интересный профиль").
Конкретная привязка к роли/компании. Профессиональный тон.
```

### Connection Request Template (English)
```
Max 280 chars. No generic openers. 
Reference specific role or company context. No "I came across your profile."
```

---

## Monitoring & Reporting

### Weekly KPIs to Track in Airtable

Create an Airtable view with these grouped metrics:

| Metric | Formula | Target |
|--------|---------|--------|
| Invitation Acceptance Rate | connected / invite_sent | >30% |
| Message Reply Rate | replied / messaged | >15% |
| Meeting Book Rate | booked / replied | >20% |
| Total Pipeline | all statuses | — |

### Telegram Daily Digest

Flow LI-01 sends a daily summary at 8:30 AM:
```
📊 LinkedIn Outreach — [Date]
New leads added: X
Invites sent today: X  
New connections: X
Replies received: X
Hot leads (action needed): X
```

---

## Troubleshooting

### Unipile returns 401
→ API key expired or rotated. Regenerate in Unipile dashboard → update n8n credential.

### n8n workflow stuck in "waiting"
→ Check the Wait node delay settings. In test mode, reduce delays to 10 seconds.

### Airtable "INVALID_PERMISSIONS" error  
→ Your Airtable PAT needs `data.records:read` and `data.records:write` scopes. Regenerate with correct scopes.

### Claude returns empty message
→ Check Anthropic API key. Verify model name is `claude-haiku-4-5` (not `claude-haiku`).

### Telegram bot not responding
→ Send `/start` to your bot first. Check chat ID is correct (negative for groups, positive for DMs).

---

## Scaling Up

When ready to scale beyond 20/day:

1. **Add second LinkedIn account** → connect in Unipile → update `UNIPILE_ACCOUNT_ID_2` in .env
2. **Upgrade Airtable** to Plus ($10/mo) when approaching 1,000 rows
3. **Add Clay enrichment** → install the Clay n8n community node → enrich before invite
4. **Add Apify signal detection** → Apify LinkedIn Reactions Actor → auto-populate lead queue

---

## File Structure

```
impl-1/
├── README.md                    ← this file
├── .env.example                 ← all required env vars
├── docker-compose.yml           ← n8n self-hosted setup
├── workflow.json                ← n8n import file (all 5 flows)
├── airtable-schema.json         ← Airtable base definition
├── templates/
│   └── messages.yaml            ← AI prompt templates per sequence step
├── scripts/
│   ├── setup-airtable.js        ← Airtable base setup automation
│   ├── personalize.ts           ← Claude personalization logic (standalone)
│   └── classify-reply.ts        ← Reply intent classifier
└── config/
    └── icp-filters.yaml         ← ICP definition for lead filtering
```
