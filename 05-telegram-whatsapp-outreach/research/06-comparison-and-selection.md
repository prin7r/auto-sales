---
title: "Comparison & Selection: Top 3 Telegram/WhatsApp Outreach Architectures"
date: 2026-04-16
scope: B2B marketing analytics company — Telegram/WhatsApp automated outreach
channel: 05 — Telegram/WhatsApp Outreach
based_on:
  - 01-tools-and-platforms.md
  - 02-libraries-and-code-tools.md
  - 03-automation-templates.md
  - 04-guides-and-methodologies.md
  - 05-architecture-variants.md
  - 07-ultra-budget-variant.md
---

# Comparison & Selection: Top 3 Telegram/WhatsApp Outreach Architectures

**Context:** B2B marketing analytics company selling analytics, tactical/strategic marketing services and reports.  
Primary market: Russia (Telegram dominant, 950M+ MAU, 80–90% open rates).  
Secondary market: Global (WhatsApp dominant, 2.8B users).  
**Goal:** Select the top 3 architecture variants for phased implementation.

---

## Part 1: Comparison Matrix — All 10 Variants

### Scoring Methodology

Each variant is scored on 7 criteria weighted for a B2B marketing analytics company operating in Russia-first + Global markets:

| Criterion | Weight | Rationale |
|-----------|--------|-----------|
| **Automation Level** (1–5) | 20% | Core requirement: minimize manual outreach ops |
| **Russia / Telegram Coverage** (1–5) | 25% | Primary market — Telegram is #1 Russian business messenger |
| **Global / WhatsApp Coverage** (1–5) | 10% | Secondary market — WhatsApp for non-Russian prospects |
| **CRM & Attribution Quality** (1–5) | 20% | Critical for analytics company: track conversations → revenue |
| **Ban Risk Safety** (1–5, inverse of risk) | 15% | Platform bans destroy ongoing campaigns; compliance = continuity |
| **Implementation Speed** (1–5) | 5% | Time-to-first-outreach matters |
| **Scalability** (1–5) | 5% | Growth ceiling per architecture |

**Score = Σ (criterion score × weight)**

---

### Scoring Table

| # | Variant | Auto (×0.20) | Russia/TG (×0.25) | Global/WA (×0.10) | CRM/Attr (×0.20) | Safety (×0.15) | Speed (×0.05) | Scale (×0.05) | **Weighted Total** |
|---|---------|-------------|-------------------|--------------------|-------------------|----------------|---------------|---------------|--------------------|
| 1 | Bot-First Minimal | 3 (0.60) | 3 (0.75) | 3 (0.30) | 2 (0.40) | 5 (0.75) | 5 (0.25) | 2 (0.10) | **3.15** |
| 2 | n8n Self-Hosted Hub | 4 (0.80) | 3 (0.75) | 4 (0.40) | 4 (0.80) | 5 (0.75) | 3 (0.15) | 4 (0.20) | **3.85** |
| 3 | Russia CRM Stack (Kommo+Wazzup) | 4 (0.80) | 5 (1.25) | 2 (0.20) | 4 (0.80) | 4 (0.60) | 4 (0.20) | 3 (0.15) | **4.00** |
| 4 | Userbot Engine (Pyrofork/Telethon) | 5 (1.00) | 5 (1.25) | 1 (0.10) | 2 (0.40) | 1 (0.15) | 2 (0.10) | 5 (0.25) | **3.25** |
| 5 | Omnichannel SaaS (Respond.io) | 4 (0.80) | 3 (0.75) | 5 (0.50) | 3 (0.60) | 5 (0.75) | 5 (0.25) | 4 (0.20) | **3.85** |
| 6 | AI Sales Agent | 5 (1.00) | 4 (1.00) | 4 (0.40) | 4 (0.80) | 4 (0.60) | 3 (0.15) | 4 (0.20) | **4.15** |
| 7 | Managed Bulk Service | 5 (1.00) | 4 (1.00) | 3 (0.30) | 1 (0.20) | 3 (0.45) | 5 (0.25) | 3 (0.15) | **3.35** |
| 8 | Hybrid Multi-Account Rotation | 5 (1.00) | 5 (1.25) | 2 (0.20) | 3 (0.60) | 2 (0.30) | 1 (0.05) | 5 (0.25) | **3.65** |
| 9 | WhatsApp-Primary Global | 4 (0.80) | 2 (0.50) | 5 (0.50) | 4 (0.80) | 5 (0.75) | 3 (0.15) | 4 (0.20) | **3.70** |
| 10 | Full-Stack Enterprise | 5 (1.00) | 5 (1.25) | 5 (0.50) | 5 (1.00) | 3 (0.45) | 1 (0.05) | 5 (0.25) | **4.50** |

