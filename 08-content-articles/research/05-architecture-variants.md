# Architecture Variants — Channel 08: Content Articles

**Context:** B2B marketing analytics company. Markets: Russia (VC.ru, Habr, Spark.ru, Dzen primary) + Global (Medium, LinkedIn Articles, Dev.to, Substack secondary).  
**Goal:** Fully automated research → writing → editing → multi-platform publishing → distribution → repurposing → analytics for expert B2B content articles.  
**Compiled:** April 2026

---

## Overview of 10 Variants

| # | Name | Automation Level | Cost/mo | Complexity | Best For |
|---|------|-----------------|---------|------------|----------|
| V1 | Human-First Editorial with AI Assist | Low | $100–200 | Low | Expert-led brand with E-E-A-T priority |
| V2 | AI Research + Human Write + Auto-Distribute | Medium | $200–400 | Medium | Quality-focused teams automating distribution |
| V3 | n8n Full Article Autopilot (WordPress-first) | High | $300–600 | High | Volume content for SEO-driven blog strategy |
| V4 | Multi-Agent Assembly Line (Claude-powered) | Very High | $600–1,000 | High | Expert-quality at scale, B2B analytics niche |
| V5 | Russian-First Multi-Platform Stack | High | $400–700 | High | Habr + VC.ru + Dzen as primary channels |
| V6 | Thought Leadership Machine | Medium | $300–500 | Medium | LinkedIn-first B2B authority building |
| V7 | Repurposing Engine (One Core → Many Formats) | High | $200–400 | Medium | Maximum reach per content investment |
| V8 | Newsletter-First Distribution System | High | $200–500 | Medium | Owned-channel compounding (email-first) |
| V9 | Full-Stack Content OS (Pipeline-Driven) | Very High | $800–1,500 | Very High | Content tied directly to revenue pipeline |
| V10 | Hybrid Editorial OS (Tiered Quality Architecture) | Very High | $1,000–2,000 | Very High | Full compound content program at scale |

---

## V1 — Human-First Editorial with AI Assist

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────┐
│              HUMAN EXPERT (Author / SEO Editor)           │
└──────────────────────────┬───────────────────────────────┘
                           │
            ┌──────────────▼─────────────┐
            │    TOPIC DISCOVERY          │
            │  BuzzSumo: trending topics │
            │  Perplexity: deep research │
            │  ChatGPT / Claude: outline │
            └──────────────┬─────────────┘
                           │
            ┌──────────────▼─────────────┐
            │    WRITING                  │
            │  Human writes in Notion    │
            │  Claude: paragraph assist  │
            │  Wordtune: tone polish     │
            └──────────────┬─────────────┘
                           │
            ┌──────────────▼─────────────┐
            │    MANUAL PUBLISHING        │
            │  WordPress (main blog)     │
            │  Manual copy → Habr        │
            │  Manual copy → VC.ru       │
            │  Manual copy → Medium      │
            └──────────────┬─────────────┘
                           │
            ┌──────────────▼─────────────┐
            │    SOCIAL PROMOTION         │
            │  Human posts LinkedIn excerpt │
            │  Manual Telegram share     │
            └────────────────────────────┘
```

### Tech Stack

| Layer | Tool | Cost |
|-------|------|------|
| Research | Perplexity AI Pro | $20/mo |
| Trending topics | BuzzSumo (basic) | $199/mo |
| Writing assistance | Claude / ChatGPT (manual) | $20/mo |
| Editing | Wordtune / QuillBot | $10/mo |
| CMS | Notion + WordPress | $10/mo |
| Publishing | Manual (Habr, VC.ru, Medium, LinkedIn) | $0 |

### Data Flow

```
Human identifies topic → Perplexity deep research (manual prompts)
  → Claude: outline suggestion → Human writes full draft
  → Human fact-checks + adds proprietary data
  → Human publishes to WordPress
  → Human copies to Habr / VC.ru / Medium (manual)
  → Human posts LinkedIn excerpt
```

### Automation Level: Low (15%)
Automated: none — AI is used as assistant tools, not autonomous pipeline.  
Human: 100% of research, writing, editing, publishing, distribution decisions.

### Cost Estimate
$260/mo (tools) + 15–20h/week human time.

### Complexity: Low

### Pros
- Highest E-E-A-T quality — genuinely human-authored content
- Best for Habr/VC.ru where expert community reads critically
- No automation failures or quality gate issues
- Brand voice perfectly preserved (human IS the brand)
- Thought leadership Tier 1 quality (Edelman-LinkedIn criteria: white space, vision, attribution)
- Zero technical maintenance

### Cons
- Maximum output: 2–4 articles/month per person
- Cannot compete with teams running 15+ articles/month
- Distribution is purely manual and time-intensive
- No systematic content calendar management
- Completely dependent on human expert availability

### Best Suited For
A founder, CTO, or VP Marketing at a B2B analytics company who writes personally as part of their brand. Where the personal credibility of the author IS the content marketing strategy. Essential as Tier 1 anchor for any hybrid system (V10).

---

## V2 — AI Research + Human Write + Auto-Distribute

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────┐
│       PHASE 1: AUTOMATED RESEARCH (n8n, weekly batch)         │
│                                                              │
│  BuzzSumo API → trending topics in marketing analytics niche │
│  Perplexity API → deep research per topic                    │
│  Claude → structured brief + outline                         │
│  → Airtable: brief queue (human review)                      │
└──────────────────────────────┬───────────────────────────────┘
                               │
                     [Human Picks Brief → Writes Article]
                               │
┌──────────────────────────────▼───────────────────────────────┐
│       PHASE 2: EDITING ASSIST (AI + Human)                    │
│                                                              │
│  Human draft → Claude: fact-check + tone polish suggestions  │
│  Human: final approval                                       │
│  Claude: generate meta title + description                   │
│  Claude: generate LinkedIn excerpt + Telegram teaser         │
└──────────────────────────────┬───────────────────────────────┘
                               │
┌──────────────────────────────▼───────────────────────────────┐
│       PHASE 3: AUTOMATED DISTRIBUTION (n8n)                   │
│                                                              │
│  WordPress REST API → publish main article                   │
│  Buffer API → LinkedIn post (optimized excerpt)              │
│  Buffer API → Twitter/X thread from article                  │
│  Telegram Bot API → teaser post to channel                   │
│  Beehiiv API → newsletter version                            │
│  Medium API → syndicate article (canonical to main blog)     │
│  → Google Sheets: content calendar log (date, URL, metrics)  │
└──────────────────────────────────────────────────────────────┘
```

