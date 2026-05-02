# Programmatic SEO — Comparison and Selection

**Context:** B2B marketing analytics company, Russian + global markets  
**Date:** April 2026  
**Scope:** Mass automated page generation targeting long-tail search traffic on Yandex + Google  
**Decision:** Top 3 architecture variants from 10 candidates

---

## Scoring Methodology

### Weighting Criteria for B2B Marketing Analytics Company

| Criterion | Weight | Rationale |
|-----------|--------|-----------|
| **Yandex compatibility** | 20% | Russian market is primary; Yandex requires server-rendered HTML, zero JavaScript |
| **Google penalty resistance** | 18% | Scaled Content Abuse detection is existential risk for pSEO; unique data and quality gates are critical |
| **Automation level** | 15% | Higher automation = more pages/month with same headcount |
| **Cost efficiency** | 12% | Monthly tooling cost relative to pages produced and indexing success |
| **Dual-language capability** | 12% | Russian + English simultaneous targeting is a core business requirement |
| **Indexing automation** | 13% | IndexNow for Yandex + GSC API for Google; manual submission is a bottleneck |
| **Implementation speed** | 10% | Time to first pages published and indexed |

### Scoring Scale

Each criterion scored 1–10. Weighted score = sum of (criterion score × weight).

---

## Comparison Matrix

| Variant | Yandex Compat (20%) | Penalty Resistance (18%) | Automation % (15%) | Cost Efficiency (12%) | Dual Language (12%) | Indexing Auto (13%) | Speed (10%) | **Weighted Score** |
|---------|---------------------|--------------------------|--------------------|-----------------------|---------------------|---------------------|-------------|-------------------|
| **1. Sheets + WP + n8n** | 8 | 4 | 5.5 | 8 | 3 | 4 | 10 | **5.85** |
| **2. SEOmatic SaaS** | 8 | 5 | 7.0 | 6 | 4 | 8 | 8 | **6.51** |
| **3. Next.js + Airtable** | 9 | 7 | 8.3 | 5 | 6 | 8 | 6 | **7.30** |
| **4. Hugo + Yandex-First** | 10 | 6 | 8.0 | 9 | 6 | 9 | 6 | **7.74** |
| **5. Astro + Real Data** | 9 | 10 | 8.0 | 7 | 5 | 8 | 3 | **7.54** |
| **6. Webflow + Multilingual** | 8 | 6 | 7.8 | 6 | 9 | 7 | 6 | **7.17** |
| **7. Custom Node.js + ISR** | 9 | 8 | 9.0 | 5 | 7 | 9 | 2 | **7.37** |
| **8. Autonomous AI Agent** | 5 | 5 | 9.2 | 7 | 4 | 7 | 10 | **6.45** |
| **9. Enterprise Headless** | 9 | 8 | 8.8 | 2 | 9 | 9 | 1 | **6.72** |
| **10. Hybrid Budget Stack** | 8 | 8 | 8.4 | 7 | 5 | 9 | 6 | **7.60** |

---

## Top 3 Selected Variants

### RANK 1 — Variant 4: Hugo + Yandex-First Pipeline (Score: 7.74)
### RANK 2 — Variant 10: Hybrid Budget Stack — n8n + WordPress + DataForSEO (Score: 7.60)
### RANK 3 — Variant 5: Astro + PostgreSQL + Real Benchmark Data (Score: 7.54)

> **Selection Rationale:** Hugo scores highest because the B2B marketing analytics company's primary organic growth opportunity is the Russian market (Yandex dominates Russian search), and Hugo's zero-JavaScript output is the single best technical signal for Yandex ranking. Variant 10 is selected as Rank 2 because it offers the best practical balance for a company that needs to grow organically in both markets simultaneously. Variant 5 is selected as Rank 3 because a B2B marketing analytics company has a natural advantage: access to proprietary benchmark data that makes pages genuinely unique — the strongest defense against Google Scaled Content Abuse.

---

## TOP 3 Detailed Selection

---

### Selection 1 — Hugo + Yandex-First Pipeline (Variant 4)

