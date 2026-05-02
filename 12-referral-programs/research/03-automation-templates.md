# Automation Templates for Referral & Affiliate Program Management

**Research scope:** Fully automated referral/affiliate program management — n8n, Make.com, Zapier workflows and templates.
**Target context:** B2B marketing analytics company. Referral tracking, partner management, reward distribution.
**Date:** 2026-04-16

---

## Summary Table

| # | Template Name | Platform | Complexity | Setup Time | Source URL |
|---|---------------|----------|------------|------------|------------|
| 1 | Automated Referral Reward System with Email Verification and Visual Coupons | n8n | Medium | 2–3 h | https://n8n.io/workflows/10161-automated-referral-reward-system-with-email-verification-and-visual-coupons/ |
| 2 | Add the Affiliate to a Program Automatically (Tapfiliate) | n8n | Low | 30 min | https://n8n.io/workflows/936-add-the-affiliate-to-a-program-automatically/ |
| 3 | Amazon Affiliate Marketing Automation (Google Sheets → Facebook) | n8n | Low-Medium | 1–2 h | https://n8n.io/workflows/7422-amazon-affiliate-marketing-automation/ |
| 4 | Amazon Affiliate Links to Mastodon with AI Descriptions & Shlink Tracking | n8n | Low-Medium | 1–2 h | https://n8n.io/workflows/4935-amazon-affiliate-links-to-mastodon-with-ai-descriptions-and-shlink-tracking/ |
| 5 | Affiliate Competitor Tracking & Analysis with AI, Bright Data, Sheets & Slack | n8n | High | 20–30 min (template) | https://n8n.io/workflows/10176-affiliate-competitor-tracking-and-analysis-with-ai-bright-data-sheets-and-slack/ |
| 6 | Customer Onboarding Automation with HubSpot, Email Sequences and Team Alerts | n8n | Medium | 2–4 h | https://n8n.io/workflows/5676-customer-onboarding-automation-with-hubspot-email-sequences-and-team-alerts/ |
| 7 | Automate Welcome Emails with Discount Codes via Mailchimp and Gmail | n8n | Low | 1 h | https://n8n.io/workflows/7774-automate-welcome-emails-with-discount-codes-via-mailchimp-and-gmail/ |
| 8 | Send Automated Discount Vouchers to High-Value Magento 2 Customers with Gmail | n8n | Medium | 2–3 h | https://n8n.io/workflows/6982-send-automated-discount-vouchers-to-high-value-magento-2-customers-with-gmail/ |
| 9 | Automate NPS Survey Collection & Response Handling with GoHighLevel, Gmail & Notion | n8n | Medium | 2–3 h | https://n8n.io/workflows/9227-automate-nps-survey-collection-and-response-handling-with-gohighlevel-gmail-and-notion/ |
| 10 | Track Customer NPS Scores Across Platforms with Bright Data and OpenAI | n8n | High | 3–5 h | https://n8n.io/workflows/5967-track-customer-nps-scores-across-platforms-with-bright-data-and-openai/ |
| 11 | Referral Factory ↔ n8n Integration (End-to-End) | n8n | Medium | 2–4 h | https://n8n.io/integrations/referral-factory/ |
| 12 | Make.com — Add Viral Loops Participants to a ReferralHero Campaign | Make.com | Low | 30 min | https://www.make.com/en/templates/5348-add-new-viral-loops-participants-to-a-referralhero-campaign |
| 13 | Make.com — Referral Factory Full Scenario (Enroll → Qualify → Reward) | Make.com | Medium | 2–3 h | https://www.make.com/en/integrations/referral-factory |
| 14 | Zapier — Affiliate Program Slack Notification (GrowSurf / FirstPromoter) | Zapier | Low | 30–60 min | https://zapier.com/shared/affiliate-program-slack-automation/6b9a83d7f9409c0535a941cbcd2f11565a4b3779 |
| 15 | Tapfiliate + Wise Payout Transfer Pipeline | n8n | Medium | 2–3 h | https://n8n.io/integrations/tapfiliate/and/wise/ |

---

## Detailed Workflow Descriptions

---

### 1. Automated Referral Reward System with Email Verification and Visual Coupons

**Platform:** n8n
**Category:** Referral Tracking + Coupon Generation + Notification
**Source:** https://n8n.io/workflows/10161-automated-referral-reward-system-with-email-verification-and-visual-coupons/
**Complexity:** Medium
**Setup Time:** 2–3 hours

#### Description

Transforms a referral program into a fully automated, fraud-resistant system. Accepts any form submission (Jotform, Typeform, Google Forms, or webhook), validates the referrer email, generates a visually branded coupon, and sends it via email — with every submission logged for analytics.

#### Step-by-Step Flow

```
[Webhook Trigger] ─► [Capture Form Data]
    │  referrer email, referred friend, campaign info
    ▼
[Email Verification Node]
    │  validate email format + domain existence (VerifiEmail or similar)
    │  on invalid → [Error Response / Reject Node]
    ▼
[Fraud Check]
    │  deduplicate against existing referral DB (Google Sheets / Airtable)
    ▼
[Generate Coupon Code]
    │  unique code per referrer (crypto/random + prefix logic)
    ▼
[Build Visual Coupon] ─► HTML template renderer (inline CSS)
    │  inject brand logo, code, expiry date, referrer name
    ▼
[Send Email via Gmail / SMTP]
    │  personalized reward email with embedded visual coupon
    ▼
[Log to Google Sheets / Airtable]
    │  referrer, friend, campaign, timestamp, coupon code
    ▼
[Optional: Slack / Telegram Alert]
    │  notify team about new verified referral
```

#### Architecture Diagram