---

### Ranking Summary

| Rank | # | Variant | Score | Type |
|------|---|---------|-------|------|
| 1 | 10 | Full-Stack Enterprise | 4.50 | Full-Stack Orchestrated |
| 2 | 6 | AI Sales Agent | 4.15 | AI-Native Conversational |
| 3 | 3 | Russia CRM Stack | 4.00 | Domain-Specific CRM |
| 4 | 2 | n8n Self-Hosted Hub | 3.85 | Mid-Market Orchestration |
| 4 | 5 | Omnichannel SaaS (Respond.io) | 3.85 | Unified SaaS |
| 6 | 9 | WhatsApp-Primary Global | 3.70 | Channel-Specific |
| 7 | 8 | Hybrid Multi-Account | 3.65 | Aggressive Scale |
| 8 | 7 | Managed Bulk Service | 3.35 | Outsourced Delivery |
| 9 | 4 | Userbot Engine | 3.25 | High-Risk Cold |
| 10 | 1 | Bot-First Minimal | 3.15 | MVP Inbound |

---

## Part 2: Selected TOP 3 Architectures

> Selection principle: different types, graduated risk, implementable in sequence.  
> V10 scores highest but requires $950–2,570/mo + dedicated RevOps engineer — positioned as Phase 3 evolution, not Phase 1.  
> Selected: **V3** (Russia CRM foundation), **V6** (AI conversation layer), **V9** (Global WhatsApp expansion).  
>
> **Ultra-budget alternative ($0–50/mo):** See **07-ultra-budget-variant.md** — replaces Kommo/Wazzup/BotHelp with Chatwoot self-hosted, Meta Cloud API direct, and hand-coded Aiogram drip sequences on Hetzner CX11 (€4.51/mo). Achieves ~80% capability at 6–8× lower cost; requires developer setup time.

---

## Selection #1: Russia CRM-First Stack — Kommo + Wazzup + BotHelp (Variant 3)

**Type:** Domain-Specific CRM Integration  
**Score:** 4.00/5.00 — Highest among no-code accessible variants  
**Market fit:** Primary (Russia) — the standard Russian B2B playbook, battle-tested

### Why Selected

For a B2B marketing analytics company entering the Russian market via Telegram, Variant 3 represents the **fastest path to production-grade outreach with zero infrastructure risk**. Three no-code SaaS products integrate plug-and-play: Kommo (CRM), Wazzup (messenger bridge), and BotHelp (broadcast + drip sequences).

The decisive advantage is Wazzup's ability to connect **personal Telegram accounts** (not just bots) to Kommo. This means sales reps conduct conversations from within the CRM while leads see a human personal account — critical for B2B trust where bots are associated with spam. BotHelp's proven 23% lead-to-customer conversion rate for Russian B2B drip sequences is a strong benchmark.

For an analytics company, Kommo's pipeline analytics provide immediate ROI visibility per campaign, per channel, per rep — without building custom attribution.

### Architecture Summary