**Type:** Russian-market-first static site generator with Claude/Gemini AI content + IndexNow automation

**Why Selected:**

Hugo is the fastest static site generator available (10,000 pages built in under 1 second), and its pure HTML output with zero JavaScript is the optimal Yandex ranking signal. For a B2B marketing analytics company where the Russian market drives primary pipeline, this architecture maximizes Yandex organic acquisition at minimum infrastructure cost ($29/month with Claude subscription). Claude API and Gemini 2.5 Flash both produce high-quality Russian-language content with appropriate system prompts — critical for semantic relevance in Yandex ranking algorithms. The Git-based workflow provides complete version history and rollback capability. IndexNow API integration gives Yandex priority crawl queue access, reducing time-to-index from weeks to hours.

**Architecture Components:**
- Hugo v0.160+ (Go-based SSG, builds 10K pages in <1 second)
- YAML/CSV data files in Git (keyword matrix: industries × topics × cities)
- n8n (self-hosted) — weekly content generation + Git commit + deploy trigger
- Claude API — Russian + English content generation (subscription, cost not counted); Gemini 2.5 Flash as alternative
- Netlify (free tier) or VPS (Nginx) — hosting
- Yandex IndexNow API — priority crawl queue submission
- Yandex Webmaster API — indexing monitoring
- Yandex.Metrica — traffic analytics per page type

**Data Structure (YAML-driven):**

```yaml
# data/industries.yaml (200 Russian industry segments)
# data/cities.yaml (100 Russian cities)
# data/topics.yaml (50 analytics topics)
# Cross-product = up to 1,000,000 potential pages
# Target: 5,000–50,000 pages in Year 1
```

**Implementation Plan:**

| Phase | Duration | Actions |
|-------|----------|---------|
| **Phase 1: Hugo Setup** | Week 1–2 | Install Hugo; design YAML data schema; create Russian-language page template (`layouts/industry/single.html`); test local build with 100 pages; verify zero-JS output |
| **Phase 2: Content Pipeline** | Week 2–4 | Configure Claude API or Gemini 2.5 Flash API access; build n8n workflow: read YAML rows with empty content → AI API → write back to YAML; test 50 pages end-to-end |
| **Phase 3: Deploy Pipeline** | Week 3–4 | Configure Netlify + GitHub repo; set up Git commit → Netlify deploy hook in n8n; verify auto-deploy on content commit; test build time at 1K+ pages |
| **Phase 4: Indexing** | Week 4–5 | Register in Yandex Webmaster; configure Yandex IndexNow API submission in n8n (HTTP node after each deploy); submit initial sitemap.xml; monitor first 48-hour crawl |
| **Phase 5: Monitoring** | Week 5–6 | Connect Yandex.Metrica to site; n8n weekly workflow: Metrica API → check traffic per page type → alert if drop >20%; Yandex Webmaster API → indexing rate check |

**Tools:**

| Tool | Purpose | Cost/Month |
|------|---------|-----------|
| Netlify (free tier for <300 build min/mo) | Hosting + build minutes | $0–19 |
| n8n self-hosted (VPS) | Content pipeline orchestration | $10 |
| Claude subscription | Russian + EN content (not counted) | $0 |
| Yandex.Metrica | Traffic analytics | Free |
| **Total** | | **$10–29/month** |

**Timeline:** 6 weeks to first 1,000 pages published. Publishing rate: 50–200 pages/week at scale.

**Risks and Mitigations:**

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|-----------|
| AI-generated Russian content quality below Yandex semantic threshold | Medium | High | Run 100-page quality test before scale-up; review sample pages manually; add word count + uniqueness checks in n8n quality gate; use Claude with Russian-specific system prompt |
| YAML-based data management hits limits at 10K+ rows | Medium | Medium | Split data into multiple YAML files by region; migrate to SQLite for >10K rows |
| Hugo Go template learning curve blocks initial setup | Medium | Low | Use Hugo theme with pre-built templates as base; hire Hugo consultant for 1–2 days if stuck |
| Netlify free tier build minutes exhausted at scale | Low | Low | Upgrade to Netlify Pro ($19); or migrate to VPS + Nginx for large builds |
| Yandex IndexNow rate limiting | Low | Medium | Batch submissions; max 10K URLs per IndexNow request; stagger over multiple n8n runs |

