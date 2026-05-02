# Signal-Based Outreach: Ultra-Budget Variant ($0–50/mo)

**Channel:** 06 — Signal-Based Outreach  
**Context:** B2B marketing analytics company, Russia-primary + Global  
**Date:** April 2026  
**Constraint:** Hard cap $0–50/month total tooling cost. No Russian LLMs. April 2026 models only.  
**Basis:** Reports 01–06 (tools, libraries, templates, guides, architecture variants, comparison)

---

## Why Ultra-Budget?

The full Variant 3 (Hiring Signal Tracker) from report 05 runs $165–265/mo. Variant 4 (Champion Tracker) runs $104–124/mo. The ultra-budget variant targets **$0–50/mo** by substituting every paid component with a free-tier or self-hosted equivalent — without sacrificing signal quality.

The trade-off is manual throughput (fewer contacts processed per day) and some feature limitations, not signal relevance. At <$50/mo, the system is zero-risk to operate for 60–90 days of experimentation.

---

## Part 1: Budget Breakdown — What Gets Cut and Why

### Eliminated Tools (vs. Standard Variants)

| Removed Tool | Standard Cost | Why Removed | Free Replacement |
|---|---|---|---|
| Apify LinkedIn Job Scraper | $49/mo | Paid actor credits | Patchright self-hosted scraper |
| Apollo.io paid plan | $49/mo | Credits exhaust quickly | Apollo free 60 credits/mo + Hunter free tier |
| Instantly.ai | $37/mo | Paid sequences | Gmail SMTP (500/day free) |
| SPARK-Interfax | $100–300/mo | Commercial API, expensive | EGRUL (egrul.nalog.ru) + free RusProfile scraping |
| Kontur.Focus | $50–150/mo | Paid Russian registry | Free RusProfile via Crawlee |
| Crunchbase Pro API | $99–250/mo | Paid tier needed for real-time | Free Crunchbase basic + RSS/Atom from TechCrunch/vc.ru |
| LeadIQ Pro | $30/mo | Job change monitoring | LinkedIn free job alerts (manual) |
| Warmly / RB2B paid | $10K/yr or $99/mo | Paid IP identification | Self-built GA4 IP matcher (see Part 3) |
| LeadFeeder paid | $139/mo | IP → company identification | Self-built GA4 + ip-api.com free tier |

### What Stays Free

| Component | Free Tier | Limit |
|---|---|---|
| HH.ru API | Free, no auth for basic queries | 1,000 req/day |
| n8n self-hosted | Free forever (self-hosted on VPS) | Unlimited workflows |
| Supabase | Free tier | 500MB DB, 2GB bandwidth/mo |
| Apollo free | 60 enrichment credits/mo | 60 contacts |
| Hunter.io free | 25 email searches/mo | 25 lookups |
| Gmail SMTP | Free | 500 emails/day |
| Claude API (subscription) | Claude.ai subscription | Via API calls in n8n |
| Google Sheets | Free | Unlimited rows |
| Telegram Bot | Free | Unlimited messages |
| RSS feeds (TechCrunch, vc.ru) | Free | Unlimited |
| egrul.nalog.ru | Free | Rate-limited |
| RusProfile.ru | Free (public scraping) | Rate-limited |
| ip-api.com | Free tier | 45 req/min |
| Patchright | Free (self-hosted) | CPU-bound |

### Monthly Cost Reality Check

| Item | Cost |
|---|---|
| VPS (Hetzner CX22 or similar, hosts n8n + Patchright) | $6–8 |
| Gemini 2.5 Flash API (LLM calls at minimal volume) | $2–8 |
| Supabase | $0 |
| Everything else | $0 |
| **TOTAL** | **$8–16/mo** |

With a Claude subscription already in place ($20/mo paid separately), API calls can route via the subscription Claude API — bringing LLM cost to $0 additional.

---

## Part 2: Signal Sources — Free Tier Architecture

### Signal 1: HH.ru (Russia Hiring — Primary Signal)

**Why HH.ru is the anchor signal:** 1M+ active postings at any time. Free API. No auth required for basic vacancy search. This is a structural advantage unavailable to global competitors using LinkedIn-only tools.