```
PROSPECTS (Telegram, WhatsApp)
         │
    ┌────▼────────────────────────────────────┐
    │              KOMMO (amoCRM)              │
    │  Deals Pipeline │ Contact Cards │ Salesbot│
    └──────┬───────────────────────────┬───────┘
           │                           │
    ┌──────▼──────┐             ┌──────▼──────────┐
    │   WAZZUP    │             │    BOTHELP       │
    │  Messenger  │             │                  │
    │  Bridge     │             │  Broadcast to    │
    │  ─────────  │             │  subscriber lists│
    │  Telegram   │             │  Drip sequences  │
    │  (personal  │             │  (nurturing)     │
    │   accounts) │             │  Funnels         │
    │  WhatsApp   │             └──────────────────┘
    └──────┬──────┘
           │ Two-way sync
     ┌─────▼──────┐    ┌───────────────┐
     │  Telegram  │    │  WhatsApp     │
     │  Account   │    │  Business API │
     └────────────┘    └───────────────┘
```

### Implementation Plan

**Phase 1 — CRM Foundation (Days 1–5)**
- Create Kommo account; set up deal pipeline stages:  
  `New → Bot Qualified → Demo Booked → Proposal → Closed Won/Lost`
- Import existing contact base (CSV or API from existing CRM)
- Configure custom fields: Company, Role, Pain Point, Lead Source, Telegram Username

**Phase 2 — Messenger Bridge (Days 6–10)**
- Connect Wazzup to Kommo (OAuth integration, no code)
- Link existing company Telegram account(s) to Wazzup
- Connect WhatsApp Business API via Wazzup's BSP integration
- Test: inbound message → auto-creates Kommo deal → rep sees in pipeline

**Phase 3 — Bot Qualification (Days 11–15)**
- Build Kommo Salesbot qualification flow (no-code visual builder):
  - Q1: "What is your company's main marketing challenge?" (3 options)
  - Q2: "What is your monthly ad budget?" (range options)
  - Q3: "Are you the decision-maker for marketing tools?" (Y/N)
- Configure: score ≥ 2/3 → auto-assign to senior rep; score < 2/3 → nurture queue

**Phase 4 — BotHelp Drip Sequences (Days 16–25)**
- Set up BotHelp connected to Kommo (via Wazzup or direct API)
- Build 5-message drip sequence (Telegram broadcast to opted-in list):
  - Day 0: Welcome + value statement + one insight report (free)
  - Day 3: Case study (client result with metrics)
  - Day 7: Educational content (analytics methodology)
  - Day 14: Soft pitch (demo offer with calendar link)
  - Day 21: Urgency/scarcity variant or breakup message
- Schedule: Mon–Thu, 10:00–13:00 Moscow time (highest open rates)

**Phase 5 — Analytics Setup (Days 26–30)**
- Configure Kommo analytics: conversion rate by source, by rep, by sequence
- Set up BotHelp analytics: open rate, click rate, reply rate, unsubscribe rate
- Create weekly report template: outreach sent → replies → demos booked → pipeline value

### Tooling Stack

| Component | Tool | Cost |
|-----------|------|------|
| CRM | Kommo (amoCRM) — 3 users | $75/mo |
| Messenger bridge | Wazzup | $20–40/mo |
| Broadcast + drip | BotHelp | $30–60/mo |
| **Total** | | **$125–175/mo** |

### Timeline

| Milestone | Deadline |
|-----------|---------|
| Kommo + Wazzup connected | Day 10 |
| First inbound Telegram lead captured in CRM | Day 10 |
| Salesbot qualification live | Day 15 |
| BotHelp sequences active | Day 25 |
| First full drip cycle completed | Day 46 |
| First analytics report generated | Day 30 |

**Total: 30 days to full operational stack.**

### Risks & Mitigations

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| Wazzup personal account Telegram ToS risk | Medium | Medium | Use as inbound-only (no mass unsolicited DMs); Wazzup is widely used in Russia B2B with no known enforcement |
| Kommo Salesbot limited qualification logic | Medium | Low | Pre-qualify via BotHelp funnel before routing to Salesbot for detailed BANT |
| BotHelp subscriber list building takes time | High | Medium | Import existing warm contacts on Day 1; run paid Telegram Ads to grow list in parallel |
| Rep adoption — reps ignoring Kommo | Medium | High | Training session Day 1; enforce "no Kommo deal = no commission" rule |
| Wazzup limits on personal accounts (Telegram rate limits) | Low | Medium | Keep personal account DMs under 50/day; use bot for broadcasts |

