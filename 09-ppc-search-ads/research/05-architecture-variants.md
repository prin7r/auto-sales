# PPC Search Ads — 10 Architecture Variants

**Context:** B2B marketing analytics company, Russian + global markets  
**Date:** April 2026  
**Scope:** Google Ads + Yandex.Direct fully automated PPC management

---

## Variant 1: Minimal — Native Platform Autopilot (Zero-Tool)

### Description
Rely entirely on Google Ads Smart Bidding + Yandex.Direct auto-strategies with no third-party tooling. Human sets targets and assets; platforms execute everything. Ideal for accounts with <$5K/month spend and limited engineering resources.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│  GOOGLE ADS                        YANDEX.DIRECT            │
│                                                             │
│  Campaign structure (human)        Campaign structure        │
│       │                                   │                 │
│  AI Max / PMax campaigns           Auto-strategy             │
│  (Target CPA / ROAS)               "Optimization for        │
│       │                            Conversions"             │
│  RSA creative assets               Smart Design ads          │
│  (10+ headlines, human)            (auto-generated)          │
│       │                                   │                 │
│  Google Analytics 4 ──────────────► CRM webhook             │
│  (goal tracking)                   → Yandex.Metrica         │
│                                    (goal tracking)           │
└─────────────────────────────────────────────────────────────┘
         │                                   │
         ▼                                   ▼
   Weekly manual review               Weekly manual review
   (budget / targets)                 (budget / targets)
```

### Technology Stack
- Google Ads native (Performance Max / AI Max campaigns)
- Yandex.Direct native (auto-strategy "Optimization for Conversions")
- Google Analytics 4 (conversion tracking)
- Yandex.Metrica (conversion + goal tracking with CRM webhook)
- CRM (HubSpot / amoCRM / Bitrix24) for offline conversion signals

### Data Flow
1. Human defines campaign structure, ad assets, target CPA/ROAS
2. Google's Smart Bidding processes 70M+ signals per auction; Yandex processes device, time, user-behavior signals
3. GA4 fires conversion events → imported back to Google Ads (enhanced conversions for leads)
4. CRM webhook fires deal-stage updates → Yandex.Metrica goals → feeds Yandex auto-strategy
5. Human reviews weekly: checks CPA trend, adjusts targets, refreshes creative assets quarterly

### Automation Level
- **Bidding:** 100% automated
- **Creative testing:** 100% automated (RSA / Smart Design)
- **Budget pacing:** 100% automated
- **Reporting:** 0% automated (manual export)
- **Overall: ~70% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Platform costs (ad spend) | Variable |
| Google Ads | Free |
| Yandex.Direct | Free |
| GA4 | Free |
| **Total tooling** | **$0/month** |

### Complexity
- **Setup time:** 1–2 weeks (campaign structure + conversion tracking)
- **Difficulty:** Low — no coding required
- **Maintenance:** 2–4 hours/week

### Pros
- Zero tooling cost
- Platforms have the best access to their own optimization signals
- Google AI Max consistently outperforms manual by 14%+ on conversions
- Yandex Smart Design auto-generates ad variations — saves 60% creative effort

### Cons
- No cross-platform visibility (Yandex and Google are silos)
- No anomaly detection or automated alerts — problems discovered late
- Reporting is fully manual
- No custom attribution modeling
- Limited negative keyword automation

### Best Suited For
Bootstrapped B2B companies, $500–$5K/month total ad spend, teams without dedicated PPC engineers, accounts with <30 conversions/month per platform.

---

## Variant 2: Starter — n8n Monitoring Layer

### Description
Add an n8n workflow layer on top of native platform automation for daily monitoring, alerting, and basic reporting. No custom code — pure n8n visual automation with Google Ads API and Slack alerts.

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────┐
│  PLATFORMS (Automated Bidding)                               │
│  Google Ads (Smart Bidding) ──┐                              │
│  Yandex.Direct (auto)  ───────┼─ Both run fully autonomous   │
└───────────────────────────────┼──────────────────────────────┘
                                │ API pull (daily)
                                ▼
┌──────────────────────────────────────────────────────────────┐
│  n8n (self-hosted or cloud)                                  │
│                                                              │
│  ┌─ Schedule Trigger (daily 8AM) ──────────────────────┐     │
│  │                                                     │     │
│  │  Google Ads API → Get campaign metrics              │     │
│  │       │                                             │     │
│  │  Performance Scoring (0-100 per campaign)           │     │
│  │       │                                             │     │
│  │  ┌────┴────┐                                        │     │
│  │  ▼         ▼                                        │     │
│  │ Score     Score                                     │     │
│  │ >=75      <=34                                      │     │
│  │  │         │                                        │     │
│  │ Slack    Slack                                      │     │
│  │ #wins  #urgent                                      │     │
│  │         │                                           │     │
│  │  Google Sheets: Append daily metrics row            │     │
│  │  Email: Weekly summary report                       │     │
│  └─────────────────────────────────────────────────────┘     │
└──────────────────────────────────────────────────────────────┘
         │                              │
         ▼                              ▼
    Slack Alerts                  Google Sheets
    (real-time)                   (performance DB)
```

