# Architecture Variants — Channel 07: SEO + AI Optimize

**Context:** B2B marketing analytics company. Markets: Russia (Yandex primary) + Global (Google secondary).  
**Goal:** Fully automated keyword research → content briefs → AI content generation → on-page optimization → technical SEO → publishing → GEO/AEO signals → analytics reporting.  
**Compiled:** April 2026

---

## Overview of 10 Variants

| # | Name | Automation Level | Cost/mo | Complexity | Best For |
|---|------|-----------------|---------|------------|----------|
| V1 | Minimal Manual-Assisted Pipeline | Low | $200–400 | Low | Solo SEO specialists starting automation |
| V2 | n8n Keyword-to-Brief Automation | Medium | $300–600 | Medium | Small teams, fast ROI on brief generation |
| V3 | Full n8n SEO Content Factory | High | $500–900 | High | Teams needing high-volume automated publishing |
| V4 | Multi-Agent Claude Assembly Line | Very High | $800–1,500 | High | Quality-first autonomous content at B2B scale |
| V5 | Programmatic SEO (pSEO) Engine | Very High | $600–1,200 | Very High | 1,000+ page pSEO landing page campaigns |
| V6 | GEO/AEO Citation Maximizer | High | $400–800 | Medium | AI search (ChatGPT/Perplexity) citation share |
| V7 | Dual-Market Yandex+Google Stack | High | $700–1,400 | High | Russia-first B2B with international reach |
| V8 | Technical SEO Sentinel + Content Loop | High | $500–1,000 | High | Technically mature sites needing continuous auditing |
| V9 | All-In-One SaaS Platform Stack | Medium-High | $1,000–2,000 | Low | Teams that prefer managed tools over custom pipelines |
| V10 | Hybrid Agent-Human Editorial System | Very High | $1,200–2,500 | Very High | Enterprise B2B needing scale + E-E-A-T brand safety |

---

## V1 — Minimal Manual-Assisted Pipeline

### Architecture Diagram

```
┌─────────────────────────────────────────────────────┐
│                   HUMAN OPERATOR                     │
│  (SEO Specialist, 10-15h/week)                       │
└──────────────────┬──────────────────────────────────┘
                   │
         ┌─────────▼─────────┐
         │  Semrush / Ahrefs  │  ← Keyword discovery
         │  (Manual Export)   │
         └─────────┬─────────┘
                   │
         ┌─────────▼─────────┐
         │   ChatGPT / Claude │  ← Brief + draft generation
         │   (Manual prompts) │     (copy-paste workflow)
         └─────────┬─────────┘
                   │
         ┌─────────▼─────────┐
         │   Surfer SEO /     │  ← On-page optimization score
         │   NeuronWriter     │     applied manually
         └─────────┬─────────┘
                   │
         ┌─────────▼─────────┐
         │  WordPress / CMS   │  ← Manual publish
         │  + Yoast SEO       │     schema via plugin
         └─────────┬─────────┘
                   │
         ┌─────────▼─────────┐
         │   Google Analytics │  ← Manual weekly review
         │   + Yandex Metrica │
         └───────────────────┘
```

### Tech Stack

| Layer | Tool | Cost |
|-------|------|------|
| Keyword research | Semrush Pro | $140/mo |
| Content generation | Claude / GPT-5-mini API | $20–50/mo |
| On-page optimization | Surfer SEO Basic | $79/mo |
| CMS + SEO plugin | WordPress + Yoast Premium | $99/yr |
| Analytics | GA4 + Yandex Metrica | Free |

### Data Flow

```
Keywords (manual CSV export)
  → Claude prompt (manual copy-paste)
  → Draft reviewed by human
  → Surfer score checked manually
  → Published to WordPress
  → Indexed via Search Console submission
```

### Automation Level: Low (20%)
Human handles: keyword selection, prompt engineering, brief finalization, fact-checking, final edit, publish decisions, Yandex-specific optimizations.

### Cost Estimate
$250–350/mo (tools) + 10–15h/week human time.

### Complexity: Low

### Pros
- Full human control over every piece
- Zero risk of algorithmic content penalties
- No infrastructure to maintain
- Excellent E-E-A-T signals (human-written)
- Works for Yandex (behavioral signals require genuine quality content)

### Cons
- Not scalable beyond 4–6 articles/month
- 15+ hours/week per person bottleneck
- No programmatic SEO capability
- No GEO/AEO optimization layer
- Cannot compete with teams running Level 3 automation (5–10× output)

### Best Suited For
Solo SEO specialist or a 2-person content team at an early-stage B2B analytics company that needs a quick win without infrastructure investment. Good starting point before committing to automation build-out.

---

## V2 — n8n Keyword-to-Brief Automation

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────┐
│              SCHEDULED TRIGGER (n8n, weekly)              │
└───────────────────────┬──────────────────────────────────┘
                        │
          ┌─────────────▼─────────────┐
          │   DataForSEO API           │  ← Keyword ideas + SERP data
          │   (Google + Yandex SERP)  │     for Russia + global
          └─────────────┬─────────────┘
                        │
          ┌─────────────▼─────────────┐
          │   Semrush API              │  ← Keyword volume, difficulty,
          │   (Russian DB included)    │     competitor gap analysis
          └─────────────┬─────────────┘
                        │
          ┌─────────────▼─────────────┐
          │   n8n: AI Node (Claude)    │  ← Generates structured SEO brief
          │   Brief Template Engine    │     (keyword + intent + structure
          │                            │      + semantic terms + GEO hints)
          └─────────────┬─────────────┘
                        │
          ┌─────────────▼─────────────┐
          │   Google Sheets /          │  ← Brief stored for human review
          │   Airtable                 │     and manual writing
          └─────────────┬─────────────┘
                        │
              [Human Writer reviews brief]
                        │
          ┌─────────────▼─────────────┐
          │   WordPress REST API       │  ← Human-written draft published
          │   + Yoast SEO              │     manually after brief approval
          └───────────────────────────┘
