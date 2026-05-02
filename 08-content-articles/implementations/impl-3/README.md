# Implementation 3 — Repurposing Engine (One Core → Many Formats)

**Variant:** V7 — Repurposing Engine  
**Score:** 7.30 | Rank #3 in 08-Content Articles channel  
**Type:** Maximum distribution leverage — one article → 8+ published assets  
**Monthly Cost:** $189–219/mo  

---

## What This Implements

The highest-leverage, fastest-to-deploy content strategy. Takes any existing or new article and automatically generates and distributes 8+ content formats:

1. **LinkedIn post** (1,300 chars, scheduled via Buffer)
2. **Twitter/X thread** (10 tweets)
3. **Newsletter digest** (Beehiiv)
4. **Medium canonical** (SEO syndication)
5. **Telegram teaser** (stat card + link)
6. **Habr/VC.ru adaptation** (queued for 15-min human posting)
7. **SEO-expanded version** (WordPress, if original is thin)
8. **LinkedIn carousel brief** (text-based, 10 slides)

No new content creation required. Works on existing content library from Day 1.

---

## Directory Structure

```
impl-3/
├── README.md
├── .env.example
├── docker-compose.yml
├── setup.sh
├── workflows/
│   ├── 01-content-extraction.json     # Extract intelligence from article
│   ├── 02-format-generation.json      # Generate all 8 formats with Claude
│   ├── 03-distribution.json           # Publish to all platforms
│   ├── 04-habr-queue.json             # Airtable queue for manual Habr/VC.ru posting
│   └── 05-retroactive-batch.json      # Batch repurpose existing articles
├── scripts/
│   ├── content_extractor.py           # Extract arguments/stats/frameworks from article
│   ├── format_generator.py            # Generate all 8 output formats with Claude
│   ├── buffer_scheduler.py            # Schedule posts to Buffer (LinkedIn + Twitter)
│   ├── beehiiv_publisher.py           # Publish newsletter digest to Beehiiv
│   ├── medium_syndicator.py           # Publish canonical to Medium
│   └── requirements.txt
├── prompts/
│   ├── extractor_system.txt           # System prompt for content extraction
│   ├── linkedin_post.txt              # LinkedIn format prompt
│   ├── twitter_thread.txt             # Twitter/X thread format prompt
│   ├── newsletter_digest.txt          # Newsletter format prompt
│   ├── habr_adaptation.txt            # Habr/VC.ru adaptation prompt
│   └── telegram_teaser.txt            # Telegram card prompt
└── schema/
    ├── airtable_schema.json           # Airtable repurposing log schema
    └── init.sql                       # PostgreSQL tracking schema
```

---

## Quick Start

### Prerequisites

- Docker + Docker Compose
- Python 3.11+
- Buffer account (Business) + LinkedIn + Twitter connected
- Beehiiv account
- Medium account with API key
- Airtable account

### 1. Configure

```bash
cp .env.example .env
# Fill in all API keys
```

### 2. Start

```bash
docker-compose up -d
./setup.sh
```

### 3. Import n8n Workflows

Import all 5 workflows from `workflows/` in n8n. Activate:
- `01-content-extraction` (webhook trigger on WordPress publish)
- `05-retroactive-batch` (manual trigger for existing content)

### 4. Repurpose Your First Article

Option A — New article (automatic):
WordPress publish → webhook fires → pipeline starts automatically

Option B — Existing article (manual):
```bash
docker exec content-repurpose-scripts python /app/content_extractor.py \
  --url "https://yourdomain.com/your-article/" \
  --manual
```

---

## Architecture Flow

```
WordPress Publish Event (webhook)
    │
    ▼
[01] Content Extraction
    Firecrawl → fetch full article text
    Claude → extract:
      - 3 main arguments
      - 5-10 statistics with sources
      - 3 practical frameworks
      - 5 reader questions answered
      - 1 key contrarian insight
    → Store in Airtable + PostgreSQL
    │
    ▼
[02] Format Generation (parallel)
    Claude → LinkedIn post (1,300 chars, insight-focused)
    Claude → Twitter thread (10 tweets, data-focused)
    Claude → Newsletter digest (full read, 400-600 words)
    Claude → Habr/VC.ru adaptation (Russian, expert format)
    Claude → Telegram teaser (stat card + 2 sentences)
    Claude → LinkedIn carousel (10 slides text content)
    Claude → Medium canonical (lightly reformatted)
    → All stored in Airtable (status: "ready")
    │
    ▼
[03] Automated Distribution
    Buffer API → LinkedIn post + Twitter thread (Tue/Thu schedule)
    Beehiiv API → newsletter digest (next send date)
    Medium API → canonical article (canonical link preserved)
    Telegram Bot API → teaser card
    │
    ▼
[04] Manual Queue (Airtable)
    Habr/VC.ru adaptation → "ready to post" row
    Airtable sends reminder notification (2x/week)
    Human pastes to Habr.com / VC.ru (15 min each)
```

---

## Tool Stack & Costs

| Component | Tool | Monthly Cost |
|-----------|------|-------------|
| Repurposing AI | Claude Sonnet API | $50–80 |
| Orchestration | n8n Cloud | $20 |
| Social scheduling | Buffer Business | $50 |
| Newsletter | Beehiiv (Growing) | $39 |
| CMS | WordPress | $10 |
| Content tracking | Airtable | $20 |
| Article extraction | Firecrawl | $0 (100 free/mo) |
| **TOTAL** | | **$189–219/mo** |

---

## Expected Output (Month 1)

| Metric | Value |
|--------|-------|
| Existing articles repurposed | 10 |
| New assets generated per article | 6–8 |
| Total published assets | 60–80 |
| LinkedIn post impressions | 2,000–8,000 |
| Twitter/X thread reach | 500–2,000 |
| Newsletter open rate | 25–40% |
| Habr/VC.ru adapted posts | 4–6 |
| Human time required/week | 2 hours |

---

## Habr/VC.ru Manual Posting Process

There is no production API for Habr or VC.ru. The correct workflow:
1. AI generates article in Habr-compatible format (stored in Airtable)
2. Airtable sends reminder twice/week via n8n
3. Human logs into Habr.com, pastes formatted article (15 min)
4. Human marks row as "posted" in Airtable

This is the right trade-off — Habr's community reviews critically; posting speed matters less than quality.