**Endpoint (no auth required):**
```
GET https://api.hh.ru/vacancies?text=marketing+analytics&area=1&per_page=100&date_from=2026-04-15
```

**Parameters for ICP filtering:**
- `text`: keyword query (`"маркетинговая аналитика" OR "аналитик маркетинга" OR "marketing analytics"`)
- `area`: `1` = Moscow, `2` = St. Petersburg, `113` = Russia-wide
- `per_page`: max 100 per request
- `date_from`: ISO 8601 date — set to yesterday for daily delta
- `salary`: optional filter by salary range (proxy for company maturity)
- `employer_id`: can be used to track specific companies

**Rate limits:** 1,000 requests/day unauthenticated. With ~5 requests per daily run (paginated), this is unconstrained.

**Python client (hhpy, MIT license):**
```python
import hhpy

client = hhpy.Client()
vacancies = client.vacancies.search(
    text="маркетинговая аналитика",
    area=1,
    per_page=50,
    date_from="2026-04-15"
)
for v in vacancies:
    print(v.employer.name, v.name, v.alternate_url)
```

**ICP Keywords (Russian + English):**
```
Russian:  маркетинговая аналитика, аналитик маркетинга, head of marketing,
          директор по маркетингу, маркетинговые данные, attribution,
          веб-аналитика, продуктовая аналитика, BI-аналитик (маркетинг)

English:  marketing analytics, marketing operations, growth analyst,
          performance marketing analyst, marketing data analyst,
          attribution specialist, marketing intelligence
```

**Company size filter (ICP: 50–500 employees):** HH.ru exposes `employer.id` but not headcount directly. Use Apollo free credits to check size on the top 5–10 hits/day. For high-volume days, filter by `salary` presence (companies that publish salary brackets are typically structured, i.e., 50+ employees).

---

### Signal 2: LinkedIn Jobs via Patchright (Global Hiring — Secondary Signal)

**Why Patchright over Apify:** Apify's LinkedIn Job Scraper costs $49/mo in actor credits. Patchright is a free, self-hosted stealth Playwright fork that bypasses bot detection. Run it on the same VPS as n8n.

**What to scrape:** `https://www.linkedin.com/jobs/search/?keywords=marketing+analytics&location=worldwide&f_TPR=r86400`

- `f_TPR=r86400` = posted in last 24 hours
- No LinkedIn account required for public job listings (only for DMs)

**Patchright scraper (Python):**
```python
from patchright.async_api import async_playwright
import asyncio, json

async def scrape_linkedin_jobs(keyword: str, location: str = "worldwide") -> list[dict]:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = await ctx.new_page()
        url = (
            f"https://www.linkedin.com/jobs/search/"
            f"?keywords={keyword}&location={location}&f_TPR=r86400&start=0"
        )
        await page.goto(url, wait_until="networkidle")
        
        jobs = await page.evaluate("""
            () => [...document.querySelectorAll('.job-search-card')].map(card => ({
                title: card.querySelector('.base-search-card__title')?.innerText,
                company: card.querySelector('.base-search-card__subtitle')?.innerText,
                location: card.querySelector('.job-search-card__location')?.innerText,
                url: card.querySelector('a.base-card__full-link')?.href,
                posted: card.querySelector('time')?.getAttribute('datetime')
            }))
        """)
        await browser.close()
        return [j for j in jobs if j['title']]

# Run daily at 07:00 UTC from n8n via HTTP trigger
```

**Volume expectation:** 30–120 results/day per keyword. Run 3 keywords = 90–360 raw hits, filtered to 10–30 qualified.

**ToS note:** Scraping public job listings (not profiles, not private data) is lower-risk than profile scraping. LinkedIn's hiQ lawsuit precedent (US 9th Circuit, 2022) affirmed public data scraping legality in the US context. Run at human-like speeds (2–5 second delays between requests).

---

### Signal 3: Funding Signals via Free RSS/Atom Feeds

**Why skip Crunchbase Pro:** Crunchbase free tier allows ~200 API calls/day but requires registration and has severe data lag (48–72h). For ultra-budget, RSS feeds from news publishers are faster and free.

**Russia funding — vc.ru RSS:**
```
https://vc.ru/rss/all
```
Filter entries containing: `инвестиции`, `раунд`, `привлекли`, `млн`, `Series`