```

### Tech Stack

| Layer | Tool | Cost |
|-------|------|------|
| Workflow orchestration | n8n (self-hosted or Cloud) | $20–50/mo |
| SERP + keyword data | DataForSEO API | $50–150/mo |
| All-in-one SEO | Semrush Guru (API access) | $250/mo |
| Brief generation AI | Claude Sonnet API | $30–80/mo |
| Content database | Airtable | $20/mo |
| CMS | WordPress + Yoast | ~$10/mo |

### Data Flow

```
Seed keywords (Google Sheets input)
  → DataForSEO: SERP analysis for Google + Yandex
  → Semrush API: volume, difficulty, competitor gap
  → n8n merges data → Claude generates brief (JSON)
  → Brief stored in Airtable (review queue)
  → Human reviews, writes article from brief
  → Human publishes to WordPress
```

### Automation Level: Medium (45%)
Automated: keyword discovery, SERP pull, brief generation, data storage.  
Human: writing, fact-checking, Yandex-specific editorial review, publish.

### Cost Estimate
$380–550/mo (tools) + 6–8h/week human time.

### Complexity: Medium

### Pros
- Quick ROI — brief generation saves 3–4h per article
- DataForSEO supports Yandex SERP natively
- Fully auditable — briefs stored in Airtable
- Briefs include GEO/AEO formatting hints automatically
- Scales to 20–30 briefs/month without additional cost

### Cons
- Still requires skilled writers for final output
- No auto-publishing or end-to-end automation
- No technical SEO monitoring in the loop
- n8n self-hosted requires DevOps maintenance

### Best Suited For
B2B analytics content teams with 1–2 writers who want to 3× output by eliminating research/brief time. Ideal midpoint before full automation investment.

---

## V3 — Full n8n SEO Content Factory

### Architecture Diagram

```
┌────────────────────────────────────────────────────────────────┐
│    ORCHESTRATOR: n8n (Cloud, scheduled + webhook triggers)      │
└─────────────────────────────┬──────────────────────────────────┘
                              │
    ┌─────────────────────────▼────────────────────────────────┐
    │                  PHASE 1: KEYWORD DISCOVERY               │
    │  DataForSEO (Google+Yandex) + Semrush API + Wordstat API  │
    │  → AI clustering → priority scoring → queue in Airtable   │
    └─────────────────────────┬────────────────────────────────┘
                              │
    ┌─────────────────────────▼────────────────────────────────┐
    │                  PHASE 2: CONTENT BRIEF                   │
    │  SERP analysis → competitor content extraction            │
    │  → Claude: generate MVB (Minimum Viable Brief)            │
    │  → Includes: GEO answer-first hints + schema type         │
    └─────────────────────────┬────────────────────────────────┘
                              │
    ┌─────────────────────────▼────────────────────────────────┐
    │                  PHASE 3: AI CONTENT GENERATION           │
    │  Claude Sonnet → draft (2000-3000 words)                  │
    │  → Answer-first intro + Q&A sections + statistics         │
    │  → Internal link insertion (site URL map lookup)          │
    │  → Schema markup (JSON-LD): Article + FAQPage             │
    └─────────────────────────┬────────────────────────────────┘
                              │
    ┌─────────────────────────▼────────────────────────────────┐
    │                  PHASE 4: QUALITY GATE                    │
    │  [Telegram approval bot] → human reviews draft            │
    │  → APPROVE → continue │ REJECT → revision loop           │
    └─────────────────────────┬────────────────────────────────┘
                              │
    ┌─────────────────────────▼────────────────────────────────┐
    │                  PHASE 5: PUBLISHING                      │
    │  WordPress REST API: publish with meta + schema           │
    │  → IndexNow API (Google + Yandex) ping                    │
    │  → Yandex Webmaster API: manual URL add                   │
    │  → Google Search Console: URL inspection trigger          │
    └─────────────────────────┬────────────────────────────────┘
                              │
    ┌─────────────────────────▼────────────────────────────────┐
    │                  PHASE 6: ANALYTICS                       │
    │  GA4 + Search Console + Yandex Metrica                    │
    │  → n8n weekly report → Slack/Telegram                     │
    └──────────────────────────────────────────────────────────┘
```

### Tech Stack

| Layer | Tool | Cost |
|-------|------|------|
| Orchestration | n8n Cloud (Pro) | $50/mo |
| Keyword data | DataForSEO API | $100/mo |
| SEO platform | Semrush Business (API) | $500/mo |
| Yandex keywords | Yandex.Wordstat API | $0 (quota-based) |
| AI generation | Claude Sonnet API | $100–200/mo |
| Image generation | DALL-E 3 / GPT-image-1 | $30/mo |
| CMS | WordPress + Yoast Premium | $10/mo |
| Indexing | IndexNow (free) | $0 |
| Analytics | GA4 + Yandex Metrica | $0 |
| Notifications | Telegram Bot API | $0 |

### Data Flow

```
Seed keywords (Google Sheets) + competitor domains
  → DataForSEO: SERP + Yandex SERP pull
  → Semrush: gap analysis, volume, difficulty
  → n8n: cluster + score → priority queue
  → Claude: generate brief → generate draft
  → Telegram: human review gate
  → WordPress: publish + schema markup
  → IndexNow + Yandex Webmaster: ping indexing
  → GA4/Metrica: track ranking progression
  → n8n: weekly Telegram/Slack SEO report