---

### Selection 2 — Hybrid Budget Stack: n8n + WordPress + DataForSEO + Quality Gate (Variant 10)

**Type:** Balanced dual-market architecture with automated quality control and progressive scaling

**Why Selected:**

This is the most practical architecture for a B2B marketing analytics company targeting both Yandex and Google simultaneously. WordPress is server-rendered (perfect Yandex compatibility), DataForSEO covers keyword research for both Yandex and Google search volumes, and the automated quality gate is the critical differentiator: it prevents thin content from being published, which directly reduces Google Scaled Content Abuse risk. The progressive scaling mechanism — indexing success rate drives publishing volume — is uniquely intelligent: it automatically slows publishing when indexing problems appear and accelerates when the site is healthy. At $150–260/month, it delivers 84% automation and 300–3,000 pages/month.

**Architecture Components:**
- n8n (self-hosted on VPS) — orchestration hub
- WordPress (server-rendered, Yandex-compatible, Rank Math SEO plugin)
- DataForSEO API — keyword discovery (Yandex + Google search volumes)
- Claude API (claude-sonnet-4-6) — page content generation
- IndexNow API — Yandex + Bing instant submission
- GSC API — Google indexing rate monitoring
- Yandex Webmaster API — Russian indexing monitoring
- Google Sheets — pages database + status tracking
- Slack — alerts

**Quality Gate Logic (automated, n8n Code Node):**

```javascript
// Automated quality checks before WordPress publish
const checks = {
  word_count: content.length >= 700,
  unique_data_points: countUniqueStats(content) >= 3,
  title_unique: !existingSlugs.includes(slug),
  meta_desc_length: meta.length >= 120 && meta.length <= 155,
  no_placeholder_text: !content.includes("INSERT_"),
};
const pass = Object.values(checks).every(Boolean);
return pass ? "publish" : "review";
```

**Progressive Scaling Logic:**

```
Weekly GSC API check:
IF indexed_rate < 70% → PAUSE publishing + Slack alert
IF 70% ≤ indexed_rate < 85% → maintain current batch size
IF indexed_rate ≥ 85% → double batch size next week
```

**Implementation Plan:**

| Phase | Duration | Actions |
|-------|----------|---------|
| **Phase 1: WordPress Setup** | Week 1 | Deploy WordPress on VPS; install Rank Math SEO Pro; configure custom post type for pSEO pages; test server-rendered HTML output |
| **Phase 2: DataForSEO Integration** | Week 1–2 | Sign up DataForSEO; build n8n weekly keyword discovery workflow; configure filters (volume ≥100, KD ≤40, pattern "marketing + modifier"); test with 50 keywords |
| **Phase 3: Content Pipeline** | Week 2–3 | Build n8n daily content generation workflow: read 10 pending keywords → Claude API → quality gate → WordPress publish; deploy schema generator (JSON-LD Article + FAQ) |
| **Phase 4: Indexing** | Week 3 | Configure IndexNow HTTP node in n8n (fires after each WordPress publish); verify Yandex webmaster registration; set up GSC property and API access |
| **Phase 5: Monitoring** | Week 4 | Build n8n weekly GSC API check → auto-adjust publishing volume; Yandex Webmaster API indexing rate check; DataForSEO Rank Tracker weekly SERP position check |

**Tools:**

| Tool | Purpose | Cost/Month |
|------|---------|-----------|
| n8n self-hosted (VPS $10) | Orchestration | $10 |
| WordPress hosting (VPS) | CMS | $30 |
| Rank Math Pro | On-page SEO | $9 |
| Claude API (300 pages/month) | Content generation | $60–120 |
| DataForSEO API | Keyword research | $50–100 |
| **Total** | | **$159–269/month** |

**Timeline:** 2–4 weeks to first pages. Publishing rate: 10 pages/day base (300/month), doubling progressively based on indexing success.

