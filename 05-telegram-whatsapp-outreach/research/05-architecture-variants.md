# Telegram & WhatsApp Outreach: 10 Architecture Variants

**Channel:** 05 — Telegram/WhatsApp Outreach  
**Context:** B2B marketing analytics company, Russia-primary (Telegram) + Global (WhatsApp)  
**Date:** April 2026  
**Research basis:** Reports 01–04 (tools, libraries, templates, guides)

---

## Quick Comparison Matrix

| # | Name | Automation | Cost/mo | Complexity | Ban Risk | Best For |
|---|------|-----------|---------|------------|----------|---------|
| 1 | Bot-First Minimal | Medium | $50–120 | Low | Very Low | MVP / early stage |
| 2 | n8n Self-Hosted Hub | High | $80–200 | Medium | Very Low | Technical teams |
| 3 | Russia CRM Stack | High | $200–400 | Medium | Low | Russia-first B2B |
| 4 | Userbot Engine | Very High | $150–350 | High | High | Aggressive growth |
| 5 | Omnichannel SaaS | High | $350–700 | Low | Very Low | Global + Russia |
| 6 | AI Sales Agent | Very High | $400–800 | Medium | Low | AI-native outreach |
| 7 | Managed Bulk Service | Very High | $500–2000 | Very Low | Medium | Volume campaigns |
| 8 | Hybrid Multi-Account | Very High | $300–600 | Very High | Medium | Scale + safety |
| 9 | WhatsApp-Primary Global | High | $200–500 | Medium | Very Low | Global markets |
| 10 | Full-Stack Enterprise | Very High | $1500–4000 | Very High | Low | Enterprise B2B |

---

## Variant 1: Bot-First Minimal Stack

### Description
The simplest production-ready architecture. A single Telegram bot (Aiogram or grammY) handles inbound leads, delivers automated reports, and manages basic outreach sequences. WhatsApp added via WhatsApp Business API BSP. No userbot, no scraping — fully compliant.

### Architecture Diagram
```
┌─────────────────────────────────────────────────────────┐
│                     DATA LAYER                           │
│  Google Sheets (contacts + status)  ←→  SQLite/Postgres  │
└───────────────────┬─────────────────────────────────────┘
                    │
         ┌──────────▼──────────┐
         │   Aiogram Bot (TG)   │         ┌──────────────────┐
         │  - /start command    │         │  WhatsApp BSP    │
         │  - Qualification FSM │         │  (AiSensy/WATI)  │
         │  - Report delivery   │         │  - Templates      │
         │  - Follow-up queue   │         │  - Broadcasts     │
         └──────────┬──────────┘         └────────┬─────────┘
                    │                              │
         ┌──────────▼──────────────────────────────▼──────┐
         │              APScheduler Job Queue               │
         │   - Send follow-up #1 after 24h                  │
         │   - Send follow-up #2 after 72h                  │
         │   - Mark as 'converted' or 'dead'                │
         └────────────────────────────────────────────────┘
```

### Tech Stack
- **Telegram:** Aiogram v3 (Python) or grammY (TypeScript)
- **WhatsApp:** AiSensy ($10/mo) or WATI ($49/mo) — official BSP
- **Scheduling:** APScheduler (Python) / node-cron
- **Storage:** Google Sheets or SQLite
- **Hosting:** Single VPS (2 CPU, 2 GB RAM)

### Data Flow
1. Prospect starts bot or clicks WhatsApp link
2. FSM qualification flow (3–5 questions: company, role, pain point)
3. Lead stored in sheet with timestamp + qualification score
4. Scheduled job sends follow-up messages at T+24h, T+72h, T+7d
5. Positive response → human rep notified via Telegram alert to team

### Automation Level
- Lead capture: 100% automated
- Follow-up sequences: 100% automated
- Initial prospecting / list building: manual (bot waits for inbound)
- Human handoff: semi-automated (alert sent, rep takes over)

### Cost Estimate
| Component | Monthly |
|-----------|---------|
| VPS hosting | $10–20 |
| AiSensy WhatsApp | $10–30 |
| Telegram Bot (free API) | $0 |
| **Total** | **$20–50** |

### Complexity
**Low.** One Python/TypeScript file for the bot, one BSP dashboard, APScheduler for queuing. 1–2 days to set up.

### Pros
- Zero ban risk (official APIs only)
- Fast to deploy (1–3 days)
- Low operating cost
- Easy to maintain

### Cons
- No list building / cold prospecting
- Requires inbound traffic first (channel, ads, or manual list)
- Limited to opt-in audience
- No personalization beyond name/company

### Best Suited For
Early-stage companies validating messenger outreach before investing in infrastructure. Companies with existing inbound leads wanting to automate nurturing.

---

## Variant 2: n8n Self-Hosted Automation Hub

### Description
n8n as the central orchestration engine connecting Telegram Bot API, WhatsApp Business Cloud API, a CRM, and lead sources (Google Sheets, Apollo.io, manual CSV). All workflow logic lives in visual n8n flows — no custom code. Deployable on a single $20/mo VPS.