```
Form/Webhook
    │
    ├─► Email Validator ──── (fail) ──► Reject + Log
    │
    ├─► Duplicate Check ─── (dupe) ──► Skip + Log
    │
    ├─► Code Generator (UUID/custom format)
    │
    ├─► HTML Coupon Builder (template engine)
    │
    ├─► Gmail / SMTP Send
    │
    └─► Google Sheets Logger ──► Analytics Dashboard
```

#### Connected Tools

- Webhook (Jotform, Typeform, Google Forms, or custom)
- Email verification service (VerifiEmail or HTTP API)
- Gmail / SMTP node
- Google Sheets (logging and deduplication)
- Optional: Slack or Telegram for team alerts

#### Key Features

- Fraud prevention: email verification before reward
- Professional branding: customizable coupon designs with inline CSS
- Full automation: zero manual work post-setup
- Analytics-ready: every submission logged with full details
- Scalable: handles unlimited submissions

---

### 2. Add the Affiliate to a Program Automatically (Tapfiliate)

**Platform:** n8n
**Category:** Partner Onboarding + Affiliate Management
**Source:** https://n8n.io/workflows/936-add-the-affiliate-to-a-program-automatically/
**Complexity:** Low
**Setup Time:** 30 minutes

#### Description

Eliminates the manual gap in affiliate onboarding. When a new affiliate registers (via form, webhook, or CRM event), the workflow creates the affiliate in Tapfiliate, attaches metadata, and enrolls them in a program — then optionally pushes data to CRM and sends alerts.

#### Step-by-Step Flow

```
[Trigger: Webhook / Form Submission / CRM Event]
    │  affiliate name, email, custom fields
    ▼
[Tapfiliate Node 1: Create Affiliate]
    │  creates affiliate record in Tapfiliate via API
    ▼
[Tapfiliate Node 2: Add Metadata]
    │  attach status tags, tier, source, promo channel
    ▼
[Tapfiliate Node 3: Add to Program]
    │  enroll affiliate in specific program(s)
    ▼
[Optional: CRM Push (HubSpot / Salesforce)]
    │  create/update contact with affiliate status
    ▼
[Optional: Slack / Telegram Notification]
    │  "New affiliate enrolled: [name] — Program: [X]"
    ▼
[Optional: Welcome Email via Gmail]
```

#### Architecture Diagram

```
Trigger (Webhook / CRM / Form)
    │
    ├─► Tapfiliate: Create Affiliate
    │       │
    │       ├─► Tapfiliate: Add Metadata (tags, tier, source)
    │       │
    │       └─► Tapfiliate: Add to Program
    │
    ├─► CRM Node (HubSpot / Salesforce)
    │
    └─► Notification (Slack / Telegram / Email)
```

#### Connected Tools

- Tapfiliate (native n8n node)
- Webhook trigger
- Optional: HubSpot, Salesforce, Pipedrive (CRM)
- Optional: Slack, Telegram, Gmail

#### Key Features

- Native Tapfiliate node in n8n (no custom HTTP)
- Supports metadata tagging for affiliate tiers and segments
- Multi-program enrollment in one workflow

---

### 3. Amazon Affiliate Marketing Automation (Google Sheets → Facebook Posts)

**Platform:** n8n
**Category:** Affiliate Link Management + Content Automation
**Source:** https://n8n.io/workflows/7422-amazon-affiliate-marketing-automation/
**Complexity:** Low-Medium
**Setup Time:** 1–2 hours

#### Description

Designed for Amazon affiliate marketers and social media managers who need to turn product links into engaging Facebook posts with AI-generated captions and images — fully automated. Triggers when a new product link is added to a Google Sheet.

#### Step-by-Step Flow

```
[Google Sheets Trigger: New Row Added]
    │  product URL (Amazon affiliate link)
    ▼
[Amazon API Node: Fetch Product Details]
    │  title, description, images, price, ASIN
    ▼
[AI Node: Generate Caption/Post Text]
    │  GPT-5-mini / Claude / Gemini — write engaging social copy
    ▼
[Image Fetch / Generate]
    │  download product image or generate via DALL-E / Gemini
    ▼
[Attach Affiliate Link with UTM/Tracking]
    │  append tracking parameters to affiliate URL
    ▼
[Facebook Graph API: Post Content]
    │  publish to Facebook page with image + caption + link
    ▼
[Log Result to Google Sheets]
    │  post URL, timestamp, product, status
```

#### Architecture Diagram

```
Google Sheets (new row) ──► Amazon Product API
                                │
                                ├─► AI Caption Generator
                                │
                                ├─► Image Fetcher
                                │
                                └─► Facebook Post API
                                        │
                                        └─► Sheets Logger
```

#### Connected Tools

- Google Sheets (trigger and logging)
- Amazon Product Advertising API
- OpenAI / Claude / Gemini (caption generation)
- Facebook Graph API
- Optional: Instagram API (swap final node)

#### Key Features

- Fully headless — zero manual content creation
- Swappable social platform: replace Facebook node with Instagram, LinkedIn, or Twitter
- UTM parameter injection for click tracking

---

### 4. Amazon Affiliate Links to Mastodon with AI Descriptions & Shlink Tracking

**Platform:** n8n
**Category:** Affiliate Link Management + URL Shortening + Tracking
**Source:** https://n8n.io/workflows/4935-amazon-affiliate-links-to-mastodon-with-ai-descriptions-and-shlink-tracking/
**Complexity:** Low-Medium
**Setup Time:** 1–2 hours

#### Description

Automates posting Amazon affiliate products to Mastodon with image upload, AI-generated description, and shortened tracking URL using a self-hosted or cloud Shlink instance. The Shlink integration enables click analytics and link performance tracking.