### Technology Stack
- Google Ads API (via n8n native node)
- n8n (self-hosted on VPS ~$10/month, or n8n cloud ~$20/month)
- Google Sheets (metrics storage + dashboard)
- Slack (alert destination)
- Gmail (weekly email reports)
- Yandex.Direct API (via HTTP Request node, custom)

### Data Flow
1. n8n schedule triggers daily at 8AM
2. Google Ads node pulls campaign-level metrics (clicks, conversions, CPA, CTR)
3. Code node calculates performance score 0–100 per campaign
4. IF nodes route: score ≥75 → Slack #wins; score ≤34 → Slack #urgent
5. All data appended to Google Sheets master log
6. Weekly: n8n aggregates 7-day data → sends email report
7. Yandex.Direct: HTTP Request node hits YD API → same scoring logic

### Automation Level
- **Bidding:** 100% (platform native)
- **Monitoring/alerting:** 95% automated
- **Reporting:** 80% automated (manual interpretation)
- **Negative keywords:** 0%
- **Overall: ~75% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| n8n self-hosted (VPS) | $10–20 |
| n8n Cloud (alternative) | $20 |
| Google Sheets | Free |
| Slack | Free |
| **Total tooling** | **$20–40/month** |

### Complexity
- **Setup time:** 1–2 days
- **Difficulty:** Low — import existing n8n workflow templates, configure credentials
- **Maintenance:** 30 min/week

### Pros
- Eliminates manual daily review (~2h/day saved)
- Instant anomaly alerts before budget is wasted
- Google Sheets dashboard requires no BI tool
- Easy to extend: add Yandex, Microsoft Ads nodes

### Cons
- Google Ads API requires developer token (Google approval process 2–4 weeks)
- No automatic actions — only alerts (human still makes changes)
- Yandex.Direct integration requires custom HTTP node (no native n8n support)
- No negative keyword automation

### Best Suited For
Small teams, $2K–$20K/month ad spend, 1–2 person marketing team, companies already using n8n for other automations.

---

## Variant 3: Intermediate — n8n + AI Copy + Negative Keyword Automation

### Description
Extends Variant 2 with AI-powered ad copy generation and automated negative keyword management. Uses Claude (`claude-sonnet-4-6` or `claude-haiku-4-5`) to analyze search terms weekly and add negatives programmatically via Google Ads API.

### Architecture Diagram

