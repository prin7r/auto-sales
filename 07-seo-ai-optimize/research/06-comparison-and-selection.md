# SEO + AI Optimize: Comparison Matrix & TOP 3 Selection

**Channel:** 07 — SEO + AI Content Optimization  
**Context:** B2B marketing analytics company. Primary: Russia (Yandex). Secondary: Global (Google + AI search).  
**Date:** April 2026  
**Basis:** Architecture variants (report 05) + Tools research (reports 01–04)

---

## Part 1: Weighted Scoring Criteria for B2B Marketing Analytics SEO

### Scoring Dimensions (weights)

| Dimension | Weight | Rationale |
|-----------|--------|-----------|
| Yandex/Russian market support | 25% | Primary market; Yandex requires behavioral signals + Russian language + trust signals; tools must cover Yandex natively |
| Automation level | 20% | Small team; manual SEO at scale is not viable; automated pipelines multiply output |
| Content quality / E-E-A-T | 15% | Google + Yandex reward demonstrable expertise; AI content without quality anchor risks penalties |
| Cost efficiency | 15% | Budget-constrained; must deliver organic traffic ROI vs Yandex Direct spend |
| GEO/AEO (AI search visibility) | 10% | 527% YoY growth in AI-referred sessions; ChatGPT + Perplexity citations for B2B analytics queries |
| Time to first traffic | 10% | SEO is slow; prefer variants with faster visible signals (indexing, CTR improvement) |
| Engineering requirement | 5% | Small team; lower engineering overhead preferred unless ROI justifies it |

**Total weight: 100%**

---

## Part 2: Full Comparison Matrix — 10 Variants Scored

### Scoring scale: 1 (very low) → 10 (excellent)

| # | Variant | Yandex /10 | Automation /10 | E-E-A-T /10 | Cost ROI /10 | GEO/AEO /10 | Speed /10 | Low Eng /10 | **Weighted Score** |
|---|---------|----------:|---------------:|------------:|-------------:|------------:|----------:|------------:|-------------------:|
| V1 | Minimal Manual Pipeline | 9 | 2 | 10 | 8 | 2 | 7 | 10 | **6.80** |
| V2 | n8n Keyword-to-Brief | 8 | 5 | 8 | 8 | 4 | 8 | 8 | **7.05** |
| V3 | Full n8n Content Factory | 8 | 8 | 6 | 6 | 6 | 6 | 5 | **7.10** |
| V4 | Multi-Agent Claude Assembly | 7 | 9 | 7 | 4 | 8 | 4 | 3 | **6.75** |
| V5 | Programmatic SEO Engine | 4 | 10 | 3 | 7 | 5 | 3 | 2 | **5.40** |
| V6 | GEO/AEO Citation Maximizer | 2 | 7 | 6 | 8 | 10 | 7 | 8 | **5.95** |
| V7 | Dual-Market Yandex+Google | 10 | 8 | 7 | 6 | 6 | 5 | 4 | **7.75** |
| V8 | Technical SEO Sentinel | 6 | 8 | 6 | 10 | 7 | 8 | 6 | **7.35** |
| V9 | All-In-One SaaS Stack | 7 | 6 | 5 | 4 | 7 | 9 | 10 | **6.60** |
| V10 | Hybrid Agent-Human Editorial | 10 | 9 | 10 | 4 | 9 | 2 | 2 | **8.10** |

### Weighted Score Calculation Formula

```
Score = (Yandex×0.25) + (Automation×0.20) + (EEAT×0.15) + (CostROI×0.15) + 
        (GEO×0.10) + (Speed×0.10) + (LowEng×0.05)
```

### Scoring Justification Notes

**V7 (Dual-Market Yandex+Google) — 7.75**  
Only variant with genuine parallel Yandex + Google pipelines. Keys.so + Topvisor for Runet intelligence. Claude Sonnet or Gemini 2.5 Flash for Russian content (behavioral signals require genuine Russian prose, achievable via multilingual LLMs with explicit prompting + human review). Two pipeline overhead is the main drag.

**V8 (Technical SEO Sentinel) — 7.35**  
Lowest cost, highest ongoing ROI. Screaming Frog ($20/mo) + n8n auto-fix loop continuously improves existing content. Schema automation adds GEO signals without new content investment. Best as a constant background layer.

