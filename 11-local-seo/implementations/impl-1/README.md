# Impl-1: Full-Stack Hybrid Local SEO — Search Atlas OTTO + n8n Yandex + RocketData

**Rank 1 selection** from comparison matrix. Score: 8.22/10.

## What This Builds

The most comprehensive dual-market local SEO automation stack:
- **Search Atlas OTTO SEO** — autonomous Google Business Profile agent (posts, photos, Q&A, reviews)
- **n8n** — Yandex Business API orchestrator (reviews + posts in Russian via Claude)
- **RocketData** — NAP sync to 15+ Russian directories (Yandex, 2GIS, Zoon, Flamp, Yell.ru, Avito)
- **amoCRM + SMSC.ru** — 7-day post-deal review request pipeline via SMS
- **Telegram Bot** — Russian team alerts

## Architecture

```
Google Business Profile
  ├── Search Atlas OTTO (autonomous: posts, reviews, Q&A, photos)
  └── Rank tracking (Google + Yandex positions)

Yandex Business
  ├── n8n WF-1: daily review monitor → Claude RU response → auto-post
  └── n8n WF-2: 2×/week post publisher (Russian content)

Russian Directories (15+)
  └── RocketData: NAP sync (Yandex Maps, 2GIS, Zoon, Flamp, Yell.ru)

Review Generation
  └── amoCRM "Closed Won" → n8n 7-day delay → SMSC.ru SMS

Reporting
  └── n8n WF-3: weekly → Telegram digest + Google Sheets
```

## Automation Coverage

| Platform | Activity | Level | Owner |
|----------|---------|-------|-------|
| GBP | Posts | 95% | Search Atlas OTTO |
| GBP | Review responses | 90% | Search Atlas OTTO |
| GBP | Photos + Q&A | 90% | Search Atlas OTTO |
| Yandex Business | Review responses | 80% | n8n + Claude |
| Yandex Business | Post publishing | 85% | n8n + Claude |
| Russian dirs (15+) | NAP sync | 90% | RocketData |
| Review requests | CRM-triggered SMS | 90% | amoCRM + n8n + SMSC.ru |

## Directory Structure

```
impl-1/
├── README.md
├── .env.example
├── docker-compose.yml          ← n8n self-hosted
├── n8n-workflows/
│   ├── wf-1-yandex-review-monitor.json
│   ├── wf-2-yandex-post-publisher.json
│   ├── wf-3-weekly-report.json
│   └── wf-4-review-request-pipeline.json
├── scripts/
│   ├── setup.sh
│   ├── yandex-oauth.ts         ← Yandex Business API OAuth flow
│   ├── rocketdata-sync.ts      ← NAP data upload script
│   └── test-sms.ts             ← SMSC.ru SMS test
├── templates/
│   ├── yandex-post-ru.txt      ← Russian post templates
│   ├── review-response-ru.txt  ← Russian review response prompts
│   ├── sms-review-request.txt  ← SMS review request template
│   └── telegram-digest.txt     ← Weekly digest template
└── config/
    ├── business-profile.yaml   ← company NAP master data
    └── otto-settings.yaml      ← Search Atlas OTTO config reference
```

## Quick Start

```bash
# 1. Configure environment
cp .env.example .env
# Fill in all API keys

# 2. Start n8n
docker-compose up -d

# 3. Access n8n UI at http://localhost:5678
# Import all 4 workflows from n8n-workflows/

# 4. Set up Yandex OAuth
deno run -A scripts/yandex-oauth.ts

# 5. Sync NAP data to RocketData
deno run -A scripts/rocketdata-sync.ts

# 6. Test SMS pipeline
deno run -A scripts/test-sms.ts
```

## Phase Timeline

| Phase | Duration | Deliverable |
|-------|----------|-------------|
| 1. Google Foundation | Week 1–2 | Search Atlas OTTO posting autonomously |
| 2. Yandex n8n Layer | Week 2–4 | Automated Russian review responses |
| 3. Russian Directories | Week 3–5 | NAP synced to all 15+ directories |
| 4. Review Generation | Week 4–6 | SMS pipeline live with amoCRM |
| 5. Unified Reporting | Week 6 | Weekly Telegram digest active |

## Cost

| Tool | Monthly Cost |
|------|-------------|
| Search Atlas OTTO (Starter) | $199 |
| RocketData (1–3 locations) | $50–100 |
| n8n self-hosted (VPS) | $10 |
| Claude API | $25–50 |
| amoCRM | $15–50 |
| SMSC.ru SMS | $3–5 |
| **Total** | **$302–414** |

## Success Metrics

- **30-day**: GBP + Yandex posting 2×/week; all reviews responded within 24h
- **90-day**: Review count +50%; rating ≥4.5; Yandex Maps position improving
- **6-month**: Local search traffic ≥10% of inbound leads