```
┌────────────────────────────────────────────────────────────────────┐
│  SIGNAL ENGINEERING LAYER (n8n)                                    │
│                                                                    │
│  ┌─ DAILY: Performance Monitor ─────────────────────────────────┐  │
│  │  Google Ads API → Score → Slack/Sheets (same as Variant 2)   │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                    │
│  ┌─ WEEKLY: Negative Keyword Engine ────────────────────────────┐  │
│  │                                                              │  │
│  │  Google Ads: Get Search Term Report                          │  │
│  │       │                                                      │  │
│  │  Claude AI: Classify each term                               │  │
│  │  ("relevant" / "irrelevant" / "competitor")                  │  │
│  │       │                                                      │  │
│  │  IF irrelevant → Google Ads API: Add Negative Keyword        │  │
│  │  IF competitor → Flag for human review in Sheets             │  │
│  │  IF relevant   → Log as positive signal                      │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                    │
│  ┌─ ON-DEMAND: Ad Copy Generator ───────────────────────────────┐  │
│  │                                                              │  │
│  │  Google Sheets (keyword/persona matrix)                      │  │
│  │       │                                                      │  │
│  │  Claude AI: Generate 15 headlines + 4 descriptions           │  │
│  │  (per persona: CMO / Data Analyst / RevOps)                  │  │
│  │       │                                                      │  │
│  │  Google Ads API: Upload RSA assets to campaign               │  │
│  │       │                                                      │  │
│  │  Slack: "New RSAs uploaded — review in 7 days"               │  │
│  └──────────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- Google Ads API (Python `google-ads-python` v22 or Node `google-ads-api` v23)
- n8n (self-hosted) with Code nodes for API calls
- Claude API (claude-sonnet-4-6) for NL classification + copy generation
- Google Sheets (keyword matrix, negative keyword log, copy variants)
- Slack (alerts)
- Yandex.Direct API v5 (HTTP) for RU market

### Data Flow
1. **Daily:** n8n pulls metrics → scores campaigns → alerts
2. **Weekly (Monday 9AM):** n8n pulls search term report (all queries from last 7 days)
3. Claude classifies each query: relevant / irrelevant / competitor / informational
4. Irrelevant terms → Google Ads API `adGroupCriteria.create()` with NEGATIVE type
5. Competitor terms → flagged in Google Sheets for human decision
6. **Monthly:** human updates keyword matrix in Sheets with new product/service angles
7. n8n triggers copy generation: Claude writes 15 headlines × 3 personas → uploads RSA assets

### Automation Level
- **Bidding:** 100%
- **Monitoring:** 95%
- **Negative keywords:** 80% (irrelevant auto-added; competitor requires human)
- **Ad copy:** 70% (AI drafts, human reviews before upload or auto-uploads)
- **Overall: ~85% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| n8n self-hosted | $20 |
| Claude API (Sonnet) | $30–50 |
| Google Ads API dev token | Free |
| **Total tooling** | **$50–70/month** |

### Complexity
- **Setup time:** 1–2 weeks (API credentials + n8n workflow build)
- **Difficulty:** Medium — requires API credentials, some code node logic
- **Maintenance:** 1 hour/week

### Pros
- Negative keyword management is the #1 waste reducer (57% of B2B spend on non-converting terms)
- AI copy generation cuts creative production by 70%
- Full audit trail in Google Sheets
- Direct API writes — no UI clicking

### Cons
- Google Ads API developer token requires Google approval (bureaucratic process)
- Claude classification is not 100% accurate — requires periodic review of auto-added negatives
- Yandex.Direct API requires separate OAuth token management
- n8n Code nodes require basic JavaScript knowledge

### Best Suited For
B2B companies with $5K–$50K/month ad spend, 1–2 marketing engineers available, wanting hands-off negative keyword management and AI-generated copy variants.

---

## Variant 4: Intermediate+ — Optmyzr Managed Suite (Russian + Global)

### Description
Use Optmyzr as the primary PPC management platform for Google Ads and Microsoft Ads, with Yandex.Direct managed separately via native tools. Rule Engine automates bid adjustments, budget pacing, and QS alerts with zero coding.

### Architecture Diagram

```
┌─────────────────────────────────────────────┐
│  GOOGLE ADS + MICROSOFT ADS                  │
│              │                               │
│         OPTMYZR                              │
│  ┌───────────────────────────────────────┐   │
│  │  Rule Engine (no-code rules)          │   │
│  │  ├── Budget pacing alerts (hourly)    │   │
│  │  ├── QS degradation alert (<6)        │   │
│  │  ├── Impression share drop alert      │   │
│  │  ├── Auto-pause overspend campaigns   │   │
│  │  └── Auto-add negatives from SQR      │   │
│  │                                       │   │
│  │  PPC Audit (100+ prebuilt checks)     │   │
│  │  One-Click Optimizations              │   │
│  │  Shopping optimization                │   │
│  │  Reporting (white-label)              │   │
│  └───────────────────────────────────────┘   │
└─────────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────┐
│  YANDEX.DIRECT (separate)                   │
│  Native auto-strategies +                   │
│  Yandex.Metrica goals                        │
│  Manual monthly review                      │
└─────────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────┐
│  CRM (HubSpot / amoCRM)                      │
│  Offline conversion import                  │
│  → Google Ads Enhanced Conversions           │
│  → Yandex.Metrica webhook                   │
└─────────────────────────────────────────────┘
```

### Technology Stack
- Optmyzr (Rule Engine, PPC Audit, Reporting) — $249–499/month
- Google Ads API (via Optmyzr native connection)
- Microsoft Ads API (via Optmyzr native connection)
- Yandex.Direct native interface + API
- HubSpot / amoCRM for offline conversion import
- Zapier or Make.com for CRM → Google Ads conversion upload

### Data Flow
1. Optmyzr connects to Google Ads + Microsoft Ads via OAuth
2. Rule Engine runs hourly: checks budget pacing, QS scores, impression share
3. Auto-pause rule fires when campaign exceeds daily budget + 15%
4. Search term analysis runs weekly: Optmyzr SQR analysis → auto-suggest negatives (human 1-click approval)
5. CRM: HubSpot deal stage webhook → Make.com → Google Ads Offline Conversions API upload
6. Yandex.Direct: manual monthly review with native interface (Optmyzr does not support Yandex)
7. Monthly reporting: Optmyzr generates white-label PDF/dashboard reports

### Automation Level
- **Bidding:** 100% (platform native)
- **Budget pacing:** 95% (automated with human override)
- **Negative keywords:** 70% (suggestions with 1-click approval)
- **Reporting:** 85% automated
- **Yandex:** 70% (native auto-strategy only)
- **Overall: ~82% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Optmyzr Pro | $499 |
| Make.com (CRM conversion bridge) | $16 |
| amoCRM / HubSpot | $50–150 |
| **Total tooling** | **$565–665/month** |

### Complexity
- **Setup time:** 3–5 days
- **Difficulty:** Low — no coding, visual rule builder
- **Maintenance:** 2–3 hours/week

### Pros
- Built by former Google engineers — rule logic is PPC-expert-grade
- Handles Google + Microsoft simultaneously
- No API credentials management (Optmyzr handles auth)
- 14-day free trial
- White-label reporting for client-facing work

### Cons
- $499/month is significant for small accounts
- Does not support Yandex.Direct — separate workflow required
- Less flexible than custom code for complex B2B scenarios
- Rule Engine is powerful but not AI-driven — rules must be manually defined

### Best Suited For
Agencies or B2B companies with $20K–$500K/month Google+Microsoft spend, teams without engineering resources, needing white-label reporting for clients.

---

## Variant 5: Russian-Market-First — Yandex-Native + n8n Bridge

### Description
Prioritizes Yandex.Direct as the primary channel (40% lower CPC, 25% higher conversion rate for Russian B2B market). Builds a custom automation layer via n8n and tapi-yandex-direct Python library with full Metrica integration.

### Architecture Diagram

```
┌────────────────────────────────────────────────────────────┐
│  YANDEX ECOSYSTEM                                          │
│                                                            │
│  Yandex.Direct ──────────────────────────────┐            │
│  (Auto-strategy: Optimization for            │            │
│   Conversions — CPA target set)              │            │
│       │                                      │            │
│  Yandex.Metrica ────────────────────┐        │            │
│  (CRM webhook → deal stage goals)   │        │            │
│       │                             │        │            │
│  YandexGPT Smart Design ────────────┤        │            │
│  (auto-generates ad variants        │        │            │
│   from landing page)                │        │            │
└─────────────────────────────────────┼────────┼────────────┘
                                      │        │
                                      ▼        ▼
