# Impl-1: Hugo + Yandex-First Programmatic SEO Pipeline

**Rank 1 selection** from comparison matrix. Score: 7.74/10.

## What This Builds

A fully automated Russian-market-first programmatic SEO system:
- **Hugo** static site generator (zero-JS output for Yandex ranking)
- **n8n** workflow orchestrator (weekly content generation + Git push + deploy)
- **GigaChat API** (Sber) for Russian-language content generation
- **Claude API** fallback for English content
- **Yandex IndexNow API** for priority crawl queue submission
- **Yandex Webmaster API** for indexing monitoring

Target: 5,000–50,000 pages in Year 1 at $49–79/month.

## Architecture

```
data/
  industries.yaml   ← 200 Russian industry segments
  cities.yaml       ← 100 Russian cities  
  topics.yaml       ← 50 analytics topics
  ↓ cross-product = up to 1,000,000 potential pages

n8n weekly workflow:
  1. Read YAML rows where content is empty
  2. Call GigaChat API → Russian content
  3. Write back to YAML files
  4. Git commit + push
  5. Netlify deploy hook
  6. Yandex IndexNow submit (new URLs)
  7. Yandex Webmaster indexing rate check
```

## Directory Structure

```
impl-1/
├── README.md                    ← this file
├── .env.example                 ← all required env vars
├── docker-compose.yml           ← n8n + monitoring stack
├── hugo-site/                   ← Hugo site source
│   ├── config.toml
│   ├── data/
│   │   ├── industries.yaml
│   │   ├── cities.yaml
│   │   └── topics.yaml
│   ├── layouts/
│   │   ├── _default/
│   │   │   ├── baseof.html
│   │   │   └── single.html
│   │   ├── industry/
│   │   │   └── single.html
│   │   └── partials/
│   │       ├── head.html
│   │       ├── schema.html
│   │       └── breadcrumbs.html
│   └── static/
│       └── robots.txt
├── n8n-workflows/
│   ├── wf-content-generator.json    ← main content pipeline
│   ├── wf-indexnow-submit.json      ← Yandex IndexNow submission
│   └── wf-monitoring.json          ← weekly indexing monitor
├── scripts/
│   ├── setup.sh                 ← full setup script
│   ├── generate-data.ts         ← seed initial YAML data
│   ├── quality-gate.ts          ← content quality checks
│   └── sitemap-submit.ts        ← manual sitemap submission
└── schemas/
    └── page-data.sql            ← optional SQLite schema for >10K pages
```

## Quick Start

```bash
# 1. Clone and configure
cp .env.example .env
# Fill in API keys in .env

# 2. Run setup
chmod +x scripts/setup.sh
./scripts/setup.sh

# 3. Start n8n
docker-compose up -d

# 4. Access n8n UI
open http://localhost:5678
# Import workflows from n8n-workflows/

# 5. Build Hugo site locally
cd hugo-site
hugo server

# 6. Generate initial data (seed 100 cities × 10 topics)
cd ..
deno run -A scripts/generate-data.ts
```

## Phase Timeline

| Phase | Duration | Deliverable |
|-------|----------|-------------|
| 1. Hugo Setup | Week 1–2 | Zero-JS site building locally |
| 2. Content Pipeline | Week 2–4 | n8n → GigaChat → YAML loop working |
| 3. Deploy Pipeline | Week 3–4 | Git push → Netlify auto-deploy |
| 4. Indexing | Week 4–5 | Yandex IndexNow submitting new URLs |
| 5. Monitoring | Week 5–6 | Weekly traffic + indexing alerts |

## Cost

| Tool | Monthly Cost |
|------|-------------|
| Netlify Pro | $19 |
| n8n (VPS) | $10 |
| GigaChat API | $20–50 |
| Claude API (EN pages) | $15–30 |
| **Total** | **$49–79** |

## Key Technical Decisions

- **Zero JavaScript**: Hugo outputs pure HTML — optimal Yandex ranking signal
- **YAML data files in Git**: Full version history, rollback, team collaboration
- **GigaChat over generic LLMs**: Markedly better Russian-language content quality
- **IndexNow over sitemap polling**: Priority crawl queue (hours vs. weeks to index)
- **Quality gate in n8n**: Word count ≥500, uniqueness check before publish
