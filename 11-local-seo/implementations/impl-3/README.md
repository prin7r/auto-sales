# Impl-3: Semrush Local + n8n Yandex Bridge

**Rank 3 — Variant 3 (Score: 7.22)**  
**Type:** SaaS-led GBP automation + custom Yandex bridge — best for teams with existing Semrush subscriptions  
**Monthly Cost:** $55–100/month (excluding base Semrush) | $175–210/month (including Semrush)  
**Setup Time:** 1–2 weeks  
**Automation Level:** 78%

## Why This Architecture

For a B2B marketing analytics company already paying for Semrush (keyword research, competitive analysis),
the Semrush Local AI Agent add-on ($30–60/month) is an obvious extension. It provides:

- **Semrush Local AI Agent** — autonomous GBP management (posts, reviews, photos, 70+ directory sync)
- **n8n Yandex bridge** — daily Yandex Business review monitoring + Claude RU responses
- **Unified reporting** — n8n aggregates Semrush Local + Yandex.Metrica into weekly Google Sheets report

> Only viable if already on Semrush. If not, use impl-2 (SE Ranking + n8n) instead.

## Architecture

```
Semrush Local AI Agent
    ├── GBP post publishing (2×/week) — 95% automated
    ├── GBP review responses (all ratings) — 90% automated
    ├── GBP photo uploads — 90% automated
    ├── 70+ directory listing sync — 85% automated
    ├── Local rank tracking (geo-grid, 25×25 map)
    └── NAP consistency monitoring

n8n (self-hosted)
    ├── WF-1: Yandex Business daily review monitor → Claude RU response → auto-post
    ├── WF-2: Weekly unified report → Google Sheets + Telegram
    └── WF-3: Monthly NAP consistency check

Claude API
    └── Russian-language review responses for Yandex Business
```

## Directory Structure

```
impl-3/
├── n8n-workflows/
│   ├── wf-1-yandex-review-responder.json   # Daily Yandex review monitor + Claude responses
│   ├── wf-2-unified-reporting.json          # Weekly Semrush + Yandex.Metrica → Sheets
│   └── wf-3-nap-consistency-check.json     # Monthly NAP audit
├── scripts/
│   ├── setup-semrush.sh                    # Semrush Local configuration guide
│   └── yandex-oauth.py                     # Yandex Business OAuth2 token helper
├── config/
│   ├── business-profile.json               # Business info for Semrush + n8n
│   └── review-response-templates.json      # Claude prompt templates (RU + EN)
├── templates/
│   └── weekly-report-template.md           # Report format
├── .env.example
├── docker-compose.yml
└── README.md
```

## Setup

### Prerequisites

- Semrush Pro subscription (existing or new)
- Semrush Local add-on ($30–60/location)
- n8n (self-hosted on $10/month VPS, or n8n Cloud)
- Claude API key
- Yandex Business API OAuth2 credentials
- Telegram bot for team notifications

### Step 1: Semrush Local Setup (Week 1, Day 1–2)

1. Log in to Semrush → App Center → Semrush Local
2. Add Location: enter NAP data (Name, Address, Phone)
3. Connect Google Business Profile account
4. Configure AI Agent settings:
   - Business description (2-3 sentences about your analytics company)
   - Target keywords (3-5 core B2B keywords)
   - Posting topics (case studies, analytics tips, client results, product features)
   - Tone: Professional, authoritative, data-driven
   - Posting frequency: 2×/week

5. Verify first automated post appears within 24 hours

### Step 2: Yandex Business API Access (Week 1, parallel)

```bash
# Yandex Business API requires OAuth application registration
# 1. Register app at: https://oauth.yandex.ru
# 2. Set permission: ynx:write (Yandex Business)
# 3. Get authorization code, exchange for access token

python3 scripts/yandex-oauth.py
```

### Step 3: n8n Deployment