┌────────────────────────────────────────────────────────────┐
│  n8n AUTOMATION LAYER                                      │
│                                                            │
│  ┌─ DAILY ───────────────────────────────────────────────┐ │
│  │ tapi-yandex-direct (Python via n8n Execute Script)    │ │
│  │ → Pull stats: clicks, cost, conversions per campaign  │ │
│  │ → Score 0-100 → Telegram alert (Russian team)         │ │
│  │ → Append to Google Sheets                             │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                            │
│  ┌─ WEEKLY ──────────────────────────────────────────────┐ │
│  │ YD API → Get search queries report                    │ │
│  │ → Claude AI classify (relevant/irrelevant)            │ │
│  │ → YD API: addNegatives() call                         │ │
│  │ → Log to Sheets + Telegram summary                    │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                            │
│  ┌─ MONTHLY ─────────────────────────────────────────────┐ │
│  │ amoCRM pipeline data → Metrica webhook update         │ │
│  │ → Recalibrate CPA target based on revenue/lead data   │ │
│  └───────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────┘
         │
         ▼
  Telegram (alerts)  +  Google Sheets (dashboard)
```

### Technology Stack
- Yandex.Direct API v5 (REST/JSON, OAuth2)
- tapi-yandex-direct (Python library) for API calls
- Yandex.Metrica (analytics + conversion goals)
- YandexGPT Smart Design (auto ad generation — free)
- n8n (self-hosted) with Execute Script node (Python)
- Claude API for search term classification
- amoCRM or Bitrix24 (CRM, Russian-native)
- Telegram Bot API (alerts)

### Data Flow
1. Yandex.Direct runs on auto-strategy "Optimization for Conversions" 24/7
2. amoCRM: on deal stage change → webhook fires → Metrica goal registered → YD algorithm improves
3. n8n daily: Python script via tapi-yandex-direct pulls campaign stats
4. Scoring: CPA vs. target, conversion rate vs. baseline → Telegram alert if deviation >20%
5. Weekly: YD search query report pulled → Claude classifies → negatives added via API
6. Monthly: human reviews CPA targets, adjusts based on actual CRM-reported CAC

### Automation Level
- **Bidding:** 100% (Yandex auto-strategy)
- **Ad generation:** 60% (Smart Design) + 40% human assets
- **Monitoring:** 90%
- **Negative keywords:** 80%
- **CRM feedback loop:** 90% automated
- **Overall: ~84% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| n8n self-hosted (VPS) | $20 |
| Claude API | $20–40 |
| amoCRM | $15–50 |
| tapi-yandex-direct | Free (open source) |
| **Total tooling** | **$55–110/month** |

### Complexity
- **Setup time:** 2–3 weeks (Yandex API OAuth + Metrica goals + CRM webhook)
- **Difficulty:** Medium — Python scripting + Yandex OAuth setup (verbose)
- **Maintenance:** 1–2 hours/week

### Pros
- Optimized for Russian market (40% lower CPC than Google)
- Full Yandex ecosystem integration (Direct + Metrica + YandexGPT)
- tapi-yandex-direct simplifies API calls significantly
- Telegram is the preferred communication channel for Russian teams
- amoCRM / Bitrix24 are dominant Russian CRM platforms

### Cons
- Yandex.Direct API documentation is primarily in Russian
- tapi-yandex-direct is a community library (not official) — may lag API versions
- No cross-platform Google Ads visibility
- Python execution in n8n requires Execute Script node (slightly fragile)

### Best Suited For
Russian B2B companies targeting Russian market primarily, $2K–$30K/month Yandex spend, teams comfortable with Russian ecosystem tools (amoCRM, Telegram, Metrica).

---

## Variant 6: Full Custom Pipeline — Python Microservice Architecture

### Description
Custom Python microservice that manages PPC for both Google Ads and Yandex.Direct via official APIs with full CRM feedback loop, automated negative keywords, and daily reporting. No SaaS tools except CRM. Maximum control, maximum engineering effort.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│  PPC AUTOMATION SERVICE (Python, hosted on VPS)                 │
│                                                                 │
│  src/                                                           │
│  ├── google_ads/                                                │
│  │   ├── campaign_monitor.py   (google-ads-python v22)          │
│  │   ├── negative_kw.py        (search term → GAQL write)       │
│  │   ├── rsa_uploader.py       (asset upload via API)           │
│  │   └── offline_conv.py       (CRM → OfflineConversionUpload)  │
│  ├── yandex_direct/                                             │
│  │   ├── campaign_monitor.py   (tapi-yandex-direct)             │
│  │   ├── negative_kw.py        (Keywords.delete / add)          │
│  │   └── metrica_goals.py      (Metrica Management API)         │
│  ├── ai/                                                        │
│  │   ├── copy_generator.py     (Claude API — headline factory)  │
│  │   └── term_classifier.py    (Claude API — NL classification) │
│  ├── crm/                                                       │
│  │   ├── hubspot_sync.py       (HubSpot API → pipeline data)    │
│  │   └── amocrm_sync.py        (amoCRM API → deal stages)       │
│  ├── reporting/                                                 │
│  │   ├── sheets_writer.py      (gspread)                        │
│  │   └── slack_notifier.py     (slack_sdk)                      │
│  └── scheduler.py              (APScheduler: cron-based)        │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
         │                │                │
         ▼                ▼                ▼
  Google Ads API    Yandex.Direct    CRM (HubSpot/
  (campaigns,       API v5           amoCRM)
  search terms,     (campaigns,
  conversions)      stats, negatives)
```