#### Step-by-Step Flow

```
[Trigger: Manual / Scheduled / Google Sheets New Row]
    │  Amazon product URL
    ▼
[Amazon API: Fetch Product Data]
    │  title, image, price, description, ASIN
    ▼
[AI Node: Generate Description (AI model)]
    │  concise post text for Mastodon character limit
    ▼
[Shlink API: Shorten + Tag Affiliate URL]
    │  creates trackable short link with tags (campaign, product)
    │  returns: short URL + click tracking enabled
    ▼
[Mastodon API: Upload Image + Post]
    │  image as media attachment
    │  caption + short affiliate link as post body
    ▼
[Log to Sheets: short URL, clicks (via Shlink callback)]
```

#### Architecture Diagram

```
Trigger ──► Amazon Product API
                │
                ├─► AI Description Writer
                │
                ├─► Shlink URL Shortener (self-hosted / cloud)
                │       └─► Click Analytics Webhook ──► Google Sheets
                │
                └─► Mastodon API (post with image)
```

#### Connected Tools

- Amazon Product Advertising API
- Shlink (self-hosted URL shortener with analytics)
- Mastodon API
- OpenAI / Gemini (description generation)
- Google Sheets (optional logging)

#### Key Features

- Self-hosted link tracking via Shlink (no third-party dependency)
- Click data fed back via webhook for real-time analytics
- Privacy-respecting alternative to centralized tracking platforms

---

### 5. Affiliate Competitor Tracking & Analysis with AI, Bright Data, Sheets & Slack

**Platform:** n8n
**Category:** Referral Analytics + Competitive Intelligence
**Source:** https://n8n.io/workflows/10176-affiliate-competitor-tracking-and-analysis-with-ai-bright-data-sheets-and-slack/
**Complexity:** High
**Setup Time:** 20–30 minutes (template ready-to-use)

#### Description

Automatically monitors competitor affiliate programs twice daily using Bright Data's web scraping API. Extracts commission rates, cookie durations, average order values, and payout terms. AI scores each competitor (0-100) and triggers alerts based on threat level.

#### Step-by-Step Flow

```
[Cron Trigger: Twice Daily (e.g., 08:00, 20:00)]
    │
    ▼
[Bright Data API: Scrape Competitor Affiliate Pages]
    │  for each competitor URL:
    │  commission %, cookie window, EPC, payout terms
    ▼
[AI Analysis Node (OpenAI / Claude)]
    │  score each competitor (0–100 points)
    │  compare: commission, cookie window, EPC, affiliate-friendliness
    │  categorize threat level:
    │    ● Critical (70+) → immediate alert
    │    ● High (45–69) → standard alert
    │    ● Medium (25–44) → monitoring channel
    │    ● Low (0–24) → log only
    ▼
[Branch Node: Route by Threat Level]
    │
    ├─► Critical/High ──► Slack: urgent alert + head-to-head comparison + recommendations
    │                     Gmail: 24-48h action plan email
    │
    └─► Medium/Low ──► Slack: monitoring channel log
                       Google Sheets: historical tracking
    ▼
[Google Sheets: Log All Competitors]
    │  timestamp, competitor, score, delta vs previous, key metrics
    ▼
[Weekly Summary Email]
    │  aggregated competitive intelligence report
```

#### Architecture Diagram

```
Cron (2x/day)
    │
    └─► Bright Data Scraper ──► [Competitor 1..N pages]
                │
                └─► AI Scorer (OpenAI / Claude)
                        │
                        ├─► Threat ≥70 ──► Slack URGENT + Gmail Action Plan
                        ├─► Threat 45-69 ──► Slack Alert
                        ├─► Threat 25-44 ──► Slack Monitor
                        └─► Threat <25 ──► Sheets Log only
                                │
                                └─► Google Sheets Historical DB
                                        │
                                        └─► Weekly Digest Email
```

#### Connected Tools

- Bright Data (web scraping API)
- OpenAI GPT / Claude (AI scoring and analysis)
- Google Sheets (historical database)
- Slack (alerting and team notifications)
- Gmail (executive email reports)

#### Key Features

- AI-powered threat scoring with strategic recommendations
- Automated 24-48h action plans for critical threats
- Historical trend tracking in Google Sheets
- Dual-channel alerts: Slack for teams, Gmail for executives

---

### 6. Customer/Partner Onboarding Automation with HubSpot, Email Sequences and Team Alerts

**Platform:** n8n
**Category:** Partner Onboarding + CRM Sync + Drip Email
**Source:** https://n8n.io/workflows/5676-customer-onboarding-automation-with-hubspot-email-sequences-and-team-alerts/
**Complexity:** Medium
**Setup Time:** 2–4 hours

#### Description

A complete partner/customer onboarding pipeline: receives signup via webhook, validates data, creates a HubSpot contact, sends a timed email sequence over 3 days, and notifies the team at each milestone. Directly applicable as a partner onboarding workflow for affiliate programs.

#### Step-by-Step Flow

```
[Webhook Trigger: New Partner Signup]
    │  name, email, company, referral source
    ▼
[Validation Node]
    │  check required fields, email format
    │  on fail → [Error Response]
    ▼
[HubSpot: Create Contact]
    │  set lifecycle stage = "Partner", source = referral channel
    ▼
[Gmail: Send Welcome Email]
    │  personalized welcome + quick-start guide
    ▼
[Wait: 2 Hours]
    ▼
[Gmail: Send Onboarding Documents]
    │  partner agreement, tracking link setup guide, resource pack
    ▼
[Wait: 1 Day]
    ▼
[Gmail: Personal Check-In Email]
    │  "How's setup going? Any questions?"
    ▼
[Wait: 2 Days]
    ▼
[Gmail: Week 1 Success Guide]
    │  best practices, performance tips, commission FAQ
    ▼
[HubSpot: Update Contact Status → "Active Partner"]
    ▼
[Slack: Notify Sales/Partner Team]
    │  "Partner [name] has completed onboarding"
```

