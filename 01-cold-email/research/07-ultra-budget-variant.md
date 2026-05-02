# Cold Email — Ultra-Budget Variant ($0–50/month)

**Date:** April 2026  
**Context:** B2B marketing analytics company — Russian + Global markets  
**Goal:** 80%+ of results of paid variants ($240–950/mo) at near-zero cost  
**Assumption:** LLM costs not counted (user has Claude/OpenAI subscription)

---

## Quick Summary

| Metric | Paid Variant A (n8n Full AI) | Ultra-Budget |
|--------|------------------------------|--------------|
| Monthly cost | $280–380/mo | **$4–22/mo** |
| Emails/day | 150–180 | **50–80** |
| AI personalization | Deep (Apify + Perplexity + Claude) | Moderate (Jina + Claude) |
| Email verification | ZeroBounce ($0.008/email) | python-email-validator + MX + Hunter.io free |
| Warmup | Mailreach ($25/inbox/mo) | DIY network (friends/team inboxes) |
| Lead sourcing | Apollo $49/mo + Контур.Компас | Apollo free tier (60/mo) + manual |
| CRM | HubSpot Free | HubSpot Free (same) |
| Analytics | n8n + Supabase views | Metabase self-hosted or Supabase Studio |
| Setup time | 8–16 hours | 4–8 hours |
| Automation level | 90% | ~70% |

**Where the 30% gap lives:** lead sourcing (manual vs. Apollo full) and warmup (self-managed vs. dedicated service). Everything else is near-identical.

---

## Architecture Overview

```
┌────────────────────────────────────────────────────────────────────────────┐
│                        LEAD SOURCING (free + manual)                       │
│                                                                            │
│  ┌────────────────┐    ┌────────────────────┐    ┌──────────────────────┐  │
│  │ Apollo.io      │    │ LinkedIn (manual    │    │ ЕГРЮЛ open data /   │  │
│  │ Free Tier      │    │ + Evaboot 7-day     │    │ Trigga.ru free     │  │
│  │ 60 credits/mo  │    │ trial for RU batch) │    │ trial batch)       │  │
│  └───────┬────────┘    └────────┬───────────┘    └──────────┬───────────┘  │
│          └─────────────────────┴───────────────────────────┘              │
│                                 ▼                                          │
│                    ┌────────────────────────┐                              │
│                    │   Google Sheets        │  ← free, shared с командой  │
│                    │   (master lead list)   │                              │
│                    └────────────────────────┘                              │
└───────────────────────────────────┬────────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────────┐
│                     VERIFICATION (free-tier stack)                         │
│                                                                            │
│  ┌────────────────────────────────────────────────────────────────────┐   │
│  │  Step 1: python-email-validator (local, $0)                        │   │
│  │          — syntax check + MX record lookup                         │   │
│  │          — filters ~30% of bad emails before paid API              │   │
│  │                                                                     │   │
│  │  Step 2: Hunter.io free tier (25 verifications/mo, $0)             │   │
│  │          — use only on high-priority leads (Apollo contacts)        │   │
│  │                                                                     │   │
│  │  Step 3: disposable-email-domains block list (GitHub OSS, $0)      │   │
│  │          — auto-block @mailinator, @guerrillamail etc.              │   │
│  └────────────────────────────────────────────────────────────────────┘   │
└───────────────────────────────────┬────────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────────┐
│            n8n WORKFLOW ENGINE (self-hosted on Hetzner CX11)               │
│                            €4.51/mo — shared with ALL channels             │
│                                                                            │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │ RESEARCH PIPELINE (per-lead, on-demand trigger)                      │  │
│  │                                                                      │  │
│  │  Jina.ai Reader (free tier) ──→ reads company website               │  │
│  │       ↓                                                              │  │
│  │  Google News RSS (free) ──→ company + industry news                  │  │
│  │       ↓                                                              │  │
│  │  Claude API (subscription) ──→ generates 3-email sequence            │  │
│  │       ↓                                                              │  │
│  │  Quality Gate (word count + spam filter regex) ──→ pass/fail         │  │
│  │       ↓                                                              │  │
│  │  Google Sheets update: enriched=true, emails=[...], status=ready    │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                                                            │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │ SENDING PIPELINE (Schedule: Mon–Fri 9:00 AM)                         │  │
│  │                                                                      │  │
│  │  Google Sheets → filter status=ready, next_send_at <= today         │  │
│  │       ↓ (batch 30)                                                   │  │
│  │  IF market=ru  → Yandex 360 SMTP (free tier mailbox)                │  │
│  │  IF market=global → Gmail SMTP (free or Workspace $6/mo)            │  │
│  │       ↓                                                              │  │
│  │  Wait Node: 90–240 seconds random delay                              │  │
│  │       ↓                                                              │  │
│  │  Google Sheets update: sent_at, next_followup_at, stage++           │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                                                            │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │ REPLY MONITOR (every 30 min)                                         │  │
│  │                                                                      │  │
│  │  n8n IMAP node → check all sending mailboxes                        │  │
│  │       ↓                                                              │  │
│  │  Claude: classify reply (interested/not/OOO/unsubscribe)            │  │
│  │       ↓                                                              │  │
│  │  Google Sheets: status=replied, reply_intent=...                    │  │
│  │       ↓ if interested                                                │  │
│  │  Telegram Bot notification → immediate human alert                   │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────────┐
│                           CRM + ANALYTICS                                  │
│                                                                            │
│   HubSpot Free (1,000 contacts) ← interested leads pushed via n8n API    │
│   Supabase Free tier (optional, for SQL queries) or Google Sheets pivot   │
│   Metabase (self-hosted, free OSS) ← connected to Sheets via CSV export  │
└────────────────────────────────────────────────────────────────────────────┘
```