```

### Automation Level: High (75%)
Automated: research, brief, draft, schema, internal links, image, publish, indexing ping, reporting.  
Human: Telegram approval gate, final editorial check, strategic keyword input monthly.

### Cost Estimate
$800–900/mo (tools) + 4–6h/week human review time.

### Complexity: High

### Pros
- 10–15 SEO articles/month automated end-to-end
- Dual Yandex + Google indexing pipeline
- GEO/AEO signals baked into every article (answer-first + schema)
- Human quality gate preserves E-E-A-T credibility
- Internal linking automation improves topical authority scores

### Cons
- Complex n8n workflow to maintain (~40+ nodes)
- Semrush Business plan expensive for small teams
- E-E-A-T signals still weak without proprietary data injection
- Yandex behavioral signals require human editorial quality check
- No AI visibility monitoring (Profound.com needed as add-on)

### Best Suited For
B2B analytics company with a content manager and technical person who can maintain the pipeline. Best for scaling to 15+ SEO articles/month with dual Yandex/Google market coverage.

---

## V4 — Multi-Agent Claude Assembly Line

### Architecture Diagram

```
┌────────────────────────────────────────────────────────────────────┐
│           ORCHESTRATION LAYER: Claude Agent SDK + n8n              │
└──────────────────────────────┬─────────────────────────────────────┘
                               │
         ┌─────────────────────▼──────────────────────────┐
         │             AGENT 1: RESEARCH AGENT              │
         │  Tools: DataForSEO MCP + Ahrefs API +            │
         │         Bright Data (Yandex SERP scrape)          │
         │  Output: Structured research JSON                 │
         │  (SERP landscape, top pages, entity map,          │
         │   questions from PAA, Yandex Related Queries)     │
         └─────────────────────┬──────────────────────────┘
                               │
         ┌─────────────────────▼──────────────────────────┐
         │              AGENT 2: BRIEF AGENT                │
         │  Input: Research JSON                            │
         │  Tools: Semrush Content Template API             │
         │  Output: Structured brief (JSON)                 │
         │  - Intent classification                         │
         │  - H2/H3 heading skeleton                        │
         │  - Semantic keyword list                         │
         │  - GEO: answer-first hint + stat targets         │
         │  - Schema type recommendation                    │
         └─────────────────────┬──────────────────────────┘
                               │
         ┌─────────────────────▼──────────────────────────┐
         │          AGENT 3: WRITING AGENT (per H2)         │
         │  Writes each H2 section independently           │
         │  Maintains brand voice document context          │
         │  Inserts statistics with source citations        │
         │  Uses answer-first structure for GEO             │
         │  Includes Q&A sections for AEO                   │
         └─────────────────────┬──────────────────────────┘
                               │
         ┌─────────────────────▼──────────────────────────┐
         │          AGENT 4: OPTIMIZATION AGENT             │
         │  On-page scoring (Surfer SEO API)               │
         │  Internal link insertion (site map index)        │
         │  Schema markup generation (JSON-LD)              │
         │  Meta title + description optimization           │
         │  Russian keyword density check (Yandex rules)    │
         └─────────────────────┬──────────────────────────┘
                               │
         ┌─────────────────────▼──────────────────────────┐
         │          AGENT 5: PUBLISHING AGENT               │
         │  WordPress REST API publish                      │
         │  IndexNow (Google + Bing + Yandex)               │
         │  Yandex Webmaster API URL add                    │
         │  Notify Telegram: published URL                  │
         └────────────────────────────────────────────────┘
```

### Tech Stack

| Layer | Tool | Cost |
|-------|------|------|
| Agent orchestration | Claude Agent SDK + n8n | $50/mo |
| AI model | Claude Sonnet 4.6 (claude-sonnet-4-6) | $150–300/mo |
| Research data | DataForSEO API (Google + Yandex) | $150/mo |
| Backlink intelligence | Ahrefs Standard API | $250/mo |
| Content templates | Semrush Content Template API | $250/mo |
| On-page scoring | Surfer SEO API | $79/mo |
| CMS publishing | WordPress REST API | $10/mo |
| Indexing | IndexNow + Yandex Webmaster API | $0 |
| Internal link index | Airtable (URL + anchor map) | $20/mo |
| Image generation | GPT-image-1 | $30/mo |

### Data Flow

```
Keyword input (weekly batch from Google Sheets)
  → Research Agent: SERP landscape, competitor content, PAA, Yandex queries
  → Brief Agent: structured brief with GEO signals
  → Writing Agent: parallel H2 section drafting
  → Optimization Agent: Surfer score + schema + internal links
  → Human gate: Telegram review (10min per article)
  → Publishing Agent: WordPress + IndexNow + Yandex Webmaster
  → Analytics: Metrica + GA4 + Search Console dashboard
```

### Automation Level: Very High (88%)
Automated: all 5 agent phases, publishing, indexing, reporting.  
Human: 10-min Telegram approval gate + monthly strategy review.

### Cost Estimate
$990–1,130/mo (tools) + 2h/week oversight.

### Complexity: High

### Pros
- True assembly-line SEO with specialized agents per task
- Best output quality of any automated approach (parallel H2 writing)
- Full Yandex + Google optimization in single pipeline
- GEO/AEO signals built into Writing Agent's system prompt
- Internal linking automation builds topical authority programmatically
- Scales to 20–30 articles/month

### Cons
- Claude Agent SDK adds engineering overhead vs simple n8n
- Surfer SEO API cost adds up at volume
- Risk of agent loop failures requiring monitoring
- E-E-A-T remains weaker than human-authored content
- Requires TypeScript/Python developer to maintain agents

### Best Suited For
A B2B analytics company with a developer resource and 1 content strategist. Optimal for competing in mid-difficulty keyword clusters where automation quality is sufficient and volume matters.

---

## V5 — Programmatic SEO (pSEO) Engine

### Architecture Diagram

```
┌────────────────────────────────────────────────────────────────┐
│              DATA LAYER (Structured Data Sources)               │
│  ┌─────────────┐  ┌──────────────┐  ┌────────────────────────┐ │
│  │ Internal DB │  │  Public Data │  │ Competitor Intelligence │ │
│  │ (analytics  │  │  (industry   │  │ (DataForSEO: SERP +    │ │
│  │  metrics,   │  │   benchmarks,│  │  keyword gap analysis) │ │
│  │  use cases) │  │   reports)   │  │                        │ │
│  └──────┬──────┘  └──────┬───────┘  └────────────┬───────────┘ │
└─────────┼────────────────┼──────────────────────────┼──────────┘
          └────────────────┴──────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────┐