### Technology Stack
- Python 3.12
- `google-ads-python` v22.1 (official Google library)
- `tapi-yandex-direct` (community Yandex library)
- `anthropic` SDK (Claude for copy generation + term classification)
- `gspread` (Google Sheets API)
- `slack_sdk` (Slack notifications)
- `hubspot-api-client` (HubSpot CRM)
- `APScheduler` (job scheduling: hourly, daily, weekly, monthly jobs)
- PostgreSQL (job state, conversion log, negative keyword audit trail)
- Docker + Compose (deployment)
- VPS (Hetzner CX11 or equivalent — $5/month)

### Data Flow
1. **Every 1 hour:** `campaign_monitor.py` checks both platforms; fires Slack alert if CPA deviates >25%
2. **Every night 2AM:** `negative_kw.py` pulls search term reports from both platforms; Claude classifies; writes negatives back via API; logs to PostgreSQL + Sheets
3. **Every Monday 8AM:** `copy_generator.py` generates new RSA headline variants (15 per persona); `rsa_uploader.py` stages them in Google Ads as paused ads for human approval
4. **On CRM event (webhook):** `hubspot_sync.py` / `amocrm_sync.py` maps deal stage → conversion value → uploads to both platforms via offline conversion APIs
5. **Monthly:** Full performance report generated and emailed

### Automation Level
- **Bidding:** 100%
- **Monitoring:** 100%
- **Negative keywords:** 90% (auto-add irrelevant; competitor requires human)
- **Copy generation:** 80% (AI drafts, human approves before push)
- **CRM feedback loop:** 100%
- **Overall: ~93% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| VPS (Hetzner CX21) | $10 |
| PostgreSQL (managed, optional) | $15 |
| Claude API (Sonnet) | $50–100 |
| HubSpot Starter | $50 |
| **Total tooling** | **$125–175/month** |

### Complexity
- **Setup time:** 4–8 weeks
- **Difficulty:** High — requires Python engineering, API credential management, database setup
- **Maintenance:** 3–5 hours/week (monitoring, debugging, API version updates)

### Pros
- Maximum control and customizability
- No SaaS dependency — own your automation logic
- Best data ownership (PostgreSQL audit trail)
- Handles both Yandex and Google with identical logic
- CRM feedback loop fully closed

### Cons
- Significant engineering investment
- Google Ads API developer token approval takes 2–4 weeks
- API rate limits require careful retry logic
- Higher maintenance burden (library updates, API deprecations)

### Best Suited For
B2B companies with in-house engineering, $20K+/month spend justifying engineering investment, needing custom CRM integration logic not available in SaaS tools.

---

## Variant 7: No-Code Agency Stack — Make.com + Offline Conversion Suite

### Description
Use Make.com (formerly Integromat) as the central automation hub for the full PPC stack: offline conversion upload, ad copy generation via Google Sheets + ChatGPT, budget alerts, and CRM sync. Zero coding — visual scenario builder only.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│  MAKE.COM SCENARIOS                                             │
│                                                                 │
│  Scenario 1: Offline Conversion Upload (HubSpot → Google Ads)  │
│  HubSpot: "Deal Closed Won" trigger                             │
│       │                                                         │
│  Map deal fields → Google Ads conversion format                 │
│       │                                                         │
│  Google Ads: Upload offline conversion (GCLID-based)           │
│       │                                                         │
│  Google Sheets: Log conversion upload                           │
│                                                                 │
│  Scenario 2: Ad Copy Generator                                  │
│  Google Sheets: New row added (topic/keyword)                   │
│       │                                                         │
│  ChatGPT: Generate 15 RSA headlines + 4 descriptions           │
│       │                                                         │
│  Google Sheets: Write generated copy to "Copy Bank" tab         │
│       │                                                         │
│  Slack: "New copy ready for review: [keyword]"                  │
│                                                                 │
│  Scenario 3: Budget Pacing Alert                                │
│  Schedule: Every 4 hours                                        │
│       │                                                         │
│  Google Ads: Get today's spend per campaign                     │
│       │                                                         │
│  IF spend > 90% of daily budget → Slack alert                  │
│  IF spend > 110% of daily budget → Email to manager            │
│                                                                 │
│  Scenario 4: Monthly Report                                     │
│  Google Ads → Aggregate 30-day metrics → Google Sheets          │
│  → Generate PDF (via HTML to PDF module) → Email to client      │
└─────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- Make.com (Pro plan — $16/month)
- Google Ads module (native Make.com)
- HubSpot module (native Make.com)
- ChatGPT (OpenAI module) for copy generation
- Google Sheets module (native)
- Slack module (native)
- Gmail module (native)

