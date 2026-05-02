# PPC/Search Advertising Automation Templates & Workflows
## Comprehensive Research Report — B2B Marketing Analytics Context

**Date:** April 2026  
**Scope:** Fully automated PPC/search advertising management — n8n, Make.com, Zapier, Google Ads Scripts, Yandex.Direct API  
**Platforms covered:** Google Ads, Yandex.Direct  

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Category Index](#category-index)
3. [Workflow Catalog (18 automations)](#workflow-catalog)
   - [n8n Google Ads Workflows](#n8n-google-ads-workflows)
   - [n8n Ad Copy Generation Workflows](#n8n-ad-copy-generation-workflows)
   - [n8n Negative Keyword & Search Term Workflows](#n8n-negative-keyword--search-term-workflows)
   - [n8n Keyword Research Pipelines](#n8n-keyword-research-pipelines)
   - [Google Ads Native Scripts (JavaScript)](#google-ads-native-scripts-javascript)
   - [Make.com Google Ads Scenarios](#makecom-google-ads-scenarios)
   - [Zapier Google Ads Zaps](#zapier-google-ads-zaps)
   - [Yandex.Direct Automations](#yandexdirect-automations)
   - [Dedicated PPC Platforms with Automation](#dedicated-ppc-platforms-with-automation)
4. [Architecture Diagrams](#architecture-diagrams)
5. [Comparison Table](#comparison-table)
6. [Implementation Recommendations](#implementation-recommendations)
7. [Sources](#sources)

---

## Executive Summary

Fully automated PPC/search advertising management is mature across three tiers:

1. **Platform-native automation** — Google Ads Scripts (JavaScript), Google Automated Rules, Smart Bidding
2. **General workflow platforms** — n8n (open source, self-hostable), Make.com (visual), Zapier (no-code)
3. **Dedicated PPC SaaS** — Optmyzr, Adalysis, Adpulse, TrueClicks, Shopstory

For Yandex.Direct, there is no native connector in any major no-code platform. Integration must be built via HTTP/API modules or Python libraries (`tapi-yandex-direct`) or the open-source `yandex-direct-skill` AI agent.

**For a B2B analytics company**, the highest-leverage automations are:
- Multi-account agency reporting pipelines (Google Ads → Google Sheets via Airtable)
- Offline conversion tracking (CRM → Google Ads via Zapier or Make.com)
- AI-powered search term analysis and negative keyword management
- Budget pacing alerts (Google Ads Scripts or n8n + Slack)

---

## Category Index

| # | Automation Name | Platform | Category | Complexity |
|---|----------------|----------|----------|------------|
| 1 | PPC Campaign Intelligence & Optimization | n8n | Bid management + alerting | Medium |
| 2 | Daily Google Ads Performance → Notion + Sheets | n8n | Reporting pipeline | Beginner |
| 3 | Multi-Account Agency Reporting → Google Sheets + Airtable | n8n | Reporting pipeline | Medium-High |
| 4 | AI Marketing Report (Google Ads + Analytics + Meta) | n8n | Cross-channel reporting | Medium |
| 5 | Google Ads MCP AI Agent | n8n | AI-driven campaign management | Advanced |
| 6 | Generate Google Ads Copy with Claude (Sonnet) + Channable | n8n | Ad copy generation | Intermediate |
| 7 | Optimize Google Ads Copy with Channable + Relevance AI | n8n | Ad copy optimization | Intermediate |
| 8 | Search Term Analysis + Negative Keywords via Gemini AI | n8n | Negative keyword management | Medium |
| 9 | Competitor Ad Creative Extraction via SerpAPI | n8n | Competitive intelligence | Beginner |
| 10 | SEO Keyword Tracking via Semrush API → Google Sheets | n8n | Keyword research pipeline | Medium |
| 11 | Google Ads Scripts: 18-Script Full-Stack Suite | Google Ads Scripts | Bid/budget/keywords/monitoring | Varies |
| 12 | Common Negative List Script | Google Ads Scripts | Negative keyword management | Low |
| 13 | MCC Exclusion Scripts Suite | Google Ads Scripts | Negative keyword management | Medium |
| 14 | Budget Projection & Forecasting Script | Google Ads Scripts | Budget management | Low |
| 15 | MCC Budget Pacer Dashboard | Google Ads Scripts | Budget pacing | Low |
| 16 | Make.com: Google Ads Copy Generation (Sheets + ChatGPT) | Make.com | Ad copy generation | Low |
| 17 | Make.com: Offline Conversion Tracking Suite (4 scenarios) | Make.com | Conversion tracking | High |
| 18 | Zapier: Offline Conversion Tracking (HubSpot → Google Ads) | Zapier | Conversion tracking | Intermediate |
| 19 | Yandex.Direct AI Agent Skill | Agent framework (OpenClaw/Claude Code) | Full campaign management | Advanced |
| 20 | tapi-yandex-direct Python Library | Python/custom | API automation | Developer |

---

## Workflow Catalog

---

### n8n Google Ads Workflows

---

#### Workflow 1: PPC Campaign Intelligence & Optimization

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/10174-ppc-campaign-intelligence-and-optimization-with-google-ads-sheets-and-slack/  
**Category:** Bid management, budget alerting, performance monitoring  
**Complexity:** Medium  
**Estimated Setup Time:** 1-2 hours  

**Description:**  
End-to-end daily PPC monitoring system that scores every campaign 0-100 and routes alerts to Slack. Eliminates manual spreadsheet review by running AI-powered campaign analysis on a configurable schedule.

**Step-by-Step:**
1. **Trigger** — Scheduled trigger (configurable: hourly to weekly; default daily)
2. **Google Ads API pull** — Retrieves all active campaigns: clicks, impressions, conversions, costs, conversion rate
3. **Performance scoring** — Each campaign is scored 0-100 and categorized:
   - Excellent (75-100): triggers scaling recommendations
   - Good (55-74): standard log
   - Fair (35-54): flag for review
   - Underperforming (0-34): urgent Slack alert
4. **Google Sheets logging** — All campaigns logged with daily metrics to a master dashboard
5. **Slack notifications** — Two channels: scaling opportunities (high performers) and urgent alerts (underperformers)
6. **Email report** — Personalized summary email with full account analysis

**Connected Tools:**
- Google Ads API
- Google Sheets
- Slack
- (Optional) Gmail / email node

**Architecture:**
```
[Schedule Trigger]
       |
[Google Ads: Get Campaigns]
       |
[Loop over campaigns]
       |
[Scoring Logic (Code Node)]
       |
       +--[Score >= 75]--> [Slack: Scaling alert]
       |
       +--[Score <= 34]--> [Slack: Urgent alert]
       |
[Google Sheets: Append row]
       |
[Email: Daily summary]
```

**Configuration Options:**
- Configurable recipient lists for email alerts
- Adjustable score thresholds
- Support for additional platforms (Facebook Ads, Microsoft Ads) via HTTP nodes
- Can add nodes to automatically pause campaigns exceeding cost thresholds

**Best For:** PPC managers, agencies managing $5K+/month Google Ads spend, marketing teams needing data-driven optimization

---

#### Workflow 2: Daily Google Ads Performance → Notion + Google Sheets

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/7133-daily-google-ads-performance-to-notion-and-google-sheets/  
**Category:** Reporting pipeline  
**Complexity:** Beginner  
**Estimated Setup Time:** 30-45 minutes  

**Description:**  
Scheduled daily automation that pulls click and conversion data from Google Ads API and simultaneously writes to both a Notion database and a Google Sheets spreadsheet. Zero manual data entry required.

**Step-by-Step:**
1. **Trigger** — Daily schedule (configurable time)
2. **Google Ads: Get performance metrics** — Pulls clicks, conversions, cost, impressions per campaign for previous day
3. **Data transformation** — Normalizes field names for dual-destination output
4. **Notion: Create/update database entry** — Writes structured records to Notion
5. **Google Sheets: Append row** — Simultaneously appends same data to spreadsheet

**Connected Tools:**
- Google Ads API
- Notion (database)
- Google Sheets

**Architecture:**
```
[Schedule: Daily 8:00 AM]
         |
[Google Ads: Get Campaign Stats]
         |
[Transform/Format Node]
        / \
       /   \
[Notion]  [Google Sheets]
 Create     Append Row
 Entry
```

**Best For:** Small teams, solo marketers, simple performance tracking without advanced alerting

---

#### Workflow 3: Multi-Account Agency Reporting → Google Sheets + Airtable

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/7387-automated-google-ads-campaign-reporting-to-google-sheets-with-airtable/  
**Category:** Multi-account agency reporting pipeline  
**Complexity:** Medium-High  
**Estimated Setup Time:** 2-3 hours  

**Description:**  
Purpose-built for digital agencies managing multiple client Google Ads accounts. Reads client account IDs from Airtable, loops over each active account, differentiates between e-commerce and lead generation campaign types, retrieves appropriate metrics, and populates a centralized Google Sheets report.

**Step-by-Step:**
1. **Trigger** — Monthly schedule (configurable)
2. **Airtable: Fetch client list** — Gets project names, Google Ads account IDs, campaign types; filters for "Actif" (active) status only
3. **Loop over accounts** — Processes each client account sequentially
4. **Branch: Campaign type check** — Routes to different API calls:
   - E-commerce accounts: pulls conversion value
   - Lead gen accounts: pulls conversion count
5. **Google Ads API call** — Fetches campaign-level metrics per account
6. **Organize by channel** — Groups data by campaign type: Performance Max, Search, Display, Shopping
7. **Google Sheets: Populate report** — Writes monthly metrics to client-specific sheet tabs
8. **Error handling** — Skips failed accounts, continues processing; rate limiting for API quota management

**Connected Tools:**
- Airtable (client database)
- Google Ads API (multi-account)
- Google Sheets (reporting destination)

**Architecture:**
```
[Monthly Schedule Trigger]
          |
[Airtable: Get client accounts]
          |
[Filter: Status = "Actif"]
          |
[Loop: For each client account]
          |
    [Branch: Campaign type?]
       /         \
[E-commerce]  [Lead Gen]
 Conv Value    Conv Count
       \         /
    [Google Ads API call]
          |
    [Group by channel]
          |
    [Google Sheets: Write]
```

**Key Features:**
- Handles unlimited number of client accounts
- Automatic error recovery (skips failed accounts)
- Differentiated reporting for different business types
- Ready for agency use with client management built in

---

#### Workflow 4: AI Marketing Report (Google Ads + Analytics + Meta) via Email/Telegram

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/2783-ai-marketing-report-google-analytics-and-ads-meta-ads-sent-via-emailtelegram/  
**Category:** Cross-channel reporting pipeline  
**Complexity:** Medium  
**Estimated Setup Time:** 1.5-2 hours  

**Description:**  
Aggregates performance data from three advertising platforms (Google Ads, Google Analytics, Meta Ads), processes through AI for narrative summary, and distributes via both email and Telegram. Suitable for executive reporting or client-facing weekly summaries.

**Step-by-Step:**
1. **Trigger** — Scheduled (weekly or daily)
2. **Parallel data collection:**
   - Google Analytics: traffic, bounce rate, session data
   - Google Ads: campaign clicks, conversions, spend
   - Meta Ads: Facebook/Instagram campaign metrics
3. **Data normalization** — Standardizes metrics across platforms
4. **AI processing** — Generates narrative analysis with KPI highlights and recommendations
5. **Report compilation** — Merges all platform data into unified HTML/Markdown report
6. **Dual delivery:**
   - Email: formal report with tables
   - Telegram: condensed notification with key numbers

**Connected Tools:**
- Google Analytics API
- Google Ads API
- Meta Ads API (Facebook Marketing API)
- Gmail / SMTP email node
- Telegram Bot API

**Architecture:**
```
[Schedule Trigger]
       |
  [Parallel fetch]
  /      |      \
[GA4] [GAds] [Meta]
  \      |      /
  [Normalize & merge]
          |
  [AI Analysis Node]
          |
  [Format report]
        / \
   [Email] [Telegram]
```

---

#### Workflow 5: Google Ads AI Agent via MCP Server

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/5262-let-ai-agents-get-campaigns-with-google-ads-tool-mcp-server/  
**Category:** AI-driven campaign management  
**Complexity:** Advanced  
**Estimated Setup Time:** 2-4 hours  

**Description:**  
Implements a Model Context Protocol (MCP) server that exposes Google Ads as a tool to AI agents. Enables natural language campaign queries and management through agentic workflows. Pre-configured tool nodes cover every Google Ads operation.

**Step-by-Step:**
1. **MCP Server setup** — n8n runs as MCP server exposing Google Ads tools
2. **AI Agent receives request** — Natural language input (e.g., "Show me underperforming campaigns this week")
3. **Tool selection** — Agent selects appropriate Google Ads tool node
4. **Google Ads API call** — Executes targeted query (campaigns, ad groups, keywords, reports)
5. **Response processing** — Agent interprets results, may chain additional tool calls
6. **Output** — Structured response or triggers downstream n8n workflow actions

**Connected Tools:**
- Google Ads API (via MCP wrapper)
- Any LLM (OpenAI, Claude, Gemini via n8n AI Agent node)
- n8n as MCP host

**Architecture:**
```
[AI Agent / Chat Interface]
          |
    [MCP Server (n8n)]
          |
  [Google Ads Tool Nodes]
  /    |    |    |    \
[Get] [Create] [Update] [Report] [Pause]
Campaigns  Ad Groups  Keywords   Stats  Campaign
          |
    [Google Ads API]
```

**Setup Requirements:**
- Google Ads Developer Token (apply via Google)
- OAuth credentials (client ID + secret)
- n8n instance with MCP server mode enabled
- LLM API key

---

### n8n Ad Copy Generation Workflows

---

#### Workflow 6: Generate Google Ads Copy Automatically with Claude (Sonnet) + Channable + Relevance AI

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/10057-generate-google-ad-copy-automatically-with-claude-35-channable-and-relevance-ai/  
**Category:** Ad copy generation — 100% automated pipeline  
**Complexity:** Intermediate  
**Estimated Setup Time:** 30-45 minutes  

**Description:**  
Fully automated ad creation pipeline. Pulls product catalog data from Channable, uses Relevance AI for semantic matching to templates, and Claude generates compliant ad copy. Includes built-in Google Ads character limit compliance checks. Runs daily, outputs to Google Sheets for team review with Slack alerts. *(n8n template originally named "Claude 3.5"; use current model: `claude-sonnet-4-6` or `claude-haiku-4-5`.)*

**Step-by-Step:**
1. **Trigger** — Daily schedule
2. **Channable: Fetch product feed** — Gets current product data (names, descriptions, prices, categories)
3. **Relevance AI: Semantic matching** — Finds best-fit ad templates based on product context
4. **Claude: Generate copy** — Creates headlines (30 chars), descriptions (90 chars) for each product
5. **Compliance check** — Validates character limits, prohibited terms, ad policies
6. **Google Sheets: Output for review** — Saves all generated copy with approval column
7. **Slack: Alert** — Notifies team that new copy batch is ready for review

**Connected Tools:**
- Channable (product feed management)
- Relevance AI (vector database, semantic matching)
- Anthropic Claude (copy generation — model: `claude-sonnet-4-6` or `claude-haiku-4-5`)
- Google Sheets (output/review)
- Slack (notifications)

**Architecture:**
```
[Daily Trigger]
      |
[Channable: Get Product Feed]
      |
[Relevance AI: Template Match]
      |
[Claude (Sonnet/Haiku): Generate Copy]
      |
[Compliance Validator]
      |
[Google Sheets: Save Draft]
      |
[Slack: Notify Team]
```

**Key Advantage:** 100% automated pipeline with human review gate before publishing

---

#### Workflow 7: Automate Google Ads Copy Optimization with Channable + Relevance AI

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/10058-automate-google-ads-copy-optimization-with-channable-feed-and-relevance-ai/  
**Category:** Ad copy optimization (iterative, self-improving)  
**Complexity:** Intermediate  
**Estimated Setup Time:** 30-45 minutes  

**Description:**  
Extends Workflow 6 with a feedback loop: each monthly run fetches existing ad performance, feeds results back into Relevance AI knowledge base, and generates improved copy variants informed by historical performance data.

**Step-by-Step:**
1. **Trigger** — Monthly (first of month)
2. **Channable: Get product feed** — Current catalog
3. **Google Ads: Get ad performance** — CTR, conversion rate, cost per conversion for existing ads
4. **Relevance AI: Update knowledge base** — Stores performance data as context for next generation
5. **Relevance AI: Generate improved copy** — Uses performance history to guide new variants
6. **Filter & rank** — Scores and selects best copy alternatives
7. **Output** — Formatted results ready for Google Ads upload

**Connected Tools:**
- Channable
- Relevance AI (with persistent knowledge base)
- Google Ads API
- n8n Code Node (ranking logic)

**Architecture:**
```
[Monthly Trigger: 1st of month]
         |
[Channable: Product Feed]
         |
[Google Ads: Historical Performance]
         |
[Relevance AI: Update KB + Generate]
         |
[Rank & Filter Node]
         |
[Google Ads: Upload / Sheets: Review]
```

---

### n8n Negative Keyword & Search Term Workflows

---

#### Workflow 8: Google Ads Search Term Analysis via Gemini AI → Slack Approval

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/10718-automate-google-ads-search-term-analysis-with-gemini-ai-and-send-to-slack/  
**Category:** Negative keyword management with human-in-the-loop approval  
**Complexity:** Medium  
**Estimated Setup Time:** 1-1.5 hours  

**Description:**  
Automates the search query mining process. Uses Google Ads API to pull search term reports, Gemini AI to classify terms as wasteful or valuable, and sends a Slack message with interactive approve/reject buttons. Approved terms are automatically added as negatives.

**Step-by-Step:**
1. **Trigger** — Scheduled (weekly recommended)
2. **Google Ads Direct API call** — Pulls search term report for specified campaigns (requires Manager ID, Client ID, Developer Token)
3. **Brand term filtering** — Removes brand terms from analysis to protect branded traffic
4. **Gemini AI: Classify terms** — Evaluates each search term: wasteful vs. valuable vs. borderline
5. **Format Slack message** — Organizes wasteful terms as interactive button list
6. **Slack: Send interactive message** — Each term has "Add as Negative" button
7. **Slack webhook: Handle approval** — Receives button clicks, triggers negative keyword addition
8. **Google Ads API: Add negative** — Appends approved terms to campaign negative keyword list

**Connected Tools:**
- Google Ads API (direct HTTP call with Developer Token)
- Google Gemini AI (via n8n AI node)
- Slack (interactive messages + webhooks)

**Architecture:**
```
[Weekly Schedule]
      |
[Google Ads: Search Term Report]
      |
[Brand Term Filter]
      |
[Gemini AI: Classify Terms]
      |
[Format Interactive Message]
      |
[Slack: Post with Buttons]
      |
[Slack Webhook: Receive Click]
      |
[Google Ads: Add Negative Keyword]
```

**Configuration:**
- Set campaign ID and brand terms list
- Configure Google Ads Developer Token in HTTP node
- Connect Slack workspace with bot permissions

---

#### Workflow 9: Competitor Ad Creative Extraction via SerpAPI → CSV

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/4616-extract-google-ads-creatives-by-domain-with-serpapi-and-export-to-csv/  
**Category:** Competitive intelligence, ad copy research  
**Complexity:** Beginner-Intermediate  
**Estimated Setup Time:** 20-30 minutes  

**Description:**  
Monitors competitor Google Ads by scraping visible ads for specified domains using SerpAPI, then exports ad copy, headlines, descriptions, and display URLs to CSV. Use for competitive analysis and keyword gap discovery.

**Step-by-Step:**
1. **Input** — Provide list of competitor domains
2. **SerpAPI query** — For each domain, queries Google Ads creatives visible in SERP
3. **Data extraction** — Pulls: headline, description, display URL, final URL, ad extensions
4. **Organization** — Groups creatives by domain
5. **CSV export** — Generates downloadable CSV with all creative details

**Connected Tools:**
- SerpAPI (Google SERP data provider)
- n8n CSV node

**Architecture:**
```
[Input: Domain List]
       |
[Loop: Each Domain]
       |
[SerpAPI: Get Ad Creatives]
       |
[Parse & Normalize]
       |
[CSV Aggregator]
       |
[CSV Export File]
```

---

### n8n Keyword Research Pipelines

---

#### Workflow 10: Automated SEO/PPC Keyword Tracking via Semrush API → Google Sheets

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/7635-automated-seo-keyword-tracking-and-research-via-semrush-api-in-google-sheets/  
**Category:** Keyword research, competitive intelligence, PPC keyword pipeline  
**Complexity:** Medium  
**Estimated Setup Time:** 15-30 minutes  

**Description:**  
Automated keyword research and tracking pipeline. Pulls keyword volume, CPC data, competition scores, and ranking positions from Semrush API for a configured keyword list. Results auto-populate Google Sheets for PPC bid planning, keyword expansion, and competitive benchmarking.

**Step-by-Step:**
1. **Trigger** — Scheduled (weekly or on-demand via webhook)
2. **Input: Keyword list** — Read from Google Sheets column or static list in workflow
3. **Semrush API call** — POST request with keywords, country, database parameters
4. **Response parsing** — Extracts: search volume, CPC estimate, competition level, trend data
5. **Google Sheets: Append** — Writes each keyword row with timestamp

**Connected Tools:**
- Semrush API
- Google Sheets

**PPC Applications:**
- Identify high-volume/low-competition keywords for bidding
- Monitor competitor keyword strategies
- Track CPC trends for budget planning
- Feed keyword lists back into Google Ads campaigns

**Architecture:**
```
[Schedule / Webhook Trigger]
          |
[Google Sheets: Read keyword list]
          |
[Semrush API: POST request]
          |
[Parse response]
          |
[Google Sheets: Append results]
```

---

### Google Ads Native Scripts (JavaScript)

These scripts run inside Google Ads' built-in Script editor — no external platform needed. Scheduled by Google's infrastructure.

---

#### Workflow 11: Full-Stack Google Ads Scripts Suite (18 scripts)

**Platform:** Google Ads Scripts (JavaScript)  
**Source URL:** https://github.com/web-lifter/google-ads-scripts  
**Mirror:** https://github.com/johnoconnor0/google-ads-scripts  
**Category:** Complete automation suite — bidding, monitoring, keywords, campaigns  
**Complexity:** Varies (Low to High per script)  
**Estimated Setup Time:** 15-30 min per script  

**Description:**  
Open-source collection of 18 production-ready Google Ads Scripts organized into five categories. Each script is copy-paste deployable via Google Ads > Tools > Scripts.

**Script Inventory:**

*Bidding Scripts (4):*
- `hourly-bid-adjuster.js` — Adjusts bids by ad schedule based on hourly performance patterns
- `location-bid-optimizer.js` — Modifies location bid adjustments using historical CTR data
- `weather-bid-updater.js` — Applies budget/label changes triggered by weather conditions
- `proximity-bid-modifier.js` — Sets bid modifiers for distance-based targeting

*Monitoring Scripts (7):*
- `404-ad-detector.js` — Detects and pauses ads linking to broken URLs
- `broken-link-checker.js` — HTTP response code validation across all ad destinations
- `low-conversion-alert.js` — Emails alert when conversion rates drop below threshold
- `quality-score-tracker.js` — Tracks QS distribution with alert triggers
- `anomaly-detector.js` — Compares daily metrics vs 7-day and 30-day averages; alerts on deviation
- `performance-export.js` — Exports campaign data to Google Sheets
- `multi-level-reporter.js` — Generates campaign/ad group/keyword level performance reports

*Keyword Management Scripts (3):*
- `underperforming-keyword-pauser.js` — Pauses keywords exceeding cost-per-conversion threshold
- `negative-keyword-manager.js` — Adds negatives for zero-conversion costly search terms
- `search-term-analyzer.js` — Identifies expansion keywords and negative suggestions from search queries

*Campaign Management Scripts (3):*
- `monthly-spend-cap.js` — Enforces monthly spend limits with automatic campaign pausing
- `ad-schedule-creator.js` — Creates ad schedules for campaigns lacking them
- `inventory-ad-enabler.js` — Enables/pauses ad groups based on inventory feed status

*Testing Scripts (1):*
- `ab-ad-tester.js` — Manages A/B ad rotation with daily logging

**General Architecture (per script):**
```
[Google Ads Script Scheduler]
        |
[GAQL Query: Fetch data]
        |
[Threshold / Condition Check]
        |
   [Condition met?]
    /          \
[Take Action] [Skip / Log]
(Pause/Adjust/
 Add Negative)
        |
[Google Sheets: Log action]
        |
[Email: Summary notification]
```

---

#### Workflow 12: Common Negative List Script (Google Official)

**Platform:** Google Ads Scripts  
**Source URL:** https://developers.google.com/google-ads/scripts/docs/solutions/common-negative-list  
**Category:** Negative keyword management — spreadsheet-driven  
**Complexity:** Low  
**Estimated Setup Time:** 20 minutes  

**Description:**  
Official Google solution. Reads a maintained Google Spreadsheet containing negative keywords and placements, creates shared negative lists in Google Ads, and applies them to all enabled/paused campaigns. Supports label-based campaign filtering for selective application.

**Step-by-Step:**
1. **Configure spreadsheet** — Add negative keywords (with match type: broad/phrase/exact) and placement exclusions
2. **Set spreadsheet URL in script** — One-time configuration
3. **Script run** — Reads sheet, creates/updates shared negative keyword list named "[Script-Created] Exclusion List"
4. **Apply to campaigns** — Attaches list to all campaigns (or label-filtered subset)
5. **Sync on schedule** — Daily/hourly schedule keeps list current
6. **Email report** — Optional completion notification

**Architecture:**
```
[Google Ads Script Scheduler]
          |
[Read: Google Spreadsheet]
(Keywords + Placements columns)
          |
[Create/Update: Shared Negative List]
          |
[Filter campaigns by label (optional)]
          |
[Attach list to each campaign]
          |
[Email: Completion report]
```

---

#### Workflow 13: MCC Exclusion Scripts Suite (Google Marketing Solutions)

**Platform:** Google Ads Scripts (MCC level)  
**Source URL:** https://github.com/google-marketing-solutions/google-ads-exclusion-scripts  
**Category:** Multi-account negative keyword/topic/placement management  
**Complexity:** Medium  
**Estimated Setup Time:** 45-60 minutes (MCC setup)  

**Description:**  
Official Google Marketing Solutions repository. Four scripts for applying exclusions across all sub-accounts under an MCC, covering keywords, topics, and placements for Search, Display, Video, and Shopping campaigns.

**Scripts:**
1. `account-list.js` — Creates Google Sheet listing all MCC sub-accounts (prerequisite)
2. `keywords-exclusion.js` — Creates "[Script-Created] Exclusion List" across all sub-accounts, applied to all Search/Display/Video/Shopping campaigns
3. `topics-exclusion.js` — Applies topic exclusions (by ID) to all Display and Video campaigns
4. `placements-exclusion.js` — Applies placement exclusions from MCC-level list to all Display/Video campaigns

**Architecture:**
```
[MCC Script Scheduler]
         |
[Account List Script → Google Sheet]
         |
[Loop: Each sub-account]
    |         |         |
[Keywords] [Topics] [Placements]
Exclusion  Exclusion  Exclusion
         |
[Apply to all campaigns]
```

---

#### Workflow 14: Google Ads Budget Projection & Forecasting Script

**Platform:** Google Ads Scripts  
**Source URL:** https://github.com/itallstartedwithaidea/google_ads_budget_projection_script  
**Category:** Budget management, spend forecasting  
**Complexity:** Low  
**Estimated Setup Time:** 15-20 minutes  

**Description:**  
Month-end budget forecasting script. Extrapolates current month-to-date performance to predict full-month outcomes for spend, clicks, impressions, conversions, and CTR. Generates percentage-based budget increase recommendations (+5%, +10%) with projected conversion impact. Delivers HTML email report to configured recipients.

**Step-by-Step:**
1. **Automatic date calculation** — Determines current date, days elapsed, days remaining in month
2. **Fetch month-to-date stats** — Clicks, spend, impressions, conversions, CTR
3. **Extrapolate to month-end** — Projects full-month outcomes based on current pace
4. **Budget optimization modeling** — Calculates impact of +5% and +10% budget increases on projected conversions
5. **HTML email report generation** — Current metrics vs. projected with recommendations
6. **Email delivery** — Sends to configured recipient list

**Architecture:**
```
[Script Run: Anytime]
        |
[Calculate: Days in month / days elapsed]
        |
[Google Ads API: Month-to-date stats]
        |
[Extrapolate: Project month-end]
        |
[Model: Budget increase scenarios]
        |
[Format: HTML report]
        |
[MailApp: Send email]
```

---

#### Workflow 15: Google Ads MCC Budget Pacer Dashboard

**Platform:** Google Ads Scripts + Google Sheets  
**Source URL:** https://github.com/samlalonde/google-ads-account-budget-pacer-mcc  
**Category:** Budget pacing, multi-account monitoring  
**Complexity:** Low  
**Estimated Setup Time:** 30-45 minutes  

**Description:**  
Agency-focused MCC script that generates individual Google Sheets dashboard tabs per client account showing budget pacing vs. monthly target. Color-coded metrics (red/yellow/green), progress bars, daily spend tables, forecast vs. actual line graphs, and recommended new daily budgets.

**Step-by-Step:**
1. **Setup** — Install in MCC Bulk Actions section; configure monthly budgets in template sheet
2. **Script run** — Queries actual spend per account
3. **Pacing calculation** — Compares daily spend rate vs. required rate to hit monthly target
4. **Dashboard generation** — Creates/updates individual Google Sheets tabs per account
5. **Color coding** — Red = over/underpacing critically, Yellow = warning, Green = on track
6. **Daily budget recommendation** — Calculates required daily budget to finish month on target
7. **Schedule** — Run daily for continuous pacing visibility

**Architecture:**
```
[MCC Script: Daily run]
          |
[Loop: Each sub-account]
          |
[Query: Month-to-date spend]
          |
[Calculate: Pacing % vs target]
          |
[Generate: Individual Sheets tab]
    - Progress bar
    - Color indicators
    - Daily spend table
    - Recommended daily budget
```

---

### Make.com Google Ads Scenarios

---

#### Workflow 16: Google Ads Copy Generation (Sheets + ChatGPT)

**Platform:** Make.com  
**Source URL:** https://www.make.com/en/templates/12070-create-google-ads-copy-with-google-sheets-and-chatgpt  
**Category:** Ad copy generation  
**Complexity:** Low  
**Estimated Setup Time:** 20-30 minutes  

**Description:**  
Simplest AI-powered ad copy pipeline. When a new row is added to a Google Sheet (with product info, target audience, keywords), Make automatically sends the data to ChatGPT and writes generated ad headlines and descriptions back to the sheet.

**Step-by-Step:**
1. **Trigger** — New row added to Google Sheets (product/campaign info)
2. **Google Sheets: Read row** — Gets product name, description, target keywords, audience
3. **OpenAI: Generate ad copy** — Sends structured prompt, receives headlines + descriptions
4. **Google Sheets: Write back** — Appends generated copy to same or output sheet

**Connected Tools:**
- Google Sheets
- OpenAI (ChatGPT / GPT-4o)
- Make.com (orchestration)

**Architecture:**
```
[Google Sheets: New Row Trigger]
         |
[Parse product data]
         |
[OpenAI: Generate copy prompt]
         |
[OpenAI: API response]
         |
[Google Sheets: Write ad copy]
```

**Setup Requirements:**
- Make.com account (free tier sufficient for testing)
- Google Sheets with product data columns
- OpenAI API key

---

#### Workflow 17: Make.com Offline Conversion Tracking Suite (4 Scenarios)

**Platform:** Make.com  
**Source URL:** https://www.excelinppc.com/make-com-case-study-offline-conversion-uploads-for-real/  
**Category:** Conversion tracking pipeline — enterprise-grade  
**Complexity:** High  
**Estimated Setup Time:** 4-8 hours (full suite)  

**Description:**  
Production-proven four-scenario system for uploading offline conversions to Google Ads from multiple lead sources. Handles web lead forms, phone calls, CRM status changes. Full attribution from ad click to closed deal.

**Scenario 1: Google Ads Lead Form Extensions**
- **Trigger:** Webhook from Google Ads lead form submission
- **Steps:**
  1. Receive GCLID from form webhook
  2. Upload conversion value to Google Ads immediately
  3. Create contact record in Zoho CRM
  4. Generate follow-up task in Asana

**Scenario 2: CallRail Phone Tracking**
- **Trigger:** New call event in CallRail
- **Steps:**
  1. CallRail provides GCLID automatically
  2. Immediately upload CALL conversion with value to Google Ads

**Scenario 3: Twilio Phone Extension Tracking**
- **Trigger:** Incoming call to pool of 50+ Twilio numbers
- **Steps:**
  1. Filter for number designated as Google Ads extension
  2. Upload CALL conversion to Google Ads with: customer phone, call time, conversion time, value, currency

**Scenario 4: CRM Status Change → Offline Conversion**
- **Trigger:** Zoho CRM webhook on lead status change
- **Steps:**
  1. Retrieve full lead details from Zoho
  2. Determine source type (GCLID = click, or phone extension = call)
  3. Upload appropriate conversion type with stage-specific value to Google Ads

**Connected Tools (full suite):**
- Google Ads Conversions API
- Zoho CRM
- CallRail
- Twilio
- Asana

**Architecture (full suite):**
```
Lead Sources:
[Web Form] [CallRail] [Twilio Pool] [CRM Status]
     \          |          |              /
      \         |          |            /
       [Make.com Webhook Receivers]
              |
    [Determine GCLID source]
              |
    [Google Ads: Upload Conversion]
    (type: click or call, with value)
              |
    [CRM: Create/Update Lead]
              |
    [Asana: Create task]
```

---

### Zapier Google Ads Zaps

---

#### Workflow 18: Zapier Offline Conversion Tracking (HubSpot → Google Ads)

**Platform:** Zapier  
**Source URL:** https://zapier.com/blog/track-offline-conversions-google-ads-zapier/  
**Official Google Docs:** https://support.google.com/google-ads/answer/9837650  
**Category:** Offline conversion tracking pipeline  
**Complexity:** Intermediate  
**Estimated Setup Time:** 1.5-2 hours  

**Description:**  
Connects HubSpot CRM to Google Ads for automatic offline conversion uploads. When a lead reaches "Marketing Qualified Lead" lifecycle stage in HubSpot, Zapier extracts the stored GCLID, waits 24 hours for attribution accuracy, then uploads the conversion event to Google Ads.

**Step-by-Step:**

**Step 1 — Trigger: HubSpot Contact Property Change**
- App: HubSpot
- Event: "New Contact Property Change"
- Property monitored: Lifecycle Stage
- Additional fields retrieved: `google_ad_click_id` (GCLID), `first_conversion_date`

**Step 2 — Filter: Qualify the conversion**
- App: Filter by Zapier
- Condition 1: Lifecycle Stage = "Marketing Qualified Lead"
- Condition 2: Google Click ID field must exist (confirms Google Ads traffic)
- Records failing filter are dropped

**Step 3 — Delay: Attribution window**
- App: Delay by Zapier
- Duration: 24 hours
- Rationale: Accounts for conversions occurring within 24h of click (standard attribution window)

**Step 4 — Action: Upload to Google Ads**
- App: Google Ads
- Event: "Send Offline Conversion"
- Fields mapped:
  - Google Ads account
  - User identifier source: "Google Click ID (GCLID)"
  - GCLID value: from HubSpot field
  - Conversion action name: pre-configured in Google Ads (e.g., "Quality Signup")
  - Conversion timestamp: from HubSpot first conversion date
  - Optional: conversion value + currency

**Connected Tools:**
- HubSpot CRM
- Filter by Zapier (built-in)
- Delay by Zapier (built-in)
- Google Ads

**Architecture:**
```
[HubSpot: Lifecycle Stage Changed]
            |
[Filter: MQL + GCLID exists]
            |
[Delay: 24 hours]
            |
[Google Ads: Send Offline Conversion]
(GCLID + conversion action + timestamp)
```

**Requirements:**
- Zapier paid plan (multi-step Zaps require paid)
- HubSpot field for GCLID storage (set up via landing page hidden field)
- Google Ads conversion action pre-created with "Import from clicks" type

**Additional Zapier PPC Automations (no-template, configurable):**
- **Budget alert → Slack/Teams/Discord:** Trigger on Google Ads campaign metric threshold → post notification
- **New lead → CRM + Slack notification:** New Google Ads Lead Form submission → HubSpot contact + Slack message
- **Keyword management:** New row in Google Sheets → add keyword to ad group in Google Ads

---

### Yandex.Direct Automations

**Note:** No native Yandex.Direct connector exists in n8n, Make.com, or Zapier. All integrations require either:
1. HTTP/API module with manual Yandex Direct API v5 calls (HTTPS POST, OAuth token in header)
2. Python library: `tapi-yandex-direct`
3. AI agent skill: `yandex-direct-skill`

---

#### Workflow 19: Yandex.Direct AI Agent Skill (Full Campaign Management)

**Platform:** OpenClaw / Claude Code agent framework  
**Source URL:** https://github.com/Silverov/yandex-direct-skill  
**Category:** Full Yandex.Direct campaign management via AI agent  
**Complexity:** Advanced  
**Estimated Setup Time:** 1-2 hours (API registration + credential setup)  

**Description:**  
First open-source AI agent skill for Yandex.Direct (API v5). Exposes 8 natural-language commands covering the full campaign management lifecycle: audit, create, optimize, report, budget analysis, and negative keyword management. Includes 55-point weighted account audit system with Russian market benchmarks.

**Supported Commands:**

| Command | What it automates |
|---------|-------------------|
| `/direct audit` | 55-check weighted account evaluation, 0-100 score, letter grade A-F |
| `/direct campaigns` | Lists all campaigns with status and KPIs |
| `/direct create` | Creates full campaign: ad groups + keywords + ads |
| `/direct keywords` | Manages keyword bids, pausing, addition/removal |
| `/direct report` | CTR, CPC, conversions, spend analytics |
| `/direct optimize` | Identifies underperforming keywords, bid adjustment recommendations |
| `/direct budget` | Spending pattern analysis, budget forecasting |
| `/direct negative` | Negative keyword management |

**Audit System — 55 Checks (6 categories):**
- Conversions & Tracking (25%) — goal setup, attribution chains
- Budget Waste Prevention (20%) — negative keywords, search query analysis
- Account Organization (15%) — campaign structure, geo-segmentation
- Keywords & Quality (15%) — match types, quality scoring
- Ads & Extensions (15%) — moderation compliance, sitelinks, callouts, imagery
- Settings & Targeting (10%) — geo, bidding strategies

**Architecture:**
```
[Agent Framework (OpenClaw/Claude Code)]
              |
       [yandex-direct-skill]
        /    |    |    \
  [yd-api.sh] [yd-report.sh] [yd-audit.sh]
        \    |    |    /
   [Yandex Direct API v5]
   (OAuth, HTTPS POST, JSON)
              |
   [Russian Market Benchmarks]
   CTR: 5-8% search / 0.3-0.8% display
   CPC: 30-150₽ search / 5-30₽ display
```

**Implementation Steps:**
1. Register app at direct.yandex.ru, obtain OAuth token
2. Save JSON credentials locally
3. Copy skill folder to agent framework's `.claude/skills/` directory
4. Issue `/direct audit` to start

**Russian Market Benchmarks Built-in:**
- Search CTR: 5-8%
- Search CPC: 30-150₽
- Display CTR: 0.3-0.8%
- Display CPC: 5-30₽
- Conversion rates: 2-5% (search), 0.5-2% (display)

---

#### Workflow 20: tapi-yandex-direct Python Library (Developer Automation)

**Platform:** Python (any workflow: Airflow, cron, n8n Code Node, custom scripts)  
**Source URL:** https://github.com/pavelmaksimov/tapi-yandex-direct  
**PyPI:** https://pypi.org/project/tapi-yandex-direct/  
**Category:** Full Yandex.Direct API automation, developer-level  
**Complexity:** Developer  
**Estimated Setup Time:** 30-60 minutes (dev environment)  

**Description:**  
Production Python client for Yandex.Direct API v5. Exposes 28+ resource endpoints covering every object in the advertising hierarchy. Supports batch operations, automatic retry, paginated responses, and flexible report output formats.

**Capabilities:**

| Area | Methods |
|------|---------|
| Campaign management | CRUD campaigns, set bidding strategies |
| Ad groups | CRUD ad groups |
| Ads | Create, update, moderate |
| Keywords | Add, pause, set bids |
| Bids | Get, set, adjust modifiers |
| Bid modifiers | Device, geo, demographics |
| Reports | Offline reports + live stats |
| Feeds | Product feeds for dynamic ads |
| Audiences | Retargeting list management |
| Sitelinks | Ad extension management |

**Code Pattern:**
```python
from tapi_yandex_direct import YandexDirect

client = YandexDirect(
    access_token="YOUR_OAUTH_TOKEN",
    login="your-login",
    sandbox=False  # Set True for testing
)

# Get all active campaigns
campaigns = client.campaigns().get(
    data={"SelectionCriteria": {"States": ["ON"]},
          "FieldNames": ["Id", "Name", "Status", "DailyBudget"]}
).data

# Set keyword bids
client.bids().set(data={"Bids": [{"KeywordId": 123, "Bid": 150}]})

# Generate performance report
report = client.reports().post(data={
    "params": {
        "ReportName": "Weekly CPC Report",
        "ReportType": "CAMPAIGN_PERFORMANCE_REPORT",
        "DateRangeType": "LAST_7_DAYS",
        "FieldNames": ["Date", "CampaignName", "Clicks", "Cost", "Conversions"]
    }
}).to_dicts()
```

**Report Output Formats:**
- `.to_lines()` — raw TSV rows
- `.to_values()` — list of arrays
- `.to_dicts()` — list of key-value dicts
- `.to_columns()` — columnar format

**Architecture for Automated Pipeline:**
```
[Scheduler: cron / Airflow / n8n Code Node]
               |
[OAuth: Yandex token refresh]
               |
[tapi-yandex-direct client]
          /    |    \
   [Fetch] [Modify] [Report]
  Campaigns  Bids   Generate
          |    |    |
          |    |    [Export: CSV/Sheets/DB]
          |    |
   [Analysis & decision logic]
          |
   [Write back: updated bids/statuses]
```

---

### Dedicated PPC Platforms with Automation

These platforms are purpose-built for PPC automation and integrate with Google Ads and sometimes Yandex.Direct natively, without requiring workflow platform configuration.

| Platform | Key Automation | Yandex.Direct | n8n/Make/Zapier | Best For |
|----------|---------------|----------------|-----------------|----------|
| **Optmyzr** | Rule engine, bid management, budget pacing | No | Yes (webhooks, Zapier, Make, n8n) | Agencies, $10K+/month |
| **Adalysis** | Automated audits, ad testing workflows | No | No | Google Ads only accounts |
| **Adpulse** | Visual workflow builder, conditional rules | No | Slack, Teams, Zapier | Mid-market teams |
| **TrueClicks** | Budget pacing alerts, tracking audits | No | No | Account health monitoring |
| **Shopstory** | Real-time budget autopilot, ROAS-based pausing | No | No | E-commerce |
| **Skai** | Cross-channel ML bidding, enterprise workflows | No | No | Enterprise, $100K+/month |

---

## Architecture Diagrams

### Standard n8n PPC Reporting Pipeline

```
┌─────────────────────────────────────────────────────────────┐
│                    n8n Orchestration Layer                    │
├─────────────┬───────────────┬────────────────┬──────────────┤
│  Schedule   │   Webhook     │   Manual       │   Event      │
│  Trigger    │   Trigger     │   Trigger      │   Trigger    │
└──────┬──────┴───────┬───────┴────────┬───────┴──────┬───────┘
       │              │                │              │
       └──────────────┴────────┬───────┴──────────────┘
                               │
              ┌────────────────▼────────────────┐
              │        Data Collection          │
              │  Google Ads API ─── GA4 API    │
              │  Meta Ads API ─── Semrush API  │
              └────────────────┬────────────────┘
                               │
              ┌────────────────▼────────────────┐
              │      Processing & Analysis      │
              │  Code Node / AI Node            │
              │  (scoring, classification,      │
              │   forecasting, copy generation) │
              └────────────────┬────────────────┘
                               │
         ┌─────────────────────┼─────────────────────┐
         │                     │                     │
┌────────▼────────┐  ┌─────────▼─────────┐  ┌───────▼────────┐
│  Storage Layer  │  │   Alert Layer     │  │  Action Layer  │
│ Google Sheets   │  │  Slack channel    │  │  Google Ads    │
│ Airtable        │  │  Email / Gmail    │  │  (add negative │
│ Notion          │  │  Telegram         │  │   pause camp.) │
└─────────────────┘  └───────────────────┘  └────────────────┘
```

### Make.com Offline Conversion Tracking Architecture

```
                    ┌──────────────┐
                    │  Ad Click    │
                    │  GCLID saved │
                    └──────┬───────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
┌───────▼──────┐  ┌────────▼──────┐  ┌───────▼──────┐
│  Web Form    │  │   CallRail    │  │  Twilio Pool │
│  Lead Ext.   │  │   Phone       │  │  50+ Numbers │
│  (Scenario 1)│  │   (Scenario 2)│  │  (Scenario 3)│
└───────┬──────┘  └────────┬──────┘  └───────┬──────┘
        └──────────────────┼──────────────────┘
                           │
                  ┌────────▼─────────┐
                  │  Make.com Webhook │
                  │  Receiver        │
                  └────────┬─────────┘
                           │
                  ┌────────▼─────────┐
                  │  Google Ads      │
                  │  Conversions API │
                  │  Upload GCLID +  │
                  │  Conversion Value│
                  └────────┬─────────┘
                           │
              ┌────────────┼────────────┐
              │            │            │
       ┌──────▼──┐  ┌──────▼──┐  ┌─────▼────┐
       │  Zoho   │  │  Asana  │  │ CRM Stage│
       │  CRM    │  │  Tasks  │  │ (Scen. 4)│
       └─────────┘  └─────────┘  └──────────┘
```

### Google Ads Scripts Execution Model

```
┌────────────────────────────────────────────────────────┐
│              Google Ads Platform                        │
│                                                        │
│   ┌───────────────────────────────────────────────┐   │
│   │             Script Scheduler                   │   │
│   │  (Hourly / Daily / Weekly / Preview mode)     │   │
│   └──────────────────────┬────────────────────────┘   │
│                          │                             │
│   ┌──────────────────────▼────────────────────────┐   │
│   │           JavaScript Script Engine             │   │
│   │  ┌─────────────────────────────────────────┐  │   │
│   │  │  GAQL Query Engine                      │  │   │
│   │  │  (Google Ads Query Language)            │  │   │
│   │  └─────────────────────────────────────────┘  │   │
│   └──────────────────────┬────────────────────────┘   │
│                          │                             │
│   ┌──────────────────────▼────────────────────────┐   │
│   │        Google Ads Account Data                 │   │
│   │  Campaigns / Ad Groups / Keywords / Ads        │   │
│   └──────────────────────┬────────────────────────┘   │
│                          │                             │
└──────────────────────────┼─────────────────────────────┘
                           │ External outputs
              ┌────────────┼────────────┐
              │            │            │
       ┌──────▼──┐  ┌──────▼──┐  ┌─────▼──────┐
       │ Google  │  │ Gmail   │  │  Account   │
       │ Sheets  │  │ Email   │  │  Changes   │
       │ Logging │  │ Alerts  │  │ (bid/pause)│
       └─────────┘  └─────────┘  └────────────┘
```

### Yandex.Direct Automation Stack

```
┌──────────────────────────────────────────────────────────┐
│                  Automation Layer                         │
│                                                          │
│  ┌─────────────────┐     ┌─────────────────────────────┐│
│  │  AI Agent Skill │     │  Python / tapi-yandex-direct ││
│  │  (yandex-direct │     │  (Airflow / cron / custom)   ││
│  │   -skill)       │     │                              ││
│  └────────┬────────┘     └──────────────┬──────────────┘│
│           │                             │                │
└───────────┼─────────────────────────────┼────────────────┘
            │                             │
            └──────────────┬──────────────┘
                           │
            ┌──────────────▼──────────────┐
            │    Yandex Direct API v5      │
            │    (HTTPS POST, OAuth token) │
            │    JSON request/response     │
            └──────────────┬──────────────┘
                           │
            ┌──────────────▼──────────────┐
            │    Yandex Direct Account    │
            │  Campaigns / Keywords       │
            │  Bids / Reports / Feeds     │
            └─────────────────────────────┘
```

---

## Comparison Table

| # | Name | Platform | Category | Tools Connected | Complexity | Setup Time | Cost |
|---|------|----------|----------|-----------------|------------|------------|------|
| 1 | PPC Intelligence & Optimization | n8n | Bid monitoring + alerts | Google Ads, Sheets, Slack | Medium | 1-2h | n8n cost only |
| 2 | Daily Performance → Notion + Sheets | n8n | Daily reporting | Google Ads, Notion, Sheets | Beginner | 30-45min | n8n cost only |
| 3 | Multi-Account Agency Reporting | n8n | Agency reporting | Google Ads, Airtable, Sheets | Medium-High | 2-3h | n8n + Airtable |
| 4 | AI Marketing Report Multi-channel | n8n | Cross-channel reporting | GA4, Google Ads, Meta, Email, Telegram | Medium | 1.5-2h | n8n + LLM costs |
| 5 | Google Ads MCP AI Agent | n8n | AI campaign management | Google Ads, any LLM | Advanced | 2-4h | n8n + LLM costs |
| 6 | Ad Copy with Claude (Sonnet) + Channable | n8n | Ad copy generation | Channable, Claude, Relevance AI, Sheets, Slack | Intermediate | 30-45min | API costs |
| 7 | Ad Copy Optimization with Relevance AI | n8n | Self-improving copy | Channable, Relevance AI, Google Ads | Intermediate | 30-45min | API costs |
| 8 | Search Term Analysis → Slack Approval | n8n | Negative keyword mgmt | Google Ads, Gemini AI, Slack | Medium | 1-1.5h | n8n + LLM costs |
| 9 | Competitor Creative Extraction | n8n | Competitive intel | SerpAPI, CSV | Beginner | 20-30min | SerpAPI cost |
| 10 | Keyword Tracking via Semrush | n8n | Keyword research | Semrush API, Sheets | Medium | 15-30min | Semrush cost |
| 11 | 18-Script Full-Stack Suite | Google Ads Scripts | Full automation suite | Google Ads, Sheets, Email | Varies | 15-30min/script | Free |
| 12 | Common Negative List Script | Google Ads Scripts | Negative keywords | Google Ads, Sheets | Low | 20min | Free |
| 13 | MCC Exclusion Suite | Google Ads Scripts | Multi-account negatives | Google Ads, Sheets | Medium | 45-60min | Free |
| 14 | Budget Projection Script | Google Ads Scripts | Budget forecasting | Google Ads, Email | Low | 15-20min | Free |
| 15 | MCC Budget Pacer Dashboard | Google Ads Scripts | Budget pacing | Google Ads, Sheets | Low | 30-45min | Free |
| 16 | Make: Copy Generation (Sheets + GPT) | Make.com | Ad copy generation | Sheets, OpenAI | Low | 20-30min | Make + OpenAI |
| 17 | Make: Offline Conversion Suite | Make.com | Conversion tracking | Google Ads, Zoho, CallRail, Twilio, Asana | High | 4-8h | Make + all tools |
| 18 | Zapier: Offline Conversion (HubSpot) | Zapier | Conversion tracking | HubSpot, Google Ads | Intermediate | 1.5-2h | Zapier paid |
| 19 | Yandex.Direct AI Agent Skill | OpenClaw/Claude | Full YD management | Yandex Direct API | Advanced | 1-2h | API costs |
| 20 | tapi-yandex-direct Python Library | Python | YD API automation | Yandex Direct API | Developer | 30-60min | Free (OSS) |

---

## Implementation Recommendations

### For B2B Marketing Analytics Company — Priority Stack

**Phase 1 — Quick Wins (1-2 weeks):**
1. **Workflow 2** (Daily Google Ads → Sheets/Notion) — baseline reporting, setup in 30 min
2. **Workflow 14** (Budget Projection Script) — immediate budget forecasting, free, 15 min
3. **Workflow 12** (Common Negative List Script) — reduce wasted spend immediately, free, 20 min

**Phase 2 — Core Automation (2-4 weeks):**
4. **Workflow 1** (PPC Intelligence & Optimization) — full daily monitoring with Slack alerting
5. **Workflow 8** (Search Term Analysis with Gemini AI) — AI-powered negative keyword pipeline
6. **Workflow 18** (Zapier Offline Conversion) — close the attribution loop from CRM → Google Ads

**Phase 3 — Advanced (1-2 months):**
7. **Workflow 3** (Multi-Account Agency Reporting) — if managing multiple client accounts
8. **Workflow 6** (AI Ad Copy Generation) — if volume of ad creation is high
9. **Workflow 19 or 20** (Yandex.Direct) — for Yandex market coverage

### Tool Selection Logic

| Need | Best Choice | Alternative |
|------|------------|-------------|
| Zero-cost reporting | Google Ads Scripts (#11-15) | n8n self-hosted |
| No-code team | Make.com or Zapier | n8n cloud |
| Developer team | n8n + Python scripts | Custom FastAPI |
| Multi-account agency | n8n Workflow #3 | Optmyzr SaaS |
| Yandex.Direct | yandex-direct-skill (#19) or tapi-yandex-direct (#20) | HTTP module in Make/n8n |
| Enterprise bidding | Skai or Optmyzr | Google Smart Bidding |
| Ad copy at scale | n8n Workflow #6 (Claude Sonnet) | Make.com Workflow #16 |

---

## Sources

- [n8n Google Ads Integrations](https://n8n.io/integrations/google-ads/)
- [n8n: PPC Campaign Intelligence & Optimization](https://n8n.io/workflows/10174-ppc-campaign-intelligence-and-optimization-with-google-ads-sheets-and-slack/)
- [n8n: Daily Google Ads to Notion + Sheets](https://n8n.io/workflows/7133-daily-google-ads-performance-to-notion-and-google-sheets/)
- [n8n: Multi-Account Agency Reporting](https://n8n.io/workflows/7387-automated-google-ads-campaign-reporting-to-google-sheets-with-airtable/)
- [n8n: AI Marketing Report](https://n8n.io/workflows/2783-ai-marketing-report-google-analytics-and-ads-meta-ads-sent-via-emailtelegram/)
- [n8n: Google Ads MCP AI Agent](https://n8n.io/workflows/5262-let-ai-agents-get-campaigns-with-google-ads-tool-mcp-server/)
- [n8n: Generate Ad Copy with Claude (template slug references v3.5; use claude-sonnet-4-6 in n8n credential)](https://n8n.io/workflows/10057-generate-google-ad-copy-automatically-with-claude-35-channable-and-relevance-ai/)
- [n8n: Optimize Ad Copy with Relevance AI](https://n8n.io/workflows/10058-automate-google-ads-copy-optimization-with-channable-feed-and-relevance-ai/)
- [n8n: Search Term Analysis with Gemini](https://n8n.io/workflows/10718-automate-google-ads-search-term-analysis-with-gemini-ai-and-send-to-slack/)
- [n8n: Competitor Creative Extraction](https://n8n.io/workflows/4616-extract-google-ads-creatives-by-domain-with-serpapi-and-export-to-csv/)
- [n8n: Keyword Tracking via Semrush](https://n8n.io/workflows/7635-automated-seo-keyword-tracking-and-research-via-semrush-api-in-google-sheets/)
- [GitHub: web-lifter/google-ads-scripts](https://github.com/web-lifter/google-ads-scripts)
- [GitHub: google-marketing-solutions/google-ads-exclusion-scripts](https://github.com/google-marketing-solutions/google-ads-exclusion-scripts)
- [Google Developers: Common Negative List Script](https://developers.google.com/google-ads/scripts/docs/solutions/common-negative-list)
- [GitHub: Budget Projection Script](https://github.com/itallstartedwithaidea/google_ads_budget_projection_script)
- [GitHub: MCC Budget Pacer](https://github.com/samlalonde/google-ads-account-budget-pacer-mcc)
- [Make.com: Google Ads Copy with ChatGPT](https://www.make.com/en/templates/12070-create-google-ads-copy-with-google-sheets-and-chatgpt)
- [Make.com: Google Ads Campaign Management](https://www.make.com/en/integrations/google-ads-campaign-management)
- [Make.com: Offline Conversion Case Study](https://www.excelinppc.com/make-com-case-study-offline-conversion-uploads-for-real/)
- [Zapier: Track Offline Conversions in Google Ads](https://zapier.com/blog/track-offline-conversions-google-ads-zapier/)
- [Zapier: 6 Ways to Automate Google Ads](https://zapier.com/blog/increase-google-ads-roi-with-zapier/)
- [GitHub: yandex-direct-skill](https://github.com/Silverov/yandex-direct-skill)
- [GitHub: tapi-yandex-direct](https://github.com/pavelmaksimov/tapi-yandex-direct)
- [PyPI: tapi-yandex-direct](https://pypi.org/project/tapi-yandex-direct/)
- [Yandex Direct API Official Docs](https://yandex.com/dev/direct)
- [Optmyzr: Best PPC Automation Tools](https://www.optmyzr.com/blog/best-ppc-automation-tools/)
- [Shopstory: Google Ads Budget Scripts](https://www.shopstory.ai/blog/best-google-ads-budget-scripts-automation)
- [Adspirer: Google Ads Automation Guide](https://www.adspirer.com/docs/guides/google-ads-automation)
- [Negator.io: Negative Keyword Automation Script](https://www.negator.io/post/google-ads-scripts-101-copy-paste-negative-keyword-automation-runs-while-you-sleep)
- [Lunio: 28 Google Ads Scripts](https://www.lunio.ai/blog/google-ads-scripts-2024)
