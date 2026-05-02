---
title: "Comparison & Selection: Top 3 Targeted Advertising Architectures"
date: 2026-04-16
scope: B2B marketing analytics company — fully automated targeted advertising
channel: 04 — Targeted Ads
based_on:
  - 01-tools-and-platforms.md
  - 02-libraries-and-code-tools.md
  - 03-automation-templates.md
  - 04-guides-and-methodologies.md
  - 05-architecture-variants.md
---

# Comparison & Selection: Top 3 Targeted Advertising Architectures

**Context:** B2B marketing analytics company selling analytics, tactical/strategic marketing services and reports.  
Primary market: Russia (VK Ads, Yandex Direct, Telegram Ads).  
Secondary market: Global (Meta Ads, Google Ads, LinkedIn Ads).  
**Goal:** Select the top 3 architecture variants for phased implementation.

---

## Part 1: Comparison Matrix — All 10 Variants

### Scoring Methodology

Each variant is scored on 7 criteria weighted for a B2B marketing analytics company:

| Criterion | Weight | Rationale |
|-----------|--------|-----------|
| **Automation Level** (1–5) | 20% | Core requirement: minimize manual ops |
| **Russia Market Coverage** (1–5) | 20% | Primary market — VK, Yandex, Telegram |
| **Global Market Coverage** (1–5) | 10% | Secondary market — Meta, Google, LinkedIn |
| **Analytics Depth / Attribution** (1–5) | 20% | Critical for analytics company positioning |
| **Cost Efficiency** (1–5, inverse of cost) | 15% | Startup/scale-up budget reality |
| **Implementation Speed** (1–5) | 10% | Time-to-market value |
| **Scalability** (1–5) | 5% | Long-term growth potential |

**Score = Σ (criterion score × weight)**

---

### Scoring Table

| # | Variant | Auto Level (×0.20) | Russia (×0.20) | Global (×0.10) | Analytics (×0.20) | Cost Eff. (×0.15) | Speed (×0.10) | Scale (×0.05) | **Weighted Total** |
|---|---------|-------------------|----------------|----------------|-------------------|-------------------|---------------|---------------|--------------------|
| 1 | VK-Only Starter | 3 (0.60) | 4 (0.80) | 1 (0.10) | 2 (0.40) | 5 (0.75) | 5 (0.50) | 2 (0.10) | **3.25** |
| 2 | Yandex-Only Smart | 4 (0.80) | 3 (0.60) | 1 (0.10) | 3 (0.60) | 5 (0.75) | 4 (0.40) | 2 (0.10) | **3.35** |
| 3 | Russian Hybrid (n8n) | 3 (0.60) | 5 (1.00) | 1 (0.10) | 3 (0.60) | 5 (0.75) | 3 (0.30) | 3 (0.15) | **3.50** |
| 4 | Meta Single-Platform | 4 (0.80) | 1 (0.20) | 4 (0.40) | 3 (0.60) | 4 (0.60) | 4 (0.40) | 3 (0.15) | **3.15** |
| 5 | Meta + Google (n8n) | 4 (0.80) | 1 (0.20) | 5 (0.50) | 4 (0.80) | 4 (0.60) | 3 (0.30) | 4 (0.20) | **3.40** |
| 6 | AI Creative Factory | 4 (0.80) | 4 (0.80) | 4 (0.40) | 3 (0.60) | 3 (0.45) | 2 (0.20) | 5 (0.25) | **3.50** |
| 7 | Full Russian Stack | 4 (0.80) | 5 (1.00) | 1 (0.10) | 5 (1.00) | 3 (0.45) | 2 (0.20) | 4 (0.20) | **3.75** |
| 8 | Global Cross-Platform | 4 (0.80) | 1 (0.20) | 5 (0.50) | 4 (0.80) | 1 (0.15) | 2 (0.20) | 5 (0.25) | **2.90** |
| 9 | ABM Intelligence Engine | 5 (1.00) | 1 (0.20) | 5 (0.50) | 5 (1.00) | 1 (0.15) | 1 (0.10) | 5 (0.25) | **3.20** |
| 10 | Fully Autonomous AI System | 5 (1.00) | 5 (1.00) | 5 (0.50) | 5 (1.00) | 1 (0.15) | 1 (0.10) | 5 (0.25) | **4.00** |