### Data Flow
1. HubSpot deal stage changes to "Closed Won" → Scenario 1 fires
2. GCLID (stored from lead capture form) maps deal to original Google click
3. Make.com uploads offline conversion to Google Ads API
4. Google Smart Bidding immediately updates its model with the real conversion event
5. Weekly: human adds new keyword topics to Google Sheets → Scenario 2 fires automatically → generates RSA copy → writes back to Sheets
6. Every 4 hours: Scenario 3 checks budget pacing → alerts if nearing limit
7. Monthly: Scenario 4 runs → exports data → emails report

### Automation Level
- **Bidding:** 100%
- **CRM feedback:** 90%
- **Copy generation:** 70% (human adds topics, AI generates)
- **Budget monitoring:** 90%
- **Reporting:** 70%
- **Overall: ~82% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Make.com Pro | $16 |
| OpenAI API (GPT-4o-mini) | $10–20 |
| HubSpot Starter | $50 |
| **Total tooling** | **$76–86/month** |

### Complexity
- **Setup time:** 3–5 days
- **Difficulty:** Low-Medium — visual builder, no code
- **Maintenance:** 1 hour/week

### Pros
- Fully visual — accessible to non-engineers
- Native Make.com Google Ads + HubSpot modules
- Make.com is significantly cheaper than Zapier for same workflows
- Can be handed off to non-technical staff

### Cons
- Make.com does not support Yandex.Direct natively
- Less flexible than code for complex logic
- Scenario execution limits on lower plans
- No AI-powered negative keyword management (no SQR analysis in Make.com)

### Best Suited For
Marketing agencies managing Google Ads for clients, $5K–$50K/month spend, teams without engineering resources, HubSpot as primary CRM.

---

## Variant 8: Enterprise — SA360 + CRM + Value-Based Bidding Pipeline

### Description
Enterprise-grade architecture using Search Ads 360 as the cross-engine hub with Floodlight conversion tracking, Salesforce CRM integration, and value-based bidding. Optimizes for pipeline revenue, not just form fills.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│  SEARCH ADS 360 (SA360)                                         │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Floodlight Activities (conversion tracking)            │    │
│  │  ├── FL-1: Demo request (value: $50)                    │    │
│  │  ├── FL-2: Free trial start (value: $200)               │    │
│  │  ├── FL-3: MQL confirmed (value: $500 — CRM import)     │    │
│  │  ├── FL-4: SQL qualified (value: $2000 — CRM import)    │    │
│  │  └── FL-5: Closed Won (value: ACV — CRM import)         │    │
│  │                                                         │    │
│  │  Custom Bid Strategy: Target ROAS on weighted values    │    │
│  │  Campaign segmentation:                                 │    │
│  │  ├── Brand (Google + Microsoft)                         │    │
│  │  ├── Competitor (Google + Microsoft)                    │    │
│  │  ├── Category (Google + Microsoft)                      │    │
│  │  └── Long-tail (Google DSA → AI Max)                    │    │
│  └─────────────────────────────────────────────────────────┘    │
│                           │                                     │
└───────────────────────────┼─────────────────────────────────────┘
                            │
             ┌──────────────┼──────────────┐
             ▼              ▼              ▼
       Google Ads     Microsoft Ads    Salesforce CRM
       (campaigns)    (campaigns)      (pipeline data)
             │                              │
             └──────────────┬──────────────┘
                            ▼
                    SA360 Reporting API
                            │
                            ▼
                    Looker Studio Dashboard
                    (cross-platform attribution)