### Tech Stack

| Layer | Tool | Cost |
|-------|------|------|
| Topic research | BuzzSumo API | $199/mo |
| Deep research | Perplexity Pro API | $20/mo |
| Brief generation | Claude Sonnet API | $20/mo |
| Content calendar | Airtable | $20/mo |
| Orchestration | n8n Cloud | $20/mo |
| Social scheduling | Buffer (Team) | $12/mo |
| Newsletter | Beehiiv (free tier) | $0 |
| CMS | WordPress | $10/mo |

### Data Flow

```
n8n: weekly BuzzSumo pull → trending topics →
  Perplexity: research brief per topic →
  Claude: structured outline + brief →
  Airtable: brief queue for human pick
Human: selects brief → writes article in Notion
  → Claude: polish + meta generation
  → n8n: distribute to WordPress + Buffer (LinkedIn/Twitter) +
          Telegram + Beehiiv + Medium
  → Google Sheets: log article URL + publish date
```

### Automation Level: Medium (45%)
Automated: research, brief generation, all distribution, newsletter, logging.  
Human: article selection, full writing, fact-checking, final approval before automation triggers.

### Cost Estimate
$300/mo (tools) + 8–10h/week human writing time.

### Complexity: Medium

### Pros
- Research phase saves 3–5h per article (highest time ROI)
- Distribution to 5+ platforms automated — zero manual copy-paste
- Human writing preserves Habr/VC.ru credibility (community reads critically)
- Newsletter automation compounds owned-channel reach
- Medium syndication builds global reach with canonical protection

### Cons
- Habr/VC.ru still need manual posting (no API)
- No Russian-market-specific research (BuzzSumo is Google-focused)
- Output ceiling: still limited by human writing capacity (4–6 articles/month)
- No content repurposing (no video, no infographics)

### Best Suited For
A B2B analytics company with 1–2 expert writers who want to maximize reach per article without infrastructure investment. Best first automation step before committing to AI-generated content.

---

## V3 — n8n Full Article Autopilot (WordPress-first)

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│              ORCHESTRATOR: n8n (Cloud, CRON weekly)               │
└─────────────────────────────────┬────────────────────────────────┘
                                  │
    ┌─────────────────────────────▼──────────────────────────────┐
    │                  TOPIC DISCOVERY                            │
    │  Google Trends API → trending queries in niche             │
    │  BuzzSumo API → social share trending topics               │
    │  Google Sheets: pre-loaded keyword queue                   │
    │  → Claude: select & prioritize top 3 for this week         │
    └─────────────────────────────┬──────────────────────────────┘
                                  │
    ┌─────────────────────────────▼──────────────────────────────┐
    │                  RESEARCH PHASE                             │
    │  Perplexity API → deep research with citations             │
    │  Firecrawl → competitor article extraction (Markdown)      │
    │  Google Trends: supporting data points                     │
    │  → Structured research bundle (JSON)                       │
    └─────────────────────────────┬──────────────────────────────┘
                                  │
    ┌─────────────────────────────▼──────────────────────────────┐
    │                  CONTENT GENERATION                         │
    │  Claude Sonnet: 1,500–2,500 word article                  │
    │  Brand voice system prompt: B2B analytics expert tone      │
    │  Includes: statistics, citations, practical examples       │
    │  GPT-image-1: featured image generation                    │
    └─────────────────────────────┬──────────────────────────────┘
                                  │
    ┌─────────────────────────────▼──────────────────────────────┐
    │                  QUALITY GATE                               │
    │  Telegram bot → human approval (approve/reject/edit)       │
    │  → APPROVE: proceed                                        │
    │  → REJECT: loop back to revision                           │
    └─────────────────────────────┬──────────────────────────────┘
                                  │
    ┌─────────────────────────────▼──────────────────────────────┐
    │                  PUBLISHING + DISTRIBUTION                  │
    │  WordPress REST API → publish with SEO meta                │
    │  Buffer: LinkedIn post (AI-generated excerpt)              │
    │  Buffer: Twitter/X thread                                  │
    │  Beehiiv API: newsletter version                           │
    │  Medium API: canonical syndication                         │
    │  Telegram Bot: channel teaser                              │
    │  Google Sheets: content log                                │
    └────────────────────────────────────────────────────────────┘
```

### Tech Stack

| Layer | Tool | Cost |
|-------|------|------|
| Orchestration | n8n Cloud (Pro) | $50/mo |
| Trend discovery | Google Trends API + BuzzSumo | $200/mo |
| Research | Perplexity Pro API | $20/mo |
| Competitor research | Firecrawl API | $16/mo |
| Content generation | Claude Sonnet API | $80–150/mo |
| Image generation | GPT-image-1 (OpenAI) | $20/mo |
| Content calendar | Airtable | $20/mo |
| Social scheduling | Buffer Team | $12/mo |
| Newsletter | Beehiiv | $0–39/mo |
| CMS | WordPress | $10/mo |

### Data Flow

```
CRON (weekly Monday) → Google Trends + BuzzSumo → Claude prioritizes topic
  → Perplexity: research bundle → Firecrawl: competitor content
  → Claude: write 2,000w article (brand voice enforced)
  → GPT-image-1: featured image
  → Telegram: human approval gate (10–15 min review)
  → WordPress: publish + SEO meta
  → Buffer: LinkedIn + Twitter/X
  → Beehiiv: newsletter
  → Medium: canonical syndication
  → Sheets: log entry