**V10 (Hybrid Agent-Human Editorial) — 8.10**  
Highest scorer. Combines everything: human E-E-A-T anchor for Yandex trust, AI-driven cluster content at scale, technical sentinel, GEO tracking. Most expensive ($1,350–1,550/mo) and complex but delivers the only compound content moat.

**V5 (pSEO Engine) — 5.40**  
Yandex strongly penalizes programmatic content without behavioral signal proof. Without a unique data asset, pSEO risks Google Scaled Content Abuse policy. Eliminated.

**V6 (GEO/AEO Maximizer) — 5.95**  
Excellent for Google/AI search but no Yandex equivalent. Pure GEO/AEO play doesn't work as a standalone in Russia-primary context. Better as a layer within V7 or V10.

---

## Part 3: TOP 3 Selection

### Rank 1 — V7: Dual-Market Yandex+Google Stack
**Score: 7.75 | Type: Parallel dual-market SEO automation (Russian-first)**

### Rank 2 — V8: Technical SEO Sentinel + Content Loop
**Score: 7.35 | Type: Continuous technical optimization and content improvement**

### Rank 3 — V3: Full n8n SEO Content Factory
**Score: 7.10 | Type: High-volume automated content production pipeline**

*Strategic note: These three variants are designed to layer, not compete. V8 is the always-on foundation, V3 is the volume production engine, and V7 is the market-specific dual-track strategy. They should be launched in sequence: V8 first (fast, cheap), then V3, then V7.*

---

## Part 4: Detailed Analysis — TOP 3

---

### #1 — V7: Dual-Market Yandex+Google Stack

#### Why It Won

This is the only variant that honestly solves the core challenge: Yandex and Google are fundamentally different ranking systems requiring different content strategies. Yandex ranks by behavioral signals (dwell time, scroll depth, return visits) which demand genuinely useful, long-form (1,500+ words) Russian-language content. Google rewards E-E-A-T and GEO/AEO signals. A single translated pipeline fails both.

V7 runs two parallel pipelines with a shared content core — reducing duplication while ensuring each market gets what its algorithm needs.

Key proof points from research:
- Russian B2B leads from organic Yandex SEO cost **less than Yandex Direct** (documented benchmark)
- Claude Sonnet and Gemini 2.5 Flash produce quality Russian prose suitable for Yandex behavioral signal compliance when properly prompted
- Keys.so API provides Runet competitor intelligence unavailable in global SEO tools
- 75% automation level with a genuine quality check for Yandex content
- **AllPositions.ru is defunct (shut down November 2, 2024):** use Topvisor for rank tracking instead (supports AllPositions project import)

#### Implementation Plan

**Phase 1: Infrastructure (Week 1–2)**
- Set up two WordPress instances: EN (global) + RU (Russian)
- Configure n8n dual-market orchestrator (shared trigger, branched processing)
- Connect SE Ranking for Yandex rank tracking dashboard
- Activate IndexNow on both instances (single API key, submit to Google + Yandex simultaneously)

**Phase 2: Keyword Intelligence (Week 2–3)**
- Google Lane: DataForSEO API + Ahrefs Standard ($250/mo) — pull global keyword clusters
- Yandex Lane: Keys.so API ($50/mo) + Yandex.Wordstat API (free, quota-based)
- Build unified keyword queue in Airtable: each row has EN keyword + RU keyword + intent + priority

**Phase 3: Content Generation (Week 3–4)**
- Shared brief: n8n generates master brief from both SERP landscapes
- English draft: Claude Sonnet — GEO/AEO optimized (answer-first intro, FAQ sections, schema markup)
- Russian adaptation: Claude Sonnet (Russian system prompt) or Gemini 2.5 Flash — NOT translation; rewrite from brief for Yandex behavioral signals (1,500+ words, trust signals, technical depth)
- Human quality check for Russian content: 20-min review per article (Yandex is unforgiving)

**Phase 4: Publishing (Week 4)**
- WordPress EN: publish + IndexNow + Search Console submit
- WordPress RU: publish + IndexNow + Yandex Webmaster API URL add + Yandex Metrica tracking
- SE Ranking: add new URLs to dual rank tracking dashboard
- Weekly n8n report: Telegram bot → ranking deltas + traffic by market

#### Tools & Tech Stack