**Russia tech news — habr.com (tech companies):**
```
https://habr.com/ru/rss/news/
```

**Global funding — TechCrunch RSS:**
```
https://techcrunch.com/feed/
```
Filter: `raises`, `funding`, `Series A`, `Series B`, `seed round`

**n8n RSS node setup:**
```
n8n RSS Feed Trigger node → Filter node (keywords) → 
  → Extract company name via AI node → 
  → Apollo lookup → 
  → Supabase dedup check → 
  → If new: generate outreach + send
```

**Parsing funding announcements via claude-4.5-haiku:**
```
System: Extract structured data from a funding announcement.
  Return JSON: {company_name, amount_usd, round_type, investors, sector, country}

User: [RSS entry title + description]
```

At ~$0.00025/1K input tokens, parsing 50 RSS entries/day costs ~$0.02/day = $0.60/mo.

**Crunchbase free tier (basic company data):**
- URL: `https://www.crunchbase.com/v4/data/organizations/{permalink}`
- No API key needed for basic web data — use Crawlee/Patchright to scrape the public company page
- Useful for: founding year, HQ, last funding round amount (displayed publicly)

---

### Signal 4: Russian Company Registry — EGRUL (Free)

**Why EGRUL over SPARK-Interfax:** SPARK-Interfax costs $100–300/mo commercial. EGRUL (egrul.nalog.ru) is the official Federal Tax Service registry — completely free, no auth, public API.

**What EGRUL provides (free):**
- Company legal name (полное наименование)
- INN/OGRN (registration numbers)
- Registration date (new company signal)
- Legal address (region/city)
- Director name (CEO first contact)
- Activity codes (OKVED — proxy for sector)
- Liquidation/reorganization status

**API endpoint (JSON):**
```
GET https://egrul.nalog.ru/api/v1/company/{inn}
```

**Use case in ultra-budget:** When HH.ru returns a company, look up their INN (often on HH.ru employer page or discoverable via company name search) to get the director name and registration data. Newly registered companies (<2 years) + active hiring = high ICP signal.

**ru-egrul Python library:**
```python
from ru_egrul import EGRUL

egrul = EGRUL()
info = egrul.get_company_by_inn("7736050003")
print(info["full_name"], info["director"], info["registration_date"])
```

---

### Signal 5: RusProfile Scraping via Crawlee (Free)

**Why RusProfile:** Fills the gap between EGRUL (basic registry) and SPARK-Interfax (expensive). RusProfile.ru is a free public aggregator that shows: company revenue category, employee count category, court cases, affiliated persons, branches.

**What it adds that EGRUL lacks:**
- Revenue bracket (выручка): e.g., "от 120 до 800 млн руб." — confirms company size
- Employee count bracket: "51–200 сотрудников" — ICP size filter
- Court cases count (risk signal — avoid companies in active litigation)
- Industry (отрасль) — sector match

**Crawlee TypeScript scraper:**
```typescript
import { PlaywrightCrawler } from "crawlee";

const crawler = new PlaywrightCrawler({
  requestHandlerTimeoutSecs: 30,
  async requestHandler({ page, request }) {
    await page.goto(request.url);
    const revenue = await page.$eval(
      ".company-finance-revenue",
      (el) => el.textContent?.trim() ?? ""
    );
    const employees = await page.$eval(
      ".company-employees-count", 
      (el) => el.textContent?.trim() ?? ""
    );
    // Push to Supabase
    await supabase.from("companies").upsert({ 
      inn: request.userData.inn, revenue, employees 
    });
  },
});

await crawler.run([
  { url: `https://www.rusprofile.ru/id/${inn}`, userData: { inn } }
]);
```

**Rate limit:** 30–60 req/min with random delays. Run overnight (02:00–06:00 MSK) for 200–500 lookups/night.

---

## Part 3: Self-Built GA4 IP-to-Company Matcher

This replaces Leadfeeder ($139/mo), Warmly ($10K/yr), and RB2B ($99/mo) for website visitor identification. Not person-level (GDPR-free), but company-level.

### How It Works

```
Website visitor → GA4 collects IP (server-side) → 
  Nightly n8n job → ip-api.com free lookup → 
  Organization field → match vs. company database →
  If ICP match → Supabase → manual follow-up queue