---

## Selection #2: AI Sales Agent Architecture (Variant 6)

**Type:** AI-Native Conversational Lead Qualification  
**Score:** 4.15/5.00 — Highest scored variant accessible without enterprise budget  
**Market fit:** Primary (Russia via Telegram) + Secondary (Global via WhatsApp)

### Why Selected

The fundamental problem with Variant 3 alone is **rep capacity**: when BotHelp generates 50+ replies per week, the sales team becomes the bottleneck. Variant 6 solves this by deploying an AI agent (claude-4.5-haiku or gemini-2.5-flash) that handles the entire initial qualification conversation autonomously, 24/7, in both Russian and English.

For a B2B marketing analytics company, this architecture creates a direct alignment between the **product being sold** (AI-powered marketing intelligence) and the **go-to-market motion** (AI-powered sales). Every prospect who interacts with the AI agent is also experiencing a product demonstration of the company's AI capabilities.

The AI handles BANT qualification, objection responses from a knowledge base, and autonomous Cal.com booking — humans only see deals that have passed qualification. This translates directly to lower cost-per-qualified-lead and higher rep productivity.

### Architecture Summary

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
                       │  │  (or gemini-2.5f)│   │───▶│  Kommo CRM  │
                       │  │                  │   │    │  (deal create│
                       │  │  System prompt:  │   │    │   + stage)  │
                       │  │  - Company info  │   │    └─────────────┘
                       │  │  - ICP criteria  │   │
                       │  │  - BANT script   │   │    ┌─────────────┐
                       │  │  - Objections DB │   │───▶│  Rep Alert  │
                       │  │  - Russian + EN  │   │    │  (TG msg)   │
                       │  └──────────────────┘   │    └─────────────┘
                       │  Memory: Redis (2h TTL)  │
                       └────────────────────────┘
                                   │
                         ┌─────────▼──────────┐
                         │  Qualification DB   │
                         │  BANT scores        │
                         │  Conversation logs  │
                         │  Booking status     │
                         └────────────────────┘