### Architecture Diagram
```
  LEAD SOURCES                  n8n ORCHESTRATION HUB               CHANNELS
┌────────────────┐           ┌────────────────────────────┐      ┌────────────────┐
│ Google Sheets  │──────────▶│                            │─────▶│  Telegram Bot  │
│ CSV upload     │           │  ┌──────────────────────┐  │      │  (Bot API)     │
│ Apollo.io API  │──────────▶│  │  Lead Qualification  │  │      └────────────────┘
│ Form webhook   │           │  │  Sequence Builder    │  │
└────────────────┘           │  │  A/B test router     │  │      ┌────────────────┐
                             │  │  CRM sync            │  │─────▶│  WhatsApp      │
┌────────────────┐           │  │  Error handling      │  │      │  Business API  │
│ Kommo / Bitrix │◀─────────▶│  └──────────────────────┘  │      └────────────────┘
│ CRM            │           │                             │
└────────────────┘           │  Scheduling: n8n cron nodes│      ┌────────────────┐
                             │  Memory: n8n Data Tables   │─────▶│  Email (SMTP)  │
                             └────────────────────────────┘      └────────────────┘
```

### Tech Stack
- **Orchestration:** n8n (self-hosted, Docker)
- **Telegram:** n8n Telegram Bot node (Bot API)
- **WhatsApp:** n8n WhatsApp Business Cloud node
- **CRM:** Kommo (amoCRM) or HubSpot via n8n nodes
- **Lead enrichment:** Apollo.io via HTTP Request node
- **AI personalization:** OpenAI node (claude-4.5-haiku or gemini-2.5-flash)
- **Storage:** n8n Data Tables + Google Sheets

### Data Flow
1. New lead added to Google Sheets → n8n webhook fires
2. Enrich via Apollo.io (contact data, job title, company size)
3. AI node generates personalized first message
4. Route to Telegram Bot or WhatsApp based on lead geography
5. Schedule T+24h, T+72h, T+7d follow-ups in n8n queue
6. Response detected → push to Kommo CRM as deal, notify rep

### Automation Level
- Lead capture + enrichment: 90% automated
- Personalization: AI-generated (90% automated)
- Sequence management: 100% automated
- Cold prospecting: manual list input or Apollo API trigger

### Cost Estimate
| Component | Monthly |
|-----------|---------|
| VPS (n8n + Docker) | $20–40 |
| Apollo.io (data) | $49 |
| OpenAI/LLM calls | $10–30 |
| WhatsApp API (via Meta) | Per message ~$0.002–0.01 |
| Kommo CRM | $25–75 |
| **Total** | **$100–200** |

### Complexity
**Medium.** n8n visual builder eliminates most code. Docker setup is 30 min. Building all workflows takes 1–2 weeks.

### Pros
- 7,000+ integrations via n8n
- No per-operation fees (self-hosted)
- Full audit trail of every message
- Highly customizable without code
- Official APIs only — no ban risk

### Cons
- VPS maintenance required
- n8n learning curve for complex flows
- No native Telegram userbot — inbound-first for Telegram
- Requires initial lead list or inbound channel

### Best Suited For
Technical teams of 2–5 people. Companies wanting to build a durable, auditable outreach infrastructure without vendor lock-in. Best choice for connecting multiple data sources.

---

## Variant 3: Russia CRM-First Stack (Kommo + Wazzup + BotHelp)

### Description
The standard Russia B2B playbook. Kommo (amoCRM) as the CRM, Wazzup as the messenger-CRM bridge (connects Telegram + WhatsApp to Kommo natively), and BotHelp or Salebot for automated broadcast sequences to opted-in subscribers. Sales reps work entirely inside Kommo; bots handle nurturing.

### Architecture Diagram
```
         PROSPECTS
            │
     ┌──────▼───────────────────────────────────────────┐
     │                    KOMMO (amoCRM)                  │
     │  Deals Pipeline │ Contact Cards │ Salesbot         │
     └─────┬────────────────────────────────┬────────────┘
           │                                │
    ┌──────▼──────┐                 ┌───────▼────────┐
    │    WAZZUP   │                 │    BOTHELP /   │
    │  Messenger  │                 │    SALEBOT     │
    │  Bridge     │                 │                │
    │  ─────────  │                 │  Broadcast to  │
    │  Telegram   │                 │  subscribers   │
    │  WhatsApp   │                 │  Drip sequences│
    │  Instagram  │                 │  Funnels       │
    │  VK         │                 └────────────────┘
    └──────┬──────┘
           │ Two-way sync
     ┌─────▼──────┐   ┌───────────────┐
     │  Telegram  │   │  WhatsApp     │
     │  Account   │   │  Business API │
     └────────────┘   └───────────────┘
```

### Tech Stack
- **CRM:** Kommo (amoCRM) — $15–25/user/mo
- **Messenger bridge:** Wazzup — ~$20/mo
- **Bot + broadcast:** BotHelp — paid plan or Salebot
- **Telegram:** Personal account channels + Bot API via Wazzup
- **WhatsApp:** Official API via Wazzup BSP integration
- **Analytics:** Built-in Kommo analytics + BotHelp stats

### Data Flow
1. Lead enters via Telegram/WhatsApp (direct message, bot, or group)
2. Wazzup captures conversation → creates Kommo deal automatically
3. Kommo Salesbot runs qualification questions via messenger
4. Rep picks up deal in Kommo; all messages appear in deal card
5. BotHelp sends mass broadcasts to subscriber lists (opted-in)
6. Drip sequences run automatically inside BotHelp for nurturing

### Automation Level
- Lead capture: 95% (Wazzup auto-creates deals)
- Qualification: 80% (Salesbot, escalates to rep)
- Broadcast/nurture: 100% (BotHelp)
- Cold prospecting: manual (import lists to BotHelp)