---

### Ranking Summary

| Rank | # | Variant | Score | Type |
|------|---|---------|-------|------|
| 1 | 10 | Fully Autonomous AI System | 4.00 | Full-Stack Custom AI |
| 2 | 7 | Full Russian Stack | 3.75 | Domain-Specific Integrated |
| 3 | 3 | Russian Hybrid (n8n) | 3.50 | Mid-Market Orchestration |
| 3 | 6 | AI Creative Factory | 3.50 | AI-Native Specialty |
| 5 | 5 | Meta + Google (n8n) | 3.40 | Cross-Platform Western |
| 6 | 2 | Yandex-Only Smart | 3.35 | Single-Platform Native |
| 7 | 1 | VK-Only Starter | 3.25 | Single-Platform Native |
| 8 | 9 | ABM Intelligence Engine | 3.20 | Enterprise ABM |
| 9 | 4 | Meta Single-Platform | 3.15 | Single-Platform Western |
| 10 | 8 | Global Cross-Platform | 2.90 | Enterprise SaaS |

---

## Part 2: Selected TOP 3 Architectures

> Selection principle: different types, complementary coverage, implementable in sequence.  
> Selected: **V7** (Russia foundation), **V5** (global expansion), **V6** (creative scale).  
> V10 scores highest but requires $50K+ development and ML engineer — excluded as Phase 1.

---

## Selection #1: Full Russian Stack (Variant 7)

**Type:** Domain-Specific Integrated Stack  
**Score:** 3.75/5.00 — Highest among immediately-implementable variants  
**Market fit:** Primary (Russia) — strongest possible coverage

### Why Selected

For a B2B marketing analytics company, the Russian market is the primary revenue source. Variant 7 is the **only variant delivering true end-to-end attribution** on Russian platforms — from click to closed deal — via Roistat. Competitors using Variant 1 or 2 are optimizing for MQLs; Variant 7 optimizes for pipeline ROMI. This attribution depth is also directly productizable: the company can sell this analytics capability to clients.

The Python FastAPI backend provides unlimited automation flexibility that no-code tools cannot match, and the call tracking component (Calltouch/CoMagic) fills the critical B2B gap where phone-based deals often lose attribution entirely.

### Architecture Summary

```
CRM (amoCRM) + Roistat + Calltouch + Yandex.Metrika
        │
        ▼
Python FastAPI Backend (Celery scheduled tasks)
  /api/sync-audiences     → CRM → VK + Yandex Audiences (daily)
  /api/budget-rebalance   → ROMI engine → budget shifts (every 4h)
  /api/report             → consolidated report → Telegram (daily)
  /api/creative-pause     → CTR/CPL threshold monitor (hourly)
        │
   ┌────┴──────────────┐
   ▼                   ▼                    ▼
Yandex.Direct EPK   VK Ads Smart       Telegram Ads
(autostrategy)      (retargeting)      (eLama API)
        │                   └────────────────┘
        └──────────────────────────┘
                    │
              Roistat Dashboard
       (ROMI per channel, smart bidder)
```

### Implementation Plan

**Phase 1 — Foundation (Weeks 1–3)**
- Set up Roistat with amoCRM integration and UTM-tagging protocol across all campaigns
- Configure Calltouch/CoMagic call tracking with Yandex.Metrika goals
- Deploy amoCRM webhooks → n8n or FastAPI receiver for event capture

**Phase 2 — Python Backend (Weeks 4–7)**
- Build FastAPI service with Celery: audience sync endpoint, ROMI budget engine
- Integrate vk_api v11.10.0 (apply for VK Ads API access: ads_api@vk.team, 1–5 days)
- Integrate tapi-yandex-direct for Yandex API v5
- Integrate eLama API for Telegram Ads placement