```

### Technology Stack
- Search Ads 360 (SA360) — $3,000–5,000/month minimum
- Floodlight for cross-engine conversion tracking
- Salesforce CRM with SA360 connector
- Google Ads API (via SA360)
- Microsoft Ads API (via SA360)
- SA360 Reporting API for data extraction
- Looker Studio (formerly Data Studio) for dashboards
- Directive's value-based bidding formula: `Proxy Value = Close Rate × ACV × Margin × Stage Probability`

### Data Flow
1. Lead submits demo form → Floodlight FL-1 fires (value: $50)
2. Lead starts free trial → FL-2 fires (value: $200)
3. Sales confirms MQL in Salesforce → Salesforce-SA360 connector fires offline conversion FL-3 ($500)
4. SQL stage → FL-4 ($2000 offline conversion import)
5. Closed Won → FL-5 (actual ACV as conversion value)
6. SA360 bid strategy reoptimizes daily using weighted conversion values across both engines
7. Monthly: SA360 generates cross-platform attribution report → Looker Studio visualization

### Automation Level
- **Bidding:** 100%
- **Cross-engine attribution:** 100%
- **CRM feedback:** 95%
- **Reporting:** 90%
- **Creative:** 80% (RSA + PMax asset automation)
- **Overall: ~93% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| SA360 | $3,000–5,000 |
| Salesforce (Enterprise) | $150–300/user |
| Looker Studio | Free |
| **Total tooling** | **$3,150–5,300/month** |

### Complexity
- **Setup time:** 6–12 weeks (SA360 implementation + Floodlight + Salesforce integration)
- **Difficulty:** Very High — requires SA360 certified partner or dedicated PPC engineer
- **Maintenance:** 5–10 hours/week

### Pros
- Only platform that truly unifies Google Ads + Microsoft Ads in one bid strategy
- Floodlight is the most reliable cross-engine conversion tracking available
- Value-based bidding at scale is not achievable with native tools alone
- Full Salesforce pipeline data feeds algorithm

### Cons
- Very high cost — only justified at $200K+/month ad spend
- Does not support Yandex.Direct
- Requires SA360-certified agency or dedicated specialist
- Long implementation timeline

### Best Suited For
Enterprise B2B companies, $200K+/month Google+Microsoft spend, existing Salesforce investment, needing cross-engine unified optimization.

---

## Variant 9: AI-First Autonomous — Groas AI / Albert AI Class

### Description
Deploy a Level 5 autonomous PPC agent (Groas AI or similar) that makes all campaign decisions autonomously including budget reallocation, bid strategies, creative testing, and channel mix. Human sets business objectives only.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│  BUSINESS OBJECTIVES LAYER (Human)                              │
│  "Acquire 50 MQLs/month at <$200 CAC"                           │
│  "Target: CMOs and VPs of Marketing in SaaS companies"          │
│  "Budget: $30K/month total"                                     │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│  AUTONOMOUS PPC AGENT (Groas AI / Albert AI)                    │
│                                                                 │
│  ┌─ Perception ────────────────────────────────────────────┐    │
│  │  Real-time market signals: competitor ads, SERP changes  │    │
│  │  Audience signals: job title, company size, intent       │    │
│  │  Platform signals: impression share, QS, auction insights │   │
│  └────────────────────────────────────────┬────────────────┘    │
│                                           │                     │
│  ┌─ Decision Engine ──────────────────────▼────────────────┐    │
│  │  Budget reallocation between Google/Yandex/Microsoft    │    │
│  │  Keyword expansion and negative addition                 │    │
│  │  Bid adjustments: device, time, audience, location       │    │
│  │  Creative A/B testing orchestration                      │    │
│  │  Landing page variant selection                          │    │
│  └────────────────────────────────────────┬────────────────┘    │
│                                           │                     │
│  ┌─ Execution Layer ──────────────────────▼────────────────┐    │
│  │  Google Ads API → campaign mutations                    │    │
│  │  Yandex.Direct API → bid/budget changes                 │    │
│  │  Microsoft Ads API → campaign management               │    │
│  │  Reporting → Slack weekly digest                        │    │
│  └─────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- Groas AI (Level 5 autonomous PPC agent — groas.ai)
- OR Albert AI (albertai.com) — similar autonomous capability
- Google Ads API (via agent)
- Yandex.Direct API (agent-managed)
- Microsoft Ads API (agent-managed)
- CRM integration (Salesforce / HubSpot) for conversion signal
- Weekly human review dashboard only

### Data Flow
1. Human inputs: business objective, budget envelope, audience definition, brand safety rules
2. Agent autonomously creates campaign structure, keywords, creative variants
3. Agent monitors real-time auction signals, competitor activity
4. Agent reallocates budget across platforms, campaigns, and time windows based on predicted revenue
5. Agent tests creative variants automatically, pauses underperformers
6. Weekly report delivered to human — no action required unless business objective changes

### Automation Level
- **Everything:** 90–95% automated
- **Human involvement:** Goal-setting, budget approval, creative brand review
- **Overall: ~93% automated (highest available)**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Groas AI / Albert AI | $2,000–5,000+ |
| (includes all platform APIs) | |
| **Total tooling** | **$2,000–5,000/month** |

### Complexity
- **Setup time:** 2–4 weeks (objective setting + integration)
- **Difficulty:** Low operationally (High for procurement/budget approval)
- **Maintenance:** 1–2 hours/week (review weekly digest)

### Pros
- Highest automation level available (L5 — truly autonomous)
- Groas AI claims 40–70% ROI lift over standard platforms
- Cross-platform budget optimization not achievable manually
- Frees entire marketing team from PPC operations

### Cons
- Very high cost — requires large ad spend to justify
- "Black box" — limited visibility into decision rationale
- Vendor lock-in — complex to switch
- Not all platforms supported by all vendors (verify Yandex support)

### Best Suited For
Large B2B companies with $100K+/month total ad spend, executive mandate for full automation, willing to trade transparency for performance.

---

## Variant 10: Hybrid Multi-Platform — n8n Orchestrator + Best-of-Breed Specialists

### Description
The most balanced architecture for a growing B2B company. Uses n8n as the central orchestrator, with specialized tools for each function: Adalysis for Google Ads health, Optmyzr for rule automation, custom scripts for Yandex, and AI for copy/analysis.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│  n8n ORCHESTRATION HUB                                          │
│                                                                 │
│  DAILY HEALTH CHECK (06:00)                                     │
│  ├── Adalysis API → Account health alerts → Slack               │
│  ├── Yandex.Direct API → Stats → Telegram                       │
│  └── Budget check across all platforms → Alert if >90%          │
│                                                                 │
│  WEEKLY OPTIMIZATION (Monday 09:00)                             │
│  ├── Optmyzr Rule Engine → Run optimization rules               │
│  ├── Google Ads SQR → Claude AI classify → Negatives API write  │
│  ├── Yandex YD search query report → Negatives write            │
│  └── Generate performance report → Notion + Email              │
│                                                                 │
│  ON CRM EVENT                                                   │
│  ├── HubSpot webhook → Google Ads offline conversion upload     │
│  ├── amoCRM webhook → Yandex.Metrica goal → YD algorithm feed   │
│  └── Update attribution model in Sheets                         │
│                                                                 │
│  MONTHLY (1st of month)                                         │
│  ├── Claude AI: Generate 15 RSA headlines per campaign theme    │
│  ├── Upload to Google Ads as paused (human approves)            │
│  └── Full attribution report → Looker Studio update             │
└─────────────────────────────────────────────────────────────────┘
       │           │             │            │
       ▼           ▼             ▼            ▼
 Google Ads   Yandex.Direct  HubSpot/     Looker Studio
 Adalysis     tapi-yd        amoCRM       Dashboard
 Optmyzr      Metrica
```