#### Architecture Diagram

```
Webhook ──► Validator ──► HubSpot Create
                │
                └─► Email Sequence (timed):
                        T+0h    Welcome Email
                        T+2h    Onboarding Docs
                        T+24h   Check-In
                        T+72h   Week 1 Guide
                        │
                        └─► HubSpot Update (Active)
                                │
                                └─► Slack Notification
```

#### Connected Tools

- Webhook trigger
- HubSpot CRM (native n8n node — 18 triggers + 31 actions)
- Gmail (email delivery)
- Slack (team notifications)

#### Key Features

- Time-delayed email sequence without external ESP dependency
- CRM status tracking at each milestone
- Modular: any email step can be swapped or extended

---

### 7. Automate Welcome Emails with Discount Codes via Mailchimp and Gmail

**Platform:** n8n
**Category:** Referral Notification + Coupon Distribution
**Source:** https://n8n.io/workflows/7774-automate-welcome-emails-with-discount-codes-via-mailchimp-and-gmail/
**Complexity:** Low
**Setup Time:** 1 hour

#### Description

Creates a seamless subscriber/referral onboarding process. When a new signup arrives (form, webhook, or Mailchimp list addition), the workflow subscribes the user to Mailchimp and immediately sends a branded Gmail welcome email containing a discount/referral code.

#### Step-by-Step Flow

```
[Webhook Trigger: New Signup / Form Submission]
    │  name, email, referral code (if incoming referral)
    ▼
[Mailchimp: Add Subscriber]
    │  add to audience list with tags
    ▼
[Code Generator: Discount Code]
    │  generate unique code (or pull from pre-generated pool)
    ▼
[Gmail: Send Personalized Welcome Email]
    │  template with:
    │    - subscriber name
    │    - unique discount code
    │    - branded HTML content
    │    - referral link for friend sharing
    ▼
[Google Sheets / Airtable: Log Code → Email Mapping]
```

#### Architecture Diagram

```
Webhook (form signup)
    │
    ├─► Mailchimp Subscriber Add
    │
    ├─► Discount Code Generator
    │
    └─► Gmail Welcome Send
            │
            └─► Sheets Logger (code-to-email map)
```

#### Connected Tools

- Webhook trigger
- Mailchimp (email list management)
- Gmail (personalized delivery)
- Google Sheets (coupon tracking)

---

### 8. Send Automated Discount Vouchers to High-Value Magento 2 Customers with Gmail

**Platform:** n8n
**Category:** Reward Distribution + Customer Loyalty + Referral Incentive
**Source:** https://n8n.io/workflows/6982-send-automated-discount-vouchers-to-high-value-magento-2-customers-with-gmail/
**Complexity:** Medium
**Setup Time:** 2–3 hours

#### Description

Targets high-value Magento 2 customers for loyalty/referral rewards. Connects to Magento 2 REST API, retrieves customer data and store branding, generates a unique coupon code, builds a mobile-responsive branded HTML email, and sends it via Gmail. Ideal for referral program reward distribution.

#### Step-by-Step Flow

```
[Cron Trigger / Manual / Event Trigger]
    │
    ▼
[Magento 2 API: Get Customer List]
    │  filter by: total spend threshold / loyalty tier / referral status
    ▼
[Magento 2 API: Fetch Store Logo + Base URL]
    │  for branding consistency
    ▼
[For Each Customer Loop]
    │
    ├─► [Magento 2 API: Generate Coupon Code]
    │       unique per customer, set discount %, expiry date
    │
    ├─► [HTML Email Builder]
    │       inject: customer name, coupon code, expiry, brand logo
    │       mobile-responsive, spam-filter-safe styling
    │
    └─► [Gmail: Send Branded Email]
            subject: "Your exclusive reward, [FirstName]!"
    ▼
[Log Sent Vouchers to Google Sheets]
    │  customer ID, email, coupon code, sent timestamp
```

#### Architecture Diagram

```
Trigger (Cron / Event)
    │
    └─► Magento 2 API (customer list + store info)
            │
            └─► Loop: For Each Customer
                    │
                    ├─► Magento 2: Generate Coupon
                    │
                    ├─► HTML Email Template Builder
                    │
                    └─► Gmail Send
                            │
                            └─► Google Sheets Logger
```

#### Connected Tools

- Magento 2 (native n8n node)
- Gmail
- Google Sheets
- HTML template rendering (n8n code node)

#### Key Features

- API-driven coupon generation (codes created in Magento, not locally)
- Mobile-responsive HTML email template
- Minimal styling to avoid spam filters

---

### 9. Automate NPS Survey Collection & Response Handling with GoHighLevel, Gmail & Notion

**Platform:** n8n
**Category:** NPS-to-Referral Conversion + Customer Feedback Automation
**Source:** https://n8n.io/workflows/9227-automate-nps-survey-collection-and-response-handling-with-gohighlevel-gmail-and-notion/
**Complexity:** Medium
**Setup Time:** 2–3 hours

#### Description

Automates the NPS survey lifecycle — survey delivery, response capture, AI categorization, Notion storage, and Slack notifications. Promoters (score 9-10) can be automatically funneled into a referral ask email sequence, turning NPS into referral program fuel.

#### Step-by-Step Flow