### Cost Estimate
| Component | Monthly |
|-----------|---------|
| Kommo (3 users) | $75 |
| Wazzup | $20–40 |
| BotHelp | $30–60 |
| **Total** | **$125–175** |

### Complexity
**Medium-Low.** All no-code SaaS products. Integration via Wazzup is plug-and-play. 2–5 days setup.

### Pros
- Russia-market standard — widely understood by local ops teams
- No-code, well-documented
- Reps never leave Kommo — unified inbox
- BotHelp funnels proven for Russian B2B (23% lead-to-customer conversion)
- Wazzup connects Telegram personal accounts (not just bots)

### Cons
- Primarily inbound-driven; needs lead source
- Limited global WhatsApp broadcast capabilities vs. WATI/AiSensy
- Wazzup personal account usage has some Telegram ToS risk
- Less flexible for complex multi-channel automation

### Best Suited For
Russia-first B2B companies with a sales team of 3–15 reps. Companies already using Kommo or Bitrix24. Ideal for service businesses where reps handle deals conversationally.

> **Ultra-budget alternative:** See **07-ultra-budget-variant.md** — replaces Kommo ($75/mo) + Wazzup ($20–40/mo) + BotHelp ($30–60/mo) with Chatwoot self-hosted + Meta Cloud API direct + Aiogram hand-coded drip sequences. Total cost $11–23/mo on Hetzner CX11. Requires developer setup; ~80% of Variant 3 capability.

---

## Variant 4: Userbot Engine (Pyrofork/Telethon + Anti-Detect)

### Description
Maximum Telegram automation using MTProto userbots (Pyrofork — the actively maintained Pyrogram fork; or Telethon via Codeberg fork) combined with AdsPower anti-detect browser for multi-account management. Scrapes target groups, extracts member lists, sends personalized DMs at scale across 10–50 warmed accounts. Highest capability, highest risk.

### Architecture Diagram
```
┌─────────────────────────────────────────────────────────┐
│              ACCOUNT FARM (AdsPower)                     │
│  Account_01  Account_02  ...  Account_50                 │
│  [Proxy_01]  [Proxy_02]  ...  [Proxy_50]                 │
│  [SIM_01]    [SIM_02]    ...  [SIM_50]                   │
└─────────────┬──────────────────────────────────────────┘
              │ MTProto sessions
┌─────────────▼──────────────────────────────────────────┐
│              CONTROL LAYER (Python / FastAPI)            │
│                                                          │
│  ┌────────────────┐     ┌─────────────────────────────┐ │
│  │  Scraper       │     │  Sender                     │ │
│  │  (Pyrogram)    │     │  (Pyrogram multi-account)   │ │
│  │                │     │                             │ │
│  │  GetParticipants│    │  send_message()             │ │
│  │  Filter: active │    │  asyncio.sleep(random 30-90s│ │
│  │  Export: CSV   │     │  rotate accounts per 50 DMs │ │
│  └───────┬────────┘     └─────────────┬───────────────┘ │
│          │                            │                  │
│  ┌───────▼────────────────────────────▼───────────────┐ │
│  │           Redis Queue + SQLite State DB              │ │
│  │   lead_id | account_id | status | send_time          │ │
│  └────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────────────────┐
│              HUMANIZATION LAYER                          │
│  - Random delay: 30–90s between messages                 │
│  - Typing simulation: send_chat_action(TYPING)           │
│  - Account switching: every 40–50 DMs per account        │
│  - Message variation: 5+ templates, randomized           │
│  - Time window: 09:00–20:00 local time only              │
└─────────────────────────────────────────────────────────┘
```

### Tech Stack
- **Userbot:** Pyrofork (active Pyrogram fork) or Telethon (Codeberg fork)
- **Anti-detect:** AdsPower ($4.5/mo + plans)
- **Proxies:** Mobile proxies — 1 per account (~$15–25/proxy/mo)
- **Queue:** Redis + Celery or asyncio task groups
- **Storage:** SQLite for session state, CSV for lead lists
- **Scraping:** `GetParticipantsRequest` via Pyrogram
- **Control API:** FastAPI dashboard for campaign management