---

## Full Cost Breakdown

| Component | Tool | Cost | Notes |
|-----------|------|------|-------|
| VPS | Hetzner CX11 (2 vCPU, 4GB) | **€4.51/mo** | Shared across ALL channels (cold email + LinkedIn + etc.) |
| n8n | Self-hosted Docker | **$0** | Community edition; no limits |
| Lead DB | Google Sheets | **$0** | Free; 10M cells; no DB knowledge needed |
| SMTP (RU) | Yandex 360 free (1 mailbox) | **$0** | 500 emails/day limit; personal plan is free |
| SMTP (Global) | Gmail free (1 mailbox) | **$0** | 500 emails/day; or Workspace $6/mo for custom domain |
| Email verification | python-email-validator + MX | **$0** | Runs inside n8n Python node |
| Email verification | Hunter.io free tier | **$0** | 25 verifications/mo; use selectively |
| Lead sourcing (global) | Apollo.io free tier | **$0** | 60 contact credits/mo |
| Lead sourcing (RU) | Manual (LinkedIn, 2GIS, ЕГРЮЛ) | **$0** | 1–2h/week researcher time |
| Research | Jina.ai Reader API | **$0** | Free for moderate use (<1K req/day) |
| Research | Google News RSS | **$0** | No API key needed; native n8n HTTP |
| AI writing | Claude (via subscription) | **$0** | Not counted in budget |
| Warmup | DIY network (see below) | **$0** | Friends/team inboxes + TrulyInbox free |
| Deliverability test | mail-tester.com | **$0** | 3 free tests/day |
| DNS check | MXToolbox free | **$0** | Blacklist monitoring |
| CRM | HubSpot Free | **$0** | 1,000 contacts, deal pipeline |
| Analytics | Metabase (self-hosted) | **$0** | OSS; on same VPS |
| Notifications | Telegram Bot API | **$0** | Native n8n node |
| Domains | Namecheap + Reg.ru | ~**$3–5/mo** | 2 domains amortized |
| Google Workspace | Optional for custom domain | **$6/mo** | If Gmail free is not enough |
| **TOTAL** | | **$4–12/mo** (+ optional $6 Workspace = **$10–22/mo**) | |