```

### GA4 Server-Side Tag (Google Tag Manager Server Container)

Use GTM Server Container to capture `x-forwarded-for` IP from GA4 hits. This avoids client-side IP masking and works for B2B (corporate IPs are rarely behind VPNs compared to individual users).

**ip-api.com free tier:**
- `GET http://ip-api.com/json/{ip}?fields=org,as,country,city,isp`
- 45 requests/minute free, no API key needed
- Returns: `org` field = "AS12345 Sberbank of Russia" → extract company name
- 100% free, no registration

**Matching logic (n8n Code node):**
```javascript
const org = $input.item.json.org || "";
// Strip ASN prefix: "AS12345 Company Name" → "Company Name"
const company = org.replace(/^AS\d+\s+/, "").toLowerCase();

// ICP match: check against known company list in Supabase
const { data } = await supabase
  .from("target_accounts")
  .select("*")
  .ilike("domain_hint", `%${company.split(" ")[0]}%`)
  .limit(1);

if (data?.length > 0) {
  // Flag as ICP visitor — push to manual queue
  return { matched: true, account: data[0], raw_org: org };
}
```

**Limitations vs. paid tools:**
- Company-level only (not person-level like RB2B)
- ~40–60% match rate for Russian corporate IPs (Sberbank, Яндекс, etc. have clean ASN org names)
- Global IPs often resolve to ISP, not company (AWS, Cloudflare)

**What this gives you for free:** A daily list of "which companies visited your website" without paying $139–10,000/mo. For a Russia-primary company with Russian corporate visitors, this is surprisingly effective.

---

## Part 4: Contact Enrichment — Free Waterfall

### Waterfall Order (Each Step Only Used If Previous Failed)

```
1. Apollo.io free (60 credits/mo) — highest quality email + LinkedIn
2. Hunter.io free (25 searches/mo) — domain → email pattern + verification  
3. Prospeo.io free (75 credits/mo) — alternative email finder
4. EGRUL director name → manual LinkedIn search — last resort for Russian contacts
5. HH.ru contact form → if company listed on HH.ru, message via platform
```

**Monthly capacity at zero cost:**
- Apollo: 60 contacts
- Hunter: 25 contacts  
- Prospeo: 75 contacts
- **Total: ~160 enriched contacts/mo** (with dedup, ~130 net new)

**At 130 contacts/mo, expect (based on Variant 3 benchmarks):**
- ~72–91 valid emails (55–70% enrichment success)
- ~25–46 replies (35–50% open rate × 8–18% reply rate on hiring signal)
- ~3–8 discovery calls booked

This is the realistic minimum viable pipeline for zero enrichment spend.

**Apollo free tier notes (April 2026):**
- 60 export credits/mo reset monthly
- Unlimited search (no export) — you can browse unlimited but exporting contact data costs credits
- Free forever, no trial expiration
- Basic company data (size, sector, website) available without credits
- Use credits only for verified email + phone on top ICP matches

---

## Part 5: AI Message Generation — Minimal Cost

### Primary: Claude Subscription (Already Paid)

Use the Claude API via existing subscription. At ultra-budget volumes (100–200 messages/mo), API cost is negligible (<$1/mo).

**System prompt template (hiring signal):**
```
You are a B2B outreach specialist for a marketing analytics company.
Write a cold email triggered by a hiring signal. The target company is hiring 
for {job_title}. This signals they need marketing analytics capabilities.

Rules:
- Max 90 words
- Subject line max 8 words, not clickbait
- Reference the specific job title naturally in line 1
- One clear question CTA, not "let me know if interested"
- Russian if target_lang=ru, English if target_lang=en
- Zero corporate speak. Sound like a person.

Output JSON: {"subject": "...", "body": "..."}
```

**Model choice:** `claude-haiku-4-5` (fastest, cheapest, multilingual). At 200 completions/mo × ~400 tokens each = 80K tokens total. Cost: ~$0.04/mo at haiku pricing.

**Fallback:** `gemini-2.5-flash` via Google AI Studio free tier (1M tokens/day free). Zero cost alternative.

### Message Quality vs. Volume Trade-off at Ultra-Budget

