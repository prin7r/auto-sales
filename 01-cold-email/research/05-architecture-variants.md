# Cold Email Outreach — 10 Architectural Variants

**Date:** April 2026  
**Context:** B2B marketing analytics company (marketing analytics, tactical/strategic services, reports)  
**Markets:** Russia (primary), Global (secondary)  
**Based on research:** files 01–04 (tools, libraries, templates, methodologies)

---

## Overview Matrix

| # | Name | Automation % | Monthly Cost | Setup Time | AI Level | Market Focus |
|---|------|-------------|-------------|------------|----------|--------------|
| 1 | Minimal Russian Stack | 55% | ₽5K–8K ($55–90) | 2–4 h | None | Russia |
| 2 | n8n Google Sheets Pipeline | 75% | $50–120 | 3–6 h | Light (GPT prompts) | Global |
| 3 | Trigga + Coldy Native RU | 70% | ₽8K–15K ($90–165) | 2–3 h | None | Russia |
| 4 | Apollo → Clay → Instantly | 87% | $400–650 | 6–10 h | Medium (Clay AI) | Global |
| 5 | n8n Full AI Pipeline | 90% | $180–350 | 8–16 h | Heavy (Claude+Perplexity) | Global/RU |
| 6 | Signal-Based Trigger Engine | 92% | $500–900 | 12–20 h | Heavy (multi-model) | Global |
| 7 | Custom Code (TypeScript/Python) | 95% | $200–400 | 40–80 h | Heavy (custom) | Both |
| 8 | Omnichannel Orchestrator | 85% | $600–1,200 | 20–40 h | Heavy | Global |
| 9 | AI SDR Autonomous Agent | 97% | $1,500–2,500 | 4–8 h | Full autonomy | Global |
| 10 | Hybrid Enterprise RU+Global | 90% | $800–1,500 | 30–60 h | Heavy | Both |

---

## Variant 1: Minimal Russian Stack

### Description
The simplest viable cold email system for the Russian B2B market. Uses only Russian-native or Russia-accessible tools, requires no coding, and can be set up by a non-technical founder in a weekend. Optimized for Yandex/Mail.ru inbox placement and ЕГРЮЛ-based lead sourcing. Best entry point before committing to a more complex architecture.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                        LEAD SOURCING                                │
│  ┌────────────────┐    ┌─────────────────┐    ┌───────────────────┐ │
│  │  Trigga.ru     │    │  Контур.Компас  │    │   2GIS Data /     │ │
│  │  (ЕГРЮЛ base + │    │  (OKVED filter, │    │   СБИС (export    │ │
│  │  auto-enrich)  │    │  revenue, geo)  │    │   CSV)            │ │
│  └───────┬────────┘    └────────┬────────┘    └────────┬──────────┘ │
│          └──────────────────────┴────────────────────── │            │
│                               ▼                                     │
│                    ┌──────────────────┐                             │
│                    │  Google Sheets   │  ← единая база лидов        │
│                    │  (лиды: name,    │                             │
│                    │   company, email,│                             │
│                    │   position, INN) │                             │
│                    └──────────────────┘                             │
└────────────────────────────┬────────────────────────────────────────┘
                             │ ручной экспорт / CSV загрузка
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      VERIFICATION                                   │
│                  ┌─────────────────────┐                            │
│                  │  ZeroBounce PAYG    │  (PAYG, без подписки)      │
│                  │  — email validation │  $0.008/email              │
│                  │  — spam trap detect │                            │
│                  └─────────┬───────────┘                            │
│                            │ only valid emails pass                 │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                  SENDING PLATFORM: Coldy.ai                         │
│                                                                     │
│   ┌──────────────┐    ┌───────────────┐    ┌────────────────────┐  │
│   │  Warmup      │    │  Sequence     │    │  Inbox Rotation    │  │
│   │  (Yandex,    │    │  Builder      │    │  (2–3 mailboxes    │  │
│   │  Mail.ru     │    │  Email 1      │    │  across 2 domains) │  │
│   │  optimized)  │    │  → Wait 3d    │    └────────────────────┘  │
│   └──────────────┘    │  → Email 2    │                            │
│                       │  → Wait 4d    │    ┌────────────────────┐  │
│                       │  → Email 3    │    │  CRM integrations  │  │
│                       └───────────────┘    │  (AmoCRM / bitrix) │  │
└─────────────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     REPLY HANDLING                                  │
│   ┌──────────────────┐        ┌───────────────────────────────────┐ │
│   │  Coldy Inbox     │ ──────►│  Manual reply classification      │ │
│   │  (unified view)  │        │  + human response                 │ │
│   └──────────────────┘        └───────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- **Lead sourcing:** Trigga.ru (ЕГРЮЛ + enrichment), Контур.Компас, 2GIS Data
- **Verification:** ZeroBounce (PAYG — no subscription)
- **Sending platform:** Coldy.ai (optimized for Mail.ru + Yandex)
- **Email infrastructure:** 2–3 Yandex 360 / Google Workspace mailboxes on 2 custom domains
- **CRM:** AmoCRM or Bitrix24 (both have Coldy native integrations + Russian hosting)
- **Payments:** All tools accept Russian payment methods (YooMoney, Tinkoff)

### Data Flow (Step by Step)
1. Pull company list from Trigga.ru/Контур.Компас filtered by OKVED + geography + revenue range
2. Export to Google Sheets as unified lead list
3. Run batch verification through ZeroBounce (PAYG API or bulk upload)
4. Remove invalid/spam-trap emails; mark catch-alls as low-priority
5. Import verified list into Coldy.ai as new campaign
6. Configure 3-email sequence with personalized variables (name, company, position)
7. Warmup runs passively in background (Coldy built-in, RU inbox network)
8. Campaign runs at 30–50 emails/day/mailbox with auto follow-ups
9. Replies land in Coldy unified inbox; human reads and responds manually
10. Interested leads pushed to AmoCRM manually or via Coldy-CRM integration

### Automation Level
- **Automated (55%):** Lead import, email verification, sequence sending, follow-up scheduling, bounce handling, warmup
- **Manual (45%):** Lead list curation (company selection), email copy writing, reply reading and responding

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Trigga.ru (2K contacts/mo) | ₽1,990 |
| Coldy.ai (basic plan) | ₽2,900 |
| ZeroBounce PAYG (~2K emails) | ~$16 (₽1,500) |
| Yandex 360 (2 mailboxes) | ₽300 |
| Domains (2×) | ₽200/mo amortized |
| **Total** | **~₽7,000–8,000/mo (~$80)** |

### Complexity
- **Setup time:** 2–4 hours
- **Technical skill required:** None — all visual UI
- **Maintenance:** Low (weekly list refresh, monthly copy review)

### Pros
- Cheapest viable stack; under $100/month total
- Designed for Russian inboxes — best deliverability to Mail.ru/Yandex
- No coding required; founder-operated
- 152-ФЗ compliant by default (Russian-hosted tools)
- Fast setup — can be running within one business day

### Cons
- Low automation — reply handling is fully manual
- No AI personalization; generic copy reduces reply rates
- Limited to ~100 emails/day without scaling mailboxes
- No A/B testing infrastructure built in
- Global reach is weak (poor data on non-Russian companies)

### Best Suited For
Early-stage B2B startup testing cold email as a channel in Russia. Budget under $200/month. Solo founder or 1-person sales team. Target: Russian companies only (IT sector, manufacturing, retail).

---

## Variant 2: n8n Google Sheets Pipeline (Light AI)

### Description
A self-hosted n8n workflow that reads leads from Google Sheets, adds basic AI personalization via a single GPT prompt, verifies emails, sends through SMTP (Gmail / Yandex), and writes results back to Sheets. The workhorse for technical founders who want control without building custom software. Runs on a cheap VPS.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                     INPUT / LEAD SOURCE                             │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │            Google Sheets (master lead spreadsheet)           │   │
│  │  Columns: first_name | company | email | position |          │   │
│  │           website | industry | status | sent_at |            │   │
│  │           followup_stage | reply | notes                     │   │
│  └─────────────────────────────┬────────────────────────────────┘   │
└────────────────────────────────┼────────────────────────────────────┘
                                 │ Schedule Trigger (daily 8:00 AM)
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│                       n8n WORKFLOW ENGINE                           │
│  (self-hosted on VPS: DigitalOcean $6/mo or Hetzner €4/mo)         │
│                                                                     │
│  ┌────────────┐   ┌──────────────┐   ┌──────────────────────────┐  │
│  │ 1. Read    │   │ 2. Filter    │   │ 3. Email Verification    │  │
│  │ Sheets     │──►│ status=new   │──►│ NeverBounce API          │  │
│  │ (batch 50) │   │ + stage=0    │   │ → valid / invalid /      │  │
│  └────────────┘   └──────────────┘   │   catch-all              │  │
│                                      └──────────────┬───────────┘  │
│                                                     │               │
│                                      ┌──────────────▼───────────┐  │
│                                      │ 4. IF valid → continue   │  │
│                                      │    IF invalid → mark bad │  │
│                                      └──────────────┬───────────┘  │
│                                                     │               │
│  ┌──────────────────────────────────────────────────▼────────────┐  │
│  │ 5. OpenAI GPT-4o-mini (Light AI)                              │  │
│  │    Prompt: "Write a 3-sentence cold email to {name} at        │  │
│  │    {company} ({position}) about marketing analytics services. │  │
│  │    Reference their industry: {industry}. Be concise."         │  │
│  │    → Returns: subject + body                                  │  │
│  └──────────────────────────────────┬─────────────────────────── ┘  │
│                                     │                               │
│  ┌──────────────────────────────────▼───────────────────────────┐   │
│  │ 6. Rate Limiter (Wait Node)                                   │   │
│  │    Random delay: 45–180 seconds between sends                 │   │
│  └──────────────────────────────────┬─────────────────────────── ┘  │
│                                     │                               │
│  ┌──────────────────────────────────▼───────────────────────────┐   │
│  │ 7. SMTP Send (Nodemailer via n8n SMTP node)                   │   │
│  │    Gmail Workspace OR Yandex 360 (rotated via IF node)       │   │
│  │    From: {sender_name} <outreach@domain.com>                  │   │
│  └──────────────────────────────────┬──────────────────────────┘    │
│                                     │                               │
│  ┌──────────────────────────────────▼───────────────────────────┐   │
│  │ 8. Google Sheets Update                                       │   │
│  │    → status: sent | sent_at: now | next_followup: +3d        │   │
│  └──────────────────────────────────┬──────────────────────────┘    │
│                                     │                               │
│  ┌──────────────────────────────────▼───────────────────────────┐   │
│  │ 9. Follow-up Scheduler (separate daily workflow)              │   │
│  │    → Reads leads where next_followup <= today AND no_reply   │   │
│  │    → Sends follow-up #2 (day +3) and #3 (day +7)            │   │
│  │    → Updates followup_stage column                           │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                     │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │ 10. IMAP Reply Monitor (runs every 30 min)                    │ │
│  │     → Checks inbox for replies                                │ │
│  │     → Updates reply column in Sheets                          │ │
│  │     → Stops follow-up sequence if reply found                 │ │
│  │     → Sends Telegram/Slack notification                       │ │
│  └────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- **Orchestration:** n8n (self-hosted, Docker on Hetzner CX11 or DigitalOcean Droplet)
- **Lead store:** Google Sheets (free, shareable with team)
- **Email verification:** NeverBounce API ($0.003/email; 1M req/hour limit)
- **AI personalization:** OpenAI GPT-4o-mini ($0.15/1M input tokens — ~$0.001/email)
- **SMTP sending:** Gmail Workspace (500/day) + Yandex 360 (500/day), rotated
- **Reply monitoring:** n8n IMAP trigger node
- **Notifications:** Telegram Bot or Slack webhook
- **DNS/auth:** Cloudflare for SPF/DKIM/DMARC setup

