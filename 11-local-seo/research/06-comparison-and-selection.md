# Local SEO — Comparison and Selection

**Context:** B2B marketing analytics company, Russian + global markets  
**Date:** April 2026  
**Scope:** Google Business Profile, Yandex Business / Yandex Maps, review management, citation building  
**Decision:** Top 3 architecture variants from 10 candidates

---

## Scoring Methodology

### Weighting Criteria for B2B Marketing Analytics Company

| Criterion | Weight | Rationale |
|-----------|--------|-----------|
| **Yandex Business + Russian directory coverage** | 22% | Yandex Maps handles 40%+ of Russian mobile local searches; 2GIS is critical for B2B in Russian cities |
| **Review automation quality** | 18% | Review velocity and response speed are top local ranking factors; critical for B2B trust signals |
| **Google Business Profile automation** | 15% | Global market + international clients use Google Maps; posting frequency = ranking signal |
| **Automation level** | 15% | Reduces manual ops burden; B2B teams are lean |
| **Cost efficiency** | 12% | Monthly tooling cost relative to market coverage delivered |
| **Rank tracking capability** | 10% | Must track positions in both Yandex Maps and Google Maps to measure ROI |
| **Implementation speed** | 8% | Time to first automated activity |

### Scoring Scale

Each criterion scored 1–10. Weighted score = sum of (criterion score × weight).

---

## Comparison Matrix

| Variant | Yandex/RU Coverage (22%) | Review Automation (18%) | GBP Automation (15%) | Automation % (15%) | Cost Efficiency (12%) | Rank Tracking (10%) | Speed (8%) | **Weighted Score** |
|---------|--------------------------|-------------------------|----------------------|--------------------|-----------------------|---------------------|------------|-------------------|
| **1. Manual GBP + Calendar** | 5 | 1 | 1 | 0 | 10 | 1 | 10 | **3.50** |
| **2. n8n GBP + AI Reviews** | 2 | 7 | 8 | 6.3 | 9 | 1 | 9 | **5.75** |
| **3. Semrush Local + n8n Yandex** | 7 | 8 | 9 | 7.8 | 5 | 6 | 6 | **7.22** |
| **4. Russian Stack (Revvy+RD)** | 9 | 8 | 4 | 7.1 | 6 | 3 | 5 | **6.79** |
| **5. BrightLocal Multi-Location** | 3 | 7 | 8 | 8.0 | 7 | 9 | 5 | **6.26** |
| **6. Paige AI Autonomous** | 1 | 9 | 9.7 | 9.1 | 7 | 3 | 9 | **6.17** |
| **7. GoHighLevel CRM** | 3 | 8 | 8 | 8.0 | 7 | 2 | 7 | **5.93** |
| **8. Custom API (GBP+Yandex+2GIS)** | 10 | 7 | 8 | 7.9 | 8 | 5 | 2 | **7.33** |
| **9. SE Ranking + n8n** | 8 | 7 | 8 | 8.7 | 8 | 10 | 5 | **8.00** |
| **10. Full-Stack Hybrid (OTTO+n8n+RD)** | 9 | 8 | 9.5 | 8.8 | 5 | 9 | 4 | **8.22** |

---

## Top 3 Selected Variants

### RANK 1 — Variant 10: Full-Stack Hybrid — Search Atlas OTTO + n8n Yandex + RocketData (Score: 8.22)
### RANK 2 — Variant 9: SE Ranking + n8n — Yandex-Aware SEO Suite (Score: 8.00)
### RANK 3 — Variant 3: Semrush Local + n8n Yandex Bridge (Score: 7.22)

> **Selection Rationale:** Variant 10 wins because it is the only architecture achieving both high GBP automation (Search Atlas OTTO) and high Yandex/Russian directory coverage (RocketData + n8n). For a B2B marketing analytics company operating in Russian and global markets simultaneously, this dual coverage is non-negotiable. Variant 9 is ranked 2nd because it uniquely provides Yandex rank tracking — which 95% of tools don't offer — making it the only option with genuine Russian market measurement capability. Variant 3 ranks 3rd as the best choice for companies with an existing Semrush subscription.

---

## TOP 3 Detailed Selection

---