```
[GoHighLevel Trigger: Deal Moves to "Completed" Stage]
    │
    ▼
[Gmail: Send NPS Survey Email]
    │  personalized email with survey link (scored 0-10)
    ▼
[Webhook: Capture Survey Response]
    │  score (0-10) + qualitative text
    ▼
[Score Categorization Node]
    │  Promoter (9-10) → referral ask branch
    │  Passive (7-8)   → nurture branch
    │  Detractor (0-6) → churn prevention branch
    ▼
[Branch: Promoter Path]
    │  ├─► [Gmail: Referral Ask Email] — "Love us? Share with a colleague!"
    │  │       include referral link + referral incentive offer
    │  └─► [Referral Factory / Tapfiliate: Add as Referral Candidate]
    ▼
[Notion: Save Response]
    │  score, category, text, customer name, timestamp
    ▼
[Slack: Team Notification]
    │  summary card: customer, score, category, action taken
```

#### Architecture Diagram

```
GoHighLevel (deal closed)
    │
    └─► Gmail NPS Survey Send
            │
            └─► Webhook (response received)
                    │
                    ├─► Score Router
                    │       ├─► Promoter (9-10) ──► Referral Ask Email + Referral Platform Enroll
                    │       ├─► Passive  (7-8)  ──► Nurture Sequence
                    │       └─► Detractor(0-6)  ──► CS Alert + Retention Flow
                    │
                    ├─► Notion Database Save
                    │
                    └─► Slack Notification
```

#### Connected Tools

- GoHighLevel (CRM trigger)
- Gmail (survey delivery + referral ask)
- Webhook (response capture)
- Notion (response database)
- Slack (team alerts)
- Optional: Tapfiliate / Referral Factory (enroll promoters as referral candidates)

#### Key Features

- Direct NPS-to-referral pipeline: promoters auto-enrolled as referral candidates
- Three-way branching for Promoters / Passives / Detractors
- Notion-based response database for trend analysis
- Error handling ensures no response is lost

---

### 10. Track Customer NPS Scores Across Platforms with Bright Data and OpenAI

**Platform:** n8n
**Category:** Referral Analytics + NPS Intelligence
**Source:** https://n8n.io/workflows/5967-track-customer-nps-scores-across-platforms-with-bright-data-and-openai/
**Complexity:** High
**Setup Time:** 3–5 hours

#### Description

Scrapes customer satisfaction surveys, review platforms (G2, Capterra, Trustpilot), and feedback portals using Bright Data, then uses OpenAI to analyze sentiment, score satisfaction trends, and identify features that impact advocacy — the data foundation for referral program targeting.

#### Step-by-Step Flow

```
[Scheduled Trigger: Weekly / Bi-weekly]
    │
    ▼
[Bright Data: Scrape Review Platforms]
    │  G2, Capterra, Trustpilot, App Store, Google Play
    │  extract: rating, review text, reviewer category, date
    ▼
[OpenAI: Sentiment + NPS Score Analysis]
    │  classify each review as Promoter / Passive / Detractor
    │  extract: product strengths, pain points, advocacy indicators
    ▼
[Score Aggregation Node]
    │  calculate rolling NPS = %Promoters - %Detractors
    │  segment by: product area, customer segment, time period
    ▼
[Google Sheets: Update Satisfaction Tracking Sheet]
    │  platform, date, score, NPS, sample reviews
    ▼
[Identify High-Advocacy Customers]
    │  filter Promoters from named reviews
    │  → potential referral recruits
    ▼
[Optional: Export to CRM]
    │  tag identified promoters in HubSpot / Salesforce for referral outreach
    ▼
[Optional: Slack / Email Weekly Summary]
    │  NPS trend, top positive signals, top risk areas
```

#### Architecture Diagram

```
Cron Trigger
    │
    └─► Bright Data Scraper [G2 / Capterra / Trustpilot / etc.]
            │
            └─► OpenAI Sentiment + NPS Classifier
                    │
                    ├─► NPS Score Aggregator ──► Google Sheets Tracker
                    │
                    ├─► Promoter Identifier ──► CRM Tagging (HubSpot)
                    │                                │
                    │                                └─► Referral Outreach Queue
                    │
                    └─► Weekly Summary ──► Slack / Email
```

#### Connected Tools

- Bright Data (web scraping — review platforms)
- OpenAI (sentiment analysis and NPS classification)
- Google Sheets (satisfaction tracking database)
- HubSpot / Salesforce (CRM tagging of promoters)
- Slack / Gmail (weekly reporting)

#### Key Features

- Multi-platform NPS aggregation without survey tools
- AI-powered identification of referral candidates from public reviews
- Automated CRM tagging pipeline for warm referral outreach

---

### 11. Referral Factory ↔ n8n End-to-End Integration

**Platform:** n8n
**Category:** Referral Tracking + Reward Distribution + CRM Sync
**Source:**
- n8n integration page: https://n8n.io/integrations/referral-factory/
- Referral Factory docs: https://help.referral-factory.com/en/articles/11737564-n8n-and-referral-factory-an-overview
**Complexity:** Medium
**Setup Time:** 2–4 hours

#### Description

Full end-to-end referral program automation using Referral Factory as the tracking engine and n8n as the orchestration layer. Handles user enrollment, referral link generation, conversion qualification, reward triggering, and downstream CRM/notification sync.

#### Step-by-Step Flow