### Data Flow (Step by Step)
1. Marketing ops pastes new leads into Google Sheets (any format — name, company, email, position)
2. n8n Schedule Trigger fires at 8:00 AM on business days
3. Reads up to 50 leads with status=new
4. Calls NeverBounce API for each email; invalid and spamtrap emails are marked and skipped
5. For each valid email, calls GPT-4o-mini with templated prompt including lead variables
6. Applies random 45–180 second delay (human-like sending pattern)
7. Sends email via SMTP (rotates between 2 mailboxes)
8. Updates Google Sheets row: sent_at, next_followup date, status
9. Separate n8n workflow runs daily: finds leads due for follow-up and sends Email #2 or #3
10. IMAP monitor every 30 minutes stops the sequence if a reply arrives; Telegram notification sent

### Automation Level
- **Automated (75%):** Verification, personalization generation, sending, follow-up scheduling, reply detection, notifications
- **Manual (25%):** Lead list building (adding to Sheets), copy template design, reply composition

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| VPS (Hetzner CX11) | €4/mo |
| Google Workspace (2 mailboxes) | $12/mo |
| NeverBounce PAYG (1K emails) | $3/mo |
| OpenAI GPT-4o-mini (1K emails) | ~$1/mo |
| n8n (self-hosted) | $0 |
| Domains + DNS (2×) | $3/mo amortized |
| **Total** | **~$25–50/mo** |

### Complexity
- **Setup time:** 3–6 hours
- **Technical skill required:** Basic (Docker, n8n UI, SMTP config, Google API)
- **Maintenance:** Low-medium (monitoring workflow errors, list management)

### Pros
- Extremely low cost ($25–50/mo all-in)
- Full control and transparency — every step visible in n8n
- Works for both Russian and global leads
- Easily extended with more n8n nodes
- No vendor lock-in — own your data

### Cons
- Requires technical setup (Docker, VPS, DNS)
- No built-in email warmup — must handle manually
- Reply handling is manual (detection only, no auto-response)
- AI personalization is shallow (single-prompt, no company research)
- Limited to ~100 emails/day without adding more accounts

### Best Suited For
Technical founder or developer doing initial B2B outreach. Budget under $100/month. Wants full control and customization. Mixed Russian/global audience. Expected volume: 50–150 emails/day.

---

## Variant 3: Trigga + Coldy Native Russian Suite

### Description
A purpose-built Russian stack that uses Trigga.ru's ЕГРЮЛ-based contact discovery and auto-sequencing as the core engine, paired with Coldy.ai for sending. Both tools are designed specifically for the Russian cold email market — optimized for Yandex/Mail.ru deliverability, Russian payment methods, and B2B compliance with Russian law. No code required. The highest-quality deliverability option for the Russian market.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│               LEAD DISCOVERY: Trigga.ru                             │
│                                                                     │
│  ICP Definition → Trigga Search Interface:                          │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │  Filters: OKVED codes | Geography (region/city) |           │    │
│  │           Revenue range | Employee count |                  │    │
│  │           Company age | Presence on HeadHunter             │    │
│  └─────────────────────┬───────────────────────────────────────┘    │
│                        │                                            │
│             ┌──────────▼──────────┐                                 │
│             │  Trigga ЕГРЮЛ Base  │  ← auto-enriched:              │
│             │  (company data +    │     INN, OGRN, address,        │
│             │   director emails   │     director name, email        │
│             │   auto-found)       │     (3–5x cheaper than          │
│             └──────────┬──────────┘     global tools)              │
│                        │                                            │
│                        ▼                                            │
│             ┌──────────────────────┐                                │
│             │ Trigga built-in      │  ← optional: use Trigga's     │
│             │ Sequence Engine      │     own sending OR export      │
│             │ (3-5 step sequences) │     to Coldy                  │
│             └──────────┬───────────┘                                │
└────────────────────────┼────────────────────────────────────────────┘
                         │ CSV export / direct sync
                         ▼
┌─────────────────────────────────────────────────────────────────────┐
│               SENDING PLATFORM: Coldy.ai                            │
│                                                                     │
│  ┌──────────────┐   ┌─────────────────┐   ┌──────────────────────┐ │
│  │  Warmup Pool │   │  Sequence       │   │  Mailbox Rotation    │ │
│  │  (RU-native  │   │  Management     │   │                      │ │
│  │  Mail.ru +   │   │  ┌───────────┐  │   │  mail1@domain1.ru   │ │
│  │  Yandex      │   │  │ Email 1   │  │   │  mail2@domain1.ru   │ │
│  │  inbox       │   │  │ (Day 0)   │  │   │  mail1@domain2.ru   │ │
│  │  network)    │   │  │ Email 2   │  │   │  (Yandex 360 /      │ │
│  │              │   │  │ (Day 3)   │  │   │   Google Workspace)  │ │
│  │              │   │  │ Email 3   │  │   └──────────────────────┘ │
│  │              │   │  │ (Day 7)   │  │                            │ │
│  │              │   │  └───────────┘  │                            │ │
│  └──────────────┘   └─────────────────┘                            │ │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  DELIVERABILITY LAYER                                        │   │
│  │  • SPF / DKIM / DMARC auto-configured                       │   │
│  │  • Sending limits: 30–50/day/mailbox (RU provider norms)    │   │
│  │  • Spam word filter (RU-specific dictionary)                 │   │
│  │  • Bounce auto-removal                                       │   │
│  └──────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────────┐
│               REPLY HANDLING + CRM                                  │
│                                                                     │
│  ┌──────────────────┐    ┌───────────────────┐    ┌─────────────┐  │
│  │  Coldy Unified   │    │  Reply classifier │    │  AmoCRM     │  │
│  │  Inbox           │──► │  (manual tagging: │──► │  Bitrix24   │  │
│  │                  │    │   interested /    │    │  (RU-hosted)│  │
│  │                  │    │   not interested/ │    │             │  │
│  │                  │    │   unsubscribe)    │    │             │  │
│  └──────────────────┘    └───────────────────┘    └─────────────┘  │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  Analytics Dashboard (Coldy native)                          │   │
│  │  • Open rate / Reply rate / Bounce rate per campaign        │   │
│  │  • A/B test results                                          │   │
│  │  • RU-format reporting (export to Excel)                     │   │
└─────────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- **Lead sourcing:** Trigga.ru (ЕГРЮЛ scraping + enrichment)
- **Sending platform:** Coldy.ai
- **Email infrastructure:** Yandex 360 Business (4 mailboxes, 2 domains)
- **CRM:** AmoCRM (Russian hosting, Coldy native integration)
- **Verification:** ZeroBounce PAYG (as pre-check before import)
- **Payments:** All RU-native — YooMoney, Tinkoff

### Data Flow (Step by Step)
1. Define ICP in Trigga.ru (OKVED code, region, revenue, company age)
2. Trigga fetches and enriches companies from ЕГРЮЛ — finds director/key person emails
3. Export to Coldy.ai as lead list (direct integration or CSV)
4. Pre-verify emails via ZeroBounce (optional but recommended)
5. Set up Coldy sequence: 3 emails, Russian-language copy, personalization tokens
6. Coldy warmup runs on Yandex/Mail.ru inbox network continuously
7. Campaign launches at 30–50 emails/day/mailbox
8. Auto follow-ups sent on schedule; stops if reply detected
9. Replies appear in Coldy unified inbox
10. Sales person classifies replies; pushes interested contacts to AmoCRM

### Automation Level
- **Automated (70%):** Lead enrichment, verification, sending, warmup, follow-up, bounce removal, basic analytics
- **Manual (30%):** ICP definition, email copy writing, reply classification and response

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Trigga.ru (2K contacts) | ₽1,990 |
| Coldy.ai basic plan | ₽2,900 |
| Yandex 360 (4 mailboxes) | ₽600 |
| ZeroBounce PAYG (2K emails) | ~₽1,500 |
| Domains (2× .ru) | ₽400 |
| AmoCRM base | ₽4,000 |
| **Total** | **~₽11,000–13,000/mo (~$130)** |

### Complexity
- **Setup time:** 2–3 hours
- **Technical skill required:** None
- **Maintenance:** Low (weekly lead refresh, monthly analytics review)

### Pros
- Best-in-class deliverability to Russian inboxes (Yandex/Mail.ru)
- All tools support Russian payment methods
- Full 152-ФЗ compliance out of the box
- Access to ЕГРЮЛ data — the authoritative Russian B2B database
- No technical skills required

### Cons
- Russia-only — useless for global outreach
- No AI personalization (email copy is template-based)
- Moderate cost for what you get
- Trigga's email accuracy is lower than global tools (newer product)
- No programmatic API access for custom workflows

### Best Suited For
Russian B2B company targeting Russian companies only. Non-technical team. Wants compliance out of the box. Budget ₽10K–15K/month. Volume: 50–200 emails/day.

---

## Variant 4: Apollo → Clay → Instantly (Global AI Stack)