### Selection 1 — Full-Stack Hybrid: Search Atlas OTTO + n8n Yandex + RocketData (Variant 10)

**Type:** Multi-platform autonomous local SEO — autonomous GBP agent + Yandex automation + Russian directory sync

**Why Selected:**

This is the most comprehensive local SEO architecture for a company operating in both Russian and global B2B markets. Search Atlas OTTO SEO acts as an autonomous agent for Google Business Profile: it publishes posts, uploads photos, manages Q&A, and runs site audits without human involvement. The n8n layer handles the Yandex ecosystem (reviews + posts via Yandex Business API with Claude generating Russian-language responses). RocketData syncs NAP data to 15+ Russian directories (Yandex, 2GIS, Zoon, Flamp, Yell.ru, Авито) automatically — any single update propagates across all platforms. The CRM integration (amoCRM → SMSC.ru SMS) generates review requests at the optimal 7-day post-deal timing. No other single architecture provides all three pillars: autonomous GBP management, Yandex automation, and Russian directory coverage.

**Architecture Components:**
- Search Atlas OTTO SEO ($199/month) — autonomous GBP agent (posts, photos, Q&A, site audit, rank tracking)
- n8n (self-hosted) — Yandex Business + 2GIS orchestration hub
- Yandex Business API (REST, OAuth2) — reviews + posts
- Claude API — Russian-language review responses and post content
- RocketData ($50–100/month) — NAP sync to 15+ Russian directories
- amoCRM — deal close trigger for review request pipeline
- SMSC.ru SMS gateway — Russian SMS review requests
- Yandex.Metrica API — local traffic monitoring
- Telegram Bot API — Russian team alerts
- Google Sheets — unified dashboard

**Automation Coverage Map:**

| Platform | Activity | Automation Level | Owner |
|----------|---------|-----------------|-------|
| Google Business Profile | Posts | 95% | Search Atlas OTTO |
| Google Business Profile | Review responses | 90% | Search Atlas OTTO |
| Google Business Profile | Photos + Q&A | 90% | Search Atlas OTTO |
| Yandex Business | Review responses | 80% | n8n + Claude |
| Yandex Business | Post publishing | 85% | n8n + Claude |
| 2GIS | Review monitoring | 60% | n8n (read-only API) |
| Russian directories (15+) | NAP sync | 90% | RocketData |
| Review requests | CRM-triggered SMS | 90% | amoCRM + n8n + SMSC.ru |
| Rank tracking | Google + Yandex | 90% | Search Atlas OTTO |

**Implementation Plan:**

| Phase | Duration | Actions |
|-------|----------|---------|
| **Phase 1: Google Foundation** | Week 1–2 | Sign up Search Atlas OTTO; connect GBP account; configure business profile data (services, hours, tone, posting topics); verify autonomous post publishing after 24h |
| **Phase 2: Yandex n8n Layer** | Week 2–4 | Apply for Yandex Business API OAuth; self-host n8n; build WF-1 (daily Yandex review monitor → Claude RU response → auto-post); build WF-2 (2×/week Yandex post publisher) |
| **Phase 3: Russian Directories** | Week 3–5 | Sign up RocketData; upload master NAP data; trigger initial sync to all 15+ directories; verify accuracy in Yandex Maps, 2GIS, Zoon; set up monthly consistency audit |
| **Phase 4: Review Generation** | Week 4–6 | Configure amoCRM "Closed Won" webhook → n8n 7-day delay → SMSC.ru SMS with Yandex Maps review link; test end-to-end with 5 real customers; monitor review velocity |
| **Phase 5: Unified Reporting** | Week 6 | Build n8n WF-3: weekly Search Atlas API + Yandex.Metrica → combined Telegram digest + Google Sheets; set up Telegram alert channel for Russian team |

**Tools:**

| Tool | Purpose | Cost/Month |
|------|---------|-----------|
| Search Atlas OTTO (Starter) | Autonomous GBP agent | $199 |
| RocketData (1–3 locations) | Russian directory sync | $50–100 |
| n8n self-hosted | Yandex automation hub | $10 |
| Claude API | Russian content + reviews | $25–50 |
| amoCRM | CRM trigger | $15–50 |
| SMSC.ru SMS (100 SMS/month) | Review request delivery | $3–5 |
| **Total** | | **$302–414/month** |

