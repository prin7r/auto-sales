# Impl-2: SE Ranking + n8n — Yandex-Aware Local SEO Suite

**Channel:** 11 — Local SEO  
**Type:** Rank-tracking-first architecture — the only affordable platform with native Yandex rank tracking  
**Score:** 8.00 (TOP 2)

## What This Builds

The only affordable all-in-one local SEO architecture with **native Yandex rank tracking** — critical for a B2B marketing analytics company operating in Russia. SE Ranking tracks positions in both Google Maps and Yandex Maps. n8n automates Google Business Profile posting and review responses (EN), Yandex Business posting and review responses (RU via Claude), and weekly rank digest to the Russian team via Telegram.

At $100–125/month, this is 87% automation with genuine dual-market measurement — the best cost/value option for data-driven companies that need to know if Russian local SEO is working.

## Stack

| Layer | Tool |
|-------|------|
| Rank tracking (Google + Yandex) | SE Ranking ($65/mo) |
| Automation hub | n8n (self-hosted via Docker) |
| AI content (bilingual) | Claude API (claude-sonnet-4-6) |
| GBP posting + reviews | GBP API via n8n |
| Yandex Business reviews + posts | Yandex Business API via n8n HTTP |
| Russian team alerts | Telegram Bot |
| Dashboard | Google Sheets |

## Monthly Cost

| Item | Cost |
|------|------|
| SE Ranking (Essential plan) | $65 |
| n8n self-hosted (VPS) | $10 |
| Claude API | $25–50 |
| Telegram Bot | $0 |
| Google Sheets | $0 |
| **Total** | **$100–125/mo** |

## Automation Coverage

| Platform | Activity | Level | Owner |
|----------|---------|-------|-------|
| Google Business Profile | Posts (2×/week) | 90% | n8n + Claude |
| Google Business Profile | Review responses | 85% | n8n + Claude |
| Yandex Business | Posts (2×/week) | 80% | n8n + Claude RU |
| Yandex Business | Review responses | 80% | n8n + Claude RU |
| Rank tracking | Google + Yandex positions | 100% | SE Ranking API |
| Reporting | Weekly digest | 100% | n8n + Telegram |

## Directory Layout

```
impl-2/
├── README.md                                  # this file
├── .env.example                               # all required env variables
├── docker-compose.yml                         # n8n self-hosted
├── setup.sh                                   # one-command setup
├── n8n-workflows/
│   ├── wf-1-gbp-post-publisher.json           # GBP: 2×/week English post
│   ├── wf-2-yandex-post-publisher.json        # Yandex: 2×/week Russian post
│   ├── wf-3-review-monitor.json               # Daily: GBP + Yandex review check + respond
│   └── wf-4-weekly-rank-report.json           # Weekly SE Ranking API → Telegram digest
├── scripts/
│   ├── gbp_poster.py                          # Google Business Profile post publisher
│   ├── yandex_poster.py                       # Yandex Business API post publisher
│   ├── review_responder.py                    # Bilingual review monitor + auto-responder
│   ├── se_ranking_reporter.py                 # SE Ranking API rank pull + report
│   ├── yandex_oauth.py                        # Yandex OAuth2 flow helper
│   └── requirements.txt
├── templates/
│   ├── gbp-post-prompt.txt                    # Claude prompt: GBP English post
│   ├── yandex-post-prompt-ru.txt              # Claude prompt: Yandex Russian post
│   ├── review-response-en.txt                 # Claude prompt: English review response
│   ├── review-response-ru.txt                 # Claude prompt: Russian review response
│   └── telegram-rank-digest.txt              # Telegram weekly report template
└── config/
    ├── business-profile.yaml                  # Company NAP master data
    ├── posting-topics.yaml                    # Content topics for posts
    └── review-routing.yaml                    # Rating-based routing rules
```

## Quick Start

```bash
# 1. Configure environment
cp .env.example .env
nano .env  # fill in all API keys

# 2. Run setup
chmod +x setup.sh
./setup.sh

# 3. Set up Yandex OAuth (run once, saves token to .env)
cd scripts && python yandex_oauth.py

# 4. Test GBP connection
python gbp_poster.py --test

# 5. Test Yandex Business connection  
python yandex_poster.py --test

# 6. Start n8n
docker compose up -d

# 7. Import all 4 workflows from n8n-workflows/
# Open http://localhost:5678

# 8. Run first rank report manually
python se_ranking_reporter.py --preview
```

## Automation Workflows

```
WF-1: GBP Post Publisher (Tue + Fri 09:00 UTC)
Claude API (EN system prompt)
→ B2B analytics post content (300-400 words)
→ GBP API: publish post
→ Google Sheets: log

WF-2: Yandex Business Post Publisher (Mon + Thu 10:00 UTC)
Claude API (RU system prompt)
→ Russian B2B analytics post (200-300 words)
→ Yandex Business API: publish post
→ Google Sheets: log

WF-3: Review Monitor + Response (Daily 08:00 UTC)
GBP: new reviews → Claude EN response
  ├── 4-5★: auto-post response
  └── 1-3★: Telegram alert (human acts)
Yandex: new reviews → Claude RU response
  ├── 4-5★: auto-post response
  └── 1-3★: Telegram alert (human acts)

WF-4: Weekly Rank Report (Monday 07:00 UTC)
SE Ranking API → Google + Yandex positions for target keywords
→ Telegram: "Top movers: [keyword A] +3 on Yandex"
→ Google Sheets: position history log
```

## Success Metrics

- **30-day:** GBP + Yandex posting 2×/week automated; reviews responded within 24h
- **90-day:** SE Ranking shows first Yandex Maps keyword improvements; review count +30%
- **6-month:** Local search traffic from Yandex Maps + Google Maps ≥10% of inbound leads