### Description
The most recommended stack in the global cold email community in 2025–2026. Apollo.io sources leads from 275M+ contacts, Clay.com enriches with 150+ data providers and generates AI personalizations, Instantly.ai handles sending at unlimited scale with built-in warmup. n8n acts as the automation glue layer. This is the "modern standard" for English-language outbound. Automation score: 8.5/10.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│               LEAD SOURCING: Apollo.io                              │
│                                                                     │
│  Advanced Search Filters:                                           │
│  Industry | Job Title | Company Size | Revenue |                    │
│  Technology Stack | Intent Signals | Location |                     │
│  Hiring Signals | Funding Stage                                     │
│                                                                     │
│  275M+ contacts → filtered list (100–500 per batch)               │
│  Export: verified email + LinkedIn URL + company data              │
└─────────────────────────────┬───────────────────────────────────────┘
                              │ CSV export / Apollo API
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│               ENRICHMENT + AI: Clay.com                             │
│                                                                     │
│  ┌───────────────────────────────────────────────────────────────┐  │
│  │  Waterfall Enrichment (150+ data providers):                  │  │
│  │  Hunter → Snov → Findymail → Apollo → ZeroBounce             │  │
│  │  → LinkedIn → Clearbit → Crunchbase → News APIs             │  │
│  └───────────────────────────────────────────────────────────────┘  │
│                                                                     │
│  ┌───────────────────────────────────────────────────────────────┐  │
│  │  Claygent AI Research (per lead):                             │  │
│  │  • Scrapes company website → extracts value proposition       │  │
│  │  • Reads recent LinkedIn posts → identifies pain signals      │  │
│  │  • Checks job postings → infers investment priorities         │  │
│  │  • Searches news → recent events (funding, product launch)   │  │
│  └───────────────────────────────────────────────────────────────┘  │
│                                                                     │
│  ┌───────────────────────────────────────────────────────────────┐  │
│  │  AI Personalization (Claude/GPT via Clay):                    │  │
│  │  → Generates unique first line (icebreaker) per lead          │  │
│  │  → Populates template variables: company_pain, trigger_event, │  │
│  │     relevant_stat, personalized_cta                           │  │
│  └───────────────────────────────────────────────────────────────┘  │
│                                                                     │
│  Output: enriched_leads table with all personalization fields       │
└─────────────────────────────┬───────────────────────────────────────┘
                              │ Clay webhook → n8n
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│               AUTOMATION LAYER: n8n                                 │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │  Clay Webhook Trigger                                        │    │
│  │    → ZeroBounce validation (catch-all + spam trap filter)   │    │
│  │    → IF valid → Instantly.ai API: add lead to campaign      │    │
│  │    → IF invalid → log to Airtable/Notion                    │    │
│  └─────────────────────────────────────────────────────────────┘    │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │  Reply Monitor (every 5 min poll Instantly API)             │    │
│  │    → Positive reply → CRM deal creation (HubSpot)           │    │
│  │    → Slack/Telegram notification                            │    │
│  │    → Auto-pause other sequences for that lead               │    │
│  │    → Optional: GPT auto-reply draft queued for human review │    │
│  └─────────────────────────────────────────────────────────────┘    │
└─────────────────────────────┬───────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│               SENDING: Instantly.ai                                 │
│                                                                     │
│  ┌──────────────┐   ┌─────────────────────┐   ┌────────────────┐   │
│  │  Unlimited   │   │  7-Touch Sequence   │   │  AI Copilot    │   │
│  │  Mailboxes   │   │  Day 1 → Day 4 →    │   │  (subject line │   │
│  │  + Warmup    │   │  Day 8 → Day 12 →   │   │   optimization │   │
│  │  (built-in,  │   │  Day 18 → Day 25 →  │   │   + A/B test)  │   │
│  │  4.2M pool)  │   │  Day 35             │   │                │   │
│  └──────────────┘   └─────────────────────┘   └────────────────┘   │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  Inbox Rotation: 20–50 mailboxes across 10–25 domains        │   │
│  │  ESP rotation: Google Workspace + Microsoft 365 + SendGrid   │   │
│  │  Sending limits: 25–30 emails/day/mailbox                    │   │
│  │  Volume capacity: 500–1,500 emails/day                       │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                     │
└─────────────────────────────┬───────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│               CRM + ANALYTICS                                       │
│  HubSpot (free CRM) ← automated contact creation from replies      │
│  Google Sheets ← Smartlead/Instantly metrics sync (n8n workflow)    │
│  GlockApps ← weekly deliverability health check                    │
└─────────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- **Lead sourcing:** Apollo.io (Starter $49/mo or Pro $99/mo)
- **Enrichment + AI personalization:** Clay.com (Launch $185/mo)
- **Automation glue:** n8n (self-hosted on VPS or n8n.cloud $24/mo)
- **Sending:** Instantly.ai (Growth $37/mo, unlimited mailboxes)
- **Verification:** ZeroBounce PAYG or included in Clay waterfall
- **CRM:** HubSpot Free (or Pipedrive $25/mo)
- **Deliverability testing:** GlockApps ($79/mo Starter)
- **Notifications:** Slack / Telegram webhook

### Data Flow (Step by Step)
1. Define ICP in Apollo.io (title, industry, size, tech stack, location)
2. Apollo exports 200–500 verified prospects with email + LinkedIn URL
3. Clay ingests the list; Claygent AI researches each company (website, news, LinkedIn, job posts)
4. Clay generates personalization fields: icebreaker, company_pain, relevant_trigger
5. Clay webhook fires to n8n as each record completes
6. n8n validates email via ZeroBounce; adds lead to Instantly.ai campaign via API
7. Instantly.ai sends Day 1 email using Clay personalization fields as merge tags
8. Automated follow-ups sent on schedule (Days 4, 8, 12, 18, 25, 35)
9. n8n polls Instantly API every 5 minutes for new replies
10. Positive reply → HubSpot deal created → Slack notification → human picks up

### Automation Level
- **Automated (87%):** Lead sourcing (filter-based), enrichment, AI personalization, sending, warmup, follow-ups, bounce handling, reply detection, CRM record creation
- **Manual (13%):** ICP definition, sequence copy review, positive reply conversation

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Apollo.io Starter | $49 |
| Clay.com Launch | $185 |
| Instantly.ai Growth | $37 |
| n8n.cloud | $24 |
| ZeroBounce PAYG | $15 |
| HubSpot Free | $0 |
| GlockApps | $79 |
| Domains + mailboxes | $50 |
| **Total** | **~$440–520/mo** |

### Complexity
- **Setup time:** 6–10 hours
- **Technical skill required:** Medium (API integrations, n8n workflows, Clay table setup)
- **Maintenance:** Medium (weekly ICP refresh, A/B test monitoring, deliverability checks)

### Pros
- The most proven stack in the market — used by hundreds of high-performing outbound teams
- 87%+ automation with genuine AI personalization (not just templates)
- Scales to 1,000+ emails/day with unlimited Instantly mailboxes
- Clay waterfall enrichment maximizes email find rate
- Rich analytics across all stages

### Cons
- $440–520/mo — requires real sales volume to justify
- Russian market coverage is weak (Apollo has limited RU company data)
- Clay has a learning curve (Claygent prompting, table logic)
- All tools are US-based — Russian card payment issues possible

### Best Suited For
Global outbound targeting English-speaking markets (US, EU, UK, DACH). Mid-sized team (1–5 people doing outreach). Budget $400–600/month. Target volume: 300–1,000 emails/day.

---

## Variant 5: n8n Full AI Research Pipeline

### Description
A code-heavy n8n workflow that combines multi-source AI research (Perplexity for real-time web search, Claude Sonnet for writing, Apify for LinkedIn scraping) with a custom-built sequence engine backed by PostgreSQL/Supabase. Produces genuinely unique emails per lead — not template variations. The best cost/quality ratio for AI-heavy personalization without enterprise pricing.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                   LEAD INPUT LAYER                                  │
│  ┌────────────────────┐    ┌───────────────────────────────────┐    │
│  │  LinkedIn Sales    │    │  Apollo.io / Kontour Kompas       │    │
│  │  Navigator URLs    │    │  CSV export (name, co, email)     │    │
│  │  (manual list)     │    └────────────────────┬──────────────┘    │
│  └────────┬───────────┘                         │                  │
│           │                                     │                  │
│           └─────────────────────────────────────┘                  │
│                               ▼                                     │
│                    ┌──────────────────────┐                         │
│                    │  Supabase / Postgres  │                        │
│                    │  leads table:         │                        │
│                    │  id, email, name,     │                        │
│                    │  company, linkedin,   │                        │
│                    │  status, stage,       │                        │
│                    │  icebreaker,          │                        │
│                    │  next_send_at         │                        │
│                    └──────────┬───────────┘                        │
└───────────────────────────────┼────────────────────────────────────┘
                                │
                     ┌──────────▼────────────────────────────────────┐
                     │         n8n RESEARCH PIPELINE                 │
                     │         (runs on new lead arrival)            │
                     │                                               │
                     │  ┌────────────────────────────────────────┐   │
                     │  │ Step 1: LinkedIn Research (Apify)       │   │
                     │  │  Apify LinkedIn Profile Scraper →       │   │
                     │  │  headline, experience, recent_posts,    │   │
                     │  │  skills, company_description            │   │
                     │  └───────────────────┬────────────────────┘   │
                     │                      │                         │
                     │  ┌───────────────────▼────────────────────┐   │
                     │  │ Step 2: Real-time Web Research          │   │
                     │  │  Perplexity Sonar API →                 │   │
                     │  │  Query: "{company} recent news funding  │   │
                     │  │  product launches challenges 2025"      │   │
                     │  │  → Returns: 3–5 fresh facts about co.  │   │
                     │  └───────────────────┬────────────────────┘   │
                     │                      │                         │
                     │  ┌───────────────────▼────────────────────┐   │
                     │  │ Step 3: Company Website Scrape          │   │
                     │  │  Jina.ai Reader API →                   │   │
                     │  │  Extracts: about page, recent blog,     │   │
                     │  │  product positioning, key metrics       │   │
                     │  └───────────────────┬────────────────────┘   │
                     │                      │                         │
                     │  ┌───────────────────▼────────────────────┐   │
                     │  │ Step 4: Email Generation                │   │
                     │  │  Claude Sonnet (via Anthropic API) →   │   │
                     │  │  System: "You are an expert B2B sales  │   │
                     │  │  copywriter. Use PAS framework. Under  │   │
                     │  │  80 words. Include one specific fact   │   │
                     │  │  from the research."                   │   │
                     │  │  Input: all research context           │   │
                     │  │  Output: subject + body (JSON)         │   │
                     │  └───────────────────┬────────────────────┘   │
                     │                      │                         │
                     │  ┌───────────────────▼────────────────────┐   │
                     │  │ Step 5: Quality Gate                    │   │
                     │  │  n8n IF node checks:                   │   │
                     │  │  • Word count < 100                    │   │
                     │  │  • No spam words (list regex filter)   │   │
                     │  │  • Research fact referenced (string    │   │
                     │  │    inclusion check)                    │   │
                     │  │  Pass → save to Supabase               │   │
                     │  │  Fail → regenerate with tighter prompt │   │
                     │  └───────────────────┬────────────────────┘   │
                     └──────────────────────┼────────────────────────┘
                                            │
                     ┌──────────────────────▼────────────────────────┐
                     │         n8n SENDING PIPELINE                  │
                     │         (runs daily 8:30 AM)                  │
                     │                                               │
                     │  ┌────────────────────────────────────────┐   │
                     │  │ Query Supabase: leads due for sending   │   │
                     │  │ (status=ready, next_send_at <= now)     │   │
                     │  └──────────────────┬─────────────────────┘   │
                     │                     │                          │
                     │  ┌──────────────────▼─────────────────────┐   │
                     │  │ ZeroBounce validate (if not done yet)   │   │
                     │  └──────────────────┬─────────────────────┘   │
                     │                     │                          │
                     │  ┌──────────────────▼─────────────────────┐   │
                     │  │ Resend API / Nodemailer SMTP            │   │
                     │  │ (domain rotation: 3 domains, 6 boxes)  │   │
                     │  │ Random delay 60–240s between sends      │   │
                     │  └──────────────────┬─────────────────────┘   │
                     │                     │                          │
                     │  ┌──────────────────▼─────────────────────┐   │
                     │  │ Supabase update: sent_at, next_send_at  │   │
                     │  │ stage++ (email 1 → 2 → 3 → 4)         │   │
                     │  └────────────────────────────────────────┘   │
                     │                                               │
                     │  ┌────────────────────────────────────────┐   │
                     │  │ IMAP Reply Monitor (every 15 min)       │   │
                     │  │ → Supabase: status=replied              │   │
                     │  │ → Claude: classify reply (interested /  │   │
                     │  │   not / question / wrong person)        │   │
                     │  │ → Telegram bot: hot leads instant alert │   │
                     │  │ → Auto-draft reply queued in Notion     │   │
                     │  └────────────────────────────────────────┘   │
                     └───────────────────────────────────────────────┘