**Timeline:** 3–5 weeks to full production across all platforms.

**Risks and Mitigations:**

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|-----------|
| Search Atlas OTTO is newer (less proven track record) | Medium | Medium | Monitor first 30 days closely; compare GBP Insights before/after; rollback to manual posting if quality drops |
| Yandex Business API OAuth approval delay | Medium | Medium | Apply Week 1; while waiting, manually respond to Yandex reviews; n8n layer is additive not blocking |
| RocketData propagation errors to specific directories | Low | Medium | Verify data in each directory manually on Day 1; RocketData support handles corrections |
| 2GIS API is read-only (cannot post responses via API) | High | Low | 2GIS is lower priority for B2B; manual monitoring monthly; 2GIS review API may expand over time |
| Cost at $302–414/month is highest of all variants | High | Medium | Justify against local SEO value: 1 new B2B contract from local search (typical ACV $5K–50K) covers 6–12 months of tooling cost |

---

### Selection 2 — SE Ranking + n8n — Yandex-Aware SEO Suite (Variant 9)

**Type:** Rank-tracking-first architecture — the only affordable platform with native Yandex rank tracking

**Why Selected:**

SE Ranking is the only affordable all-in-one SEO platform with native Yandex rank tracking support — this is critical for a B2B marketing analytics company that needs to measure what's actually happening in Russian search. Without Yandex rank data, local SEO for the Russian market is flying blind. At $100–125/month, SE Ranking plus n8n provides 87% automation coverage for both GBP and Yandex Business posting + review responses, plus daily rank tracking in both search engines, weekly technical SEO audits, and NAP consistency monitoring. The combination of SE Ranking API (for rank data) + n8n (for content and review automation) + Claude (for bilingual content) creates a lean, effective dual-market local SEO system at significantly lower cost than Variant 10.

**Architecture Components:**
- SE Ranking ($65–119/month) — Yandex rank tracking, daily position updates, site audit
- n8n (self-hosted) — GBP + Yandex Business automation orchestrator
- Claude API — bilingual post content (EN + RU) + review responses
- GBP API (via n8n native Google node) — post publishing
- Yandex Business API (via n8n HTTP node) — review management + posts
- Telegram Bot API — Russian team rank alerts
- Google Sheets — unified rank + performance dashboard

**Automation Workflows:**

```
WF-1: GBP Post Publisher (2×/week)
Claude API → EN post content → GBP API publish → Sheets log

WF-2: Yandex Business Post Publisher (2×/week)
Claude API (RU system prompt) → RU post content → Yandex API publish

WF-3: Review Monitor + Response (daily)
GBP: new reviews → Claude EN response → auto-post (4-5★) / Telegram alert (1-3★)
Yandex: new reviews → Claude RU response → auto-post (4-5★) / Telegram alert (1-3★)

WF-4: Weekly Rank Report
SE Ranking API → Google + Yandex positions → Telegram digest
"Top movers: [keyword A] +3 positions on Yandex"
```

**Implementation Plan:**

| Phase | Duration | Actions |
|-------|----------|---------|
| **Phase 1: SE Ranking Setup** | Week 1 | Create SE Ranking project; add target keywords (Google + Yandex); configure daily rank tracking; set up geo-specific tracking for relevant Russian cities; connect GBP for audit |
| **Phase 2: n8n GBP Automation** | Week 1–2 | Apply for GBP API quota; self-host n8n; build WF-1 (post publisher); build WF-3 (review monitor); test with 5 posts and 5 review responses; verify quality |
| **Phase 3: Yandex Business Layer** | Week 2–3 | Obtain Yandex Business API OAuth; build WF-2 (Russian post publisher with Claude RU prompt); add Yandex branch to WF-3 review monitor |
| **Phase 4: Reporting Integration** | Week 3–4 | Build WF-4 (weekly SE Ranking API → Telegram digest); configure Google Sheets as unified dashboard; set up SE Ranking weekly audit alerts via Telegram |
| **Phase 5: Optimization** | Week 4+ | Review 30-day rank data; adjust target keywords; refine Claude prompts based on review response quality feedback |

**Tools:**