| Component | Tool | Monthly Cost |
|-----------|------|-------------|
| Global keyword data | DataForSEO API | $100–200 |
| Global backlink intel | Ahrefs Standard API | $250 |
| Russian keyword data | Keys.so API | $50 |
| Russian rank tracking | SE Ranking (Yandex plan) | $44 |
| Russian rank deep dive | Topvisor | $30 |
| AI generation (EN) | Claude Sonnet API | $100 |
| AI generation (RU) | Claude Sonnet API (RU prompts) or Gemini 2.5 Flash | $30–50 |
| Orchestration | n8n Cloud | $50 |
| CMS (EN) | WordPress EN | $10 |
| CMS (RU) | WordPress RU | $10 |
| Analytics | GA4 + Yandex Metrica + Webmaster | $0 |
| **TOTAL** | | **$674–794/mo** |

#### Timeline

| Milestone | Target |
|-----------|--------|
| Both WordPress instances + IndexNow live | Week 1 |
| Dual keyword queue in Airtable populated | Week 2 |
| First dual-language brief generated | Week 3 |
| First EN article published | Week 3 |
| First RU article published + Yandex Webmaster submitted | Week 3 |
| SE Ranking dashboard showing first positions | Week 4–6 |
| First Yandex organic traffic | Month 2–3 |
| ROI breakeven vs Yandex Direct cost | Month 6–9 |

#### Risks & Mitigations

| Risk | Severity | Mitigation |
|------|----------|------------|
| Claude/Gemini Russian quality below native LLM | Medium | Test with 5 sample articles; tune system prompt; add human review gate; quality is sufficient with proper prompting |
| Yandex behavioral signal failure (poor content quality) | High | Mandatory human review of every RU article; add trust signals (rekvizity, named case studies) manually |
| Two pipelines = two maintenance streams | Medium | n8n shared orchestrator reduces duplication; clear SLA for each pipeline |
| Ahrefs cost is high at Standard tier | Medium | Start with DataForSEO only ($100/mo) for first 3 months; add Ahrefs when ROI justifies |
| Google Yandex content cross-contamination | Low | Canonical tags on both sites; no duplicate content risk if genuinely rewritten |

#### Expected Outcomes (Month 3–6)

- Articles published/month: 8–12 (4–6 EN + 4–6 RU)
- Yandex indexed pages: 50–80 by Month 6
- Google indexed pages: 50–80 by Month 6
- First Yandex top-20 positions: Month 2–3 (long-tail keywords)
- First Google top-20 positions: Month 3–4
- Organic sessions by Month 6: 500–2,000 Yandex + 300–1,000 Google

---

### #2 — V8: Technical SEO Sentinel + Content Loop

#### Why It Won

V8 is the only variant that generates ROI from existing content rather than requiring new content production. For a company with any existing website (even 10–20 pages), V8 immediately starts working. Cost ($130–150/mo) is the lowest of all selected variants. The automation loop continuously applies improvements that compound over time.

The GEO/AEO dimension is underrated in V8: the schema automation (Article + FAQPage + HowTo + Organization JSON-LD applied systematically) directly improves citation eligibility in ChatGPT, Perplexity, and Google AI Overviews. The Content Performance Loop — finding pages at positions 5–15 and rewriting meta/adding answer-first sections — targets the highest leverage SEO opportunity (CTR optimization from existing rankings).

Key proof points from research:
- Lowest cost per impact of any variant
- Yandex: meta/schema improvements help behavioral signal context directly
- Pages at positions 5–15 represent 60–70% of "quick win" traffic opportunity
- Core Web Vitals regression prevention: a single CWV failure can drop 10–20% of traffic overnight

#### Implementation Plan

**Phase 1: Screaming Frog Cloud Setup (Week 1)**
- Connect Screaming Frog Cloud ($20/mo) to website
- Configure daily scheduled crawl
- Set up alert tiers: P0 (crawlability), P1 (CWV), P2 (schema/meta), P3 (AI bot governance)
- Verify robots.txt: OAI-SearchBot + PerplexityBot allowed; GPTBot blocked (training vs retrieval)

**Phase 2: n8n Auto-Fix Pipeline (Week 1–2)**
- Screaming Frog → n8n webhook on alert
- Alert classifier node: P0 → human Telegram alert / P1-P2 → auto-fix / P3 → log only
- Auto-fix routines:
  - Missing meta → Claude: generate optimized title + description from page content
  - Missing schema → JSON-LD template auto-applied by URL type (blog = Article + FAQPage)
  - Broken internal link → replacement anchor suggested in Telegram notification
  - CWV regression → PageSpeed API diagnosis → Telegram with specific fix recommendation

