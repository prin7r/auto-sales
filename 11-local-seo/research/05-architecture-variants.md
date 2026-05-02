# Local SEO — 10 Architecture Variants

**Context:** B2B marketing analytics company, Russian + global markets  
**Date:** April 2026  
**Scope:** Google Business Profile, Yandex Business / Yandex Maps, review management, citation building, multi-location SEO

---

## Variant 1: Minimal — Manual GBP + Yandex Business with Scheduled Review

### Description
Zero-tool baseline. Single-location business manages GBP and Yandex Business natively through their web interfaces, with a calendar-based schedule for posts, review responses, and profile updates. Establishes the foundation before automation is added.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│  WEEKLY CALENDAR (Google Calendar reminders)                    │
│                                                                 │
│  Monday:    Check + respond to new GBP reviews                  │
│  Tuesday:   Publish 1 GBP post (text + image)                   │
│  Wednesday: Check + respond to Yandex Business reviews          │
│  Thursday:  Publish 1 Yandex Business post                      │
│  Friday:    Review GBP Insights dashboard                       │
│  Monthly:   Update photos, check NAP consistency, Q&A cleanup   │
│  Quarterly: Full profile audit, category review, competitor scan │
└─────────────────────────────────────────────────────────────────┘
         │                              │
         ▼                              ▼
┌───────────────────┐         ┌────────────────────┐
│  Google Business  │         │  Yandex Business   │
│  Profile          │         │  (Яндекс Бизнес)   │
│  (manual web UI)  │         │  (manual web UI)   │
└───────────────────┘         └────────────────────┘
         │                              │
         ▼                              ▼
  Google Maps ranking           Yandex Maps ranking
  (Relevance + Proximity        (40%+ of Russian
   + Prominence signals)         mobile local searches)