**Worst case with optional Workspace:** $22/month.  
**True zero-dollar setup:** use Gmail free + Yandex 360 free = $4.51/mo (just the VPS).

---

## Email Infrastructure: The Hard Limits

### Sending Limits (Free Tier)

| Provider | Daily Limit | Notes |
|----------|------------|-------|
| Gmail free | 500/day | Shared across all sends from that account |
| Gmail Workspace | 2,000/day | $6/mo per mailbox |
| Yandex 360 free | 500/day | Personal plan; business plan adds ₽150/mailbox/mo |
| Gmail via Google Workspace + SMTP relay | 10,000/day | Needs full Workspace Business |

**Practical capacity with free tiers:** 1 Gmail + 1 Yandex 360 = 1,000 emails/day theoretical.  
**Safe sending (warmup-adjusted):** 25–40 emails/day per mailbox during first 60 days = **50–80 emails/day total**.  
**At maturity (after 3 months):** 80–150 emails/day from 2 warmed-up mailboxes.

This is the main constraint vs. paid variants (which reach 150–500/day from day 60).

### Deliverability Without Paid Warmup

The biggest cost in paid setups is warmup: Mailreach charges $25/inbox/month. The free alternative:

**DIY Warmup Network (self-built):**

1. Recruit 5–10 friends, colleagues, or team members who consent to be in your network
2. Use TrulyInbox free plan (10 warmup emails/day per inbox) — it manages the send/reply cycle
3. Alternatively: set up a simple n8n workflow that rotates through your 2 sending mailboxes and sends "warmup" emails to the recruits' mailboxes; recruits auto-forward or manually mark as "not spam"
4. Hand-written warmup sequence (week 1–3): send real emails to known contacts, ask for replies
5. Monitor with mail-tester.com (3 free tests/day) — run every 3 days in the first month

**DIY Warmup Timeline:**
- Week 1–2: Send 5–10 emails/day from new mailbox to known contacts (real people, not warmup network)
- Week 3–4: Increase to 15–20/day; TrulyInbox warmup network active
- Week 5–6: 25–35/day; first cold emails start at 15–20% of daily volume
- Week 7–8: 40–50/day; cold outreach at full volume for the mailbox

**What you lose:** Automated reputation monitoring, inbox placement reports, dedicated warmup pool with 35K+ inboxes. The DIY network is smaller and less diverse — higher risk of landing in Yandex Spam in the first 30 days if you rush it. Solution: go slower.

---

## Lead Sourcing: Clever Workarounds

### Global Leads (Apollo Free + Batch Trials)

Apollo.io free tier gives **60 export credits/month** — not 60 searches, but 60 actual contact reveals. This is genuinely useful if ICP is narrow:

- Use Apollo's filter to find exactly your ICP (CMO / VP Marketing / Head of Analytics, 50–500 employees, B2B SaaS)
- Save searches; reveal only contacts you'll actually email
- 60 contacts/month = 720/year = enough for initial channel validation

**Amplify Apollo free with:**
1. **LinkedIn free search** (25 manual profile views/day without Sales Navigator)
2. **LinkedIn Company Pages** → manually find decision-makers → cross-reference with Hunter.io (domain search, 25 free/mo) to find email pattern
3. **GitHub profiles** — many B2B SaaS founders/CTOs have public emails in profile
4. **Product Hunt** — launch pages often list founder emails
5. **Crunchbase free** — company info + team members

**Russian leads (manual ЕГРЮЛ-based):**
1. **СБИС (sbis.ru)** — free company search by OKVED, region, revenue. No direct export but copy-pasteable
2. **ФНС ЕГРЮЛ** (egrul.nalog.ru) — official Russian company registry, free, director names available
3. **2GIS** — business directory; free search by category + city; manually collect company sites
4. **Habr Career / hh.ru** — companies posting analytics/marketing roles → enrichment signal (growth mode)
5. **Trigga.ru free trial** — typically 100 contacts as trial; use once per email domain