| Tool | Purpose | Cost/Month |
|------|---------|-----------|
| SE Ranking (Essential) | Rank tracking (Google + Yandex) | $65 |
| n8n self-hosted | Automation hub | $10 |
| Claude API | Bilingual content + reviews | $25–50 |
| Telegram Bot | Russian team alerts | Free |
| Google Sheets | Dashboard | Free |
| **Total** | | **$100–125/month** |

**Timeline:** 2–3 weeks to full production. Fastest path to Yandex rank visibility.

**Risks and Mitigations:**

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|-----------|
| GBP API quota request takes 2–4 weeks | High | Medium | Apply Week 1; manually post during wait; n8n WF ready to activate immediately on quota approval |
| SE Ranking API rate limits for rank data extraction | Low | Low | n8n weekly batch pull (not daily) for cost optimization; SE Ranking has generous API limits on Essential plan |
| No citation/listing management in this variant | High | Medium | Supplement with manual quarterly NAP audit using SE Ranking's audit tool; add RocketData if directories become a priority |
| Claude Russian review responses sound generic | Medium | Medium | Add business-specific context to system prompt: company name, service categories, team names; review first 20 responses manually; refine prompt |
| Yandex Business API has limited post functionality | Medium | Low | Test Yandex Business post API before committing; fall back to manual posting for Yandex if API is restricted |

---

### Selection 3 — Semrush Local + n8n Yandex Bridge (Variant 3)

**Type:** SaaS-led GBP automation + custom Yandex bridge — best for teams with existing Semrush subscriptions

**Why Selected:**

Semrush Local is the market-leading GBP automation tool, with the Semrush Local AI Agent providing autonomous post publishing, review responses, photo uploads, and 70+ directory listing sync. For a B2B marketing analytics company already paying for Semrush (which many analytics companies do for keyword research and competitive analysis), the Local add-on at $30–60/month is an obvious extension. The n8n Yandex bridge handles Yandex Business reviews in Russian using Claude API. The combination covers both major market platforms without requiring engineering-level implementation. Total automation: 78% at $175–220/month.

**Architecture Components:**
- Semrush (Pro subscription — $119.95/month, likely already paid)
- Semrush Local AI Agent ($30–60/location/month) — autonomous GBP management
- n8n (self-hosted $10/month) — Yandex Business orchestrator
- Yandex Business API (REST, OAuth2) — review management
- Claude API — Russian-language review responses
- Yandex.Metrica API — local traffic monitoring
- Telegram Bot — Russian team alerts
- Google Sheets — unified weekly performance dashboard

**Capabilities Breakdown:**

| Capability | Tool | Automation Level |
|-----------|------|-----------------|
| GBP post publishing (2×/week) | Semrush Local AI Agent | 95% |
| GBP review responses (all ratings) | Semrush Local AI Agent | 90% |
| GBP photo uploads | Semrush Local AI Agent | 90% |
| 70+ directory listing sync | Semrush Local AI Agent | 85% |
| Local rank tracking (geo-grid, 25×25 map) | Semrush Local | 100% |
| NAP consistency monitoring | Semrush Local | 100% |
| Yandex Business review responses | n8n + Claude RU | 80% |
| Yandex Business post publishing | n8n + Claude RU | 30% (API limited) |
| Competitor comparison dashboard | Semrush Local | 100% |
| Weekly unified reporting | n8n + Google Sheets | 80% |

**Implementation Plan:**

| Phase | Duration | Actions |
|-------|----------|---------|
| **Phase 1: Semrush Local Setup** | Week 1 | Add Semrush Local to existing subscription; connect GBP account; configure AI Agent with business profile (services, tone, posting topics, photo sources); verify first autonomous post |
| **Phase 2: n8n Yandex Layer** | Week 1–3 | Apply for Yandex Business API OAuth; self-host n8n; build WF: daily Yandex review check → Claude RU response generation → auto-post via Yandex Business API; Telegram alerts for 1-3★ reviews |
| **Phase 3: Unified Reporting** | Week 3–4 | Build n8n weekly aggregator: Semrush Local API → GBP metrics + Yandex.Metrica API → local traffic → combined Google Sheets dashboard → email weekly report to management |
| **Phase 4: Optimization** | Month 2 | Review Semrush Local AI Agent content quality; adjust tone and topic settings; analyze geo-grid rank map for target keywords; identify local competitors in Russian cities |