```

### Technology Stack
- Google Business Profile (web interface)
- Yandex Business / Яндекс Бизнес (web interface)
- Google Calendar (task scheduling reminders)
- Canva (post image creation)
- Google Sheets (NAP data master record)

### Data Flow
1. Google Calendar reminder fires → human logs into GBP/Yandex Business
2. Human writes post, uploads image, publishes
3. Human reads and manually responds to each review
4. Monthly: human checks NAP consistency against Sheets master record
5. Quarterly: human audits profile completeness against GBP best practices checklist

### Automation Level
- **Post publishing:** 0%
- **Review response:** 0%
- **Profile updates:** 0%
- **Monitoring:** 0%
- **Overall: 0% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| GBP | Free |
| Yandex Business | Free |
| Canva Pro | $15 |
| **Total** | **$15/month** |

### Complexity
- **Setup time:** 1 day (profile optimization + calendar setup)
- **Difficulty:** Very Low
- **Maintenance:** 3–5 hours/week (manual execution)

### Pros
- Zero cost (excluding Canva)
- Maximum control over all posted content
- No vendor dependencies
- Appropriate for single-location businesses in early stages

### Cons
- Time-intensive (3–5 hours/week)
- Review response is slow (checked weekly, not real-time)
- Inconsistent posting quality
- No performance tracking beyond GBP native Insights
- No 2GIS, Yell.ru, Zoon, Flamp coverage

### Best Suited For
Solo founders, single-location businesses, early-stage companies validating local SEO before investing in automation.

---

## Variant 2: Starter — n8n GBP Post Automation + AI Review Responses

### Description
Automate the two highest-effort local SEO tasks: GBP post publishing and review response. n8n reads a topic queue from Google Sheets, generates posts via gpt-4.1-mini and gpt-image-1.5, publishes to GBP, and auto-drafts review responses for human approval.

### Architecture Diagram

```
┌────────────────────────────────────────────────────────────────┐
│  n8n WORKFLOWS                                                 │
│                                                                │
│  WF-1: GBP Post Publisher (2× per week)                        │
│                                                                │
│  [Schedule Trigger]                                            │
│       │                                                        │
│  [Google Sheets: Read next unpublished topic]                  │
│       │                                                        │
│  [GPT-4o: Write SEO post description (150–300 words)]          │
│       │                                                        │
│  [DALL-E 3: Generate post image from topic]                    │
│       │                                                        │
│  [GBP Node: Create Post → type: UPDATE / OFFER / EVENT]        │
│       │                                                        │
│  [Sheets: Mark row "published" + timestamp]                    │
│       │                                                        │
│  [Slack: "GBP post published: [title]"]                        │
│                                                                │
│  WF-2: Review Monitor + AI Response Draft (every 2 hours)      │
│                                                                │
│  [Schedule Trigger]                                            │
│       │                                                        │
│  [GBP Node: List new reviews since last run]                   │
│       │                                                        │
│  [For each review]:                                            │
│  [OpenAI: Generate personalized response]                      │
│  (tone: professional; include reviewer's name if present)      │
│       │                                                        │
│  [Switch by rating]:                                           │
│  ├── 1-3 stars → Slack #urgent-reviews + draft to Sheets       │
│  └── 4-5 stars → Slack #wins + AUTO-REPLY to GBP               │
│       │                                                        │
│  [Sheets: Log review + generated response]                     │
└────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- n8n (self-hosted or cloud)
- GBP API (via n8n native Google My Business node)
- OpenAI GPT-4o (post content + review responses)
- OpenAI DALL-E 3 (post images)
- Google Sheets (topic queue + review log)
- Slack (alerts: urgent reviews + wins)

### Data Flow
1. Human loads topic queue into Google Sheets (monthly batch)
2. n8n 2×/week: reads next topic → generates post content + image → publishes to GBP
3. n8n every 2 hours: checks GBP for new reviews
4. For 4-5 star reviews: AI response auto-posted to GBP
5. For 1-3 star reviews: AI response drafted in Sheets + Slack urgent alert for human approval
6. Monthly: human reviews Sheets log for quality assessment

### Automation Level
- **GBP post publishing:** 95%
- **Positive review responses:** 90% (auto-reply)
- **Negative review responses:** 50% (AI draft, human approves)
- **Yandex Business:** 0% (separate workflow needed)
- **Monitoring:** 80%
- **Overall: ~63% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| n8n self-hosted (VPS) | $10–20 |
| OpenAI API (GPT-4o + DALL-E 3) | $20–40 |
| Google Sheets | Free |
| Slack | Free |
| **Total** | **$30–60/month** |

### Complexity
- **Setup time:** 1–2 days (import templates from n8n marketplace)
- **Difficulty:** Low-Medium — requires GBP API quota approval from Google
- **Maintenance:** 1 hour/week

### Pros
- Eliminates 80% of manual GBP management time
- Positive review auto-response within 2 hours (vs. weekly manual)
- Posting frequency 2×/week automated (strong ranking signal)
- Clear log of all activity in Google Sheets
- Modular — can add Yandex Business later

### Cons
- GBP API requires separate quota request from Google (2–4 weeks)
- Auto-reply to positive reviews: small risk of AI sounding generic
- Yandex Business has no n8n native node (requires custom HTTP module)
- No citation management
- No rank tracking

### Best Suited For
Single-location B2B businesses, teams of 1–3, $0–$5K/month local SEO budget, wanting to reduce manual GBP work without full SaaS commitment.

---

## Variant 3: Intermediate — Semrush Local + n8n Yandex Bridge

### Description
Use Semrush Local's GBP AI Agent for Google market automation (autonomous post publishing, review replies, photo uploads), and a custom n8n workflow for Yandex Business since no SaaS tool natively supports it. Covers both major Russian and global platforms.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│  GOOGLE MARKET (Semrush Local AI Agent)                         │
│                                                                 │
│  Auto-posts 2×/week (AI-generated from business profile)        │
│  Auto-replies to ALL new Google reviews (AI tone selection)     │
│  Auto-uploads photos at optimal frequency                        │
│  Listing sync → 70+ directories                                 │
│  Local rank tracking (geo-grid, 25×25 map)                      │
│  NAP consistency monitoring                                     │
│  Competitor comparison dashboard                                │
└──────────────────────────────┬──────────────────────────────────┘
                               │ Semrush API (reporting)
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│  n8n ORCHESTRATION HUB                                          │
│                                                                 │
│  WF: Yandex Business Manager (daily)                            │
│                                                                 │
│  [Schedule: Daily 10AM]                                         │
│       │                                                         │
│  [Yandex Business API: Check new reviews (last 24h)]            │
│       │                                                         │
│  [For each review:]                                             │
│  [Claude AI: Generate Russian-language response]                │
│  (тон: профессиональный; учитывает контекст)                    │
│       │                                                         │
│  [Yandex Business API: Post reply]                              │
│       │                                                         │
│  [Telegram: Alert team "Yandex review replied: [rating]"]       │
│                                                                 │
│  WF: Weekly Performance Aggregator                              │
│  [Semrush Local API → GBP metrics]                              │
│  [Yandex.Metrica API → local search traffic]                    │
│  → Combine in Google Sheets                                     │
│  → Email weekly report                                          │
└─────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- Semrush Local ($30–60/location/month) — GBP AI Agent
- Semrush base subscription ($119.95/month) — required
- n8n (self-hosted) — Yandex automation orchestrator
- Yandex Business API (REST, OAuth2) — for review management + posts
- Claude API (Russian review response generation)
- Yandex.Metrica API (local traffic monitoring)
- Telegram Bot API (Russian team alerts)
- Google Sheets (unified dashboard)

### Data Flow
1. Semrush Local AI Agent autonomously manages all GBP activity
2. n8n daily: Yandex Business API fetches new reviews from last 24 hours
3. Claude API generates Russian-language review response per review
4. n8n posts reply via Yandex Business API
5. Telegram alert sent to team with review content + response preview
6. Weekly: n8n aggregates Semrush Local metrics + Yandex.Metrica data → Sheets
7. Monthly: human reviews Sheets report, adjusts Semrush Local settings if needed

### Automation Level
- **GBP posts:** 95% (Semrush AI Agent)
- **GBP review responses:** 90% (Semrush AI Agent)
- **GBP listing sync:** 85% (70+ directories)
- **Yandex Business reviews:** 80% (n8n + Claude)
- **Yandex Business posts:** 30% (manual or limited API support)
- **Monitoring:** 85%
- **Overall: ~78% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Semrush (Pro) | $119.95 |
| Semrush Local (1 location) | $30–60 |
| n8n self-hosted | $10 |
| Claude API | $15–30 |
| **Total** | **$175–220/month** |

### Complexity
- **Setup time:** 1–2 weeks
- **Difficulty:** Medium — Semrush setup + Yandex API OAuth
- **Maintenance:** 2 hours/week

### Pros
- Best-in-class GBP automation (Semrush Local AI Agent is market leader)
- 70+ directory listing sync included
- Dual-platform coverage (Google + Yandex)
- Russian-language review responses via Claude
- Telegram alerts preferred by Russian teams

### Cons
- Semrush subscription required ($120+) even if only using Local features
- Yandex Business API has limited posting functionality
- No 2GIS, Flamp, Zoon coverage for Russian directories
- Semrush Local doesn't support Yandex natively

### Best Suited For
B2B companies with 1–3 locations, existing Semrush subscription, operating in both Russian and global markets, $150–250/month tooling budget.

---

## Variant 4: Russian-Market-First — Revvy + 2GIS + Yandex Business Full Stack

### Description
Optimized for Russian local market. Revvy for review generation automation, 2GIS for Russian map presence, Yandex Business for profile management, and RocketData for multi-platform listing management across Russian directories.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│  RUSSIAN LOCAL SEO STACK                                        │
│                                                                 │
│  RocketData (listing management)                                │
│  → Syncs NAP data to:                                           │
│  ├── Яндекс Бизнес (Yandex Maps)                               │
│  ├── 2GIS                                                       │
│  ├── Google Business Profile                                    │
│  ├── Zoon.ru                                                    │
│  ├── Flamp                                                      │
│  ├── Yell.ru                                                    │
│  └── 20+ Russian directories                                    │
│                                                                 │
│  Revvy (review generation)                                      │
│  → CRM/POS trigger → SMS/WhatsApp review request               │
│  → QR code on receipts/invoices                                 │
│  → Auto-routes to: Yandex Maps, 2GIS, Google Maps              │
│  → Review velocity: 15–30 new reviews/month                    │
│  → Filters <4 stars to internal feedback form                   │
│                                                                 │
│  n8n (review response)                                          │
│  → Yandex Business API: new reviews → Claude RU response        │
│  → 2GIS API: new reviews → Claude RU response                   │
│  → Telegram alerts for 1-2 star reviews                         │
│                                                                 │
│  Yandex.Metrica (analytics)                                     │
│  → Track GBP traffic → CRM leads → closed deals                │
└─────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- **Listing management:** RocketData ($50–150/month) — Russian market specialist
- **Review generation:** Revvy ($500–1000/year for Russian market)
- **CRM trigger:** amoCRM or Bitrix24 (Russian-native CRMs)
- **Review response:** n8n + Claude API (Russian language)
- **Analytics:** Yandex.Metrica
- **Alerts:** Telegram Bot API
- **2GIS API:** REST API for reviews (limited — primarily for reading)

### Data Flow
1. CRM deal closed → Revvy receives webhook → sends review request via SMS/WhatsApp 7 days later
2. Customer clicks review link → routed to Yandex Maps/2GIS/Google based on preference
3. n8n monitors new reviews on Yandex Business + 2GIS APIs
4. Claude API generates Russian-language response
5. n8n posts response, sends Telegram alert
6. RocketData syncs any NAP changes to all 20+ Russian directories automatically
7. Monthly: Yandex.Metrica shows local search → website → lead → deal attribution

### Automation Level
- **Review requests:** 90% (CRM trigger → auto-send)
- **Review responses:** 75% (AI Russian response, auto-post for positive)
- **Listing sync:** 90% (RocketData auto-sync)
- **Post publishing:** 30% (limited API for Yandex Business posts)
- **Monitoring:** 70%
- **Overall: ~71% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| RocketData | $50–150 |
| Revvy | $40–85 |
| n8n self-hosted | $10 |
| Claude API | $15–30 |
| amoCRM | $15–50 |
| **Total** | **$130–325/month** |

### Complexity
- **Setup time:** 2–3 weeks (CRM integration + Revvy setup + RocketData listing sync)
- **Difficulty:** Medium
- **Maintenance:** 2 hours/week

### Pros
- Deep Russian market coverage (Yandex, 2GIS, Zoon, Flamp, Yell.ru)
- Review velocity automation (15–30 reviews/month without manual requests)
- Review filtering prevents negative reviews reaching public (sends to internal form)
- RocketData is purpose-built for Russian listing management
- Full Russian-language stack (amoCRM, Bitrix24, Telegram, Claude RU)

### Cons
- Limited international coverage (Google is secondary)
- 2GIS review API is limited (reading easier than writing responses)
- Review filtering is ethically grey in some markets
- Revvy pricing is opaque

### Best Suited For
Russian B2B companies with physical office/showroom, 1–5 locations in Russian cities, prioritizing Yandex Maps and 2GIS rankings, $100–300/month local SEO budget.

---

## Variant 5: Multi-Location — BrightLocal + n8n + Citation Automation

### Description
For B2B companies with multiple office locations. BrightLocal handles listing management and rank tracking across all locations; n8n automates GBP posts and review responses per location; citation building is batched and automated.

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│  BRIGHTLOCAL (multi-location management)                         │
│                                                                  │
│  Locations: Moscow, Saint Petersburg, Novosibirsk, Yekaterinburg │
│  Each location:                                                  │
│  ├── Citation building: 30+ directories per location            │
│  ├── NAP consistency audit (weekly automated check)              │
│  ├── Local rank tracking: keyword × city grid (daily)           │
│  ├── GBP audit: completeness score per location                  │
│  └── White-label reporting for each location                     │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
                               │ BrightLocal API
                               ▼
┌──────────────────────────────────────────────────────────────────┐
│  n8n ORCHESTRATION HUB (location-aware)                          │
│                                                                  │
│  Location Config Store (Google Sheets):                          │
│  ┌──────────────┬──────────────┬──────────────────────────────┐  │
│  │ location_id  │ gbp_id       │ review_link | topic_queue   │  │
│  │ moscow       │ GBP_ABC123   │ maps.app/... | [...]        │  │
│  │ spb          │ GBP_DEF456   │ maps.app/... | [...]        │  │
│  └──────────────┴──────────────┴──────────────────────────────┘  │
│                                                                  │
│  WF-1: Location Post Publisher (for each location, 2×/week)      │
│  → Read location config → Generate location-specific post        │
│  → GPT-4o: "Post about [topic] for [city] office"                │
│  → GBP API: publish with location-specific GBP ID                │
│                                                                  │
│  WF-2: Review Monitor per Location (every 2 hours)               │
│  → For each location GBP → check new reviews                    │
│  → Claude: generate response mentioning specific city/office     │
│  → Auto-reply positive; Slack urgent for negative                │
│                                                                  │
│  WF-3: Weekly Multi-Location Report                              │
│  → BrightLocal API → aggregate stats per location                │
│  → Combine in Notion/Sheets → send to management                │
└──────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- **Multi-location tracking:** BrightLocal ($49–149/month) — Manage + Grow plans
- **Orchestration:** n8n (self-hosted)
- **GBP posting:** GBP API (via n8n + location-specific credentials)
- **AI content:** Claude API (location-aware content generation)
- **Config management:** Google Sheets (location database)
- **Reporting:** BrightLocal white-label reports + Notion
- **Alerts:** Slack

### Data Flow
1. BrightLocal: daily rank tracking across all locations × keywords
2. BrightLocal: weekly NAP consistency audit → flags inconsistencies
3. n8n WF-1: for each location in Sheets config → 2×/week post published to that location's GBP
4. n8n WF-2: every 2 hours, checks all location GBPs for new reviews → AI responses posted
5. n8n WF-3: weekly aggregates BrightLocal API data + review data → unified management report
6. Human monthly: reviews BrightLocal citation report → approves new citation submissions

### Automation Level
- **GBP posts (per location):** 90%
- **Review responses (per location):** 80%
- **Rank tracking:** 100% (BrightLocal automated)
- **NAP audit:** 90% (BrightLocal automated)
- **Citation building:** 40% (BrightLocal team executes, not automated)
- **Reporting:** 85%
- **Overall: ~80% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| BrightLocal Manage (4 locations) | $49 + $10/loc = $89 |
| n8n self-hosted | $10 |
| Claude API | $30–50 |
| **Total** | **$129–149/month** |

### Complexity
- **Setup time:** 2–3 weeks (location config + multi-location GBP OAuth setup)
- **Difficulty:** Medium
- **Maintenance:** 2–3 hours/week

### Pros
- BrightLocal is best-in-class for multi-location rank tracking
- Location-specific content generation (Claude knows the city context)
- Centralized dashboard for all locations
- White-label reporting for each location stakeholder
- Scales to 20+ locations without architecture changes

### Cons
- GBP API quota must be requested separately per account
- Citation building is manual/human-executed in BrightLocal (not auto)
- No Yandex Business multi-location support
- Complex OAuth management for multiple GBP accounts

### Best Suited For
B2B companies with 2–20 office locations, existing Google-centric presence, $100–200/month local SEO budget, needing per-location reporting.

---

## Variant 6: Paige AI Autonomous — Set-and-Forget GBP Management

### Description
Deploy Paige AI (by Merchynt) for fully autonomous Google Business Profile management. Human configures business profile once; Paige autonomously publishes posts, uploads images, manages reviews, and tracks rankings. Minimal ongoing human involvement.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│  PAIGE AI AUTONOMOUS AGENT (paige.com)                          │
│                                                                 │
│  Configuration (one-time, human):                               │
│  ├── Business info, services, tone, keywords                    │
│  ├── Review response style (formal/friendly/professional)        │
│  ├── Posting topics (services, case studies, tips, events)      │
│  └── Photo upload cadence + image sources                       │
│                                                                 │
│  Autonomous Execution (24/7):                                   │
│  ├── Identifies ranking opportunities vs. competitors           │
│  ├── Publishes keyword-rich posts (optimal frequency)           │
│  ├── Uploads optimized images/videos on schedule                │
│  ├── Responds to ALL new reviews (personalized AI)              │
│  ├── Manages Q&A section (answers common questions)             │
│  └── Syncs to 40+ directories (Yelp, Apple Maps, Bing, Waze)   │
│                                                                 │
│  Citation Management:                                           │
│  $40/month add-on → submits to 40+ citation sources             │
│                                                                 │
│  Reporting:                                                     │
│  Monthly email → performance metrics, review score, rankings    │
└─────────────────────────────────────────────────────────────────┘
         │
         ▼ (YANDEX MARKET — separate)
┌─────────────────────────────────────────────────────────────────┐
│  Yandex Business (manual or n8n mini-workflow)                  │
│  (Paige does not support Yandex natively)                       │
└─────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- Paige AI ($99/month per business)
- Paige Citation add-on ($40/month, optional)
- Yandex Business (manual or lightweight n8n workflow)
- GBP API (handled by Paige internally)

### Data Flow
1. Human configures Paige with business details, services, content preferences
2. Paige AI autonomously identifies content opportunities, posting schedule
3. Posts published to GBP automatically; photos uploaded on schedule
4. New reviews detected → AI response generated and posted within hours
5. 40+ directory citations managed via Paige's partner network
6. Monthly: Paige generates performance report → email to business owner
7. Yandex Business: separate lightweight management (manual or minimal n8n workflow)

### Automation Level
- **GBP posts:** 97%
- **GBP review responses:** 95%
- **Photo uploads:** 90%
- **Q&A management:** 85%
- **Citation management (40+ dirs):** 90%
- **Yandex Business:** 0% (not supported)
- **Overall (Google market): ~91% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Paige AI | $99 |
| Citation add-on | $40 |
| Yandex Business (manual) | $0 |
| **Total** | **$139/month** |

### Complexity
- **Setup time:** 1–2 days (initial configuration)
- **Difficulty:** Very Low — SaaS, no coding
- **Maintenance:** 30 min/month (review monthly report)

### Pros
- Highest automation level for GBP (91%+)
- "Set-it-and-forget-it" design
- 40+ directory citations included
- No engineering resources needed
- Best for small B2B teams wanting maximum automation

### Cons
- No Yandex Business support
- Less transparency into what AI is publishing
- $139/month without Yandex market coverage
- Limited customization vs. custom pipeline

### Best Suited For
Single-location B2B companies, primarily global market (English-speaking), team without engineering resources, wanting zero-maintenance GBP presence.

---

## Variant 7: GoHighLevel CRM-Integrated — Review Automation + Pipeline Triggers

### Description
Use GoHighLevel as the unified CRM + automation platform. Pipeline stage triggers fire review requests at the right moment (7 days post deal close), manage review reputation, and maintain GBP posting — all from a single platform connected to the sales pipeline.

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│  GoHighLevel CRM + WORKFLOW AUTOMATION                           │
│                                                                  │
│  Pipeline Trigger Workflows:                                     │
│                                                                  │
│  "Deal Closed Won" → Wait 7 days → Review Request Sequence:     │
│  │                                                               │
│  ├── Day 7: SMS review request with Yandex Maps link             │
│  ├── Day 10: Email review request with Google Maps link          │
│  ├── Day 14: WhatsApp follow-up if no review yet                 │
│  └── Log review request status in CRM                           │
│                                                                  │
│  Reputation Management Workflow:                                 │
│  │                                                               │
│  ├── New review detected (GBP/Yandex) → real-time alert         │
│  ├── Sentiment classification (1-3 stars = negative pipeline)    │
│  ├── AI response draft generated → Slack approval queue          │
│  ├── 4-5 stars → auto-reply within 2 hours                      │
│  └── 1-3 stars → "Negative Review SLA" pipeline: 30 min max    │
│                                                                  │
│  GBP Content Workflow:                                           │
│  │                                                               │
│  ├── Monday: AI post generated from "Recent Case Study" CRM data │
│  ├── Thursday: AI post generated from "Product Update" feed      │
│  └── Auto-published to GBP via GoHighLevel GBP integration      │
│                                                                  │
│  Reporting Dashboard:                                            │
│  ├── Review velocity: new reviews/month                          │
│  ├── Average rating trend                                        │
│  ├── Review response time average                                │
│  └── GBP post engagement (clicks, calls)                        │
└──────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- GoHighLevel ($97–297/month) — CRM + workflow automation + reputation management
- GoHighLevel GBP native integration (built-in)
- GoHighLevel SMS/Email/WhatsApp delivery (built-in)
- Yandex Business API (via GHL webhook → n8n bridge for Russian market)
- Claude API or OpenAI (via GHL AI content generation)

### Data Flow
1. Sales rep marks deal "Closed Won" in GoHighLevel pipeline
2. 7-day wait → automated SMS sent with Yandex Maps review link
3. 10-day wait → automated email with Google Maps review link
4. GHL monitors GBP for new reviews → alerts immediately
5. Positive reviews (4-5 stars) → AI response generated + auto-posted
6. Negative reviews (1-3 stars) → SLA timer starts → Slack alert → human responds within 30 min
7. Twice weekly: GHL workflow reads case study data from CRM → generates GBP post → publishes

### Automation Level
- **Review requests:** 95% (CRM trigger → auto-send sequence)
- **Review responses (positive):** 90%
- **Review responses (negative):** 50% (AI draft, human approves)
- **GBP posts:** 80%
- **Reporting:** 85%
- **Overall: ~80% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| GoHighLevel Pro | $97 |
| SMS credits (100 reviews/month) | $10–20 |
| Claude API | $15 |
| **Total** | **$122–132/month** |

### Complexity
- **Setup time:** 1–2 weeks (pipeline + workflow configuration)
- **Difficulty:** Medium — GoHighLevel has learning curve
- **Maintenance:** 1–2 hours/week

### Pros
- CRM integration is the differentiator — review requests triggered at perfect timing
- Single platform for CRM + local SEO + reputation
- Pipeline stage triggers are highly configurable
- SMS + Email + WhatsApp review requests in sequence
- SLA management for negative reviews

### Cons
- GoHighLevel learning curve is steep
- Yandex Business requires separate integration bridge
- Not designed specifically for local SEO — some GBP features are less polished
- No multi-location listing management

### Best Suited For
B2B companies where sales pipeline is the primary driver of review velocity, teams already evaluating GoHighLevel as a CRM, $100–200/month budget.

---

## Variant 8: Custom API Pipeline — Full GBP + Yandex + 2GIS Automation

### Description
Custom-built automation service using official APIs for GBP, Yandex Business, and 2GIS. TypeScript microservice handles posting, review monitoring, response generation, and performance reporting for all three major platforms used in Russia.

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│  LOCAL SEO AUTOMATION SERVICE (TypeScript, VPS)                  │
│                                                                  │
│  src/                                                            │
│  ├── platforms/                                                  │
│  │   ├── gbp/                                                    │
│  │   │   ├── posts.ts     (GBP Posts REST API — direct HTTP)     │
│  │   │   ├── reviews.ts   (GBP Reviews REST API — direct HTTP)   │
│  │   │   └── photos.ts    (GBP Media REST API — direct HTTP)     │
│  │   ├── yandex/                                                  │
│  │   │   ├── posts.ts     (Yandex Business REST API)             │
│  │   │   └── reviews.ts   (Yandex Business REST API)             │
│  │   └── 2gis/                                                   │
│  │       └── reviews.ts   (2GIS Partner API)                     │
│  ├── ai/                                                         │
│  │   ├── post-generator.ts  (Claude API — locale-aware)          │
│  │   └── review-responder.ts (Claude API — tone-aware)           │
│  ├── crm/                                                        │
│  │   └── amocrm.ts        (review request trigger on deal close)  │
│  ├── reporting/                                                   │
│  │   ├── local-falcon.ts   (rank tracking API)                   │
│  │   └── sheets.ts         (gspread — unified dashboard)         │
│  └── scheduler.ts          (cron: post 2×/week, review every 1h) │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
         │              │              │
         ▼              ▼              ▼
   GBP API        Yandex Business   2GIS Partner
   (Google)       API (Yandex)      API (2GIS)
```

### Technology Stack
- TypeScript / Node.js service on VPS
- `@googleapis/mybusinessbusinessinformation` (GBP business info)
- GBP Posts REST API — direct HTTP calls (no separate npm package; use `@googleapis/mybusinessbusinessinformation` auth)
- GBP Reviews REST API — direct HTTP calls (same auth pattern)
- Yandex Business REST API (reviews + posts)
- 2GIS Partner API (review monitoring)
- Claude API (Russian + English content generation)
- amoCRM API (deal stage webhook → review request)
- Local Falcon API (geo-grid rank tracking)
- `gspread` (Google Sheets unified dashboard)

### Data Flow
1. Cron 2×/week: generate post content (Claude API) → publish to GBP + Yandex Business
2. Cron hourly: fetch new reviews from GBP + Yandex Business + 2GIS
3. For each review: Claude generates locale-appropriate response
4. Auto-post response for 4-5 stars; flag for human in Sheets for 1-3 stars
5. amoCRM webhook on deal close → 7-day delay → SMS review request sent
6. Local Falcon API: daily geo-grid rank check for each platform
7. Weekly: Google Sheets dashboard updated with all platform metrics

### Automation Level
- **Post publishing (all platforms):** 95%
- **Review responses:** 80%
- **Review requests:** 90%
- **Rank tracking:** 100%
- **Listing management:** 30% (manual for non-API-supported directories)
- **Overall: ~79% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| VPS (Hetzner CX11) | $5 |
| Claude API | $30–60 |
| Local Falcon API | $20–40 |
| amoCRM | $15–50 |
| **Total** | **$70–155/month** |

### Complexity
- **Setup time:** 4–8 weeks
- **Difficulty:** High — TypeScript engineering + multiple API credentials + OAuth management
- **Maintenance:** 3–5 hours/week

### Pros
- Only architecture covering GBP + Yandex Business + 2GIS simultaneously
- Maximum control and customizability
- Own data ownership (no SaaS dependencies)
- Can add any future platform (Авито, Zoon, Flamp) by adding new module
- Best for B2B analytics company with in-house engineering

### Cons
- Significant engineering investment
- 2GIS Partner API requires application and approval
- GBP API quota requires separate Google approval
- Complex credential management across three platforms
- Higher maintenance burden

### Best Suited For
B2B companies with in-house engineering team, deep Russian market focus requiring all three platforms, wanting full control over automation logic.

---

## Variant 9: SE Ranking + n8n — Yandex-Aware SEO Suite

### Description
SE Ranking is the only affordable all-in-one SEO platform with native Yandex rank tracking support. Combined with n8n for GBP and Yandex Business automation, this creates a complete local SEO system with proper Russian search engine support.

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│  SE RANKING (Yandex-aware SEO platform)                          │
│                                                                  │
│  Rank Tracking:                                                  │
│  ├── Google rank: daily updates, local pack tracking             │
│  ├── Yandex rank: daily updates (only affordable tool with this) │
│  ├── Geo-specific: track city-level positions (Moscow, SPb, etc) │
│  └── Competitor rank comparison                                  │
│                                                                  │
│  Site Audit:                                                     │
│  ├── Technical SEO issues (weekly automated audit)              │
│  ├── NAP consistency checker                                     │
│  └── Schema markup validator                                     │
│                                                                  │
│  Backlink Monitor:                                               │
│  └── New/lost local backlinks detection                          │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
                               │ SE Ranking API
                               ▼
┌──────────────────────────────────────────────────────────────────┐
│  n8n AUTOMATION LAYER                                            │
│                                                                  │
│  WF-1: GBP Post Automation (2×/week)                             │
│  → Claude API: generate post → GBP API: publish                  │
│                                                                  │
│  WF-2: Yandex Business Post Automation (2×/week)                 │
│  → Claude API: generate Russian post → Yandex API: publish       │
│                                                                  │
│  WF-3: Review Monitor + Response (daily)                         │
│  → GBP reviews → Claude EN response → auto-post                  │
│  → Yandex reviews → Claude RU response → auto-post              │
│  → 1-3 star reviews → Telegram alert                            │
│                                                                  │
│  WF-4: Weekly Rank Report                                        │
│  → SE Ranking API → pull Google + Yandex positions              │
│  → Telegram: "Top movers this week: [list]"                     │
│  → Sheets: append rank data                                      │
└──────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- SE Ranking ($65–119/month) — Yandex rank tracking
- n8n (self-hosted) — automation orchestrator
- Claude API (content + review responses, EN + RU)
- GBP API (via n8n)
- Yandex Business API (via n8n HTTP node)
- Telegram Bot API (alerts)
- Google Sheets (unified dashboard)

### Data Flow
1. SE Ranking tracks Google + Yandex positions daily for all target keywords
2. n8n 2×/week: Claude generates GBP post (EN) → publishes; Claude generates Yandex post (RU) → publishes
3. n8n daily: checks both platforms for new reviews → AI responses posted
4. n8n weekly: SE Ranking API → pull rank data → Telegram digest + Sheets update
5. SE Ranking weekly audit: flags technical issues → Telegram alert

### Automation Level
- **Rank tracking (Google + Yandex):** 100%
- **GBP posts:** 90%
- **Yandex Business posts:** 80%
- **Review responses:** 80%
- **Technical audit:** 85%
- **Overall: ~87% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| SE Ranking (Essential) | $65 |
| n8n self-hosted | $10 |
| Claude API | $25–50 |
| **Total** | **$100–125/month** |

### Complexity
- **Setup time:** 2–3 weeks
- **Difficulty:** Medium
- **Maintenance:** 2 hours/week

### Pros
- Only setup with proper Yandex rank tracking (most tools only have Google)
- Good cost/feature ratio
- Dual-platform posting automation (Google + Yandex)
- SE Ranking API enables automated reporting
- Best for companies needing Yandex ranking data

### Cons
- No listing management / citation building
- No automated review generation (no CRM integration)
- No 2GIS support
- SE Ranking API has rate limits

### Best Suited For
B2B companies needing to track both Google and Yandex local rankings simultaneously, $100–150/month budget, 1 technical marketer available.

---

## Variant 10: Full-Stack Hybrid — Search Atlas OTTO + n8n Yandex + RocketData RU

### Description
The most comprehensive architecture balancing automation level, coverage, and cost. Search Atlas OTTO SEO acts as the autonomous Google agent; n8n handles Yandex and 2GIS; RocketData manages Russian directory listings. Covers all major local SEO tasks for both markets.

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│  SEARCH ATLAS OTTO SEO (autonomous Google agent)                 │
│                                                                  │
│  Autonomous capabilities:                                        │
│  ├── GBP management: posts, photos, Q&A, hours updates           │
│  ├── Site audit: weekly technical SEO scan + auto-fix            │
│  ├── Content optimization: AI rewrites underperforming pages      │
│  ├── Local rank tracking: geo-grid, keyword × location           │
│  ├── Backlink monitoring and alerts                              │
│  └── Schema markup validation and auto-suggestions               │
└─────────────────────────────────┬────────────────────────────────┘
                                  │ reporting API
                                  ▼
┌──────────────────────────────────────────────────────────────────┐
│  n8n ORCHESTRATION HUB                                           │
│                                                                  │
│  WF-1: Yandex Business Manager (daily)                           │
│  → Yandex API: new reviews → Claude RU response → auto-post      │
│  → Yandex API: 2×/week publish Russian post                      │
│  → 2GIS API: new reviews → Claude RU response → flag for review  │
│                                                                  │
│  WF-2: CRM Review Request Pipeline                               │
│  → amoCRM webhook (deal closed) → 7-day delay → SMS via SMSC.ru  │
│  → Review request: Yandex Maps link (primary RU platform)        │
│                                                                  │
│  WF-3: Unified Weekly Report                                     │
│  → OTTO API: Google metrics                                      │
│  → Yandex.Metrica API: Russian local traffic                     │
│  → Combine → Telegram digest + Google Sheets                     │
└─────────────────────────────────┬────────────────────────────────┘
                                  │
                                  ▼
┌──────────────────────────────────────────────────────────────────┐
│  ROCKETDATA (Russian listing management)                         │
│                                                                  │
│  Syncs NAP to: Яндекс, 2GIS, Zoon, Flamp, Yell.ru,              │
│  Авито, and 15+ more Russian directories                         │
│  → Monthly consistency audit                                     │
│  → Change propagation: update once → all platforms updated       │
└──────────────────────────────────────────────────────────────────┘
         │                         │                    │
         ▼                         ▼                    ▼
  Google Maps             Yandex Maps              Russian
  (Search Atlas)          (n8n + Yandex API)       Directories
                                                  (RocketData)
```

### Technology Stack
- **Google automation:** Search Atlas OTTO SEO ($199/month)
- **Yandex/2GIS automation:** n8n + Yandex Business API + Claude API
- **Russian listings:** RocketData ($50–150/month)
- **Review generation:** amoCRM + SMSC.ru SMS gateway
- **Analytics:** Search Atlas dashboard + Yandex.Metrica + Google Sheets
- **Alerts:** Telegram Bot API (Russian team)

### Data Flow
1. Search Atlas OTTO autonomously manages all GBP activity (posts, photos, Q&A)
2. n8n daily: Yandex Business reviews → Claude RU response → auto-posted
3. n8n 2×/week: Claude generates Russian post → Yandex Business API publishes
4. amoCRM deal close → n8n triggered → 7-day delay → SMSC.ru SMS with Yandex Maps review link
5. RocketData: any NAP change → propagates to all 15+ Russian directories automatically
6. n8n weekly: aggregates metrics from Search Atlas + Yandex.Metrica → Telegram digest

### Automation Level
- **GBP posts + management:** 95% (OTTO)
- **Yandex Business posts:** 85% (n8n)
- **Review responses (Google):** 90% (OTTO)
- **Review responses (Yandex):** 80% (n8n + Claude)
- **Review requests:** 90% (CRM trigger)
- **Russian directory sync:** 90% (RocketData)
- **Rank tracking (Google + Yandex):** 90%
- **Overall: ~88% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Search Atlas OTTO (Starter) | $199 |
| RocketData (1–3 locations) | $50–100 |
| n8n self-hosted | $10 |
| Claude API | $25–50 |
| amoCRM | $15–50 |
| SMSC.ru SMS (100 SMS) | $3–5 |
| **Total** | **$302–414/month** |

### Complexity
- **Setup time:** 3–5 weeks
- **Difficulty:** Medium-High — multiple systems to integrate
- **Maintenance:** 2–3 hours/week

### Pros
- Highest automation level covering BOTH Google and Russian markets
- No single point of failure — modular architecture
- OTTO handles Google autonomously; n8n handles Yandex/2GIS; RocketData handles directories
- CRM-triggered review requests at optimal timing
- Telegram alerts for Russian team, Slack for global team

### Cons
- Highest cost of all variants ($302–414/month)
- Multiple vendors to manage
- Search Atlas OTTO is newer — less proven track record
- No 2GIS posting (read-only API)

### Best Suited For
B2B companies with serious local SEO investment, operating in both Russian and global markets, 1–5 locations, $300–400/month local SEO budget, wanting the most automated dual-market solution.

---

## Summary Comparison Matrix

| Variant | Automation % | Monthly Cost | Setup Time | Market Coverage | Best For |
|---------|-------------|--------------|------------|-----------------|----------|
| 1. Manual GBP + Calendar | 0% | $15 | 1 day | Google + Yandex (manual) | Solo founders |
| 2. n8n GBP + AI Reviews | 63% | $30–60 | 1–2 days | Google | Single location, starter |
| 3. Semrush Local + n8n Yandex | 78% | $175–220 | 1–2 weeks | Google + Yandex | Existing Semrush users |
| 4. Russian Stack (Revvy+RocketData) | 71% | $130–325 | 2–3 weeks | Yandex + 2GIS + RU dirs | Russian-primary |
| 5. BrightLocal Multi-Location | 80% | $129–149 | 2–3 weeks | Google (multi-location) | 2–20 locations |
| 6. Paige AI Autonomous | 91% | $139 | 1–2 days | Google + 40 dirs | No-code, global focus |
| 7. GoHighLevel CRM | 80% | $122–132 | 1–2 weeks | Google + partial Yandex | CRM-driven review gen |
| 8. Custom API (GBP+Yandex+2GIS) | 79% | $70–155 | 4–8 weeks | Google + Yandex + 2GIS | Engineering team |
| 9. SE Ranking + n8n | 87% | $100–125 | 2–3 weeks | Google + Yandex ranks | Yandex rank tracking |
| 10. Full-Stack Hybrid (OTTO+n8n+RD) | 88% | $302–414 | 3–5 weeks | Google + Yandex + RU dirs | Comprehensive dual-market |