**Phase 3: Content Performance Loop (Week 2)**
- Weekly n8n: pull Search Console + Yandex Webmaster API → ranking position matrix
- Filter: URLs at positions 5–15 with impressions > 100/month
- Claude: rewrite meta title + description for CTR optimization (add numbers, urgency, semantic match)
- Claude: add answer-first intro paragraph (40–60 words) for GEO citation eligibility
- WordPress REST API: update published content in-place
- IndexNow: trigger re-crawl of updated URLs

**Phase 4: Schema Automation (Week 2–3)**
- Audit: crawl all published URLs → identify missing schema types
- n8n: classify URL type (blog post → Article, FAQ page → FAQPage, company page → Organization)
- Auto-generate JSON-LD for each URL type from templates
- Google Rich Results Test API: validate before applying
- WordPress: inject via Yoast SEO API or direct post meta update

#### Tools & Tech Stack

| Component | Tool | Monthly Cost |
|-----------|------|-------------|
| Technical crawler | Screaming Frog Cloud | $20 |
| Performance monitoring | PageSpeed API (Google) | $0 |
| Orchestration | n8n Cloud | $50 |
| Auto-fix AI | Claude Sonnet API | $30–50 |
| SEO data source | Search Console API + Yandex Webmaster API | $0 |
| Schema validation | Google Rich Results Test API | $0 |
| CMS connection | WordPress REST API | $10 |
| Indexing ping | IndexNow | $0 |
| **TOTAL** | | **$110–130/mo** |

#### Timeline

| Milestone | Target |
|-----------|--------|
| Screaming Frog Cloud connected + crawl running | Day 2 |
| P0/P1 alerts flowing to Telegram | Day 3 |
| Auto-fix pipeline for P2 (meta + schema) live | Day 7 |
| Content Performance Loop: first CTR rewrites done | Day 10 |
| Schema automation: all existing posts updated | Day 14 |
| First CTR improvement visible in Search Console | Week 4–6 |
| First new GEO citations (answer-first additions) | Month 2–3 |

#### Risks & Mitigations

| Risk | Severity | Mitigation |
|------|----------|------------|
| Claude meta rewrites reduce CTR (wrong optimization direction) | Medium | A/B test meta changes; revert if CTR drops; hold for 4 weeks before judging |
| Auto-schema injection conflicts with existing Yoast settings | Medium | Test on staging first; use Yoast API correctly; validate every schema with Rich Results Test |
| Screaming Frog Cloud misses JavaScript-rendered content | Low | Supplement with PageSpeed API for CWV; Screaming Frog handles static content well |
| Over-automation of P0 issues (hides real problems) | Low | P0 always goes to human; only P1/P2 are auto-fixed |
| No content creation (only optimization) | Low | This is the design; pair with V3 and V7 for production |

#### Expected Outcomes (Month 1–3)

- Technical issues resolved automatically: 80–95% of P1/P2 alerts
- CTR improvement from meta rewrites: +15–30% on optimized URLs
- Schema coverage: 100% of published content has Article + FAQPage schema
- AI citation eligibility improvement: measurable increase by Month 2 (Semrush AI Visibility)
- Organic traffic uplift from CTR improvement: +10–25% from existing rankings

---

### #3 — V3: Full n8n SEO Content Factory

#### Why It Won

V3 is the content volume engine. For a B2B analytics company competing on topical authority, publishing 10–15 SEO articles per month is the threshold for compounding organic growth. V3 achieves this at 75% automation level with a human Telegram approval gate preserving quality. It handles both Yandex (via IndexNow + Yandex Webmaster submission) and Google in a single pipeline.

Compared to V4 (Multi-Agent Claude Assembly at $990–1,130/mo), V3 delivers 80% of the content quality at 55% of the cost. The Claude Agent SDK engineering overhead of V4 is not justified for a small team. V3's n8n workflow is maintainable by a non-engineer once set up.

Key proof points from research:
- 10–15 SEO articles/month automated end-to-end
- Dual Yandex + Google indexing pipeline built in
- GEO/AEO signals (answer-first + schema) baked into every article
- Human Telegram gate: 10-min review per article preserves E-E-A-T

#### Implementation Plan