│              TEMPLATE ENGINE (n8n + Jinja2 / Handlebars)        │
│  Pattern identification → Template design (H1, meta, schema)   │
│  → Claude: fill template variables with unique context          │
│  → Quality gate (AI scoring + sampling review)                  │
└───────────────────────────────────┬────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────┐
│              BULK PUBLISHING PIPELINE                            │
│  WordPress REST API (batch endpoint)                            │
│  → IndexNow bulk submit (up to 10,000 URLs/day)                 │
│  → Yandex Webmaster API (sitemap update + URL add)              │
│  → Internal link web: n8n cross-link injection pass             │
└───────────────────────────────────┬────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────┐
│              MONITORING LAYER                                    │
│  Screaming Frog Cloud (crawl health)                           │
│  GA4 + Search Console (ranking + traffic)                       │
│  Yandex Metrica + Yandex Webmaster (behavioral signals)         │
│  → n8n: automated ranking regression alerts                     │
└────────────────────────────────────────────────────────────────┘
```

### Tech Stack

| Layer | Tool | Cost |
|-------|------|------|
| Orchestration | n8n Cloud Pro | $50/mo |
| Keyword data | DataForSEO API (bulk) | $200/mo |
| AI generation | Claude Sonnet API (batch) | $200–400/mo |
| Template engine | Custom (Node.js / Handlebars) | Dev time |
| CMS | WordPress (custom batch API) | $20/mo |
| Crawling | Screaming Frog Cloud | $240/yr |
| Quality gate | Custom AI scoring (Claude) | Included |
| Indexing | IndexNow bulk | $0 |
| Analytics | GA4 + Yandex Metrica | $0 |

### Data Flow

```
Pattern analysis (target: "best [tool] for [use case]" type clusters)
  → DataForSEO: bulk keyword pull for all pattern variants
  → Template engine: generate HTML page for each variant
  → Claude: fill unique value-add content per variant
  → Quality gate: AI score + 5% sample human review
  → WordPress batch publish (500+ pages/week)
  → IndexNow bulk submit → sitemap update → Yandex Webmaster
  → Screaming Frog: crawl health weekly check
  → GA4: which pages gain traction → optimization cycle
```

### Automation Level: Very High (92%)
Automated: pattern generation, bulk publishing, indexing, monitoring.  
Human: pattern design (quarterly), 5% sample review, strategic pivots.

### Cost Estimate
$700–1,000/mo (tools) + dev investment for template build.

### Complexity: Very High

### Pros
- 200–500% organic traffic increase in first 6 months (documented benchmarks)
- Conversion rate 30–50% higher on long-tail specific pages
- Scales to thousands of pages with linear cost
- Yandex: IndexNow mandatory for dynamic content — built in
- Competitive moat through data-driven page inventory

### Cons
- Google Scaled Content Abuse policy risk if quality gates fail
- Requires unique data advantage (not just template variations)
- Yandex behavioral signals hard to game programmatically
- High initial engineering cost (3–6 weeks development)
- E-E-A-T signals extremely weak without human proof layer

### Best Suited For
B2B marketing analytics company with proprietary benchmark data, use-case matrices, or integrations data that can power unique page content at scale. Not suitable without a genuine data asset.

---

## V6 — GEO/AEO Citation Maximizer

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────┐
│               GEO/AEO SIGNAL OPTIMIZATION ENGINE              │
└──────────────────────────────┬───────────────────────────────┘
                               │
    ┌──────────────────────────▼─────────────────────────────┐
    │             PHASE 1: AI CITATION AUDIT                  │
    │  Profound.com / Brand24 / manual query sampling         │
    │  ChatGPT + Perplexity + Claude + Gemini citation check  │
    │  → Brand mention tracking across AI platforms           │
    │  → Competitor citation share analysis                   │
    └──────────────────────────┬─────────────────────────────┘
                               │
    ┌──────────────────────────▼─────────────────────────────┐
    │             PHASE 2: GEO-OPTIMIZED CONTENT CREATION     │
    │  Answer-first intro (direct answer in first 40-60 words)│
    │  Fact density: ≥1 statistic per 150-200 words           │
    │  Entity markup: named entities + schema                  │
    │  Q&A sections: 5+ explicitly formatted questions        │
    │  Citation anchors: link to authoritative external data  │
    │  "Safe to cite" authority indicators embedded           │
    └──────────────────────────┬─────────────────────────────┘
                               │
    ┌──────────────────────────▼─────────────────────────────┐
    │             PHASE 3: STRUCTURED DATA LAYER              │
    │  JSON-LD: Article + FAQPage + HowTo + Organization      │
    │  OpenGraph + Twitter Card                               │
    │  Author schema with credential markup                   │
    │  DateModified: automated monthly refresh signal         │
    └──────────────────────────┬─────────────────────────────┘
                               │
    ┌──────────────────────────▼─────────────────────────────┐
    │             PHASE 4: AI PLATFORM SUBMISSION             │
    │  IndexNow → ensures Google index (ChatGPT source)       │
    │  llms.txt: curated LLM-friendly content directory       │
    │  robots.txt: allow OAI-SearchBot, PerplexityBot         │
    │  Block GPTBot (training), allow retrieval bots          │
    └──────────────────────────┬─────────────────────────────┘
                               │
    ┌──────────────────────────▼─────────────────────────────┐
    │             PHASE 5: MEASUREMENT LOOP                   │
    │  Profound.com: weekly AI citation tracking              │
    │  Semrush AI Visibility Toolkit: ChatGPT/Perplexity      │
    │  Brand24: AI mention monitoring across platforms        │
    │  → n8n: auto-report to Slack/Telegram weekly            │
    └────────────────────────────────────────────────────────┘
```

