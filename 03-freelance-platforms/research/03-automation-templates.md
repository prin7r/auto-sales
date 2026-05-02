# Automation Templates: Freelance Platform Monitoring & Bidding

**Scope:** Ready-made automations for fully automated freelance platform monitoring and bidding  
**Target platforms:** Upwork, Fiverr, FL.ru, Kwork, Freelancer.com, Guru, PeoplePerHour  
**Automation tools covered:** n8n, Make.com, Zapier, custom bots, SaaS tools  
**Date:** April 2026  

---

## Executive Summary

The ecosystem for freelance platform automation is mature on Upwork and Freelancer.com (via n8n + Apify), thin on Fiverr (no public API), and served by specialized Russian-market bots for FL.ru/Kwork. Full auto-bidding violates Upwork ToS but is widely offered by SaaS tools at agency level. The safest and most powerful stack for a B2B marketing analytics company: **n8n + Apify + Google Sheets + Telegram/Slack**, optionally layered with Vollna's RSS feed for deduplication.

Key finding: Upwork discontinued native RSS feeds in August 2024. Vollna.com fills this gap with its own RSS feed proxy that plugs directly into n8n/Zapier/Make.com workflows.

---

## Category Index

1. [n8n: Upwork Job Monitoring Workflows](#1-n8n-upwork-job-monitoring-workflows)
2. [n8n: AI Proposal Generation Workflows](#2-n8n-ai-proposal-generation-workflows)
3. [n8n: Multi-Platform Freelance Monitoring](#3-n8n-multi-platform-freelance-monitoring)
4. [n8n: RSS-Based Job Monitoring](#4-n8n-rss-based-job-monitoring)
5. [n8n: Notification Pipelines (Slack/Telegram/WhatsApp/Email)](#5-n8n-notification-pipelines)
6. [n8n: Bid Scoring & Filtering Automations](#6-n8n-bid-scoring--filtering-automations)
7. [n8n: Apify + n8n Scraping Combos](#7-n8n-apify--n8n-scraping-combos)
8. [Make.com: Freelance Automation Scenarios](#8-makecom-freelance-automation-scenarios)
9. [Zapier: Freelance Job Zaps](#9-zapier-freelance-job-zaps)
10. [CRM Integration for Freelance Leads](#10-crm-integration-for-freelance-leads)
11. [Russian Market: FL.ru & Kwork Monitoring Bots](#11-russian-market-flru--kwork-monitoring-bots)
12. [SaaS Auto-Bid Platforms (Agency-Grade)](#12-saas-auto-bid-platforms-agency-grade)
13. [Open-Source GitHub Projects](#13-open-source-github-projects)
14. [Apify Actors for Upwork Scraping](#14-apify-actors-for-upwork-scraping)

---

## 1. n8n: Upwork Job Monitoring Workflows

### Workflow 1.1 — Automated Upwork Job Alerts with Airtable & Slack

**Source URL:** https://n8n.io/workflows/3125-automated-upwork-job-alerts-with-airtable-and-slack/  
**Platform:** n8n  
**Complexity:** Medium  
**Setup time:** 2–3 hours  

**Description:**  
Fetches Upwork job postings via Apify, deduplicates against Airtable records, and posts new opportunities to Slack.

**Step-by-step:**
1. Schedule Trigger — fires every 20 minutes during working hours (9 AM–5 PM, configurable)
2. Assign Parameters node — sets Apify startUrls with job category keywords
3. Apify node — calls Upwork scraper actor, returns job listings dataset
4. Airtable Lookup — checks if job URL already exists in the `title`/`link` columns
5. IF node (dedup filter) — passes only new, unseen jobs
6. Airtable Append — saves new job record
7. Slack Message — posts formatted card with title, budget, and apply link

**Connected tools:** Apify (paid), Airtable, Slack, n8n  
**Requirements:** Active Apify subscription; Airtable base with `title` + `link` columns  

**Architecture:**
```
[Schedule] → [Set Params] → [Apify Scraper]
                                   ↓
                          [Airtable Lookup]
                                   ↓
                          [IF: New Job?] → YES → [Airtable Append] → [Slack Alert]
                                        → NO  → [Stop]
```

---

### Workflow 1.2 — Automated Upwork Job Alerts with MongoDB & Slack

**Source URL:** https://n8n.io/workflows/2834-automated-upwork-job-alerts-with-mongodb-and-slack/  
**Platform:** n8n  
**Complexity:** Medium-High  
**Setup time:** 3–4 hours  

**Description:**  
Same pattern as 1.1 but uses MongoDB instead of Airtable for deduplication storage. Better suited for high-volume scraping (thousands of jobs/day) since MongoDB handles scale better than Airtable.

**Step-by-step:**
1. Schedule Trigger — every 20 minutes, 9 AM–5 PM
2. Assign Parameters — Apify startUrls with target job categories
3. Apify Upwork Scraper — returns raw job dataset
4. MongoDB Find — queries by job URL to check for duplicates
5. Filter node — keeps only new jobs
6. MongoDB Insert — stores new job document
7. Slack Post — formatted alert with job details

**Connected tools:** Apify, MongoDB Atlas (or self-hosted), Slack, n8n  

**Architecture:**
```
[Schedule] → [Apify] → [MongoDB Find] → [Filter: Unseen] → [MongoDB Insert] → [Slack]
```

---

### Workflow 1.3 — Automated Job Hunter: Upwork Opportunity Aggregator & AI-Powered Notifier

**Source URL:** https://n8n.io/workflows/4733-automated-job-hunter-upwork-opportunity-aggregator-and-ai-powered-notifier/  
**Platform:** n8n  
**Complexity:** Medium  
**Setup time:** 2 hours  

**Description:**  
Daily digest workflow. Runs once per day, aggregates new Upwork jobs, runs them through AI summarization, logs everything to Google Sheets, and sends an email digest.

**Step-by-step:**
1. Daily Trigger — fires at configured time each morning
2. HTTP Request / Apify — fetches Upwork job listings
3. Format Job Fields — normalizes title, budget, category, link
4. Log to Google Sheets — appends all found jobs
5. AI Summarization node — generates a concise summary of each job using LLM
6. Send Email Digest — delivers formatted HTML email with all day's jobs

**Connected tools:** Apify or HTTP Request (RapidAPI), Google Sheets, Gmail/SMTP, OpenAI or Gemini  

**Architecture:**
```
[Daily Trigger] → [Fetch Jobs] → [Format Fields] → [Google Sheets Log]
                                                           ↓
                                                   [AI Summarize] → [Email Digest]
```

---

### Workflow 1.4 — Track and Receive Upwork Job Alerts via WhatsApp and Google Sheets

**Source URL:** https://n8n.io/workflows/9713-track-and-receive-upwork-job-alerts-via-whatsapp-and-google-sheets/  
**Platform:** n8n  
**Complexity:** Medium  
**Setup time:** 2–3 hours  

**Description:**  
Uses RapidAPI's Upwork endpoint (not Apify) to fetch jobs, stores in Google Sheets, and delivers alerts via WhatsApp Business Cloud API. Good for mobile-first teams.

**Step-by-step:**
1. Schedule Trigger — configurable interval
2. HTTP Request → RapidAPI Upwork endpoint — returns job JSON
3. Filter / IF node — applies keyword/budget filters
4. Google Sheets — checks for duplicates; appends new rows (Title, Budget, Category, Link, Description)
5. WhatsApp Business Cloud node — sends formatted message with job details

**Connected tools:** RapidAPI (Upwork Jobs API), Google Sheets, WhatsApp Business Cloud API  

**Architecture:**
```
[Schedule] → [RapidAPI HTTP] → [Filter] → [Sheets Dedup] → [Sheets Append] → [WhatsApp]
```

---

### Workflow 1.5 — Upwork Job Listings Auto-Export to Google Sheets with Apify

**Source URL:** https://n8n.io/workflows/4795-upwork-job-listings-auto-export-to-google-sheets-with-apify/  
**Platform:** n8n  
**Complexity:** Low-Medium  
**Setup time:** 1–2 hours  

**Description:**  
Minimal pipeline: scrapes Upwork via Apify, exports structured data to Google Sheets. No notifications, just data collection. Useful as a data foundation for analytics dashboards.

**Step-by-step:**
1. Schedule or Manual Trigger
2. Apify Run Actor — starts Upwork scraper with target URL/keywords
3. Wait for Completion — polls Apify until run finishes
4. Apify Dataset Fetch — retrieves results array
5. Google Sheets Append — writes each job row (title, budget, skills, description, client info)

**Connected tools:** Apify, Google Sheets  

**Architecture:**
```
[Trigger] → [Apify Start] → [Wait] → [Apify Fetch Dataset] → [Google Sheets Append]
```

---

## 2. n8n: AI Proposal Generation Workflows

### Workflow 2.1 — Automate AI Upwork Proposal Generation with Apify, Google Gemini & Sheets

**Source URL:** https://n8n.io/workflows/8015-automate-ai-upwork-proposal-generation-with-apify-google-gemini-and-sheets/  
**Platform:** n8n  
**Complexity:** High  
**Setup time:** 4–6 hours  

**Description:**  
Full end-to-end pipeline: scrapes Upwork jobs, logs them, then uses Google Gemini to generate customized proposals based on a "Company Knowledge Base" stored in the workflow. Proposals saved back to Google Sheets.

**Step-by-step:**
1. Schedule Trigger — configurable polling interval
2. Apify Upwork Scraper — scrapes jobs matching target keywords/categories
3. Google Sheets Append — logs all new jobs to a central dashboard
4. Loop Over Items — processes each job individually
5. Google Gemini AI node — receives job description + Company Knowledge Base prompt → generates tailored 200–400 word proposal
6. Google Sheets Update — writes generated proposal back to job row

**Connected tools:** Apify, Google Gemini (Vertex AI API), Google Sheets, Gmail (optional notification)  
**Requirements:** Google Cloud account with Vertex AI API enabled; Apify subscription  

**Architecture:**
```
[Schedule] → [Apify Scraper] → [Sheets Log]
                                     ↓
                              [Loop Over Jobs]
                                     ↓
                          [Gemini: Generate Proposal]
                                     ↓
                          [Sheets: Write Proposal]
```

---

### Workflow 2.2 — Automate Personalized Upwork Proposals with GPT-4, Google Docs & Mermaid Diagrams

**Source URL:** https://n8n.io/workflows/6174-automate-personalized-upwork-proposals-with-gpt-4-google-docs-and-mermaid-diagrams/  
**Platform:** n8n  
**Complexity:** Very High  
**Setup time:** 6–8 hours  

**Description:**  
The most comprehensive proposal workflow. Generates not just text proposals but also professional Google Doc presentations with Mermaid architecture diagrams. Designed to achieve "10x application speed."

**Step-by-step:**
1. Manual or Schedule Trigger
2. Job Input — job title, description, and client requirements passed in
3. GPT-4 Chain — generates 3-part proposal: intro, technical approach, timeline
4. Mermaid Diagram Generator — creates visual workflow diagram tailored to client need
5. Google Docs node — assembles all parts into a formatted Google Doc
6. Link returned or emailed to freelancer for review before submission

**Connected tools:** OpenAI GPT-4 (шаблон оригинальный; замените на GPT-4o-mini/claude-sonnet-4-6 при адаптации), Google Docs API, Google Drive, Gmail  

**Architecture:**
```
[Job Input] → [GPT-4: Proposal Text] → [Mermaid: Diagram]
                        ↓                       ↓
                  [Google Docs: Assemble Document]
                               ↓
                        [Email / Return Link]
```

---

### Workflow 2.3 — GPT-4.1 Freelancer.com Job Alert System with Auto Proposal Generator

**Source URL:** https://n8n.io/workflows/9270-gpt-41-freelancercom-job-alert-system-with-auto-proposal-generator/  
**Platform:** n8n  
**Complexity:** High  
**Setup time:** 3–5 hours  

**Description:**  
Targets Freelancer.com (not Upwork). Scans new listings via RSS, filters with AI, generates 150–200 word proposals, and sends them plus job details to Telegram. Also logs everything to Google Sheets.

**Step-by-step:**
1. Schedule Trigger — polling interval (default: every few minutes)
2. RSS Feed Reader — reads Freelancer.com job feed
3. GPT-4.1 Filter — scores job quality, filters scams, vague clients, low-value gigs (0–10 scale)
4. IF: Score >= threshold — only quality jobs pass
5. GPT-4.1 Proposal Generator — writes 150–200 word personalized proposal
6. Telegram node — sends job card + proposal to designated channel
7. Google Sheets — logs job URL, score, proposal, timestamp

**Connected tools:** Freelancer.com RSS, OpenAI GPT-4.1 (оригинальный шаблон; замените на GPT-4o-mini или claude-sonnet-4-6 при адаптации), Telegram Bot API, Google Sheets  

**Architecture:**
```
[Schedule] → [RSS: Freelancer.com] → [GPT-4.1 Score] → [IF: Score OK?]
                                                                ↓ YES
                                                    [GPT-4.1 Proposal] → [Telegram]
                                                                               ↓
                                                                    [Sheets Log]
```

---

### Workflow 2.4 — Score Upwork Jobs and Generate Proposals with Apify, GPT-4o, Google Sheets and Telegram

**Source URL:** https://n8n.io/workflows/12179-score-upwork-jobs-and-generate-proposals-with-apify-gpt-4o-google-sheets-and-telegram/  
**Platform:** n8n  
**Complexity:** High  
**Setup time:** 4–6 hours  

**Description:**  
Combines scraping, intelligent scoring, proposal generation, and Telegram notification in a single pipeline. Runs every 6 hours. Uses GPT-4o for both scoring AND proposal writing.

**Step-by-step:**
1. Schedule Trigger — every 6 hours (configurable)
2. Apify Scraper — fetches Upwork jobs matching criteria
3. Deduplication — filters jobs already seen (stored in Sheets)
4. GPT-4o Scoring — rates each job 1–10 based on relevance, budget, client history
5. IF: Score >= 7 — only high-score jobs proceed
6. GPT-4o Proposal Writer — generates personalized cover letter
7. Google Sheets — logs job + score + proposal
8. Telegram — delivers complete package: job summary, score rationale, proposal draft

**Connected tools:** Apify, OpenAI GPT-4o (замените на GPT-4o-mini или claude-sonnet-4-6 при адаптации), Google Sheets, Telegram Bot API  

**Architecture:**
```
[6h Schedule] → [Apify] → [Dedup Filter] → [GPT-4o Score]
                                                    ↓
                                           [IF: Score ≥ 7]
                                                    ↓ YES
                                         [GPT-4o Proposal] → [Sheets] → [Telegram]
```

---

## 3. n8n: Multi-Platform Freelance Monitoring

### Workflow 3.1 — Automate Job Discovery & AI Proposals Across Upwork, Freelancer, Guru & PPH with OpenRouter

**Source URL:** https://n8n.io/workflows/7782-automate-job-discovery-and-ai-proposals-across-upwork-freelancer-guru-and-pph-with-openrouter/  
**Platform:** n8n  
**Complexity:** Very High  
**Setup time:** 6–10 hours  

**Description:**  
The most comprehensive multi-platform workflow. Monitors 4 freelance platforms simultaneously: Upwork, Freelancer.com, PeoplePerHour, and Guru. Uses OpenRouter (model-agnostic LLM gateway) for proposal generation. Deduplication via Google Sheets. Email notifications.

**Step-by-step:**
1. Schedule Trigger — polls every 5 minutes (configurable per platform)
2. Platform RSS/API Readers — 4 parallel branches:
   - Branch A: Vollna API feed → Upwork jobs
   - Branch B: Freelancer.com RSS
   - Branch C: Guru.com RSS
   - Branch D: PeoplePerHour RSS
3. Merge & Normalize — standardizes fields across platforms
4. Sheets Dedup — checks against seen-jobs sheet per platform
5. Loop Over New Jobs — processes each new job
6. OpenRouter LLM — generates proposal using whichever model is configured (Claude, GPT, Gemini, etc.)
7. Google Sheets Append — logs all data
8. Gmail / Email node — sends proposal summary

**Connected tools:** Vollna (Upwork RSS proxy), Freelancer.com RSS, Guru RSS, PeoplePerHour RSS, OpenRouter API, Google Sheets, Gmail  

**Also available as paid Gumroad package:** https://denorgerald.gumroad.com/l/upwork (includes setup guide)

**Architecture:**
```
[5min Schedule]
      ↓
[Upwork/Vollna] [Freelancer RSS] [Guru RSS] [PPH RSS]
      ↓               ↓              ↓          ↓
              [Merge & Normalize]
                      ↓
              [Sheets Dedup]
                      ↓
           [Loop: Each New Job]
                      ↓
        [OpenRouter: Generate Proposal]
                      ↓
          [Sheets Log] + [Email]
```

---

### Workflow 3.2 — Automate Job Search & Applications with 5 Job Boards & AI Resume Generator

**Source URL:** https://n8n.io/workflows/6927-automate-job-search-and-applications-with-5-job-boards-and-ai-resume-generator/  
**Platform:** n8n  
**Complexity:** Very High  
**Setup time:** 8–12 hours  

**Description:**  
Covers LinkedIn, Indeed, Glassdoor, Upwork, and Adzuna simultaneously. Adds AI-powered resume tailoring — generates a custom resume for each job application, not just a proposal.

**Step-by-step:**
1. Schedule Trigger
2. 5 parallel scrapers (Apify actors for each job board)
3. Merge results, normalize
4. AI Scoring — filters by relevance
5. AI Resume Tailor — rewrites resume sections to match job keywords
6. AI Cover Letter — generates personalized cover letter
7. Output — delivers package to user via email or Notion/Sheets

**Connected tools:** Apify (5 actors), OpenAI, Google Sheets or Notion, Gmail  

**Architecture:**
```
[Schedule] → [LinkedIn] [Indeed] [Glassdoor] [Upwork] [Adzuna]
                            ↓ (merge)
                      [AI Score & Filter]
                            ↓
                 [AI Resume Tailor] + [AI Cover Letter]
                            ↓
                      [Deliver Package]
```

---

## 4. n8n: RSS-Based Job Monitoring

### Workflow 4.1 — Track Upwork Jobs from Vollna RSS with Google Sheets Logging and Slack Alerts

**Source URL:** https://n8n.io/workflows/9020-track-upwork-jobs-from-vollna-rss-with-google-sheets-logging-and-slack-alerts/  
**Platform:** n8n  
**Complexity:** Low-Medium  
**Setup time:** 1–2 hours  

**Description:**  
After Upwork discontinued native RSS in August 2024, Vollna provides a replacement RSS feed. This workflow polls Vollna's RSS, parses job fields, deduplicates, logs to Sheets, and notifies Slack. The simplest production-ready Upwork monitoring workflow.

**Step-by-step:**
1. Schedule Trigger — fires every few minutes
2. RSS Read node — polls `VOLLNA_RSS_URL` (your Vollna feed URL)
3. Filter — skips non-ASCII titles (optional garbage filter)
4. Code node — normalizes fields (title, budget, link, skills, categories, date, description)
5. Sheets Lookup — checks job URL against existing rows
6. Compare node — only new jobs pass
7. Sheets Append — writes new row with all fields
8. Slack Message — posts compact alert to channel

**Configuration variables:** `VOLLNA_RSS_URL`, `GOOGLE_SHEETS_DOC_ID`, `GOOGLE_SHEET_NAME`, `SLACK_CHANNEL_ID`, `EMAIL_TO`  
**Required Google Sheet columns:** TITLE, BUDGET, UPWORK JOB LINK, CATEGORIES, SKILLS, DATE, JOB DESCRIPTION, POSTED  

**Connected tools:** Vollna.com (RSS feed, paid), Google Sheets, Slack  

**Architecture:**
```
[Schedule] → [RSS: Vollna] → [Filter] → [Normalize] → [Sheets Lookup]
                                                              ↓
                                                    [IF: New?] → [Sheets Append] → [Slack]
```

---

### Workflow 4.2 — Scrape RSS Job Posts, Deduplicate with Google Sheets, and Send Telegram Alerts

**Source URL:** https://n8n.io/workflows/13464-scrape-rss-job-posts-deduplicate-with-google-sheets-and-send-telegram-alerts/  
**Platform:** n8n  
**Complexity:** Low  
**Setup time:** 1 hour  

**Description:**  
Generic RSS-to-Telegram pipeline. Works with any job board that provides RSS (Freelancer.com, Guru, PeoplePerHour, Indeed, RemoteOK, etc.). Target roles, locations, and keywords are configurable. Deduplication via Google Sheets. Send alerts with direct apply links.

**Step-by-step:**
1. Schedule Trigger — configurable interval
2. RSS Read — reads any job RSS feed URL
3. Keyword Filter — filters by target role/location/skills
4. Sheets Lookup — checks item GUID against seen-items sheet
5. Sheets Append — records new items
6. Telegram Bot — sends formatted message with job title, description snippet, and direct link

**Connected tools:** Any RSS source, Google Sheets, Telegram Bot API  

**Architecture:**
```
[Schedule] → [RSS Read] → [Keyword Filter] → [Sheets Lookup]
                                                     ↓
                                         [IF: New?] → [Sheets Append] → [Telegram]
```

---

## 5. n8n: Notification Pipelines

### Workflow 5.1 — Automated Upwork Messages Alerts to Slack with Gmail and Google Gemini AI

**Source URL:** https://n8n.io/workflows/6600-automated-upwork-messages-alerts-to-slack-with-gmail-and-google-gemini-ai/  
**Platform:** n8n  
**Complexity:** Medium  
**Setup time:** 2–3 hours  

**Description:**  
Does NOT find new jobs — instead monitors your inbox for Upwork client messages and relays them to Slack instantly. Useful for agencies managing multiple freelancers who need to track client communications.

**Step-by-step:**
1. Gmail Trigger — polls every 3 minutes for unread emails from "via Upwork"
2. Email Parser — two methods available:
   - Method A (Code): JavaScript extracts client name + message from email body
   - Method B (AI, recommended): Google Gemini extracts structured data (client name, message content) from raw email text
3. Slack Message — posts alert to team channel: "New Upwork message from [Client]: [Message preview]"

**Connected tools:** Gmail (OAuth2), Google Gemini, Slack  
**Note:** Requires Upwork Freelancer Plus for email job alerts. Gemini API incurs costs.

**Architecture:**
```
[Gmail Poll: 3min] → [IF: Upwork Email?]
                            ↓ YES
                    [Gemini: Extract Fields]
                            ↓
                    [Slack: Post Alert]
```

---

### Workflow 5.2 — Track Freelance Jobs from Apify and Get Instant WhatsApp Alerts for New Leads

**Source URL:** https://n8n.io/workflows/9941-track-freelance-jobs-from-apify-and-get-instant-whatsapp-alerts-for-new-leads/  
**Platform:** n8n  
**Complexity:** Medium  
**Setup time:** 2–3 hours  

**Description:**  
Platform-agnostic: works for any freelance platform supported by an Apify actor (Upwork, Fiverr, Freelancer, etc.). Tracks results, detects new listings, sends WhatsApp alerts, saves to Sheets.

**Step-by-step:**
1. Schedule or Webhook Trigger
2. Apify Actor — runs platform-specific scraper
3. Apify Dataset Fetch — retrieves results
4. Code node — processes and normalizes data
5. Sheets — deduplication check + append new records
6. WhatsApp Business Cloud — instant alert per new job

**Connected tools:** Apify (any actor), Google Sheets, WhatsApp Business Cloud API  

**Architecture:**
```
[Trigger] → [Apify Actor] → [Fetch Dataset] → [Process & Normalize]
                                                         ↓
                                              [Sheets Dedup + Append]
                                                         ↓
                                              [WhatsApp Alert (per job)]
```

---

### Workflow 5.3 — Upwork Job Aggregator with OpenAI Summaries & Multi-Channel Notifications

**Source URL:** https://n8n.io/workflows/4793-upwork-job-aggregator-with-openai-summaries-and-multi-channel-notifications/  
**Platform:** n8n  
**Complexity:** Medium-High  
**Setup time:** 3–4 hours  

**Description:**  
Aggregates Upwork job postings, generates AI summaries per job, then fans out to multiple notification channels simultaneously (Email + Slack + Telegram).

**Step-by-step:**
1. Schedule Trigger
2. Apify / HTTP — scrapes Upwork jobs
3. OpenAI — generates 2–3 sentence summary per job
4. Fan-out node — sends to 3 parallel channels:
   - Email digest
   - Slack channel message
   - Telegram bot message

**Connected tools:** Apify or HTTP, OpenAI, Gmail, Slack, Telegram  

**Architecture:**
```
[Schedule] → [Apify] → [OpenAI Summarize]
                               ↓
                    ┌──────────┼──────────┐
                  [Email]   [Slack]   [Telegram]
```

---

## 6. n8n: Bid Scoring & Filtering Automations

### Workflow 6.1 — Gmail to Slack: AI-Scored Upwork Job Alerts with OpenRouter

**Source URL:** https://n8n.io/workflows/5761-gmail-to-slack-ai-scored-upwork-job-alerts-with-openrouter/  
**Platform:** n8n (self-hosted only — uses community nodes)  
**Complexity:** High  
**Setup time:** 4–6 hours  

**Description:**  
Reads Upwork job alert emails from Gmail (requires Freelancer Plus subscription), scores each job using AI via OpenRouter (model-agnostic), and only forwards high-scoring jobs to Slack. Respects Upwork ToS as it reads email notifications rather than scraping.

**Step-by-step:**
1. Gmail Poll — every 10 minutes, reads new Upwork job alert emails
2. Email Parser (community node) — extracts job title, description snippet, metadata from email body
3. OpenRouter LLM — scores job 1–10 based on your profile/preferences prompt
4. IF: Score >= threshold — only strong matches proceed
5. Slack — posts job card with AI score + reasoning + apply link

**Connected tools:** Gmail (OAuth2), OpenRouter API, Slack  
**Important:** Works from email body data only (not full job listing). Against Upwork ToS to scrape full listings.  

**Architecture:**
```
[Gmail: 10min] → [Parse Email] → [OpenRouter: Score 1-10]
                                           ↓
                                  [IF: Score ≥ 7]
                                           ↓ YES
                                   [Slack: Job Card + Score]
```

---

### Workflow 6.2 — Indeed Job Scraper with AI Filtering & Company Research Using Apify and Tavily

**Source URL:** https://n8n.io/workflows/6076-indeed-job-scraper-with-ai-filtering-and-company-research-using-apify-and-tavily/  
**Platform:** n8n  
**Complexity:** High  
**Setup time:** 4–5 hours  

**Description:**  
Adapts to freelance use: scrapes Indeed (or other boards via Apify), performs AI filtering, then automatically researches the hiring company using Tavily web search API. Delivers a "job intelligence package" per lead.

**Step-by-step:**
1. Schedule Trigger
2. Apify Actor — scrapes Indeed job listings
3. AI Filter — removes irrelevant jobs
4. Tavily Research — for each job, searches web for company info (size, tech stack, recent news)
5. AI Summary — combines job description + company research into briefing doc
6. Notification — email or Slack with complete intelligence package

**Connected tools:** Apify, Tavily Search API, OpenAI/Anthropic, Gmail or Slack  

**Architecture:**
```
[Schedule] → [Apify: Indeed] → [AI Filter]
                                      ↓
                              [Loop: Each Job]
                                      ↓
                         [Tavily: Company Research]
                                      ↓
                         [AI: Intelligence Brief]
                                      ↓
                         [Email/Slack Delivery]
```

---

## 7. n8n: Apify + n8n Scraping Combos

### Workflow 7.1 — Scrape Upwork Job Listings & Generate Daily Email Reports with Apify & Google Sheets

**Source URL:** https://n8n.io/workflows/6028-scrape-upwork-job-listings-and-generate-daily-email-reports-with-apify-and-google-sheets/  
**Platform:** n8n  
**Complexity:** Medium  
**Setup time:** 2–3 hours  

**Description:**  
The most commonly referenced Apify+n8n combo. Runs daily, scrapes Upwork, filters last 24 hours, deduplicates, stores in daily sheets, and emails a formatted HTML report.

**Step-by-step:**
1. Daily Schedule Trigger — configurable time
2. Apify Run Actor — starts Upwork scraper actor
3. Wait node — polls until Apify run completes
4. Apify Fetch Dataset — retrieves results array
5. Code node — filters jobs posted in last 24h; removes duplicates by title+description match
6. Google Sheets: Save to Daily Sheet — appends to YYYY-MM-DD tab
7. Google Sheets: Update Summary Tab — writes total count
8. Gmail — generates and sends HTML email report

**Connected tools:** Apify (upwork-scraper actor), Google Sheets, Gmail  
**Community discussion:** https://community.n8n.io/t/i-automated-upwork-job-scraping-using-n8n-apify-full-workflow-with-google-sheets-output/218092  
**Third-party guide:** https://edgelancer.com/blogs/scrape-upwork-job-listings-generate-daily-email-report-with-apify-and-google-sheets-guide  

**Architecture:**
```
[Daily Trigger] → [Apify: Start] → [Wait: Poll Complete]
                                           ↓
                              [Apify: Fetch Dataset]
                                           ↓
                       [Filter: Last 24h + Dedup]
                                           ↓
                  [Sheets: Daily Tab] + [Sheets: Summary]
                                           ↓
                              [Gmail: HTML Report]
```

---

### Workflow 7.2 — Automated Job Market Tracker: Upwork Scraper to Google Sheets Workflow

**Source URL:** https://n8n.io/workflows/4734-automated-job-market-tracker-upwork-scraper-to-google-sheets-workflow/  
**Platform:** n8n  
**Complexity:** Low-Medium  
**Setup time:** 1–2 hours  

**Description:**  
Lightweight market research tool. Tracks Upwork job volume by category over time for competitive analysis. No notifications — pure data collection for analytics. Ideal for B2B marketing analytics companies monitoring freelance market demand signals.

**Step-by-step:**
1. Schedule Trigger — daily or weekly
2. Apify — scrapes multiple Upwork category URLs
3. Process & Normalize — extracts job count, average budget, top skills
4. Google Sheets Append — time-series data: date, category, count, avg budget

**Connected tools:** Apify, Google Sheets  

**Architecture:**
```
[Schedule] → [Apify: Multi-URL] → [Normalize Stats] → [Sheets: Time Series]
```

---

## 8. Make.com: Freelance Automation Scenarios

### Workflow 8.1 — Make.com + Upwork Community Integration (Webhook-Based)

**Source URL:** https://www.make.com/en/integrations/upwork-community  
**Platform:** Make.com  
**Complexity:** Medium  
**Setup time:** 2–4 hours  

**Description:**  
Upwork's Make.com integration is community-maintained (not official). It uses Upwork's OAuth API and webhooks. Primary use case: trigger Make.com scenarios when Upwork events occur (new message, contract started, milestone paid).

**Available triggers/actions:**
- Watch Messages (trigger)
- Watch Contract Events (trigger)
- Search Jobs (action — uses Upwork API job search)
- Create Message (action)

**Typical scenario flow:**
1. Watch New Upwork Message (trigger)
2. Parse message content
3. Router — branch by message type (new invite, client reply, etc.)
4. Slack Notification (action)
5. Google Sheets Append (action)

**Connected tools:** Upwork API, Slack, Google Sheets, Gmail  
**Note:** Community module, not officially supported by Make.com or Upwork. Can break on API changes.  

**Architecture:**
```
[Upwork: New Message] → [Router]
                             ↓ Invite → [Sheets Log] → [Slack Alert]
                             ↓ Reply  → [Sheets Update] → [Email]
```

---

### Workflow 8.2 — Make.com + Browse.ai: Upwork Job Monitoring

**Source URL:** https://www.browse.ai/automate/upwork-make-com  
**Platform:** Make.com + Browse.ai  
**Complexity:** Medium  
**Setup time:** 2–3 hours  

**Description:**  
Browse.ai is a no-code web scraper. This integration connects Browse.ai's Upwork monitors to Make.com scenarios. Browse.ai crawls Upwork search pages on schedule, detects new listings, and sends webhook to Make.com.

**Step-by-step:**
1. Browse.ai — configured to monitor Upwork search URL for new rows
2. Browse.ai Webhook — fires when new job detected
3. Make.com Webhook Trigger — receives job data
4. Router / Filter — applies budget/keyword filters
5. Slack or Email — notification
6. Google Sheets or Airtable — logging

**Connected tools:** Browse.ai (paid), Make.com, Slack/Email, Sheets/Airtable  

**Architecture:**
```
[Browse.ai: Monitor Upwork] → [Webhook] → [Make.com Scenario]
                                                    ↓
                                          [Filter + Route]
                                                    ↓
                                     [Slack] + [Sheets Log]
```

---

## 9. Zapier: Freelance Job Zaps

### Workflow 9.1 — Zapier + Vollna: Upwork Job Alerts to Any App

**Source URL:** https://www.vollna.com/freelance-zapier-jobs  
**Reference:** https://ubah484.hashnode.dev/boost-your-freelance-career-use-zapier-to-automate-upwork-job-searches  
**Platform:** Zapier + Vollna  
**Complexity:** Low  
**Setup time:** 30–60 minutes  

**Description:**  
Vollna provides Zapier integration so you can route Upwork job alerts (from Vollna's monitoring engine) to any app Zapier supports. Simplest possible setup for non-technical users.

**Step-by-step:**
1. Vollna — configured with your job search criteria and connected to Zapier via webhook
2. Zapier: Webhook Trigger — receives job data from Vollna
3. Zapier: Action — your choice:
   - "Send Slack Message"
   - "Create Trello Card"
   - "Add Row to Google Sheets"
   - "Send Gmail"
   - "Create HubSpot Contact"
   - Etc. (3000+ apps)

**Connected tools:** Vollna (paid), Zapier (paid), any target app  

**Architecture:**
```
[Vollna Engine: New Job Found] → [Zapier Webhook Trigger] → [Your App Action]
```

---

### Workflow 9.2 — Zapier + Upwork API: Job Automation Zap

**Source URL:** https://zapier.com/shared/upwork-job-automation-zap/a912d4f03d56e0310a8a04140dab4bbfce6adf50  
**Platform:** Zapier  
**Complexity:** Low-Medium  
**Setup time:** 1 hour  

**Description:**  
Shared Zapier template that triggers on Upwork events (new message, new contract) and routes to Slack or email. Limited to actions that Upwork's official Zapier integration supports.

**Available Upwork triggers in Zapier:**
- New Message in Room
- New Contract
- New Offer
- New Job Application

**Typical flow:**
1. Upwork: New Message in Room (trigger)
2. Zapier: Filter by keyword
3. Slack: Send channel message

**Connected tools:** Upwork (official Zapier app), Slack, Gmail  
**Note:** Upwork's Zapier integration is primarily for message/contract events, NOT job discovery.  

**Architecture:**
```
[Upwork: New Message] → [Filter] → [Slack Message]
```

---

## 10. CRM Integration for Freelance Leads

### Workflow 10.1 — n8n: Upwork Job Lead → HubSpot CRM Pipeline

**Source URL:** https://n8n.io/supercharge-your-crm/ (generic CRM automation page)  
**Reference:** https://n8n.expert/workflows/hubspot-crm-sales-process-specialist-services/  
**Platform:** n8n  
**Complexity:** High  
**Setup time:** 5–8 hours  
**Note:** This is a pattern/architecture rather than a single published template. Assembled from n8n's HubSpot integration + Upwork scraping workflows.

**Description:**  
Extends any Upwork monitoring workflow by routing high-score jobs into HubSpot as Deals or Contacts, enabling CRM-based follow-up, pipeline tracking, and sales analytics.

**Step-by-step:**
1. Upwork Job Found (from any monitoring workflow above)
2. AI Score — only qualified leads pass
3. HubSpot: Search Contact — check if company/client already in CRM
4. IF: New Contact → HubSpot: Create Contact (with company info, budget, job URL)
5. IF: Existing Contact → HubSpot: Update Contact (add new opportunity)
6. HubSpot: Create Deal — pipeline stage "New Lead", amount = job budget
7. HubSpot: Create Task — "Review and respond to Upwork job [title]"
8. Slack Alert — team notification

**Connected tools:** n8n, HubSpot (API key), Slack  

**Architecture:**
```
[Upwork Job Detected] → [AI Score ≥ 7] → [HubSpot: Find Contact]
                                                    ↓
                                    [NEW] → [Create Contact + Deal]
                                    [EXISTS] → [Update + New Deal]
                                                    ↓
                                         [Create Task] → [Slack]
```

---

### Workflow 10.2 — Vollna → Zapier → Salesforce / Pipedrive / Monday

**Source URL:** https://www.vollna.com/integrations  
**Platform:** Vollna + Zapier/Webhooks  
**Complexity:** Low-Medium  
**Setup time:** 1–2 hours  

**Description:**  
Vollna natively integrates with project management and CRM tools including ClickUp, Monday.com, Jira, Asana, Trello, Salesforce. When a new job is found, it can automatically create a task/card/deal in your CRM.

**Available native Vollna integrations:**
- ClickUp — create task per job
- Monday.com — create item per job
- Jira — create issue per job
- Asana — create task per job
- Trello — create card per job
- Salesforce — create lead per job
- Slack — notification
- Email — notification
- Telegram — notification
- Webhooks — custom destinations (n8n, Make.com, Zapier)

**Architecture:**
```
[Vollna: Job Match Found] → [Native Integration] → [CRM/PM Tool]
         or
[Vollna: Job Match Found] → [Webhook] → [n8n/Make/Zapier] → [Any CRM]
```

---

## 11. Russian Market: FL.ru & Kwork Monitoring Bots

### Workflow 11.1 — FBot (fbot.pro): FL.ru, Kwork, Weblancer Telegram Bot

**Source URL:** https://fbot.pro/ and https://fbot.pro/telegram-bot  
**Platform:** Dedicated SaaS Telegram Bot  
**Complexity:** Very Low (SaaS, no-code)  
**Setup time:** 10–30 minutes  

**Description:**  
Specialized monitoring bot for Russian freelance exchanges: FL.ru, Kwork, Weblancer, Freelancehunt. Monitors platforms 24/7, sends instant Telegram notifications for new projects, and includes auto-response functionality (writes to client within 3 minutes of posting).

**Features:**
- Monitors FL.ru, Kwork, Weblancer, Freelancehunt
- Instant Telegram notifications per new project
- Keyword and category filters
- Budget filters
- Unlimited auto-responses (sends pre-configured response template to client)
- Authorization through Kwork account directly in Telegram
- Response time: < 3 minutes from project publication

**Step-by-step:**
1. Register on fbot.pro
2. Connect your Telegram account
3. Configure filters: keywords, categories, minimum budget
4. (Optional) Set up auto-response template
5. Receive alerts in Telegram, bot auto-responds on Kwork/FL.ru

**Connected tools:** FL.ru API, Kwork, Weblancer, Telegram Bot API  
**Pricing:** Freemium with paid tiers for auto-response  

**Architecture:**
```
[FL.ru / Kwork / Weblancer: New Project] → [FBot Engine]
                                                    ↓
                                         [Filter: Keywords, Budget]
                                                    ↓
                              [Telegram Alert] + [Auto-Response to Client]
```

---

### Workflow 11.2 — Freelance Bot (fl-bot.ru): FL.ru & Kwork Aggregator

**Source URL:** https://fl-bot.ru/  
**Platform:** Dedicated SaaS Telegram Bot  
**Complexity:** Very Low  
**Setup time:** 5–15 minutes  

**Description:**  
Simpler bot focused on FL.ru and Kwork. Provides instant order notifications with pre-built response templates for common freelance specialties (web development, design, copywriting, video editing).

**Features:**
- Monitors FL.ru, Kwork
- Instant Telegram notifications
- Ready-made response templates by specialty
- 24/7 monitoring
- Personal settings per specialty

**Architecture:**
```
[FL.ru / Kwork: New Order] → [fl-bot.ru Engine] → [Telegram Alert + Template Response]
```

---

### Workflow 11.3 — KworkHunterBot: Telegram Bot for Kwork

**Source URL:** https://dtf.ru/software/4036976-kworkhunterbot-telegram-bot-dlya-frilanserov-na-kwork  
**Platform:** Telegram Bot (GitHub project)  
**Complexity:** Low (open source, self-hosted)  
**Setup time:** 1–2 hours for self-hosting  

**Description:**  
Open-source Telegram bot specifically for Kwork. Tracks new projects by selected categories, provides instant notifications with links. Requires Kwork authorization directly in Telegram.

**Features:**
- Category-based filtering (select from Kwork's category tree)
- Instant Telegram alerts per new project
- Authorization via Kwork credentials in Telegram
- Self-hosted — full control

**Architecture:**
```
[Kwork: New Project] → [KworkHunterBot Scraper] → [Filter: Categories] → [Telegram]
```

---

### Workflow 11.4 — Freelance Job Notifier (GitHub: hoosnick/freelance-job-notifier)

**Source URL:** https://github.com/hoosnick/freelance-job-notifier  
**Platform:** Python + Telegram Bot (self-hosted)  
**Complexity:** Medium (requires Python + hosting)  
**Setup time:** 2–4 hours  

**Description:**  
Open-source Python bot for monitoring multiple freelance exchanges including Russian-language platforms. Sends Telegram notifications for new jobs matching configured criteria.

**Architecture:**
```
[Scheduler] → [Platform Scrapers] → [Keyword Filter] → [Telegram Bot API]
```

---

## 12. SaaS Auto-Bid Platforms (Agency-Grade)

### Platform 12.1 — GigRadar

**URL:** https://gigradar.io/  
**Type:** Dedicated Upwork automation SaaS  
**Target users:** Upwork agencies  
**Pricing:** ~$208–$470/month (pricing not publicly listed)  

**Key features:**
- Sardor AI engine — monitors Upwork job feed in real time
- Auto-submits proposals within 15 minutes of job posting
- AI-personalized cover letters (not templates)
- Anti-spam system — ML-based filtering of scam/fake posts
- Built-in CRM (GigRadar CRM) — unifies chats, automates first replies, tracks deals
- Analytics: Revenue Per Proposal (RPP) tracking
- Performance: 500+ agencies, $20M+ annual revenue attributed to tool users

**Architecture:**
```
[Upwork Job Feed: Real-time] → [GigRadar AI: Score + Filter]
                                           ↓
                              [AI: Generate Personalized Proposal]
                                           ↓
                              [Auto-Submit via Upwork API] (within 15 min)
                                           ↓
                              [CRM: Track Deal + Analytics]
```

**Risk note:** Auto-bidding violates Upwork ToS; GigRadar claims no bans among clients.

---

### Platform 12.2 — GetMany

**URL:** https://getmany.com/  
**Type:** Dedicated Upwork automation SaaS  
**Target users:** Upwork agencies  

**Key features:**
- Smart job filtering — eliminates up to 80% irrelevant postings
- AI proposal generation — 8–30% reply rates reported
- 24/7 automated bidding — average response time < 10 minutes
- REST API — integrate with external CRM/tools (20 req/min rate limit, Bearer token auth)
- Analytics dashboard — proposal performance tracking
- Team workflow support

**Architecture:**
```
[Upwork: Continuous Feed] → [GetMany: Smart Filter]
                                      ↓
                         [AI: Proposal Generation]
                                      ↓
                         [Auto-Submit] + [Analytics]
```

---

### Platform 12.3 — Vollna

**URL:** https://www.vollna.com/  
**Type:** Hybrid — job alerting SaaS + RSS provider + auto-bidding  
**Target users:** Individual freelancers + small agencies  

**Key features:**
- Provides Upwork RSS feed replacement (post-August 2024 discontinuation)
- Advanced filters (keywords, budget, client history, job type)
- Integrations: Zapier, webhooks, Slack, Telegram, Email, ClickUp, Monday, Jira, Asana, Trello, Salesforce
- Auto-bidding module (AI proposals)
- Job qualification scoring
- Freemium pricing with trial

**Architecture:**
```
[Upwork: Job Listings] → [Vollna Engine: Filter + Score]
                                    ↓
                    [RSS Feed] + [Direct Integrations]
                          ↓               ↓
                   [n8n/Zapier]      [Slack/Telegram/CRM]
```

---

### Platform 12.4 — UpHunt

**URL:** https://uphunt.io/  
**Type:** Upwork job alerting + auto-apply SaaS  
**Target users:** Individual freelancers  
**Pricing:** Free (commission-based), $9/month Basic, $89/month Auto-apply  

**Key features:**
- Sub-30-second job alerts
- AI scoring 1–10 per job with reasoning ("why this scored 8")
- Delivery channels: Slack, Telegram, webhook
- Webhook output → pipe jobs to CRM, spreadsheet, Zapier
- Auto-Apply API ($89/mo) — submits proposals automatically
- Supports n8n and Make.com integration via webhook

**Architecture:**
```
[Upwork: New Job] → [UpHunt: AI Score 1-10]
                           ↓
               [Slack / Telegram / Webhook]
                           ↓ (webhook)
              [n8n / Make.com / Zapier: Custom Flow]
```

---

## 13. Open-Source GitHub Projects

| Project | URL | Language | Description |
|---------|-----|----------|-------------|
| Upwork-Job-Scraper (calebmwelsh) | https://github.com/calebmwelsh/Upwork-Job-Scraper | Python + Playwright | Scrapes Upwork jobs, exports CSV/JSON |
| UpworkScraper (roperi) | https://github.com/roperi/UpworkScraper | Python + Selenium | Scrapes Best Matches, extracts full job details |
| Upwork-AI-jobs-applier (kaymen99) | https://github.com/kaymen99/Upwork-AI-jobs-applier | Python | AI agents: find jobs, write cover letters, interview prep |
| Upwork-Auto-Jobs-Applier (AIXerum) | https://github.com/AIXerum/Upwork-Auto-Jobs-Applier-using-AI | Python | UpworkScribe AI — automated application pipeline |
| Upwork-Job-Scraper (asaniczka) | https://github.com/asaniczka/Upwork-Job-Scraper | Python | Real-time updates + archiving of all Upwork jobs |
| Upwork-Job-Scraper (richardadonnell) | https://github.com/richardadonnell/Upwork-Job-Scraper | JavaScript | Webhook integration for real-time notifications |
| freelance-job-notifier (hoosnick) | https://github.com/hoosnick/freelance-job-notifier | Python | Multi-platform Telegram notifier (incl. Russian platforms) |
| n8n workflows catalog | https://github.com/enescingoz/awesome-n8n-templates | — | 280+ n8n templates including freelance workflows |
| n8n workflows xyz | https://github.com/nusquama/n8nworkflows.xyz | — | Community-curated n8n workflow catalog |

---

## 14. Apify Actors for Upwork Scraping

Key Apify actors that power most n8n workflows listed above:

| Actor | URL | Cost | Notes |
|-------|-----|------|-------|
| Upwork Job Scraper (upwork-vibe) | https://apify.com/upwork-vibe/upwork-scraper | ~$25/mo for ~7k jobs | Most popular; bypasses captchas; no auth cookie needed |
| Upwork Job Scraper (neatrat) | https://apify.com/neatrat/upwork-job-scraper | Free tier available | Scrapes by keyword, exports title/budget/hourly rate/skills |
| Upwork Scraper (thirdwatch) | https://apify.com/thirdwatch/upwork-jobs-scraper | Free tier | Full job details + budget + client info API |
| Upwork Jobs Scraper (getdataforme) | https://apify.com/getdataforme/upwork-actor | Paid | Structured freelance job data |
| Upwork Scraper (sovereigntaylor) | https://apify.com/sovereigntaylor/upwork-scraper | Free tier | Extracts jobs, freelancers & rates |
| n8n Workflow Template Scraper | https://apify.com/muhammetakkurtt/n8n-scraper | Free | Scrapes n8n template gallery itself |

**Free tier:** Apify gives $5 free compute/month, sufficient for ~500–1000 Upwork jobs/month testing.

---

## Quick Comparison Table

| # | Name | Platform | Category | AI? | Notification | Complexity | Setup Time | URL |
|---|------|----------|----------|-----|--------------|------------|------------|-----|
| 1 | Upwork Alerts: Airtable + Slack | n8n | Monitoring | No | Slack | Medium | 2–3h | [link](https://n8n.io/workflows/3125) |
| 2 | Upwork Alerts: MongoDB + Slack | n8n | Monitoring | No | Slack | Medium-High | 3–4h | [link](https://n8n.io/workflows/2834) |
| 3 | Upwork Aggregator + Email Digest | n8n | Monitoring | Yes (summary) | Email | Medium | 2h | [link](https://n8n.io/workflows/4733) |
| 4 | Upwork Alerts: WhatsApp + Sheets | n8n | Monitoring | No | WhatsApp | Medium | 2–3h | [link](https://n8n.io/workflows/9713) |
| 5 | Upwork Auto-Export to Sheets | n8n | Data | No | None | Low | 1–2h | [link](https://n8n.io/workflows/4795) |
| 6 | AI Proposal: Apify + Gemini + Sheets | n8n | Proposals | Yes (Gemini) | None | High | 4–6h | [link](https://n8n.io/workflows/8015) |
| 7 | AI Proposal: GPT-4 + Google Docs | n8n | Proposals | Yes (GPT-4) | Email | Very High | 6–8h | [link](https://n8n.io/workflows/6174) |
| 8 | Freelancer.com: GPT-4.1 + Telegram | n8n | Proposals | Yes (GPT-4.1) | Telegram | High | 3–5h | [link](https://n8n.io/workflows/9270) |
| 9 | Score + Proposals: Apify+GPT-4o+TG | n8n | Scoring+Proposals | Yes (GPT-4o) | Telegram | High | 4–6h | [link](https://n8n.io/workflows/12179) |
| 10 | 4-Platform: Upwork+FLancer+Guru+PPH | n8n | Multi-platform | Yes (OpenRouter) | Email | Very High | 6–10h | [link](https://n8n.io/workflows/7782) |
| 11 | Vollna RSS + Sheets + Slack | n8n | RSS Monitor | No | Slack | Low | 1–2h | [link](https://n8n.io/workflows/9020) |
| 12 | RSS Dedup + Telegram | n8n | RSS Monitor | No | Telegram | Low | 1h | [link](https://n8n.io/workflows/13464) |
| 13 | Upwork Messages → Slack + Gemini | n8n | Client Comms | Yes (Gemini) | Slack | Medium | 2–3h | [link](https://n8n.io/workflows/6600) |
| 14 | Gmail → Slack: AI Scored Alerts | n8n | Scoring | Yes (OpenRouter) | Slack | High | 4–6h | [link](https://n8n.io/workflows/5761) |
| 15 | Daily Email Report: Apify + Sheets | n8n | Reporting | No | Email | Medium | 2–3h | [link](https://n8n.io/workflows/6028) |
| 16 | Make.com + Upwork Community | Make.com | Monitoring | No | Slack/Sheets | Medium | 2–4h | [link](https://www.make.com/en/integrations/upwork-community) |
| 17 | Zapier + Vollna | Zapier | Monitoring | No | Any app | Low | 0.5–1h | [link](https://www.vollna.com/freelance-zapier-jobs) |
| 18 | FBot: FL.ru + Kwork Telegram | SaaS Bot | RU Market | No | Telegram | Very Low | 15min | [link](https://fbot.pro/) |
| 19 | GigRadar: Agency Auto-Bid | SaaS | Auto-Bid | Yes | Internal | N/A (SaaS) | Onboarding | [link](https://gigradar.io/) |
| 20 | Vollna: RSS + Integrations | SaaS | Hybrid | Yes (proposals) | Multi | N/A (SaaS) | Trial setup | [link](https://www.vollna.com/) |

---

## Recommended Stack for B2B Marketing Analytics Company

**Goal:** Monitor Upwork (and Freelancer.com) for new B2B marketing/analytics projects, score leads, generate proposals, track in CRM.

**Recommended architecture:**

```
[Vollna RSS] (Upwork proxy, ~$30/mo)
        ↓
[n8n: Workflow 9020 base]
        ↓
[GPT-4.1 or Gemini: Score 1-10 per job]
        ↓
[IF: Score ≥ 7]
        ├─ [Telegram: Instant alert]
        ├─ [Google Sheets: Log]
        ├─ [GPT-4.1: Generate proposal draft]
        └─ [HubSpot: Create Deal / ClickUp: Create Task]
```

**Monthly cost estimate:**
- n8n Cloud: $24/mo (Starter) or self-hosted (free)
- Vollna: ~$30–50/mo
- Apify: $25/mo for high volume (or use Vollna RSS instead)
- OpenAI/Gemini API: $5–20/mo depending on volume
- HubSpot: Free tier sufficient for lead tracking

**Total: ~$85–120/mo** for fully automated multi-platform monitoring + scoring + proposal drafts + CRM logging.

---

## Key Constraints & Legal Notes

1. **Upwork ToS:** Automated bidding is explicitly prohibited. Auto-submit tools (GigRadar, GetMany, UpHunt auto-apply) risk account bans. Safe use: monitoring + draft generation only; human submits.
2. **Upwork RSS discontinued:** August 2024. Use Vollna RSS proxy or Apify scraping instead.
3. **Apify cost:** Scales with volume. For 7,000+ jobs/month, budget ~$25/mo.
4. **Fiverr:** No public API, no official RSS. Automation is limited to manual scraping (Apify actors exist but fragile) or Browse.ai monitoring.
5. **FL.ru/Kwork:** Best served by specialized Russian-market bots (FBot, fl-bot.ru) rather than generic n8n workflows.
6. **Rate limits:** Upwork API has strict rate limits. High-frequency polling may require Apify's rotating proxy setup.

---

*Sources: n8n.io workflow library, Apify actor marketplace, Vollna.com, GigRadar blog, GetMany blog, UpHunt blog, fbot.pro, fl-bot.ru, GitHub open-source projects, Make.com community, Zapier integration library.*