```

### Implementation Plan

**Phase 1 — System Prompt Engineering (Weeks 1–2)**
- Write comprehensive system prompt covering:
  - Company description (what the company does, who it serves)
  - ICP definition (company size, marketing budget, role, industry)
  - BANT qualification framework with decision logic
  - 20+ common objection responses (price, timing, competitor comparison)
  - Tone: professional, direct, Russian-capable, never pushy
  - Disclosure: AI identifies itself as AI assistant when directly asked
- Test with 50+ synthetic conversations across ICP and non-ICP scenarios

**Phase 2 — Infrastructure (Weeks 2–3)**
- Deploy Aiogram v3 (Python) on VPS — Telegram webhook mode
- Configure WhatsApp Business Cloud API via Meta Developer portal
- Set up Redis (Upstash, $10/mo) for per-user conversation context (2h TTL)
- Build message router: Telegram events → LLM → response → Telegram

**Phase 3 — Integration Layer (Weeks 3–4)**
- Integrate Cal.com API: available slots query + booking creation
- Configure Kommo API: deal creation on BANT qualification trigger
- Build rep notification: BANT-qualified lead → structured Telegram message to sales channel
  - Format: `[QUALIFIED LEAD] Company: X | Budget: Y | Pain: Z | Cal.com: link`
- Build human handoff: rep types `/takeover` in bot dashboard → AI pauses for that user

**Phase 4 — Knowledge Base (Weeks 4–5)**
- Compile objections database: 30+ objections with responses
- Add company case studies: 5–10 anonymized client results with metrics
- Add pricing tier information and qualification thresholds
- Implement RAG-lite: relevant case study inserted into LLM prompt when pricing/ROI discussed

**Phase 5 — Testing & Calibration (Weeks 5–6)**
- Run with internal team posing as prospects (20+ test conversations)
- Measure: false positive BANT rate (non-ICP getting through), false negative rate (ICP rejected)
- Calibrate BANT thresholds based on test results
- A/B test: two system prompt variants on 100 real leads each

### Tooling Stack

| Component | Tool | Cost |
|-----------|------|------|
| Telegram bot | Aiogram v3 (Python) | Free |
| WhatsApp | Meta Business Cloud API | Free (per-message fees) |
| LLM | claude-4.5-haiku API | $20–80/mo |
| Memory | Redis via Upstash | $10/mo |
| Calendar booking | Cal.com | $12/mo |
| CRM | Kommo (shared with V3) | $0 extra |
| Hosting | VPS 2 CPU / 2 GB RAM | $15–25/mo |
| WhatsApp messages | ~$0.005/message | Variable |
| **Total** | | **$57–127/mo + usage** |

### Timeline

| Milestone | Deadline |
|-----------|---------|
| System prompt v1 tested (synthetic) | Week 2 |
| Telegram bot live with LLM core | Week 3 |
| WhatsApp channel connected | Week 3 |
| CRM + Cal.com integration | Week 4 |
| Knowledge base + RAG implemented | Week 5 |
| A/B test running on real leads | Week 6 |
| Calibration complete, scale up | Week 8 |

**Total: 6 weeks to first live conversations; 8 weeks to calibrated production.**

### Risks & Mitigations

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| LLM hallucination (wrong pricing, false promises) | Medium | High | Strict system prompt: "Never state specific prices, always say 'let me connect you with our team'"; include guardrails for pricing queries |
| Very long conversations hit context window | Low | Low | Redis TTL (2h) + conversation summarization after 10 turns |
| Russian language quality degradation | Low | Low | claude-4.5-haiku and gemini-2.5-flash are both native Russian; test specifically with Russian slang/abbreviations |
| AI compliance disclosure requirement (EU/UK) | Low | Medium | System prompt includes identification clause when directly asked; add footer note to first message |
| Rep ignores qualified leads from bot | Medium | High | Bot formats lead summary as an actionable Telegram message with one-click Cal.com link; track rep response time |

---

## Selection #3: WhatsApp-Primary Global Outreach Stack (Variant 9)

**Type:** Channel-Specific Global Expansion  
**Score:** 3.70/5.00  
**Market fit:** Secondary (Global markets — Middle East, India, Latin America, EU)

### Why Selected

Variants 3 and 6 are both Russia/Telegram-centric. For a marketing analytics company targeting international B2B clients, **WhatsApp is mandatory**: 2.8B users, dominant in every non-Russian market, and the only compliant channel for cold-to-warm global outreach at scale.

The critical differentiator of Variant 9 is the **CTWA (Click-to-WhatsApp) ad integration**: Google Ads and Meta Ads that open directly into a WhatsApp conversation create a compliant cold outreach flow without requiring pre-existing contact lists. The 72-hour free-form conversation window from CTWA eliminates the template approval friction for initial engagement.

WhatsApp Flows (Meta's native structured forms within WhatsApp chat) dramatically improve qualification data quality by replacing open-ended conversation with guided form inputs — ideal for capturing budget, company size, and decision-maker status without relying on AI conversation alone.

The automatic Russia routing (phone prefix detection → redirect to Telegram Bot from V6) ensures the two architectures work as a unified system rather than competing channels.

### Architecture Summary

```
LEAD SOURCES               n8n AUTOMATION HUB            CHANNELS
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

### Implementation Plan

**Phase 1 — WhatsApp Business API Setup (Weeks 1–2)**
- Register Meta Business Account + verify business
- Apply for WhatsApp Business Cloud API (direct, free) or via 360Dialog (€5/mo)
- Create phone number (dedicated line for outreach)
- Submit and approve 3 core message templates:
  - T1: CTWA welcome ("Hi {{name}}, thanks for your interest in [Company]. Here's what we do...")
  - T2: Follow-up 24h (for non-responders)
  - T3: Demo invitation (for qualified prospects)