### Tech Stack

| Layer | Tool | Cost |
|-------|------|------|
| AI citation tracking | Semrush AI Visibility Toolkit | $99/mo |
| Brand mention monitoring | Brand24 or Profound.com | $79–149/mo |
| AI content generation | Claude Sonnet API | $100/mo |
| Schema automation | n8n + custom JSON-LD templates | $20/mo |
| Indexing | IndexNow | $0 |
| CMS | WordPress + Yoast | $10/mo |
| Reporting | n8n → Telegram | $0 |

### Data Flow

```
Weekly: Profound.com citation audit → identify uncited topic clusters
  → Claude: generate GEO-optimized content with answer-first structure
  → Schema generator: Article + FAQPage + Organization JSON-LD
  → WordPress: publish + OAI-SearchBot allow in robots.txt
  → IndexNow: immediate indexing trigger
  → 30 days: Profound.com shows citation share change
  → Optimization: double down on cited content patterns
```

### Automation Level: High (70%)
Automated: citation tracking, content generation, schema, indexing.  
Human: strategic topic selection, expert insight injection, citation audit review.

### Cost Estimate
$300–400/mo (tools) + 4h/week human review.

### Complexity: Medium

### Pros
- Directly addresses the 527% YoY growth in AI-referred sessions
- AI-referred visitors convert at 4.4× standard organic — high ROI
- Low competition: only 16% of brands systematically track AI citation share
- Works in parallel with standard SEO (same content, different optimizations)
- Fast iteration loop: 4 weeks to see citation share movement

### Cons
- No Yandex equivalent (Yandex has its own AI but citation tracking immature)
- Profound.com pricing can escalate with coverage
- GEO optimization alone cannot replace strong domain authority
- ChatGPT uses Google's index — must win Google first
- E-E-A-T signals still required for AI model trust

### Best Suited For
B2B analytics company that wants to be cited in ChatGPT and Perplexity responses when prospects research marketing analytics topics. Particularly powerful for B2B where AI-referred visitors have high purchase intent.

---

## V7 — Dual-Market Yandex+Google Stack

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│                    DUAL-MARKET ORCHESTRATOR (n8n)                 │
└──────────────────────────────┬───────────────────────────────────┘
                               │
         ┌─────────────────────┴─────────────────────┐
         │                                           │
┌────────▼────────┐                         ┌────────▼────────┐
│   GOOGLE LANE   │                         │   YANDEX LANE   │
│                 │                         │                 │
│ DataForSEO      │                         │ Keys.so API     │
│ (Google SERP)   │                         │ (Runet keyword  │
│ Ahrefs API      │                         │  database)      │
│ Semrush (us/gb) │                         │ Topvisor API    │
│                 │                         │ (Yandex rank)   │
│ Keywords:       │                         │ Yandex.Wordstat  │
│ - English       │                         │                 │
│ - International │                         │ Keywords:       │
│                 │                         │ - Russian only  │
│ Content:        │                         │ - Runet-focused │
│ - English       │                         │                 │
│ - GEO/AEO       │                         │ Content:        │
│   signals       │                         │ - Russian prose │
│                 │                         │ - Behavioral    │
│                 │                         │   signals focus │
│                 │                         │ - Trust signals │
│                 │                         │   (rekvizity,   │
│                 │                         │   case studies) │
└────────┬────────┘                         └────────┬────────┘
         │                                           │
         └─────────────────────┬─────────────────────┘
                               │
┌──────────────────────────────▼───────────────────────────────────┐
│              SHARED CONTENT CORE (Claude Sonnet)                  │
│  Master brief → English draft → Russian adaptation               │
│  (not translation — rewrite for Yandex behavioral signals)        │
└──────────────────────────────┬───────────────────────────────────┘
                               │
         ┌─────────────────────┴─────────────────────┐
         │                                           │
┌────────▼────────┐                         ┌────────▼────────┐
│  GOOGLE PUBLISH │                         │ YANDEX PUBLISH  │
│  WordPress EN   │                         │ WordPress RU    │
│  IndexNow       │                         │ + IndexNow      │
│  Search Console │                         │ + Yandex        │
│                 │                         │   Webmaster API │
│                 │                         │ + Metrica       │
└─────────────────┘                         └─────────────────┘
```

### Tech Stack

| Layer | Tool | Cost |
|-------|------|------|
| Global keyword data | DataForSEO + Ahrefs Standard | $250/mo |
| Russian keyword data | Keys.so + Topvisor | $100/mo |
| Yandex rank tracking | SE Ranking (Yandex plan) | $44/mo |
| AI generation (EN) | Claude Sonnet API | $100/mo |
| AI generation (RU) | Claude Sonnet API (Russian prompts) or Gemini 2.5 Flash | $30–50/mo |
| Orchestration | n8n Cloud | $50/mo |
| CMS EN | WordPress EN instance | $10/mo |
| CMS RU | WordPress RU instance | $10/mo |
| Analytics | GA4 + Yandex Metrica + Webmaster | $0 |

### Data Flow

```
Seed keywords (EN + RU) →  Dual SERP analysis in parallel
  → Shared brief: core content + market-specific sections
  → Claude: English draft (GEO/AEO optimized)
  → Claude (RU prompts) or Gemini 2.5 Flash: Russian adaptation
    (NOT translation — rewritten for behavioral signals:
     1500+ words, technical depth, case studies, trust signals)
  → EN: WordPress EN + IndexNow + Search Console
  → RU: WordPress RU + IndexNow + Yandex Webmaster + Metrica
  → SE Ranking: dual market rank tracking dashboard