```
[Trigger A: New User Joins Platform]
    │  (via n8n webhook from your app)
    ▼
[Referral Factory Action: Add User to Campaign]
    │  generates unique referral link for this user
    │  returns: referral_link, referral_code
    ▼
[Email: Send Referral Link to User]
    │  "Invite friends — earn [reward]"
    │  include referral link in email body

---

[Trigger B: Referred User Converts]
    │  (purchase, signup, trial activation — via webhook from your app)
    ▼
[Referral Factory Action: Qualify Referral]
    │  send: referral_code + referred_user_email or coupon code
    │  Referral Factory marks referral as qualified
    ▼
[Referral Factory Trigger: Referral Qualified]
    │  triggers n8n workflow
    ▼
[Reward Node: Issue Reward]
    │  ├─► PayPal Batch Payout (cash reward)
    │  ├─► Coupon Code Generator (discount reward)
    │  ├─► Wise Transfer (international)
    │  └─► CRM Update (tier upgrade)
    ▼
[Notification: Referrer Email + Slack]
    │  "Your referral was verified! Here's your reward."
    ▼
[CRM Sync: Update Referrer Record]
    │  total referrals, reward amount, tier status
```

#### Architecture Diagram

```
Enrollment Flow:
App Webhook ──► Referral Factory: Add User ──► Referral Link Generated
                                                    │
                                                    └─► Email with Referral Link

Conversion Flow:
App Webhook (conversion) ──► Referral Factory: Qualify Referral
                                    │
                                    └─► [Referral Qualified Trigger]
                                            │
                                            ├─► Reward Engine (PayPal / Wise / Coupon)
                                            │
                                            ├─► Email Notification to Referrer
                                            │
                                            └─► CRM Sync
```

#### Connected Tools

- Referral Factory (native n8n integration — triggers + actions)
- Your application (webhook source)
- PayPal / Wise / Stripe (payout)
- Gmail (reward notification)
- HubSpot / Salesforce / Airtable (CRM sync)
- Slack (team alerts)

#### Key Features

- Native n8n node: triggers for referral created, referral qualified, reward issued
- Full control over reward logic in n8n (cash, coupon, tier upgrade)
- Supports any CRM as downstream sync target

---

### 12. Make.com — Add Viral Loops Participants to a ReferralHero Campaign

**Platform:** Make.com
**Category:** Referral Tracking + Cross-Platform Sync
**Source:** https://www.make.com/en/templates/5348-add-new-viral-loops-participants-to-a-referralhero-campaign
**Complexity:** Low
**Setup Time:** 30 minutes

#### Description

A simple but effective cross-platform sync template. When a new participant joins a Viral Loops referral campaign, Make.com automatically adds them to a ReferralHero campaign — keeping both systems in sync for consolidated referral management.

#### Step-by-Step Flow

```
[Trigger: Viral Loops — New Participant Joined Campaign]
    │  participant info: name, email, referral source
    ▼
[Data Mapper]
    │  map Viral Loops fields → ReferralHero fields
    ▼
[ReferralHero Action: Add Subscriber to Campaign]
    │  creates subscriber with correct campaign assignment
    ▼
[Optional: Airtable / Google Sheets Log]
    │  cross-platform participant record
    ▼
[Optional: Email Welcome (via Gmail / Mailchimp)]
```

#### Architecture Diagram

```
Viral Loops (new participant)
    │
    └─► Make.com Data Mapper
            │
            └─► ReferralHero: Add Subscriber
                    │
                    ├─► Airtable / Sheets Log
                    └─► Optional Welcome Email
```

#### Connected Tools

- Viral Loops (trigger)
- ReferralHero (action)
- Google Sheets / Airtable (logging)
- Gmail / Mailchimp (optional welcome)

---

### 13. Make.com — Referral Factory Full Scenario (Enroll → Qualify → Reward)

**Platform:** Make.com
**Category:** End-to-End Referral Automation
**Source:** https://www.make.com/en/integrations/referral-factory
**Complexity:** Medium
**Setup Time:** 2–3 hours

#### Description

Make.com's visual scenario builder connecting Referral Factory to your tool stack. No-code referral program that handles enrollment (generate referral links), qualification (mark conversions), and reward distribution — all in a single Make scenario or across linked scenarios.

#### Step-by-Step Flow

```
Scenario 1: ENROLLMENT
[Trigger: New User in CRM / Google Form / Shopify]
    │
    ▼
[Referral Factory: Add User + Get Referral Link]
    │  unique link returned immediately
    ▼
[Email (Gmail / Mailchimp): Send Referral Link to User]

---

Scenario 2: QUALIFICATION
[Trigger: Webhook from App (purchase / signup confirmed)]
    │
    ▼
[Referral Factory: Qualify Referral]
    │  marks conversion as qualified, triggers reward logic
    ▼
[CRM: Update Contact (HubSpot / Pipedrive)]
    │  referral_status = "qualified", referral_count + 1

---

Scenario 3: REWARD NOTIFICATION
[Trigger: Referral Factory — Referral Rewarded Webhook]
    │
    ▼
[Branch: Reward Type]
    │  ├─► Cash → Stripe / PayPal payout
    │  ├─► Coupon → code generated + emailed
    │  └─► Tier → CRM tier update
    ▼
[Email: Notify Referrer of Reward]
    ▼
[Slack / Telegram: Team Alert]
```

#### Architecture Diagram

```
[Scenario 1: Enroll]
CRM / Form ──► Referral Factory: Add User ──► Gmail: Send Link

[Scenario 2: Qualify]
App Webhook ──► Referral Factory: Qualify ──► CRM Update

[Scenario 3: Reward]
RF Webhook ──► Branch (reward type) ──► Payout / Coupon / Email ──► Slack
```

#### Connected Tools

- Referral Factory (Make.com native module)
- Google Forms / HubSpot / Shopify (enrollment trigger)
- Gmail / Mailchimp (email delivery)
- Stripe / PayPal (payout)
- HubSpot / Pipedrive (CRM)
- Slack / Telegram (notifications)

