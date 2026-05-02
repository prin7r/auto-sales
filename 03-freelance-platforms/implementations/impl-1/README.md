# impl-1: n8n Multi-Platform Freelance Lead Monitor

**Architecture:** n8n Low-code Workflow  
**Time-to-Value:** 2–3 days  
**Monthly Cost:** ~$92–107/month  
**Target:** B2B marketing analytics company, global platforms (Upwork, Freelancer.com, Guru, PeoplePerHour)

---

## Overview

This implementation monitors 4 global freelance platforms via RSS feeds, scores incoming jobs with AI (claude-4.5-haiku via OpenRouter), generates personalized proposals for high-score leads (claude-sonnet-4-6), and routes them to Telegram for human review before manual submission.

**Pipeline flow:**
```
Vollna RSS (Upwork) ──┐
Freelancer.com RSS ───┤
Guru.com RSS ─────────┤→ Merge → Dedup (Sheets) → AI Score → [≥7] → AI Proposal → Telegram → Manual Submit
PeoplePerHour RSS ────┘
```

---

## Prerequisites

### Accounts Required

| Service | Plan | Cost | Purpose |
|---------|------|------|---------|
| [Vollna.com](https://vollna.com) | Agency | $62/mo | Upwork RSS proxy (Upwork disabled native RSS Aug 2024) |
| [n8n Cloud](https://n8n.io) | Starter | $20/mo | Workflow orchestration (or self-hosted free) |
| [OpenRouter.ai](https://openrouter.ai) | Pay-per-use | ~$10–25/mo | AI scoring + proposal generation |
| Telegram | Free | $0 | Job alerts + inline approval buttons |
| Google Sheets | Free (Google account) | $0 | Dedup + audit log |

### For Self-Hosted n8n (alternative to n8n Cloud)
- VPS with 1 CPU, 1GB RAM (e.g., Hetzner CX21 ~$5/mo)
- Docker + Docker Compose installed
- Domain or IP with port 5678 accessible

---

## Quick Start

### Step 1: Environment Setup

```bash
cp .env.example .env
# Fill in all values in .env
```

### Step 2: Google Sheets Setup

1. Create a new Google Sheet named **"Freelance Lead Tracker"**
2. Create these tabs (exact names matter):
   - `jobs_seen` — deduplication store
   - `jobs_log` — full audit trail
   - `proposals` — approved proposals ready to send
3. Share the sheet with your Google Service Account email (from credentials JSON)
4. Copy the Sheet ID from the URL: `https://docs.google.com/spreadsheets/d/SHEET_ID_HERE/edit`

See `schemas/google-sheets-schema.md` for column definitions.

### Step 3: Telegram Bot Setup

```bash
# 1. Open Telegram, message @BotFather
# 2. Send: /newbot
# 3. Choose name: "Freelance Lead Bot" (or any)
# 4. Copy the token → TELEGRAM_BOT_TOKEN in .env

# 5. Get your chat ID:
#    - Message your bot once
#    - Run:
curl "https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates"
#    - Find "chat":{"id": 123456789} → TELEGRAM_CHAT_ID in .env
```

### Step 4: Vollna Setup

1. Register at [vollna.com](https://vollna.com) → Agency plan
2. Connect your Upwork Business Manager account
3. Create a search with your filters (see `config/vollna-filters.md`)
4. Copy the RSS feed URL → `VOLLNA_RSS_URL` in .env

### Step 5: n8n Setup

**Option A — n8n Cloud:**
1. Sign up at [n8n.io](https://n8n.io)
2. Go to **Workflows → Import**
3. Upload `workflow.json`
4. Configure credentials (Google Sheets, Telegram, HTTP)

**Option B — Self-hosted (Docker):**
```bash
docker-compose up -d
# n8n available at http://localhost:5678
# Default login: admin / changeme (set N8N_BASIC_AUTH_PASSWORD)
```

### Step 6: Configure n8n Credentials

In n8n UI → Settings → Credentials, add:

1. **Google Sheets OAuth2** — use `config/google-service-account.json`
2. **Telegram API** — paste `TELEGRAM_BOT_TOKEN`
3. **OpenRouter HTTP** — Header: `Authorization: Bearer <OPENROUTER_API_KEY>`

### Step 7: Configure Workflow Variables

In n8n, open the workflow → Edit the **"Config"** node (first node, type: Set):

```
SHEET_ID          → your Google Sheets ID
SHEET_SEEN_TAB    → jobs_seen
SHEET_LOG_TAB     → jobs_log
SHEET_PROPS_TAB   → proposals
SCORE_THRESHOLD   → 7
TELEGRAM_CHAT_ID  → your chat ID
```

### Step 8: Activate

1. Click **"Activate"** toggle in n8n
2. The workflow runs every 30 minutes
3. First run populates `jobs_seen` without sending alerts (dedup bootstrap)

---

## Running the AI Scripts Standalone

The TypeScript scripts in `scripts/` can run independently of n8n (useful for testing prompts):

```bash
# Install Deno (runtime)
curl -fsSL https://deno.land/install.sh | sh

# Score a single job
deno run --allow-net --allow-env scripts/score-job.ts \
  --title="Marketing Analytics Dashboard" \
  --description="We need a data analyst..." \
  --budget="$500-1500"

# Generate a proposal
deno run --allow-net --allow-env scripts/generate-proposal.ts \
  --job-id="job_123" \
  --title="Marketing Analytics Dashboard" \
  --description="We need a data analyst..."
```

---

## File Structure

```
impl-1/
├── README.md                     # This file
├── .env.example                  # Environment variables template
├── docker-compose.yml            # Self-hosted n8n setup
├── workflow.json                 # n8n workflow (import this)
├── scripts/
│   ├── score-job.ts              # AI scoring standalone script (Deno)
│   ├── generate-proposal.ts      # AI proposal generation (Deno)
│   └── test-pipeline.ts          # End-to-end pipeline test
├── config/
│   ├── vollna-filters.md         # Recommended Vollna search filters
│   ├── scoring-prompt.md         # AI scoring system prompt
│   └── proposal-prompt.md        # AI proposal system prompt
└── schemas/
    ├── google-sheets-schema.md   # Column definitions for all tabs
    └── lead-schema.ts            # TypeScript types for lead data
```

---

## Monitoring & Metrics

After 30 days, check these KPIs in `jobs_log` tab:

| Metric | Target | How to Check |
|--------|--------|--------------|
| Jobs processed/day | 50–200 | Count rows by date in `jobs_log` |
| High-score jobs (≥7) | 10–30% | Filter `score >= 7` |
| Proposals sent | 5–15/day | Count `status=sent` in `proposals` |
| Upwork View Rate (PVR) | >30% | Check Upwork dashboard manually |
| Reply Rate | >10% | Log replies manually in `proposals` |

---

## Troubleshooting

**No jobs appearing:**
- Check Vollna RSS URL is valid (open in browser, should show XML)
- Check n8n execution log for HTTP errors
- Verify Google Sheets credentials have edit access

**All jobs get score < 7:**
- Edit the scoring system prompt in `config/scoring-prompt.md`
- Lower `SCORE_THRESHOLD` to 6 temporarily
- Review 10 rejected jobs manually to calibrate

**Telegram not sending:**
- Verify bot token is correct
- Send `/start` to your bot first (required for first message)
- Check chat ID is correct (use `getUpdates` API)

**Google Sheets rate limit errors:**
- n8n retries automatically
- If persistent, upgrade to batch writes (see `scripts/batch-sheets-writer.ts`)

---

## Upgrade Path

This is **Step 1** in the evolution:
- **→ impl-2** (SaaS Hybrid): Add Kwork/FL.ru coverage via Reamaze + Telegram scraping
- **→ impl-3** (Intelligence Platform): Replace n8n with LangGraph agents, add competitor intel
