# Implementation 2: Expandi + Trigify + Clay + HubSpot (SaaS Intelligence Stack)

**Category:** SaaS-based | PLACE 2 in weighted ranking  
**Weighted Score:** ~4.05 (enhanced SaaS stack)  
**Setup time:** 8–12 hours across 5–7 days  
**Time to first outreach:** 48–72 hours

Zero infrastructure. No code required for core operation. Entire LinkedIn outbound running within 48 hours of signing up. Pure SaaS stack optimized for fast launch, signal-driven personalization, and professional brand safety.

## Why This Stack

- **Expandi** (not Dripify) — higher AI personalization ceiling, GIF/image messaging, dedicated IP per account, smarter sequences
- **Trigify** — behavioral signal detection (job changes, post engagement, hiring intent) for intent-based targeting
- **Clay** (free 100 credits/mo) — profile enrichment (tech stack, funding signals, company pain) for top-priority leads
- **HubSpot Free** — CRM with native Expandi integration, full pipeline visibility
- **Zapier** — lightweight glue between Trigify signals and Expandi campaigns

## Architecture Overview

```
LinkedIn Search / Trigify signals
        │
        ▼
   [Trigify] ──────────────────────────────────────────────────────┐
   Signal A: Job changes (new CMO/VP Marketing)                    │
   Signal B: Post engagement (your posts + competitor posts)       │
   Signal C: Hiring analytics roles (budget signal)               │
        │                                                           │
        ▼ webhook                                                   │
   [Zapier Zap 1]                                                   │
   Filter → Route to correct Expandi campaign                      │
        │                                                           │
        ▼                                                           │
   [Expandi] ◄──────────────────────────────────────────────────────┘
   Campaign A: Cold ICP (4-step, AI mode ON)
   Campaign B: Job Change Signal (3-step)
   Campaign C: Post Engagement (2-step)
        │
        ├── Connection accepted → [Zapier Zap 3] → HubSpot contact created
        │
        ├── Reply received → [Zapier Zap 2] → Telegram alert + HubSpot update
        │
        └── Meeting interest → Manual HubSpot deal creation
              │
              ▼
   [Clay] (monthly enrichment for top 100 leads)
   Tech stack detection → Funding signals → Company pain
        │
        ▼
   Expandi custom fields updated with Clay insight
   → More personalized follow-up copy
```

## Tool Stack and Costs

| Tool | Plan | Monthly Cost | What it does |
|------|------|:------------:|-------------|
| **Expandi** | Business | $79–99/mo | LinkedIn automation, AI message personalization, dedicated IP |
| **Trigify** | Starter | $49/mo | Job change + post engagement signals |
| **Clay** | Free / Starter | $0–149/mo | Lead enrichment (tech stack, funding, pain) |
| **HubSpot** | Free CRM | $0 | CRM, pipeline, contact management |
| **Zapier** | Starter | $19/mo | Automation glue between tools |
| **Total (minimal)** | | **~$147/mo** | No Clay upgrade needed for <100 leads/mo |
| **Total (with Clay Starter)** | | **~$296/mo** | For >500 leads/month enrichment volume |

**Recommendation:** Start with Clay Free (100 credits/month). Upgrade to Starter ($149/mo) only when processing >500 leads/month.

## Quick Start

### Prerequisites

- LinkedIn account (warmed, 500+ connections ideal)
- Credit card for Expandi + Trigify + Zapier subscriptions
- Node.js 22+ (only needed for optional scripts — not for core operation)

### Day 1: Core Setup (2 hours)

```bash
# 1. Copy environment config
cp .env.example .env

# 2. Run setup checklist wizard
./scripts/setup.sh
```

The setup script prints a day-by-day checklist. Core steps:

1. **Expandi** account + LinkedIn connection + warm-up enabled
2. **Trigify** signals configured (job changes + post engagement)
3. **Zapier** glue Zaps built (Trigify → Expandi, Expandi Reply → Telegram)
4. **HubSpot** free CRM + Expandi integration
5. Campaigns built in Expandi (see `config/campaigns.yaml`)
6. Test with 5 known contacts from your network

### Optional: Install Node.js scripts