```

### Automation Level: High (78%)
Automated: research, writing, image, publishing, social distribution, newsletter, logging.  
Human: Telegram approval gate, monthly topic strategy.

### Cost Estimate
$400–530/mo (tools) + 3h/week oversight.

### Complexity: High

### Pros
- 8–12 articles/month with minimal human time
- Full multi-platform distribution automated
- Perplexity research + competitor analysis = factual grounding
- Firecrawl competitor analysis = content gap filling
- Brand voice system prompt prevents generic output
- Beehiiv newsletter builds owned channel automatically

### Cons
- No Habr/VC.ru integration (no reliable API)
- No Russian-language content variant
- Quality depends entirely on Claude + brand voice prompt quality
- E-E-A-T signals weaker than human-authored articles
- Medium API closed to new integrations (existing tokens only; no new tokens issued as of 2025–2026)

### Best Suited For
B2B analytics company targeting global English-language audience primarily. Blog + LinkedIn + newsletter strategy. Suitable when Habr/VC.ru is secondary and global reach is the primary growth lever.

---

## V4 — Multi-Agent Assembly Line (Claude-powered)

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│          ORCHESTRATION LAYER: Claude Agent SDK + n8n              │
└──────────────────────────────────┬───────────────────────────────┘
                                   │
    ┌──────────────────────────────▼───────────────────────────┐
    │              AGENT 1: INTELLIGENCE AGENT                  │
    │  Tools: Perplexity API, BuzzSumo API, Google Trends       │
    │  Task: identify top content opportunities this week       │
    │  Output: ranked topic brief with research context         │
    │          (trending angle, competitor gaps, target audience)│
    └──────────────────────────────┬───────────────────────────┘
                                   │
    ┌──────────────────────────────▼───────────────────────────┐
    │              AGENT 2: RESEARCH AGENT                      │
    │  Tools: Perplexity Deep Research, Firecrawl, Apify        │
    │  Task: comprehensive research on approved topic           │
    │  Output: structured research package                      │
    │  - Key claims + citations (5–10 authoritative sources)    │
    │  - Competitor content analysis (top 3 articles)           │
    │  - Original data angles (from company knowledge base)     │
    │  - Reader questions (Reddit, Habr comments, PAA)          │
    └──────────────────────────────┬───────────────────────────┘
                                   │
    ┌──────────────────────────────▼───────────────────────────┐
    │              AGENT 3: WRITING AGENT                       │
    │  Task: write full article per section (parallel H2s)     │
    │  System prompt: B2B analytics brand voice document       │
    │  Output: 2,000–4,000 word expert article                 │
    │  - Answer-first intro for AI visibility (GEO signal)     │
    │  - Expert analysis sections (not just summaries)         │
    │  - Practical frameworks with branded names               │
    │  - Statistics with source citations                       │
    │  - FAQs for AEO optimization                             │
    └──────────────────────────────┬───────────────────────────┘
                                   │
    ┌──────────────────────────────▼───────────────────────────┐
    │              AGENT 4: PLATFORM AGENT                      │
    │  Task: generate platform-specific variants                │
    │  - LinkedIn post (1,300 chars, hook + insight + CTA)     │
    │  - Habr/VC.ru adaptation (Russian, technical depth)      │
    │  - Twitter/X thread (10 tweets with data points)         │
    │  - Newsletter intro (300 words, email-optimized)         │
    │  - Telegram channel teaser (150 chars)                   │
    └──────────────────────────────┬───────────────────────────┘
                                   │
    [Telegram: Human review gate — 15 min per article]
                                   │
    ┌──────────────────────────────▼───────────────────────────┐
    │              AGENT 5: PUBLISHING AGENT                    │
    │  WordPress REST API → main blog publish                  │
    │  Buffer API → LinkedIn + Twitter scheduled               │
    │  Beehiiv API → newsletter send                           │
    │  Medium API → canonical syndication                      │
    │  Manual queue: Habr/VC.ru variants for human to post    │
    │  Telegram Bot → channel post                             │
    └──────────────────────────────────────────────────────────┘
```

### Tech Stack

| Layer | Tool | Cost |
|-------|------|------|
| Agent SDK | Claude Agent SDK (claude-sonnet-4-6) | $0 (API usage) |
| AI model | Claude Sonnet 4.6 | $150–300/mo |
| Intelligence | BuzzSumo API + Google Trends | $200/mo |
| Research | Perplexity Pro API | $20/mo |
| Scraping | Firecrawl + Apify | $32/mo |
| Orchestration | n8n Cloud Pro | $50/mo |
| Social distribution | Buffer (Business) | $50/mo |
| Newsletter | Beehiiv Scale | $39/mo |
| CMS | WordPress | $10/mo |
| Image generation | GPT-image-1 | $20/mo |
| Content database | Airtable | $20/mo |

### Data Flow

```
Monday: Intelligence Agent → top 3 topic opportunities ranked
  → Human approves topic (Telegram, 5 min)
  → Research Agent: deep research bundle (30 min async)
  → Writing Agent: parallel H2 section drafting
  → Platform Agent: 5 variant formats generated
  → Human: 15-min Telegram review of article + variants
  → Publishing Agent: WordPress + Buffer + Beehiiv + Medium + Telegram
  → Manual queue: Habr/VC.ru Russian variant for human posting
  → Analytics log: Airtable entry
```

### Automation Level: Very High (85%)
Automated: 4 of 5 agents fully autonomous, publishing to all automated platforms, analytics.  
Human: topic approval (5 min), article review gate (15 min), Habr/VC.ru manual posting.

### Cost Estimate
$590–720/mo (tools) + 2h/week oversight.

### Complexity: High

### Pros
- 12–20 articles/month at expert quality
- Platform variants eliminate reformatting labor entirely
- Research Agent grounds all content in facts + citations
- Brand voice enforced at Writing Agent system prompt level
- Habr/VC.ru variant pre-written for human to paste (highest quality channel preserved)
- GEO/AEO signals in every article (answer-first + FAQ sections)
- Best quality-to-automation ratio of content-focused variants

### Cons
- Claude Agent SDK requires TypeScript/Python developer to build and maintain
- Habr/VC.ru still requires human to post (no API)
- Russian adaptation quality depends on Claude prompt engineering + trust signal injection
- Agent loops can fail and require monitoring
- Building agents: 2–4 weeks engineering investment