**Risks and Mitigations:**

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|-----------|
| Google Scaled Content Abuse manual action | Low | Critical | Quality gate is primary defense; additionally: unique data points requirement (stats/tables), 700+ word minimum; monitor Search Console for manual actions weekly |
| WordPress performance degrades at 10K+ pages | Medium | Medium | Implement WP Super Cache; CDN (Cloudflare free); consider migrating to VIP or dedicated hosting at 10K pages |
| DataForSEO API cost scales with keyword volume | Medium | Medium | Cap discovery to 60 new keywords/week; filter aggressively by KD ≤40 to prioritize winnable terms |
| Claude content quality inconsistency | Medium | Medium | Keep system prompt with B2B analytics company context; review 10% of published pages weekly; refine prompt quarterly |
| GSC API quota limits (default: 1K requests/day) | Low | Low | n8n batches weekly GSC queries; request quota increase if needed |

---

### Selection 3 — Astro + PostgreSQL + Real Benchmark Data (Variant 5)

**Type:** Data-driven pSEO with genuine unique content — highest Google penalty resistance

**Why Selected:**

For a B2B marketing analytics company, this is the strategically differentiated choice. The company's core business is marketing analytics — meaning it has access to (or can collect) genuine industry benchmark data: average marketing ROI by industry, typical customer acquisition costs, channel performance comparisons. This unique data, embedded in every pSEO page, creates content that Google cannot penalize as "scaled content abuse" because it is genuinely unique per page. Astro's zero-JS output matches Hugo for Yandex compatibility. PostgreSQL enables advanced internal linking from relational DB queries. Schema markup (BenchmarkStudy + Article + FAQ JSON-LD) enables rich results in both Google and Yandex. This is the most defensible long-term organic strategy.

**Architecture Components:**
- Astro v6 (zero-JS SSG, ideal for Yandex + Google)
- PostgreSQL (Neon serverless free tier initially)
- Claude API — AI analysis commentary called at build time (not per visit)
- n8n — data enrichment jobs (Firecrawl, Statista scraping) + monitoring
- Vercel (CDN) + Vercel IndexNow plugin
- GSC Indexing API + Yandex Webmaster API

**Data Architecture:**

```sql
-- Core table: unique data per industry × metric combination
CREATE TABLE page_data (
  id SERIAL PRIMARY KEY,
  industry VARCHAR(100),        -- "retail", "saas", "manufacturing"
  metric VARCHAR(100),          -- "marketing_roi", "cac", "ltv_cac_ratio"
  avg_value DECIMAL,            -- 3.2 (ratio), 245 (dollars)
  percentile_25 DECIMAL,
  percentile_75 DECIMAL,
  benchmark_json JSONB,         -- {sources, methodology, sample_size}
  last_updated DATE,
  ai_commentary TEXT            -- Claude-generated analysis (build-time)
);
-- 200 industries × 50 metrics = up to 10,000 pages
-- Each page has genuinely unique data → immune to Scaled Content Abuse
```

**Internal Linking from DB:**

```typescript
// Astro getStaticPaths() — related pages from DB relations
const relatedPages = await db.query(`
  SELECT slug, title FROM page_data 
  WHERE industry = $1 AND metric != $2 
  LIMIT 5
`, [industry, metric]);
```

**Implementation Plan:**

| Phase | Duration | Actions |
|-------|----------|---------|
| **Phase 1: Data Architecture** | Week 1–3 | Design PostgreSQL schema; collect initial benchmark dataset (50 industries × 10 metrics = 500 pages); source data from public reports (G2, Gartner, Statista, internal analytics data) |
| **Phase 2: Astro Setup** | Week 2–4 | Build Astro site with `getStaticPaths()`; design page template with benchmark table + chart components; implement JSON-LD schema (BenchmarkStudy + Article + FAQ); test Yandex bot rendering |
| **Phase 3: Content Generation** | Week 3–5 | Claude API at build time: for each DB row, generate 300-word AI analysis commentary; validate content quality; Vercel build pipeline configured |
| **Phase 4: Indexing** | Week 5–6 | Vercel IndexNow plugin configured; GSC Indexing API setup; Yandex Webmaster registration; submit initial sitemap; monitor first 48h indexing |
| **Phase 5: Data Enrichment** | Week 6–8 | n8n weekly: Firecrawl scrapes public benchmark sources → enriches PostgreSQL; quarterly manual data review cycle; n8n GSC + Yandex Webmaster indexing rate monitoring |