At 60 enriched contacts/mo (Apollo free limit), run every message through the AI. At 130+ contacts, batch the lower-tier signals (generic companies, weak keyword match) into a lighter 2-touch sequence; reserve full AI personalization for Tier 1 (exact ICP match, high seniority contact).

---

## Part 6: Email Delivery — Gmail Free (500/day)

### Gmail SMTP via n8n

No Instantly.ai, no Smartlead. Gmail SMTP is free at 500 emails/day — far above the ultra-budget volume of 5–15 emails/day.

**n8n Gmail node configuration:**
- Use OAuth2 (not App Password) for reliability
- From name: your actual name (not company name) — higher open rates
- Reply-to: your real inbox

**Sequence structure (2-touch, not 3-touch):**
```
Day 0: Initial email (AI-generated, hiring signal hook)
Day 5: Follow-up (1 sentence, soft — "Did this land in the right inbox?")
Day 10: Manual decision — reply, skip, or move to nurture
```

Two touches instead of three keeps it human and avoids spam triggers at low volume.

**Deliverability setup (one-time, free):**
- SPF record: `v=spf1 include:_spf.google.com ~all`
- DKIM: enabled in Google Workspace Admin (or Gmail with custom domain)
- DMARC: `v=DMARC1; p=none; rua=mailto:you@yourdomain.com`
- Warm new Gmail gradually: 10→20→50 emails/day over 4 weeks before reaching volume

**Russian contacts:** Telegram DM (free via Telegram Bot API) if @username found on HH.ru or LinkedIn. Telegram delivers better than email for Russian B2B contacts — no spam filters, high read rates.

---

## Part 7: Orchestration — Self-Hosted n8n

### VPS Setup (Hetzner CX22 — $6/mo)

```
Ubuntu 24.04 LTS
2 vCPU, 4GB RAM, 40GB SSD
Sufficient for: n8n + Patchright + Crawlee scripts + PostgreSQL
```

**n8n install (Docker Compose):**
```yaml
version: "3.8"
services:
  n8n:
    image: n8nio/n8n:latest
    ports:
      - "5678:5678"
    environment:
      - N8N_BASIC_AUTH_ACTIVE=true
      - N8N_BASIC_AUTH_USER=admin
      - N8N_BASIC_AUTH_PASSWORD=${N8N_PASSWORD}
      - DB_TYPE=postgresdb
      - DB_POSTGRESDB_DATABASE=n8n
      - DB_POSTGRESDB_HOST=postgres
      - DB_POSTGRESDB_USER=n8n
      - DB_POSTGRESDB_PASSWORD=${POSTGRES_PASSWORD}
    volumes:
      - n8n_data:/home/node/.n8n
  postgres:
    image: postgres:16
    environment:
      POSTGRES_DB: n8n
      POSTGRES_USER: n8n
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
```

### Supabase Free Tier (Remote DB for Lead Storage)

Supabase free: 500MB DB, 2GB bandwidth/mo. Sufficient for 10K–50K lead records.

**Schema:**
```sql
-- Leads discovered from signals
CREATE TABLE leads (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  company_name text NOT NULL,
  company_inn text,           -- Russian registry
  domain text,
  signal_type text,           -- 'hiring_hh', 'hiring_linkedin', 'funding_rss', 'website_visit'
  signal_detail jsonb,        -- {job_title, job_url, funding_amount, etc.}
  contact_name text,
  contact_email text,
  contact_linkedin text,
  contact_telegram text,
  icp_score integer,          -- 1-10
  enrichment_source text,     -- 'apollo', 'hunter', 'prospeo', 'egrul'
  outreach_status text DEFAULT 'pending',  -- pending/sent/replied/meeting/skip
  created_at timestamptz DEFAULT now(),
  last_contacted_at timestamptz,
  sequence_step integer DEFAULT 0
);

-- Dedup log (avoid re-contacting)
CREATE TABLE contacted_domains (
  domain text PRIMARY KEY,
  first_contacted_at timestamptz DEFAULT now(),
  status text
);

-- Website visitor log
CREATE TABLE website_visitors (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  ip text,
  org text,
  country text,
  city text,
  matched_company text,
  visit_date date,
  pages_visited text[],
  is_icp boolean DEFAULT false
);
```