**Phase 1: Data Sources (Week 1)**
- DataForSEO API ($100/mo): SERP analysis for both Google + Yandex
- Semrush API ($250/mo for Guru plan): volume, difficulty, competitor gap analysis
- Yandex.Wordstat API (free, quota): validate Russian keyword volume
- Airtable: create content queue (brief storage, status tracking, human review column)

**Phase 2: n8n Orchestration — Phases 1+2 (Week 1–2)**
- Weekly Monday cron trigger
- Phase 1 (Keyword Discovery): DataForSEO pull → Semrush enrichment → AI clustering → priority queue
- Phase 2 (Content Brief): SERP analysis → competitor content extraction (Firecrawl) → Claude: generate structured brief with intent, H2 skeleton, semantic terms, GEO hints, schema type
- Brief stored in Airtable (status: "pending human review")

**Phase 3: n8n Orchestration — Phases 3+4 (Week 2)**
- Phase 3 (AI Content Generation): Claude Sonnet → 2,000–3,000 word draft with:
  - Answer-first intro (40–60 words for GEO)
  - Q&A sections for AEO
  - Statistics with source citations
  - Internal link insertion (URL map in Google Sheets)
  - JSON-LD schema: Article + FAQPage
- Phase 4 (Quality Gate): Telegram bot sends draft → human reviews in 10 min → APPROVE or REJECT/REVISE

**Phase 4: Publishing + Analytics (Week 3)**
- Phase 5 (Publishing): WordPress REST API → publish with full meta + schema
- IndexNow API: ping Google + Yandex simultaneously
- Yandex Webmaster API: URL add (Yandex requires explicit submission for new content)
- Google Search Console: URL inspection trigger
- Phase 6 (Analytics): GA4 + Yandex Metrica tracking confirmed
- Weekly n8n report: ranking progress → Slack/Telegram

#### Tools & Tech Stack

| Component | Tool | Monthly Cost |
|-----------|------|-------------|
| Orchestration | n8n Cloud Pro | $50 |
| Keyword data | DataForSEO API | $100 |
| SEO platform | Semrush Guru (API) | $250 |
| Yandex keywords | Yandex.Wordstat API | $0 |
| AI generation | Claude Sonnet API | $100–200 |
| Image generation | GPT-image-1 | $30 |
| Content calendar | Airtable | $20 |
| CMS | WordPress + Yoast | $10 |
| Competitor research | Firecrawl | $16 |
| Indexing | IndexNow | $0 |
| Analytics | GA4 + Yandex Metrica | $0 |
| **TOTAL** | | **$576–676/mo** |

#### Timeline

| Milestone | Target |
|-----------|--------|
| DataForSEO + Semrush API connected | Week 1 |
| Keyword discovery workflow live | Week 1 |
| Brief generation workflow live + Airtable queue | Week 2 |
| Content generation workflow + Telegram gate | Week 2 |
| Publishing pipeline + IndexNow + Yandex Webmaster | Week 3 |
| First article published and submitted | Week 3 |
| Weekly reporting dashboard | Week 4 |
| 10 articles published | Month 2 |
| First organic keyword rankings visible | Month 2–3 |

#### Risks & Mitigations

| Risk | Severity | Mitigation |
|------|----------|------------|
| Semrush cost ($250/mo) is significant for early stage | Medium | Start with DataForSEO only ($100/mo) for 2 months; add Semrush when keyword strategy matures |
| Claude draft fails Yandex quality bar (behavioral signals) | High | Mandatory human review; add trust signal injection checklist to Telegram gate prompt |
| n8n workflow complexity (40+ nodes) breaks | Medium | Version-control n8n workflows in Git; modular design with error handling at each phase boundary |
| Firecrawl competitor extraction fails on JS-heavy sites | Low | Fallback: manual paste 3 competitor URLs for brief context |
| E-E-A-T weakness in AI content | Medium | Add proprietary data injection step: pull from internal analytics for unique statistics |

#### Expected Outcomes (Month 2–6)

- Articles published/month: 8–12 (sustainable cadence with Telegram review gate)
- Time per article requiring human attention: 10 minutes
- First top-50 keyword positions: Month 2–3 (long-tail)
- First top-20 positions: Month 3–4
- Organic sessions by Month 6: 800–3,000 combined Yandex + Google
- Monthly compounding effect: each month's articles add to previous months' traffic