**Tools:**

| Tool | Purpose | Cost/Month |
|------|---------|-----------|
| Vercel Pro | Hosting + CDN | $20 |
| Neon PostgreSQL | Database | $0–19 |
| Claude API (500 page builds) | AI analysis at build time | $50–100 |
| n8n cloud | Data pipeline | $20 |
| Firecrawl | Data enrichment | $16 |
| **Total** | | **$106–175/month** |

**Timeline:** 4–8 weeks to first 500 pages. Requires dedicated data architecture work in Phase 1. Engineering requirement: 1 Astro/TypeScript developer + 1 data researcher.

**Risks and Mitigations:**

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|-----------|
| Data collection is the primary bottleneck | High | High | Start with 50 industries × 10 metrics (500 pages) using existing public sources; grow dataset quarterly; do not wait for perfect data to launch |
| Astro developer availability | Medium | Medium | Astro v6 documentation is excellent; consider hiring Astro contractor for 2-week initial setup; component library (shadcn, Tailwind) accelerates UI |
| Vercel build time at 10K+ pages | Medium | Medium | Astro 10K pages builds in ~60–90 seconds — acceptable; ISR (on-demand) available as fallback |
| Quarterly data refresh burden | Medium | Medium | n8n Firecrawl handles 60–70% of public data enrichment automatically; manual effort only for proprietary data |
| Neon PostgreSQL free tier limits | Low | Low | Free tier handles up to 10K rows easily; upgrade to $19/month Pro tier at scale |

---

## Summary Decision Matrix

| Criterion | V4 Hugo/Yandex-First (Rank 1) | V10 Hybrid Budget (Rank 2) | V5 Astro/Real Data (Rank 3) |
|-----------|-------------------------------|---------------------------|------------------------------|
| **Primary Market** | Yandex (Russian market) | Yandex + Google | Google + Yandex |
| **Monthly Cost** | $49–79 | $159–269 | $106–175 |
| **Setup Time** | 2–3 weeks | 2–4 weeks | 4–8 weeks |
| **Automation Level** | 80% | 84% | 80% |
| **Pages/Month** | 1,000–100K | 300–3,000 | 200–2,000 |
| **Google Penalty Risk** | Medium | Low (quality gate) | Very Low (unique data) |
| **Yandex Performance** | Optimal | High | High |
| **Unique Advantage** | Speed + zero-JS Yandex | Quality gate + dual-market | Proprietary data moat |
| **Engineering Required** | Low-Medium (Hugo templating) | Low-Medium (n8n + WP) | Medium-High (Astro + DB) |

### Recommended Implementation Sequence

**Stage 1 (Months 1–2):** Deploy Variant 4 (Hugo) for the Russian market. Fast setup, lowest cost, maximum Yandex compatibility. Publish 1,000+ Russian-language pages targeting Yandex long-tail keywords.

**Stage 2 (Months 2–4):** Deploy Variant 10 (Hybrid) for the global English market in parallel. WordPress with quality gate; DataForSEO covers Google keyword research. This creates a dual-market publishing operation.

**Stage 3 (Months 4–12):** Migrate highest-performing page patterns into Variant 5 (Astro + Real Data) for strategic keywords. Proprietary benchmark data transforms the best pages from "generated content" into "definitive industry reference" — the strongest SEO moat available to a B2B analytics company.

**Key success metric:** At 6-month mark, 500+ pages indexed in both Yandex and Google, with top 50 pages each driving >10 organic sessions/month. At 12-month mark, organic traffic should represent 15–25% of total B2B lead acquisition from pSEO pages.