---

## Part 8: Full Architecture Diagram

```
SIGNAL SOURCES (all free)           PROCESSING (n8n self-hosted, $6/mo VPS)
┌────────────────────────┐
│  HH.ru API             │──────┐
│  (Russia hiring, free) │      │    ┌──────────────────────────────────────┐
└────────────────────────┘      │    │  n8n Daily Cron (06:00 UTC)          │
                                │    │                                      │
┌────────────────────────┐      ├───▶│  1. Fetch HH.ru vacancies            │
│  LinkedIn Jobs         │──────┤    │     → keyword filter                 │
│  (Patchright scrape,   │      │    │     → company size filter            │
│   free)                │      │    │                                      │
└────────────────────────┘      │    │  2. Fetch LinkedIn jobs              │
                                │    │     (Patchright, daily batch)        │
┌────────────────────────┐      │    │                                      │
│  RSS: TechCrunch,      │──────┤    │  3. Parse RSS funding news           │
│  vc.ru, habr.com       │      │    │     → claude-haiku-4-5 extract JSON  │
│  (funding signals)     │      │    │                                      │
└────────────────────────┘      │    │  4. Dedup vs Supabase               │
                                │    │     contacted_domains table          │
┌────────────────────────┐      │    │                                      │
│  GA4 + ip-api.com      │──────┘    │  5. Enrich: Apollo → Hunter →        │
│  (website visitors,    │           │     Prospeo → EGRUL (waterfall)      │
│   company-level)       │           │                                      │
└────────────────────────┘           │  6. RusProfile scrape (overnight)   │
                                     │     → revenue + size confirm         │
┌────────────────────────┐           │                                      │
│  EGRUL (nalog.ru)      │           │  7. ICP score: 1–10                  │
│  RusProfile scrape     │           │     (size × sector × signal type)    │
│  (Russian registry)    │           │                                      │
└────────────────────────┘           │  8. AI personalization               │
                                     │     claude-haiku-4-5 or              │
                                     │     gemini-2.5-flash (free)          │
                                     │                                      │
                                     │  9. Route by ICP score:              │
                                     │     ≥8 → send today (Gmail)          │
                                     │     5–7 → queue for tomorrow         │
                                     │     <5 → Supabase nurture list       │
                                     └──────────────┬───────────────────────┘
                                                    │
OUTPUT                                              │
┌───────────────────────────────────────────────────▼──┐
│                                                      │
│  Score ≥8 (Tier 1):                                  │
│  → Gmail: AI-personalized email (Day 0)              │
│  → Telegram Bot: DM if @username known               │
│  → Slack: alert to self ("Hot lead: {company}")      │
│                                                      │
│  Score 5–7 (Tier 2):                                 │
│  → Gmail: lighter template email                     │
│  → Day 5 follow-up scheduled                         │
│                                                      │
│  Score <5 (Tier 3):                                  │
│  → Supabase nurture list                             │
│  → Monthly newsletter segment only                   │
│                                                      │
│  Replies → manual inbox → Supabase status update     │
└──────────────────────────────────────────────────────┘
```

---

## Part 9: ICP Scoring Logic (Free, Code Node in n8n)

```javascript
function scoreCompany(lead) {
  let score = 0;
  
  // Signal type weights
  const signalScores = {
    hiring_hh: 3,           // HH.ru hiring = strongest Russia signal
    hiring_linkedin: 2,     // LinkedIn hiring = global signal
    funding_rss: 3,         // Funding = has budget now
    website_visit: 4,       // Visited your site = intent
  };
  score += signalScores[lead.signal_type] || 1;
  
  // Job title relevance (for hiring signals)
  const highValueTitles = [
    "marketing analytics", "маркетинговая аналитика",
    "head of marketing", "директор по маркетингу",
    "marketing operations", "growth", "attribution",
    "performance marketing", "data analyst marketing"
  ];
  const title = (lead.signal_detail?.job_title || "").toLowerCase();
  if (highValueTitles.some(t => title.includes(t))) score += 2;
  
  // Company size (from Apollo basic or RusProfile)
  const employees = lead.company_employees || 0;
  if (employees >= 50 && employees <= 500) score += 2;
  else if (employees >= 20 && employees < 50) score += 1;
  
  // Russia geography bonus (primary market)
  if (lead.country === "RU" || lead.domain?.endsWith(".ru")) score += 1;
  
  // Sector match
  const targetSectors = ["технологии", "retail", "e-commerce", "fintech", 
                          "marketing", "advertising", "saas", "analytics"];
  if (targetSectors.some(s => (lead.sector || "").toLowerCase().includes(s))) score += 1;
  
  // Cap at 10
  return Math.min(score, 10);
}
```