```bash
npm install

# Weekly stats report
npm run stats
npm run stats:telegram     # Send to Telegram

# Clay enrichment
npm run clay:export        # Export prioritized leads for Clay
npm run clay:import -- --file clay-enriched.csv  # Re-import enrichment data

# Alternative to Zapier (if you want zero monthly Zapier cost)
npm run webhook:start      # Start Trigify webhook server locally + ngrok
```

## Configuration Files

All configuration is in `/config/` — read these before setting up the tools:

| File | What it configures |
|------|-------------------|
| `config/campaigns.yaml` | Expandi campaign sequences, message templates, safety settings |
| `config/trigify-signals.yaml` | Trigify signal monitors (job changes, post engagement, hiring) |
| `config/hubspot-schema.json` | HubSpot contact properties, pipeline stages |

## Zapier Flows

Three Zaps connect all tools. See `/zapier/` for step-by-step build instructions:

| Zap | Trigger | Actions |
|-----|---------|---------|
| `zap-1-trigify-to-expandi.json` | Trigify webhook | Filter → Route to Expandi campaign → Telegram notify |
| `zap-2-expandi-reply-to-telegram.json` | Expandi reply webhook | Telegram alert → HubSpot contact update |
| `zap-3-expandi-connection-to-hubspot.json` | Expandi connection accepted | HubSpot contact create + note |

## Campaign Sequences

See `templates/message-templates.yaml` for all message copy with English + Russian variants.

### Campaign A: Cold ICP Outreach (4 steps)