```bash
# Start n8n via Docker
docker-compose up -d n8n

# Access n8n at: http://localhost:5678
# Import workflows:
#   n8n-workflows/wf-1-yandex-review-responder.json
#   n8n-workflows/wf-2-unified-reporting.json
#   n8n-workflows/wf-3-nap-consistency-check.json
```

Configure n8n credentials:
- Yandex Business API (HTTP Header Auth: `Authorization: OAuth YOUR_TOKEN`)
- Anthropic Claude API (HTTP Header Auth: `x-api-key: YOUR_KEY`)
- Google Sheets OAuth2
- Telegram Bot API
- Yandex.Metrica OAuth2

### Step 4: Google Sheets Dashboard

Create a Google Sheet with these tabs:
- `GBP Performance` — pulled from Semrush Local API
- `Yandex Reviews` — Yandex review log
- `Rank Tracking` — Semrush Local geo-grid positions
- `Weekly Summary` — n8n WF-2 writes here weekly

### Step 5: Test End-to-End

```bash
# Test Yandex review responder manually
# In n8n: WF-1 → Execute manually → check Yandex Business for new response

# Test unified report
# In n8n: WF-2 → Execute manually → check Google Sheets for data
```

## Workflow Details

### WF-1: Yandex Review Responder (Daily, 09:00)

1. Fetch new reviews from Yandex Business API (last 24h)
2. For each new review:
   - 4-5 ★: generate Russian response via Claude → auto-post
   - 1-3 ★: generate response draft → Telegram alert to team for approval
3. Log all responses to Google Sheets `Yandex Reviews` tab

### WF-2: Weekly Unified Report (Monday, 08:00)

1. Pull GBP metrics from Semrush Local API
2. Pull traffic data from Yandex.Metrica API
3. Write combined data to Google Sheets `Weekly Summary`
4. Send Telegram digest with key metrics

### WF-3: Monthly NAP Check (1st of month, 09:00)

1. Pull NAP data from Semrush Local directory monitoring
2. Check for inconsistencies across top 10 directories
3. Send Telegram alert if any NAP discrepancies found

## Capabilities Map

| Capability | Tool | Automation |
|-----------|------|-----------|
| GBP posts (2×/week) | Semrush Local AI Agent | 95% |
| GBP review responses | Semrush Local AI Agent | 90% |
| GBP photo uploads | Semrush Local AI Agent | 90% |
| 70+ directory sync | Semrush Local AI Agent | 85% |
| Local rank tracking | Semrush Local geo-grid | 100% |
| NAP consistency | Semrush Local audit | 100% |
| Yandex review responses | n8n + Claude RU | 80% |
| Yandex post publishing | n8n (API limited) | 30% |
| Competitor comparison | Semrush Local | 100% |
| Weekly unified report | n8n + Google Sheets | 80% |

## Cost Breakdown

| Tool | Purpose | Monthly Cost |
|------|---------|-------------|
| Semrush Pro (existing) | SEO platform | $119.95 (likely existing) |
| Semrush Local (1 location) | GBP AI Agent + 70 directories | $30–60 |
| n8n self-hosted | Yandex automation | $10 |
| Claude API | Russian review responses | $15–30 |
| **Total (excl. Semrush base)** | | **$55–100/month** |
| **Total (incl. Semrush)** | | **$175–210/month** |

## Risks & Limitations

| Risk | Mitigation |
|------|-----------|
| Requires Semrush subscription | Only choose this variant if already on Semrush |
| Yandex posting API is limited (30% automation) | Supplement with 2×/month manual Yandex posts |
| No native 2GIS/Flamp/Zoon coverage | Add RocketData ($50-100/mo) if Russian directories become priority |
| No Yandex rank tracking | Add SE Ranking ($65/mo) if Yandex rank measurement needed |

## Success Metrics

| Metric | 30-day Target | 90-day Target |
|--------|-------------|--------------|
| GBP posts published | 8 | 24 |
| Review response rate | >90% | >95% |
| Yandex review response rate | >80% | >90% |
| Directory accuracy | 90%+ | 95%+ |
| Local organic traffic | baseline | +15% |