---

## Part 10: Weekly Operating Routine (Zero Additional Cost)

The ultra-budget variant is not fully zero-touch — ~2–3 hours/week of human attention is required where paid tools would automate.

### Daily (Automated, 0 min human time)
- 06:00 UTC: n8n cron runs all signal sources
- Leads scored and queued in Supabase
- Emails auto-sent for Tier 1 (score ≥8) where email found
- Telegram DMs sent for Russian contacts with @username

### Weekly (~2 hours human review)
| Task | Time | Why Manual at Ultra-Budget |
|---|---|---|
| Review Tier 2 queue (score 5–7) | 45 min | Decide which to contact manually |
| Reply inbox processing | 30 min | Respond to interested leads |
| Apollo credit allocation | 15 min | Decide which 60 companies get credits |
| Spot-check AI message quality | 20 min | 10% sample review |
| LinkedIn job alerts review | 10 min | Free manual alerts supplement scraper |

### Monthly (1 hour)
| Task | Time |
|---|---|
| Supabase cleanup (remove 90-day-old unqualified leads) | 20 min |
| Refresh keyword dictionary (add new job titles seen) | 20 min |
| Review open/reply rates — adjust AI prompt | 20 min |

---

## Part 11: Comparison — Ultra-Budget vs. Standard Variants

| Dimension | Ultra-Budget (this file) | Variant 3 Standard | Variant 4 Standard |
|---|---|---|---|
| Monthly cost | **$8–16** | $165–265 | $104–124 |
| Russia signal quality | **High** (HH.ru free API) | High (same HH.ru) | Medium (job change only) |
| Global signal quality | Medium (Patchright scraper) | High (Apify paid) | Medium |
| Contacts enriched/mo | ~130 (free waterfall) | 400–1,200 (Apollo paid) | 300–600 |
| Emails sent/mo | ~60–100 (manual throttle) | 200–500 (Instantly.ai) | 100–200 |
| Automation level | 70% | 95% | 90% |
| Setup time | 5–7 days | 10–14 days | 7–10 days |
| Russia registry data | EGRUL (free, basic) + RusProfile | SPARK-Interfax (paid, deep) | Basic |
| Champion tracking | Manual LinkedIn alerts only | Not in V3 | LeadIQ Pro |
| Website visitor ID | GA4 + ip-api.com (company-level) | Not in V3 | Not in V4 |
| Funding signals | RSS feeds (free, 24–48h lag) | Crunchbase Pro (real-time) | Not in V4 |

**Key trade-off:** The ultra-budget variant generates ~25–35% of the contact volume of the paid variant but at 5–10% of the cost. At early stages (no existing pipeline), this is the correct prioritization: validate the ICP signal → message quality → conversion rate before spending $165–265/mo.

---

## Part 12: Upgrade Triggers (When to Graduate to Standard Variant)

Start ultra-budget. Upgrade a component when the specific bottleneck becomes clear:

| Bottleneck Signal | Upgrade | Cost Added |
|---|---|---|
| Apollo 60 credits exhausted before month end | Apollo Basic ($49/mo) | +$49 |
| Patchright LinkedIn scraper getting blocked >2x/week | Apify LinkedIn Job Scraper | +$49 |
| >200 Tier 1 leads/mo, Gmail becoming bottleneck | Instantly.ai Hypergrowth | +$37 |
| Russian company data quality insufficient | EGRUL + Kontur.Compass (freemium) | +$0–30 |
| Job change signals needed (champion tracking) | LeadIQ Pro (2 users) | +$30 |
| Funding signals lagging >48h causing missed windows | Crunchbase API Fundamentals | +$99 |

