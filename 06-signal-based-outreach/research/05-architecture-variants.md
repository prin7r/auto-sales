# Signal-Based Outreach: 10 Architecture Variants

**Channel:** 06 — Signal-Based Outreach  
**Context:** B2B marketing analytics company, Russia-primary + Global  
**Date:** April 2026  
**Research basis:** Reports 01–04 (tools, libraries, templates, guides)

---

## What is Signal-Based Outreach?

Signal-based outreach is prospecting triggered by behavioral or contextual events — not by a static list. A "signal" can be: a company raising funding, a prospect visiting your pricing page, a buyer changing jobs, a competitor losing market share, a company posting a hiring ad for roles your product solves, or a website tech stack change. Teams acting on signals within 24 hours see **15–25% reply rates** vs. 3–5% for generic cold outreach.

Signal types hierarchy (highest to lowest conversion):
1. First-party signals: website visits, pricing page, demo requests
2. Champion signals: past customer changed jobs → reach out at new company
3. Funding signals: Series A/B/C closed → has budget, deploy-now pressure
4. Hiring signals: hiring for roles related to your product
5. Technology signals: adopted or dropped a competitor's tool
6. Third-party intent: researching your category on G2, Bombora, TechTarget

---

## Quick Comparison Matrix

| # | Name | Signal Types | Automation | Cost/mo | Complexity | Best For |
|---|------|-------------|-----------|---------|------------|---------|
| 1 | Website Visitor Engine | 1st-party (website) | High | $50–150 | Low | Inbound-heavy companies |
| 2 | Funding Signal Pipeline | Funding events | High | $150–350 | Medium | Startup-focused sellers |
| 3 | Hiring Signal Tracker | Hiring patterns | High | $100–300 | Medium | HR tech / analytics tools |
| 4 | Champion/Job-Change Tracker | People signals | High | $200–600 | Medium | Existing customer base |
| 5 | Technographic Displacement | Tech stack signals | High | $400–700 | Medium | Competitor replacement plays |
| 6 | Russia-Market Signal Stack | Russian registries + news | Medium | $100–250 | Medium | Russia-primary focus |
| 7 | n8n Multi-Signal Aggregator | All signal types (DIY) | Very High | $150–400 | High | Technical teams |
| 8 | Clay GTM Enrichment Engine | All signals via Clay | Very High | $350–800 | Medium | Modern GTM teams |
| 9 | Enterprise ABM Signal Orchestrator | Multi-source, account-level | Very High | $5000–15000 | Very High | Enterprise, large TAL |
| 10 | AI-Native Signal-to-Sequence Engine | Any signal → AI personalization | Very High | $300–700 | Medium | Automation-first teams |

---

## Variant 1: Website Visitor Intelligence Engine

### Description
Install a visitor identification pixel (RB2B for US/Global or Dealfront/Warmly for EU) on your website. Every identified visitor triggers an automatic enrichment + outreach sequence: Slack alert to rep, Apollo enrichment for contact info, AI-personalized email/Telegram message within 15 minutes of visit.

The guiding principle: first-party intent signals are highest quality and lowest cost. A person reading your pricing page 3x in 4 days is your hottest lead — and you already know who they are.

### Architecture Diagram
```
        WEBSITE                    IDENTIFICATION              ENRICHMENT
┌─────────────────────┐         ┌─────────────────┐         ┌────────────────┐
│  tracking pixel     │────────▶│  RB2B (US)      │────────▶│  Apollo.io     │
│  <script>           │         │  or             │         │  - Email       │
│  (1 line of JS)     │         │  Warmly (Global)│         │  - LinkedIn    │
│                     │         │  or             │         │  - Title       │
│  Pages tracked:     │         │  Dealfront (EU) │         │  - Company     │
│  - /pricing         │         │                 │         └───────┬────────┘
│  - /features        │         │  Resolves:      │                 │
│  - /case-studies    │         │  IP → Company   │         ┌───────▼────────┐
│  - /demo            │         │  → Individual   │         │  n8n enrichment│
└─────────────────────┘         └────────┬────────┘         │  workflow      │
                                         │                   └───────┬────────┘
                                         │                           │
SCORING LAYER                   TRIGGER LAYER                        │
┌─────────────────────────────────────────────────────────────────┐ │
│  Google Sheets: RB2B_Person_Visits (21-column profile per user) │◀┘
│                                                                  │
│  Scoring logic (n8n code node):                                  │
│  - page_views >= 3 AND unique_days >= 2 → HOT  (auto-outreach)   │
│  - pricing page visited → WARM (Slack alert to rep)              │
│  - single visit → COLD (add to nurture list)                     │
└────────────────────────────────────────────────────────────────┬┘
                                                                  │
OUTPUT LAYER                                                       │
┌─────────────────────────────────────────────────────────────────▼┐
│                                                                   │
│  HOT:  n8n → AI-personalized email sent within 15 min             │
│        + Slack alert: "Sergey from Alfa-Bank visited /pricing 3x" │
│                                                                   │
│  WARM: Slack alert + add to 3-touch sequence (email/TG)           │
│                                                                   │
│  COLD: Add to weekly nurture newsletter segment                   │
└──────────────────────────────────────────────────────────────────┘
```

### Tech Stack
- **Visitor ID:** RB2B (free tier, US) or Warmly ($10K/yr) or Dealfront (€39+/mo EU)
- **Orchestration:** n8n (self-hosted or cloud $20/mo)
- **Enrichment:** Apollo.io ($49/mo) for email + contact data
- **Storage:** Google Sheets (3-tab: Page_Visits, Person_Visits, Account_Visits)
- **AI personalization:** Gemini 2.5 Flash or claude-4.5-haiku (via n8n AI node)
- **Delivery:** Gmail SMTP + Telegram Bot (Aiogram) + Slack for alerts

### Data Flow
1. Visitor loads page → pixel fires → RB2B resolves to LinkedIn profile
2. n8n webhook fires → normalize visitor data
3. Page_Visits log updated (raw); Person_Visits profile updated (aggregated)
4. Scoring node: calculate intent score from page_views × recency × pages
5. Score threshold crossed → Apollo enrichment API call → get email
6. AI node generates personalized outreach referencing specific pages visited
7. Email sent (Gmail) + Telegram DM (if username known) + Slack rep alert
8. CRM deal created (HubSpot/Kommo) with full visit history attached

### Signal Logic
```
IF visitor.visited_pages contains "/pricing" OR "/demo":
    → Priority: HIGH → alert sales rep within 5 min
    → Enrich immediately, send AI-personalized message

IF visitor.unique_days_count >= 3:
    → Priority: HIGH → auto-enroll in 5-touch sequence

IF visitor.page_views >= 5 AND last_seen within 24h:
    → Priority: VERY HIGH → call prep + immediate outreach
```

### Automation Level
- Visitor identification: 100% automated
- Enrichment: 100% automated (Apollo API)
- Scoring: 100% automated
- Outreach: 90% automated (AI-generated message, human reviews send)
- Rep alert: 100% automated (Slack)

### Cost Estimate
| Component | Monthly |
|-----------|---------|
| RB2B (free tier) or Dealfront €39 | $0–50 |
| n8n (self-hosted on VPS) | $15 |
| Apollo.io | $49 |
| LLM API (Gemini 2.5 Flash) | $5–20 |
| VPS total | $15–20 |
| **Total** | **$84–155** |