### Best Suited For
B2B analytics company with one developer resource and a content strategist who approves. Optimal for teams targeting global LinkedIn + blog audience with Habr/VC.ru as a quality credibility channel.

---

## V5 — Russian-First Multi-Platform Stack

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│          RUSSIAN MARKET INTELLIGENCE LAYER                       │
│                                                                 │
│  Yandex.Wordstat → trending topics in Russian B2B niche        │
│  Keys.so API → competitor content analysis (Runet)             │
│  Habr + VC.ru: manual trend monitoring (weekly)                │
│  Spark.ru: business news monitoring                             │
│  → Topic brief (Russian focus, Runet-specific angles)          │
└──────────────────────────────┬──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│          CONTENT GENERATION (Russian-First)                      │
│                                                                 │
│  Claude API: Russian draft (analytical B2B quality)            │
│  Claude Sonnet: expert analysis layer + factual depth          │
│  Human expert: adds rekvizity, named case studies, industry    │
│                data specific to Russian market                  │
│  Length: 1,500–3,000 words (Yandex behavioral signal optimal)  │
└──────────────────────────────┬──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│          RUSSIAN PLATFORM DISTRIBUTION (n8n)                    │
│                                                                 │
│  WordPress RU → main Russian blog (relay for Dzen)             │
│  Яндекс Дзен (Yandex Zen): via WordPress → Dzen RSS feed       │
│  Telegram Bot API → company Telegram channel                   │
│  VK API → VKontakte company page                               │
│  Manual queue: Habr article (human posts manually)             │
│  Manual queue: VC.ru post (human posts manually)               │
│  Manual queue: Spark.ru article (human posts manually)         │
└──────────────────────────────┬──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│          GLOBAL SYNDICATION (Secondary)                          │
│                                                                 │
│  Claude: translate + adapt to English (not literal translation) │
│  WordPress EN → Medium → LinkedIn                              │
└──────────────────────────────────────────────────────────────────┘
```

### Tech Stack

| Layer | Tool | Cost |
|-------|------|------|
| Russian keyword research | Keys.so + Yandex.Wordstat | $57/mo |
| Orchestration | n8n Cloud | $20/mo |
| Russian AI writing + analysis | Claude API (subscription) | $0–50/mo |
| Social (RU) | VK API (n8n node) | $0 |
| Newsletter (RU) | Unisender (Russian email platform) | $20/mo |
| CMS RU | WordPress RU | $10/mo |
| Analytics | Yandex Metrica | $0 |

### Data Flow

```
Weekly: Yandex.Wordstat + Keys.so → Russian topic intelligence
  → Claude API: draft Russian article (1,500–3,000w) + expert analysis layer
  → Human: 20-min review + add trust signals (named clients, rekvizity)
  → n8n: publish WordPress RU → Dzen RSS feed sync
  → n8n: Telegram channel post + VK post
  → Manual: human posts to Habr + VC.ru + Spark.ru
  → Claude: adapt to English → WordPress EN → Medium → LinkedIn
  → Yandex Metrica: behavioral tracking (dwell time, scroll depth)
```

### Automation Level: High (65%)
Automated: topic research, writing draft, Dzen/Telegram/VK distribution, English adaptation.  
Human: trust signal injection (critical for Yandex behavioral factors), Habr/VC.ru/Spark.ru posting.

### Cost Estimate
$237/mo (tools) + 6h/week human time.

### Complexity: High

### Pros
- Only variant designed specifically for Runet content success
- Claude: strong analytical Russian quality; Gemini 2.5 Flash as free-tier overflow
- Dzen automation via RSS bridge builds Yandex ecosystem presence
- VK automation reaches B2B decision-makers in Russian professional groups
- Trust signal injection loop is unique to this architecture
- Behavioral signal optimization: 1,500+ words + technical depth = better Yandex ranking
- Very cost-efficient for Russian market coverage

### Cons
- Habr/VC.ru APIs not available — most important channels require manual posting
- Yandex Metrica behavioral signals require genuine content quality (cannot be gamed)
- Russian content quality review step still required (trust signal injection)
- Named case study requirement limits pure automation
- Global reach is secondary (English adaptation quality unverified)

### Best Suited For
A B2B analytics company with Russian clients where Habr and VC.ru readership are primary ICP channels. Ideal when Russian language thought leadership is the brand's core differentiator.

---

## V6 — Thought Leadership Machine

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│              INTELLIGENCE LAYER (Weekly)                         │
│                                                                 │
│  Perplexity Deep Research → industry trends + data              │
│  BuzzSumo → most shared content in marketing analytics niche   │
│  LinkedIn Social Listening (manual) → what ICP is discussing   │
│  Company data: internal analytics insights (proprietary angle) │
│  → Priority: topics where company has unique perspective        │
└──────────────────────────────┬──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│              THOUGHT LEADERSHIP CONTENT FRAMEWORK               │
│                                                                 │
│  Edelman-LinkedIn criteria applied:                             │
│  ✓ White space: unique perspective, not echo-chamber            │
│  ✓ Vision: where industry is heading + why                     │
│  ✓ Brevity: LinkedIn-optimized (1,000 words max)               │
│  ✓ Attribution: human expert byline always                     │
│                                                                 │
│  Human expert: writes core argument (300–500 words)            │
│  Claude: expands with data + framework naming + examples       │
│  Human: final review + signature additions                     │
└──────────────────────────────┬──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│              LINKEDIN-FIRST DISTRIBUTION                         │
│                                                                 │
│  LinkedIn Native Article → published by human (LinkedIn first) │
│  Buffer: 3-day LinkedIn posts derived from article:            │
│    Day 1: Hook stat                                            │
│    Day 3: Framework visual (text-based)                        │
│    Day 5: Q&A engagement post                                  │
│  Twitter/X: thread of 10 insights from article                 │
│  Newsletter (Beehiiv): article full text                       │
│  WordPress blog: SEO version (article expanded to 2,500 words) │
│  → Habr/VC.ru: premium pieces manually cross-posted           │
└──────────────────────────────────────────────────────────────────┘
```