**Phase 2 — WhatsApp Flows Configuration (Weeks 2–3)**
- Build qualification flow in Meta's WhatsApp Flows builder (no-code):
  - Screen 1: Company information (name, industry, company size — dropdown)
  - Screen 2: Marketing setup (current tools, ad budget range — multiple choice)
  - Screen 3: Goal (what brings you here — radio buttons)
  - Screen 4: Contact info (email, best call time)
- Connect Flow response webhook → n8n → HubSpot deal creation

**Phase 3 — n8n Automation Hub (Weeks 3–5)**
- Deploy n8n (self-hosted, shared VPS or cloud)
- Build lead intake workflow:
  - CTWA webhook → parse lead → Apollo.io enrichment
  - Phone prefix check: +7 → route to Telegram (V6 AI agent); other → WhatsApp
  - ICP score calculation → high score: T1 template + Flow → low score: nurture queue
- Build drip scheduler (3-message sequence after Flow completion):
  - +24h: Educational content (market insight report PDF)
  - +72h: Case study (matching industry/company size from Flow)
  - +7d: Demo offer with calendar link

**Phase 4 — CTWA Campaign Setup (Weeks 4–5)**
- Create Google Ads CTWA campaigns:
  - Campaign type: Performance Max with WhatsApp CTA
  - Asset groups: 3 ICPs (CMO, Head of Marketing, Marketing Analyst)
  - Budget: $500–1,000/mo initial; scale after CPQL validated
- Create Meta Lead Ads with WhatsApp as destination
- Track CPQL (cost-per-qualified-lead) by campaign → optimize weekly

**Phase 5 — Analytics Integration (Weeks 5–6)**
- Configure HubSpot: deal source tracking (CTWA Google / CTWA Meta / Form / LinkedIn)
- Build attribution dashboard in HubSpot: source → conversations → demos → pipeline
- Create weekly WhatsApp outreach report: delivery rate, open rate, Flow completion, demo rate

### Tooling Stack

| Component | Tool | Cost |
|-----------|------|------|
| WhatsApp BSP | 360Dialog | €5/mo + Meta fees |
| Automation | n8n (self-hosted, shared) | $0 (shared with V6) |
| AI chatbot | claude-4.5-haiku (shared with V6) | $0 extra |
| WhatsApp Flows | Meta native (no-code) | Free |
| CRM | HubSpot Starter | $45/mo |
| Lead enrichment | Apollo.io (basic) | $49/mo |
| CTWA Google Ads | Google Ads budget | Variable |
| CTWA Meta Ads | Meta Ads budget | Variable |
| **Total platform** | | **$99–115/mo + ad budget** |

### Timeline

| Milestone | Deadline |
|-----------|---------|
| WhatsApp Business API verified + active | Week 2 |
| 3 message templates approved | Week 2 |
| WhatsApp Flows qualification live | Week 3 |
| n8n automation + Russia routing live | Week 5 |
| First CTWA ads running | Week 5 |
| Full analytics dashboard | Week 6 |
| First international demo booked via WhatsApp | Week 6–8 |

**Total: 6 weeks to first international CTWA outreach.**