**Email pattern discovery (free):**
- Use Hunter.io domain search (25/mo free): enter company domain → get email pattern `{first}.{last}@company.com`
- Once you know the pattern, generate emails for any lead from that company
- Validate with python-email-validator (MX check confirms domain accepts email)

### Volume Expectation

| Period | New leads/week | Emails sent/week |
|--------|---------------|-----------------|
| Month 1 | 15–25 (manual) | 60–100 |
| Month 2 | 20–35 | 100–175 |
| Month 3+ | 30–50 | 150–250 |

This is 60–70% of paid variant volume, achieved through more manual curation — but the quality is often higher (more intentional ICP selection).

---

## Email Verification: Free Stack

Instead of ZeroBounce ($0.008/email, adds up fast), use a layered free approach:

### Layer 1: Local Syntax + MX Check (n8n Python node, $0)

Add a Python code node in n8n before any send:

```python
import dns.resolver
from email_validator import validate_email, EmailNotValidError

def verify_email(email: str) -> dict:
    # Step 1: syntax check
    try:
        valid = validate_email(email, check_deliverability=False)
        email = valid.normalized
    except EmailNotValidError as e:
        return {"valid": False, "reason": f"syntax: {e}"}
    
    # Step 2: MX record check
    domain = email.split("@")[1]
    try:
        mx_records = dns.resolver.resolve(domain, "MX")
        if not mx_records:
            return {"valid": False, "reason": "no_mx"}
    except Exception as e:
        return {"valid": False, "reason": f"mx_fail: {e}"}
    
    # Step 3: Disposable domain check
    disposable = {"mailinator.com", "guerrillamail.com", "temp-mail.org",
                  "throwam.com", "yopmail.com", "trashmail.com"}
    if domain in disposable:
        return {"valid": False, "reason": "disposable"}
    
    return {"valid": True, "reason": "mx_ok"}
```

**Install on VPS:** `pip install email-validator dnspython`  
**Accuracy:** Catches ~70% of bad emails (syntax + MX). Won't catch invalid individual mailboxes (that requires SMTP probe or paid API).

### Layer 2: Hunter.io free (25 verifications/month)

Use Hunter.io's `/email-verifier` endpoint only for high-value targets — Apollo-sourced contacts or senior ICP titles.

### Layer 3: Disposable Domain Block List

Use the open-source `disposable-email-domains` list (GitHub: `disposable-email-domains/disposable-email-domains`):
- 100K+ known disposable domains
- Update monthly via cron + n8n HTTP node
- Block before any send, no API cost

### What You Miss vs. ZeroBounce

- **Catch-all detection** (domains that accept all email addresses — ZeroBounce flags these as "risky"). Workaround: treat as lower-priority, set lower daily sends from these addresses
- **Spam trap detection** — ZeroBounce has a proprietary trap database. DIY workaround: keep bounce rate below 1% as a proxy metric; if a domain's bounce rate spikes, suppress that domain
- **SMTP probe verification** — technically possible but increasingly blocked; ZeroBounce uses a network of IPs to do this reliably

**Practical impact:** Expect bounce rate of 3–5% vs. <2% with ZeroBounce. Manageable if total volume is under 150/day; at higher volume this becomes riskier for domain reputation.

---

## n8n Setup on Hetzner CX11

### VPS Setup (one-time, 45 minutes)