### Tech Stack

| Layer | Tool | Cost |
|-------|------|------|
| Research | Perplexity Pro + BuzzSumo | $220/mo |
| Writing AI | Claude Sonnet API | $30/mo |
| Social scheduling | Buffer (Business) | $50/mo |
| Newsletter | Beehiiv (Growing) | $39/mo |
| CMS | WordPress | $10/mo |
| Orchestration | n8n (minimal) | $20/mo |

### Data Flow

```
Intelligence layer → identify white space topic this week
  → Human expert: writes core argument (300w)
  → Claude: expand to full article + data + framework
  → Human: review + polish + proprietary insight addition
  → Human: publish LinkedIn Native Article
  → Buffer: schedule 3 derived LinkedIn posts
  → Buffer: Twitter/X thread
  → Beehiiv: newsletter send
  → n8n: WordPress long-form version publish
  → Manual: Habr/VC.ru for best monthly pieces
```

### Automation Level: Medium (50%)
Automated: research discovery, content expansion, social scheduling, newsletter, blog publish.  
Human: core argument writing, LinkedIn native posting (algorithm rewards native), final approval.

### Cost Estimate
$370/mo (tools) + 5h/week human writing time.

### Complexity: Medium

### Pros
- Highest brand authority per article — Edelman-LinkedIn criteria met
- LinkedIn-first strategy: 84% of B2B marketers say LinkedIn delivers best value
- Newsletter + social + blog from single article = maximum reach
- Thought leadership SEO: 748% ROI over 3 years (documented benchmark)
- Habr/VC.ru cross-posting of best pieces maximizes credibility in Russian market
- Human expert credibility maintained throughout

### Cons
- Output ceiling: 4–6 LinkedIn articles/month (human writing bottleneck)
- Thought leadership requires genuine unique perspectives (cannot be fully automated)
- LinkedIn algorithm favors native posting — cannot fully automate without quality loss
- No programmatic SEO capability
- Dark funnel content (Slack/Discord/communities) is not automated here

### Best Suited For
A B2B analytics company where the CEO/VP Marketing is a recognized expert and the content strategy is built around their personal brand and LinkedIn audience. Optimal for demand generation through authority rather than volume.

---

## V7 — Repurposing Engine (One Core → Many Formats)

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    CORE CONTENT INPUT                            │
│  (Source: any existing article, webinar transcript,             │
│   podcast episode, internal report, case study)                 │
└──────────────────────────────┬──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│              REPURPOSING ORCHESTRATOR (n8n)                      │
│                                                                 │
│  Claude: analyze core content → extract:                        │
│  - 3 main arguments                                             │
│  - 5–10 key statistics                                         │
│  - 3 practical frameworks/lists                                 │
│  - 5 reader questions answered                                  │
└──────────────────────────────┬──────────────────────────────────┘
                               │
              ┌───────────────────────────────────┐
              │         FORMAT GENERATION          │
              │                                   │
    ┌─────────▼─────────┐           ┌─────────────▼─────────────┐
    │  TEXT FORMATS      │           │  VISUAL FORMATS           │
    │                   │           │                           │
    │ LinkedIn post     │           │ Twitter/X thread          │
    │ (1,300 chars)     │           │ (10 tweet cards)          │
    │                   │           │                           │
    │ Newsletter        │           │ Carousel concept          │
    │ digest version    │           │ (LinkedIn PDF)            │
    │                   │           │                           │
    │ Habr/VC.ru        │           │ Quote images              │
    │ adaptation (RU)   │           │ (for Instagram/Telegram)  │
    │                   │           │                           │
    │ Medium article    │           │ Infographic brief         │
    │ (canonical)       │           │ (→ designer)              │
    └─────────┬─────────┘           └─────────────┬─────────────┘
              └───────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│              AUTOMATED PUBLISHING                                │
│                                                                 │
│  Buffer API: LinkedIn + Twitter/X (scheduled optimal times)    │
│  Beehiiv API: newsletter digest                                │
│  WordPress API: SEO expanded blog version                      │
│  Medium API: canonical syndication                             │
│  Telegram Bot: quote/teaser posts                              │
│  Manual queue: Habr/VC.ru + LinkedIn carousel PDF              │
└──────────────────────────────────────────────────────────────────┘
```

### Tech Stack

| Layer | Tool | Cost |
|-------|------|------|
| Repurposing AI | Claude Sonnet API | $50–80/mo |
| Orchestration | n8n Cloud | $20/mo |
| Social scheduling | Buffer (Business) | $50/mo |
| Newsletter | Beehiiv | $0–39/mo |
| CMS | WordPress | $10/mo |
| Content tracking | Airtable | $20/mo |

### Data Flow

```
Trigger: new core content published (WordPress webhook)
  OR: manual upload of transcript/report to n8n
  → Claude: extract arguments + stats + frameworks + Q&A
  → Claude: generate 6 format variants simultaneously
  → Buffer: schedule LinkedIn + Twitter/X posts (Tue–Thu optimal)
  → Beehiiv: newsletter digest version
  → WordPress: SEO-expanded version (if not already SEO-optimized)
  → Telegram: quote cards
  → Manual queue: Habr/VC.ru + carousel brief for designer
  → Airtable: repurposing log (article → all derivatives)