```

### Automation Level: High (75%)
Automated: dual market keyword research, brief generation, dual-language drafting, publishing, indexing, rank tracking.  
Human: Russian content quality check (behavioral signal compliance), strategic decisions.

### Cost Estimate
$620–700/mo (tools) + 5h/week human review.

### Complexity: High

### Pros
- Only variant with genuine Yandex-first content strategy
- Russian behavioral signals require dedicated Russian content (not translated)
- Keys.so API provides unmatched Runet competitive intelligence
- Claude Sonnet / Gemini 2.5 Flash for Russian: strong multilingual quality with proper prompting
- Covers both markets with separate optimization paths
- B2B leads from organic SEO in Russia cost less than Yandex Direct (documented)

### Cons
- Two separate content pipelines to maintain
- Russian market requires longer articles (1,500+ words) + trust signals (rekvizity)
- Western LLMs (Claude/Gemini) not natively trained on Yandex corpus; quality offset mitigated by explicit Russian prompting + human review
- Behavioral signals (dwell time, scroll) require genuinely useful content
- **Note:** AllPositions.ru is defunct (shut down November 2, 2024). If migrating from AllPositions, use Topvisor (supports project import) as the Yandex rank tracking replacement.
- No pSEO capability in this design

### Best Suited For
A B2B analytics company with genuine Russian-market presence that cannot rely on translated English content for Yandex. Essential for any Russian B2B business where organic search competes with Yandex Direct lead costs.

---

## V8 — Technical SEO Sentinel + Content Loop

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────┐
│            TECHNICAL SEO MONITORING LAYER                     │
│                                                              │
│  Screaming Frog Cloud (scheduled crawl: daily)              │
│  ┌─────────────────────────────────────────────────────┐    │
│  │ P0 Alerts: crawlability, indexability, canonical     │    │
│  │ P1 Alerts: Core Web Vitals regression, mobile issues │    │
│  │ P2 Alerts: schema errors, missing meta, redirect     │    │
│  │ P3 Alerts: AI bot governance, new URL anomalies      │    │
│  └──────────────────────────┬──────────────────────────┘    │
└─────────────────────────────┼────────────────────────────────┘
                              │ (alerts fire → n8n trigger)
┌─────────────────────────────▼────────────────────────────────┐
│            AUTO-FIX ENGINE (n8n + AI)                         │
│                                                              │
│  Alert type classification → fix action mapping              │
│  Missing meta → Claude generates optimized meta              │
│  Missing schema → JSON-LD auto-generated for URL type        │
│  Broken internal link → replacement anchor suggested         │
│  CWV regression → PageSpeed API diagnosis + recommendations  │
│  robots.txt: ensure OAI-SearchBot allowed                    │
│  → WordPress API: apply fixes via REST                       │
│  → Human notification (Telegram) for P0 issues              │
└─────────────────────────────┬────────────────────────────────┘
                              │
┌─────────────────────────────▼────────────────────────────────┐
│            CONTENT PERFORMANCE LOOP                           │
│                                                              │
│  Weekly: Search Console + Yandex Webmaster pull             │
│  → Identify: pages with impressions but low CTR             │
│  → Identify: pages ranking 5–15 (optimization opportunity)  │
│  → Claude: rewrite meta title + description for CTR         │
│  → Claude: add answer-first section to GEO-boost content    │
│  → Update published content via WordPress API               │
│  → IndexNow: trigger re-indexing of updated URLs            │
└─────────────────────────────┬────────────────────────────────┘
                              │
┌─────────────────────────────▼────────────────────────────────┐
│            SCHEMA + STRUCTURED DATA AUTOMATION               │
│                                                              │
│  Article → Article schema (auto-generated)                  │
│  FAQ sections → FAQPage schema (auto-generated)             │
│  How-To sections → HowTo schema (auto-generated)            │
│  Company pages → Organization schema (centrally maintained) │
│  → Schema validates via Google Rich Results Test API        │
│  → Invalid schema → auto-fix loop                           │
└──────────────────────────────────────────────────────────────┘
```

### Tech Stack

| Layer | Tool | Cost |
|-------|------|------|
| Technical crawler | Screaming Frog Cloud | $20/mo |
| Performance monitoring | PageSpeed API (Google) | $0 |
| Orchestration | n8n Cloud | $50/mo |
| Auto-fix AI | Claude Sonnet API | $50/mo |
| SEO platform | Search Console API + Yandex Webmaster | $0 |
| Schema validation | Google Rich Results Test API | $0 |
| CMS | WordPress REST API | $10/mo |
| Indexing | IndexNow | $0 |

### Data Flow

```
Daily: Screaming Frog crawl → alert classification
  → n8n: auto-fix routine for P1/P2 issues
  → Telegram: P0 issue alerts to human
Weekly: Search Console pull → ranking opportunity matrix
  → Claude: CTR-optimized meta rewrites for positions 5–15
  → Claude: GEO answer-first additions to target pages
  → WordPress API: update live content
  → IndexNow: re-crawl trigger
  → Schema validator: continuous quality check
```

### Automation Level: High (80%)
Automated: crawling, alert classification, P1/P2 fixes, schema generation, meta rewrites, content updates, indexing.  
Human: P0 emergency response, strategic audits quarterly.

### Cost Estimate
$130–150/mo (tools) + 2h/week human oversight.

### Complexity: High

### Pros
- Lowest cost per impact of any variant
- Continuous improvement on existing content vs only new content
- Schema automation compounds GEO/AEO citation signals over time
- Works in parallel with any content creation pipeline
- Core Web Vitals regression prevention protects Google rankings
- Yandex-specific: meta/schema improvements help behavioral signal context

### Cons
- Does not generate new content (needs pairing with content pipeline)
- Screaming Frog Cloud less powerful than on-premise for large sites
- P0 issues still require human response time
- No keyword research or competitive intelligence