**Phase 3 — Attribution & Optimization (Weeks 8–10)**
- Activate Roistat Smart Bidder for Yandex.Direct ROMI-based bid management
- Configure offline conversion uploads from CRM to Yandex API (train autostrategy)
- Build Telegram Bot for daily ROMI report delivery to team

**Phase 4 — Validation (Weeks 11–12)**
- Run parallel: Roistat attribution vs. platform-native attribution (measure delta)
- Validate ROMI-based budget rebalancing rules
- Document attribution methodology as a client-facing asset

### Tooling Stack

| Component | Tool | Cost |
|-----------|------|------|
| Backend | Python 3.12 + FastAPI + Celery | Free |
| Yandex API | tapi-yandex-direct / REST v5 | Free |
| VK Ads API | vk_api v11.10.0 + myTarget REST | Free |
| Telegram Ads | eLama API | 15% commission |
| Attribution | Roistat | от 3,990 ₽/mo |
| CRM | amoCRM | от 999 ₽/mo |
| Call Tracking | Calltouch | от 4,500 ₽/mo |
| Hosting | VPS 2–4 CPU, Selectel/Hetzner | 1,500–3,000 ₽/mo |
| **Total platform** | | **~12,000–20,000 ₽/mo** |

### Timeline

| Milestone | Deadline |
|-----------|---------|
| Roistat + CRM connected | Week 3 |
| FastAPI backend live | Week 7 |
| All 3 platforms integrated | Week 8 |
| ROMI dashboard operational | Week 10 |
| Full automation validated | Week 12 |

**Total: 12 weeks to full operation.**

### Risks & Mitigations

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| VK Ads API access delay (1–5 days) | Medium | Low | Apply on Day 1; use CSV manual upload as fallback |
| Roistat attribution gaps (non-UTM traffic) | Medium | High | Enforce UTM-tagging on 100% of campaigns before launch |
| Yandex autostrategy training period (4–6 weeks instability) | High | Medium | Budget stable campaigns separately during training |
| FastAPI single point of failure | Low | High | Deploy on 2 replicas; Celery with Redis as queue |
| amoCRM API rate limits during sync | Low | Medium | Implement exponential backoff + queue all operations |

---

## Selection #2: Meta + Google Dual System (Variant 5)

**Type:** Cross-Platform Western-Market Orchestration  
**Score:** 3.40/5.00  
**Market fit:** Secondary (Global) — best global coverage at accessible cost

### Why Selected

While Variant 7 dominates the Russian market, a B2B marketing analytics company needs a **global proof point** — both for selling to international clients and for demonstrating cross-platform attribution capability. Variant 5 is the most cost-effective path to covering both Google (search intent capture) and Meta (social discovery), the two largest global advertising ecosystems.

The key differentiator from Variant 4 (Meta-only) is the **n8n-powered cross-platform ROAS comparison and budget rebalancing**. Instead of managing each platform separately, the n8n layer creates a unified intelligence layer that autonomously shifts budget toward the higher-performing channel every 6 hours. This is directly analogous to what the company would sell as an analytics service — making it a live product demo.

GA4 data-driven attribution provides cross-platform attribution without paying $6,000+/month for enterprise solutions like Skai or Smartly.io (Marin Software closed April 2025).

### Architecture Summary

```
HubSpot CRM → GCLID → Google Enhanced Conversions
HubSpot CRM → CAPI  → Meta Conversions API
           │
           ▼
   Google Ads (PMax + Search)     Meta Ads (Advantage+)
   Smart Bidding: Target CPA      ROAS optimization (CAPI)
   google-ads-python v30.0.0      facebook-python-sdk v22.0
           │                              │
           └─────────────┬───────────────┘
                         ▼
              n8n Orchestrator (daily 09:00 + every 6h)
              ┌─────────────────────────────────────┐
              │  Collect metrics → Google Sheets      │
              │  Cross-platform ROAS compare          │
              │  IF Google ROAS > 4.0 & Meta < 1.5:  │
              │    → shift 20% budget Google → Meta   │
              │  Weekly: HubSpot SQL → Customer Match │
              │  Daily: Looker Studio report          │
              └─────────────────────────────────────┘
                         │
              Looker Studio (unified dashboard)
              GA4 data-driven attribution
```