### Data Flow
1. Define target groups (competitors' groups, industry channels)
2. Scraper extracts members: username, ID, last_seen, bio
3. Filter: active within 30 days, has username, not a bot
4. Export filtered list to Redis send queue
5. Sender distributes DMs across 10–50 accounts with random delays
6. Responses captured to SQLite; webhook fires to CRM
7. Positive responses routed to human rep Telegram

### Automation Level
- Scraping: 100% automated
- Sending: 100% automated (with configured delays)
- Personalization: template-based (semi-automated)
- Account warming: semi-manual (4-week protocol)

### Cost Estimate
| Component | Monthly |
|-----------|---------|
| AdsPower (50 profiles) | $15–30 |
| Mobile proxies (50 × $20) | $500–1000 |
| SIM cards / phone numbers | $100–300 (one-time + refresh) |
| VPS (control server) | $20–40 |
| **Total** | **$635–1370** |

### Complexity
**High.** Python async programming, proxy management, account farming, anti-ban protocol. Requires dedicated ops attention. 2–4 weeks to build and warm up.

### Pros
- Highest volume: 10,000–50,000 DMs/day
- Access to any group member as cold prospect
- No inbound dependency — fully cold outreach
- Real MTProto client (harder to detect than bot)

### Cons
- High ban risk without proper warming and rotation
- Legal/ToS grey area — violates Telegram ToS for mass DMs
- Expensive in proxy costs
- Accounts get banned periodically — ops overhead
- 2025 Telegram detection significantly improved

### Best Suited For
Aggressive growth phases. Companies with dedicated technical ops team. Must-have: proper 4-week account warming, mobile proxies, message diversity. Use only for initial growth, then migrate to owned audience.

---

## Variant 5: Omnichannel SaaS Platform (Respond.io)

### Description
Single SaaS platform managing Telegram + WhatsApp + Instagram + email in one unified inbox. Respond.io handles broadcast automation, AI chatbots, CRM sync (HubSpot/Salesforce), and multi-agent team inbox. Zero infrastructure management. Best for global teams.

### Architecture Diagram
```
┌──────────────────────────────────────────────────────────┐
│                    RESPOND.IO PLATFORM                    │
│                                                           │
│  ┌─────────────────────────────────────────────────────┐ │
│  │                  UNIFIED INBOX                       │ │
│  │  All conversations from all channels in one place   │ │
│  └──────────────────────┬──────────────────────────────┘ │
│                         │                                 │
│  ┌──────────┐  ┌────────▼────────┐  ┌─────────────────┐ │
│  │ Telegram │  │   Workflow      │  │   WhatsApp      │ │
│  │ Bot API  │  │   Automation   │  │   Business API  │ │
│  │ Channel  │  │   Engine       │  │   Channel       │ │
│  └──────────┘  │                │  └─────────────────┘ │
│                │  Broadcasts    │                        │
│  ┌──────────┐  │  Drip seqs    │  ┌─────────────────┐  │
│  │Instagram │  │  AI chatbot   │  │  HubSpot /      │  │
│  │ Channel  │  │  A/B tests    │  │  Salesforce     │  │
│  └──────────┘  │  Assignments  │  │  Sync           │  │
│                └───────────────┘  └─────────────────┘  │
└──────────────────────────────────────────────────────────┘
                          │
                ┌─────────▼──────────┐
                │   Team Dashboard   │
                │  Reps handle warm  │
                │  leads from all    │
                │  channels          │
                └────────────────────┘
```

### Tech Stack
- **Platform:** Respond.io — $99–199/mo
- **Channels:** Telegram Bot API, WhatsApp Business Cloud, Instagram
- **AI:** Built-in AI agent or OpenAI integration
- **CRM:** HubSpot or Salesforce native sync
- **Broadcasts:** Built-in bulk messaging with template management

### Data Flow
1. Import contact list to Respond.io (CSV, CRM sync, or API)
2. Create broadcast campaign → select template → target segment
3. Broadcast fires across selected channels (TG + WA simultaneously)
4. Responses appear in unified inbox → AI chatbot handles initial response
5. AI qualifies: budget, timeline, decision-maker status
6. Hot leads assigned to rep with full conversation history
7. Rep closes deal; outcome synced to HubSpot/Salesforce

### Automation Level
- Broadcast: 100% automated
- Initial response/qualification: 90% (AI chatbot)
- CRM sync: 100% automated
- Human handoff: triggered by qualification score

### Cost Estimate
| Component | Monthly |
|-----------|---------|
| Respond.io (Starter) | $99 |
| WhatsApp message fees | $50–200 |
| CRM (HubSpot Pro) | $90 |
| **Total** | **$240–390** |

### Complexity
**Low.** Full SaaS, no infrastructure. Onboarding in 1–3 days. Workflow builder is visual.

### Pros
- True omnichannel in one platform
- No infrastructure maintenance
- Built-in AI + CRM sync
- Official APIs only — zero ban risk
- Team collaboration built-in

### Cons
- Vendor lock-in to Respond.io
- Per-seat pricing grows with team
- Less flexible than self-hosted n8n for complex logic
- WhatsApp broadcast still requires pre-approved templates

### Best Suited For
Global teams needing WhatsApp + Telegram + Instagram unified. Marketing agencies managing multiple clients. Companies where sales reps need a simple, unified inbox without technical complexity.

---

## Variant 6: AI-Native Sales Agent Architecture

### Description
An autonomous AI agent (Claude claude-4.5-haiku or Gemini 2.5 Flash) runs inside Telegram and WhatsApp, engaging leads in natural language conversation, qualifying them using BANT criteria, and booking calendar appointments autonomously. Humans only see deals that are fully qualified.

### Architecture Diagram
```
INBOUND TRIGGER           AI AGENT CORE              INTEGRATIONS
     │                         │
     ▼                         ▼
[Telegram Webhook]    ┌────────────────────────┐    ┌─────────────┐
[WhatsApp Webhook]───▶│  Conversation Manager   │───▶│  Calendar   │
[Form Submission]     │                        │    │  (Cal.com)  │
                      │  ┌──────────────────┐  │    └─────────────┘
                      │  │  LLM Core        │  │
                      │  │  claude-4.5-haiku│  │    ┌─────────────┐
                      │  │  or Gemini 2.5F  │  │───▶│  CRM        │
                      │  │                  │  │    │  (Kommo /   │
                      │  │  System prompt:  │  │    │  HubSpot)   │
                      │  │  - Company info  │  │    └─────────────┘
                      │  │  - ICP criteria  │  │
                      │  │  - BANT script   │  │    ┌─────────────┐
                      │  │  - Objections DB │  │───▶│  Rep Alert  │
                      │  └──────────────────┘  │    │  (TG msg to │
                      │                        │    │  sales team)│
                      │  Memory: Redis / n8n   │    └─────────────┘
                      │  per-user session      │
                      └────────────────────────┘
                                │
                      ┌─────────▼──────────┐
                      │  Qualification DB   │
                      │  - BANT scores      │
                      │  - Conversation log │
                      │  - Booking status   │
                      └────────────────────┘
```

### Tech Stack
- **AI Model:** claude-4.5-haiku (fast, cheap) or gemini-2.5-flash
- **Orchestration:** n8n AI Agent node or LangChain (Python)
- **Telegram:** Aiogram v3 (webhook mode)
- **WhatsApp:** WhatsApp Business Cloud API (Meta)
- **Memory:** Redis (per-user conversation context, 2h TTL)
- **Calendar:** Cal.com API for autonomous booking
- **CRM:** Kommo or HubSpot via API

### Data Flow
1. Prospect messages bot via Telegram or WhatsApp
2. Message + conversation history sent to LLM with system prompt
3. LLM generates contextual, personalized response
4. If lead asks pricing/demo → LLM offers calendar booking
5. Cal.com API creates meeting slot → sends confirmation
6. If BANT qualified → CRM deal created + rep alerted
7. If stuck or frustrated → human handoff trigger fires

### Automation Level
- Conversation handling: 95% automated
- BANT qualification: 90% automated
- Meeting booking: 100% automated
- Complex objection handling: escalated to human

### Cost Estimate
| Component | Monthly |
|-----------|---------|
| LLM API (claude-4.5-haiku) | $20–80 (volume-dependent) |
| n8n self-hosted or cloud | $20–50 |
| Redis (Upstash) | $10 |
| WhatsApp API | $30–100 |
| Cal.com | $12 |
| **Total** | **$92–242** |

### Complexity
**Medium.** Main complexity is system prompt engineering and conversation flow design. LangChain or n8n AI Agent handles the rest. 1–2 weeks to build and test.

### Pros
- Genuinely conversational (not just template-based)
- Available 24/7, instant responses
- Handles objections using company knowledge base
- Low cost per conversation at scale
- Works in Russian and English natively

### Cons
- LLM can hallucinate — requires extensive prompt testing
- Context window limits for very long conversations
- Compliance check needed (AI must identify as AI in some markets)
- No proactive cold outreach — inbound/warm only

### Best Suited For
Companies with significant inbound traffic that want to qualify leads 24/7 without human SDR cost. Analytics companies that can train the AI on their specific value propositions and case studies.

---

## Variant 7: Managed Bulk Service Architecture

### Description
Outsource Telegram mass DM delivery to specialized services (Telegram Growth Studio, Botto.ai, P1SMS). The company provides lead lists and message templates; the service handles delivery, anti-ban, and account rotation. WhatsApp delivered via official BSP (AiSensy or Getgabs). Zero technical infrastructure for the company.

### Architecture Diagram
```
    YOUR COMPANY                  MANAGED SERVICES
┌─────────────────┐
│  Lead List CSV  │──────────────▶ ┌───────────────────────┐
│  (from scraping │               │  Telegram Growth Studio│
│   or Apollo)    │               │  or Botto.ai           │
└─────────────────┘               │                        │
                                  │  - Account rotation    │
┌─────────────────┐               │  - Anti-ban protection │
│  Message        │──────────────▶│  - Delivery tracking   │
│  Templates      │               │  - 500K msgs/day cap   │
│  (personalized  │               └───────────┬───────────┘
│   variants)     │                           │ Delivery reports
└─────────────────┘                           ▼
                                  ┌───────────────────────┐
┌─────────────────┐               │ Your Telegram accounts│
│  Tracking Sheet │◀──────────────│ or their farm accounts│
│  - Sent count   │               └───────────────────────┘
│  - Reply count  │
│  - Conversions  │               ┌───────────────────────┐
└─────────────────┘               │    AiSensy / Getgabs  │
                                  │  (WhatsApp BSP)        │
┌─────────────────┐               │  - Official API        │
│  WhatsApp List  │──────────────▶│  - Template campaigns  │
│  (opted-in)     │               │  - Analytics dashboard │
└─────────────────┘               └───────────────────────┘
```

### Tech Stack
- **Telegram delivery:** Telegram Growth Studio ($35/1K msgs) or Botto.ai (0.40 RUB/contact)
- **WhatsApp:** AiSensy ($10/mo) or Getgabs (SMB pricing)
- **Lead lists:** Google Sheets + manual or Apollo CSV export
- **Tracking:** Google Sheets or Airtable for campaign tracking
- **CRM:** Kommo or any CRM for reply management

### Data Flow
1. Build or purchase lead list (Telegram usernames, WhatsApp numbers)
2. Write 3–5 message variants for A/B testing
3. Upload list + templates to managed service dashboard
4. Service delivers over agreed timeline (e.g., 10K/day spread over 5 days)
5. Replies forwarded to your Telegram account or CRM
6. Sales team handles positive replies manually

### Automation Level
- Delivery: 100% automated (by managed service)
- Lead generation: manual (you provide the list)
- Reply handling: manual (your sales team)
- Reporting: semi-automated (service dashboard)

### Cost Estimate
| Component | Per Campaign |
|-----------|-------------|
| TG Growth Studio (10K msgs) | $350 |
| AiSensy (WhatsApp 2K msgs) | $30 + Meta fees |
| Apollo.io lead list | $50–100 |
| **Total per 12K message campaign** | **$430–480** |

### Complexity
**Very Low.** No technical setup. 1–2 days to prepare list and templates, then hand off.

### Pros
- Fastest to launch (hours, not weeks)
- No infrastructure management
- Battle-tested anti-ban from specialized provider
- Scale on demand

### Cons
- Limited control/customization
- Dependency on third-party service
- Higher per-message cost at scale vs. self-hosted
- Cold Telegram DMs still carry ToS risk
- No automation of replies — manual follow-up required

### Best Suited For
Companies wanting to test messaging before building infrastructure. One-off campaigns for events or product launches. Teams without technical resources.

---

## Variant 8: Hybrid Multi-Account Rotation Stack

### Description
A self-built architecture combining official Bot API (safe broadcast) with a small fleet of 5–15 warmed userbot accounts for targeted DMs. The bot handles inbound and channel broadcasts; userbots handle selective cold outreach to high-value targets. Anti-detect browser (Multilogin) provides account isolation. Balances scale and safety.

### Architecture Diagram
```
┌────────────────────────────────────────────────────────────┐
│                    MANAGEMENT LAYER                         │
│             FastAPI Control Dashboard                       │
└──────────┬────────────────────────────┬────────────────────┘
           │                            │
    ┌──────▼───────┐           ┌────────▼──────────────────┐
    │  OFFICIAL    │           │    USERBOT FLEET           │
    │  BOT LAYER   │           │                            │
    │              │           │  ┌─────────────────────┐   │
    │  Aiogram Bot │           │  │ Account_01 (Python) │   │
    │  - Channel   │           │  │ Account_02 (Python) │   │
    │    broadcast │           │  │ ...                 │   │
    │  - Inbound   │           │  │ Account_15 (Python) │   │
    │    handling  │           │  └─────────────────────┘   │
    │  - Report    │           │       │                     │
    │    delivery  │           │  Multilogin isolation       │
    │              │           │  Residential proxies        │
    └──────┬───────┘           │  Rate: 40 DMs/account/day  │
           │                   └────────────────┬────────────┘
           │                                    │
    ┌──────▼────────────────────────────────────▼────────────┐
    │                   SHARED STATE (Redis)                  │
    │   - Lead queue       - Account health scores            │
    │   - Sent status      - Ban detection flags              │
    │   - Conversation log - Retry queue                      │
    └────────────────────────────────────────────────────────┘
           │                                    │
    ┌──────▼──────────────────────────────────────────────┐
    │                     CRM SYNC                         │
    │      Kommo / HubSpot via webhook                     │
    └──────────────────────────────────────────────────────┘
```

### Tech Stack
- **Official bot:** Aiogram v3 (Python)
- **Userbots:** Pyrofork (Pyrogram fork, active 2026)
- **Anti-detect:** Multilogin ($29–79/mo, 10–100 profiles)
- **Proxies:** Residential proxies ($5–15/proxy/mo for 15 accounts)
- **Queue:** Redis + Celery
- **Control API:** FastAPI
- **Storage:** PostgreSQL
- **WhatsApp:** Official BSP (WATI or AiSensy) — separate safe channel

### Data Flow
1. Bot broadcasts to channel + handles inbound (safe layer)
2. Sales ops uploads targeted cold prospect list (200–600/day total)
3. Control layer distributes: 40 DMs per account across 15 accounts
4. Random delays 30–90s, typing simulation, time-of-day restrictions
5. Response detection via event listeners on all accounts
6. Positive response → flagged in Redis → rep alerted via bot → CRM deal
7. Health monitor: if account gets restricted → rotate out, activate backup

### Automation Level
- Channel broadcast: 100% automated
- Cold DM dispatch: 95% automated
- Account health management: 80% automated
- Reply handling: 30% automated (detection) + human rep

### Cost Estimate
| Component | Monthly |
|-----------|---------|
| Multilogin (100 profiles) | $79 |
| Residential proxies (15) | $150 |
| VPS (bot + Redis + DB) | $30 |
| Phone numbers / SIM | $50 (amortized) |
| WATI (WhatsApp) | $49 |
| **Total** | **$358** |

### Complexity
**Very High.** Requires Python async expertise, Redis/Celery knowledge, proxy management, anti-detect browser configuration. 3–6 weeks to build. Ongoing ops required.

### Pros
- 600+ targeted DMs/day with reasonable safety
- Official bot layer provides zero-risk broadcast channel
- Modular — can scale account count up or down
- WhatsApp remains fully compliant (separate layer)
- Custom control dashboard gives full visibility

### Cons
- Most complex architecture to build and maintain
- Ongoing account warming cost (SIM cards, time)
- Telegram ToS violation risk for userbot DMs
- Account bans are inevitable — requires ops system
- Requires dedicated technical team member

### Best Suited For
Scale-up phase companies that have validated their messaging. Teams with a dedicated growth engineer. Situation: need 500+ daily outreach touchpoints on Telegram while maintaining official channels.

---

## Variant 9: WhatsApp-Primary Global Outreach Stack

### Description
For global markets (Middle East, India, Latin America, Africa) where WhatsApp dominates. Built around official WhatsApp Business Cloud API with Twilio or 360Dialog as BSP. n8n handles automation logic. Telegram secondary via Bot API. Strong AI chatbot via WhatsApp Flows.

### Architecture Diagram
```
      LEAD SOURCES                  AUTOMATION                 CHANNELS
┌──────────────────┐         ┌────────────────────┐     ┌──────────────────┐
│ Google Ads CTWA  │────────▶│                    │────▶│ WhatsApp Primary  │
│ Landing page form│         │     n8n Hub        │     │ (Official API)   │
│ LinkedIn lead gen│         │                    │     │                  │
│ Apollo.io lists  │────────▶│  ┌──────────────┐  │     │  - Broadcast     │
└──────────────────┘         │  │ Workflow:    │  │     │    campaigns     │
                             │  │             │  │     │  - WhatsApp Flows │
                             │  │ 1. Enrich   │  │     │    (structured   │
                             │  │ 2. Segment  │  │     │    forms in chat) │
                             │  │ 3. Template │  │     │  - Drip sequences│
                             │  │    select   │  │     │  - AI chatbot    │
                             │  │ 4. Send     │  │     └──────────────────┘
                             │  │ 5. Qualify  │  │
                             │  │ 6. CRM push │  │     ┌──────────────────┐
                             │  └──────────────┘  │────▶│ Telegram Bot     │
                             │                    │     │ (Secondary)      │
                             └────────────────────┘     └──────────────────┘
                                       │
                             ┌─────────▼──────────┐
                             │ HubSpot CRM + AI   │
                             │ Lead scoring        │
                             │ Pipeline stages     │
                             └────────────────────┘
```

### Tech Stack
- **WhatsApp BSP:** Twilio ($0.005/msg markup) or 360Dialog (€5/mo + Meta fees)
- **Automation:** n8n (self-hosted)
- **AI chatbot:** n8n AI Agent with claude-4.5-haiku
- **WhatsApp Flows:** Meta's native structured forms within WhatsApp
- **CRM:** HubSpot (free–$90/mo)
- **Lead source:** CTWA (Click-to-WhatsApp) Google Ads + Landing pages
- **Telegram:** python-telegram-bot (secondary, Russia contacts)

### Data Flow
1. CTWA ad clicked → 72-hour free-form window opens
2. AI chatbot greets in WhatsApp, qualifies using conversation + WhatsApp Flows
3. WhatsApp Flows capture structured data (company size, budget, timeline)
4. n8n pushes qualified lead to HubSpot with full context
5. Marketing template campaign: solution-aligned sequence (3–5 messages)
6. Positive engagement → rep assigned in HubSpot → takes over WhatsApp conversation
7. Russian prospects detected by phone prefix → routed to Telegram Bot instead

### Automation Level
- Inbound handling: 90% automated (AI chatbot)
- Lead qualification via Flows: 100% structured
- Sequence delivery: 100% automated
- Russia routing: 100% automated (phone prefix detection)

### Cost Estimate
| Component | Monthly |
|-----------|---------|
| 360Dialog BSP | €5 + Meta fees (~$50–150) |
| n8n cloud ($20) or self-hosted | $20 |
| HubSpot (Starter) | $45 |
| Google Ads (CTWA) | Variable |
| LLM API | $20–50 |
| **Total platform** | **$135–265** |

### Complexity
**Medium.** WhatsApp Business API setup takes 3–5 days (Meta verification). n8n workflows are visual. WhatsApp Flows require Meta Business account configuration.

### Pros
- Zero ban risk (all official APIs)
- CTWA ads enable compliant cold outreach via paid channel
- WhatsApp Flows dramatically improve qualification data quality
- Global scale — 2.8B+ WhatsApp users
- Free 72-hour window from CTWA reduces costs

### Cons
- WhatsApp template approval required (24–48h per template)
- Per-message pricing adds up at scale
- Weaker for Russian market (Telegram dominant there)
- CTWA requires paid advertising budget

### Best Suited For
Companies targeting global markets outside Russia. SaaS companies with paid advertising budget. B2B analytics companies entering Middle East, India, or Latin American markets.

---

## Variant 10: Full-Stack Enterprise Architecture

### Description
Enterprise-grade end-to-end architecture combining lead intelligence (Enreach.ai or Apollo), multi-channel orchestration, AI personalization at each step, full CRM integration, analytics pipeline, and compliance layer. Designed for teams doing 1,000+ outreach touchpoints/day across Telegram + WhatsApp + email.

### Architecture Diagram
```
INTELLIGENCE LAYER
┌─────────────────────────────────────────────────────────┐
│  Enreach.ai (500M+ B2B contacts, Telegram + LinkedIn)   │
│  Apollo.io (contact enrichment + intent signals)         │
│  Pyrofork/Telethon scraper (Telegram group member extraction) │
└──────────────────────────┬──────────────────────────────┘
                           │ Enriched leads
ORCHESTRATION LAYER        ▼
┌─────────────────────────────────────────────────────────┐
│                     n8n (self-hosted)                    │
│                                                          │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────────┐  │
│  │ Segmentation │  │ AI Personal- │  │  A/B Test     │  │
│  │ Engine       │  │ ization      │  │  Router       │  │
│  │              │  │ (Gemini 2.5F │  │               │  │
│  │ ICP score    │  │  or Claude   │  │  Variant A/B  │  │
│  │ Persona tag  │  │  haiku)      │  │  Winner select│  │
│  └──────┬───────┘  └──────┬───────┘  └───────┬───────┘  │
│         └─────────────────┴──────────────────┘          │
│                           │                              │
└───────────────────────────┼──────────────────────────────┘
                            │
DELIVERY LAYER              ▼
┌──────────────┐   ┌────────────────┐   ┌────────────────┐
│  Telegram    │   │   WhatsApp     │   │  Email         │
│              │   │   Business API │   │  (Instantly/   │
│  Bot API     │   │   (WATI)       │   │  Mailgun)      │
│  CRMchat     │   │                │   │                │
│  (sequences) │   │  Broadcasts    │   │  Cold sequences│
│              │   │  AI chatbot    │   │                │
└──────┬───────┘   └────────┬───────┘   └───────┬────────┘
       └──────────────────┬─┘                   │
                          │                     │
CRM LAYER                 ▼
┌─────────────────────────────────────────────────────────┐
│            Kommo (Russia) / HubSpot (Global)            │
│                                                          │
│  Deal Pipeline │ Lead Scoring │ Rep Assignment           │
│  Sequence tracking │ Conversation logs │ Attribution     │
└──────────────────────────┬──────────────────────────────┘
                           │
ANALYTICS LAYER            ▼
┌─────────────────────────────────────────────────────────┐
│  Google Looker Studio / Metabase                         │
│                                                          │
│  - Reply rates by channel / message variant              │
│  - Conversion: reply → call → deal                       │
│  - Cost per qualified lead per channel                   │
│  - Account health metrics (userbot layer if used)        │
└─────────────────────────────────────────────────────────┘
```

### Tech Stack
- **Lead intelligence:** Enreach.ai + Apollo.io
- **Orchestration:** n8n self-hosted (Docker, 4 CPU, 8 GB RAM)
- **Telegram sequences:** CRMchat ($28/mo) + Aiogram bot
- **WhatsApp:** WATI ($49/mo) or 360Dialog
- **Email:** Instantly.ai or Mailgun
- **AI personalization:** Gemini 2.5 Flash (cost-efficient) or Claude claude-4.5-haiku
- **CRM:** Kommo + Wazzup (Russia) / HubSpot (global)
- **Analytics:** Metabase on same VPS

### Data Flow
1. Enreach.ai ICP search → 500M contact DB → filtered list
2. Apollo.io enrichment waterfall: email, phone, LinkedIn, signals
3. AI segmentation: persona tagging (CMO / Head of Marketing / Analyst)
4. AI personalization: unique first message per persona + company context
5. Multi-channel dispatch: Telegram bot → WhatsApp template → Email (staggered)
6. A/B testing: winner message auto-detected after 200 sends
7. Responses → Kommo/HubSpot → rep notification → conversation takeover
8. Full analytics pipeline: attribution from signal to closed deal

### Automation Level
- Lead sourcing: 80% automated (Enreach search)
- Enrichment: 100% automated
- Personalization: 95% AI-generated
- Delivery: 100% automated
- CRM + analytics: 100% automated
- Human: only takes over qualified conversations

### Cost Estimate
| Component | Monthly |
|-----------|---------|
| Enreach.ai | Custom (est. $500–2000) |
| Apollo.io | $99/user |
| n8n VPS (large) | $60–80 |
| CRMchat | $28 |
| WATI | $49 |
| Instantly.ai | $37 |
| Kommo (5 users) | $125 |
| Gemini/Claude API | $50–150 |
| **Total** | **$950–2570** |

### Complexity
**Very High.** Requires dedicated RevOps engineer, 4–8 weeks to build, ongoing optimization. Multiple systems must stay in sync.

### Pros
- Maximum coverage: every viable lead in ICP reached
- Full attribution from first touch to deal close
- AI-driven personalization at scale
- A/B testing built-in to continuously improve
- All channels coordinated — no duplicate outreach

### Cons
- Highest cost of any variant
- Requires dedicated technical ops
- Multiple integration points = multiple failure modes
- Risk of compliance issues if userbot layer included
- Overkill for teams < 10 people or < 500 leads/month

### Best Suited For
Analytics companies with $50K+ monthly marketing budget. Teams doing 1,000+ outreach attempts per day. Enterprise B2B with 6–18 month sales cycles where multi-touch orchestration is critical.

---

## Decision Guide

```
START HERE: What is your primary market?
│
├── RUSSIA-FIRST
│   ├── Small team (1-3 people), limited budget → Variant 3 (CRM Stack)
│   ├── Technical team, want control → Variant 2 (n8n Hub)
│   ├── Need cold outreach at scale → Variant 4 (Userbot) or Variant 8 (Hybrid)
│   └── Enterprise sales team (5+ reps) → Variant 10 (Full Stack)
│
├── GLOBAL-FIRST
│   ├── WhatsApp dominant market → Variant 9 (WA-Primary)
│   ├── Multi-channel needed → Variant 5 (Respond.io)
│   └── AI-first preference → Variant 6 (AI Agent)
│
└── BOTH MARKETS
    ├── Just starting → Variant 1 (Bot-First Minimal) → scale up
    ├── No tech team → Variant 7 (Managed Service)
    └── Scaling up → Variant 2 or 5, then 10

KEY DECISION FACTORS:
- Budget < $200/mo → Variants 1, 2, 3
- Budget $200-500/mo → Variants 5, 6, 8
- Budget $500+/mo → Variants 9, 10
- No tech team → Variants 3, 5, 7
- High volume needed → Variants 4, 8, 10
- Zero ban risk required → Variants 1, 2, 3, 5, 6, 9
```

---

*Research basis: Reports 01–04 (tools, libraries, templates, guides) | April 2026*