```

### Technology Stack
- **Orchestration:** n8n (self-hosted, Hetzner CX21 — 4 vCPU 8GB, €9/mo)
- **Database:** Supabase (free tier up to 500MB, or Pro $25/mo)
- **LinkedIn research:** Apify LinkedIn Profile Scraper ($49/mo, 10K actor runs)
- **Web research:** Perplexity Sonar API (Pro $20/mo, 1K requests/mo)
- **Website scraping:** Jina.ai Reader API (free for moderate usage)
- **AI writing:** Anthropic Claude Sonnet (API, ~$0.015/email at 3 API calls/lead)
- **Email sending:** Resend API ($0.40/1K after free 3K/mo) + Nodemailer SMTP backup
- **Verification:** ZeroBounce PAYG ($0.008/email)
- **Notifications:** Telegram Bot API (free)
- **Lead source:** Apollo.io API ($49/mo) + manual LinkedIn lists

### Data Flow (Step by Step)
1. New leads added to Supabase (from Apollo export, manual LinkedIn list, or form)
2. n8n triggers research pipeline per lead: Apify scrapes LinkedIn profile
3. Perplexity queries recent news about the company
4. Jina.ai reads the company homepage and about page
5. Claude Sonnet synthesizes all research into a unique sub-80-word email (JSON: subject + body)
6. Quality gate checks word count, spam words, research reference — regenerates if failing
7. Validated email stored in Supabase with status=ready
8. Daily sending pipeline fires at 8:30 AM — queries leads due for sending
9. Each email sent via Resend API (rotating 6 mailboxes across 3 domains)
10. Stage counter increments; next send date set (+3d, +7d, +14d for follow-ups)
11. IMAP monitor checks inbox every 15 minutes; Claude classifies reply intent
12. Interested/hot leads trigger Telegram alert + auto-draft reply queued in Notion

### Automation Level
- **Automated (90%):** LinkedIn scraping, web research, email generation, quality checking, sending, follow-up scheduling, reply detection, reply classification, Telegram alerts
- **Manual (10%):** Initial lead list sourcing (Apollo filters), final reply drafts review before sending

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Hetzner CX21 VPS | €9 |
| Supabase Pro | $25 |
| Apify (10K runs) | $49 |
| Perplexity Sonar Pro | $20 |
| Anthropic Claude API (1K leads) | $45 |
| ZeroBounce PAYG | $15 |
| Resend (10K emails) | $4 |
| Apollo.io Starter | $49 |
| Domains + mailboxes | $40 |
| **Total** | **~$260–350/mo** |

### Complexity
- **Setup time:** 8–16 hours
- **Technical skill required:** Medium-High (n8n, APIs, SQL, Supabase, SMTP config)
- **Maintenance:** Medium (weekly monitoring, prompt tuning, error handling)

### Pros
- Genuinely unique email per lead — not template variations with name swaps
- 2–3x higher reply rate compared to template-based approaches (~$0.02/lead for research)
- Full data ownership (Supabase, own SMTP)
- Works for both Russian and global markets
- Cost/quality ratio is best in class ($260–350/mo for 90% automation)
- Perplexity provides real-time facts vs. Clay's potentially stale data

### Cons
- Complex setup — requires developer familiarity
- Apify LinkedIn scraping is subject to LinkedIn Terms of Service
- Research pipeline adds 2–5 minutes per lead (not instant)
- Relies on multiple API services — failure of any one disrupts the pipeline
- No built-in warmup — must be managed separately (Mailreach or Warmbox)

### Best Suited For
Technical founder / developer running targeted campaigns. Budget $200–400/month. Wants genuine AI personalization, not cosmetic. Mixed Russian/global market. Volume: 50–200 emails/day (quality over quantity).

---

## Variant 6: Signal-Based Trigger Engine

### Description
A real-time event-driven architecture that sends emails only when a specific "buying signal" is detected — not on a static schedule. Signals include: company funded a round, executive hired, job posting for a relevant role, competitor switched, LinkedIn post about a specific pain. Each email references the triggering event. Reply rates are 3–5x higher than non-triggered outreach. This is the most sophisticated approach short of full AI SDR.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                    SIGNAL DETECTION LAYER                           │
│                                                                     │
│  ┌─────────────────┐  ┌──────────────────┐  ┌──────────────────┐   │
│  │ FUNDING SIGNALS │  │ HIRING SIGNALS   │  │ TECH SIGNALS     │   │
│  │                 │  │                  │  │                  │   │
│  │ Crunchbase API  │  │ Apify HH.ru      │  │ BuiltWith API    │   │
│  │ (new funding    │  │ Scraper          │  │ Bombora Intent   │   │
│  │  rounds)        │  │ (new vacancies   │  │ (vendor switch   │   │
│  │ Apollo intent   │  │  for data/       │  │  signals,        │   │
│  │ signals         │  │  analytics/      │  │  tech adoption)  │   │
│  │                 │  │  marketing roles │  │                  │   │
│  └────────┬────────┘  └────────┬─────────┘  └────────┬─────────┘   │
│           │                   │                      │             │
│  ┌────────┴───────────────────┴──────────────────────┴──────────┐  │
│  │ CONTENT SIGNALS                  SOCIAL SIGNALS              │  │
│  │                                                               │  │
│  │ RSS feeds: company blogs,        Apify LinkedIn post         │  │
│  │ industry news sites,             scraper: keywords =         │  │
│  │ press releases                   "marketing analytics" /     │  │
│  │                                  "data-driven" /             │  │
│  │ vc.ru / Habr RSS (RU market)     "attribution" / ROI        │  │
│  └────────────────────────────────────────────────────────────── ┘  │
└─────────────────────────────┬───────────────────────────────────────┘
                              │ signals stream
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    SIGNAL PROCESSOR (n8n)                           │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │ Signal Router                                                │    │
│  │  IF signal.type = "funding" AND signal.amount > $1M         │    │
│  │    AND company NOT in suppression_list                      │    │
│  │    AND no contact in last 90 days                           │    │
│  │  → enqueue for outreach                                     │    │
│  │                                                              │    │
│  │  IF signal.type = "hiring" AND role contains ["analytics",  │    │
│  │     "data", "BI", "marketing ops"]                          │    │
│  │  → enqueue with template = "hiring_signal"                  │    │
│  └─────────────────────────────────────────────────────────────┘    │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │ Deduplication + Suppression Check (Redis / Supabase)         │    │
│  │  • Was this company contacted in the last 90 days?           │    │
│  │  • Is this signal already processed?                         │    │
│  │  • Is company in unsubscribe / DNC list?                    │    │
│  └─────────────────────────────────────────────────────────────┘    │
└─────────────────────────────┬───────────────────────────────────────┘
                              │ qualified signal
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    CONTACT ENRICHMENT (Clay / Apollo)               │
│                                                                     │
│  Find decision maker at signaling company:                          │
│  Apollo API → find CMO / VP Marketing / Head of Analytics /        │
│  Marketing Director → verified email                               │
│                                                                     │
│  Clay enrichment: LinkedIn profile → Perplexity research →         │
│  context about person's current priorities                          │
└─────────────────────────────┬───────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    EMAIL GENERATION (AI Layer)                      │
│                                                                     │
│  Claude Sonnet prompt:                                              │
│  "Write an email referencing the specific signal:                   │
│   Signal: {signal_type} — {signal_detail}                          │
│   Lead: {name}, {title} at {company}                               │
│   Our offer: marketing analytics and attribution services           │
│   Framework: PAS, under 80 words, reference the signal explicitly  │
│   Subject: must be under 7 words"                                  │
│                                                                     │
│  → Subject line A/B variants (2 generated)                         │
│  → Email body                                                       │
│  → Follow-up #2 (3 days later, different angle)                    │
└─────────────────────────────┬───────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    SENDING + REPLY HANDLING                         │
│                                                                     │
│  ┌──────────────────┐    ┌─────────────────────────────────────┐    │
│  │  Instantly.ai or │    │  Smartlead.ai                       │    │
│  │  Smartlead       │    │  • Unlimited mailboxes + warmup      │    │
│  │  (via API)       │    │  • ESP rotation (Google/MS365)      │    │
│  │                  │    │  • Master Inbox (unified replies)   │    │
│  └──────────────────┘    └─────────────────────────────────────┘    │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  Reply Handler (n8n webhook from Instantly/Smartlead)         │   │
│  │  → Claude classifies: interested / not / wrong person /      │   │
│  │    question / referral                                       │   │
│  │  → Interested: immediate Telegram alert (5-min SLA)          │   │
│  │  → Referral: auto-create new lead record for the referral   │   │
│  │  → Question: auto-draft answer + queue for human review     │   │
│  └──────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- **Signal detection:** Crunchbase API, Apify (LinkedIn posts, job scraper), RSS feeds (vc.ru, Habr, TechCrunch), Bombora intent data
- **Signal processing + orchestration:** n8n (self-hosted)
- **Deduplication:** Redis (for fast set operations on processed signals)
- **Contact enrichment:** Apollo.io API + Clay.com
- **AI writing:** Claude Sonnet (Anthropic API)
- **Sending:** Instantly.ai or Smartlead.ai (via API)
- **Database:** Supabase (PostgreSQL)
- **Reply handling:** n8n + Claude classification
- **CRM:** HubSpot (auto-deal creation)

### Data Flow (Step by Step)
1. Signal detectors run on schedule (hourly for LinkedIn/RSS; daily for Crunchbase/HH.ru)
2. Each new signal passes through Router (type filter, amount threshold, ICP match)
3. Deduplication check against Supabase: skip if contacted in 90 days or already queued
4. For qualifying signal: Apollo API finds decision-maker at the company + verified email
5. Clay enriches with LinkedIn profile + Perplexity web research on the person
6. Claude generates signal-referenced email + 2 subject line variants
7. Email pushed to Instantly.ai via API (lead + personalized first message)
8. Instantly sends within time window (8–11 AM prospect local time)
9. 3-day follow-up auto-queued if no reply detected
10. Reply webhook to n8n → Claude classifies → routing based on intent
11. Interested leads → Telegram alert + HubSpot deal → human replies within 5 minutes

### Automation Level
- **Automated (92%):** Signal detection, deduplication, contact finding, enrichment, email generation, sending, follow-up, reply classification
- **Manual (8%):** Signal filter tuning (monthly), ICP updates, positive reply conversations

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Crunchbase API | $99 |
| Apify (job + LinkedIn scraping) | $99 |
| Apollo.io Pro | $99 |
| Clay.com Growth | $185 |
| Instantly.ai Hypergrowth | $97 |
| Claude API (500 emails) | $25 |
| Redis (Upstash) | $10 |
| Supabase Pro | $25 |
| n8n VPS | $15 |
| **Total** | **~$660–900/mo** |

### Complexity
- **Setup time:** 12–20 hours
- **Technical skill required:** High (APIs, Redis, Supabase, complex n8n flows, signal ingestion logic)
- **Maintenance:** Medium-High (signal quality monitoring, false positive filtering)

### Pros
- Highest reply rates of any non-AI-SDR variant (typically 10–20%)
- Every email has a genuine, non-generic opening (the triggering event)
- Self-limiting volume — sends only when signals exist (no spray-and-pray)
- Referral handling auto-creates new pipeline
- 5-minute alert SLA for hot leads maximizes conversion

### Cons
- Most expensive self-built variant ($660–900/mo)
- Complex to set up and debug
- Signal quality requires ongoing tuning (false positives are noise)
- Russian market signal sources (vc.ru, HH.ru) have less structured APIs
- Crunchbase + Bombora have limited Russian company coverage

### Best Suited For
Growth-stage B2B company with proven offer, targeting global or mixed Russian/global market. Team has 1 dedicated RevOps or technical marketer. Budget $600–1,000/month. Volume: 50–300 emails/day (signal-gated). Expected reply rate: 10–20%.

---

## Variant 7: Custom Code (TypeScript Monorepo)

### Description
A fully custom-built cold email engine in TypeScript — no third-party orchestration platforms, no no-code tools. Builds on Nodemailer/Resend for sending, BullMQ for rate-limited queuing, PostgreSQL for state management, and Anthropic SDK for AI. Gives maximum control, best cost efficiency at scale, and enables features not possible in any SaaS platform (custom reply parsing, ML scoring, custom analytics). Requires a developer.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                     MONOREPO STRUCTURE                              │
│                                                                     │
│  packages/                                                          │
│  ├── lead-ingestion/   → CSV/API lead import, validation, dedup     │
│  ├── enrichment/       → Hunter.io, Apollo, web scraping            │
│  ├── ai-writer/        → Anthropic SDK, prompt engineering          │
│  ├── email-sender/     → Nodemailer, Resend, BullMQ queue           │
│  ├── sequence-engine/  → State machine for follow-up logic          │
│  ├── reply-monitor/    → IMAP/Gmail API, reply classification       │
│  ├── analytics/        → PostgreSQL aggregations, dashboards        │
│  └── api/              → Hono HTTP API, webhook receivers           │
└─────────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     LEAD INGESTION SERVICE                          │
│                                                                     │
│  Input sources:                                                     │
│  • CSV file upload (web UI or CLI)                                  │
│  • Apollo.io webhook (real-time lead push)                          │
│  • Google Sheets sync (Sheets API polling)                          │
│  • Manual API call (POST /leads)                                    │
│                                                                     │
│  Processing:                                                        │
│  validator.js → email syntax check                                  │
│  python-email-validator → MX record check                           │
│  ZeroBounce API → full verification                                 │
│  Deduplication: check leads table by email hash                     │
│  → INSERT into PostgreSQL leads table                               │
└─────────────────────────────┬───────────────────────────────────────┘
                              │ Bull event: lead.created
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     ENRICHMENT SERVICE (BullMQ worker)              │
│                                                                     │
│  Queue: enrichment-queue (concurrency: 3)                           │
│                                                                     │
│  For each lead:                                                     │
│  1. Hunter.io domain search → find company emails pattern           │
│  2. Apollo People API → firmographics, LinkedIn URL                 │
│  3. Jina.ai Reader → company website text                          │
│  4. Perplexity Sonar → "{company} news 2025 2026"                  │
│  5. Assemble enrichment record → UPDATE leads SET enrichment=...   │
│  → Emit: lead.enriched                                              │
└─────────────────────────────┬───────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     AI WRITER SERVICE (BullMQ worker)               │
│                                                                     │
│  Queue: writing-queue (concurrency: 5)                              │
│                                                                     │
│  Using @anthropic-ai/sdk:                                           │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  const msg = await anthropic.messages.create({               │   │
│  │    model: 'claude-sonnet-4-6',                               │   │
│  │    messages: [{                                              │   │
│  │      role: 'user',                                           │   │
│  │      content: buildPrompt(lead, enrichment, sequence_step)   │   │
│  │    }],                                                       │   │
│  │    // no max_tokens, no temperature (per project rules)      │   │
│  │  });                                                         │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                     │
│  → Generates all 4 email steps upfront (batch)                     │
│  → Spam word check (regex against banned words list)               │
│  → Word count validation (< 100 words per email)                   │
│  → Store generated_emails table                                     │
│  → Emit: lead.ready_to_send                                        │
└─────────────────────────────┬───────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     SEQUENCE ENGINE (Cron + State Machine)          │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  State: PENDING → SENT_1 → SENT_2 → SENT_3 → SENT_4        │   │
│  │         → REPLIED | BOUNCED | UNSUBSCRIBED | FINISHED       │   │
│  │                                                              │   │
│  │  Schedule (cron 0 8 * * MON-FRI):                           │   │
│  │  SELECT leads WHERE next_send_at <= NOW()                   │   │
│  │  AND state NOT IN ('REPLIED','BOUNCED','UNSUBSCRIBED')      │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  SENDING ENGINE (BullMQ, rate limited)                       │   │
│  │                                                              │   │
│  │  nodemailer.createTransport({ ... })  // SMTP pool          │   │
│  │  OR new Resend(apiKey).emails.send()                        │   │
│  │                                                              │   │
│  │  Rate limiter: 1 email per 45–180s (random jitter)          │   │
│  │  Mailbox rotation: round-robin across 6 SMTP configs        │   │
│  │  Daily limit guard: max 30 sends per mailbox per day        │   │
│  │  DKIM signing: built into Nodemailer transport               │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                     │
│  After send:                                                        │
│  → UPDATE leads: sent_count++, last_sent_at, next_send_at +3d      │
│  → INSERT sends table (for analytics)                               │
└─────────────────────────────┬───────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     REPLY MONITOR + CLASSIFIER                      │
│                                                                     │
│  Gmail API watch (push notifications) OR IMAP polling every 5 min  │
│                                                                     │
│  On new email in inbox:                                             │
│  1. Match thread to lead by email address                           │
│  2. Claude API: classify intent (interested / not / question /      │
│     wrong_person / unsubscribe / auto_reply)                        │
│  3. UPDATE leads: state = REPLIED, reply_intent = classified        │
│  4. Route:                                                          │
│     interested → Telegram alert + HubSpot contact via REST API     │
│     unsubscribe → state = UNSUBSCRIBED, add to suppression list    │
│     question → draft answer via Claude, queue in Notion            │
│     wrong_person → flag for manual research                        │
└─────────────────────────────┬───────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     ANALYTICS API (Hono)                            │
│                                                                     │
│  GET /analytics/campaigns → open/reply/bounce rates by campaign    │
│  GET /analytics/deliverability → per-domain placement stats        │
│  GET /analytics/cohorts → lead batches vs performance              │
│  POST /webhooks/instantly → if using Instantly as backup sender    │
│                                                                     │
│  Dashboard: React/Next.js or simple Grafana (Postgres datasource)  │
└─────────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- **Runtime:** Node.js / TypeScript (Deno compatible)
- **Email sending:** Nodemailer (SMTP with connection pooling + DKIM) + Resend SDK as fallback
- **Queue:** BullMQ + Redis (rate limiting, retry logic, concurrency control)
- **Database:** PostgreSQL (lead state machine, analytics, suppression list)
- **AI:** Anthropic SDK (@anthropic-ai/sdk, claude-sonnet-4-6)
- **Enrichment:** Hunter.io API + Apollo.io API + Jina.ai Reader
- **Verification:** ZeroBounce Node.js SDK + local validator.js pre-check
- **Reply monitoring:** Gmail API (push) or node-imap
- **HTTP layer:** Hono (lightweight, fast)
- **CRM integration:** HubSpot REST API (Node.js `@hubspot/api-client`)
- **Infra:** PostgreSQL + Redis on Hetzner (or Supabase + Upstash)

### Data Flow (Step by Step)
1. Lead ingestion: CSV upload → validator.js syntax check → ZeroBounce API → INSERT PostgreSQL
2. BullMQ event `lead.created` triggers enrichment worker
3. Enrichment worker queries Hunter.io, Apollo, Jina.ai, Perplexity in parallel
4. Event `lead.enriched` triggers AI writer worker
5. Claude Sonnet generates all 4 email steps (batched) with spam word check
6. Sequence engine cron runs at 8 AM: selects leads due for sending
7. BullMQ send queue processes with rate limiting (45–180s random delay)
8. Nodemailer sends with DKIM via rotating SMTP pool (6 mailboxes)
9. PostgreSQL updated: state machine transitions, analytics events inserted
10. Gmail API push notification → reply classifier → intent routing

### Automation Level
- **Automated (95%):** Everything from lead ingestion to reply classification
- **Manual (5%):** Positive reply conversations, ICP definition, prompt engineering maintenance

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Hetzner CX21 (PostgreSQL + Redis + app) | €9 |
| Anthropic Claude API (1K leads × 4 emails) | $60 |
| ZeroBounce PAYG (1K leads) | $8 |
| Hunter.io Starter | $49 |
| Apollo.io Starter | $49 |
| Perplexity API | $20 |
| Resend (backup, 10K emails) | $4 |
| Google Workspace (6 mailboxes) | $36 |
| Domains (3 domains) | $5 |
| **Total** | **~$240–350/mo (at 1K leads/mo)** |

### Complexity
- **Setup time:** 40–80 hours (initial build)
- **Technical skill required:** Very High (TypeScript, PostgreSQL, BullMQ, SMTP, APIs)
- **Maintenance:** Medium (code updates, API key rotation, deliverability monitoring)

### Pros
- Maximum control — can implement any logic, any integration
- Most cost-efficient at scale (no per-seat SaaS fees)
- Full observability into every step
- Custom analytics unavailable in any SaaS tool
- No vendor lock-in — own everything
- Can add Russian-specific logic (152-ФЗ audit trails, ЕГРЮЛ validation)

### Cons
- 40–80 hours of development before first email goes out
- Requires ongoing developer maintenance
- No visual interface for non-technical team members
- Must build warmup separately (integrate Mailreach API)
- Bugs in sending logic can cause deliverability damage

### Best Suited For
Engineering-led company with an in-house developer. Wants to own the entire stack. Plans to scale to 5,000+ emails/day long-term. Happy to invest in build time for zero recurring SaaS costs. Mixed Russian/global market.

---

## Variant 8: Omnichannel Orchestrator (Email + LinkedIn + Telegram)

### Description
A multi-channel sequence engine that coordinates email, LinkedIn, and Telegram (popular in Russian B2B) into a single unified outreach cadence. Channels are not independent — they reference each other (email mentions the LinkedIn connection request, LinkedIn message references the email). Data from all channels feeds into one unified inbox. Studies show 287% better results than single-channel. Built on La Growth Machine or Lemlist + custom n8n glue layer.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                    UNIFIED LEAD DATABASE                            │
│  ┌────────────────────────────────────────────────────────────┐     │
│  │  Supabase / Airtable                                        │     │
│  │  Lead record: name, email, linkedin_url, telegram_handle,  │     │
│  │  company, position, icebreaker, sequence_stage,            │     │
│  │  channel_history (JSON), last_touch_at, next_touch_at      │     │
│  └────────────────────────────────────────────────────────────┘     │
└─────────────────────────────┬───────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    MULTI-CHANNEL SEQUENCE ENGINE                    │
│                                                                     │
│  SEQUENCE CADENCE (per lead):                                       │
│                                                                     │
│  Day 0  ──► EMAIL #1                                               │
│             From: outreach@company.com                              │
│             "Hi {name}, I sent you a LinkedIn request..."          │
│             [via Instantly.ai API]                                  │
│                                                                     │
│  Day 1  ──► LINKEDIN PROFILE VIEW                                  │
│             (social proof: "someone from our team viewed you")      │
│             [via La Growth Machine]                                 │
│                                                                     │
│  Day 3  ──► LINKEDIN CONNECTION REQUEST                            │
│             Note: "Hi {name}, I emailed you about analytics..."    │
│             [via La Growth Machine]                                 │
│                                                                     │
│  Day 5  ──► EMAIL #2 (references LinkedIn request)                 │
│             "I also sent you a connection request on LinkedIn,      │
│              following up on my note about {specific pain}"        │
│             [via Instantly.ai API]                                  │
│                                                                     │
│  Day 7  ──► LINKEDIN MESSAGE (if connected)                        │
│             Short: "Saw you accepted my request — did my email     │
│             reach you? Happy to share our [Company] case study"    │
│             [via La Growth Machine]                                 │
│                                                                     │
│  Day 10 ──► TELEGRAM MESSAGE (if RU market, handle found)         │
│             "Привет {name}, дублирую в Telegram — писал на email   │
│              и LinkedIn о [topic]. Есть 15 минут?"                 │
│             [via Telegram Bot API — custom worker]                  │
│                                                                     │
│  Day 14 ──► EMAIL #3 (final touch / breakup)                      │
│             "Last note — closing this out unless you'd like to     │
│              connect. Here's a quick [relevant insight] either way" │
│             [via Instantly.ai API]                                  │
└─────────────────────────────┬───────────────────────────────────────┘
                              │
         ┌────────────────────┼────────────────────┐
         ▼                    ▼                    ▼
┌───────────────┐    ┌────────────────┐    ┌──────────────────┐
│ EMAIL ENGINE  │    │ LINKEDIN ENGINE│    │ TELEGRAM ENGINE  │
│               │    │                │    │                  │
│ Instantly.ai  │    │ La Growth      │    │ Custom Python    │
│ (API mode)    │    │ Machine or     │    │ worker:          │
│               │    │ Lemlist        │    │ Telethon SDK     │
│ 10 mailboxes  │    │ (cloud-based   │    │ (personal acct   │
│ across 5      │    │  LinkedIn      │    │  send in context)│
│ domains       │    │  automation)   │    │                  │
└───────┬───────┘    └───────┬────────┘    └────────┬─────────┘
        │                    │                      │
        └────────────────────┴──────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    UNIFIED INBOX (n8n aggregator)                   │
│                                                                     │
│  All replies from all channels → normalized → single view:          │
│  EMAIL replies (IMAP webhook) ──────────────────────────────────┐   │
│  LINKEDIN messages (La Growth webhook) ─────────────────────────┤   │
│  TELEGRAM replies (Bot webhook) ───────────────────────────────►│   │
│                                                                  │   │
│  ┌───────────────────────────────────────────────────────────┐  │   │
│  │  n8n Reply Router:                                        │  │   │
│  │  1. Match to lead in Supabase by email/handle/name        │◄─┘   │
│  │  2. Update channel_history: {channel, timestamp, content} │      │
│  │  3. PAUSE all other channels for this lead               │      │
│  │  4. Claude: classify intent                               │      │
│  │  5. Route: interested → Telegram alert → HubSpot deal    │      │
│  └───────────────────────────────────────────────────────────┘      │
└─────────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- **Email sending:** Instantly.ai (API mode, $97/mo Hypergrowth)
- **LinkedIn automation:** La Growth Machine (€60/mo) or Lemlist ($99/mo)
- **Telegram messaging:** Telethon (Python SDK for personal Telegram account)
- **Orchestration:** n8n (self-hosted)
- **Database:** Supabase (unified lead + sequence state)
- **AI writing:** Claude Sonnet (generates channel-specific variations)
- **CRM:** HubSpot (cross-channel unified contact view)
- **Enrichment:** Apollo.io (email + LinkedIn URL) + Clay (personalization)

### Data Flow (Step by Step)
1. Lead enters Supabase with email + LinkedIn URL + optional Telegram handle
2. n8n sequence engine checks daily: which leads need which touch today
3. Day 0: n8n calls Instantly.ai API to send Email #1 referencing upcoming LinkedIn
4. Day 1: n8n triggers La Growth Machine profile view action
5. Day 3: La Growth Machine sends LinkedIn connection with personalized note
6. Day 5: n8n checks if connection accepted; sends Email #2 referencing LinkedIn
7. Day 7: If LinkedIn connected, La Growth sends direct message
8. Day 10 (RU leads only): Custom Telethon worker sends Telegram message
9. Day 14: Final email via Instantly.ai
10. Any reply on any channel: unified inbox webhook → Claude classifies → all channels paused → HubSpot deal + Telegram alert

### Automation Level
- **Automated (85%):** Sequence scheduling, email sending, LinkedIn actions, Telegram messages, reply aggregation, channel coordination, CRM updates
- **Manual (15%):** Lead sourcing, content creation per channel, positive reply conversations, LinkedIn account management (required for La Growth Machine)

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Instantly.ai Hypergrowth | $97 |
| La Growth Machine Pro | €80 |
| Claude API (writing) | $30 |
| Apollo.io Starter | $49 |
| Clay.com (enrichment) | $185 |
| Supabase Pro | $25 |
| n8n VPS | $15 |
| HubSpot Starter | $15 |
| **Total** | **~$500–700/mo** |

### Complexity
- **Setup time:** 20–40 hours
- **Technical skill required:** Medium-High (multi-channel integrations, Telethon setup, complex n8n flows)
- **Maintenance:** High (LinkedIn account health, Telegram account warming, cross-channel dedup)

### Pros
- 287% better results than email-only (per Instantly.ai data)
- Uniquely strong for Russian B2B (Telegram is a primary business channel in Russia)
- Cross-channel coordination feels natural, not robotic
- Unified inbox gives full picture of each prospect interaction
- 5-minute pause rule prevents embarrassing duplicate contacts

### Cons
- LinkedIn automation carries account ban risk (La Growth Machine reduces but doesn't eliminate it)
- Most complex orchestration of any variant
- Telegram personal account use requires careful warming
- High cost ($500–700/mo) requires high-value target to justify
- GDPR compliance across channels is complex

### Best Suited For
B2B company targeting mid-to-senior decision-makers in both Russia and global markets. Team has a dedicated outreach specialist. Budget $500–800/month. High-ticket offer ($10K+/deal) justifies the complexity. Volume: 30–100 prospects/week (quality-gated).

---

## Variant 9: AI SDR — Fully Autonomous Agent (Artisan Ava / Custom)

### Description
The maximum automation variant — a fully autonomous AI Sales Development Representative that handles the entire outbound motion without human involvement in the execution loop. Either an off-the-shelf AI SDR (Artisan Ava or custom-built using the Claude Agent SDK). Humans only define ICP and offer; the AI builds lists, researches, writes, sends, and follows up. Automation score: 97%.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                    HUMAN INPUT (one-time setup)                     │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  ICP Definition:                                             │   │
│  │  "Target: CMOs and VP Marketing at B2B SaaS companies,      │   │
│  │   50–500 employees, $5M–$50M revenue, US + EU, using        │   │
│  │   Google Ads and Meta Ads, growing 20%+ YoY"               │   │
│  │                                                              │   │
│  │  Offer Definition:                                           │   │
│  │  "We help B2B SaaS companies attribute marketing spend       │   │
│  │   accurately. Typical result: 30% CAC reduction in 90 days" │   │
│  │                                                              │   │
│  │  Brand Voice:                                               │   │
│  │  "Confident, data-driven, brief. No marketing buzzwords.    │   │
│  │   Lead with data, not features."                            │   │
│  └──────────────────────────────────────────────────────────────┘   │
└─────────────────────────────┬───────────────────────────────────────┘
                              │ once per quarter (ICP review)
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                 OPTION A: Artisan Ava (Off-the-shelf)               │
│                                                                     │
│  ┌───────────────────────────────────────────────────────────────┐  │
│  │  Artisan Platform:                                            │  │
│  │  • 300M+ contact database (built-in)                         │  │
│  │  • Autonomous prospect research (web + LinkedIn + intent)    │  │
│  │  • AI email writing (trained on high-performing templates)   │  │
│  │  • Sending via dedicated email infrastructure                │  │
│  │  • Reply handling and handoff to human when qualified        │  │
│  │  • Self-optimizing: A/B tests copy autonomously             │  │
│  │  • Integrates with HubSpot/Salesforce natively              │  │
│  │                                                              │  │
│  │  Human involvement: ICP setup + CRM review + hot lead calls │  │
│  └───────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘

         ─── OR ───

┌─────────────────────────────────────────────────────────────────────┐
│           OPTION B: Custom Claude Agent (SDK-based)                 │
│                                                                     │
│  ┌───────────────────────────────────────────────────────────────┐  │
│  │  Agent Loop (Claude Agent SDK):                               │  │
│  │                                                               │  │
│  │  SYSTEM PROMPT:                                               │  │
│  │  "You are an AI SDR for a marketing analytics company.       │  │
│  │   Your goal: find decision-makers matching ICP, research     │  │
│  │   them, write personalized emails, add to sending queue.    │  │
│  │   Work autonomously. Report to Telegram daily."              │  │
│  │                                                               │  │
│  │  TOOLS (MCP):                                                │  │
│  │  • apollo_search(filters) → list of prospects                │  │
│  │  • perplexity_search(query) → web research                   │  │
│  │  • linkedin_lookup(name, company) → profile data             │  │
│  │  • zerobounce_verify(email) → validity                       │  │
│  │  • add_to_queue(lead, email_content) → Instantly API         │  │
│  │  • get_replies() → list of recent replies                    │  │
│  │  • classify_reply(content) → intent label                    │  │
│  │  • notify_telegram(message) → send alert                     │  │
│  │  • log_analytics(event) → Supabase                           │  │
│  │                                                               │  │
│  │  AGENT LOOP (runs on schedule via cron):                      │  │
│  │  1. Check sending capacity (how many slots today?)           │  │
│  │  2. Search for new prospects matching ICP                    │  │
│  │  3. For each prospect: research → write → verify → enqueue  │  │
│  │  4. Check inbox for replies → classify → notify if hot      │  │
│  │  5. Self-assess: which sequences are performing? Adjust.    │  │
│  │  6. Daily Telegram report: sent/replied/hot leads            │  │
│  └───────────────────────────────────────────────────────────────┘  │
│                                                                     │
│  Infrastructure:                                                    │
│  Claude Agent SDK ──► Anthropic API (claude-sonnet-4-6)            │
│  Scheduled via: CosmOS (company-os) or simple cron                 │
│  Sending: Instantly.ai API (unlimited mailboxes)                   │
│  Database: Supabase (lead + event log)                              │
└─────────────────────────────┬───────────────────────────────────────┘
                              │ both options
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    HUMAN HANDOFF PROTOCOL                           │
│                                                                     │
│  Trigger: AI detects positive reply OR meeting request              │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  1. Telegram alert (immediate, with full context)            │   │
│  │  2. HubSpot deal created (stage: SDR Qualified)             │   │
│  │  3. AI prepares briefing: "Lead background, what they said,  │   │
│  │     recommended next step, common objections for this ICP"  │   │
│  │  4. Human responds within 5-minute SLA                       │   │
│  │  5. AI monitors: if no human response in 30 min →            │   │
│  │     sends holding reply: "Thanks, will be right with you"   │   │
│  └──────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

### Technology Stack

**Option A (Off-the-shelf):**
- Artisan.co (all-in-one, $1,500–2,000/mo) OR
- 11x.ai (Alice AI SDR, $5,000+/mo enterprise)

**Option B (Custom Agent):**
- Claude Agent SDK + Anthropic API (claude-sonnet-4-6)
- CosmOS or Deno Cron for scheduling
- Apollo.io API (prospect search)
- Perplexity Sonar API (web research)
- ZeroBounce API (verification)
- Instantly.ai API (sending)
- Supabase (state + analytics)
- Telegram Bot API (notifications)

### Data Flow (Step by Step)

**Option B custom agent:**
1. Cron fires agent at 7:00 AM on business days
2. Agent calls `apollo_search` with ICP filters → gets 20–50 new prospects
3. For each: `perplexity_search` (company research) + `linkedin_lookup` (profile)
4. Synthesizes research into unique email (subject + body) via inner reasoning
5. `zerobounce_verify` — skip invalid emails
6. `add_to_queue` → Instantly.ai API adds lead to active campaign with custom first message
7. Agent checks replies via `get_replies` → `classify_reply` for each
8. Hot leads: `notify_telegram` with briefing + HubSpot deal creation
9. Generates daily performance report → Telegram channel
10. Adapts: if reply rate on certain segment drops, adjusts ICP filters autonomously

### Automation Level
- **Automated (97%):** Everything — prospect finding, research, writing, sending, follow-ups, reply classification, analytics
- **Manual (3%):** ICP/offer definition (quarterly), hot lead conversations

### Cost Estimate (Monthly)
**Option A (Artisan):**
- Artisan Ava: ~$1,500–2,000/mo all-inclusive

**Option B (Custom):**
| Item | Cost |
|------|------|
| Anthropic Claude API (heavy usage) | $150 |
| Apollo.io Pro | $99 |
| Perplexity Pro | $20 |
| Instantly.ai Hypergrowth | $97 |
| ZeroBounce PAYG | $20 |
| Supabase Pro | $25 |
| VPS | $15 |
| **Total Option B** | **~$430–600/mo** |

### Complexity
- **Option A setup time:** 4–8 hours (SaaS onboarding)
- **Option B setup time:** 30–60 hours (agent development)
- **Technical skill required:** Option A: None / Option B: Expert (Claude SDK, prompt engineering, MCP tools)

### Pros
- Highest automation level possible (97%)
- Truly scales without linear headcount increase
- Consistent execution — no human variability in quality
- Option B is far cheaper than Option A at comparable automation level
- Self-optimizing (both options) — learns what works

### Cons
- Option A ($1,500–2,000/mo) is expensive for early-stage companies
- Option B requires significant development investment
- Pure AI emails can still feel slightly robotic — requires good prompt engineering
- No Russian market optimization in Artisan/11x (US-centric databases)
- Over-automation risk: no human in the loop until positive reply (quality risk)

### Best Suited For
Company at growth stage with proven ICP and offer. Wants to scale outbound without scaling headcount. Option A: non-technical team with budget. Option B: engineering-led company. Global market primarily; Russian market better served by Variant 3 or 10.

---

## Variant 10: Hybrid Enterprise — Russia + Global (Dual Stack)

### Description
A production-grade dual-stack architecture that runs two parallel pipelines: a Russian market stack (Trigga + Coldy + AmoCRM + Yandex 360) and a global market stack (Apollo + Clay + Instantly + HubSpot). Both pipelines feed into a unified analytics layer and are coordinated by a single n8n orchestration layer. Allows simultaneous optimization for Russian B2B specifics (152-ФЗ, ЕГРЮЛ, Yandex/Mail.ru) and global outreach best practices. This is the target architecture for scaling the B2B marketing analytics business across both markets.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                    UNIFIED ORCHESTRATION LAYER (n8n)                │
│                                                                     │
│  Master n8n instance (self-hosted, Hetzner CX31)                    │
│  Routes leads to Russian or Global pipeline based on:               │
│  • company_country field                                             │
│  • domain TLD (.ru, .рф → Russian pipeline)                         │
│  • Manual override (tag in lead source)                             │
└──────────────┬──────────────────────────────────────────┬───────────┘
               │ RU leads                                 │ Global leads
               ▼                                          ▼
┌──────────────────────────────┐        ┌──────────────────────────────┐
│   RUSSIAN PIPELINE           │        │   GLOBAL PIPELINE            │
│                              │        │                              │
│  LEAD SOURCING               │        │  LEAD SOURCING               │
│  ┌──────────────────────┐    │        │  ┌──────────────────────┐    │
│  │ Trigga.ru            │    │        │  │ Apollo.io            │    │
│  │ ЕГРЮЛ + auto-enrich  │    │        │  │ 275M contacts        │    │
│  │ Контур.Компас (OKVED)│    │        │  │ Intent signals       │    │
│  │ 2GIS, HeadHunter     │    │        │  │ Tech stack filters   │    │
│  │ signals              │    │        │  └──────────┬───────────┘    │
│  └──────────┬───────────┘    │        │             │                │
│             │                │        │  ENRICHMENT                 │
│  ENRICHMENT │                │        │  ┌──────────▼───────────┐    │
│  ┌──────────▼───────────┐    │        │  │ Clay.com             │    │
│  │ ZeroBounce (verify)  │    │        │  │ Claygent AI research │    │
│  │ Basic personalization│    │        │  │ 150+ data providers  │    │
│  │ (name, company, OKVED│    │        │  │ LinkedIn + news      │    │
│  │  industry context)   │    │        │  │ AI personalization   │    │
│  └──────────┬───────────┘    │        │  └──────────┬───────────┘    │
│             │                │        │             │                │
│  SENDING                     │        │  SENDING                     │
│  ┌──────────▼───────────┐    │        │  ┌──────────▼───────────┐    │
│  │ Coldy.ai             │    │        │  │ Instantly.ai         │    │
│  │ Yandex 360 (6 boxes) │    │        │  │ Google Workspace +   │    │
│  │ 3 .ru domains        │    │        │  │ Microsoft 365        │    │
│  │ RU inbox warmup pool │    │        │  │ 20 mailboxes         │    │
│  │ 30–50 emails/day/box │    │        │  │ 10 domains           │    │
│  │ RU-language copy     │    │        │  │ 25–30 emails/day/box │    │
│  └──────────┬───────────┘    │        │  └──────────┬───────────┘    │
│             │                │        │             │                │
│  CRM: AmoCRM               │        │  CRM: HubSpot               │
│  Reply: manual + Coldy     │        │  Reply: n8n auto-handler    │
└──────────────┬───────────────┘        └──────────────┬───────────────┘
               │                                       │
               └───────────────────┬───────────────────┘
                                   ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    UNIFIED AI PERSONALIZATION LAYER                 │
│              (shared between both pipelines, called per lead)       │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  Claude Sonnet (Anthropic API)                               │   │
│  │                                                              │   │
│  │  RU prompt: Russian business culture, тезисы instead of     │   │
│  │  bullets, formal address (Уважаемый/Добрый день), shorter   │   │
│  │  CTAs, avoiding aggressive American sales language           │   │
│  │                                                              │   │
│  │  Global prompt: AIDA framework, data-first, English,        │   │
│  │  case study reference, clear meeting CTA                    │   │
│  │                                                              │   │
│  │  Both: under 80 words, single CTA, no buzzwords             │   │
│  └──────────────────────────────────────────────────────────────┘   │
└─────────────────────────────┬───────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    UNIFIED ANALYTICS + REPORTING                    │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  Supabase (unified events table)                             │   │
│  │  ← Coldy API webhook (RU metrics)                            │   │
│  │  ← Instantly API webhook (Global metrics)                   │   │
│  │  ← AmoCRM sync (RU deals)                                   │   │
│  │  ← HubSpot sync (Global deals)                              │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  Weekly Telegram Report (generated by Claude from Supabase): │   │
│  │  RU pipeline: sent/open/reply rate + cost per reply         │   │
│  │  Global pipeline: sent/open/reply rate + cost per reply     │   │
│  │  Comparative: which market is performing better this week?  │   │
│  │  A/B test results (auto-updated)                             │   │
│  │  Hot leads pipeline by market                               │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  Deliverability Monitoring                                   │   │
│  │  GlockApps (weekly placement test across Gmail/Yandex/Mail) │   │
│  │  MXToolbox (blacklist monitoring)                            │   │
│  │  Auto-alert if RU inbox placement drops below 80%          │   │
│  └──────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

### Technology Stack

**Russian Pipeline:**
- Lead sourcing: Trigga.ru, Контур.Компас
- Sending: Coldy.ai + Yandex 360 (6 mailboxes, 3 .ru domains)
- CRM: AmoCRM (Russian hosting, 152-ФЗ compliant)
- Payments: All RU-native

**Global Pipeline:**
- Lead sourcing: Apollo.io ($99/mo Pro)
- Enrichment: Clay.com ($185/mo Launch)
- Sending: Instantly.ai ($97/mo Hypergrowth)
- CRM: HubSpot (free or Starter)

**Shared Layer:**
- Orchestration: n8n (self-hosted, Hetzner CX31 — 8 vCPU 16GB, €16/mo)
- AI writing: Anthropic Claude Sonnet API
- Verification: ZeroBounce PAYG
- Analytics: Supabase (unified events)
- Deliverability: GlockApps ($79/mo)
- Notifications: Telegram Bot
- Web research: Perplexity Sonar API

### Data Flow (Step by Step)
1. Leads arrive from any source (Trigga, Apollo, manual, ad lead form)
2. n8n router reads `company_country` / domain TLD → assigns to RU or Global pipeline
3. **RU path:** ZeroBounce verify → Claude (Russian-language prompt) → Coldy.ai sequence via API
4. **Global path:** Clay enrichment (waterfall + Claygent) → Claude (English prompt) → Instantly.ai via API
5. Both pipelines run sequences at market-appropriate sending limits and times
6. Both pipeline replies webhook to n8n → unified Supabase events table
7. Claude classifies all replies (works in Russian and English)
8. Hot leads → Telegram alert (dual market view) → respective CRM (AmoCRM or HubSpot)
9. Weekly: Claude reads Supabase → generates bilingual performance report → Telegram
10. Monthly: ICP review + prompt quality audit + domain health check

### Automation Level
- **Automated (90%):** Lead routing, verification, enrichment (global), writing, sending, warmup, follow-ups, reply classification, analytics reporting
- **Manual (10%):** ICP definition, copy template review, positive reply conversations (both markets)

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Trigga.ru (2K RU contacts) | ₽1,990 (~$22) |
| Coldy.ai | ₽2,900 (~$32) |
| Yandex 360 (6 mailboxes) | ₽900 (~$10) |
| AmoCRM | ₽4,000 (~$44) |
| Apollo.io Pro | $99 |
| Clay.com Launch | $185 |
| Instantly.ai Hypergrowth | $97 |
| Anthropic Claude API | $60 |
| ZeroBounce PAYG (3K emails) | $24 |
| Perplexity Sonar | $20 |
| GlockApps Starter | $79 |
| Supabase Pro | $25 |
| n8n Hetzner CX31 | €16 |
| Domains + mailboxes (global) | $50 |
| **Total** | **~$770–950/mo** |

### Complexity
- **Setup time:** 30–60 hours
- **Technical skill required:** High (n8n orchestration across two independent stacks, Supabase, multiple webhooks, Russian and global tool APIs)
- **Maintenance:** High (two stacks = double the monitoring surface; weekly analytics review)

### Pros
- The only variant that fully optimizes for both markets simultaneously
- Russian pipeline gets native RU deliverability; global pipeline gets AI enrichment depth
- Unified analytics allows apples-to-apples market comparison
- Modular: each pipeline can be upgraded independently
- Shared AI writing layer means improving prompts benefits both markets
- Most appropriate for the specific company context (Russian primary, global secondary)

### Cons
- Highest operational complexity
- $800–950/mo requires meaningful sales volume to justify
- Two CRMs (AmoCRM + HubSpot) — must avoid contact data fragmentation
- Russian pipeline team and global pipeline team need separate process documentation
- Russian card payment issues for global tools (use virtual cards)

### Best Suited For
B2B marketing analytics company actively selling in both Russian and global markets. Team of 2–5 people with at least one technical person. Budget $800–1,000/month. Target volume: 100–300 emails/day RU + 100–200 emails/day Global. This is the recommended target architecture for the company described in the research context.

---

## Selection Guide

### Choose by budget

| Budget | Best Variant |
|--------|-------------|
| Under $100/mo | Variant 1 (Minimal RU) or Variant 2 (n8n Sheets) |
| $100–300/mo | Variant 5 (n8n Full AI) |
| $300–500/mo | Variant 4 (Apollo→Clay→Instantly) |
| $500–800/mo | Variant 6 (Signal-Based) or Variant 8 (Omnichannel) |
| $800–1,000/mo | Variant 10 (Hybrid RU+Global) |
| $1,500+/mo | Variant 9 (AI SDR — Artisan) |

### Choose by market

| Market | Best Variant |
|--------|-------------|
| Russia only | Variant 1 or Variant 3 |
| Global only | Variant 4 or Variant 9 |
| Both markets | Variant 10 |

### Choose by automation priority

| Priority | Best Variant |
|----------|-------------|
| Maximum automation | Variant 9 (97%) |
| High automation + control | Variant 7 (Custom Code, 95%) |
| High automation + low cost | Variant 5 (n8n Full AI, 90%) |
| Balanced | Variant 4 (Apollo→Clay→Instantly, 87%) |
| Human review included | Variant 2 (n8n Sheets, 75%) |

### Recommended Progression Path

```
Month 1–2:   Variant 1 or 2  → validate ICP + offer with real market feedback
Month 3–4:   Variant 3 or 4  → add AI personalization, prove reply rate > 5%
Month 5–6:   Variant 5       → deepen AI research, hit 10%+ reply rate
Month 7–9:   Variant 10      → launch global pipeline in parallel to RU
Month 10+:   Variant 6       → add signal-based triggering as an overlay
```

---

## Key Architecture Principles (Applicable to All Variants)

1. **Deliverability first.** No emails until SPF/DKIM/DMARC are configured and warmup is running. Bounce rate > 2% = stop and fix infrastructure.

2. **50 emails/day/mailbox maximum.** Including warmup emails. Infrastructure sizing: 1 domain per 2–3 mailboxes.

3. **Verify before sending.** ZeroBounce or NeverBounce before every campaign. Target 95%+ verified rate. Never send to catch-all addresses at high volume.

4. **Under 80 words.** Every email variant. Emails under 80 words outperform longer ones. Single CTA.

5. **Follow-ups generate 55% of all replies.** Never skip them. 4–7 touches over 3–5 weeks is optimal.

6. **Quality over quantity.** 100 hyper-targeted leads outperform 10,000 generic. Use signal-based filtering when possible.

7. **Suppression list maintained.** All unsubscribes permanently removed within 24 hours. Russian compliance: one-click unsubscribe mandatory per 152-ФЗ.

8. **Reply detection stops all follow-ups.** Never auto-send after a human reply. The sequence engine must check reply status before each send.

9. **Reply rate is the only metric that matters.** Open rate is gaming (tracking pixels inflate it and deliverability tools penalize pixels). Reply rate → meetings → revenue.

10. **A/B test one variable at a time.** Minimum 200 emails per variant. Wait 5–7 business days. Test order: subject line → opening line → CTA → sequence structure.