### Implementation Plan

**Phase 1 — Tracking Infrastructure (Weeks 1–2)**
- Implement Meta Pixel + CAPI (server-side) via HubSpot integration
- Configure GCLID tracking in HubSpot → Google Enhanced Conversions
- Set up GA4 data-driven attribution (requires 30 days data accumulation)

**Phase 2 — Campaign Architecture (Weeks 3–4)**
- Launch Google: Performance Max (broad) + Search (brand + competitor keywords)
- Launch Meta: Advantage+ Leads campaign with minimum 15 creatives uploaded
- Configure Smart Bidding: start with Maximize Conversions → migrate to Target CPA after 30 conversions

**Phase 3 — n8n Automation Layer (Weeks 5–7)**
- Deploy n8n (self-hosted VPS or cloud)
- Build: daily metrics collector (Google + Meta APIs → Google Sheets)
- Build: cross-platform ROAS comparison + budget shift rules
- Build: weekly HubSpot → Customer Match sync for both platforms
- Build: Looker Studio data connector → automated daily report

**Phase 4 — Optimization Loop (Weeks 8–10)**
- Activate offline conversion upload: HubSpot SQL deals → both platforms
- Configure AI analysis node in n8n (GPT-4.1-mini or gemini-2.5-flash) for weekly insight summary
- A/B test creative variants: minimum 3 hypothesis per 2-week cycle

### Tooling Stack

| Component | Tool | Cost |
|-----------|------|------|
| Orchestration | n8n (self-hosted VPS $20/mo) | $20–50/mo |
| Google Ads SDK | google-ads-python v30.0.0 | Free |
| Meta Ads SDK | facebook-python-business-sdk v22.0 | Free |
| CRM | HubSpot (Starter → Pro) | $50–800/mo |
| Attribution | GA4 data-driven (free) | $0 |
| Dashboards | Looker Studio (free) | $0 |
| AI analysis | gemini-2.5-flash API | $10–30/mo |
| **Total platform** | | **$80–880/mo** |

### Timeline

| Milestone | Deadline |
|-----------|---------|
| CAPI + GCLID tracking live | Week 2 |
| First campaigns launched | Week 4 |
| n8n automation operational | Week 7 |
| Offline conversions feeding algorithms | Week 8 |
| Unified Looker Studio dashboard | Week 9 |
| Cross-platform attribution validated | Week 10 |

**Total: 10 weeks to full operation.**

### Risks & Mitigations

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| CAPI technical setup complexity | Medium | High | Use HubSpot's native CAPI integration (no server code required) |
| Meta Advantage+ needs 15+ creatives | High | Medium | Prepare creative bank before launch; use AI-generated variants (Canva AI / gpt-image-1.5) |
| Google PMax black-box optimization | Medium | Medium | Use asset group segmentation by ICP; add brand exclusions |
| n8n cross-platform budget rules too aggressive | Medium | Medium | Cap at ±20% per 6h cycle; require human confirmation >30% shift |
| GA4 attribution requires 30+ days data | High | Low | Run parallel with last-click attribution during accumulation phase |

---

## Selection #3: AI Creative Factory (Variant 6)

**Type:** AI-Native Specialty — Creative Automation  
**Score:** 3.50/5.00 (tied with V3, selected for higher strategic leverage)  
**Market fit:** Multi-platform — solves the universal bottleneck across both Russia and Global

### Why Selected

The core limitation of both V7 and V5 is creative production speed. B2B analytics companies typically have 1–2 marketers who cannot maintain the 15–50 active creative variants required by Meta Advantage+, while Yandex/VK also benefit from fresh creative rotation. The AI Creative Factory addresses this **systemically**, not as a workaround.

The competitive intelligence component (Apify → Facebook Ad Library scraper → GPT analysis) is uniquely valuable: it feeds insights directly back into the creative brief, closing the loop between competitive awareness and creative output. For a marketing analytics company, this capability is also a product asset — a live demonstration of AI-powered competitive intelligence.

