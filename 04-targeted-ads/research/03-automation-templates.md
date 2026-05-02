# Automation Templates for Targeted Advertising Management

**Research scope:** Ready-made workflow automations across n8n, Make.com, and Zapier for Meta Ads, Google Ads, VK Ads, Yandex.Direct — with focus on fully automated management (no manual intervention).

**Date:** April 2026  
**Context:** B2B marketing analytics company — automation of campaign creation, budget control, AI creative generation, reporting pipelines, lead-to-CRM sync, and retargeting audience management.

---

## Table of Contents

1. [n8n Meta Ads Workflows](#1-n8n-meta-ads-workflows)
2. [n8n Google Ads Automations](#2-n8n-google-ads-automations)
3. [AI Creative Generation Workflows](#3-ai-creative-generation-workflows)
4. [Automated Reporting Pipelines](#4-automated-reporting-pipelines)
5. [Budget Optimization Automations](#5-budget-optimization-automations)
6. [A/B Test Management Workflows](#6-ab-test-management-workflows)
7. [Cross-Platform Ad Sync Automations](#7-cross-platform-ad-sync-automations)
8. [Lead-to-CRM Pipelines from Ads](#8-lead-to-crm-pipelines-from-ads)
9. [Retargeting & Audience Update Automations](#9-retargeting--audience-update-automations)
10. [Make.com Ad Management Scenarios](#10-makecom-ad-management-scenarios)
11. [Zapier Ad Automation Workflows](#11-zapier-ad-automation-workflows)
12. [VK Ads & Yandex.Direct Automations](#12-vk-ads--yandexdirect-automations)
13. [Architecture Patterns Summary](#13-architecture-patterns-summary)
14. [Platform Comparison & Selection Guide](#14-platform-comparison--selection-guide)

---

## 1. n8n Meta Ads Workflows

### 1.1 Automation of Creative Testing and Campaign Launching for Meta Ads

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/6038-automation-of-creative-testing-and-campaign-launching-for-meta-ads/  
**Category:** Creative Testing + Campaign Launch Automation  

**Description:**  
A fully automated pipeline that moves creative assets from a monitored Google Drive folder all the way to live Meta Ads campaigns. Designed for performance agencies and e-commerce brands running high-volume creative testing without manual Ads Manager access.

**Step-by-Step Process:**
```
[Schedule Trigger: Weekly]
        ↓
[Scan Google Drive folder for new image/video files]
        ↓
[Read campaign configuration data from Google Sheets]
        ↓
[Iterate over each creative asset]
        ↓
[Create unique Ad for each creative via Meta Ads API]
  - Apply targeting parameters from Sheet
  - Set budget and bid strategy from Sheet
  - Apply naming convention (campaign/adset/ad)
        ↓
[Append audit row to Google Sheets]
  - Campaign ID, Ad Set ID, Ad ID, creative filename, timestamp
        ↓
[Optional: Telegram/Slack notification on launch]
```

**Connected Tools:**
- Meta Ads Manager API (campaign creation, ad set, ad object)
- Google Drive (creative asset storage — images + videos)
- Google Sheets (campaign config + audit trail)
- n8n Schedule Trigger (weekly cadence)

**Architecture Diagram:**
```
Google Drive ──[new files]──► n8n Workflow
                                    │
Google Sheets ─[config]────────────►│
                                    ▼
                            Meta Ads API
                            (campaign/adset/ad create)
                                    │
                                    ▼
                            Google Sheets ◄─ audit log
                                    │
                                    ▼
                          Telegram/Slack alert (optional)
```

**Complexity:** Medium (requires Meta API credentials, Drive + Sheets access)  
**Setup Time:** 20–30 minutes  
**Ideal For:** Agencies testing 10–100+ creatives/week; systematic naming conventions

---

### 1.2 Automatically Create Facebook Ads from Google Sheets

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/3406-automatically-create-facebook-ads-from-google-sheets/  
**Category:** Ad Creation Automation  

**Description:**  
Bridges a Google Sheets database with Facebook Ads API. Marketing teams manage campaigns as spreadsheet rows; n8n reads each row and creates corresponding Facebook ads automatically. Eliminates manual Ads Manager work for bulk ad operations.

**Step-by-Step Process:**
```
[Trigger: new row added to Google Sheets / manual / scheduled]
        ↓
[Read row data from Google Sheets]
  - Ad name, headline, description, image URL
  - Target audience ID, placement, budget, campaign/ad set ID
        ↓
[Transform data to Meta API format]
        ↓
[Create Ad via Facebook Graph API]
  - POST to /act_{ad_account_id}/ads
        ↓
[Write back ad ID + status to Google Sheets]
        ↓
[Send success/error notification]
```

**Connected Tools:**
- Google Sheets (data source + status feedback)
- Facebook Graph API / Meta Ads node (ad creation)
- n8n HTTP Request or Facebook Ads node

**Architecture Diagram:**
```
Google Sheets (ad data)
        │
        ▼
   n8n Workflow
   ┌─────────────────────┐
   │  Read → Transform   │
   │  → Create Ad        │
   │  → Write-back       │
   └─────────────────────┘
        │
        ▼
Meta Ads Manager API
        │
        ▼
Google Sheets (Ad ID + status written back)
```

**Complexity:** Low–Medium  
**Setup Time:** 15–20 minutes  
**Ideal For:** Marketing Managers running recurring ad creation from a shared Sheets database

---

### 1.3 AI-Powered Meta Ads Analysis & Creation with Gemini + GPT-4.1 Mini

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/4684-ai-powered-meta-ads-analysis-and-creation-with-gemini-gpt-41-mini-and-ads-manager/  
**Category:** AI-Augmented Campaign Management  

**Description:**  
End-to-end automation combining AI content analysis with Meta Ads Manager deployment. Google Gemini analyzes video/image assets for content insights and quality. GPT-4.1 Mini generates optimized ad copy variations. The complete ad (creative + copy) is then uploaded and deployed via the Meta Ads API.

**Step-by-Step Process:**
```
[Trigger: new asset uploaded / scheduled scan]
        ↓
[Retrieve asset from Google Drive / URL]
        ↓
[Gemini AI: visual analysis]
  - Identify product, scene, emotion, quality
  - Generate content summary
        ↓
[GPT-4.1 Mini: copywriting]
  - Primary text (3 variations)
  - Headline (3 variations)
  - Description
        ↓
[Meta Ads API: upload creative asset]
        ↓
[Meta Ads API: create Ad with generated copy]
  - Campaign/Ad Set specified from config
        ↓
[Log results to Google Sheets]
        ↓
[Performance loop (optional): pull metrics after 48h, feed back into AI analysis]
```

**Connected Tools:**
- Google Gemini API (visual analysis)
- OpenAI GPT-4.1 Mini (copywriting)
- Meta Ads Manager API (creative upload + ad creation)
- Google Sheets (logging)
- n8n (orchestration)

**Architecture Diagram:**
```
Asset Input (Drive/URL)
        │
        ▼
  Gemini AI ──────► Content Analysis JSON
        │
        ▼
  GPT-4.1 Mini ───► Ad Copy Variations
        │
        ▼
  Meta Ads API ───► Creative Upload
        │
        ▼
  Meta Ads API ───► Ad Creation
        │
        ▼
  Google Sheets ──► Audit Log
```

**Complexity:** Advanced (multi-API, prompt engineering required)  
**Setup Time:** 30–45 minutes  
**Ideal For:** Performance agencies wanting AI-generated creatives deployed to Meta automatically

---

### 1.4 Meta Conversions API (CAPI) — Server-Side Event Tracking

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/2445-send-events-to-facebook-events-manager-using-the-meta-conversions-api/  
**Also see:** https://n8n.io/workflows/11089-send-server-side-conversions-to-the-meta-ads-api-capi/  
**Category:** Retargeting / Conversion Data Feed  

**Description:**  
Server-side event routing to Meta Events Manager, bypassing browser pixel. Critical for accurate attribution, custom audience building, and retargeting. Captures purchase events, leads, form submissions, and offline conversions, then relays them directly to Meta's CAPI endpoint.

**Step-by-Step Process:**
```
[Trigger: Webhook from eCommerce/CRM/backend]
        ↓
[Receive event payload (purchase, lead, pageview, etc.)]
        ↓
[Transform to Meta CAPI event format]
  - Map: event_name, event_time, user_data (hashed email/phone)
  - Map: custom_data (value, currency, content_ids)
        ↓
[POST to Meta Conversions API endpoint]
  POST /v22.0/{pixel_id}/events
        ↓
[Log response (event_id, fbtrace_id) for deduplication]
        ↓
[Error handling: retry on failure / alert on repeated failures]
```

**Connected Tools:**
- Meta Conversions API (Facebook Events Manager)
- Webhook trigger (from Shopify, WooCommerce, CRM, or any backend)
- n8n (orchestration + data transformation)
- Optional: Google Sheets or Airtable (event log)

**Architecture Diagram:**
```
eCommerce / CRM Backend
        │ (webhook)
        ▼
   n8n Workflow
   ┌──────────────────────────┐
   │  Receive → Hash PII      │
   │  → Format CAPI payload   │
   │  → POST to Meta CAPI     │
   │  → Log event_id          │
   └──────────────────────────┘
        │
        ▼
Meta Events Manager
  → Attribution update
  → Custom Audience update
  → Retargeting pool refresh
```

**Complexity:** Medium–Advanced (requires understanding of Meta event schema, PII hashing)  
**Setup Time:** 20–35 minutes  
**Ideal For:** Any business needing accurate conversion data for Meta retargeting and Lookalike audiences; privacy-compliant alternative to pixel

---

### 1.5 Upload Video & Image Ads to Meta Ads Manager from Google Sheets & Drive

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/5883-upload-video-and-image-ads-to-meta-ads-manager-from-google-sheets-and-google-drive/  
**Category:** Asset Upload + Campaign Deployment  

**Description:**  
Automates the asset upload step often forgotten in campaign automation — takes video and image files from Google Drive, reads targeting and campaign data from Sheets, and uploads directly to Meta Ads Manager. Supports both video and image formats with validation.

**Step-by-Step Process:**
```
[Trigger: scheduled or on new file in Drive]
        ↓
[Read ad specifications from Google Sheets]
  - Campaign ID, Ad Set ID, asset filename
  - Ad name, copy, CTA type
        ↓
[Fetch file from Google Drive by filename]
        ↓
[Upload creative to Meta Ads Manager]
  - /act_{id}/adimages (image)
  - /act_{id}/advideos (video)
        ↓
[Confirm upload success + get creative hash/ID]
        ↓
[Create Ad object using creative ID]
        ↓
[Write Ad ID + status back to Google Sheets]
```

**Connected Tools:**
- Google Drive (video/image file storage)
- Google Sheets (campaign/ad spec database)
- Meta Ads Manager API (asset upload + ad creation)
- n8n (orchestration)

**Complexity:** Medium  
**Setup Time:** 15–25 minutes  
**Ideal For:** Teams who store creatives in Drive and manage campaigns from Sheets

---

## 2. n8n Google Ads Automations

### 2.1 PPC Campaign Intelligence & Optimization with Google Ads, Sheets & Slack

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/10174-ppc-campaign-intelligence-and-optimization-with-google-ads-sheets-and-slack/  
**Category:** Budget Optimization + Performance Monitoring  

**Description:**  
Daily automated intelligence loop for Google Ads accounts. Runs every morning at 9 AM to fetch all active campaign metrics, scores them using configurable performance thresholds, writes to Sheets, and pushes a Slack digest with color-coded performance status. Enables PPC teams to act on issues before they compound.

**Step-by-Step Process:**
```
[Schedule Trigger: 9:00 AM daily]
        ↓
[Google Ads API: fetch all active campaigns]
  - clicks, impressions, conversions, cost
  - CTR, CPC, conversion rate, ROAS
        ↓
[AI-powered performance scoring]
  - CTR < 1.5% → "Weak Creative" flag
  - CTR ≥ 2% AND CPC ≤ 0.5 → "Good Candidate to Scale"
  - Cost > threshold + 0 conversions → "Pause Candidate"
        ↓
[Write scored data to Google Sheets]
  - One row per campaign per day (historical log)
        ↓
[Generate performance summary (JavaScript node)]
  - Top 5 performers
  - Bottom 5 underperformers
  - Budget utilization %
        ↓
[Send formatted Slack message]
  - Campaign names + performance indicators
  - Direct link to Sheets dashboard
```

**Connected Tools:**
- Google Ads API (campaign metrics)
- Google Sheets (historical data + dashboard)
- Slack (alert channel)
- n8n Schedule Trigger + JavaScript code nodes

**Architecture Diagram:**
```
[9:00 AM] Schedule Trigger
        │
        ▼
Google Ads API
  (all active campaigns + metrics)
        │
        ▼
n8n Performance Scoring Engine
  (JavaScript: CTR/CPC/ROAS thresholds)
        │
        ├──► Google Sheets (write daily row)
        │
        └──► Slack (send digest)
```

**Complexity:** Medium  
**Setup Time:** 20–30 minutes  
**Ideal For:** PPC agencies managing multiple Google Ads accounts; daily standup automation

---

### 2.2 Daily Google Ads Performance to Notion and Google Sheets

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/7133-daily-google-ads-performance-to-notion-and-google-sheets/  
**Category:** Automated Reporting Pipeline  

**Description:**  
Dual-destination daily reporting — pulls click and conversion data from Google Ads API each day and writes to both a Notion database (for visual dashboards and team collaboration) and Google Sheets (for raw data analysis). Merges multiple Google Ads datasets before writing.

**Step-by-Step Process:**
```
[Schedule Trigger: daily]
        ↓
[Google Ads API: fetch click data by campaign]
        ↓
[Google Ads API: fetch conversion data by campaign]
        ↓
[Merge datasets on campaign_id]
        ↓
[Branch: Notion destination]
  → Create/update Notion database page per campaign
        │
[Branch: Google Sheets destination]
  → Append row to master spreadsheet
        ↓
[Optional: generate daily summary email]
```

**Connected Tools:**
- Google Ads API (clicks + conversions)
- Notion (dashboard database)
- Google Sheets (raw data storage)
- n8n (orchestration + merge logic)

**Architecture Diagram:**
```
Google Ads API (clicks)  ──┐
                           ├──► n8n Merge ──► Notion DB
Google Ads API (conv.) ────┘         │
                                     └──► Google Sheets
```

**Complexity:** Medium  
**Setup Time:** 25–35 minutes  
**Ideal For:** Teams that use Notion as their PM/reporting hub alongside Sheets for data

---

### 2.3 Automated Google Ads Campaign Reporting to Google Sheets with Airtable

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/7387-automated-google-ads-campaign-reporting-to-google-sheets-with-airtable/  
**Category:** Multi-Client Reporting Pipeline  

**Description:**  
Three-way pipeline: Google Ads → Airtable (structured database) → Google Sheets (reporting layer). Airtable serves as an intermediary for data normalization and multi-client management. Differentiates between e-commerce and lead generation campaigns, organizing by channel with monthly tracking.

**Step-by-Step Process:**
```
[Schedule Trigger: daily/weekly]
        ↓
[Google Ads API: retrieve campaign metrics]
  - Multiple accounts if MCC configured
        ↓
[Transform + enrich data]
  - Classify: ecommerce vs lead-gen
  - Add channel tag
  - Add month/year for monthly roll-up
        ↓
[Write to Airtable]
  - Structured records per campaign per period
        ↓
[Airtable → Google Sheets sync]
  - Export structured Airtable data to Sheets
        ↓
[Generate summary tab in Google Sheets]
```

**Connected Tools:**
- Google Ads API (campaign metrics)
- Airtable (structured intermediary database)
- Google Sheets (final reporting layer)
- n8n (orchestration + classification logic)

**Complexity:** Medium–Advanced (multi-account, Airtable schema design required)  
**Setup Time:** 30–45 minutes  
**Ideal For:** Agencies with 5–50 client accounts needing structured multi-client reporting

---

### 2.4 Google Ads AI Agent with MCP Server

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/5262-let-ai-agents-get-campaigns-with-google-ads-tool-mcp-server/  
**Category:** AI Agent Interface to Google Ads  

**Description:**  
Exposes all Google Ads operations as tools via an MCP (Model Context Protocol) server. AI agents — including Claude Desktop, custom ChatGPT apps, or other n8n workflows — can query, modify, and manage Google Ads campaigns through natural language by connecting to this MCP endpoint. Zero manual parameter mapping.

**Step-by-Step Process:**
```
[AI agent sends natural language request]
  e.g., "Get all campaigns with CTR below 1% this week"
        ↓
[MCP Trigger receives tool call]
        ↓
[Google Ads Tool node executes requested operation]
  - getCampaigns, getAdGroups, getKeywords, etc.
  - Parameters auto-populated via $fromAI() expressions
        ↓
[Return structured JSON to AI agent]
        ↓
[AI agent generates insight / takes action]
  - Can chain: get campaigns → analyze → update budgets
```

**Connected Tools:**
- Google Ads API (all operations via n8n Google Ads node)
- MCP protocol (Claude Desktop / ChatGPT / custom AI apps)
- n8n MCP Trigger
- Any AI agent client that supports MCP

**Architecture Diagram:**
```
Claude Desktop / AI Agent
        │ (MCP protocol)
        ▼
n8n MCP Server Endpoint
        │
        ▼
Google Ads Tool Nodes
(getCampaigns, updateBudget, pauseCampaign, etc.)
        │
        ▼
Google Ads API
```

**Complexity:** Advanced (requires MCP client setup, understanding of AI agent orchestration)  
**Setup Time:** 30–60 minutes  
**Ideal For:** AI-first marketing teams building autonomous PPC management agents

---

## 3. AI Creative Generation Workflows

### 3.1 Generate Ad Images from Campaign Briefs with GPT-4o

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/7949-generate-ad-images-from-campaign-briefs-with-gpt-4o-and-openai-image-api/  
**Category:** AI Creative Generation  

**Description:**  
Takes a campaign brief (text input) and produces ready-to-use advertising images without any designer involvement. GPT-4o converts the brief into detailed image generation prompts; OpenAI Image API (gpt-image-1.5) generates the actual ad visuals. Perfect for rapid A/B testing of visual concepts.

> **Note:** The original n8n template references DALL-E 3, which is deprecated as of 2025. Use `gpt-image-1.5` (or `gpt-image-1`) in the OpenAI Image API node instead.

**Step-by-Step Process:**
```
[Input: campaign brief (text)]
  "Promote B2B SaaS analytics tool to CMOs, professional tone,
   data visualization theme, blue color palette"
        ↓
[GPT-4o: convert brief to image prompts]
  - Generate 3–5 detailed image prompts
  - Include style, composition, color, subject directives
        ↓
[OpenAI Image API (gpt-image-1.5): generate images]
  - 1792×1024 for Facebook/LinkedIn
  - 1024×1024 for square formats
        ↓
[Save images to Google Drive / S3]
        ↓
[Optional: upload directly to Meta/Google Ads creative library]
        ↓
[Return image URLs + prompt metadata]
```

**Connected Tools:**
- OpenAI GPT-4o (prompt generation from brief)
- OpenAI Image API / gpt-image-1.5 (image generation; DALL-E 3 deprecated)
- Google Drive or S3 (image storage)
- n8n (orchestration)
- Optional: Meta Ads API or Google Ads API (direct upload)

**Architecture Diagram:**
```
Campaign Brief (text)
        │
        ▼
GPT-4o (prompt engineer)
        │ [3–5 image prompts]
        ▼
gpt-image-1.5 (image generator)
        │ [image files]
        ▼
Google Drive / S3
        │
        ▼ (optional)
Meta Ads / Google Ads Creative Library
```

**Complexity:** Low–Medium  
**Setup Time:** 10–15 minutes  
**Ideal For:** Content teams generating ad visuals without design resources; rapid A/B variant production

---

### 3.2 Competitive Ad Research & Image Generator with Apify + GPT-4o + Facebook Ad Library

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/6172-competitive-ad-research-and-image-generator-with-apify-gpt-4o-and-facebook-ad-library/  
**Category:** Competitive Intelligence + Creative Generation  

**Description:**  
End-to-end competitor ad intelligence pipeline. Uses Apify to scrape competitor ads from the Facebook Ad Library, analyzes visual and copy patterns using GPT-4o, then generates unique ad variations inspired by competitor designs. Output: actionable competitive intel + ready-to-test ad creatives.

**Step-by-Step Process:**
```
[Input: competitor brand name or page URL]
        ↓
[Apify: scrape Facebook Ad Library]
  - Extract all active ads for the competitor
  - Collect: creative URL, ad copy, CTA, run dates, estimated impressions
        ↓
[GPT-4o: analyze ad patterns]
  - Identify recurring themes, hooks, CTAs
  - Identify visual styles (product shots, lifestyle, text-heavy)
  - Generate competitive intelligence report
        ↓
[GPT-4o: generate inspired image prompts]
  - "Similar composition but for our brand"
  - Multiple visual directions
        ↓
[OpenAI Image API (gpt-image-1.5): generate ad image variations]
        ↓
[Compile report: Competitive Analysis + Generated Images]
  - Save to Google Sheets (intelligence data)
  - Save images to Google Drive
```

**Connected Tools:**
- Apify (Facebook Ad Library scraper actor)
- GPT-4o (analysis + prompt generation)
- OpenAI Image API (image generation)
- Facebook Ad Library (public data source)
- Google Sheets (intel database)
- Google Drive (image storage)

**Architecture Diagram:**
```
Competitor brand name
        │
        ▼
Apify ──► Facebook Ad Library
        │ [competitor ads data]
        ▼
GPT-4o (analysis)
        │ [patterns + prompts]
        ▼
OpenAI Image API
        │ [generated creatives]
        ▼
Google Sheets (intel) + Drive (images)
```

**Complexity:** Medium–Advanced (Apify actor configuration, prompt engineering)  
**Setup Time:** 30–45 minutes  
**Ideal For:** Performance marketers doing systematic competitor research; creative teams needing inspiration with guardrails

---

### 3.3 Creative Design Agency Simulation — OpenAI O3 + GPT-4.1-mini Multi-Agent

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/6914-creative-design-agency-simulation-with-openai-o3-and-gpt-41-mini-multi-agent/  
**Category:** Multi-Agent AI Creative Production  

**Description:**  
A complete virtual creative agency as an n8n multi-agent workflow. OpenAI O3 acts as Creative Director — receives the client brief, plans the creative direction, and delegates to specialist sub-agents. GPT-4.1-mini powers all specialist roles: visual designer, UX designer, motion specialist, copywriter, web specialist. Agents work in parallel for speed.

**Step-by-Step Process:**
```
[Input: client creative brief]
        ↓
[O3 Creative Director Agent]
  - Analyzes brief
  - Defines creative direction
  - Creates task list for specialists
  - Delegates to sub-agents
        ↓
[Parallel execution — GPT-4.1-mini specialists:]
  ├── Visual Designer: creates image prompts / visual direction
  ├── Copywriter: writes headlines, body, CTA variations
  ├── UX Designer: defines layout recommendations
  └── Motion Specialist: defines animation direction
        ↓
[O3 Director: reviews + synthesizes outputs]
        ↓
[Final output: complete creative package]
  - Ad copy (multiple variations)
  - Visual direction / prompts
  - Layout recommendations
  - Image generation (via gpt-image-1.5 / OpenAI Image API)
```

**Connected Tools:**
- OpenAI O3 (Creative Director agent)
- OpenAI GPT-4.1-mini (specialist agents × 4)
- OpenAI Image API (optional: image generation)
- n8n AI Agent nodes (multi-agent orchestration)

**Architecture Diagram:**
```
Client Brief
        │
        ▼
O3 Creative Director
        │
   ┌────┼────┬────┐
   ▼    ▼    ▼    ▼
Visual Copy  UX  Motion
(gpt-mini)  (gpt-mini) ...
   │    │    │    │
   └────┼────┴────┘
        ▼
O3 Director (synthesis)
        │
        ▼
Complete Creative Package
```

**Complexity:** Advanced (multi-agent orchestration, LLM chaining)  
**Setup Time:** 45–90 minutes  
**Ideal For:** Agencies replacing creative production labor with AI; high-volume campaign launches

---

## 4. Automated Reporting Pipelines

### 4.1 AI Marketing Report — Google Analytics & Ads + Meta Ads → Email/Telegram

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/2783-ai-marketing-report-google-analytics-and-ads-meta-ads-sent-via-emailtelegram/  
**Category:** Cross-Platform Reporting  

**Description:**  
Unified marketing performance report aggregating data from three sources: Google Analytics (web behavior), Google Ads (paid search/display), and Meta Ads (social). An AI layer generates an executive summary with insights. Delivered on schedule via email and Telegram.

**Step-by-Step Process:**
```
[Schedule Trigger: weekly/daily]
        ↓
[Google Analytics API: sessions, bounce rate, conversions, channels]
        ↓
[Google Ads API: spend, clicks, CPC, conversion rate, ROAS]
        ↓
[Meta Ads API: spend, reach, CTR, CPM, conversions]
        ↓
[Merge all data into unified report structure]
        ↓
[AI layer: generate executive summary]
  - "Performance vs. last period"
  - "Top performing channel"
  - "Budget recommendations"
        ↓
[Branch: Email delivery]
  - HTML formatted report
        │
[Branch: Telegram delivery]
  - Markdown formatted summary + key metrics
```

**Connected Tools:**
- Google Analytics API
- Google Ads API
- Meta Ads API
- OpenAI (optional — executive summary generation)
- Email (SMTP or Gmail node)
- Telegram Bot API
- n8n Schedule Trigger

**Architecture Diagram:**
```
Google Analytics ─┐
Google Ads ────────┤──► n8n Merge & AI Summary ──►┬── Email
Meta Ads ─────────┘                                └── Telegram
```

**Complexity:** Medium  
**Setup Time:** 30–45 minutes  
**Ideal For:** CMOs / marketing directors wanting a single weekly briefing from all paid + organic channels

---

### 4.2 Generate Meta Ads Campaign Reports in Google Sheets + Telegram Alerts

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/13745-generate-meta-ads-campaign-reports-in-google-sheets-and-send-telegram-alerts/  
**Category:** Real-Time Campaign Monitoring + Reporting  

**Description:**  
Pulls Meta Ads campaign performance on a schedule, writes structured data to Google Sheets per client, evaluates campaigns against CTR and CPC thresholds, and sends Telegram alerts with performance status indicators. Provides both a structured data log and a quick executive snapshot.

**Step-by-Step Process:**
```
[Schedule Trigger: hourly or daily]
        ↓
[Meta Ads API: fetch all campaign metrics]
  - For each active campaign:
    clicks, impressions, spend, CTR, CPC, conversions
        ↓
[Performance evaluation (JavaScript node)]
  - CTR < 1.5% → status: "Weak Creative"
  - CTR ≥ 2% AND CPC ≤ 0.5 → status: "Good Candidate to Scale"
  - spend > $50 + 0 conversions → status: "Pause Candidate"
        ↓
[Write to Google Sheets]
  - One row per campaign with all metrics + status
  - Sheet organized per client
        ↓
[Format Telegram message]
  - Campaign name | spend | CTR | CPC | status
        ↓
[Send Telegram alert]
  - Notifies which campaigns need attention
  - Without logging into Ads Manager
```

**Connected Tools:**
- Meta Ads API (campaign metrics)
- Google Sheets (structured report storage)
- Telegram Bot API (alert notifications)
- n8n (scheduling + evaluation logic)

**Architecture Diagram:**
```
Meta Ads API
        │ [campaign metrics]
        ▼
n8n Performance Evaluator
(JS: CTR/CPC threshold rules)
        │
    ┌───┴───┐
    ▼       ▼
Google   Telegram
Sheets    Alert
(per     (status
client)   digest)
```

**Complexity:** Medium  
**Setup Time:** 20–30 minutes  
**Ideal For:** Performance managers who need to catch underperforming campaigns without daily Ads Manager logins

---

### 4.3 Facebook Ads Reporting with Facebook Graph API → Google Sheets

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/6328-facebook-ads-reporting-automation-with-facebook-graph-api-and-google-sheets/  
**Category:** Reporting Automation  

**Description:**  
Direct Graph API integration to automatically fetch and sync Facebook campaign statistics into Google Sheets. Uses the Graph API directly (not the Meta Ads node) for maximum flexibility and access to all available metrics. Includes historical data sync.

**Step-by-Step Process:**
```
[Schedule Trigger: daily]
        ↓
[Facebook Graph API: fetch insights]
  GET /{ad_account_id}/insights
  - Fields: campaign_name, spend, impressions, clicks, ctr,
            cpc, cpp, reach, frequency, actions (conversions)
  - Date range: yesterday / last 7 days / month-to-date
        ↓
[Transform: flatten nested actions array]
        ↓
[Append rows to Google Sheets]
  - Date, Campaign, AdSet, Ad, all metrics
        ↓
[Update summary/pivot tab]
```

**Connected Tools:**
- Facebook Graph API (direct API, not Meta Ads node)
- Google Sheets (destination)
- n8n (HTTP Request node + data transformation)

**Complexity:** Low–Medium  
**Setup Time:** 15–20 minutes  
**Ideal For:** Anyone wanting raw Facebook ad data in Sheets for further analysis in Looker Studio, Excel, or custom BI

---

## 5. Budget Optimization Automations

### 5.1 n8n Meta Ads Budget Optimization — ROAS-Based Rules Engine

**Platform:** n8n  
**Source URL:** https://madgicx.com/blog/meta-ads-n8n (full implementation guide)  
**Also see:** https://n8n.io/workflows/6038-automation-of-creative-testing-and-campaign-launching-for-meta-ads/  
**Category:** Automated Budget Optimization  

**Description:**  
A rules-based budget optimization engine for Meta Ads built in n8n. Runs hourly to evaluate ROAS across all campaigns and applies automated budget adjustments: increase high performers, decrease underperformers, pause zero-conversion spenders. Includes safety caps and emergency override via webhook.

**Step-by-Step Process:**
```
[Schedule Trigger: hourly]
        ↓
[Meta Ads API: fetch all active campaigns]
  - spend, conversions, revenue, ROAS, CPA
        ↓
[Rules engine (IF nodes)]

  Rule 1 — Scale Winners:
  IF ROAS > 3.0 AND sustained 3+ days:
    → Increase budget +20% (max +$100/day)

  Rule 2 — Trim Underperformers:
  IF ROAS < 2.0:
    → Decrease budget -15%
    → Min budget floor: $10/day

  Rule 3 — Pause Zero-Conv:
  IF spend > $50 AND conversions = 0 AND age > 48h:
    → Pause ad (status → PAUSED)

  Rule 4 — Inventory Gate (optional):
  IF product inventory < 5 units (Shopify API):
    → Pause campaign
        ↓
[Execute API calls for each rule action]
  - PATCH /{ad_set_id} {"daily_budget": new_value}
  - PATCH /{ad_id} {"status": "PAUSED"}
        ↓
[Log all actions to Google Sheets / Slack alert]
        ↓
[Error handling: Slack alert on API failure]
```

**Connected Tools:**
- Meta Ads API (read metrics + update budgets/status)
- n8n (IF nodes, Schedule Trigger, HTTP Request)
- Google Sheets (action log)
- Slack (alerts on pauses + budget changes)
- Optional: Shopify API (inventory gate)
- Emergency: Webhook endpoint (instant pause all automation)

**Architecture Diagram:**
```
[Hourly] Schedule Trigger
        │
        ▼
Meta Ads API (all campaigns)
        │
        ▼
Rules Engine (n8n IF nodes)
  ├── ROAS > 3.0 → Scale (+20% budget)
  ├── ROAS < 2.0 → Trim (-15% budget)
  ├── $50 spent + 0 conv → Pause ad
  └── Inventory < 5 → Pause campaign
        │
        ▼
Meta Ads API (apply changes)
        │
        ├──► Google Sheets (action log)
        └──► Slack (change notification)
```

**Complexity:** Advanced (requires API knowledge, careful threshold calibration)  
**Setup Time:** 45–90 minutes (includes 2-week baseline measurement period recommended)  
**Ideal For:** Performance marketers with $5K+/month Meta spend wanting to eliminate manual budget management

---

### 5.2 Make.com Google Ads Budget Alert & Monitoring System

**Platform:** Make.com  
**Source URL:** https://community.make.com/t/alert-and-monitoring-system-for-google-ads-with-make/9994  
**Category:** Budget Monitoring + Anomaly Detection  

**Description:**  
Google Ads MCC-level monitoring system using Google Ads Scripts as data collection layer and Make.com as the automation hub. Three alert types: budget pace monitoring, optimization score alerts, and broken URL detection. Alerts delivered to Telegram and Slack.

**Step-by-Step Process:**
```
[Google Ads Script executes on schedule]
  → Collects data across all MCC accounts
  → Applies threshold logic in JavaScript
  → POSTs results to Make.com webhook URL
        ↓
[Make.com Webhook receives payload]
        ↓
[Route by alert type]

  Alert 1 — Budget Pacing:
  IF days_remaining ≤ threshold OR consumption% ≥ limit:
    → Format budget alert message
    → Send to Telegram + Slack

  Alert 2 — Optimization Score:
  IF score < 0.85:
    → Format optimization alert
    → Send to designated channel

  Alert 3 — Invalid URLs:
  IF landing page returns non-200/301 response:
    → Format broken URL alert
    → Send list of broken ads
        ↓
[Deliver to Telegram and/or Slack]
```

**Connected Tools:**
- Google Ads Scripts (JavaScript, runs in Google Ads)
- Make.com (webhook receiver + notification routing)
- Telegram Bot (alert delivery)
- Slack (alert delivery)
- Google Ads API / MCC (accessed via Scripts)

**Architecture Diagram:**
```
Google Ads MCC
        │
        ▼
Google Ads Scripts (JS)
[runs: budget_alert.js / opt_score.js / url_check.js]
        │ (HTTP POST to webhook)
        ▼
Make.com Webhook Receiver
        │
        ▼
Alert Router (Make.com)
        │
    ┌───┴───┐
    ▼       ▼
Telegram   Slack
  Bot      Channel
```

**Complexity:** Intermediate–Advanced (requires Google Ads Script knowledge + Make.com setup)  
**Setup Time:** 45–75 minutes (script deployment + Make scenario + threshold config)  
**Ideal For:** Agencies managing MCC accounts who need proactive issue detection without manual checking

---

## 6. A/B Test Management Workflows

### 6.1 Meta Ads Creative A/B Testing — Automated Launch + Results Tracking

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/6038-automation-of-creative-testing-and-campaign-launching-for-meta-ads/ (extended pattern)  
**Category:** Systematic A/B Test Automation  

**Description:**  
Two-phase A/B test workflow: Phase 1 (launch week) reads creative variants and copy variations from a Google Sheets test matrix, creates one ad per variant, and logs all IDs. Phase 2 (results week, 7 days later) reads the logged IDs, pulls performance data for all test ads, and writes winner analysis back to Sheets.

**Step-by-Step Process:**

*Phase 1 — Test Launch (Week 1):*
```
[Schedule Trigger: Monday]
        ↓
[Read A/B test matrix from Google Sheets]
  - Creative variants (image A, image B, image C)
  - Copy variants (headline 1, headline 2, body 1, body 2)
        ↓
[Create test ad set with even budget split]
        ↓
[For each variant combination:]
  - Upload creative to Meta
  - Create ad with specific creative + copy
  - Log Ad ID, variant labels, timestamp to Sheets
        ↓
[Send "Test launched" notification]
```

*Phase 2 — Results Analysis (Week 2):*
```
[Schedule Trigger: Monday + 7 days]
        ↓
[Read all Ad IDs from test log in Sheets]
        ↓
[Meta Ads API: fetch insights for each test ad]
  - CTR, CPC, conversions, cost/conv, ROAS
        ↓
[Rank variants by primary KPI]
        ↓
[Write winner analysis to Sheets]
  - Winner: Ad ID + variant labels
  - Statistical significance estimate
        ↓
[Pause losing variants]
        ↓
[Send "Test results" report via Telegram/email]
```

**Connected Tools:**
- Meta Ads API (launch + insights)
- Google Sheets (test matrix + results log)
- Telegram or Email (test status notifications)
- n8n (two-phase scheduling)

**Complexity:** Medium–Advanced (two-workflow coordination, scheduling logic)  
**Setup Time:** 30–50 minutes  
**Ideal For:** Performance teams running systematic creative testing with documented results

---

## 7. Cross-Platform Ad Sync Automations

### 7.1 AI Marketing Report — Google + Meta Cross-Platform Analysis

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/2783-ai-marketing-report-google-analytics-and-ads-meta-ads-sent-via-emailtelegram/  
**Also relevant:** https://n8n.io/workflows/6545-meta-ads-performance-analysis-with-gpt-4-and-gemini-ai-comparisons/  
**Category:** Cross-Platform Reporting + Analysis  

**Description:**  
Pulls performance data from both Google Ads and Meta Ads, normalizes to a common schema, then uses AI to compare performance across platforms and generate cross-channel insights. Identifies which platform is delivering better ROI for which audience segments.

**Step-by-Step Process:**
```
[Schedule Trigger: weekly]
        ↓
[Parallel data fetch:]
  ├── Google Ads API: campaigns, spend, conversions, ROAS
  └── Meta Ads API: campaigns, spend, conversions, ROAS
        ↓
[Normalize: common schema]
  {platform, campaign_name, spend, conversions,
   cpa, roas, period}
        ↓
[AI analysis (GPT-4.1-mini or Gemini 2.5 Flash)]
  - "Google Ads delivering 2.3x ROAS vs Meta's 1.8x"
  - "Meta stronger on brand awareness (CPM lower)"
  - "Budget reallocation recommendation: shift 15% from Meta to Google"
        ↓
[Generate unified cross-platform report]
        ↓
[Deliver via email + Telegram]
```

**Connected Tools:**
- Google Ads API
- Meta Ads API
- OpenAI GPT-4.1-mini or Google Gemini 2.5 Flash (analysis)
- Email + Telegram (delivery)
- n8n (parallel execution + normalization)

**Complexity:** Medium–Advanced  
**Setup Time:** 35–50 minutes  
**Ideal For:** Marketing analytics teams managing simultaneous Google + Meta budgets

---

## 8. Lead-to-CRM Pipelines from Ads

### 8.1 Sync Facebook/Google Lead Ads to Google Sheets & Salesforce CRM

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/6687-sync-facebookgoogle-lead-ads-to-google-sheets-and-salesforce-crm/  
**Category:** Lead Capture → CRM Automation  

**Description:**  
Dual-source lead capture: triggers on both Facebook Lead Ads and Google Lead Form submissions. Processes and normalizes leads from both platforms into a unified schema, writes to Google Sheets for tracking, and creates/updates Salesforce leads in real time.

**Step-by-Step Process:**
```
[Trigger A: Facebook Lead Ads — new lead]
[Trigger B: Google Ads Lead Form — new lead]
        ↓
[Fetch full lead details via respective API]
        ↓
[Normalize to unified lead schema]
  - Split full_name → first_name + last_name
  - Map: email, phone, company, job_title
  - Add: source (FB/Google), campaign_name, ad_id, timestamp
        ↓
[Write to Google Sheets]
  - Running lead log with all fields
  - Source attribution column
        ↓
[Salesforce: create/update Lead]
  - Deduplicate by email
  - Create new if not exists
  - Update existing if email match
        ↓
[Optional: trigger follow-up sequence in email platform]
```

**Connected Tools:**
- Facebook Lead Ads Trigger node (n8n native)
- Google Ads Lead Form Trigger node (n8n native)
- Meta Graph API (fetch full lead details)
- Google Ads API (fetch lead details)
- Google Sheets (lead log)
- Salesforce CRM (lead create/update)
- Optional: HubSpot / Pipedrive / Zoho (swap for Salesforce)

**Architecture Diagram:**
```
Facebook Lead Ads ─┐
                   ├──► n8n Lead Processor ──► Google Sheets
Google Lead Forms ─┘         │
                              ▼
                         Salesforce CRM
                         (Lead create/update)
```

**Complexity:** Medium  
**Setup Time:** 20–35 minutes  
**Ideal For:** B2B companies running Google and Meta ads for lead generation; sales teams needing instant CRM updates

---

### 8.2 Qualify Meta Ads Leads with WhatsApp + Gemini AI + Zoho CRM

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/6529-qualify-meta-ads-leads-with-whatsapp-verification-gemini-ai-and-zoho-crm/  
**Category:** AI-Powered Lead Qualification Pipeline  

**Description:**  
Goes beyond capture — adds AI-powered lead qualification. When a Meta Ads lead comes in, an automated WhatsApp message is sent for verification. The lead's reply is analyzed by Gemini AI to score quality and intent. Only qualified leads are pushed to Zoho CRM; low-quality leads are tagged and routed separately.

**Step-by-Step Process:**
```
[Facebook Lead Ads Trigger: new lead]
        ↓
[Fetch lead details from Meta]
        ↓
[WhatsApp Business API: send verification message]
  "Hi [name], thanks for your interest in [product].
   Can you tell us briefly what you're looking for?"
        ↓
[Wait for reply (webhook or polling)]
        ↓
[Gemini AI: analyze reply]
  - Score: High / Medium / Low intent
  - Extract: key requirements, urgency, budget signals
        ↓
[Branch by qualification score]

  IF High:
    → Create lead in Zoho CRM (Hot Lead)
    → Assign to senior sales rep
    → Send sales rep notification

  IF Medium:
    → Create lead in Zoho CRM (Warm Lead)
    → Enroll in nurture sequence

  IF Low:
    → Log to Sheets only
    → Do not create Zoho record
        ↓
[Send internal qualification report to Telegram]
```

**Connected Tools:**
- Meta Ads / Facebook Lead Ads (trigger)
- WhatsApp Business API (qualification messaging)
- Google Gemini AI (intent scoring)
- Zoho CRM (qualified lead creation)
- Telegram (internal notification)
- Google Sheets (full lead log including unqualified)
- n8n (orchestration + branching)

**Architecture Diagram:**
```
Meta Lead Ads
        │
        ▼
WhatsApp Message → Lead Reply
        │
        ▼
Gemini AI (score: High/Med/Low)
        │
   ┌────┼────┐
   ▼    ▼    ▼
 Zoho  Zoho Sheets
(Hot) (Warm)(Log)
```

**Complexity:** Advanced  
**Setup Time:** 45–90 minutes  
**Ideal For:** B2B companies with high lead volume from Meta ads needing automated qualification before CRM entry

---

### 8.3 Make.com — Facebook Lead Ads to HubSpot CRM

**Platform:** Make.com  
**Source URL:** https://www.make.com/en/templates/6128-create-or-update-a-hubspot-crm-contact-from-a-facebook-lead-ads-form-submission  
**Category:** Lead Capture → CRM  

**Description:**  
Simplest possible lead-to-CRM automation using Make.com's native Facebook Lead Ads and HubSpot modules. No-code setup. Triggers on every Facebook lead form submission and creates or updates a HubSpot contact with deduplication by email.

**Step-by-Step Process:**
```
[Make.com Trigger: New Lead in Facebook Lead Ads]
        ↓
[Get Lead Details (Facebook Lead Ads module)]
  - name, email, phone, form answers
        ↓
[HubSpot: Create or Update Contact]
  - Match by email address
  - If exists → update fields
  - If new → create contact
  - Map all lead fields to HubSpot properties
        ↓
[Optional extensions:]
  - Add to HubSpot workflow (email nurture)
  - Send internal Slack/email notification
  - Log to Google Sheets
```

**Connected Tools:**
- Facebook Lead Ads (Make.com native module)
- HubSpot CRM (Make.com native module)
- Optional: Slack, Gmail, Google Sheets

**Architecture Diagram:**
```
Facebook Lead Form Submission
        │
        ▼
Make.com Scenario
  [Get Lead Details]
        │
        ▼
HubSpot CRM
  [Create or Update Contact]
```

**Complexity:** Low (beginner-friendly, no-code)  
**Setup Time:** 10–15 minutes  
**Ideal For:** Marketing teams using HubSpot + Facebook Ads who want instant CRM sync without technical setup

---

### 8.4 Zapier — Facebook Lead Ads → Email/SMS Instant Follow-up

**Platform:** Zapier  
**Source URL:** https://zapier.com/apps/facebook-lead-ads/integrations  
**Blog:** https://zapier.com/blog/automate-facebook-lead-ads/  
**Category:** Lead Capture → Instant Engagement  

**Description:**  
Zapier's most widely used Facebook Lead Ads automation: instant email and SMS follow-up within seconds of lead capture. Multi-step Zap that simultaneously sends a personalized email, sends an SMS, and creates a CRM record. Critical for B2B where fast follow-up dramatically increases conversion rates.

**Step-by-Step Process:**
```
[Zapier Trigger: New Lead in Facebook Lead Ads]
        ↓
[Fetch lead details]
        ↓
[Parallel actions:]

  Action 1 — Instant Email:
  → Send personalized email via Gmail/Mailchimp
    Subject: "Thanks for your interest, [first_name]"
    Body: personalized with form field data
    Include: lead magnet / next steps

  Action 2 — SMS Alert:
  → Send SMS via SMS by Zapier or Twilio
    "Hi [name], we received your inquiry. [rep] will call you today."

  Action 3 — CRM Record:
  → Create lead in HubSpot / Salesforce / Zoho
    Map all form fields to CRM properties
        ↓
[Delay action (optional): follow-up sequence]
  → Day 2: Follow-up email #2
  → Day 5: Follow-up email #3
```

**Connected Tools:**
- Facebook Lead Ads (Zapier trigger)
- Gmail / Mailchimp / SendGrid (email)
- SMS by Zapier / Twilio (SMS)
- HubSpot / Salesforce / Zoho (CRM)
- Zapier Delay (follow-up sequence)

**Complexity:** Low  
**Setup Time:** 10–20 minutes  
**Ideal For:** B2B sales teams needing fastest possible lead follow-up; non-technical marketers

---

## 9. Retargeting & Audience Update Automations

### 9.1 Meta Conversions API for eCommerce — Real-Time Audience Refresh

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/5136-facebookmeta-conversion-api-for-ecommerce-leadsorders/  
**Also see:** https://n8n.io/workflows/2445-send-events-to-facebook-events-manager-using-the-meta-conversions-api/  
**Category:** Retargeting Data Feed  

**Description:**  
Server-side event stream that continuously feeds purchase, add-to-cart, and checkout events to Meta via CAPI. This keeps Custom Audiences (purchasers, cart abandoners, page viewers) fresh in real time. More reliable than browser pixel — fires even with ad blockers active.

**Step-by-Step Process:**
```
[Trigger: Webhook from eCommerce backend]
  Events: Purchase, AddToCart, InitiateCheckout, Lead, ViewContent

        ↓
[Validate + transform payload]
  - Hash PII: email → SHA256, phone → SHA256
  - Map to Meta event schema:
    event_name, event_time, event_source_url
    user_data: {em, ph, fn, ln, ct, zp, country}
    custom_data: {value, currency, content_ids, content_type}
    action_source: "website"
        ↓
[POST to Meta Conversions API]
  POST https://graph.facebook.com/v22.0/{pixel_id}/events
  Authorization: Bearer {access_token}
        ↓
[Meta Events Manager processes event]
  → Updates Custom Audience membership
  → Updates attribution for ads
  → Improves Lookalike Audience quality
        ↓
[Log event_id for deduplication]
  (prevent double-counting with pixel)
```

**Connected Tools:**
- Shopify / WooCommerce / custom backend (event source via webhook)
- Meta Conversions API (CAPI endpoint)
- Meta Events Manager (audience management)
- n8n (data transformation + routing)
- Optional: Airtable / Sheets (event log)

**Architecture Diagram:**
```
eCommerce Backend
  (Shopify/WooComm)
        │ webhook
        ▼
n8n Webhook Receiver
        │
        ▼
n8n CAPI Formatter
  (hash PII, build payload)
        │
        ▼
Meta Conversions API
        │
        ▼
Meta Events Manager
  ├── Custom Audience: Purchasers (updated in real-time)
  ├── Custom Audience: Cart Abandoners
  └── Lookalike Audience: refreshed from buyer data
```

**Complexity:** Medium (requires understanding Meta event schema + PII hashing)  
**Setup Time:** 25–40 minutes  
**Ideal For:** eCommerce businesses wanting accurate retargeting audiences; privacy-compliant tracking

---

### 9.2 Monitor Competitor Meta Ads Creatives + Google Sheets + Telegram

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/11270-monitor-competitor-meta-ads-creatives-and-send-alerts-with-google-sheets-and-telegram/  
**GitHub open-source:** https://github.com/nikD305/Meta-Ads-Automation-n8n  
**Category:** Competitive Intelligence Automation  

**Description:**  
Continuous automated monitoring of competitor ad activity in the Facebook Ad Library. When new competitor creatives are detected, they are logged to Google Sheets and a Telegram notification is sent. Enables marketing teams to react to competitor campaigns within hours rather than days.

**Step-by-Step Process:**
```
[Schedule Trigger: every 6–24 hours]
        ↓
[Meta Ad Library API / Apify scraper]
  - Query competitor brand page IDs
  - Fetch all active ads for each competitor
        ↓
[Deduplication check]
  - Compare ad IDs against Google Sheets log
  - Filter: only NEW ads not previously seen
        ↓
[For each new ad:]
  - Log to Google Sheets: ad_id, advertiser, creative_url,
    ad_text, CTA, format, first_seen date
        ↓
[Format Telegram notification]
  "[CompetitorName] launched N new ads"
  - Ad preview (image URL)
  - Ad copy snippet
  - Link to Google Sheets for full list
        ↓
[Send Telegram alert]
```

**Connected Tools:**
- Meta Ad Library API (public, no auth required for basic)
- Apify (for deeper scraping / ad details)
- Google Sheets (competitor ad database)
- Telegram Bot API (alerts)
- n8n (orchestration + deduplication)

**Architecture Diagram:**
```
[Schedule: every 6h]
        │
        ▼
Meta Ad Library API / Apify
  [new competitor ads]
        │
        ▼
Deduplication (vs Sheets)
        │
        ▼
Google Sheets (new ad log)
        │
        ▼
Telegram Alert
  "[Competitor] 5 new ads detected"
```

**Complexity:** Medium  
**Setup Time:** 20–30 minutes  
**Ideal For:** Competitive marketers monitoring 2–20 competitor brands; strategic creative planning

---

## 10. Make.com Ad Management Scenarios

### 10.1 Make.com — Facebook Ads Campaign Management

**Platform:** Make.com  
**Source URL:** https://www.make.com/en/integrations/facebook-ads-cm  
**Docs:** https://www.make.com/en/help/app/facebook-ads-cm  
**Category:** Campaign Management Automation  

**Description:**  
Make.com's native Facebook Ads Campaign Management module with 12 operations. Supports trigger-based automation (new campaign/ad/ad set created) and action-based operations (update campaigns, ads, ad sets). Foundation for building budget control, creative swap, and campaign duplication scenarios.

**Available Operations:**

**Triggers (watch for):**
- New ad created
- New ad set created
- New campaign created

**Actions:**
- Update Campaign (by ID)
- Update Ad (by ID)
- Update Ad Set (by ID)
- Get a Reach Estimate

**Search/List:**
- List Ads (by account ID)
- List Ad Sets (by account ID)
- List Campaigns (by account ID)
- Search Ad Interests
- Search Locations

**Common Scenario Patterns:**
```
Pattern 1 — Budget Auto-Adjustment:
[Watch: campaign performance webhook]
  → IF ROAS drops below threshold
  → Update Campaign: reduce daily budget
  → Send Slack alert

Pattern 2 — A/B Test Launch from Database:
[Google Sheets: new row with creative data]
  → Create Ad Set with test parameters
  → Create Ad with creative A
  → Create Ad with creative B
  → Log IDs back to Sheets

Pattern 3 — Performance Approval Gate:
[Schedule: weekly]
  → List all active campaigns
  → Filter: CTR < 1%
  → Update Ad: set status = PAUSED
  → Email report to manager
```

**Complexity:** Low–Medium  
**Setup Time:** 15–30 minutes  
**Ideal For:** Non-technical marketers who prefer Make.com's visual scenario builder over n8n's code-heavier approach

---

## 11. Zapier Ad Automation Workflows

### 11.1 Zapier — Google Ads Offline Conversion Import

**Platform:** Zapier  
**Source URL:** https://zapier.com/apps/google-ads/integrations  
**Blog:** https://zapier.com/blog/increase-google-ads-roi-with-zapier/  
**Category:** Conversion Tracking + Retargeting Feed  

**Description:**  
Closes the loop between offline conversions (phone calls, in-person sales, CRM deal closures) and Google Ads. When a deal is marked "Closed Won" in your CRM, Zapier sends the offline conversion back to Google Ads, enabling better attribution, Smart Bidding optimization, and audience list refinement.

**Step-by-Step Process:**
```
[Zapier Trigger: Deal status changed to "Closed Won" in CRM]
  (HubSpot / Salesforce / Zoho / Pipedrive)
        ↓
[Fetch deal details]
  - Revenue value, close date, lead source (Google Ads click ID)
        ↓
[Google Ads: Upload Offline Conversion]
  - Match by Google Click ID (GCLID)
  - Conversion name: "CRM Won Deal"
  - Conversion value: deal revenue
  - Conversion time: close date
        ↓
[Google Ads Smart Bidding updates]
  → Learns from offline conversion signals
  → Adjusts bids for similar audiences
  → Improves future lead quality targeting
```

**Connected Tools:**
- HubSpot / Salesforce / Zoho (CRM trigger)
- Google Ads (offline conversion import)
- Zapier (orchestration)

**Complexity:** Medium  
**Setup Time:** 20–30 minutes  
**Ideal For:** B2B companies with long sales cycles where Google Ads leads convert offline; Smart Bidding optimization

---

### 11.2 Zapier — Cross-Platform Lead Routing: Facebook Lead Ads → Google Ads Customer Match

**Platform:** Zapier  
**Source URL:** https://zapier.com/apps/facebook-lead-ads/integrations/google-ads  
**Category:** Cross-Platform Audience Sync  

**Description:**  
Creates a feedback loop between Facebook Lead Ads and Google Ads Customer Match. When a new Facebook lead is captured, it's automatically added to a Google Ads Customer Match audience segment, enabling cross-platform retargeting and exclusion of existing leads from Google acquisition campaigns.

**Step-by-Step Process:**
```
[Zapier Trigger: New Lead in Facebook Lead Ads]
        ↓
[Fetch lead email + phone]
        ↓
[Google Ads: Add to Customer List]
  - List type: Customer Match
  - Operation: Add lead email/phone to list
  - Purpose: cross-platform retargeting / exclusion
        ↓
[Use cases:]
  A) Retargeting: show Google Ads to Facebook leads who didn't convert
  B) Exclusion: suppress Google acquisition ads to existing leads
  C) Lookalike: use Customer Match list to build Similar Audiences in Google
```

**Connected Tools:**
- Facebook Lead Ads (Zapier trigger)
- Google Ads Customer Match (Zapier action)
- Zapier (orchestration)

**Complexity:** Low–Medium  
**Setup Time:** 15–20 minutes  
**Ideal For:** B2B companies running parallel Facebook and Google Ads campaigns; cross-platform audience coordination

---

## 12. VK Ads & Yandex.Direct Automations

### 12.1 VK Ads — n8n via HTTP Request (Custom Integration)

**Platform:** n8n  
**Source:** VK Ads API + n8n HTTP Request node  
**Reference:** https://dobromarketing.ru/vk-content-automation-n8n/ (VK API в n8n)  
**Category:** VK Ads Custom Automation  

**Description:**  
No native n8n node exists for VK Ads (VK Реклама), but the VK Ads API is accessible via HTTP Request nodes. The API supports campaign management, budget control, audience management, and statistics retrieval. Requires VK developer app and OAuth token.

**Available VK Ads API Operations for Automation:**
- GET /campaigns — list campaigns
- PATCH /campaigns/{id} — update budget/status
- GET /statistics — performance metrics
- POST /audiences — create/update custom audiences

**Automation Patterns Possible:**
```
Pattern 1 — Daily VK Ads Reporting:
[Schedule Trigger]
  → GET /statistics?campaign_id=X&date_from=Y&date_to=Z
  → Write to Google Sheets
  → Send Telegram summary

Pattern 2 — Budget Control:
[Schedule Trigger: hourly]
  → GET campaign spend
  → IF spend > daily_limit:
    → PATCH /campaigns/{id} {"status": "BLOCKED"}
  → Alert in Telegram

Pattern 3 — Audience Sync:
[Trigger: CRM event / Sheets update]
  → POST /retargeting_groups/{id}/contacts
  → Upload email list for Custom Audience
  → Enable retargeting campaign
```

**Connected Tools:**
- VK Ads API (via n8n HTTP Request node)
- Google Sheets (data storage)
- Telegram Bot API (notifications)
- n8n (orchestration)

**Setup Requirements:**
1. VK developer account at vk.com/dev
2. Create VK app, get access token with ads permissions
3. n8n HTTP Request node configured with Bearer auth
4. Map API endpoints to n8n workflow logic

**Complexity:** Advanced (no native node; requires API knowledge)  
**Setup Time:** 60–120 minutes (includes VK app setup, API exploration)  
**Ideal For:** Russian-market advertisers; requires developer comfort with REST APIs

---

### 12.2 Yandex.Direct — Claude Code + API Automation (vc.ru Case Study)

**Platform:** Custom (Claude Code + Yandex Direct API)  
**Source:** https://vc.ru/marketing/2808268-claude-code-i-yandeks-direkt-avtomatizatsiya-reklamy  
**Category:** Yandex.Direct AI-Assisted Automation  

**Description:**  
Real production case study: using Claude Code (AI coding assistant) with the Yandex.Direct API to automate campaign management and reporting. Reduces client reporting time from 4 hours to 12 minutes. Claude Code generates API requests, processes responses, and produces formatted reports.

**Workflow Pattern:**
```
[Input: list of client Yandex.Direct accounts]
        ↓
[Yandex Direct API: fetch campaign statistics]
  POST /json/v5/reports
  - ReportType: CAMPAIGN_PERFORMANCE_REPORT
  - DateRange: LAST_7_DAYS
  - Fields: CampaignName, Impressions, Clicks, Ctr, Cost, Conversions
        ↓
[Process response (Claude Code)]
  - Parse TSV response
  - Calculate derived metrics (CPA, ROAS)
  - Format for client report
        ↓
[Generate client-ready report]
  - Google Sheets update
  - PDF report generation
  - Telegram/Email delivery
```

**Yandex.Direct API Integration Points:**
- Campaign management: create, update, pause campaigns
- Bid management: update bids by keyword
- Statistics: performance reports
- Audiences: retargeting lists (Yandex Audience)

**n8n Integration Path (if n8n used):**
- HTTP Request node → Yandex.Direct JSON API v5
- Auth: OAuth2 (Yandex OAuth)
- Endpoint: https://api.direct.yandex.com/json/v5/

**Also available:** eLama platform (elama.ru) — unified management interface for Yandex Direct + VK Ads in one dashboard, with API access for automation.

**Complexity:** Advanced (Yandex API structure differs from Western APIs; OAuth setup required)  
**Setup Time:** 90–150 minutes (includes Yandex app registration, API auth, field mapping)  
**Ideal For:** Russian-market digital agencies; requires Yandex developer account

---

## 13. Architecture Patterns Summary

### Pattern A: Monitoring → Alert
```
Data Source (API)
    │ [scheduled poll]
    ▼
n8n / Make / Zapier
    │ [threshold evaluation]
    ▼
Notification (Telegram / Slack / Email)
```
*Examples: #4.2 (Meta reports + Telegram), #5.2 (Google Ads budget alerts), #9.2 (competitor monitoring)*

### Pattern B: Creative → Deploy
```
Asset Storage (Drive / S3 / Sheets)
    │ [trigger: new file]
    ▼
n8n Orchestrator
    │ [create ad object]
    ▼
Ad Platform API (Meta / Google Ads)
    │ [ad created]
    ▼
Audit Log (Sheets) + Notification
```
*Examples: #1.1 (Meta creative testing), #1.5 (asset upload), #6.1 (A/B launch)*

### Pattern C: Event → CRM
```
Ad Platform Lead Form
    │ [webhook / trigger]
    ▼
n8n / Make / Zapier
    │ [normalize + enrich]
    ▼
CRM (Salesforce / HubSpot / Zoho)
    │
    └──► Google Sheets (log)
         └──► Email/SMS (instant follow-up)
```
*Examples: #8.1 (FB+Google → Salesforce), #8.2 (AI qualification), #8.3 (Make.com → HubSpot), #8.4 (Zapier → Email/SMS)*

### Pattern D: AI-Augmented Creative
```
Brief / Asset Input
    │
    ▼
AI Analysis (Gemini 2.5 Flash / GPT-4o)
    │ [prompts / insights]
    ▼
Image Generation (gpt-image-1.5 / Veo3)
    │ [creative files]
    ▼
Ad Platform (Meta / Google / LinkedIn)
    │
    ▼
Performance Feedback Loop
```
*Examples: #3.1 (brief → images), #3.2 (competitor → inspired variations), #3.3 (multi-agent agency), #1.3 (AI-powered Meta ads)*

### Pattern E: Server-Side Data Feed (CAPI)
```
Backend / CRM Event
    │ (webhook)
    ▼
n8n CAPI Processor
    │ [hash PII, format payload]
    ▼
Meta/Google Conversions API
    │
    ▼
Custom Audience Refresh + Attribution Update
```
*Examples: #9.1 (Meta CAPI), #11.1 (Zapier offline conv.), #1.4 (Meta Events Manager)*

---

## 14. Platform Comparison & Selection Guide

| Criteria | n8n | Make.com | Zapier |
|---|---|---|---|
| **Self-hosted option** | Yes (Docker) | No | No |
| **Pricing model** | Free self-hosted / $20–$50/mo cloud | Free 1K ops / $9–$29/mo | Free 100 tasks / $20–$49/mo |
| **Technical skill required** | Medium–High | Low–Medium | Low |
| **Meta Ads native node** | Yes | Yes (Facebook Ads CM) | Limited |
| **Google Ads native node** | Yes | Yes | Yes |
| **VK Ads native node** | No (HTTP Request) | No (HTTP Request) | No (HTTP Request) |
| **Yandex.Direct native node** | No (HTTP Request) | No (HTTP Request) | No (HTTP Request) |
| **AI/LLM integration** | Native AI nodes (Langchain) | Limited | Limited (via Zapier AI) |
| **Multi-step workflows** | Yes (unlimited) | Yes (up to plan limit) | Yes (multi-step Zaps) |
| **Template library** | 9,167+ community templates | 1,500+ templates | 6,000+ Zap templates |
| **Best for** | Complex custom automation, AI-augmented | Non-technical teams, visual building | Simple integrations, fast setup |

### Recommendation by Use Case

| Use Case | Recommended Platform | Workflow Reference |
|---|---|---|
| Meta Ads budget optimization (ROAS-based) | n8n | #5.1 |
| Google Ads MCC alert monitoring | Make.com | #5.2 |
| AI creative generation from briefs | n8n | #3.1, #3.3 |
| Competitor ad monitoring | n8n | #9.2 |
| Facebook Lead → HubSpot (fast setup) | Make.com | #8.3 |
| Facebook Lead → Email/SMS follow-up | Zapier | #8.4 |
| Facebook + Google Lead → Salesforce | n8n | #8.1 |
| Server-side CAPI retargeting feed | n8n | #9.1 |
| Cross-platform reporting (Google + Meta) | n8n | #7.1 |
| Google Ads offline conversion import | Zapier | #11.1 |
| VK Ads automation | n8n (HTTP Request) | #12.1 |
| Yandex.Direct reporting | n8n or Custom Script | #12.2 |

---

## Appendix: Quick-Reference Template Index

| # | Name | Platform | URL | Category |
|---|---|---|---|---|
| 1.1 | Creative Testing + Campaign Launch | n8n | [→](https://n8n.io/workflows/6038-automation-of-creative-testing-and-campaign-launching-for-meta-ads/) | Meta Ads |
| 1.2 | Facebook Ads from Google Sheets | n8n | [→](https://n8n.io/workflows/3406-automatically-create-facebook-ads-from-google-sheets/) | Meta Ads |
| 1.3 | AI-Powered Meta Ads (Gemini+GPT) | n8n | [→](https://n8n.io/workflows/4684-ai-powered-meta-ads-analysis-and-creation-with-gemini-gpt-41-mini-and-ads-manager/) | AI + Meta Ads |
| 1.4 | Meta Conversions API Server-Side | n8n | [→](https://n8n.io/workflows/2445-send-events-to-facebook-events-manager-using-the-meta-conversions-api/) | Retargeting |
| 1.5 | Upload Video/Image Ads from Drive | n8n | [→](https://n8n.io/workflows/5883-upload-video-and-image-ads-to-meta-ads-manager-from-google-sheets-and-google-drive/) | Meta Ads |
| 2.1 | PPC Intelligence (Google + Slack) | n8n | [→](https://n8n.io/workflows/10174-ppc-campaign-intelligence-and-optimization-with-google-ads-sheets-and-slack/) | Google Ads |
| 2.2 | Daily Google Ads → Notion + Sheets | n8n | [→](https://n8n.io/workflows/7133-daily-google-ads-performance-to-notion-and-google-sheets/) | Google Ads |
| 2.3 | Google Ads → Airtable → Sheets | n8n | [→](https://n8n.io/workflows/7387-automated-google-ads-campaign-reporting-to-google-sheets-with-airtable/) | Google Ads |
| 2.4 | Google Ads AI Agent MCP | n8n | [→](https://n8n.io/workflows/5262-let-ai-agents-get-campaigns-with-google-ads-tool-mcp-server/) | AI Agent |
| 3.1 | Ad Images from Brief (GPT-4o) | n8n | [→](https://n8n.io/workflows/7949-generate-ad-images-from-campaign-briefs-with-gpt-4o-and-openai-image-api/) | AI Creative |
| 3.2 | Competitor Ad Research + Generator | n8n | [→](https://n8n.io/workflows/6172-competitive-ad-research-and-image-generator-with-apify-gpt-4o-and-facebook-ad-library/) | AI Creative |
| 3.3 | Creative Agency Simulation (O3) | n8n | [→](https://n8n.io/workflows/6914-creative-design-agency-simulation-with-openai-o3-and-gpt-41-mini-multi-agent/) | AI Creative |
| 4.1 | AI Marketing Report (all channels) | n8n | [→](https://n8n.io/workflows/2783-ai-marketing-report-google-analytics-and-ads-meta-ads-sent-via-emailtelegram/) | Reporting |
| 4.2 | Meta Reports + Telegram Alerts | n8n | [→](https://n8n.io/workflows/13745-generate-meta-ads-campaign-reports-in-google-sheets-and-send-telegram-alerts/) | Reporting |
| 4.3 | Facebook Reporting → Sheets | n8n | [→](https://n8n.io/workflows/6328-facebook-ads-reporting-automation-with-facebook-graph-api-and-google-sheets/) | Reporting |
| 5.2 | Google Ads Budget Alerts | Make.com | [→](https://community.make.com/t/alert-and-monitoring-system-for-google-ads-with-make/9994) | Budget |
| 8.1 | FB+Google Leads → Salesforce | n8n | [→](https://n8n.io/workflows/6687-sync-facebookgoogle-lead-ads-to-google-sheets-and-salesforce-crm/) | Lead-CRM |
| 8.2 | Meta Leads + AI Qualification | n8n | [→](https://n8n.io/workflows/6529-qualify-meta-ads-leads-with-whatsapp-verification-gemini-ai-and-zoho-crm/) | Lead-CRM |
| 8.3 | Facebook Lead → HubSpot | Make.com | [→](https://www.make.com/en/templates/6128-create-or-update-a-hubspot-crm-contact-from-a-facebook-lead-ads-form-submission) | Lead-CRM |
| 8.4 | Facebook Lead → Email/SMS | Zapier | [→](https://zapier.com/apps/facebook-lead-ads/integrations) | Lead-CRM |
| 9.1 | Meta CAPI Retargeting Feed | n8n | [→](https://n8n.io/workflows/5136-facebookmeta-conversion-api-for-ecommerce-leadsorders/) | Retargeting |
| 9.2 | Competitor Ad Monitor + Telegram | n8n | [→](https://n8n.io/workflows/11270-monitor-competitor-meta-ads-creatives-and-send-alerts-with-google-sheets-and-telegram/) | Intelligence |
| 11.1 | Google Ads Offline Conversions | Zapier | [→](https://zapier.com/apps/google-ads/integrations) | Google Ads |
| 11.2 | Facebook Leads → Google Customer Match | Zapier | [→](https://zapier.com/apps/facebook-lead-ads/integrations/google-ads) | Audience Sync |

---

*Research compiled April 2026. Template availability subject to change. Always verify current n8n node versions and API compatibility before implementation.*