### Risks & Mitigations

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| WhatsApp template rejection (24–48h per template) | Medium | Medium | Submit templates on Day 1; have 2 fallback variants; avoid promotional language in T1 |
| Meta Business verification delays (1–5 days) | Medium | Low | Start business verification on Day 1; have 360Dialog as BSP fallback |
| CTWA cost-per-click expensive vs. form leads | Medium | High | Start with $500/mo test; measure CPQL vs. Telegram CPQL; optimize or kill within 30 days |
| WhatsApp per-message pricing at scale | Medium | Medium | Use 360Dialog (€5/mo + Meta's per-message fees since July 2025); minimize unnecessary messages within each conversation window |
| Low CTWA conversion rate in B2B markets | Medium | Medium | Test both Google CTWA and Meta CTWA; B2B analytics resonates better with Google Search CTWA |

---

## Part 3: Implementation Roadmap — All 3 Variants

### Phased Execution

```
MONTH 1: Russia Foundation
  └── V3: Russia CRM Stack (Kommo + Wazzup + BotHelp)
      - Days 1–10:  Kommo + Wazzup connected
      - Days 11–15: Salesbot qualification live
      - Days 16–30: BotHelp drip sequences active
      - Days 30+:   Analytics reporting established

MONTH 2: AI Conversation Layer (parallel after V3 stable)
  └── V6: AI Sales Agent (Telegram + WhatsApp)
      - Weeks 1–2: System prompt engineering
      - Weeks 2–4: Infrastructure + integrations
      - Weeks 5–6: Knowledge base + calibration
      - Weeks 6–8: A/B test + production scale

MONTH 3: Global Expansion (parallel after V6 operational)
  └── V9: WhatsApp-Primary Global Stack
      - Weeks 1–2:  WhatsApp API + templates approved
      - Weeks 2–3:  WhatsApp Flows live
      - Weeks 3–5:  n8n hub + Russia routing (connects V6)
      - Weeks 5–6:  CTWA campaigns live
```

### System Integration Map

```
V3 (Kommo CRM)          V6 (AI Agent)         V9 (WhatsApp Global)
      │                       │                        │
      │◀──── Kommo deals ─────│                        │
      │      (BANT qualified) │                        │
      │                       │◀────── Russia ─────────│
      │                       │        routing         │
      │                       │        (+7 prefix)     │
      │◀──────────────────────┤                        │
      │    HubSpot sync       │──── HubSpot ──────────▶│
      │    (global leads)     │    (shared CRM)        │
```

### Combined Resource Requirements

| Resource | Requirement |
|----------|------------|
| Python developer | 0.5 FTE for V6 AI agent build (Month 2), then 0.1 FTE maintenance |
| n8n operator / automation | 0.25 FTE for V9 n8n hub setup (Month 3) |
| Sales/marketing ops | 0.5 FTE for Kommo pipeline management, BotHelp content, WhatsApp templates |
| **Total monthly platform cost** | **$281–417/mo** (all 3 combined, excl. ad budgets) |

### Combined Platform Cost Breakdown

| Architecture | Monthly Cost |
|-------------|-------------|
| V3: Russia CRM Stack | $125–175 |
| V6: AI Sales Agent | $57–127 |
| V9: WhatsApp Global | $99–115 |
| **Total** | **$281–417/mo** |

*Excludes CTWA ad budget (V9) and CRM overlap (Kommo shared between V3 and V6).*

---

## Summary Decision Table

| Criterion | V3: Russia CRM Stack | V6: AI Sales Agent | V9: WhatsApp Global |
|-----------|---------------------|-------------------|---------------------|
| **Type** | Domain CRM Integration | AI-Native Conversational | Channel-Specific Global |
| **Primary Role** | Russian B2B pipeline foundation | 24/7 qualification engine | International market entry |
| **Automation Level** | L3–4 (CRM-driven sequences) | L5 (AI autonomous conversation) | L4 (n8n + WhatsApp Flows) |
| **Unique Differentiator** | Personal Telegram accounts in CRM via Wazzup | AI qualifies + books demos autonomously | CTWA enables compliant cold outreach globally |
| **Ban Risk** | Very Low (official APIs + inbound) | Low (official Bot API + WA API) | Very Low (official APIs only) |
| **Implementation Time** | 30 days | 6–8 weeks | 6 weeks |
| **Monthly Platform Cost** | $125–175 | $57–127 | $99–115 |
| **Team Requirement** | Sales ops (no code required) | Python developer (Month 2 only) | n8n operator + marketing |
| **Strategic Value** | Russia market conversion engine | Product demo of AI capability | Global reach without cold email |
| **Phase** | Phase 1 (start here) | Phase 2 (Month 2, parallel) | Phase 3 (Month 3, parallel) |