**Audience:** CMO, VP Marketing, Head of Analytics — B2B SaaS, 50–500 employees  
**Trigger:** Manual lead import from LinkedIn search  
**AI Mode:** ON (Expandi enriches with prospect's recent posts)

| Step | Type | Timing | Content |
|------|------|--------|---------|
| 1 | Connection note (280 chars) | Day 0 | Personalized intro referencing their role |
| 2 | DM | Day 1 after accept | Value statement, no pitch |
| 3 | DM | Day 5 | Industry insight / framework offer |
| 4 | DM | Day 10 | Soft CTA (15-min call) |

### Campaign B: Signal — Job Change (3 steps)

**Trigger:** Trigify detects new CMO/VP Marketing joining ICP company  
**Logic:** Compressed to 3 steps — signal is already warm  
**Timing:** Within 48h of signal detection (recency is the edge)

### Campaign C: Signal — Post Engagement (2 steps)

**Trigger:** Trigify detects prospect liked/commented on your post or competitor analytics post  
**Logic:** Very short — they already showed interest in the topic

## Safety Configuration

Configured in Expandi dashboard. Match these settings exactly:

```yaml
First 2 weeks (warm-up period):
  max_connections_per_day: 10
  working_hours: 08:00–19:00
  weekend_mode: ON (50% volume)
  auto_limits: ON

After warm-up (week 3+):
  max_connections_per_day: 15–20
  working_hours: 08:00–19:00
  weekend_mode: ON

Dedicated IP: Verify in Expandi → Accounts → IP address
  Must match the country where your LinkedIn account was created
```

**Monitor weekly:**
- LinkedIn SSI (Social Selling Index): `linkedin.com/sales/ssi`
- Target SSI: >60 before scaling
- Acceptance rate: should be >25% (pause + revise if below)
- Reply rate: should be >3% (optimize messages if below)

```bash
# Weekly metrics check
npm run stats:telegram
```

## Clay Enrichment Workflow

Monthly process for top 100 leads (fits in free 100-credit tier):

```bash
# 1. Export your current Expandi leads
#    Expandi → Campaigns → Export Prospects → CSV

# 2. Run enrichment prioritizer
npm run clay:export -- --file expandi-export.csv --limit 100

# Output: clay-batch-YYYY-MM-DD.csv (top 100 by signal strength)

# 3. Import to Clay
#    clay.com → New Table → Import CSV → clay-batch-YYYY-MM-DD.csv

# 4. In Clay, add these enrichment columns:
#    - Hunter.io (email verification)
#    - Clearbit (company data, tech stack)
#    - Recent funding (Crunchbase via Clay)
#    - Claygent: "What marketing analytics tools does {company} use?"
#    - Claygent: "What marketing challenges does {company} face based on their blog/case studies?"

# 5. Export enriched data from Clay

# 6. Re-import to update Expandi + HubSpot
npm run clay:import -- --file clay-enriched-export.csv
```

## HubSpot Pipeline

Create this pipeline in HubSpot → Sales → Pipelines:

| Stage | Probability | Trigger |
|-------|:-----------:|---------|
| New Lead | 5% | Expandi: added to campaign |
| Invite Sent | 10% | Expandi: connection request sent |
| Connected | 20% | Expandi: connection accepted (auto via Zap 3) |
| Messaged | 25% | Expandi: first message sent |
| Replied - Interested | 50% | Manual update after Telegram alert |
| Call Booked | 70% | Manual update |
| Proposal Sent | 85% | Manual update |
| Closed Won | 100% | Manual update |
| Closed Lost | 0% | Manual update |

## Telegram Notifications

You receive a Telegram alert for:
- Every reply (via Zap 2)
- Every accepted connection where signal type = job_change (high-priority)
- Weekly performance report (run manually or schedule as cron)

To set up Telegram Bot:
1. Message `@BotFather` on Telegram
2. `/newbot` → follow prompts → copy token
3. Message your bot once to get your chat ID: `https://api.telegram.org/bot<TOKEN>/getUpdates`
4. Add both to `.env`

## Timeline

| Day | Milestone |
|-----|-----------|
| 1 | Expandi connected + warm-up started |
| 2 | Trigify signals live + Zapier Zaps built |
| 3 | Campaigns created + HubSpot connected |
| 4 | HubSpot pipeline + properties configured |
| 5–7 | Test with 5 network contacts end-to-end |
| 7 | First real batch: 10 leads/day launched |
| 14 | Review acceptance rates — adjust if <25% |
| 21 | First Clay enrichment cycle for top 100 leads |
| 30 | Scale to 15–20 connections/day |
| 45 | Review: reply rates, hot leads, adjust messaging |

**Total active setup time: 8–12 hours**

## Russian Market Notes

For Russian LinkedIn prospects:
- Expandi dedicated IP: ensure it matches `RU` if your account is Russian
- Use Russian message templates (see `templates/message-templates.yaml` → `ru_*`)
- Trigify signal filtering: add Russian company keywords to hiring_intent signal
- If Telegram is blocked in Russia: route through proxy in Zapier HTTP step

Expandi dedicated IP check:
```
Expandi → Accounts → Your Account → IP Details → Country
Should show: Russia (or wherever you operate from)
```

## Risks and Mitigations

| Risk | Probability | Impact | Mitigation |
|------|:-----------:|:------:|-----------|
| LinkedIn account restriction | Low (API approach) | Critical | Max 15/day; enable all Expandi safety features; monitor SSI weekly |
| Low acceptance rate (<25%) | Medium | Medium | A/B test connection note copy; shorten to <200 chars; review Expandi AI suggestions |
| Trigify signal delay (>24h) | Medium | Low | Acceptable; 5-minute response not critical |
| Clay credits exhausted | High if volume >100/mo | Low | Upgrade to Starter ($149/mo); prioritize top 20% of leads |
| Expandi AI icebreaker quality | Medium | Medium | Review 20% of messages weekly in Expandi; adjust AI prompt settings |
| Zapier cost at scale (>2K tasks) | Low initially | Low | At >2,000 tasks/month, switch to self-hosted webhook server (`npm run webhook:start`) |

## Scaling Beyond 200 Leads/Month

| Volume | Change |
|--------|--------|
| <200/mo | Current stack |
| 200–500/mo | Add 1 more LinkedIn account to Expandi ($79/mo) |
| 500–1500/mo | Upgrade Clay to Starter ($149/mo); add HeyReach for multi-account (replaces/extends Expandi) |
| 1500+/mo | Migrate to Implementation 1 (n8n + Unipile) for more control |

## Cost Comparison with Implementation 1

| Metric | Impl 2 (SaaS) | Impl 1 (n8n + Unipile) |
|--------|:-------------:|:----------------------:|
| Monthly cost | $147/mo | $75–100/mo |
| Setup time | 8–12 hours | 20–30 hours |
| Time to first outreach | 48 hours | 3–4 weeks |
| Infrastructure | None | Hetzner VPS |
| Customization | Limited | Full |
| AI quality | Expandi built-in | Claude claude-4.5-haiku |
| Ideal for | Validation phase | Scaled production |

**Recommendation:** Run this implementation (Impl 2) in parallel while building Implementation 1. Use it to validate the channel, learn what messaging works, and collect data — then migrate the learnings to the more powerful stack.