---

### 14. Zapier — Affiliate Program Slack Notification Automation

**Platform:** Zapier
**Category:** Referral Notification + Team Alerting
**Source:** https://zapier.com/shared/affiliate-program-slack-automation/6b9a83d7f9409c0535a941cbcd2f11565a4b3779
**Reference:** https://zapier.com/automation/referral-automation
**Complexity:** Low
**Setup Time:** 30–60 minutes

#### Description

Pre-built Zapier Zap that fires a Slack notification whenever a meaningful affiliate/referral event occurs — new affiliate signup, referral qualified, milestone reached, or high-value referral detected. Used with GrowSurf, FirstPromoter, Trackdesk, or any webhook-enabled affiliate platform.

#### Step-by-Step Flow

```
[Trigger: New Affiliate Event (GrowSurf / FirstPromoter / Trackdesk / Webhook)]
    │  event types: new_referral, referral_qualified, payout_triggered
    ▼
[Filter: High-Value Referral Check]
    │  referral value > threshold OR affiliate tier = premium
    ▼
[Formatter: Build Message]
    │  "New referral by [Affiliate]: [Referred Company] — Est. Value: $[X]"
    ▼
[Slack: Send to #affiliate-alerts channel]
    ▼
[Optional Path: Add to CRM (HubSpot)]
    │  create deal or update contact
    ▼
[Optional Path: Email Sales Team]
    │  if referral from strategic partner
```

#### Architecture Diagram

```
Affiliate Platform Trigger (webhook / native)
    │
    ├─► Filter (value / tier)
    │
    ├─► Slack Notify (#affiliate-alerts)
    │
    ├─► HubSpot Deal Create
    │
    └─► Gmail to Sales Rep
```

#### Connected Tools

- GrowSurf / FirstPromoter / Trackdesk / generic webhook (trigger)
- Zapier Filter (conditional logic)
- Slack (team notifications)
- HubSpot (CRM deal creation)
- Gmail (optional sales notifications)

---

### 15. Tapfiliate + Wise Payout Transfer Pipeline

**Platform:** n8n
**Category:** Affiliate Payout Automation
**Source:** https://n8n.io/integrations/tapfiliate/and/wise/
**Reference:** https://n8n.io/integrations/paypal/ (PayPal payout alternative)
**Complexity:** Medium
**Setup Time:** 2–3 hours

#### Description

Automated commission payout pipeline that reads pending payouts from Tapfiliate, calculates commission amounts, and initiates international transfers via Wise (or PayPal for domestic). Runs on a monthly schedule. Ideal for B2B SaaS affiliate programs with international partners.

#### Step-by-Step Flow

```
[Cron Trigger: Monthly (e.g., 1st of month at 09:00)]
    │
    ▼
[Tapfiliate API: Get Pending Commissions]
    │  filter: status = "approved", period = last month
    │  returns: affiliate list with commission amounts + payout details
    ▼
[Filter: Minimum Payout Threshold (e.g., $100)]
    │  skip affiliates below threshold (carry forward to next month)
    ▼
[Loop: For Each Qualifying Affiliate]
    │
    ├─► [Wise API: Create Transfer]
    │       recipient: affiliate bank/email
    │       amount: commission_amount
    │       currency: affiliate preferred currency
    │       reference: "Commission [Month] — [AffiliateID]"
    │
    ├─► [Tapfiliate API: Mark Commission as Paid]
    │       update status → "paid", record transfer ID
    │
    └─► [Gmail: Send Payout Notification to Affiliate]
            "Your commission of $[X] has been sent via Wise!"
    ▼
[Google Sheets: Log Payout Run]
    │  affiliate, amount, currency, Wise transfer ID, timestamp
    ▼
[Slack: Monthly Payout Summary to Finance Team]
    │  total paid, # affiliates, carry-forward amount
```

#### Architecture Diagram

```
Cron (monthly)
    │
    └─► Tapfiliate: Get Approved Commissions
            │
            └─► Filter (≥$100 threshold)
                    │
                    └─► Loop: Per Affiliate
                            │
                            ├─► Wise API: Create Transfer
                            │
                            ├─► Tapfiliate: Mark as Paid
                            │
                            └─► Gmail: Payout Confirmation
                                    │
                                    └─► Sheets Logger + Slack Summary
```

#### Connected Tools

- Tapfiliate (native n8n node)
- Wise (international transfers)
- PayPal (alternative for domestic payouts — batch payout node)
- Gmail (affiliate notifications)
- Google Sheets (audit log)
- Slack (finance team summary)

#### Key Features

- Minimum threshold enforcement to avoid micro-payouts
- Multi-currency support via Wise
- Automatic status update in Tapfiliate post-transfer
- Full audit trail in Google Sheets for accounting

---

## Platform Comparison

| Platform | Native Referral Nodes | Webhook Support | Visual Builder | Self-Hosted | Pricing Model |
|----------|----------------------|-----------------|----------------|-------------|---------------|
| n8n | Tapfiliate, Referral Factory, Rewardful, ReferralHero | Yes | Yes | Yes (free) | Per workflow execution |
| Make.com | Referral Factory, ReferralHero | Yes | Yes (visual) | No | Per operation |
| Zapier | GrowSurf, FirstPromoter, Trackdesk | Yes | Limited | No | Per Zap execution |

---

## Affiliate/Referral Platform Integration Matrix