Critically, V6 is **platform-agnostic**: it produces and deploys creatives to Meta, Google RSA, LinkedIn, VK, and Yandex simultaneously from a single brief. This makes it the cross-cutting infrastructure layer that amplifies both V7 and V5.

### Architecture Summary

```
Campaign Brief (ICP + offer + KPI + platform)
         │
         ▼
Weekly: Apify → Facebook Ad Library → GPT analysis
        → "Top hooks, CTAs, winning formats" report
         │
         ▼
O3 Creative Director Agent
  → 3–5 creative directions
  │
  ├── Copy Agent (GPT-4.1-mini)       → Headlines + body copy
  ├── Visual Director (gpt-image-1.5)  → Image prompts
  ├── Image Generator (Imagen 4)       → 1792×1024 images
  └── Video Brief (HeyGen, optional)   → Avatar video scripts
         │
         ▼
n8n Multi-Platform Deploy
  Meta: 1080×1080, 1200×628, 9:16    → Meta Ads API
  Google: RSA headlines/descriptions  → Google Ads API
  VK: 1080×607 + RU text (GPT)       → VK Ads API
  LinkedIn: 1200×627                  → LinkedIn API
         │
         ▼
A/B Test Monitor (7-day cycle, n8n)
  Winner (best CTR/CPA): scale +50% budget
  Loser (below threshold): pause
  → Creative Library (Google Sheets + Drive)
```

### Implementation Plan

**Phase 1 — Competitive Intelligence Module (Weeks 1–2)**
- Configure Apify actor for Facebook Ad Library scraping (competitor brand keywords)
- Build GPT-4.1-mini analysis prompt: extract top hooks, CTAs, emotional angles
- Create weekly digest format → Telegram delivery to team

**Phase 2 — AI Creative Engine (Weeks 3–5)**
- Build n8n multi-agent workflow: Creative Director → specialized agents
- Configure gpt-image-1.5 + Imagen 4 prompts for B2B visual identity
- Create brief template: ICP description + offer + KPI + platform list
- Build approval gate: creatives staged in Google Drive → human review (1h SLA)

**Phase 3 — Multi-Platform Deploy (Weeks 6–8)**
- Integrate all 4 platform APIs (Meta, Google, VK, LinkedIn) in n8n
- Build format converter: resize images + adapt copy length per platform spec
- Connect to VK API (vk_api v11.10.0) for Cyrillic creative deployment
- Test end-to-end: brief → approved creative → live ad in under 24h

**Phase 4 — A/B Testing Loop (Weeks 9–10)**
- Build 7-day performance monitor: pull CTR, CPA, ROAS from all platforms
- Build winner detection logic → automated budget scaling via API
- Populate Creative Library: categorize winners by hook type, audience, platform
- Use Creative Library as input for next brief cycle

### Tooling Stack

| Component | Tool | Cost |
|-----------|------|------|
| Orchestration | n8n (existing VPS from V5/V7) | $0 (shared) |
| Creative Director | OpenAI O3 (brief → direction) | ~$20–50/mo (low volume) |
| Copywriting | GPT-4.1-mini | $10–30/mo |
| Image generation | gpt-image-1.5 + Imagen 4 (Google) | $30–80/mo |
| Video (optional) | HeyGen API | $149/mo |
| Competitive intel | Apify (Ad Library actor) | $49/mo |
| Deploy: Meta | facebook-python-business-sdk v22.0 | Free |
| Deploy: Google | google-ads-python v30.0.0 | Free |
| Deploy: VK | vk_api v11.10.0 | Free |
| Deploy: LinkedIn | linkedin-api-python-client | Free |
| Creative Library | Google Sheets + Drive | Free |
| **Total platform** | | **$258–358/mo (ex. video)** |

### Timeline

| Milestone | Deadline |
|-----------|---------|
| Competitive intel module live | Week 2 |
| AI creative engine producing drafts | Week 5 |
| Multi-platform deploy operational | Week 8 |
| First A/B test cycle complete | Week 10 |
| Creative Library seeded (20+ winners) | Week 14 |