### Best Suited For
B2B analytics company with an existing content library (50+ articles) that needs continuous optimization loop rather than only new content production. Best as an add-on layer to V2, V3, or V4.

---

## V9 — All-In-One SaaS Platform Stack

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│              PRIMARY PLATFORM: Search Atlas (OTTO SEO)           │
│                                                                  │
│  OTTO SEO Agent (autonomous AI agent):                          │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ → Technical SEO fixes (auto-deploy to WordPress)          │  │
│  │ → Content enhancement recommendations (auto-apply)        │  │
│  │ → Internal linking automation                             │  │
│  │ → Google Business Profile updates                         │  │
│  │ → Schema markup automation                                │  │
│  └──────────────────────────────────────────────────────────┘  │
│  Content Genius v3:                                             │
│  → Keyword → Brief → Article in <15 min                        │
│  → LLM Visibility Tool: AI search citation tracking            │
└──────────────────────────────┬──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│           SECONDARY: Semrush Guru (Russian DB)                   │
│                                                                  │
│  AI Visibility Toolkit ($99/mo add-on):                         │
│  → Brand tracking across ChatGPT, Gemini, Perplexity, Google AI │
│  ContentShake AI → auto-publish to WordPress                    │
│  Keyword data for Yandex/Russia                                 │
└──────────────────────────────┬──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│           TERTIARY: SE Ranking (Yandex rank tracking)           │
│           + Topvisor (Russian keyword tool)                      │
└──────────────────────────────┬──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│           CMS + ANALYTICS                                        │
│  WordPress (REST API connected to OTTO + ContentShake)           │
│  GA4 + Search Console + Yandex Metrica + Yandex Webmaster        │
└──────────────────────────────────────────────────────────────────┘
```

### Tech Stack

| Layer | Tool | Cost |
|-------|------|------|
| Autonomous SEO agent | Search Atlas Pro (OTTO SEO) | $399/mo |
| All-in-one SEO | Semrush Guru + AI Visibility | $349/mo |
| Russian rank tracking | SE Ranking | $44/mo |
| Russian keywords | Topvisor | $30/mo |
| CMS | WordPress | $10/mo |
| Analytics | GA4 + Yandex Metrica | $0 |

### Data Flow

```
OTTO SEO: connects to WordPress → autonomous audit + fix deploy
ContentShake AI: keyword → article → auto-publish to WordPress
Semrush AI Visibility: tracks ChatGPT/Perplexity brand citations
SE Ranking + Topvisor: Yandex rank + Russian keyword tracking
All data: unified Semrush dashboard + custom reports
```

### Automation Level: Medium-High (65%)
Automated: OTTO technical fixes, ContentShake article generation + publishing, AI citation tracking.  
Human: strategy input monthly, content quality review, Russian market tuning.

### Cost Estimate
$832/mo (tools, all-inclusive) + minimal human time.

### Complexity: Low

### Pros
- Minimal engineering required — all managed SaaS platforms
- OTTO SEO is 2025 Global Search Award winner (proven autonomous agent)
- Search Atlas Content Genius generates publication-ready articles in <15 min
- AI citation tracking built-in (Semrush AI Visibility Toolkit)
- SE Ranking + Topvisor = credible Yandex rank tracking
- Single vendor support relationship (Search Atlas)

### Cons
- No custom automation flexibility
- Semrush + Search Atlas overlap in some features (cost inefficiency)
- Russian content quality depends on external AI tools
- No proprietary data injection capability
- Vendor lock-in risk
- Expensive relative to capability vs custom n8n stack

### Best Suited For
B2B analytics company without a developer resource that needs a fast deployment path. Ideal for teams that want automation without building it. Best for testing automation ROI before investing in custom pipeline.

---

## V10 — Hybrid Agent-Human Editorial System

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────────┐
│                  STRATEGIC INPUT LAYER (Human Monthly)                │
│   SEO Director: keyword universe, topical authority map,             │
│   brand voice document, E-E-A-T evidence library, Yandex strategy   │
└─────────────────────────────────┬────────────────────────────────────┘
                                  │
┌─────────────────────────────────▼────────────────────────────────────┐
│           TIER 1: PILLAR CONTENT (Human-Led, 2x/month)               │
│                                                                      │
│  Human expert: writes core insight / unique data / methodology      │
│  AI: expands, formats, adds GEO signals, schema markup              │
│  Human: final review + fact-check                                   │
│  Output: 3,000–5,000 word authoritative pillar pages                │
│  E-E-A-T: very high (first-hand experience, proprietary data)       │
└─────────────────────────────────┬────────────────────────────────────┘
                                  │
┌─────────────────────────────────▼────────────────────────────────────┐
│           TIER 2: CLUSTER CONTENT (AI-Led, 8-12x/month)             │
│                                                                      │
│  [Research Agent] → [Brief Agent] → [Writing Agent] →               │
│  [Optimization Agent] → [Human: 15min Telegram review]              │
│  → [Publish Agent]                                                   │
│  Output: 1,500–2,500 word cluster articles linking to pillar        │
│  E-E-A-T: medium (AI written, human-reviewed, brand voice enforced) │
└─────────────────────────────────┬────────────────────────────────────┘
                                  │
┌─────────────────────────────────▼────────────────────────────────────┐
│           TIER 3: PROGRAMMATIC CONTENT (Fully Automated)             │
│                                                                      │
│  Template-based pages for long-tail patterns                        │
│  DataForSEO bulk keyword pull → Template engine →                   │
│  Claude fill → AI quality score → Batch publish                     │
│  Output: 500–1,000 word specific pages                              │
│  E-E-A-T: low (templates) — compensated by linking to T1/T2        │
└─────────────────────────────────┬────────────────────────────────────┘
                                  │
┌─────────────────────────────────▼────────────────────────────────────┐
│           CONTINUOUS LOOP: TECHNICAL SEO SENTINEL (V8)              │
│           + GEO/AEO CITATION TRACKER (V6)                           │
│           + DUAL-MARKET YANDEX PIPELINE (V7 elements)               │
└─────────────────────────────────┬────────────────────────────────────┘
                                  │
┌─────────────────────────────────▼────────────────────────────────────┐
│           MEASUREMENT LAYER                                           │
│  GA4 + Search Console + Yandex Metrica + Yandex Webmaster           │
│  Semrush AI Visibility (ChatGPT/Perplexity citation share)          │
│  CRM: organic → MQL → SQL → Revenue attribution                     │
│  Weekly Telegram report: ranking positions + AI citation share      │
└──────────────────────────────────────────────────────────────────────┘
```