```

### Automation Level: High (80%)
Automated: all format generation, scheduling, newsletter, blog expansion, Telegram.  
Human: carousel design (or canva-based), Habr/VC.ru posting, strategy for source content.

### Cost Estimate
$150–200/mo (tools) + 2h/week.

### Complexity: Medium

### Pros
- Highest leverage per article: one piece → 8+ published assets
- Lowest cost variant per content unit produced
- Solves the "90% creation, 10% distribution" failure mode (documented)
- Compounds existing content library (works retroactively)
- LinkedIn carousel + thread from existing articles captures new audiences
- Newsletter digest from existing content builds owned channel without writing overhead

### Cons
- Requires existing high-quality core content (not a content creation engine)
- No new content research or topic discovery
- Format variants can feel repetitive if same audience follows all channels
- Carousel design still manual (requires creative resource)
- Habr/VC.ru manual — most credible Russian channels still gated

### Best Suited For
B2B analytics company with an existing content library (12+ articles) that isn't being fully distributed. An immediate ROI layer that multiplies the reach of existing content before investing in new production.

---

## V8 — Newsletter-First Distribution System

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│              CONTENT INTELLIGENCE LAYER                          │
│  (same as V3/V4 — Perplexity + BuzzSumo + trends)               │
└──────────────────────────────┬──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│              NEWSLETTER-FIRST CONTENT PIPELINE                   │
│                                                                 │
│  Primary output: weekly B2B analytics newsletter (Beehiiv)     │
│  Structure:                                                     │
│  - Section 1: Industry insight (400w, human-written)           │
│  - Section 2: Tool/platform roundup (200w, AI-generated)       │
│  - Section 3: Data stat of the week (100w + visual)            │
│  - Section 4: Case study / client insight (200w, human)        │
│  - Section 5: Resources + links                                │
│                                                                 │
│  AI handles: Sections 2, 3, 5 generation                       │
│  Human handles: Sections 1, 4 (credibility anchors)            │
└──────────────────────────────┬──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│              NEWSLETTER → MULTI-CHANNEL WATERFALL               │
│                                                                 │
│  [Newsletter sent: Thursday]                                    │
│       │                                                         │
│       ├─→ LinkedIn post: key insight excerpt (Saturday)         │
│       │                                                         │
│       ├─→ Twitter/X: stat thread (Monday)                       │
│       │                                                         │
│       ├─→ Telegram: link + teaser (Thursday, same day)          │
│       │                                                         │
│       ├─→ Blog: newsletter → expanded SEO article (next week)   │
│       │                                                         │
│       └─→ Habr/VC.ru: best sections adapted (monthly)           │
└──────────────────────────────────────────────────────────────────┘
```

### Tech Stack

| Layer | Tool | Cost |
|-------|------|------|
| Newsletter platform | Beehiiv (Growing Plan) | $39/mo |
| Research | Perplexity Pro | $20/mo |
| AI writing (sections 2,3,5) | Claude Sonnet API | $30/mo |
| Social scheduling | Buffer | $12/mo |
| CMS | WordPress | $10/mo |
| Orchestration | n8n Cloud (minimal) | $20/mo |

### Data Flow

```
Weekly Thursday workflow:
  → AI generates sections 2, 3, 5 (tools + stats + resources)
  → Human writes sections 1, 4 (insight + case study)
  → Human: assemble + review in Beehiiv editor
  → Beehiiv: send to subscribers
  → n8n: triggered by Beehiiv webhook → RSS → Buffer queue:
      Saturday: LinkedIn excerpt
      Monday: Twitter/X stat thread
      Thursday+1: Telegram teaser
  → Monthly: Claude expands best edition → SEO blog post
  → Manual: best monthly edition adapted → Habr/VC.ru
```

### Automation Level: High (70%)
Automated: AI sections 2/3/5, all social scheduling, Telegram, blog expansion.  
Human: sections 1 + 4 writing, Beehiiv assembly, Habr/VC.ru monthly.

### Cost Estimate
$131/mo (tools) + 4h/week human writing time.

### Complexity: Medium

### Pros
- Newsletter is highest-ROI B2B owned channel (email converts at 4× social)
- Beehiiv 0% commission model + advanced analytics = best newsletter platform
- Compound growth: each edition grows subscriber list → next week more reach
- Newsletter → social → blog waterfall maximizes each edition's reach
- Low cost: $131/mo for full stack
- Human credibility anchors (sections 1+4) maintain expert positioning
- Habr/VC.ru monthly adapter extracts the best for Russian community

### Cons
- Newsletter audience grows slowly (months to critical mass)
- No high-volume SEO blog capability
- Habr/VC.ru not automated (most valuable Russian channels)
- Success depends on newsletter list growth strategy (acquisition not included)
- Cannot scale to 15+ content assets/month

### Best Suited For
B2B analytics company at an early stage that wants to build a compounding owned channel asset. Newsletters compound: 1,000 subscribers becomes 5,000 in 12 months with consistent quality. Best long-term ROI for small teams.

---

## V9 — Full-Stack Content OS (Pipeline-Driven)

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────────┐
│                 DEMAND INTELLIGENCE LAYER                             │
│  Intent signals: 6sense / Bombora (target account surging topics)   │
│  ICP mapping: which topics move pipeline (HubSpot CRM integration)  │
│  Editorial calendar: quarterly pipeline-aligned topic clusters       │
└─────────────────────────────────┬────────────────────────────────────┘
                                  │
┌─────────────────────────────────▼────────────────────────────────────┐
│                 CONTENT PRODUCTION LAYER (V4 Multi-Agent)            │
│  [Research Agent] → [Writing Agent] → [Platform Agent]              │
│  → Human approval gate (Telegram, 15 min)                           │
│  → [Publishing Agent]                                               │
└─────────────────────────────────┬────────────────────────────────────┘
                                  │
┌─────────────────────────────────▼────────────────────────────────────┐
│                 DISTRIBUTION LAYER                                    │
│  Primary: Blog + Newsletter (Beehiiv) + LinkedIn + Twitter/X        │
│  Russian: Dzen (auto) + Telegram + VK (auto) + Habr/VC.ru (manual)  │
│  Repurposing: V7 engine applied to every article                    │
└─────────────────────────────────┬────────────────────────────────────┘
                                  │
┌─────────────────────────────────▼────────────────────────────────────┐
│                 PERFORMANCE MEASUREMENT LAYER                         │
│  Content analytics: GA4 + LinkedIn Analytics + Beehiiv analytics    │
│  Pipeline attribution: UTM → HubSpot CRM → deal stage tracking     │
│  AI citation: Semrush AI Visibility → ChatGPT/Perplexity mentions   │
│  Russian: Yandex Metrica behavioral signals dashboard               │
│  Weekly: n8n automated performance report → Slack                   │
└─────────────────────────────────┬────────────────────────────────────┘
                                  │