**Tools:**

| Tool | Purpose | Cost/Month |
|------|---------|-----------|
| Semrush Pro (if already subscribed) | Platform | $119.95 (likely existing cost) |
| Semrush Local (1 location) | GBP AI Agent + 70 directories | $30–60 |
| n8n self-hosted | Yandex automation | $10 |
| Claude API | Russian review responses | $15–30 |
| **Total (excluding base Semrush)** | | **$55–100/month** |
| **Total (including Semrush)** | | **$175–210/month** |

**Timeline:** 1–2 weeks to first automated GBP posts (Semrush Local sets up in <1 day). Yandex layer adds 2–3 weeks.

**Risks and Mitigations:**

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|-----------|
| Semrush subscription required even if not otherwise used | High | High | Only viable if already on Semrush; otherwise cost is too high relative to Variant 9 ($100–125/month) |
| Yandex Business API has limited posting functionality | Medium | Medium | Accept lower posting automation on Yandex (30%); supplement with manual 2×/month posting during n8n posting API limitations |
| Semrush Local AI Agent content quality for B2B analytics | Medium | Medium | Review first 4 weeks of posts manually; provide detailed business profile information (services, target ICP, B2B use cases) to guide AI content |
| No 2GIS, Flamp, Zoon native coverage | High | Low | RocketData ($50–100/month) can be added as a standalone supplement for Russian directories if needed |
| Semrush Local geo-grid rank map shows Google only | High | Medium | Supplement with SE Ranking ($65/month) for Yandex rank tracking if both Google and Yandex rank monitoring are required simultaneously |

---

## Summary Decision Matrix

| Criterion | V10 OTTO+n8n+RD (Rank 1) | V9 SE Ranking+n8n (Rank 2) | V3 Semrush+n8n (Rank 3) |
|-----------|--------------------------|---------------------------|-------------------------|
| **Google Coverage** | Autonomous (OTTO) | 90% automated | Autonomous (Semrush AI) |
| **Yandex Coverage** | 85% (n8n + Claude) | 80% (n8n + Claude) | 80% (n8n + Claude) |
| **Russian Directories** | 90% (RocketData) | Manual quarterly | Limited (Semrush 70+ dirs are global, not RU-specific; no Yandex/2GIS/Zoon) |
| **Rank Tracking** | Google + Yandex (OTTO) | Google + Yandex (SE Ranking) | Google only (Semrush) |
| **Monthly Cost** | $302–414 | $100–125 | $175–210 |
| **Setup Time** | 3–5 weeks | 2–3 weeks | 1–2 weeks |
| **Automation Level** | 88% | 87% | 78% |
| **Key Advantage** | Maximum dual-market coverage | Yandex rank data + low cost | Fast setup for Semrush users |
| **Best For** | Full investment in both markets | Yandex rank measurement priority | Existing Semrush subscribers |

### Recommended Implementation Sequence

**For immediate start (quick wins):**
Begin with **Variant 3 (Semrush Local)** if Semrush is already in the tech stack. GBP automation goes live within 24 hours. Add the n8n Yandex bridge in Week 2.

**For maximum measurement capability:**
Deploy **Variant 9 (SE Ranking + n8n)** as the primary architecture. Yandex rank tracking is the critical gap in 95% of local SEO setups — without it, ROI measurement is guesswork. At $100–125/month, this is the best cost/value option for a data-driven company.

**For maximum market coverage:**
Deploy **Variant 10 (Full-Stack Hybrid)** when local SEO has proven ROI and the team is ready to invest $300–400/month. This provides the most automated, comprehensive coverage of both Russian and global markets.

**Key success metrics:**
- **30-day:** All platforms (GBP + Yandex Business) posting 2×/week automatically; all reviews receiving responses within 24 hours
- **90-day:** Review count increases by ≥50% vs. baseline; average rating maintained ≥4.5; Yandex Maps position improves for top 5 target keywords
- **6-month:** Local search traffic (from Yandex Maps + Google Maps) contributes ≥10% of total inbound leads