| Platform | n8n Native Node | Make Module | Zapier App | Webhook API |
|----------|----------------|-------------|------------|-------------|
| Tapfiliate | Yes | Yes | Yes | Yes |
| Referral Factory | Yes | Yes | Yes | Yes |
| Rewardful | Yes (HTTP) | Via webhook | Yes | Yes |
| ReferralHero | Yes (HTTP) | Yes | Via webhook | Yes |
| GrowSurf | Via webhook | Via webhook | Yes | Yes |
| FirstPromoter | Via webhook | Via webhook | Yes | Yes |
| Trackdesk | Via webhook | Via webhook | Yes | Yes |

---

## Key GitHub Template Repositories

| Repo | Templates | URL |
|------|-----------|-----|
| awesome-n8n-templates (enescingoz) | 280+ | https://github.com/enescingoz/awesome-n8n-templates |
| n8n-automation-templates-5000 (ritik-prog) | 5000+ | https://github.com/ritik-prog/n8n-automation-templates-5000 |
| n8n-free-templates (wassupjay) | 200+ | https://github.com/wassupjay/n8n-free-templates |
| n8n-workflows (Zie619) | Full community dump | https://github.com/Zie619/n8n-workflows |

---

## Implementation Recommendations for B2B Marketing Analytics Company

### Minimum Viable Referral Automation Stack (n8n)

1. **Partner Onboarding** → Template #2 (Tapfiliate auto-enroll) + Template #6 (HubSpot onboarding sequence)
2. **Referral Tracking** → Template #11 (Referral Factory end-to-end)
3. **Reward Distribution** → Template #15 (Tapfiliate + Wise payouts) + Template #1 (coupon generation)
4. **NPS-to-Referral Conversion** → Template #9 (NPS → promoter → referral ask)
5. **Team Alerting** → Template #14 (Zapier/Slack) or Telegram notification on Template #11

### Architecture for B2B Context

```
[CRM (HubSpot)] ──► [n8n Orchestration Layer]
                            │
                            ├─► Referral Factory (tracking + link gen)
                            │       │
                            │       └─► Tapfiliate (affiliate management)
                            │
                            ├─► Reward Engine
                            │       ├─► Wise (international payouts)
                            │       ├─► Coupon Generator
                            │       └─► Gmail (reward delivery)
                            │
                            ├─► Analytics
                            │       ├─► Google Sheets (referral DB)
                            │       └─► NPS Tracker (Bright Data + OpenAI)
                            │
                            └─► Notifications
                                    ├─► Slack (team alerts)
                                    └─► Telegram (real-time partner updates)
```

### Estimated Total Setup Time

- Core referral tracking pipeline: 4–6 hours
- Partner onboarding sequence: 2–4 hours
- Payout automation: 2–3 hours
- NPS → referral conversion: 2–3 hours
- Analytics + reporting: 3–5 hours
- **Total: 13–21 hours** for full-stack referral program automation

---

## Sources

- https://n8n.io/workflows/10161-automated-referral-reward-system-with-email-verification-and-visual-coupons/
- https://n8n.io/workflows/936-add-the-affiliate-to-a-program-automatically/
- https://n8n.io/workflows/7422-amazon-affiliate-marketing-automation/
- https://n8n.io/workflows/4935-amazon-affiliate-links-to-mastodon-with-ai-descriptions-and-shlink-tracking/
- https://n8n.io/workflows/10176-affiliate-competitor-tracking-and-analysis-with-ai-bright-data-sheets-and-slack/
- https://n8n.io/workflows/5676-customer-onboarding-automation-with-hubspot-email-sequences-and-team-alerts/
- https://n8n.io/workflows/7774-automate-welcome-emails-with-discount-codes-via-mailchimp-and-gmail/
- https://n8n.io/workflows/6982-send-automated-discount-vouchers-to-high-value-magento-2-customers-with-gmail/
- https://n8n.io/workflows/9227-automate-nps-survey-collection-and-response-handling-with-gohighlevel-gmail-and-notion/
- https://n8n.io/workflows/5967-track-customer-nps-scores-across-platforms-with-bright-data-and-openai/
- https://n8n.io/integrations/referral-factory/
- https://help.referral-factory.com/en/articles/11737564-n8n-and-referral-factory-an-overview
- https://n8n.io/integrations/tapfiliate/
- https://n8n.io/integrations/tapfiliate/and/wise/
- https://n8n.io/integrations/rewardful/
- https://n8n.io/integrations/hubspot/and/rewardful/
- https://www.make.com/en/integrations/referral-factory
- https://www.make.com/en/integrations/referralhero
- https://www.make.com/en/templates/5348-add-new-viral-loops-participants-to-a-referralhero-campaign
- https://zapier.com/automation/referral-automation
- https://zapier.com/shared/affiliate-program-slack-automation/6b9a83d7f9409c0535a941cbcd2f11565a4b3779
- https://zapier.com/automation/referral-automation/referral-program
- https://hi.cipiai.com/blog/n8n-in-affiliate-marketing
- https://affmaven.com/n8n-affiliate-marketing/
- https://github.com/enescingoz/awesome-n8n-templates
- https://github.com/ritik-prog/n8n-automation-templates-5000
- https://github.com/wassupjay/n8n-free-templates

---

## CROSS-REFERENCES

- **Platform descriptions** for Tapfiliate, Referral Factory, GrowSurf, Make, n8n, Zapier: `01-tools-and-platforms.md`
- **SDK-level code** for n8n webhook triggers, Tapfiliate JS SDK, Wise API: `02-libraries-and-code-tools.md`
- **Full architecture stacks** using these templates: `05-architecture-variants.md` (Variants 2, 4, 7, 9)
- **Russian-market note:** Templates #1, #2, #9, #11 include Telegram and amoCRM hooks; add YooKassa HTTP module to Wise node in Template #15 for ruble payouts (see Variant 4 in `05-architecture-variants.md`)