┌─────────────────────────────────▼────────────────────────────────────┐
│                 FEEDBACK LOOP                                         │
│  Top-performing content → brief agent learns patterns               │
│  Pipeline-sourced topics → prioritized in next week's queue         │
│  AI citation share → GEO optimization loop                          │
└──────────────────────────────────────────────────────────────────────┘
```

### Tech Stack

| Layer | Tool | Cost |
|-------|------|------|
| Intent intelligence | Bombora Surge | $300/mo |
| Orchestration | n8n Cloud Pro | $50/mo |
| AI agents | Claude Agent SDK (claude-sonnet-4-6) | $200–400/mo |
| Research | Perplexity Pro + BuzzSumo | $220/mo |
| Social distribution | Buffer Business | $50/mo |
| Newsletter | Beehiiv Scale | $84/mo |
| CRM attribution | HubSpot (Starter) | $50/mo |
| AI citation | Semrush AI Visibility | $99/mo |
| Russian analytics | Yandex Metrica | $0 |
| CMS | WordPress (EN + RU) | $20/mo |

### Data Flow

```
Quarterly: intent data → pipeline-aligned editorial calendar
Weekly: ICP surging topics → Intelligence Agent picks topic
  → Research Agent: deep research bundle
  → Writing Agent: expert article (GEO-optimized)
  → Platform Agent: 6 format variants
  → Human: 15-min approval gate
  → Publishing Agent: all platforms
  → Repurposing engine: 2-week social drip from article
  → Measurement: UTM → HubSpot → pipeline attribution
  → Weekly: performance report → Slack
  → Feedback: top content patterns → brief template update
```

### Automation Level: Very High (87%)
Automated: intelligence, research, writing, all distribution, repurposing, measurement, reporting.  
Human: quarterly strategy, 15-min approval gates, Habr/VC.ru posting.

### Cost Estimate
$1,073–1,273/mo (tools) + 3h/week human time.

### Complexity: Very High

### Pros
- Revenue-attribution pipeline: content → pipeline → deals (56% of B2B marketers fail here)
- Intent data ensures every article topic aligns to active buyer research
- Complete global + Russian distribution automated
- Repurposing engine multiplies reach of every article
- AI citation tracking adds GEO optimization loop
- Measurement connects content to business outcomes directly

### Cons
- Bombora intent data is expensive for early-stage companies
- Requires HubSpot CRM integration (developer effort)
- Most complex architecture of all variants
- Habr/VC.ru still gated by manual posting requirement
- Months to prove pipeline attribution value

### Best Suited For
A growth-stage B2B analytics company (Series A+) with a dedicated marketing team, HubSpot CRM, and budget for intent data. Where content is explicitly a pipeline driver and attribution to revenue is required.

---

## V10 — Hybrid Editorial OS (Tiered Quality Architecture)

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────────┐
│              STRATEGIC LAYER (Monthly — Human)                        │
│  Content Director: ICP mapping, topical authority cluster design,   │
│  brand voice document, evidence library, Russian market priorities  │
└─────────────────────────────────┬────────────────────────────────────┘
                                  │
    ┌─────────────────────────────┴─────────────────────────────┐
    │                                                           │
┌───▼────────────────────────────────┐   ┌─────────────────────▼───────────────┐
│  TIER 1: PILLAR CONTENT            │   │  TIER 2: CLUSTER ARTICLES           │
│  (2x/month, Human-Led)             │   │  (8–12x/month, V4 Multi-Agent)      │
│                                    │   │                                     │
│  Human: core argument + data       │   │  Research → Write → Optimize        │
│  Claude: expand + framework name   │   │  → Human 15-min gate                │
│  Human: finalize                   │   │  → Publish all platforms            │
│                                    │   │                                     │
│  Format: 3,000–5,000 words         │   │  Format: 1,500–2,500 words          │
│  Published: Blog + Habr + VC.ru +  │   │  Published: Blog + LinkedIn +       │
│             LinkedIn + Newsletter  │   │             Twitter + Newsletter     │
│                                    │   │                                     │
│  E-E-A-T: Very High                │   │  E-E-A-T: Medium-High               │
└───────────────────────────────────┘   └─────────────────────────────────────┘
                                  │
┌─────────────────────────────────▼────────────────────────────────────┐
│  TIER 3: REPURPOSING ENGINE (V7 — Applied to All Tiers)             │
│  Every Tier 1 + 2 article → 6+ derived assets (social + newsletter) │
└─────────────────────────────────┬────────────────────────────────────┘
                                  │
┌─────────────────────────────────▼────────────────────────────────────┐
│  RUSSIAN MARKET LAYER (V5 elements)                                  │
│  Claude API: Russian adaptations for Tier 1 pillar pieces           │
│  Dzen auto-sync + VK auto-post + Telegram channel                   │
│  Manual: Habr + VC.ru for Tier 1 (maximum human quality control)    │
└─────────────────────────────────┬────────────────────────────────────┘
                                  │
┌─────────────────────────────────▼────────────────────────────────────┐
│  MEASUREMENT + OPTIMIZATION LAYER                                    │
│  GA4 + LinkedIn Analytics + Yandex Metrica                          │
│  Beehiiv analytics (open rate, click rate, growth)                  │
│  HubSpot CRM: content → pipeline attribution                        │
│  Semrush AI Visibility: citation share in ChatGPT/Perplexity        │
│  n8n: weekly automated dashboard → Slack                            │
└──────────────────────────────────────────────────────────────────────┘
```

### Tech Stack

| Layer | Tool | Cost |
|-------|------|------|
| Orchestration | n8n Cloud Pro | $50/mo |
| Agent AI | Claude Agent SDK (claude-sonnet-4-6) | $200–400/mo |
| Research | Perplexity Pro + BuzzSumo | $220/mo |
| Russian AI | Claude API (included in Agent AI) | $0 marginal |
| Russian keywords | Keys.so | $57/mo |
| Social distribution | Buffer Business | $50/mo |
| Newsletter | Beehiiv Scale | $84/mo |
| CMS | WordPress EN + RU | $20/mo |
| CRM attribution | HubSpot | $50/mo |
| AI citation | Semrush AI Visibility | $99/mo |
| Analytics | GA4 + Yandex Metrica | $0 |