### Technology Stack
- **Orchestration:** n8n (self-hosted)
- **Google Ads health:** Adalysis ($99–149/month)
- **Google Ads rules:** Optmyzr ($249/month, scaled to need)
- **Yandex.Direct:** tapi-yandex-direct (Python, free) via n8n Execute Script
- **AI/Copy:** Claude API (claude-sonnet-4-6)
- **CRM:** HubSpot (global) + amoCRM (Russian market)
- **Reporting:** Looker Studio (free) + Google Sheets
- **Alerts:** Slack (English team) + Telegram (Russian team)

### Data Flow
1. n8n daily trigger → pulls health data from Adalysis API + Yandex.Direct API → unified alert
2. Monday: n8n triggers Optmyzr Rule Engine run via API → optimization rules execute in Google Ads
3. n8n pulls SQR from both platforms → Claude classifies → negatives written back to both platforms
4. CRM events: dual CRM sync — HubSpot → Google Ads conversion; amoCRM → Metrica goal
5. Monthly: Claude generates RSA copy → n8n uploads to Google Ads as paused ads → Slack approval request
6. Looker Studio connects to Google Sheets data source for live dashboard

### Automation Level
- **Bidding:** 100%
- **Monitoring + alerting:** 95%
- **Negative keywords:** 85%
- **Copy generation:** 75%
- **CRM feedback loop:** 90%
- **Reporting:** 80%
- **Overall: ~87% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| n8n (self-hosted VPS) | $20 |
| Adalysis | $149 |
| Optmyzr | $249 |
| Claude API | $50 |
| HubSpot Starter | $50 |
| amoCRM | $30 |
| Looker Studio | Free |
| **Total tooling** | **$548/month** |

### Complexity
- **Setup time:** 3–4 weeks
- **Difficulty:** Medium-High — multiple integrations, but modular
- **Maintenance:** 2–3 hours/week

### Pros
- Best tool for each job — not compromising on any function
- Modular: can swap components as needs evolve
- Covers both Russian (Yandex + Telegram + amoCRM) and global (Google + HubSpot + Slack)
- Clear separation of concerns: orchestration vs. specialist tools
- Most practical for a real B2B company growing into automation

### Cons
- More complex to set up than single-tool solutions
- Multiple vendor relationships to manage
- Cost is moderate ($548/month) — must be justified by ad spend volume
- n8n is the single point of failure for orchestration

### Best Suited For
B2B companies with $15K–$150K/month combined Yandex+Google spend, small but technical marketing team (1 engineer), operating in both Russian and global markets simultaneously.

---

## Summary Comparison Matrix

| Variant | Automation % | Monthly Cost | Setup Time | Best For |
|---------|-------------|--------------|------------|----------|
| 1. Native Autopilot | 70% | $0 | 1–2 weeks | Bootstrapped, <$5K spend |
| 2. n8n Monitor | 75% | $20–40 | 1–2 days | Small teams, basic alerting |
| 3. n8n + AI Copy/Negatives | 85% | $50–70 | 1–2 weeks | $5K–50K, technical marketer |
| 4. Optmyzr Suite | 82% | $565–665 | 3–5 days | Agencies, no-code preference |
| 5. Yandex-First + n8n | 84% | $55–110 | 2–3 weeks | Russian market primary |
| 6. Custom Python Service | 93% | $125–175 | 4–8 weeks | In-house engineering team |
| 7. Make.com No-Code | 82% | $76–86 | 3–5 days | Agencies, Google+HubSpot |
| 8. SA360 Enterprise | 93% | $3,150–5,300 | 6–12 weeks | $200K+/month enterprise |
| 9. Autonomous AI Agent | 93%+ | $2,000–5,000 | 2–4 weeks | $100K+/month, full trust |
| 10. Hybrid Orchestrator | 87% | $548 | 3–4 weeks | $15K–150K, dual market |