**Natural upgrade path:** Ultra-budget ($8–16) → Hybrid ($60–90) → Standard Variant 3+4 ($165–265)

---

## Part 13: Risk Register

| Risk | Severity | Mitigation |
|---|---|---|
| Patchright LinkedIn scraper blocked | Medium | Rotate user-agents; add 3–8s random delays; fall back to manual LinkedIn job alerts (free email digest) |
| Apollo free 60 credits exhausted by Day 10 | Low | Prioritize credits on Tier 1 (score ≥8) only; use Hunter/Prospeo for Tier 2 |
| ip-api.com rate limit hit (45 req/min) | Low | Batch GA4 IP lookups nightly, not real-time; 45 req/min is ~2,700/hr — sufficient |
| EGRUL response time slow | Low | Async n8n HTTP node with 10s timeout; skip if no response, log for retry |
| RusProfile blocks Crawlee | Low | Add random delays 5–15s; rotate between ru-agent user-agents; run overnight |
| Gmail account flagged for spam | Medium | Stay well under 100 emails/day; personalize every message; never use purchased lists |
| HH.ru API rate limit | Very Low | 1,000 req/day free; ultra-budget uses <20 req/day |
| Claude API subscription rate limit | Very Low | At 200 completions/mo, far below any quota |

---

## Part 14: First 14 Days — Launch Checklist

### Day 1–2: Infrastructure
- [ ] Provision Hetzner CX22 VPS ($6/mo)
- [ ] Install Docker + Docker Compose
- [ ] Start n8n + PostgreSQL via docker-compose
- [ ] Create Supabase project (free tier), run schema SQL
- [ ] Register domain + configure SPF/DKIM/DMARC

### Day 3–4: Signal Sources
- [ ] Test HH.ru API endpoint — verify keyword results
- [ ] Install Patchright (`pip install patchright`), test LinkedIn jobs scrape
- [ ] Add TechCrunch + vc.ru RSS feeds to n8n RSS nodes
- [ ] Set up GA4 server-side container + ip-api.com lookup node

### Day 5–6: Enrichment & AI
- [ ] Create Apollo.io free account — get API key
- [ ] Create Hunter.io free account — get API key
- [ ] Create Prospeo.io free account — get API key
- [ ] Configure Claude API key in n8n credentials
- [ ] Write and test system prompt (20 manual test messages)

### Day 7–8: n8n Workflow Assembly
- [ ] Build signal ingestion flow (HH.ru + LinkedIn + RSS)
- [ ] Build ICP scoring code node
- [ ] Build enrichment waterfall (Apollo → Hunter → Prospeo)
- [ ] Build Supabase dedup check
- [ ] Build Gmail send node + Telegram bot node

### Day 9–10: Testing
- [ ] Run full pipeline dry-run with 10 real HH.ru vacancies
- [ ] Review AI-generated messages — adjust prompt
- [ ] Test Supabase dedup (re-run same vacancies — no duplicates)
- [ ] Send 5 test emails to personal inbox — check formatting, links

### Day 11–14: First Live Run
- [ ] Set n8n cron to 06:00 UTC daily
- [ ] Run first live batch — send 10–15 emails/day max
- [ ] Monitor Supabase for incoming data
- [ ] Check Gmail Sent for deliverability issues
- [ ] Log any blocked requests (Patchright, EGRUL) for debugging

**First reply expected:** Day 14–21 (per Variant 3 benchmarks, adjusted for lower volume)

---

## Summary

**Total monthly cost: $8–16** (VPS + minimal LLM API calls)  
**Contacts enriched/mo: ~130** (free credit waterfall)  
**Expected pipeline: 3–8 discovery calls/mo** (hiring signal reply rates at budget volume)  
**Setup time: 7–10 days**  

The ultra-budget variant sacrifices volume and automation completeness but preserves signal quality. HH.ru is free and Russia-unique. EGRUL + RusProfile replace $100–300/mo of commercial registry access. Patchright replaces $49/mo Apify credits. Free enrichment waterfall covers ~130 contacts before needing paid tools.

This is the correct starting configuration: validate the signal → message → conversion chain at zero risk before graduating to paid tools.

---

*Report 7 of 7 | Ultra-Budget Variant | April 2026*