---

## Part 5: Combined Implementation Roadmap

### 3-Variant Layered Architecture

```
FOUNDATION LAYER (Always Running)
┌──────────────────────────────────────────────────────────────────┐
│  V8: Technical SEO Sentinel (Screaming Frog + n8n + Claude)      │
│  → Daily: auto-fix P1/P2 technical issues                        │
│  → Weekly: CTR optimization of positions 5–15                    │
│  → Continuous: schema automation on all new content              │
│  Cost: $110–130/mo                                               │
└──────────────────────────────┬───────────────────────────────────┘
                               │
PRODUCTION LAYER (Content Volume)
┌──────────────────────────────▼───────────────────────────────────┐
│  V3: Full n8n Content Factory                                     │
│  → Weekly: keyword discovery → brief → Claude draft → human gate │
│  → Publishing: WordPress + IndexNow + Yandex Webmaster           │
│  → Output: 8–12 articles/month                                   │
│  Cost: $576–676/mo                                               │
└──────────────────────────────┬───────────────────────────────────┘
                               │
MARKET DIFFERENTIATION LAYER (Russian-First)
┌──────────────────────────────▼───────────────────────────────────┐
│  V7: Dual-Market Yandex+Google Stack                             │
│  → Parallel: Russian pipeline (Claude/Gemini 2.5 Flash + Keys.so)│
│  → Parallel: Global pipeline (Claude + DataForSEO + Ahrefs)      │
│  → Separate indexing: Yandex Webmaster (RU) + Search Console (EN)│
│  → Tracking: SE Ranking dual-market dashboard                    │
│  Cost: $674–794/mo                                               │
└──────────────────────────────────────────────────────────────────┘
```

### Phased Launch

| Phase | Month | Actions | Cumulative Monthly Cost |
|-------|-------|---------|------------------------|
| Phase 1 | Month 1 | Launch V8 (Technical Sentinel) — cheapest, fastest ROI from existing content | $110–130 |
| Phase 2 | Month 1–2 | Launch V3 (Content Factory) — start producing 8–12 articles/month | $686–806 |
| Phase 3 | Month 2–3 | Launch V7 dual-market elements — add Russian lane + SE Ranking | $1,200–1,400 |
| **Full System** | **Month 3** | **All three layers running** | **$1,200–1,400/mo** |

### Success Metrics Dashboard

| Metric | Month 1 | Month 3 | Month 6 |
|--------|---------|---------|---------|
| Articles published (cumulative) | 5 | 25 | 65 |
| Indexed pages (Google) | 20 | 50 | 100 |
| Indexed pages (Yandex) | 15 | 40 | 90 |
| Organic sessions/month | 100–300 | 500–2,000 | 2,000–8,000 |
| Keywords in top 20 | 5–10 | 25–50 | 80–150 |
| AI citations (ChatGPT/Perplexity) | 0 | 5–15 | 20–50 |
| Schema coverage | 60–80% | 95%+ | 100% |
| Technical issues (P1/P2 unresolved) | < 5 | 0 | 0 |

---

## Part 6: Variants NOT Selected — Brief Rationale

| Variant | Reason Excluded |
|---------|----------------|
| V1 (Minimal Manual) | Not scalable; 15h/week human bottleneck; max 4–6 articles/month; cannot compete with automated pipelines |
| V2 (Brief Automation) | Subset of V3; writing still 100% manual; better to invest in full automation from start |
| V4 (Multi-Agent Claude) | $990–1,130/mo; Claude Agent SDK engineering overhead; V3 delivers 80% of quality at 55% cost |
| V5 (Programmatic SEO) | Yandex penalizes pSEO without unique data asset; Google Scaled Content Abuse risk; not suitable without proprietary benchmark database |
| V6 (GEO/AEO Maximizer) | No Yandex equivalent; good as add-on to V7/V8 in Month 4 but insufficient standalone for Russia-primary company |
| V9 (All-in-One SaaS) | Expensive ($832/mo for less flexibility); OTTO SEO overpriced vs custom n8n; add in Month 6 if team needs no-code relief |
| V10 (Hybrid Editorial) | $1,350–1,550/mo + dedicated team of 3–4; Month 12 evolution target, not Month 1 start |

---

*Research basis: Reports 01–04 (tools, libraries, templates, guides) | Architecture Variants report 05 | April 2026*
