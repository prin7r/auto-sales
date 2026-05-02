# Impl-2: Technical SEO Sentinel + Content Loop

**Channel:** 07 — SEO + AI Content Optimization  
**Type:** Continuous technical optimization and content improvement  
**Score:** 7.35 (TOP 2)

## What This Builds

An always-on technical SEO automation layer that monitors your site daily, auto-fixes P1/P2 issues, rewrites meta tags for CTR improvement on pages at positions 5–15, and injects schema markup systematically across all published content.

No new content is required — V8 generates ROI from existing pages immediately. Screaming Frog Cloud crawls daily; n8n classifies alerts by priority and either auto-fixes or routes to Telegram. Claude generates optimized meta titles, descriptions, and answer-first intros. IndexNow triggers re-crawl of updated URLs. Schema automation (Article + FAQPage + HowTo + Organization JSON-LD) improves GEO citation eligibility in ChatGPT, Perplexity, and Google AI Overviews.

## Stack

| Layer | Tool |
|-------|------|
| Technical crawler | Screaming Frog Cloud |
| Performance monitoring | Google PageSpeed API |
| Orchestration | n8n (self-hosted via Docker) |
| Auto-fix AI | Claude Sonnet API |
| SEO data | Google Search Console API + Yandex Webmaster API |
| Schema validation | Google Rich Results Test API |
| CMS | WordPress REST API + Yoast SEO |
| Indexing ping | IndexNow |
| Alerts | Telegram Bot |

## Monthly Cost

| Item | Cost |
|------|------|
| Screaming Frog Cloud | $20 |
| n8n self-hosted (VPS) | $10 |
| Claude Sonnet API | $30–50 |
| WordPress hosting | $10 |
| Telegram Bot | $0 |
| PageSpeed API | $0 |
| Search Console API | $0 |
| Yandex Webmaster API | $0 |
| IndexNow | $0 |
| **Total** | **$70–90/mo** |

## Expected Results (Month 1–3)

- Technical issues resolved automatically: 80–95% of P1/P2 alerts
- CTR improvement from meta rewrites: +15–30% on optimized URLs
- Schema coverage: 100% of published content has Article + FAQPage schema
- GEO citation eligibility measurable increase by Month 2
- Organic traffic uplift from CTR improvement: +10–25% from existing rankings

## Directory Layout

```
impl-2/
├── README.md                          # this file
├── .env.example                       # all required env variables
├── docker-compose.yml                 # n8n + postgres stack
├── setup.sh                           # one-command setup
├── n8n/
│   └── workflow.json                  # complete n8n workflow (import this)
├── scripts/
│   ├── screaming_frog_monitor.py      # SF Cloud API poller + alert classifier
│   ├── meta_rewriter.py               # Claude-powered meta title/desc optimizer
│   ├── schema_injector.py             # JSON-LD schema auto-generator + injector
│   ├── content_performance_loop.py    # GSC positions 5-15 CTR optimizer
│   ├── indexnow_submitter.py          # IndexNow re-crawl trigger after updates
│   ├── yandex_webmaster.py            # Yandex Webmaster API integration
│   └── requirements.txt
├── schemas/
│   ├── article.json.j2                # Article JSON-LD Jinja2 template
│   ├── faqpage.json.j2                # FAQPage JSON-LD Jinja2 template
│   ├── howto.json.j2                  # HowTo JSON-LD Jinja2 template
│   └── organization.json.j2          # Organization JSON-LD Jinja2 template
├── config/
│   ├── alert_rules.yaml               # P0/P1/P2/P3 alert classification rules
│   └── schema_mapping.yaml            # URL pattern → schema type mapping
└── prompts/
    ├── meta_optimizer.txt             # Claude system prompt for meta rewrites
    ├── answer_first_intro.txt         # Claude prompt for GEO answer-first intro
    └── faq_extractor.txt              # Claude prompt to extract FAQ from content
```

## Quick Start

```bash
# 1. Configure environment
cp .env.example .env
nano .env  # fill in all API keys

# 2. Run setup (installs dependencies, validates connections)
chmod +x setup.sh
./setup.sh

# 3. Start n8n
docker compose up -d

# 4. Test Screaming Frog connection
cd scripts && pip install -r requirements.txt
python screaming_frog_monitor.py --test

# 5. Import n8n workflow
# Open http://localhost:5678
# Settings → Import from file → n8n/workflow.json

# 6. Test meta rewriter on a single URL
python meta_rewriter.py --url="https://your-site.com/sample-post" --dry-run
```

## Alert Priority System

| Priority | Trigger | Action |
|----------|---------|--------|
| P0 | Crawlability broken (robots.txt blocks, 5xx errors) | Human Telegram alert immediately |
| P1 | Core Web Vitals regression (LCP >4s, CLS >0.25) | PageSpeed diagnosis → Telegram with fix |
| P2 | Missing meta / missing schema / broken internal link | Auto-fix via Claude + WordPress API |
| P3 | AI bot governance (OAI-SearchBot, PerplexityBot config) | Log only, weekly review |

## Pipeline Flow

```
Daily 06:00 UTC — Screaming Frog Cloud Crawl
        │
        ▼
n8n: Alert Classifier
        │
        ├─► P0 → Telegram alert (human acts)
        ├─► P1 → PageSpeed API → detailed Telegram fix recommendation
        ├─► P2 → Claude auto-fix:
        │         - Missing meta → generate title + description
        │         - Missing schema → JSON-LD template auto-applied
        │         - Broken link → replacement suggestion in Telegram
        └─► P3 → Log only

Weekly 07:00 UTC Monday — Content Performance Loop
        │
        ├─► Search Console API: pull positions 5–15 with >100 impressions/month
        ├─► Yandex Webmaster API: pull Yandex positions 5–15
        ├─► Claude: rewrite meta title + description (CTR optimization)
        ├─► Claude: add answer-first intro (40–60 words for GEO)
        ├─► WordPress REST API: update published content in-place
        └─► IndexNow: trigger re-crawl of updated URLs

Weekly 08:00 UTC Monday — Schema Coverage Audit
        │
        ├─► Crawl all published URLs
        ├─► Classify by type (blog → Article, FAQ → FAQPage, etc.)
        ├─► Generate JSON-LD for missing schemas
        ├─► Google Rich Results Test API: validate
        └─► WordPress: inject via Yoast SEO API or post meta
```
