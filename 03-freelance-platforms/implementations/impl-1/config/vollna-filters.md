# Vollna.com Search Filters Configuration

Vollna is used as an RSS proxy for Upwork (since Upwork disabled native RSS in August 2024).
Vollna sits on top of Upwork's Business Manager API — it's the only compliance-safe way to get a real-time Upwork job feed without custom code.

## Setup Steps

1. Register at [vollna.com](https://vollna.com) → choose **Agency Plan** ($62/mo)
2. Connect your Upwork Business Manager account:
   - In Upwork: Settings → Membership & Connects → Business Manager
   - In Vollna: Settings → Connect Upwork → follow OAuth flow
3. Create a new "Search" in Vollna dashboard
4. Apply filters below
5. Copy the RSS feed URL from Vollna → paste into `.env` as `VOLLNA_RSS_URL`

---

## Recommended Filter Configuration

### Category Filters

**Include these Upwork categories:**
- Data Science & Analytics
- Business Intelligence & Reporting
- Analytics & Reporting
- Marketing Analytics
- Data Visualization
- Database Design & Administration (partial — check description)

**Exclude categories:**
- Data Entry (too low-value)
- Web Scraping (not our niche)
- Simple Excel Help (unless budget is clear)

---

### Keyword Filters (Vollna supports AND/OR/NOT logic)

**Must contain ANY of these keywords:**
```
analytics dashboard
marketing analytics
BI dashboard
business intelligence
attribution model
marketing mix model
MMM
data visualization
Tableau
Power BI
Looker
Google Analytics
GA4
customer segmentation
cohort analysis
funnel analysis
CAC
LTV
ROAS
revenue forecast
data pipeline
dbt
BigQuery
Snowflake
```

**Exclude jobs with these keywords** (noise filters):
```
logo
WordPress
SEO content
social media posts
virtual assistant
data entry
typing
transcription
video editing
graphic design
```

---

### Budget Filters

| Filter | Value | Rationale |
|--------|-------|-----------|
| Minimum hourly rate | $40/hr | Below this = unrealistic expectations |
| Minimum fixed budget | $500 | Below this = not worth our time |
| Maximum budget | No limit | High-value clients welcome |

**Note:** Upwork often hides budgets. Set minimum as a floor; jobs with no budget listed still appear and some are high-value clients who hide budget intentionally.

---

### Client Quality Filters (use if on Vollna Agency plan)

| Filter | Recommended Setting |
|--------|-------------------|
| Client rating | ≥ 4.0 stars |
| Client payment verified | Yes (required) |
| Client hire rate | ≥ 30% |
| Total spent | ≥ $1,000 (excludes brand new clients with no history) |
| Connects required | Any (don't filter by connects) |

---

### Job Type Filters

| Filter | Setting |
|--------|---------|
| Job type | Both (hourly + fixed price) |
| Experience level | Expert preferred, but include Intermediate |
| Project length | Any (includes short-term for relationship building) |
| Proposals | < 20 (less competitive) — optional, may miss good jobs |

---

### Geography Filters (optional)

**Preferred client locations** (higher average budget):
- United States
- United Kingdom
- Canada
- Australia
- Germany
- Netherlands
- Switzerland

**You can leave this unfiltered** — the AI scoring will weight budget and description quality regardless of client location.

---

### Vollna Alert Settings

- **Frequency:** Real-time (new jobs appear in RSS within 2-5 minutes)
- **RSS format:** Atom or RSS 2.0 (both work with n8n)
- **Max items per feed:** 50 (Vollna default)

---

## RSS Feed URL Format

After creating your search in Vollna, the RSS URL looks like:
```
https://www.vollna.com/rss/feed/YOUR_UNIQUE_FEED_ID.xml
```

Test it by opening in browser — you should see XML with `<item>` elements.

---

## Alternative: Apify Upwork Scraper

If Vollna changes pricing or breaks, use Apify as fallback:

1. Sign up at [apify.com](https://apify.com) → Starter plan ($39/mo)
2. Find actor: `bebity/upwork-scraper`
3. Configure same keyword/category filters
4. Set up scheduled run → export to RSS or webhook → connect to n8n

Apify is slightly less real-time (~15min delay vs Vollna's ~5min) but more stable long-term.
