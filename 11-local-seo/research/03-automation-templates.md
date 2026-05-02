# Local SEO Automation Templates & Workflows

**Research scope:** B2B marketing analytics company — fully automated local SEO management  
**Platforms covered:** n8n, Make.com (Integromat), Zapier, Pabbly Connect  
**Target directories:** Google Business Profile, Yandex Business, 2GIS  
**Date:** 2026-04

---

## Table of Contents

1. [Summary Matrix](#summary-matrix)
2. [n8n Workflows — Google Business Profile](#n8n-workflows--google-business-profile)
   - [WF-01: AI-Powered GBP Posts (GPT-4 + DALL-E + Google Sheets)](#wf-01-ai-powered-gbp-posts-gpt-4--dalle--google-sheets)
   - [WF-02: GBP Review Monitor with AI Responses + Slack + Sheets](#wf-02-gbp-review-monitor-with-ai-responses--slack--sheets)
   - [WF-03: Google My Business Responses with Gemini AI + Sheets Tracking](#wf-03-google-my-business-responses-with-gemini-ai--sheets-tracking)
3. [n8n Workflows — Google Maps Monitoring](#n8n-workflows--google-maps-monitoring)
   - [WF-04: Monitor & Respond to Google Maps Reviews (Apify + AI + Slack)](#wf-04-monitor--respond-to-google-maps-reviews-apify--ai--slack)
   - [WF-05: AI-Powered Google Maps Business Scraper + Sheets](#wf-05-ai-powered-google-maps-business-scraper--sheets)
4. [n8n Workflows — Local Rank Tracking](#n8n-workflows--local-rank-tracking)
   - [WF-06: SEO Keyword Rankings Monitor (LLaMA + Apify SERP)](#wf-06-seo-keyword-rankings-monitor-llama--apify-serp)
   - [WF-07: Daily SEO Rankings Tracker (DataForSEO + Google Sheets)](#wf-07-daily-seo-rankings-tracker-dataforseo--google-sheets)
   - [WF-08: SERP Rank Drop Alerts (SERP API + Slack)](#wf-08-serp-rank-drop-alerts-serp-api--slack)
5. [n8n Workflows — Review Request Automation](#n8n-workflows--review-request-automation)
   - [WF-09: Post-Service Review Request (WhatsApp + CRM Trigger)](#wf-09-post-service-review-request-whatsapp--crm-trigger)
   - [WF-10: Product Review Monitoring (Decodo + Gemini + Telegram)](#wf-10-product-review-monitoring-decodo--gemini--telegram)
6. [Make.com Scenarios — Google Business Profile](#makecom-scenarios--google-business-profile)
   - [WF-11: Auto-Reply GBP Reviews by Rating (Make.com)](#wf-11-auto-reply-gbp-reviews-by-rating-makecom)
   - [WF-12: AI Agent for Google My Business (Make.com + ChatGPT)](#wf-12-ai-agent-for-google-my-business-makecom--chatgpt)
7. [Zapier Workflows — GBP Automation](#zapier-workflows--gbp-automation)
   - [WF-13: Zapier GBP Review → AI Response (ChatGPT/Gemini)](#wf-13-zapier-gbp-review--ai-response-chatgptgemini)
8. [Pabbly Connect Workflows](#pabbly-connect-workflows)
   - [WF-14: Pabbly GBP Review → ChatGPT → Auto-Reply + Sheets Log](#wf-14-pabbly-gbp-review--chatgpt--auto-reply--sheets-log)
9. [NAP Consistency & Citation Automation](#nap-consistency--citation-automation)
   - [WF-15: Apify Citation Checker AI (NAP Audit Across 36+ Directories)](#wf-15-apify-citation-checker-ai-nap-audit-across-36-directories)
10. [Yandex Business & 2GIS Automation](#yandex-business--2gis-automation)
11. [Community Nodes & Integrations for Local SEO](#community-nodes--integrations-for-local-seo)
12. [Architecture Diagrams](#architecture-diagrams)
13. [Setup Priority Guide](#setup-priority-guide)

---

## Summary Matrix

| ID | Name | Platform | Complexity | Setup Time | Primary Use Case |
|----|------|----------|------------|------------|-----------------|
| WF-01 | GBP Posts (GPT-4o + DALL-E 3) | n8n | Medium | 2-3h | Content publishing |
| WF-02 | GBP Review Monitor + AI + Slack | n8n | Medium | 2-4h | Review management |
| WF-03 | GMB Gemini AI Responses + Sheets | n8n | Medium | 2h | Review responses |
| WF-04 | Google Maps Reviews (Apify + AI) | n8n | High | 3-5h | Maps monitoring |
| WF-05 | Google Maps Business Scraper | n8n | Medium | 1-2h | Competitor/NAP audit |
| WF-06 | SERP Rank Monitor (LLaMA + Apify) | n8n | High | 4-6h | Rank tracking |
| WF-07 | Daily Rankings (DataForSEO) | n8n | Low | 1-2h | Rank tracking |
| WF-08 | SERP Drop Alerts (SERP API + Slack) | n8n | Low | 1h | Alerting |
| WF-09 | Review Request (WhatsApp + CRM) | n8n | Medium | 2-3h | Review generation |
| WF-10 | Product Review Sentiment (Decodo) | n8n | High | 3-4h | Review analytics |
| WF-11 | Auto-Reply GBP by Rating | Make.com | Low | 30min | Review responses |
| WF-12 | AI Agent for GMB | Make.com | Medium | 2-3h | Full GBP management |
| WF-13 | Zapier GBP → AI Response | Zapier | Low | 30min | Review responses |
| WF-14 | Pabbly GBP → ChatGPT → Reply | Pabbly | Low | 45min | Review responses |
| WF-15 | Citation Checker AI (NAP Audit) | Apify | Medium | 1-2h | NAP consistency |

---

## n8n Workflows — Google Business Profile

### WF-01: AI-Powered GBP Posts (GPT-4o + DALL-E + Google Sheets)

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/6165-automate-google-business-profile-posts-with-gpt-4-dalle-and-google-sheets/  
**Complexity:** Medium  
**Setup Time:** 2-3 hours  

**Description:**  
Reads a content topic queue from Google Sheets, generates SEO-optimized post text via GPT-4o (or Claude Haiku 4.5 for Russian-language posts), creates an accompanying image via DALL-E 3, then publishes the complete post directly to Google Business Profile. Marks each row as "published" in the sheet to prevent duplicates on subsequent runs.

**Step-by-step flow:**

```
1. Schedule Trigger (daily/weekly)
   └─> Google Sheets: Read rows where Status != "published"
       └─> IF node: any unpublished topics?
           └─> OpenAI (GPT-4o): Generate SEO post description from topic
               └─> OpenAI (DALL-E 3): Generate post image from topic
                   └─> Google Business Profile: Create Post
                       └─> Google Sheets: Update row Status = "published"
```

**Connected tools:**
- Google Sheets (topic queue + status tracker)
- OpenAI GPT-4o (content generation; or Claude Haiku 4.5 for Russian)
- OpenAI DALL-E 3 (image generation)
- Google Business Profile node (native n8n)

**Prerequisites:**
- Google Business Profile API quota must be manually requested from Google (default quota = 0)
- Google Cloud OAuth credentials
- OpenAI API key

**Architecture:**

```
[Google Sheets]
 (topic queue)
      |
      v
[n8n Schedule Trigger]
      |
      v
[Read Unpublished Rows]
      |
      v
[GPT-4o: Write SEO Post]
      |
      v
[DALL-E 3: Generate Image]
      |
      v
[GBP: Publish Post]
      |
      v
[Sheets: Mark Published]
```

**Notes:** Requires manual GBP API quota approval. Ideal for multi-location businesses maintaining consistent posting cadence.

---

### WF-02: GBP Review Monitor with AI Responses + Slack + Sheets

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/6590-automate-google-business-reviews-with-ai-responses-slack-alerts-and-sheets-logging/  
**Complexity:** Medium  
**Setup Time:** 2-4 hours  

**Description:**  
Polls Google Business Profile for new reviews on a schedule. For each new review, generates a personalized AI response based on rating and content, sends differentiated Slack alerts (urgent channel for 1-3 stars, wins channel for 4-5 stars), and logs all data to Google Sheets. Does not auto-post the reply — outputs a draft for human approval or can be extended to auto-reply.

**Step-by-step flow:**

```
1. Schedule Trigger (every 30min / 1hr)
   └─> GBP Node: List Reviews (filter: new since last run)
       └─> Loop over each review
           └─> Business Config Node: inject business name, tone
               └─> OpenAI: Generate reply (tone: professional/friendly/casual)
                   └─> Switch (rating):
                       ├─ 1-3 stars → Slack #urgent-reviews (warning)
                       └─ 4-5 stars → Slack #wins (celebration)
                   └─> Google Sheets: Append row
                       (date, reviewer, rating, review text, AI reply, status)
```

**Connected tools:**
- Google Business Profile node (native n8n)
- OpenAI node (GPT response generation)
- Slack node (differentiated channel routing)
- Google Sheets (audit log)

**Customization points:**
- Modify Business Configuration node for business name and tone
- Adjust Slack channel routing in HTTP Request nodes
- Extend with GBP "Create Reply" node to fully automate posting

**Architecture:**

```
[GBP: Poll New Reviews]
         |
         v
    [Loop Reviews]
         |
    [AI: Generate Reply]
         |
      [Switch: Rating]
      /           \
[Slack #urgent] [Slack #wins]
         |
  [Sheets: Log]
```

---

### WF-03: Google My Business Responses with Gemini AI + Sheets Tracking

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/11503-automate-google-my-business-responses-with-gemini-ai-and-google-sheets-tracking/  
**Complexity:** Medium  
**Setup Time:** 2 hours  

**Description:**  
Alternative to WF-02 using Google's native Gemini AI instead of OpenAI. Posts replies to Google My Business and tracks all activity with timestamps. Includes smart parallel processing for businesses managing multiple locations, and context-aware AI that understands the specific business type.

**Step-by-step flow:**

```
1. Schedule Trigger
   └─> GBP Node: Fetch new reviews across all locations
       └─> For each location (parallel branches)
           └─> Gemini AI: Generate context-aware reply
               └─> GBP Node: Post Reply (Create Review Reply)
                   └─> Google Sheets: Log (timestamp, location, rating, reply)
```

**Connected tools:**
- Google Business Profile node (native n8n)
- Google Gemini AI (Google AI Studio node)
- Google Sheets (activity log with timestamps)

**Advantages over WF-02:**
- Uses Gemini which is free-tier accessible
- Native Google AI = better GBP context understanding
- Supports multiple locations in parallel

**Target users:** Digital marketing agencies, local business owners with multiple locations, reputation management professionals.

---

## n8n Workflows — Google Maps Monitoring

### WF-04: Monitor & Respond to Google Maps Reviews (Apify + AI + Slack)

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/11053-monitor-and-respond-to-google-maps-reviews-using-ai-apify-slack-and-sheets/  
**Complexity:** High  
**Setup Time:** 3-5 hours  

**Description:**  
Uses Apify's Google Maps Reviews Scraper actor to retrieve the latest reviews from any Google Maps URL (not limited to claimed GBP locations). Checks a Google Sheet database to deduplicate (only new reviews processed). AI Agent generates a context-aware reply with review summary. Sends Slack notifications with routing by star rating. Appends all data to Sheets.

**Step-by-step flow:**

```
1. Schedule Trigger (e.g., every 2 hours)
   └─> Apify Node: Run Google Maps Reviews Scraper
       (input: Google Maps URL, sort: newest)
       └─> Google Sheets: Read existing review IDs (dedup check)
           └─> Filter: only reviews not in Sheets
               └─> AI Agent (OpenRouter/OpenAI):
                   - Analyze review text
                   - Generate short summary
                   - Draft polite reply (apologize if <4★, thank if ≥4★)
                   └─> Switch (star rating):
                       ├─ <4★ → Slack #customer-support (warning emoji)
                       └─ ≥4★ → Slack #wins (celebration emoji)
                   └─> Google Sheets: Append
                       (review ID, date, author, stars, text, summary, draft reply)
```

**Connected tools:**
- Apify (Google Maps Reviews Scraper actor)
- OpenRouter or OpenAI (LLM for analysis + reply generation)
- Slack (multi-channel notification routing)
- Google Sheets (review database + dedup store)

**Required credentials:**
- Apify API key + account
- Google Cloud Platform with Sheets API enabled
- Slack workspace webhook or OAuth
- OpenRouter or OpenAI API key

**Note:** Works for ANY Google Maps listing, including competitors — not just owned GBP locations. Useful for competitor review monitoring.

**Architecture:**

```
[Apify: Maps Scraper]
         |
         v
  [Sheets: Dedup Check]
         |
         v
   [New Reviews Only]
         |
         v
   [AI: Summarize + Reply Draft]
         |
      [Switch: Stars]
      /            \
[#customer-support] [#wins]
         |
   [Sheets: Append]
```

---

### WF-05: AI-Powered Google Maps Business Scraper + Sheets

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/6439-ai-powered-google-maps-business-scraper-with-enrichment-and-export-to-sheets/  
**Complexity:** Medium  
**Setup Time:** 1-2 hours  

**Description:**  
Automated discovery, extraction, and enrichment of local business data from Google Maps. Input a search query (e.g., "marketing agency Moscow") and the workflow extracts: business name, address, phone, website, rating, review count, categories, and opening hours. AI enriches each result with a lead profile/summary. Exports to Google Sheets. Used for NAP audit, competitor intelligence, and local citation building.

**Step-by-step flow:**

```
1. Manual trigger or Webhook (receive search query)
   └─> Google Maps Scraper (via SerpAPI / DumplingAI / Apify):
       Extract: name, address, phone, website, rating, reviews, hours
       └─> AI Node (Gemini/GPT): Enrich with business profile summary
           └─> Google Sheets: Append all results
               └─> Optional: Email/Slack notification on completion
```

**Connected tools:**
- SerpAPI, DumplingAI, or Apify Google Maps actor
- OpenAI or Gemini (enrichment)
- Google Sheets (data store)

**Local SEO use cases:**
- Extract competitor NAP data for consistency comparison
- Build citation submission lists
- Monitor local pack presence for target keywords

---

## n8n Workflows — Local Rank Tracking

### WF-06: SEO Keyword Rankings Monitor (LLaMA + Apify SERP)

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/4301-monitor-seo-keyword-rankings-with-llama-ai-and-apify-google-serp-scraping/  
**Complexity:** High  
**Setup Time:** 4-6 hours  

**Description:**  
Transforms manual rank checking into an intelligent, automated system. Uses Apify's Google Search API for real-time SERP scraping (up to 100 results per query), with intelligent localization for different countries and languages. LLaMA AI analyzes ranking data and generates actionable recommendations when positions drop or improve.

**Step-by-step flow:**

```
1. Schedule Trigger (daily)
   └─> Google Sheets: Read keyword list + target URLs + locations
       └─> Loop: For each keyword + location
           └─> Apify: Run Google Search Scraper
               (keyword, location, language, device type)
               └─> Parse SERP: Find target URL position
                   └─> Google Sheets: Log position + date
                       └─> LLaMA AI: Analyze trend (up/down/stable)
                           └─> IF position dropped:
                               └─> LLaMA: Generate improvement recommendations
                                   └─> Email/Slack: Send alert + recommendations
```

**Connected tools:**
- Apify (Google Search Results Scraper actor)
- LLaMA AI (via Ollama self-hosted or API)
- Google Sheets (keyword list + historical positions)
- Email / Slack (drop alerts)

**Local SEO specifics:**
- Supports geo-targeted queries (city-level precision)
- Can track local pack (maps) positions separately
- Multi-language/country support

---

### WF-07: Daily SEO Rankings Tracker (DataForSEO + Google Sheets)

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/10136-track-daily-seo-rankings-with-dataforseo-and-google-sheets/  
**Community node:** https://github.com/dataforseo/n8n-nodes-dataforseo  
**Complexity:** Low  
**Setup Time:** 1-2 hours  

**Description:**  
Simplest reliable rank tracker using DataForSEO's paid API. Reads keyword list from Google Sheets, queries live Google Search results via DataForSEO, extracts rank/domain/URL data, converts timestamps to YYYY-MM-DD format, and appends daily snapshots to Sheets. Builds a continuous historical ranking record.

**Step-by-step flow:**

```
1. Daily Schedule Trigger (e.g., 08:00)
   └─> Google Sheets: Read keyword list (keyword, location, language)
       └─> Loop: For each keyword
           └─> DataForSEO Node: SERP API → Live Google results
               └─> Extract: rank, URL, domain, date
                   └─> Timestamp Node: Format to YYYY-MM-DD
                       └─> Google Sheets: Append row to history sheet
```

**Connected tools:**
- DataForSEO community node (`n8n-nodes-dataforseo`)
- Google Sheets (keyword list + history)

**Extensible with:**
- Slack/Gmail alerts for rank drops
- AI nodes (GPT) for analysis
- Looker Studio connector for dashboards
- NocoDB or Airtable as alternative storage

**DataForSEO API features relevant to local SEO:**
- Local search results (geo-targeted, city-level)
- Google Maps / Local Pack results
- Knowledge Panel data
- Multi-language, multi-device

---

### WF-08: SERP Rank Drop Alerts (SERP API + Slack)

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/6676-monitor-seo-keyword-rankings-with-serp-api-and-send-drop-alerts-via-slack/  
**Complexity:** Low  
**Setup Time:** 1 hour  

**Description:**  
Lightweight alerting workflow. Monitors a fixed keyword list, compares current rank against previous run, and fires Slack alerts only when position drops beyond a defined threshold. No AI — pure data pipeline. Ideal for operational monitoring where you need fast alerts without complexity.

**Step-by-step flow:**

```
1. Schedule Trigger (every 6-12 hours)
   └─> Google Sheets: Read previous ranks
       └─> SERP API: Fetch current positions
           └─> Compare: current vs. previous
               └─> IF drop > threshold:
                   └─> Slack: Send alert with keyword + old rank + new rank
                       └─> Sheets: Update stored rank
```

**Connected tools:**
- SerpAPI or ValueSERP (HTTP Request node)
- Google Sheets (rank history)
- Slack (drop alerts)

---

## n8n Workflows — Review Request Automation

### WF-09: Post-Service Review Request (WhatsApp + CRM Trigger)

**Platform:** n8n  
**Source URL (concept):** https://community.n8n.io/t/responding-to-google-reviews-for-a-business/81456  
**Integration reference:** https://www.review-collect.com/en/integrations/n8n  
**Complexity:** Medium  
**Setup Time:** 2-3 hours  

**Description:**  
CRM-triggered review request pipeline. When a service/transaction is marked complete in CRM (HubSpot, Pipedrive, etc.), n8n sends a WhatsApp or SMS message to the customer with a Google review request link. If customer rates 1-4 (internal), redirects to private feedback form. If 5-star, redirects to Google Maps review URL. All interactions logged in CRM as activities.

**Step-by-step flow:**

```
1. Webhook Trigger: CRM fires "deal closed" or "service completed" event
   └─> Wait Node: 2-24 hours delay (configurable)
       └─> WhatsApp Business Cloud / SMS Node:
           Send: "How was your experience? Rate us 1-5"
           (with shortened link)
           └─> Customer clicks link:
               └─> IF rating < 5: Redirect to internal feedback form
               └─> IF rating = 5: Redirect to Google Maps review URL
                   └─> CRM Node: Create activity "Review requested"
                       └─> Sheets: Log (customer, date, channel, outcome)
```

**Connected tools:**
- CRM webhook (HubSpot / Pipedrive / any CRM)
- WhatsApp Business Cloud node (native n8n) or Twilio SMS
- Review-Collect integration (optional)
- Google Sheets (campaign log)
- CRM activity API

**Architecture:**

```
[CRM: Deal Closed]
        |
     [Wait]
        |
[WhatsApp/SMS: Send Review Request]
        |
   [Customer Rates]
   /             \
[<5★: Feedback]  [5★: Google Review URL]
        |
[CRM: Log Activity]
[Sheets: Append]
```

---

### WF-10: Product Review Monitoring with Sentiment Analysis (Decodo + Gemini + Telegram)

**Platform:** n8n (self-hosted only — community node)  
**Source URL:** https://n8n.io/workflows/11632-automated-product-review-monitoring-with-sentiment-analysis-via-decodo-gemini-and-telegram/  
**Complexity:** High  
**Setup Time:** 3-4 hours  

**Description:**  
Retrieves product/business URLs from Google Sheets, scrapes reviews using the Decodo community node (web scraper), formats extracted data, and runs Gemini AI analysis producing: sentiment classification (positive/neutral/negative) and a concise review summary. Saves results to Google Sheets log and fires a Telegram alert for every new review batch processed. Applicable to monitoring any business listing or review site.

**Step-by-step flow:**

```
1. Schedule Trigger (daily)
   └─> Google Sheets: Read URL list (product/business pages)
       └─> Loop: For each URL
           └─> Decodo Node: Scrape review content
               └─> Format: Extract text, rating, date, author
                   └─> Gemini AI: Analyze
                       - Sentiment: positive / neutral / negative
                       - Summary: 1-2 sentence digest
                       └─> Google Sheets: Append to log
                           └─> Telegram Bot: Send notification
                               (new reviews processed for [URL])
```

**Connected tools:**
- Decodo (n8n community node — self-hosted only)
- Google Gemini AI
- Google Sheets
- Telegram Bot

**Limitation:** Decodo community node requires self-hosted n8n instance.

---

## Make.com Scenarios — Google Business Profile

### WF-11: Auto-Reply GBP Reviews by Rating (Make.com)

**Platform:** Make.com  
**Source URL (rating-based):** https://www.make.com/en/templates/4407-automatically-reply-to-google-my-business-reviews-depending-on-the-rating  
**Source URL (simple):** https://www.make.com/en/templates/4408-automatically-reply-to-google-my-business-reviews  
**Complexity:** Low  
**Setup Time:** 30 minutes  

**Description:**  
The simplest possible GBP review automation. Make.com watches for new reviews via Google Business Profile trigger, applies a rating-based filter/router, and posts a pre-templated or AI-generated reply. Two versions: simple (one reply template for all) and rating-based (different responses for 1-2★, 3★, 4-5★).

**Step-by-step flow:**

```
1. Google Business Profile: Watch New Reviews (polling)
   └─> Router module (rating-based version):
       ├─ 1-2★: Reply template "We're sorry to hear..."
       ├─ 3★:   Reply template "Thank you for your feedback..."
       └─ 4-5★: Reply template "Thank you for the great review!"
   └─> Google Business Profile: Create Review Reply
       └─> Optional: Google Sheets: Log review + reply
```

**Connected tools:**
- Make.com Google Business Profile module
- Optional: OpenAI module for dynamic replies
- Optional: Google Sheets

**Setup notes:**
- No coding required
- Connect Google account in Make.com module settings
- Configure polling interval (minimum 15min on free plan)
- Test with "Run Once" before activating

---

### WF-12: AI Agent for Google My Business (Make.com + ChatGPT)

**Platform:** Make.com  
**Source URL:** https://community.make.com/t/tutorial-make-com-ai-agent-for-google-my-business/82495  
**Reference:** https://community.make.com/t/day-6-9-automatic-responses-in-google-my-business-with-make-and-openai-gpt4/10532  
**Complexity:** Medium  
**Setup Time:** 2-3 hours  

**Description:**  
Full AI agent scenario for GMB management using Make.com. Watches for new reviews, passes review text + reviewer name to OpenAI GPT (using dynamic data mapping), generates a personalized response, posts the reply, and optionally sends an email notification. Supports multi-location businesses with parallel processing branches.

**Step-by-step flow:**

```
1. Google Business Profile: Watch New Reviews (trigger)
   └─> OpenAI (ChatGPT) Module:
       Model: GPT-4o
       Prompt: "You are [business name] customer service rep.
               Respond to this review by [reviewer name]:
               [review text]
               Keep response under 150 words. Be professional."
       └─> Google Business Profile: Create a Review Reply
           (use ChatGPT output as reply text)
           └─> Optional: Email Module: Notify manager
           └─> Optional: Google Sheets: Log row
```

**Setup steps:**
1. Sign in to Make.com and create new scenario
2. Add Google Business Profile "Watch New Reviews" module
3. Connect Google account via OAuth
4. Add OpenAI "Create a Completion" module
5. Paste prompt with dynamic variables (reviewer name, review text)
6. Add Google Business Profile "Create a Review Reply" module
7. Map ChatGPT output to reply field
8. Configure optional email/Sheets logging
9. Test with "Run Once", then activate

**Connected tools:**
- Make.com Google Business Profile module
- OpenAI (ChatGPT) module
- Gmail / Outlook module (optional notification)
- Google Sheets module (optional log)

**Filters:** Can add Make.com Filter between trigger and OpenAI to only process reviews below 4★, or only process reviews without existing replies.

---

## Zapier Workflows — GBP Automation

### WF-13: Zapier GBP Review → AI Response (ChatGPT/Gemini)

**Platform:** Zapier  
**Source URLs:**
- https://zapier.com/blog/reply-to-google-my-business-reviews/
- https://zapier.com/blog/automate-google-my-business/
- https://zapier.com/apps/google-business-profile/integrations/review-generator-ai  
**Complexity:** Low  
**Setup Time:** 30 minutes  

**Description:**  
Zapier's native GBP integration triggers a Zap on every new review. The Zap generates an AI response (via ChatGPT or Gemini step) and posts it back as a GBP reply. Most beginner-friendly option — no self-hosting required, GUI-based setup.

**Step-by-step flow:**

```
1. Trigger: Google Business Profile — "New Review"
   └─> Configure: Account + Location selection
       └─> Test trigger (select a recent review)
           └─> Action: ChatGPT — "Send Message"
               Prompt: "Reply to this Google review for [business name].
                        Tone: professional. Max 100 words.
                        Review: [review text]
                        Rating: [star rating]"
               └─> Action: Google Business Profile — "Create Reply"
                   Use: ChatGPT output as reply text
                   └─> Optional: Action: Slack — "Send Message"
                       (notify team of review + auto-reply)
```

**5 GBP Automation Use Cases (Zapier):**
1. Auto-respond to reviews with AI
2. Summarize reviews and send to Slack
3. Create GBP posts from Google Sheets rows
4. Log new reviews to CRM (HubSpot, Salesforce)
5. Alert team on negative reviews via email/SMS

**Connected tools:**
- Zapier Google Business Profile app
- OpenAI (ChatGPT) Zapier app
- Slack Zapier app (optional)
- Google Sheets Zapier app (optional)

**Limitations vs n8n:**
- Paid Zapier plan required for multi-step Zaps
- Less flexible than n8n for complex routing
- No self-hosting option

---

## Pabbly Connect Workflows

### WF-14: Pabbly GBP Review → ChatGPT → Auto-Reply + Sheets Log

**Platform:** Pabbly Connect  
**Source URL:** https://www.pabbly.com/automate-google-business-profile-replies-with-pabbly-connect-and-chatgpt/  
**Alternative:** https://www.pabbly.com/automate-google-business-reviews-with-pabbly-connect-and-gemini/  
**Complexity:** Low  
**Setup Time:** 45 minutes  

**Description:**  
Most cost-effective option for basic GBP review automation. Pabbly offers a one-time payment model (no recurring subscription), making it the cheapest long-term option. Supports ChatGPT, Gemini, and Google Generative AI for reply generation. Full workflow: trigger on new review → AI generates reply → post to GBP → log to Sheets.

**Step-by-step flow:**

```
1. Pabbly Connect Trigger: Google Business Profile — "New Review"
   └─> Connect Google account
       └─> Select account + location
           └─> Save and Send Test Request
               └─> Action: ChatGPT — "Send Message"
                   Model: GPT-4o
                   Prompt: "Generate a professional reply for this Google review.
                            Reviewer: [name]. Rating: [stars]. Review: [text]"
                   └─> Action: Google Business Profile — "Create Reply"
                       Map: ChatGPT response → reply field
                       └─> Optional: Google Sheets — "Add New Row"
                           Map: date, name, stars, review text, GPT reply
```

**Pabbly-specific features:**
- Router module: apply different AI prompts by star rating
- Filter module: only process reviews without existing replies
- Two AI options: ChatGPT (OpenAI API key) or Gemini (Google API key)
- 2000+ app integrations

**Setup steps:**
1. Sign up at pabbly.com/connect
2. Create new workflow
3. Search "Google Business Profile" → Trigger: New Review
4. Connect Google account via OAuth
5. Add ChatGPT action → paste API key → configure prompt with dynamic fields
6. Add second GBP action → Create Reply
7. (Optional) Add Google Sheets → Add New Row
8. Test each step with "Save & Send Test"
9. Enable workflow

---

## NAP Consistency & Citation Automation

### WF-15: Apify Citation Checker AI (NAP Audit Across 36+ Directories)

**Platform:** Apify (API-driven, integrates with n8n/Make.com)  
**Source URL:** https://apify.com/alizarin_refrigerator-owner/citation-checker-ai  
**Deprecated version:** https://apify.com/alizarin_refrigerator-owner/citation-checker  
**Complexity:** Medium  
**Setup Time:** 1-2 hours  

**Description:**  
AI-powered Apify actor that checks NAP (Name, Address, Phone) consistency across 36+ local business directories including Google, Yelp, Facebook, Bing Places, Yellow Pages, Foursquare, and more. Uses Claude AI to analyze discrepancies and generate: inconsistency report, prioritized fix list, correction suggestions per directory. Integrates with n8n via Apify node for scheduled automated audits.

**Step-by-step flow:**

```
1. n8n Schedule Trigger (weekly)
   └─> Apify Node: Run Citation Checker AI Actor
       Input: {
         businessName: "Company Name",
         address: "123 Main St, City",
         phone: "+1-555-0100",
         website: "https://example.com"
       }
       └─> Wait for Actor completion
           └─> Parse results:
               - Consistent citations
               - Inconsistent citations (NAP mismatch details)
               - Missing citations (not listed)
               └─> Claude AI analysis: prioritized fix list
                   └─> Google Sheets: Append audit report
                       └─> Email/Slack: Send weekly NAP health report
```

**Directories checked (36+):**
Google, Yelp, Facebook, Bing Places, Yellow Pages, Foursquare, TripAdvisor, Angi, BBB, Thumbtack, Houzz, and 25+ more.

**Connected tools:**
- Apify (Citation Checker AI actor)
- n8n Apify node
- Claude AI (built into the Apify actor)
- Google Sheets (audit log)
- Email / Slack (weekly reports)

**n8n integration:**
```
Apify Node settings:
- Actor: alizarin_refrigerator-owner/citation-checker-ai
- Input: JSON with business NAP data
- Wait for finish: true
- Output: structured inconsistency report
```

**NAP Consistency Tools Comparison:**

| Tool | Coverage | Automation | Cost |
|------|----------|------------|------|
| Apify Citation Checker AI | 36+ directories | Full API | Pay-per-run |
| BrightLocal Citation Tracker | 80+ directories | API + dashboard | $29+/mo |
| Moz Local | 15 key directories | Dashboard | $14+/mo |
| Yext | 100+ directories | Full sync | $199+/yr |
| Vendasta Citation Builder | Major aggregators | Agency tool | Custom |

---

## Yandex Business & 2GIS Automation

**Current state:** No ready-made n8n or Make.com templates exist for Yandex Business or 2GIS. Both platforms have limited public API access compared to Google.

**Managed Russian review platforms (recommended over DIY):** For Yandex Maps, 2GIS, Flamp, Zoon, and Avito review management, consider using Revvy (https://revvy.ai/) or MyReviews (https://myreviews.ru/) — these provide unified dashboards covering 15–27+ Russian platforms without requiring custom API integrations. See file 01-tools-and-platforms.md entries #54 and #55 for details.

### Available building blocks:

**Yandex Business (Yandex Maps for Business):**
- **Yandex Maps API:** https://yandex.com/maps-api/ — Available for embedding and search, but Review API is restricted
- **RealDataAPI Yandex Reviews Extractor:** https://www.realdataapi.com/yandex-reviews-data-extractor-local-businesses-insights.php — Third-party API that extracts Yandex business reviews programmatically
- **Octoboard Yandex integration:** Automated SEO dashboards pulling Yandex traffic and visibility data
- **n8n HTTP Request node:** Can call RealDataAPI endpoints with scheduling

**2GIS:**
- **2GIS API:** https://api.2gis.com/ — Business search and geo data API, no review API publicly available
- **Web scraping approach:** Apify custom actors or Bright Data can scrape 2GIS reviews, then feed into n8n via HTTP Request node

**Recommended architecture for Yandex + 2GIS monitoring:**

```
[n8n Schedule Trigger: daily]
         |
         v
[HTTP Request: RealDataAPI
 GET /yandex-reviews?business_id=XXX]
         |
         v
[Parse JSON: extract reviews]
         |
         v
[IF: new reviews since last run]
         |
         v
[AI Node: Generate Reply (in Russian)]
         |
         v
[Sheets: Log reviews]
         |
         v
[Telegram: Alert on negative review]
```

**2GIS workflow:**
```
[Apify: Custom 2GIS Scraper Actor]
         |
         v
[n8n: Parse new reviews]
         |
         v
[AI: Generate Russian-language reply]
         |
         v
[Manual review queue OR auto-post via 2GIS partner API]
```

**Note:** For B2B marketing analytics companies operating in Russian-speaking markets, consider:
- DataForSEO supports Yandex SERP tracking natively
- SE Ranking community node tracks Yandex rankings
- Octoboard provides automated Yandex Analytics reporting

---

## Community Nodes & Integrations for Local SEO

### n8n Community Nodes Relevant to Local SEO

| Node | GitHub / npm | Use Case |
|------|-------------|----------|
| `n8n-nodes-dataforseo` | https://github.com/dataforseo/n8n-nodes-dataforseo | SERP, local rankings, keyword data |
| `n8n-nodes-seranking` | https://github.com/seranking/n8n-nodes-seranking | 62 SEO operations, local rank tracking |
| Decodo | n8n community marketplace | Web scraping (reviews, citations) |
| Apify (native) | Built-in n8n node | Google Maps, SERP scraping |
| Outscraper | HTTP Request node | Google Maps reviews scraping |

### SE Ranking n8n Node

**Source:** https://seranking.com/api/integrations/n8n/  
**GitHub:** https://github.com/seranking/n8n-nodes-seranking  

Provides 62 operations:
- AI Search visibility monitoring
- Backlink tracking
- Domain analysis
- Keyword research
- SERP Classic tracking
- Website audits

Local SEO specific: tracks keyword positions by geo-location, monitors local pack visibility, supports Yandex and Google simultaneously.

**Install:** Settings → Community Nodes → search `@seranking/n8n-nodes-seranking`

---

## Architecture Diagrams

### Full Local SEO Automation Stack (n8n)

```
┌─────────────────────────────────────────────────────────────┐
│                    TRIGGER LAYER                             │
│  [Cron/Schedule] [Webhook/CRM] [New Review Trigger]         │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                    DATA COLLECTION                           │
│  [GBP Node] [Apify Maps Scraper] [DataForSEO] [SE Ranking]  │
│  [SERP API]  [RealDataAPI/Yandex] [Decodo Scraper]          │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                    DEDUP + FILTER                            │
│  [Google Sheets Lookup] [IF Node] [Switch Node]             │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                    AI PROCESSING                             │
│  [OpenAI GPT] [Google Gemini] [LLaMA/Ollama] [Anthropic]    │
│  → Review replies, sentiment analysis, rank insights        │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                    ACTIONS                                   │
│  [GBP: Post Reply] [GBP: Create Post] [SMS/WhatsApp Send]   │
│  [DALL-E: Generate Image]                                   │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                    NOTIFICATIONS                             │
│  [Slack: Channel Router] [Telegram Bot] [Email]             │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                    DATA STORAGE                              │
│  [Google Sheets] [Airtable] [NocoDB] [CRM Activity Log]     │
└─────────────────────────────────────────────────────────────┘
```

### Review Management Pipeline (Detailed)

```
     [New Review Detected]
             │
     ┌───────▼────────┐
     │  Source Router  │
     └──────┬─────────┘
     /      │       \
[GBP]  [G.Maps]  [Yandex]
     \      │       /
      └─────▼──────┘
             │
     [Dedup Check vs DB]
             │
       ┌─────▼──────┐
       │  New Only   │
       └─────┬───────┘
             │
     [AI: Analyze + Reply]
             │
       ┌─────▼──────┐
       │ Star Rating │
       └─────┬───────┘
      /             \
  [<4★]           [≥4★]
  Urgent          Celebrate
  Slack           Slack
      \             /
       └─────▼──────┘
             │
     [Post Reply to Platform]
             │
     [Log to Google Sheets]
             │
     [Update CRM Record]
```

### Local Rank Tracking Pipeline

```
[Weekly Cron: Mon 09:00]
         │
[Read Keywords from Sheets]
   keyword | location | target_url
         │
   [For Each Keyword]
         │
[DataForSEO/Apify: SERP Query]
  geo-targeted, device-specific
         │
[Extract Position + URL]
         │
[Compare vs Previous Week]
         │
  ┌──────▼──────┐
  │ Position OK? │
  └──────┬───────┘
   /            \
[Yes]          [No - Dropped]
Log only       │
               [AI: Analyze Cause]
               [Generate Fix Recommendations]
               [Slack/Email Alert]
         │
[Sheets: Append History Row]
         │
[Looker Studio: Auto-Update Dashboard]
```

---

## Setup Priority Guide

For a B2B marketing analytics company launching local SEO automation, recommended implementation order:

### Phase 1: Quick Wins (Week 1) — 3-5 hours total

1. **WF-13 (Zapier) or WF-11 (Make.com):** Activate GBP auto-reply in 30 minutes. Zero infrastructure needed.
2. **WF-02 (n8n GBP Review Monitor):** Add Slack alerts and Sheets logging for all reviews.

### Phase 2: Core Infrastructure (Week 2-3) — 8-12 hours total

3. **WF-07 (DataForSEO Daily Rankings):** Establish baseline ranking data with daily snapshots.
4. **WF-01 (GBP Posts Automation):** Build content queue in Sheets, activate AI post publishing.
5. **WF-09 (Review Request WhatsApp):** Connect CRM, start generating new reviews.

### Phase 3: Advanced Monitoring (Week 4+) — 10-15 hours total

6. **WF-04 (Google Maps Monitor via Apify):** Extend to competitor monitoring.
7. **WF-15 (NAP Citation Audit):** Weekly automated NAP consistency reports.
8. **WF-06 (SERP LLaMA):** AI-powered rank analysis with recommendations.
9. **Yandex/2GIS:** Custom HTTP Request nodes using RealDataAPI.

### Platform Selection Guide

| Scenario | Best Platform |
|----------|--------------|
| Fastest setup, no coding | Make.com or Zapier |
| Most flexible, self-hosted | n8n (self-hosted) |
| Best cost (one-time fee) | Pabbly Connect |
| Multi-location enterprise | n8n + DataForSEO |
| Russian market (Yandex/2GIS) | n8n + RealDataAPI + DataForSEO |
| Agency managing 50+ clients | n8n + BrightLocal API |

---

## Key Source Repository Links

| Resource | URL |
|----------|-----|
| n8n GBP Integrations Page | https://n8n.io/integrations/google-business-profile/ |
| n8n GBP Node Docs | https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-base.googlebusinessprofile/ |
| Awesome n8n Templates (280+) | https://github.com/enescingoz/awesome-n8n-templates |
| Marvomatic SEO Templates | https://github.com/Marvomatic/n8n-templates |
| DataForSEO n8n Node | https://github.com/dataforseo/n8n-nodes-dataforseo |
| SE Ranking n8n Node | https://github.com/seranking/n8n-nodes-seranking |
| Make.com GBP Integration | https://www.make.com/en/integrations/google-my-business |
| Apify n8n Integration | https://apify.com/integrations/n8n/google-maps-scraper |
| BrightLocal SEO API | https://www.brightlocal.com/platform/api-solutions/ |
| DataForSEO n8n Setup Guide | https://dataforseo.com/n8n-integration |

---

*Research compiled 2026-04 for B2B marketing analytics company local SEO automation project.*