### Data Flow

```
Monthly: Content Director defines Tier 1 topics + cluster map
Tier 1 (2x/month):
  Human: core argument draft
  → Claude: expand to pillar article (3,000–5,000w)
  → Human: finalize + add proprietary data
  → Publish: Blog + Habr (manual) + VC.ru (manual) + Newsletter + LinkedIn
  → Claude API: Russian adaptation → Dzen + VK + Telegram
Tier 2 (10x/month):
  Research Agent → Writing Agent → Platform Agent
  → Human 15-min Telegram gate
  → Publishing Agent: all automated platforms
Tier 3 (continuous):
  Every published article → Repurposing Engine
  → 6+ derived social assets scheduled via Buffer
  → Monthly: best Tier 2 adapted to Habr/VC.ru format
Measurement (weekly):
  n8n: pull all analytics → consolidated Slack report
  Semrush: AI citation share delta
  HubSpot: pipeline influenced by content
```

### Automation Level: Very High (85%)
Automated: Tier 2 full pipeline, Tier 3 repurposing engine, Russian distribution (Dzen/VK/Telegram), all analytics.  
Human: Tier 1 writing (2x/month), Habr/VC.ru manual posting, strategy.

### Cost Estimate
$880–1,080/mo (tools) + 8–10h/week (primarily Tier 1 writing).

### Complexity: Very High

### Pros
- Best compound strategy: Tier 1 E-E-A-T anchor lifts Tier 2/3 credibility
- Full global + Russian market coverage in single architecture
- Repurposing engine compounds every article into 6+ assets automatically
- Revenue attribution loop (HubSpot) proves content business value
- AI citation tracking (Semrush) builds GEO presence over time
- Newsletter builds owned channel asset independently of algorithm changes
- Habr/VC.ru Tier 1 presence builds maximum Russian B2B credibility
- Covers demand generation (Tier 1) + SEO (Tier 2) + long-tail (Tier 3) simultaneously

### Cons
- Highest cost ($880–1,080/mo) requires team commitment
- Requires Content Director + developer + content writers
- Habr/VC.ru still manual — most important Russian credibility channel not fully automated
- 3–6 months to see compound growth effects
- Russian adaptation quality requires human review (trust signal injection)

### Best Suited For
A funded B2B marketing analytics company (growth stage) with a 3–4 person marketing team targeting both Russian and global markets. Where content is the primary demand generation and brand-building mechanism. Optimal 12-month investment with compounding returns.

---

## Selection Matrix

| Criterion | V1 | V2 | V3 | V4 | V5 | V6 | V7 | V8 | V9 | V10 |
|-----------|----|----|----|----|----|----|----|----|----|----|
| Russian Market (Habr/VC.ru) | ★★★ | ★★ | ★★ | ★★★ | ★★★★★ | ★★★ | ★★★ | ★★ | ★★★★ | ★★★★★ |
| E-E-A-T / Expert Quality | ★★★★★ | ★★★★ | ★★★ | ★★★ | ★★★★ | ★★★★★ | ★★★ | ★★★★ | ★★★ | ★★★★★ |
| Content Volume | ★ | ★★ | ★★★★ | ★★★★★ | ★★★ | ★★ | ★★★★ | ★★ | ★★★★★ | ★★★★★ |
| Distribution Reach | ★ | ★★★ | ★★★★ | ★★★★★ | ★★★★ | ★★★★ | ★★★★★ | ★★★ | ★★★★★ | ★★★★★ |
| Revenue Attribution | ★ | ★★ | ★★ | ★★★ | ★★ | ★★★ | ★★ | ★★ | ★★★★★ | ★★★★ |
| Automation Level | ★ | ★★ | ★★★★ | ★★★★★ | ★★★ | ★★ | ★★★★ | ★★★ | ★★★★★ | ★★★★★ |
| Cost Efficiency | ★★★★★ | ★★★★ | ★★★★ | ★★★ | ★★★★★ | ★★★★ | ★★★★★ | ★★★★★ | ★★ | ★★★ |
| Engineering Required | None | Low | Medium | High | Medium | Low | Low | Low | Very High | Very High |
| LinkedIn Thought Leadership | ★★★ | ★★★ | ★★★ | ★★★★ | ★★ | ★★★★★ | ★★★★ | ★★★ | ★★★★ | ★★★★★ |

---

## Recommended Sequencing

For a B2B marketing analytics company targeting **Russia (primary) + Global (secondary)**:

**Phase 1 — Foundation (Month 1–2):** V7 (Repurposing Engine) + V8 (Newsletter) — Maximum leverage on any existing content; start building owned channel immediately.

**Phase 2 — Production Scale (Month 3–5):** Add V3 (Full Article Autopilot) for global content volume; Add V5 (Russian-First Stack) for Yandex + Habr/VC.ru presence.

**Phase 3 — Quality Elevation (Month 6–9):** Migrate V3 → V4 (Multi-Agent Assembly Line) for better quality at scale; Add V6 (Thought Leadership) for executive LinkedIn presence.

**Phase 4 — Full OS (Month 10–12):** Graduate to V10 (Hybrid Editorial OS) — the compound architecture combining all tiers with measurement connecting to pipeline.

---

## Key Decisions for Habr/VC.ru

No production API exists for Habr or VC.ru. All architectures requiring Habr/VC.ru publishing use one of two patterns:

1. **Manual queue pattern** (V2–V10): AI generates the article in Habr format, stores in Airtable as "ready to post," human logs in and pastes 1–2× per week (15 min).
2. **Browser automation** (advanced, fragile): Playwright-based posting robot — possible but brittle, risks account ban, not recommended for production.

The recommended approach is pattern #1. Habr and VC.ru are community-reviewed platforms where posting quality matters more than posting speed. A human touch on publishing (without generating the content) is the optimal trade-off.

---

*Sources: All tools documented in reports 01–04. Research compiled April 2026.*