**Total: 10 weeks to operational; 14 weeks to library-driven optimization.**

### Risks & Mitigations

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| AI images look "too polished" for B2B trust | High | Medium | Mix AI visuals with real screenshots, data charts, team photos; use AI for variations only |
| GPT copy misses brand voice | Medium | Medium | Build brand voice guide as system prompt; human approval gate before deploy |
| gpt-image-1.5 limits on product screenshots + real data | High | Low | Use AI for abstract/conceptual images; use real product screenshots for proof-based creatives |
| Facebook Ad Library scraping breaks (API changes) | Medium | Low | Apify maintains the actor; fallback to manual competitive review weekly |
| O3 API cost spike with high brief volume | Low | Medium | Rate-limit briefs to 3/week maximum; use GPT-4.1-mini for routine variation tasks |

---

## Part 3: Implementation Roadmap — All 3 Variants

### Phased Execution

```
MONTH 1–3: Foundation Layer
  └── V7: Full Russian Stack
      - Week 1–3: Roistat + CRM + Call Tracking
      - Week 4–7: Python FastAPI Backend
      - Week 8–12: Attribution + ROMI optimization

MONTH 2–4: Global Expansion Layer (parallel with V7 Phase 2+)
  └── V5: Meta + Google n8n Dual System
      - Week 1–2: CAPI + GCLID tracking
      - Week 3–4: Campaign launch
      - Week 5–10: n8n automation + Looker Studio

MONTH 3–5: Creative Scale Layer (parallel with V7 Phase 3 + V5 Phase 3)
  └── V6: AI Creative Factory
      - Week 1–2: Competitive intel module
      - Week 3–8: Creative engine + deploy
      - Week 9–14: A/B loop + Creative Library
```

### Combined Resource Requirements

| Resource | Requirement |
|----------|------------|
| Python developer | 1 FTE for V7 backend (Months 1–3), then 0.25 FTE maintenance |
| n8n operator / automation specialist | 0.5 FTE across V5 + V6 (Months 2–5) |
| Marketing strategist | 0.5 FTE for creatives, briefs, approval gate |
| Total combined monthly cost (platforms) | ~$600–1,500/mo (excl. ad budgets) |

### Recommended Ad Budget Allocation

| Platform | Minimum viable | Recommended |
|---------|----------------|-------------|
| Yandex.Direct (V7) | 30,000 ₽/mo | 100,000–300,000 ₽/mo |
| VK Ads (V7) | 30,000 ₽/mo | 50,000–150,000 ₽/mo |
| Telegram Ads (V7) | Optional | 30,000–100,000 ₽/mo |
| Google Ads (V5) | $1,000/mo | $5,000–15,000/mo |
| Meta Ads (V5) | $1,000/mo | $3,000–10,000/mo |

---

## Summary Decision Table

| Criterion | V7: Full Russian Stack | V5: Meta + Google n8n | V6: AI Creative Factory |
|-----------|----------------------|----------------------|------------------------|
| **Type** | Domain Integrated | Cross-Platform Western | AI-Native Specialty |
| **Primary Role** | Russian market foundation | Global market coverage | Creative production engine |
| **Automation Level** | L3–4 (Rules + AI bidding) | L3–4 (Rules + platform AI) | L4 (AI generation + auto deploy) |
| **Unique Differentiator** | True ROMI attribution (Roistat) | Cross-platform budget arbitrage | Competitive intel → creative loop |
| **Implementation Time** | 12 weeks | 10 weeks | 10 weeks (parallel) |
| **Monthly Platform Cost** | ~$150–250 | $80–880 | $258–358 |
| **Team Requirement** | Python developer | n8n operator | n8n operator + marketer |
| **Strategic Value** | Product demonstration (attribution analytics) | Revenue diversification | Product demonstration (AI marketing) |
| **Phase** | Phase 1 (start here) | Phase 2 (parallel from Month 2) | Phase 3 (parallel from Month 3) |