### Tech Stack

| Layer | Tool | Cost |
|-------|------|------|
| Orchestration | n8n Cloud Pro | $50/mo |
| Research/data | DataForSEO API | $200/mo |
| SEO platform | Semrush Business (API) | $500/mo |
| Russian SEO | Keys.so + SE Ranking | $100/mo |
| AI orchestration | Claude Agent SDK (claude-sonnet-4-6) | $200–400/mo |
| On-page scoring | Surfer SEO API | $79/mo |
| AI citation tracking | Semrush AI Visibility | $99/mo |
| Technical crawler | Screaming Frog Cloud | $20/mo |
| CMS | WordPress (EN + RU) | $20/mo |
| Analytics | GA4 + Yandex Metrica | $0 |
| Revenue attribution | HubSpot CRM (organic → MQL) | $50/mo |
| Image generation | GPT-image-1 | $30/mo |

### Data Flow

```
Monthly: SEO Director defines pillar topics + keyword universe
Tier 1: Human writes pillar → AI expands + optimizes → Human approves
Tier 2: Agent pipeline (4-agent) → Telegram review (15min/article) → Publish
Tier 3: Template engine → batch generate → AI score → publish
Continuous: Tech sentinel monitors → auto-fixes P1/P2 issues
Continuous: GEO tracker → citation share report weekly
Dual-market: EN pipeline + RU adaptation pipeline in parallel
Weekly: Telegram report — rankings, AI citations, traffic, MQL attribution
```

### Automation Level: Very High (85%)
Automated: Tier 2 full pipeline, Tier 3 full pipeline, technical sentinel, GEO tracking, reporting.  
Human: Tier 1 expert writing (2x/month), monthly strategy, Telegram approval gates.

### Cost Estimate
$1,350–1,550/mo (tools) + 8–10h/week human time (mostly Tier 1 writing).

### Complexity: Very High

### Pros
- Best E-E-A-T architecture: Tier 1 human anchor lifts authority for all AI tiers
- Covers all content depths: pillar (3,000w) + cluster (2,000w) + pSEO (500w)
- Full GEO/AEO layer maximizes AI search citation share
- Dual-market (Google + Yandex) with genuine Russian adaptation
- Revenue attribution closes the loop to business outcomes
- Compound topical authority: pillar → cluster → pSEO internal link web
- Best long-term competitive moat of all 10 variants

### Cons
- Highest cost ($1,350–1,550/mo) of all variants
- Requires developer + content strategist + SEO director
- Complex to maintain (multiple parallel pipelines)
- Months to reach topical authority position
- Yandex pipeline still requires genuine Russian language expertise

### Best Suited For
A funded B2B analytics company with a dedicated content marketing team (3–4 people) targeting both Russian and global markets. Optimal for 12–18 month compounding content asset strategy where topical authority translates directly to pipeline generation.

---

## Selection Matrix

| Criterion | V1 | V2 | V3 | V4 | V5 | V6 | V7 | V8 | V9 | V10 |
|-----------|----|----|----|----|----|----|----|----|----|----|
| Yandex Support | ★★★★★ | ★★★ | ★★★★ | ★★★ | ★★ | ★ | ★★★★★ | ★★★ | ★★★★ | ★★★★★ |
| Google GEO/AEO | ★ | ★★ | ★★★ | ★★★★ | ★★ | ★★★★★ | ★★★ | ★★★★ | ★★★★ | ★★★★★ |
| Automation Level | ★ | ★★ | ★★★★ | ★★★★★ | ★★★★★ | ★★★★ | ★★★★ | ★★★★ | ★★★ | ★★★★★ |
| E-E-A-T Quality | ★★★★★ | ★★★★ | ★★★ | ★★★ | ★★ | ★★★ | ★★★ | ★★★ | ★★ | ★★★★★ |
| Cost Efficiency | ★★★★★ | ★★★★ | ★★★ | ★★ | ★★★★ | ★★★★★ | ★★★ | ★★★★★ | ★★ | ★★ |
| Time to Value | ★★★ | ★★★★ | ★★★ | ★★ | ★★ | ★★★★ | ★★ | ★★★★★ | ★★★★★ | ★ |
| Scale Ceiling | ★ | ★★ | ★★★★ | ★★★★ | ★★★★★ | ★★★ | ★★★★ | ★★★ | ★★★ | ★★★★★ |
| Eng. Required | None | Low | Medium | High | Very High | Low | Medium | Medium | None | Very High |

---

## Recommended Starting Point

For a B2B marketing analytics company targeting **Russia (primary) + Global (secondary)** with a small team:

1. **Start:** V2 (n8n Keyword-to-Brief) + V8 (Technical Sentinel) — Fast ROI, low risk
2. **Month 3:** Upgrade to V3 (Full n8n Content Factory) + V6 (GEO Tracker) — Add AI citation tracking
3. **Month 6:** Evolve to V7 (Dual-Market Stack) — Commit to genuine Yandex-first strategy
4. **Month 12:** Graduate to V10 (Hybrid Editorial System) — Full compound content engine

*Sources: All tools documented in reports 01–04. Research compiled April 2026.*