```bash
# 1. Create Hetzner CX11 (€4.51/mo): 2 vCPU, 4GB RAM, 40GB SSD
# OS: Ubuntu 24.04

# 2. Install Docker + Docker Compose
curl -fsSL https://get.docker.com | sh
apt-get install -y docker-compose-plugin

# 3. Deploy n8n
mkdir /opt/n8n && cd /opt/n8n
cat > docker-compose.yml << 'EOF'
version: "3"
services:
  n8n:
    image: n8nio/n8n:latest
    restart: always
    ports:
      - "5678:5678"
    environment:
      - N8N_BASIC_AUTH_ACTIVE=true
      - N8N_BASIC_AUTH_USER=admin
      - N8N_BASIC_AUTH_PASSWORD=changeme
      - N8N_HOST=n8n.yourdomain.com
      - WEBHOOK_URL=https://n8n.yourdomain.com/
      - N8N_ENCRYPTION_KEY=your_random_32_char_key
      - EXECUTIONS_DATA_PRUNE=true
      - EXECUTIONS_DATA_MAX_AGE=168  # 7 days retention
    volumes:
      - ./data:/home/node/.n8n
EOF
docker compose up -d

# 4. Optional: Metabase for analytics (same VPS, port 3000)
docker run -d -p 3000:3000 --name metabase \
  -v /opt/metabase:/metabase-data \
  -e MB_DB_FILE=/metabase-data/metabase.db \
  metabase/metabase:latest
```

**CX11 resource usage with n8n + Metabase:** ~1.5GB RAM, well within 4GB. No swap needed.

### DNS Setup (Cloudflare, free)

```
Type  Name              Value
A     n8n               <VPS_IP>
TXT   @                 v=spf1 include:_spf.google.com include:_spf.yandex.net ~all
TXT   mail._domainkey   v=DKIM1; k=rsa; p=<YOUR_PUBLIC_KEY>
TXT   _dmarc            v=DMARC1; p=quarantine; rua=mailto:dmarc@yourdomain.com
```

Generate DKIM keys: use Yandex 360 Admin → Domains → DKIM Setup (auto-generates for Yandex mailboxes). For Google Workspace: Admin Console → Apps → Gmail → Authenticate Email.

---

## AI Personalization: Free-Tier Research Stack

Replace paid Perplexity Sonar ($20/mo) and Apify LinkedIn scraper ($49/mo) with:

### Company Research (free)

**n8n HTTP Request node chain:**

```
1. Jina.ai Reader (free)
   GET https://r.jina.ai/{company_website}
   → extracts: about page, product description, value prop, team

2. Google News RSS (free, no API key)
   GET https://news.google.com/rss/search?q={company_name}&hl=en&gl=US&ceid=US:en
   → extracts: last 5 news headlines (funding, product launches, leadership changes)

3. LinkedIn Company Page (scrape via Jina.ai)
   GET https://r.jina.ai/https://linkedin.com/company/{company_slug}
   → extracts: about, industry, size, recent updates
   Note: LinkedIn blocks aggressive scraping; rate-limit to 1 request/5 min per company
```

**Claude prompt for email generation (no Perplexity needed):**

```
You are a B2B outreach specialist for a marketing analytics company.
Write a cold email to {name}, {position} at {company}.

Company research:
- Website summary: {jina_website_text}
- Recent news: {google_news_headlines}

Rules:
- Under 80 words total
- Reference ONE specific, verifiable fact from the research above
- PAS framework: Pain → Agitate → Solve (in 3 sentences max)
- CTA: "Would a 15-minute call make sense?" or "Worth a quick chat?"
- Subject: under 7 words, no question marks, no "quick question"
- Output JSON: {"subject": "...", "body": "..."}

For Russian leads: write in Russian, formal address "Добрый день, {name}!",
use "предлагаю созвониться на 15 минут" as CTA.
```

**What you lose vs. Apify + Perplexity:**
- LinkedIn personal profile data (current role details, recent posts, activity signals)
- Real-time Perplexity web synthesis (Jina is raw HTML; Google News is headlines only)
- Reply rate impact: ~15–20% reply rate vs. ~22–28% with full Perplexity + LinkedIn stack

This is acceptable at low volume where you can supplement with 5 minutes of manual research per high-value prospect.

---

## CRM: HubSpot Free Tier

HubSpot Free is genuinely powerful for this use case:

- 1,000 marketing contacts (enough for 12+ months at this volume)
- Deal pipeline with stages (New Lead → Replied → Meeting → Proposal → Won)
- Email open tracking (if using HubSpot as ESP — but we're not; use just for CRM)
- n8n HubSpot node: create/update contacts automatically on positive replies

**n8n → HubSpot workflow on positive reply:**
```
IMAP reply detected → Claude classifies as "interested"
  → n8n HubSpot node: createContact({
      email: lead.email,
      firstName: lead.first_name,
      lastName: lead.last_name,
      company: lead.company,
      lifecycleStage: "lead",
      leadStatus: "OPEN",
      properties: { reply_text: reply.body, source: "cold_email" }
    })
  → Telegram notification: "HOT LEAD: {name} at {company}"
```

**Alternative free CRM options:**
- **EspoCRM** (self-hosted, free OSS) — install on same CX11 VPS; no contact limits; requires setup
- **Twenty.com** (self-hosted, free OSS) — modern UI, PostgreSQL backend, n8n native integration
- **Notion free** — simple database with Kanban view; n8n Notion node available

---

## Analytics: Self-Hosted Metabase

Metabase OSS connects to Google Sheets via CSV upload or directly to Supabase free tier (PostgreSQL).

**Minimum useful dashboard (5 queries):**

```sql
-- 1. Overall funnel
SELECT 
  COUNT(*) AS contacted,
  COUNT(*) FILTER (WHERE status='replied') AS replied,
  COUNT(*) FILTER (WHERE reply_intent='interested') AS hot,
  ROUND(COUNT(*) FILTER (WHERE status='replied')::numeric / 
        NULLIF(COUNT(*), 0) * 100, 1) AS reply_rate_pct
FROM leads WHERE sent_at IS NOT NULL;

-- 2. Reply rate by email stage
SELECT stage, COUNT(*) as sent, 
  COUNT(*) FILTER (WHERE status='replied') as replies
FROM leads GROUP BY stage ORDER BY stage;

-- 3. Best-performing subject lines (top 10)
SELECT subject_line, COUNT(*) as sent,
  COUNT(*) FILTER (WHERE status='replied') as replies,
  ROUND(COUNT(*) FILTER (WHERE status='replied')::numeric / COUNT(*) * 100, 1) as reply_rate
FROM leads WHERE subject_line IS NOT NULL
GROUP BY subject_line HAVING COUNT(*) >= 5
ORDER BY reply_rate DESC LIMIT 10;

-- 4. Bounce rate by domain
SELECT split_part(email, '@', 2) as domain,
  COUNT(*) as sent, COUNT(*) FILTER (WHERE status='bounced') as bounced
FROM leads WHERE sent_at IS NOT NULL
GROUP BY domain HAVING COUNT(*) >= 3
ORDER BY bounced DESC LIMIT 20;

-- 5. Weekly send cadence
SELECT date_trunc('week', sent_at) as week,
  COUNT(*) as sent, COUNT(*) FILTER (WHERE status='replied') as replied
FROM leads WHERE sent_at IS NOT NULL
GROUP BY week ORDER BY week;
```

If not using Supabase: export Google Sheets as CSV weekly → upload to Metabase as file source.

---

## Step-by-Step Setup Guide

### Week 1: Infrastructure

1. **Buy domain(s):** Namecheap for `.com` (~$12/yr), Reg.ru for `.ru` (~₽400/yr)
2. **Set up Cloudflare DNS** (free): point domain to Cloudflare nameservers
3. **Provision Hetzner CX11:** Ubuntu 24.04; add SSH key; static IP
4. **Install Docker + n8n** (see commands above): 30 min
5. **Set up Yandex 360 free mailbox** on your `.ru` domain: Admin panel → Domains → Add domain → configure MX + DKIM
6. **Set up Gmail** with your `.com` domain via Google Workspace trial ($0 for 14 days) or use free Gmail + `+alias` trick for testing
7. **Configure SPF/DKIM/DMARC** on Cloudflare (see DNS section)
8. **Start manual warmup:** Email 10 known contacts from new mailbox; ask for reply

### Week 2: Lead Pipeline

1. **Create Google Sheet** with columns: `first_name | last_name | company | email | position | website | market | status | stage | subject_line | body | sent_at | next_followup_at | reply | reply_intent | verified | enrichment_notes`
2. **Build n8n verification workflow:** Sheets trigger → Python node (email-validator + MX) → filter invalid → update Sheets status
3. **Import first leads:** Apollo free (60 credits), manual LinkedIn research (20–30 contacts), or ЕГРЮЛ manual search for RU
4. **Build research workflow:** Sheets trigger → Jina.ai (company website) → Google News RSS → Claude API → write email to Sheets

### Week 3: Sending + Follow-ups

1. **Build sending workflow:** Schedule trigger (9:00 AM Mon–Fri) → read Sheets (status=ready) → send via SMTP → update Sheets
2. **Configure IMAP reply monitor:** n8n IMAP node → runs every 30 min → match to lead → Claude classify → Sheets update + Telegram alert
3. **Build follow-up workflow:** Separate schedule → read Sheets (next_followup_at <= today, status=sent, stage < 3) → send follow-up N → update stage
4. **Test full cycle** with 5 real leads; verify Sheets updates correctly

### Week 4: Warmup + CRM

1. **Set up TrulyInbox free** (10 warmup emails/day): connect your mailboxes; activate warmup
2. **Set up HubSpot Free** account; create deal pipeline
3. **Connect n8n → HubSpot:** positive reply → auto-create contact → Telegram alert
4. **Set up Metabase** (optional but recommended): docker pull + configure Sheets CSV source
5. **First review:** send 20–30 real cold emails; check bounce rate; adjust if >3%

---

## What You Actually Lose vs. Paid Variants

| Capability | Paid ($280–380/mo) | Ultra-Budget | Workaround |
|------------|-------------------|--------------|-----------|
| Email verification accuracy | ZeroBounce 99.6% | ~70–80% (MX-only) | Accept 3–5% bounce; monitor and stop if >5% |
| Warmup pool size | 35K+ inboxes (Mailreach) | 5–20 friends/TrulyInbox | Slower warmup; 6–8 weeks vs. 3–4 weeks |
| Warmup automation | Fully managed | Semi-manual (TrulyInbox + manual) | Set TrulyInbox and forget; check weekly |
| Lead sourcing | Apollo 10K credits/mo | 60 credits/mo + manual | Compensate with quality over quantity |
| LinkedIn data | Apify scraper (live) | Manual + Jina.ai | 5 min manual research per high-priority lead |
| Real-time company intel | Perplexity Sonar | Google News RSS + Jina | 70% as effective; miss very recent news |
| Inbox placement testing | GlockApps $79/mo | mail-tester.com (3/day) | Weekly test is enough at this volume |
| Deliverability monitoring | Real-time dashboard | MXToolbox free + manual | Check blacklist weekly; enough for <100/day |
| Sending volume ceiling | 150–180/day (Phase 1) | 50–80/day (Phase 1) | Hard limit of free SMTP tiers |
| A/B testing | Built into Instantly/Smartlead | Manual (split Sheets) | Run variant A week 1, variant B week 2 |
| Dedicated CRM sequences | Native in Instantly | Manual in HubSpot Free | Acceptable; HubSpot sequences available on paid only |

**The honest summary:** You get 70–80% of results at 5% of the cost. The 20–30% gap is real but acceptable for a channel validation phase or a lean startup budget.

---

## Scale Breakpoints: When Ultra-Budget Is NOT Enough

Move to a paid variant when you hit **any** of these:

| Signal | Threshold | What to add first |
|--------|-----------|------------------|
| Bounce rate | > 4% consistently | Add ZeroBounce PAYG ($0.008/email); costs ~$8–15/mo at this volume |
| Volume demand | > 100 emails/day | Add 2nd Gmail Workspace mailbox ($6/mo) + start warmup cycle |
| Volume demand | > 200 emails/day | Add Instantly.ai Starter ($37/mo): unlimited mailboxes, built-in warmup |
| Lead sourcing | Manual work > 3h/week | Add Apollo Starter ($49/mo): 10K credits, automated enrichment |
| Reply volume | > 5 interested/week | Move to HubSpot Starter ($20/mo) for proper sequences |
| Research quality | Reply rate < 8% | Add Perplexity Sonar ($20/mo) for real-time company intel |
| Warmup instability | Domain blacklisted once | Add Mailreach ($25/mo) for proper warmup |
| Team size | > 1 person doing outreach | Add Smartlead Basic ($39/mo) for multi-user + master inbox |

**Recommended upgrade path:**
1. Ultra-budget → add ZeroBounce PAYG (~$10–20/mo): **$25–40/mo total**
2. + Apollo Starter + Instantly Starter: **$110–120/mo total** (Variant 2 territory)
3. + Mailreach + Perplexity: **$175–200/mo total** (Variant 5 territory)

---

## Risks and Mitigations

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|------------|
| Gmail account suspended for cold email | Medium | High | Use Google Workspace (not personal Gmail); keep to 20–25 sends/day/mailbox; include unsubscribe link |
| Yandex 360 blacklisted | Low-Medium | High | Warm up slowly (6–8 weeks); send only to verified RU emails; bounce rate < 1% |
| High bounce rate (>5%) destroys domain | Medium | Critical | MX verification before every send; never send to catch-all without secondary check; monitor via n8n error alerts |
| Jina.ai rate limiting | Low | Medium | Cache company website HTML in Google Sheets; re-use if enriched < 30 days ago |
| n8n workflow fails silently | Medium | Medium | Add error trigger → Telegram alert in every workflow; check n8n logs weekly |
| Apollo free credits exhausted mid-month | High | Low | Plan usage: reveal 15/week, save for high-priority targets; use manual LinkedIn for fill |
| Google News RSS blocked | Low | Low | Fall back to DuckDuckGo search API (free, 100/day) or manual news check |

---

## Comparison: Ultra-Budget vs. All Paid Variants

| Variant | Cost/mo | Emails/day | AI depth | Manual effort | When to pick |
|---------|---------|------------|---------|--------------|--------------|
| **Ultra-Budget (this doc)** | **$4–22** | 50–80 | Moderate | Medium | Channel validation, <$50 budget |
| Variant 2: n8n Google Sheets | $50–120 | 75–100 | Light | Medium-Low | Same as ultra-budget but with paid verification |
| Variant 5: n8n Full AI | $280–380 | 150–180 | Heavy | Low | Proven channel; scale phase |
| Variant 4: Apollo→Clay→Instantly | $440–650 | 200–300 | Medium | Low | Global-only, high volume |
| Variant 10: Hybrid RU+Global | $800–1,500 | 300–500 | Heavy | Very Low | Full production; dual market |

Ultra-budget is the right start before committing to any paid architecture. Run it for 60 days; if reply rate > 8% and 2+ deals in pipeline, upgrade to Variant 5.

---

## Checklist: Ready to Send

- [ ] Domain has SPF, DKIM (2048-bit), and DMARC configured (verify with mail-tester.com score >= 9/10)
- [ ] Mailbox warmup started >= 3 weeks ago; daily volume ramped gradually
- [ ] MXToolbox shows mailbox domain not on any blacklist
- [ ] Google Sheets schema set up with all required columns
- [ ] n8n verification workflow tested on 10 sample emails (check bounce rate)
- [ ] n8n research workflow generates emails — reviewed manually for quality (first 20 emails)
- [ ] Sending workflow runs on schedule; random delays configured (90–240 seconds)
- [ ] IMAP reply monitor active; Telegram bot fires on test reply
- [ ] Unsubscribe mechanism in place (footer link or "Reply STOP") — legally required in both RU and global
- [ ] HubSpot Free account connected; test lead created on positive reply
- [ ] First batch: 10–15 emails to known warm contacts (seed sends) — check inbox placement