### Complexity
**Low.** Pixel install is 1 line. n8n has a pre-built RB2B template (Workflow #2 and #3 from research). Setup: 2–3 days.

### Pros
- Highest-quality leads (they came to YOU)
- First-party data — no third-party dependence
- Contacts converted 3.5x better than cold (pricing page visit)
- Free tier available (RB2B)
- Zero compliance risk

### Cons
- Requires existing website traffic to be valuable
- US-only person-level ID for RB2B; EU coverage weak
- Russian companies often use corporate IPs that aren't identifiable
- Need Apollo credits for every enrichment

### Best Suited For
Companies with existing web traffic (1,000+ monthly visitors). Analytics companies running content marketing or ads. Highest ROI starting point before building complex signal stacks.

---

## Variant 2: Funding Event Signal Pipeline

### Description
Monitor Crunchbase (global) and SPARK-Interfax / Kontur.Focus (Russia) for new funding rounds. Companies that just raised Series A/B/C have budget, urgency, and CMO-level pressure to deploy capital on growth. Automatically enrich + personalize outreach within 24 hours of a funding announcement.

Key insight from research: teams acting on funding signals within 24 hours see 29% higher opportunity creation. Most competitors react within 1–2 weeks.

### Architecture Diagram
```
SIGNAL SOURCES                    PROCESSING                      OUTPUT
┌──────────────────┐
│  Crunchbase API  │─────┐
│  (global funding)│     │        ┌──────────────────────────┐
└──────────────────┘     │        │       n8n Cron Job        │
                         ├───────▶│    (runs every 4 hours)  │
┌──────────────────┐     │        │                          │
│  SPARK-Interfax  │─────┘        │  1. Query API for new    │
│  (Russia funding,│              │     rounds (last 4h)     │
│   FNS data)      │              │                          │
└──────────────────┘              │  2. Filter by ICP:       │
                                  │    - Location            │
┌──────────────────┐              │    - Sector (marketing,  │
│  Dealroom API    │─────────────▶│      tech, retail...)    │
│  (EU startups)   │              │    - Round size > $1M    │
└──────────────────┘              │                          │
                                  │  3. Deduplicate vs       │
                                  │     Google Sheets log    │
                                  │                          │
                                  │  4. Apollo.io enrich →   │
                                  │     find CMO/CEO email   │
                                  │                          │
                                  │  5. AI personalization:  │
                                  │    - Mention funding     │
                                  │    - Reference round     │
                                  │      amount              │
                                  │    - Connect to our      │
                                  │      analytics value     │
                                  └────────────┬─────────────┘
                                               │
                                  ┌────────────▼─────────────┐
                                  │  If amount > $5M:        │
                                  │  → Slack URGENT alert     │
                                  │  → Email sent immediately │
                                  │  → TG message if username│
                                  │                          │
                                  │  If amount < $5M:        │
                                  │  → Add to weekly batch   │
                                  └──────────────────────────┘
```

### Tech Stack
- **Global signals:** Crunchbase API (Python `py_crunchbase` or REST)
- **Russia signals:** SPARK-Interfax API (Python client `interfax-client`)
- **EU signals:** Dealroom API or PitchBook API
- **Orchestration:** n8n (Workflow #4 and #5 from research)
- **Enrichment:** Apollo.io ($49/mo) — find CMO/CEO contacts
- **AI personalization:** Gemini 2.5 Flash
- **Delivery:** Email (Instantly.ai) + Telegram Bot
- **Storage:** Google Sheets (funding event log, dedup history)

### Data Flow
1. n8n cron runs every 4 hours
2. Crunchbase query: `funding_type=series_a,series_b,series_c` + `date >= now-4h`
3. ICP filter: sector = [marketing tech, analytics, retail, fintech, e-commerce]
4. Deduplicate: check against Sheets log — skip already-processed rounds
5. Apollo enrichment: find CMO, Head of Marketing, CEO contact
6. Gemini AI: craft personalized email referencing: company name + round + amount + investor (shows you did research)
7. Dispatch: email via Instantly.ai + log to CRM + Slack alert for >$5M rounds

### Message Personalization Template
```
Subject: Congrats on your Series B, {company_name} — analytics question

Hi {first_name},

Saw {company_name} just closed {amount}M led by {investor} — congrats.
Companies at your stage typically face [specific analytics challenge].
We helped [similar company] solve this in [timeframe].

Worth a 15-min call this week?
```

### Automation Level
- Signal detection: 100% automated
- ICP filtering: 100% automated
- Contact finding: 95% automated (Apollo)
- Personalization: 95% AI-generated
- Send: 100% automated (with optional human review toggle)

### Cost Estimate
| Component | Monthly |
|-----------|---------|
| Crunchbase Pro API | $99–250 |
| Apollo.io | $49 |
| SPARK-Interfax (Russia) | Commercial (est. $100–300) |
| Instantly.ai (email) | $37 |
| Gemini API | $10–30 |
| n8n (self-hosted) | $15 |
| **Total** | **$310–731** |

### Complexity
**Medium.** Crunchbase API is well-documented. n8n Workflow #4 from research is a ready template. SPARK-Interfax requires Russian business account. 1–2 weeks to build.

### Pros
- Highest signal-to-conversion ratio (funded companies have budget NOW)
- First-mover advantage vs. competitors who wait days/weeks
- Highly personalized — funding event is public, contextual hook
- Russia SPARK-Interfax gives unique advantage vs. global tools

### Cons
- Crunchbase API costs are significant
- Russian funding data is less timely than Western markets
- Some rounds are confidential (not on Crunchbase for 4–6 weeks)
- Volume is limited (not many Series A+ rounds daily in niche sector)

### Best Suited For
Analytics/martech companies targeting growing startups and scale-ups. Especially powerful for Russia market via SPARK-Interfax. First-contact advantage is the main value.

---

## Variant 3: Hiring Signal Tracker

### Description
Track which companies are hiring roles that signal they need your product. A company posting "Marketing Analytics Manager" or "Head of Marketing Operations" is likely to buy analytics tools. Apify scrapes LinkedIn job postings; n8n filters, enriches, and sequences.

Research finding: hiring signals produce 15–25% reply rates. Teams that identify signals 6–7 weeks before competitors gain structural pipeline advantage.

### Architecture Diagram
```
JOB BOARD SOURCES               SIGNAL EXTRACTION          ENRICHMENT + OUTREACH
┌─────────────────┐
│  LinkedIn Jobs  │─────┐       ┌──────────────────┐
│  (via Apify)    │     │       │  n8n Processing   │
└─────────────────┘     │       │                   │
                        ├──────▶│  ICP Filter:      │       ┌─────────────────┐
┌─────────────────┐     │       │  - Job title      │──────▶│  Apollo.io      │
│  HH.ru (Russia) │─────┤       │    keywords:      │       │  Find decision  │
│  (Apify actor   │     │       │    "analytics"    │       │  maker:         │
│   or direct API)│     │       │    "marketing ops"│       │  CMO / Head of  │
└─────────────────┘     │       │    "data-driven"  │       │  Marketing /    │
                        │       │    "attribution"  │       │  VP Marketing   │
┌─────────────────┐     │       │  - Company size   │       └───────┬─────────┘
│  SuperJob.ru    │─────┘       │    50–500 employees│              │
│  (Russia)       │             │  - Location       │              │
└─────────────────┘             │  - Posted < 7d    │       ┌───────▼─────────┐
                                │                   │       │  Gemini AI      │
                                │  Dedup vs sheet   │       │  Personalization│
                                └──────────────────┘       │                 │
                                                           │  "I see you're  │
                                                           │  hiring for X.  │
                                                           │  We help teams  │
                                                           │  like yours..." │
                                                           └───────┬─────────┘
                                                                   │
                                                    ┌──────────────▼──────────┐
                                                    │  Email + Telegram + CRM │
                                                    │  - Instantly.ai email   │
                                                    │  - TG DM (if username)  │
                                                    │  - HubSpot/Kommo deal   │
                                                    └─────────────────────────┘
```

### Tech Stack
- **Global job scraping:** Apify LinkedIn Job Scraper (from Workflow #1 in research)
- **Russia job scraping:** Apify HH.ru actor or `hhpy` Python library (HH.ru API)
- **Orchestration:** n8n (Workflow #1 adapted + custom filters)
- **Enrichment:** Apollo.io (contact lookup by company domain)
- **AI personalization:** Gemini 2.5 Flash or claude-4.5-haiku
- **Email delivery:** Instantly.ai or Smartlead
- **Storage:** Google Sheets (job signal log + dedup)

### Signal Keyword Triggers
```python
HIGH_VALUE_KEYWORDS = [
    "marketing analytics manager",
    "head of marketing analytics",
    "growth analytics",
    "marketing operations",
    "attribution specialist",
    "data-driven marketing",
    "marketing intelligence",
    "performance marketing analyst",
    # Russian variants:
    "аналитик маркетинга",
    "руководитель аналитики",
    "маркетинговая аналитика",
]

# Company signals: if they're GROWING a role you solve → budget exists
# If they're STRUGGLING to fill it → pain is real
```

### Data Flow
1. n8n cron daily: Apify LinkedIn actor scrapes jobs matching keywords
2. Filter: company size 50–500, posted < 7 days, sector match
3. Dedup: check Google Sheets — skip companies already in sequence
4. Apollo: look up company domain → find CMO / Head of Marketing
5. Gemini: generate email anchored to specific job posting
6. Instantly.ai: send email (day 1 of 3-touch sequence)
7. If no reply in 3 days → TG DM (if username found via Apollo)
8. HubSpot deal created with job signal URL attached

### Automation Level
- Job scraping: 100% automated (Apify cron)
- Keyword filtering: 100% automated
- Contact finding: 90% automated (Apollo)
- Personalization: 90% AI-generated
- Sequence execution: 100% automated

### Cost Estimate
| Component | Monthly |
|-----------|---------|
| Apify (LinkedIn job scraper) | $49 |
| Apollo.io | $49 |
| Instantly.ai | $37 |
| Gemini API | $15–40 |
| n8n (self-hosted) | $15 |
| **Total** | **$165–190** |

### Complexity
**Medium.** Apify actors handle the hardest part (scraping). n8n Workflow #1 from research is a near-complete template. Main work: keyword tuning, ICP filter configuration. 1–2 weeks.

### Pros
- Large daily lead volume (thousands of job postings per day)
- High relevance — they're literally hiring for what you solve
- No cold approach — contextual hook is the job posting
- Russia-specific signals via HH.ru (unique advantage)
- Lower Crunchbase cost vs. Variant 2

### Cons
- Job posting doesn't guarantee budget for external tools
- Decision-maker contact finding has ~60–70% success rate
- LinkedIn scraping violates LinkedIn ToS (Apify risk)
- High volume requires good dedup logic

### Best Suited For
Analytics companies. The product naturally solves what a "marketing analytics manager" would be hired for. Strongest use case for the B2B analytics context described in research.

---

## Variant 4: Champion Tracking / Job Change Monitor

### Description
Your past customers, lost deals, and engaged contacts are your warmest future leads. When they change jobs, they often buy again — at 3x the rate of cold prospects (114% higher win rates, 12% shorter cycles, 54% larger deals per research). Monitor job changes automatically and trigger outreach the moment they land at a new company.

### Architecture Diagram
```
CONTACT DATABASE            CHANGE MONITOR              ACTION LAYER
┌──────────────────┐
│  Past customers  │─────┐
│  Lost deals (< 1 │     │    ┌────────────────────────┐
│   year ago)      │     │    │  LinkedIn Monitoring    │
│  Trial signups   │     ├───▶│  (UserGems / LoneScale  │
│  Demo no-shows   │     │    │   or LeadIQ at $15/user)│
└──────────────────┘     │    │                         │
                         │    │  Checks weekly:         │
┌──────────────────┐     │    │  - Job title changed?   │
│  Engaged leads   │─────┘    │  - Company changed?     │
│  (opened 3+ emails│         │  - New role is C-suite? │
│   or clicked links│         └──────────┬──────────────┘
│   or booked demo) │                    │
└──────────────────┘                     │ JOB CHANGE DETECTED
                                         ▼
                         ┌────────────────────────────┐
                         │  n8n Enrichment Workflow   │
                         │                            │
                         │  1. New company domain →   │
                         │     Apollo firmographics    │
                         │  2. Validate: ICP fit?      │
                         │     (size, sector)          │
                         │  3. Check: are we already  │
                         │     in their account?       │
                         │  4. AI generates message:  │
                         │     "Congrats on the new   │
                         │      role at Acme Corp..."  │
                         └──────────────┬─────────────┘
                                        │
                         ┌──────────────▼─────────────┐
                         │  Priority Routing:          │
                         │                            │
                         │  Past customer → URGENT    │
                         │  (assign to their ex-AE)   │
                         │                            │
                         │  Lost deal → HIGH           │
                         │  (re-engage sequence)       │
                         │                            │
                         │  Engaged lead → MEDIUM      │
                         │  (warm touch sequence)      │
                         └────────────────────────────┘
```

### Tech Stack
- **Champion tracking:** LeadIQ ($15/user/mo) or LoneScale ($600/mo) or UserGems (custom)
- **LinkedIn monitoring:** LinkedIn Sales Navigator alerts (exported to n8n)
- **Orchestration:** n8n webhook from LeadIQ/LoneScale on job change
- **Enrichment:** Apollo.io (new company firmographics)
- **AI messaging:** claude-4.5-haiku (warm, personalized tone)
- **CRM:** HubSpot or Kommo (for routing logic)
- **Delivery:** Email + Telegram DM (if known)

### Champion Signal Template
```
PAST CUSTOMER message:
"Hi {name}, congrats on the VP Marketing role at {new_company}!
Hope {old_company} is still getting value from our work together.
Would love to show you how we've evolved since then — 
15 min this week?"

LOST DEAL message:
"Hi {name}, saw you moved to {new_company} — exciting.
We spoke at {old_company} about analytics [X months] ago —
things have changed. Worth a fresh conversation?"
```

### Data Flow
1. CRM export: all contacts with past engagement → monitoring list
2. LeadIQ or LoneScale monitors LinkedIn weekly for job changes
3. Job change detected → webhook fires to n8n
4. n8n: check new company ICP fit → Apollo firmographics
5. Route by relationship type (past customer / lost deal / engaged)
6. AI generates warm, context-aware message
7. Email sent + TG message (if account known) + CRM task created for AE

### Automation Level
- Change detection: 100% automated
- Enrichment: 90% automated
- Routing by relationship: 100% automated
- Message personalization: 95% AI-generated
- Send approval: optional human review toggle

### Cost Estimate
| Component | Monthly |
|-----------|---------|
| LeadIQ Pro (2 users) | $30 |
| Apollo.io | $49 |
| n8n | $15 |
| claude-4.5-haiku API | $10–30 |
| **Total** | **$104–124** |

### Complexity
**Medium.** LeadIQ provides simple job change alerting. n8n handles routing logic. Main effort: CRM cleanup to ensure monitoring list is accurate. 1 week setup.

### Pros
- Highest conversion rate of any signal type (3x vs cold)
- Contextual hook (their new role) is strong
- Uses your existing relationship capital
- Low cost for high return
- Works in Russia (LinkedIn monitoring + manual TG follow-up)

### Cons
- Requires existing customer/prospect base
- Volume is limited (only your past contacts)
- LinkedIn monitoring has ToS risk
- Requires keeping CRM contacts clean and current
- Meaningful only after 6+ months of sales activity

### Best Suited For
Companies with 6+ months of sales history. Especially powerful for analytics companies whose past customers are decision-makers who move between firms. Supplement with Variants 2 or 3 for new account coverage.

---

## Variant 5: Technographic Displacement Signal Stack

### Description
Detect when a prospect's company switches away from a competitor tool, or when a company in your ICP adopts a technology that makes them a better fit for your product. BuiltWith and Wappalyzer API detect tech stack changes. 60% of software purchases are replacements — making tech change the ideal "displacement" signal.

### Architecture Diagram
```
TECHNOGRAPHIC SOURCES       CHANGE DETECTION             DISPLACEMENT PLAY
┌──────────────────┐
│  BuiltWith API   │──────┐    ┌─────────────────────────────────────────┐
│  - 673M websites │      │    │  n8n Weekly Batch Job                   │
│  - Tech history  │      ├───▶│                                          │
│  - Change alerts │      │    │  Input: ICP domain list (1000 companies) │
└──────────────────┘      │    │                                          │
                          │    │  For each domain:                        │
┌──────────────────┐      │    │  - BuiltWith lookup → current tech stack │
│  Wappalyzer API  │──────┘    │  - Compare vs last week's snapshot       │
│  (self-hosted)   │           │  - Detect: ADDED / REMOVED technologies  │
│  - 1500+ techs   │           │                                          │
│  - Free          │           │  Trigger conditions:                     │
└──────────────────┘           │  A. DROPPED competitor tool             │
                               │     → "We see you moved away from X"    │
┌──────────────────┐           │  B. ADDED analytics infra (GA4/Mixpanel)│
│  Clearbit Reveal │           │     → "Growing analytics stack?"        │
│  (website visits)│           │  C. ADDED enterprise CRM (Salesforce)   │
└──────────────────┘           │     → "New CRM means new analytics?"    │
                               └──────────────────┬──────────────────────┘
                                                  │
                                    ┌─────────────▼──────────────────┐
                                    │  Apollo Enrichment             │
                                    │  - Find Head of Analytics /    │
                                    │    CMO at company              │
                                    │  - Get email + LinkedIn URL    │
                                    └─────────────┬──────────────────┘
                                                  │
                                    ┌─────────────▼──────────────────┐
                                    │  AI Message Generation         │
                                    │  - Reference specific          │
                                    │    technology change           │
                                    │  - Map to value proposition    │
                                    │  - 3-sentence opener           │
                                    └─────────────┬──────────────────┘
                                                  │
                                    ┌─────────────▼──────────────────┐
                                    │  Instantly.ai Email Sequence   │
                                    │  Touch 1: Day 0 (tech signal)  │
                                    │  Touch 2: Day 4 (case study)   │
                                    │  Touch 3: Day 9 (ROI question) │
                                    └────────────────────────────────┘
```

### Tech Stack
- **Tech detection:** BuiltWith API ($295–995/mo) + Wappalyzer (self-hosted, free)
- **Change storage:** PostgreSQL (weekly snapshots for diff detection)
- **Orchestration:** n8n + Python scripts for diff computation
- **Enrichment:** Apollo.io
- **AI messaging:** claude-4.5-haiku or Gemini 2.5 Flash
- **Email:** Instantly.ai
- **ICP domain list:** Built from Apollo searches + manual research

### Competitor Technology Mapping
```yaml
trigger_rules:
  - if_dropped: ["Google Analytics 4", "Adobe Analytics"]
    message: "Making the switch from GA4? Here's what teams do next..."

  - if_dropped: ["HubSpot Analytics", "Salesforce Marketing Cloud"]
    message: "Saw {company} moved away from {tool} — are you rebuilding your analytics?"

  - if_added: ["Mixpanel", "Amplitude", "Heap"]
    message: "Seeing more companies add product analytics — curious what gap you're filling?"

  - if_added: ["Salesforce", "HubSpot CRM"]
    message: "New CRM is exciting. Analytics is the next challenge — what's your stack?"
```

### Automation Level
- Tech stack monitoring: 100% automated
- Change detection: 100% automated
- Contact finding: 90% automated
- Personalization: 95% AI
- Email sequence: 100% automated

### Cost Estimate
| Component | Monthly |
|-----------|---------|
| BuiltWith (Basic) | $295 |
| Wappalyzer self-hosted | $0 |
| Apollo.io | $49 |
| Instantly.ai | $37 |
| Claude/Gemini API | $20–50 |
| n8n | $15 |
| VPS (PostgreSQL) | $20 |
| **Total** | **$436–466** |

### Complexity
**Medium.** Main technical challenge: comparing weekly tech stack snapshots to detect changes (PostgreSQL diff query). BuiltWith API is well-documented. 2–3 weeks to build.

### Pros
- Highly specific, contextual trigger
- 28% higher conversion vs generic cold outreach (per research)
- Unique insight — most competitors don't monitor tech changes
- Works globally (BuiltWith covers 673M websites)
- "Competitor displacement" is highest-value outreach type

### Cons
- BuiltWith is expensive ($295/mo minimum)
- Tech change monitoring requires domain list upfront
- Russian companies' websites often don't expose tech stack
- False positives (CDN changes, A/B test tools) need filtering

### Best Suited For
Analytics companies where tech stack is a direct buying signal. Especially effective when competitors are losing customers — find those customers before competitors recover.

---

## Variant 6: Russia-Market Signal Stack

### Description
A Russia-specific architecture using Russian business registry signals (SPARK-Interfax, Kontur.Focus, FNS data), Russian news monitoring (Meltwater, Mention for Russian sources), and HH.ru job signals. Most global tools have weak Russia coverage — this gives a structural advantage in the primary market.

### Architecture Diagram
```
RUSSIAN SIGNAL SOURCES               PROCESSING                  OUTPUT
┌─────────────────────┐
│  SPARK-Interfax API  │──────┐
│  - 16M+ companies   │      │      ┌──────────────────────────┐
│  - FNS daily updates│      │      │      n8n + Python         │
│  - New registrations│      ├─────▶│      Processing Engine    │
│  - Financial data   │      │      │                          │
└─────────────────────┘      │      │  Signal aggregation:     │
                             │      │                          │
┌─────────────────────┐      │      │  1. New company reg in   │
│  Kontur.Focus API   │──────┤      │     target sector (FNS)  │
│  - Risk scoring     │      │      │     → fresh prospect      │
│  - AML/KYC checks  │      │      │                          │
│  - 1C/Bitrix24 sync │      │      │  2. Revenue growth >30%  │
└─────────────────────┘      │      │     (from SPARK)         │
                             │      │     → expanding company   │
┌─────────────────────┐      │      │                          │
│  HH.ru / SuperJob   │──────┤      │  3. New job: marketing   │
│  (Job signals)      │      │      │     analytics roles      │
└─────────────────────┘      │      │     → has analytics need  │
                             │      │                          │
┌─────────────────────┐      │      │  4. News: won tender,    │
│  Meltwater / Mention │─────┘      │     raised investment,   │
│  (Russian news)     │            │     expanded to region   │
└─────────────────────┘            │     → buying trigger     │
                                    └──────────────┬───────────┘
                                                   │
                         ┌─────────────────────────▼──────────┐
                         │  Kommo CRM + Telegram outreach      │
                         │                                     │
                         │  - Auto-create lead in Kommo        │
                         │  - TG DM via CRMchat sequence       │
                         │  - Email via SMTP                    │
                         │  - WhatsApp via Wazzup              │
                         └─────────────────────────────────────┘
```

### Tech Stack
- **Company data:** SPARK-Interfax API (Python client `interfax-client`)
- **Risk/compliance signals:** Kontur.Focus API (REST)
- **Job signals:** HH.ru API (Python `hhpy` library) + SuperJob API
- **News signals:** Mention ($41/mo) for Russian keyword monitoring
- **Orchestration:** n8n + Python scripts
- **CRM:** Kommo (amoCRM) — Russia market standard
- **Messenger:** CRMchat sequences via Telegram Bot API
- **WhatsApp:** Wazzup (Russia-native BSP)

### Russia-Specific Signal Logic
```python
HIGH_VALUE_SIGNALS = {
    "new_company": {
        "source": "SPARK-Interfax / FNS",
        "filter": "sector IN ['73.11', '73.12'] AND age < 180 days",
        "note": "OKVED 73.11 = advertising agencies, 73.12 = media"
    },
    "revenue_growth": {
        "source": "SPARK-Interfax financials",
        "filter": "revenue_growth_yoy > 30%",
        "note": "Growing companies invest in analytics"
    },
    "tender_win": {
        "source": "zakupki.gov.ru (government procurement)",
        "filter": "category = 'marketing / analytics' AND amount > 1M RUB",
        "note": "Won big contract = needs analytics delivery"
    },
    "job_posting": {
        "source": "HH.ru API",
        "filter": "title IN keywords AND company_size > 50",
        "note": "Direct proxy for analytics need"
    }
}
```

### Data Flow
1. Daily: SPARK-Interfax query for new companies in advertising/marketing OKVEDs
2. Daily: HH.ru API scrape for analytics/marketing job postings
3. Daily: Mention alert for company/sector news (expansion, investment)
4. Weekly: SPARK financial check for revenue growth on existing ICP companies
5. All signals aggregated in PostgreSQL with dedup logic
6. ICP match score: industry + size + growth + job signal = composite score
7. High-score leads → auto-created in Kommo → Telegram outreach via CRMchat

### Automation Level
- Signal detection: 100% automated
- ICP scoring: 100% automated
- Contact finding: 70% (Russian contact data is harder to get than global)
- Outreach: 80% automated (Kommo Salesbot + CRMchat sequences)

### Cost Estimate
| Component | Monthly |
|-----------|---------|
| SPARK-Interfax | Commercial (~$200–500) |
| Kontur.Focus | Commercial (~$100–300) |
| HH.ru API | Free or low cost |
| Mention | $41 |
| Kommo (3 users) | $75 |
| Wazzup | $20 |
| n8n (self-hosted) | $15 |
| **Total** | **$451–951** |

### Complexity
**Medium.** SPARK API requires Russian business registration. HH.ru API is free and well-documented. Integration into Kommo via n8n is straightforward. 2–3 weeks.

### Pros
- Unique Russia-market advantage (SPARK, Kontur, HH.ru)
- Most competitors use only global tools (Crunchbase, LinkedIn) — miss Russian signals
- FNS data is highly accurate and legally sourced
- HH.ru signal volume is high in Russia
- Kontur.Focus enables risk-based qualification (avoid high-risk clients)

### Cons
- SPARK-Interfax requires Russian entity / contract
- Russian contact data quality is lower than Western (no Apollo equivalent)
- Manual contact research often still required
- HH.ru scraping API is limited vs. LinkedIn volume globally

### Best Suited For
Russia-primary operations. The unique stack creates a first-mover advantage in Russian B2B that purely global tools cannot replicate.

---

## Variant 7: n8n Multi-Signal Aggregator (DIY)

### Description
A self-built signal aggregation platform using n8n as the backbone. Multiple signal sources feed into a single unified scoring engine. All 20 workflows from the research (Workflows #1–20) are implemented in one n8n instance. A composite signal score determines which sequence fires and with what urgency.

### Architecture Diagram
```
SIGNAL INPUTS (parallel cron jobs)

┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│  RB2B        │  │  Crunchbase  │  │  Apify       │  │  LeadIQ      │
│  website     │  │  funding     │  │  LinkedIn    │  │  job change  │
│  visitors    │  │  signals     │  │  hiring      │  │  champions   │
└──────┬───────┘  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘
       │                 │                 │                  │
       └─────────────────┴─────────────────┴──────────────────┘
                                     │
                         ┌───────────▼──────────────────┐
                         │   SIGNAL AGGREGATION ENGINE   │
                         │   (n8n Code Node / PostgreSQL)│
                         │                              │
                         │   Per company, track:        │
                         │   - website_visits (1p)      │
                         │   - funding_event (bool)     │
                         │   - job_posting_match (bool) │
                         │   - tech_change (bool)       │
                         │   - champion_moved (bool)    │
                         │                              │
                         │   COMPOSITE SCORE:           │
                         │   score = (website_visits×3) │
                         │         + (funding×5)        │
                         │         + (job_match×4)      │
                         │         + (tech_change×3)    │
                         │         + (champion×6)       │
                         └───────────┬──────────────────┘
                                     │
                         ┌───────────▼──────────────────┐
                         │   ROUTING ENGINE             │
                         │                              │
                         │   score >= 10 → TIER 1       │
                         │   Personal email + TG DM     │
                         │   + Slack alert (human review)│
                         │                              │
                         │   score 5–9 → TIER 2         │
                         │   Automated 3-email sequence │
                         │   + LinkedIn connection      │
                         │                              │
                         │   score 2–4 → TIER 3         │
                         │   Nurture sequence (weekly)  │
                         └───────────┬──────────────────┘
                                     │
                ┌────────────────────┴─────────────────────┐
                │                   │                       │
        ┌───────▼──────┐  ┌────────▼───────┐  ┌──────────▼──────┐
        │ Instantly.ai │  │ Telegram Bot   │  │ LinkedIn         │
        │ Email seq.   │  │ + CRMchat seq. │  │ (via Apify DM)  │
        └──────────────┘  └────────────────┘  └─────────────────┘
```

### Tech Stack
- **Orchestration:** n8n (self-hosted, Docker)
- **Inputs:** RB2B, Crunchbase API, Apify LinkedIn Jobs, LeadIQ
- **Aggregation DB:** PostgreSQL (per-company signal history)
- **Scoring:** n8n Code node (JavaScript) or Python microservice
- **Enrichment:** Apollo.io + Clay (for complex waterfall)
- **AI messaging:** Gemini 2.5 Flash (cost-efficient)
- **Email:** Instantly.ai
- **Telegram:** CRMchat sequences
- **LinkedIn:** HeyReach (from Workflow #12 in research)

### Signal Scoring Implementation
```javascript
// n8n Code Node: composite signal scorer
function scoreCompany(company) {
  let score = 0;
  
  // First-party signals (highest quality)
  if (company.pricing_page_visits >= 3) score += 5;
  if (company.demo_page_visits >= 1) score += 4;
  
  // Event signals
  if (company.funding_event_90d) score += 5;
  if (company.leadership_change_90d) score += 4;
  
  // Hiring signals
  if (company.hiring_analytics_role) score += 4;
  if (company.hiring_count_increase > 20) score += 3;
  
  // Champion signals
  if (company.past_champion_joined) score += 6;
  
  // Tech signals
  if (company.dropped_competitor_tool) score += 3;
  
  return {
    company_id: company.id,
    total_score: score,
    tier: score >= 10 ? 1 : score >= 5 ? 2 : 3,
    priority_signals: getPrioritySignals(company)
  };
}
```

### Automation Level
- Signal detection: 100% automated
- Scoring: 100% automated
- Routing to tier: 100% automated
- Sequence execution: 100% automated
- Human involvement: only Tier 1 (rep reviews before send)

### Cost Estimate
| Component | Monthly |
|-----------|---------|
| n8n (self-hosted, 4 CPU VPS) | $30–50 |
| RB2B (free tier) | $0 |
| Crunchbase Pro | $99 |
| Apify | $49 |
| LeadIQ | $30 |
| Apollo.io | $49 |
| Instantly.ai | $37 |
| CRMchat | $28 |
| Gemini API | $30–80 |
| PostgreSQL (Supabase) | $25 |
| **Total** | **$377–447** |

### Complexity
**High.** Requires n8n expertise, PostgreSQL schema design, scoring logic implementation, and integration of 6+ APIs. 4–8 weeks to build properly. Ongoing maintenance required.

### Pros
- Maximum signal coverage — no prospect missed
- Tiered routing optimizes rep time (only review best leads)
- Unified scoring makes outreach prioritization objective
- Fully customizable — any signal can be added
- No vendor lock-in (all self-hosted)

### Cons
- Highest build time of any variant
- Multiple failure points (each API integration can break)
- PostgreSQL requires ongoing schema management
- n8n workflows get complex to maintain
- Requires dedicated RevOps/engineering owner

### Best Suited For
Technical teams with a RevOps engineer or growth engineer on staff. Companies doing 5,000+ outreach attempts/month where prioritization is the key leverage point.

---

## Variant 8: Clay GTM Enrichment Engine

### Description
Clay.com as the central enrichment orchestrator. Clay aggregates 50+ data providers via "waterfall enrichment" — if Apollo doesn't have an email, it tries Lusha, then PDL, then Hunter. Claygent (Clay's AI researcher) browses LinkedIn + company website to extract context. Outputs to Instantly.ai or Smartlead for sequencing.

From research: Clay is the "best data enrichment orchestration" tool with no built-in sequencer — it feeds any outreach tool.

### Architecture Diagram
```
SIGNAL TRIGGERS              CLAY ENRICHMENT                 OUTREACH TOOLS
┌──────────────────┐
│  Manual CSV      │──────┐
│  (ICP accounts)  │      │     ┌──────────────────────────────────────────┐
└──────────────────┘      │     │           CLAY.COM                       │
                          │     │                                           │
┌──────────────────┐      │     │  INPUT: domain / company name            │
│  Crunchbase      │──────┼────▶│                                           │
│  funding alerts  │      │     │  ENRICHMENT WATERFALL:                   │
└──────────────────┘      │     │  ① Apollo.io → email (70% hit rate)     │
                          │     │  ② Lusha → email (if Apollo fails)      │
┌──────────────────┐      │     │  ③ PDL → email (if Lusha fails)        │
│  LinkedIn hiring │──────┘     │  ④ Hunter → email (final fallback)     │
│  signal list     │            │                                           │
└──────────────────┘            │  CLAYGENT AI RESEARCH:                   │
                                │  - "What does this company do?"          │
                                │  - "What analytics tools do they use?"   │
                                │  - "Find the CMO's LinkedIn bio"         │
                                │  - "Summarize their recent news"         │
                                │                                           │
                                │  OUTPUT per lead:                        │
                                │  - Verified email                        │
                                │  - AI research summary                   │
                                │  - Company context                       │
                                │  - Personalized email draft              │
                                └───────────────────────┬──────────────────┘
                                                        │
                           ┌────────────────────────────┴──────────────────┐
                           │                                               │
                  ┌────────▼────────┐                      ┌──────────────▼──────┐
                  │  Instantly.ai   │                      │   Smartlead          │
                  │  Email sequence │                      │   Alternative        │
                  │  (3-5 touches) │                      │   sequencer          │
                  └─────────────────┘                      └─────────────────────┘
```

### Tech Stack
- **Enrichment:** Clay.com ($149+/mo)
- **AI research:** Claygent (Clay's built-in AI agent; model determined by Clay internally)
- **Email sequencing:** Instantly.ai ($37/mo) or Smartlead ($39/mo)
- **Signal inputs:** Crunchbase export, Apify hiring list, manual ICP list
- **Additional enrichment:** Apollo, Lusha, PDL (all via Clay waterfall)
- **CRM:** HubSpot or Kommo (Clay pushes directly via native integration)

### Data Flow
1. Trigger: funding alert / hiring signal list / manual ICP upload
2. Clay table receives company domains
3. Waterfall enrichment: Apollo → Lusha → PDL (stops when email found)
4. Claygent browses LinkedIn + website → generates company research note
5. Clay formula generates personalized first email line using Claygent output
6. Verified leads pushed to Instantly.ai via Clay integration
7. Instantly.ai sends sequence (3 touches over 9 days)
8. Positive replies → Clay marks + pushes to HubSpot as deal

### Enrichment Success Rate
```
Clay waterfall (per 100 leads):
- Apollo hit: ~65 emails found
- Lusha hit: ~12 additional  
- PDL hit: ~8 additional
- Hunter hit: ~5 additional
- Total: ~90% email coverage
```

### Automation Level
- Enrichment: 100% automated
- Research: 90% automated (Claygent)
- Personalization: 85% automated (Clay AI formulas)
- Sequence execution: 100% automated
- Human: reviews Clay table before pushing to sequences (optional)

### Cost Estimate
| Component | Monthly |
|-----------|---------|
| Clay (Starter) | $149 |
| Instantly.ai | $37 |
| Crunchbase Pro (signals) | $99 |
| **Total** | **$285** |

### Complexity
**Medium.** Clay has a spreadsheet-like interface — non-engineers can use it. Claygent setup requires prompt writing. 1–2 weeks to get first table running.

### Pros
- Best-in-class enrichment coverage (50+ providers waterfall)
- No-code / low-code — accessible to non-engineers
- Claygent research is genuinely useful personalization
- Fast to iterate (change Clay formula, all records re-enrich)
- Direct integrations to Instantly, Smartlead, Salesloft, Apollo

### Cons
- Clay credits cost money (each enrichment column costs credits)
- No built-in sequencer — needs Instantly/Smartlead
- Weaker for Russia (fewer Russian data providers in waterfall)
- $149/mo baseline even before API costs

### Best Suited For
Modern GTM teams that prefer a visual, no-code approach. Perfect for teams where a marketing ops person (not engineer) runs the outreach stack. Best for global/Western prospects.

---

## Variant 9: Enterprise ABM Signal Orchestration

### Description
Full enterprise-grade ABM platform combining 6sense (predictive buying stage AI) + Demandbase (advertising + ABM) + Bombora intent data + Salesforce. Identifies anonymous accounts in-market, predicts buying stage, routes to appropriate sequence, and coordinates across marketing (ads) and sales (outreach) simultaneously.

For teams running $1M+ marketing budgets targeting Fortune 500 / enterprise accounts.

### Architecture Diagram
```
SIGNAL INPUTS                    6SENSE PROCESSING           ACTIVATION LAYER

External Data:                ┌──────────────────────────┐
- Bombora intent (18K topics) │  6SENSE SIGNALVERSE       │
- G2 buyer intent             │  (1 trillion signals/day) │
- TechTarget named contacts   │                           │
- LinkedIn engagement         │  Predictive AI:           │
                   ──────────▶│  - Buying stage model     │──────▶ ┌──────────┐
First-Party Data:             │    (Awareness/Consideration│        │ Ads:     │
- Website visitor IP          │     /Decision/Purchase)   │        │ LinkedIn │
- CRM activity history        │  - Anonymous de-anon      │        │ Display  │
- Email engagement            │  - Account prioritization │        │ G2       │
- Content downloads           │  - Contact-level signals  │        └──────────┘
                              └──────────┬───────────────┘
                                         │                         ┌──────────┐
                              ┌──────────▼───────────────┐        │ Sales:   │
                              │  DEMANDBASE ONE          │────────▶│ Salesloft│
                              │                          │        │ sequences│
                              │  Agentbase AI Agent:     │        │ Rep alerts│
                              │  - Identifies in-market  │        └──────────┘
                              │    accounts autonomously  │
                              │  - Suggests engagement   │         ┌──────────┐
                              │    strategies            │────────▶│ Content: │
                              │  - Orchestrates w/o      │        │ Personalized│
                              │    manual intervention   │        │ web pages│
                              └──────────────────────────┘        └──────────┘
                                         │
                              ┌──────────▼───────────────┐
                              │  SALESFORCE CRM          │
                              │  - Account scoring        │
                              │  - Pipeline attribution   │
                              │  - Buying committee map   │
                              │  - Intent context on deals│
                              └──────────────────────────┘
```

### Tech Stack
- **Intent AI:** 6sense Revenue AI ($50–150K/yr)
- **ABM platform:** Demandbase One ($50–200K/yr)
- **Intent data:** Bombora (often bundled with 6sense)
- **Review intent:** G2 Buyer Intent ($10–87K/yr)
- **CRM:** Salesforce (required)
- **Sequencing:** Salesloft or Outreach ($125–165/user/mo)
- **Advertising:** LinkedIn + Display (separate budget)

### Buying Stage Mapping
```
AWARENESS stage:
→ Action: LinkedIn ads + content retargeting
→ Sales: no outreach yet

CONSIDERATION stage:
→ Action: G2 comparison ads + case study delivery
→ Sales: warm LinkedIn InMail from rep

DECISION stage:
→ Action: competitor comparison ads, ROI calculator push
→ Sales: immediate email + phone + Telegram outreach

PURCHASE stage:
→ Action: proof-point ads (customer quotes)
→ Sales: URGENT rep alert — live demo within 24h
```

### Automation Level
- Signal aggregation: 100% automated (6sense)
- Buying stage prediction: 100% AI (6sense model)
- Ad targeting adjustment: 100% automated (Demandbase)
- Sales alert routing: 100% automated
- Sequence enrollment: 95% automated

### Cost Estimate
| Component | Annual |
|-----------|--------|
| 6sense (mid tier) | $75,000 |
| Demandbase One | $75,000 |
| G2 Buyer Intent | $38,000 |
| Salesforce (5 users) | $9,000 |
| Salesloft (5 reps) | $9,000 |
| **Total annual** | **$206,000** |
| **Monthly equivalent** | **$17,167** |

### Complexity
**Very High.** 6-12 month implementation. Requires dedicated RevOps team, Salesforce admin, and ABM strategist. Vendor onboarding, data hygiene, and model training take months.

### Pros
- Most sophisticated signal processing available
- Contact-level (not just account-level) intent
- Coordinates marketing + sales automatically
- Measurable ROI: 47% better conversion with layered intent
- Scales to thousands of accounts in TAL

### Cons
- $200K+/year cost — only for enterprise
- Requires Salesforce ecosystem
- 6–12 month time-to-value
- Overkill for < $5M ARR companies
- Weak Russia coverage (limited Bombora data for .ru domains)

### Best Suited For
Analytics companies at $10M+ ARR targeting enterprise accounts. Companies with $500K+ annual marketing budget. Global GTM teams with dedicated RevOps function.

---

## Variant 10: AI-Native Signal-to-Sequence Engine

### Description
A modern, AI-first architecture where any signal automatically generates a fully personalized, context-aware outreach sequence — no human writing required. The AI receives: signal type + company context + ICP persona + similar case studies → outputs a 3-5 touch sequence unique to that prospect. Executed across email, Telegram, and LinkedIn.

### Architecture Diagram
```
ANY SIGNAL INPUT             AI CONTEXT BUILDER             SEQUENCE GENERATOR
┌──────────────┐
│ Funding event│──────┐
│ Job change   │      │     ┌──────────────────────────────────────────────┐
│ Website visit│      │     │              AI CONTEXT BUILDER              │
│ Tech change  │      ├────▶│              (n8n AI Agent)                  │
│ Hiring signal│      │     │                                              │
└──────────────┘      │     │  Inputs assembled:                           │
                      │     │  - Signal: "Company raised $12M Series A"    │
                      │     │  - Company: domain → Clearbit/Apollo profile  │
                      │     │  - Persona: "CMO, 200-person company, Russia" │
                      │     │  - Pain map: our analytics value props        │
                      │     │  - Case studies: similar companies we helped  │
                      │     │  - Tone: professional, Russian/English select │
                      │     │                                              │
                      │     │  LLM call (claude-4.5-haiku):               │
                      │     │  → Generate 5-touch sequence:               │
                      │     │    T+0:  First touch (signal hook)           │
                      │     │    T+3:  Case study send                     │
                      │     │    T+7:  ROI question                        │
                      │     │    T+11: Video/demo offer                   │
                      │     │    T+15: Break-up message                   │
                      │     └──────────────────────────────────────────────┘
                                         │
                         ┌───────────────▼──────────────────────────────────┐
                         │          SEQUENCE ROUTER                          │
                         │                                                   │
                         │  Language detect: Russian phone → Russian lang    │
                         │  Channel detect: has TG username → add TG touch  │
                         │  LinkedIn found → add LI InMail at T+5           │
                         │                                                   │
                         │  Push to execution:                               │
                         │  - Instantly.ai: email touches                    │
                         │  - Telegram Bot: TG touch if applicable           │
                         │  - HeyReach: LinkedIn touch if applicable         │
                         └───────────────────────────────────────────────────┘
                                         │
                         ┌───────────────▼─────────────────────────────────┐
                         │    RESPONSE DETECTION + LEARNING LOOP           │
                         │                                                  │
                         │  Track: reply rate per signal type × touch #    │
                         │  A/B: which AI-generated subject lines win?     │
                         │  Feed back: winning patterns → system prompt    │
                         └──────────────────────────────────────────────────┘
```

### Tech Stack
- **AI model:** claude-4.5-haiku (fast, cheap, multilingual)
- **Orchestration:** n8n AI Agent node + Python post-processor
- **Context assembly:** Apollo.io (company data) + Clearbit (firmographics)
- **Signal feeds:** Crunchbase + RB2B + Apify (multiple sources)
- **Email:** Instantly.ai (3-5 touch email sequence)
- **Telegram:** CRMchat or custom Aiogram bot
- **LinkedIn:** HeyReach (from Workflow #12 and #18 in research)
- **Analytics:** Google Sheets → Looker Studio (reply rate tracking)

### AI Prompt Architecture
```
SYSTEM PROMPT (fixed):
You are an outreach specialist for {company_name}, a B2B marketing analytics
firm. Our value proposition: [VALUE_PROPS]. Our case studies: [CASE_STUDIES].
Tone: professional, direct, no fluff. Always reference the specific signal.

USER PROMPT (dynamic per prospect):
Signal: {signal_type} — {signal_detail}
Prospect: {first_name} {last_name}, {title} at {company}
Company context: {apollo_description}. {employees} employees. {sector}.
Generate a 5-touch email sequence in {language}. 
Each touch < 100 words. Touch 1 must reference the signal specifically.
```

### Data Flow
1. Signal event fired from any source (cron or webhook)
2. n8n: assemble context object (signal + company + persona + case studies)
3. claude-4.5-haiku: generate full 5-touch sequence (all in one API call)
4. Language detection: if Russian phone prefix → generate in Russian
5. Channel router: add Telegram touch if @username found; LinkedIn if profile found
6. Instantly.ai receives email sequence JSON → activates
7. Telegram Bot sends touch at T+5 if email opened but no reply
8. Reply detected → pause sequence → notify rep → CRM deal created

### Automation Level
- End-to-end (signal to sequence): 95% automated
- Language adaptation: 100% automated
- Channel routing: 100% automated
- Reply detection + sequence pause: 100% automated
- Human: only reviews qualified responses

### Cost Estimate
| Component | Monthly |
|-----------|---------|
| claude-4.5-haiku API | $30–100 (5K sequences = ~$0.01 each) |
| n8n (self-hosted) | $20 |
| Apollo.io | $49 |
| Crunchbase/Apify (signals) | $49–99 |
| Instantly.ai | $37 |
| HeyReach (LinkedIn) | $49 |
| **Total** | **$234–354** |

### Complexity
**Medium.** n8n AI Agent node handles the LLM call. Main work: system prompt engineering, context assembly pipeline, language detection logic. 2–3 weeks to build and test.

### Pros
- Fully personalized sequences for every prospect — no templates
- Handles Russian and English natively (claude-4.5-haiku)
- Any signal type can trigger any sequence
- Self-improving: winning patterns fed back to prompts
- Scales to thousands of sequences per month cheaply

### Cons
- LLM quality varies — requires extensive prompt testing
- AI can occasionally produce wrong language or tone
- No guarantee of factual accuracy without RAG (company data may be wrong)
- Depends on Apollo context quality (garbage in = garbage out)

### Best Suited For
Teams that prioritize personalization over volume. Analytics companies with strong ICP definition and multiple case studies to train the AI on. Especially powerful for Russia + Global bilingual outreach.

---

## Signal Prioritization Framework

```
SIGNAL QUALITY RANKING (conversion potential):
┌─────────────────────────────────────────────────────────────────┐
│  Rank 1: CHAMPION signals (past customer changed jobs)           │
│          Expected reply rate: 25–40%                            │
│          Architecture: Variant 4                                 │
│                                                                  │
│  Rank 2: FIRST-PARTY signals (visited your pricing page 3+ days)│
│          Expected reply rate: 20–35%                            │
│          Architecture: Variant 1                                 │
│                                                                  │
│  Rank 3: FUNDING signals (just raised Series A/B/C)             │
│          Expected reply rate: 15–25%                            │
│          Architecture: Variant 2                                 │
│                                                                  │
│  Rank 4: HIRING signals (posting for roles your product solves) │
│          Expected reply rate: 12–20%                            │
│          Architecture: Variant 3                                 │
│                                                                  │
│  Rank 5: TECH CHANGE signals (dropped/added competitor tool)    │
│          Expected reply rate: 10–18%                            │
│          Architecture: Variant 5                                 │
│                                                                  │
│  Rank 6: THIRD-PARTY INTENT (G2 research, Bombora keyword)      │
│          Expected reply rate: 8–15%                             │
│          Architecture: Variant 9                                 │
└─────────────────────────────────────────────────────────────────┘
```

## Decision Guide

```
START HERE: What is your budget?
│
├── BUDGET < $300/mo
│   ├── Have website traffic (500+/mo)? → Variant 1 (Website Visitor)
│   ├── Have past customers / champions? → Variant 4 (Champion Tracking)
│   └── Russia-primary, no prior customers? → Variant 3 (Hiring Signal)
│
├── BUDGET $300–1000/mo
│   ├── Want AI-first personalization? → Variant 10 (AI-Native)
│   ├── Want maximum signal coverage? → Variant 7 (n8n Multi-Signal)
│   ├── Focused on tech displacement? → Variant 5 (Technographic)
│   ├── Russia-primary market? → Variant 6 (Russia Stack)
│   └── Want no-code / Clay approach? → Variant 8 (Clay GTM)
│
└── BUDGET $1000+/mo
    ├── Startup/growth targeting? → Variant 2 (Funding Pipeline) + Variant 3
    ├── Enterprise ABM? → Variant 9 (ABM Signal Orchestration)
    └── Full stack? → Combine Variants 1+4+3 in n8n (Variant 7)

SPEED CONSIDERATION:
- Need results in 1 week → Variants 1, 4, 8 (Clay)
- Can invest 2-4 weeks → Variants 2, 3, 5, 6, 10
- Long-term investment → Variants 7, 9

RUSSIA-FIRST:
- Must use SPARK-Interfax + HH.ru → Variant 6
- Combine with Variant 10 for AI personalization in Russian
```

---

*Research basis: Reports 01–04 (tools, libraries, templates, guides) | April 2026*
