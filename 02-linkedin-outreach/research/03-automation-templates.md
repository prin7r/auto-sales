# LinkedIn Outreach Automation Templates & Workflows
## Comprehensive Research Report — B2B Marketing Analytics Context

**Date:** April 2026  
**Scope:** Ready-made automation templates for fully automated LinkedIn outreach across all major platforms  
**Use case:** B2B marketing analytics company — outreach to CMOs, Heads of Marketing, Growth teams, Analytics Leads

---

## Summary Table

| # | Workflow Name | Platform | Complexity | Setup Time | Key Tools |
|---|---------------|----------|------------|------------|-----------|
| 1 | Personalized LinkedIn Outreach with GPT-4O + PhantomBuster + Google Sheets | n8n | Intermediate | 4-6 hrs | PhantomBuster, GPT-4O, Google Sheets |
| 2 | Automated LinkedIn Lead Generation, Scoring & Communication with AI-Agent | n8n | Advanced | 6-8 hrs | AnySite node, OpenAI, self-hosted n8n |
| 3 | Personalized LinkedIn Connection Requests with Apollo + GPT-4 + Apify + PhantomBuster | n8n | Advanced | 5-7 hrs | Apollo.io, GPT-4, Apify, PhantomBuster |
| 4 | Automated LinkedIn Lead Gen & AI Personalized Outreach with Apollo & Instantly | n8n | Advanced | 6-10 hrs | Apollo, Apify, OpenAI, Tavily, Instantly.ai |
| 5 | Personalized LinkedIn Network Outreach with Groq AI & Browserflow | n8n | Intermediate | 3-5 hrs | Groq LLaMA, Browserflow, Google Sheets |
| 6 | Generate Personalized Sales Outreach with GPT across LinkedIn + Email + WhatsApp | n8n | Intermediate | 3-4 hrs | GPT-4, Unipile, Email, WhatsApp |
| 7 | LinkedIn Post Reactions → Qualified Leads with AI + Apify | n8n | Beginner | 1-2 hrs | Apify, OpenAI, Airtable |
| 8 | Automate LinkedIn Profile Research & Email Outreach with Apify + Gemini + Sheets | n8n | Intermediate | 2-3 hrs | Apify, Google Gemini, Google Sheets |
| 9 | Generate Personalized Outreach from LinkedIn Job Signals with Apify + Gemini | n8n | Intermediate | 3-4 hrs | Apify, Gemini, Apollo.io, Google Sheets |
| 10 | Automate Lead Enrichment & Personalized Outreach — HubSpot + PhantomBuster + GPT | n8n | Advanced | 5-6 hrs | HubSpot, PhantomBuster, GPT, Google Sheets |
| 11 | Manage LinkedIn Outreach Sequences with Linked API + Google Sheets | n8n | Intermediate | 2-4 hrs | Linked API, Google Sheets |
| 12 | Automated LinkedIn DM Outreach with Airtable + Unipile | n8n | Beginner | 0.5-1 hr | Airtable, Unipile |
| 13 | Make.com LinkedIn Messaging via Browserflow + Google Sheets | Make.com | Beginner | 1-2 hrs | Browserflow, Google Sheets, Make.com |
| 14 | Make.com + Dux-Soup LinkedIn Lead Gen Workflow | Make.com | Intermediate | 2-3 hrs | Dux-Soup, Google Sheets, Make.com |
| 15 | PhantomBuster LinkedIn Outreach Campaign (standalone) | PhantomBuster | Beginner | 0.5-1 hr | PhantomBuster native |
| 16 | HeyReach + n8n LinkedIn Automation (Clay + Trigify + Slack) | n8n + HeyReach | Advanced | 4-6 hrs | HeyReach, Clay, Trigify, Slack, HubSpot |
| 17 | AI-Powered LinkedIn Engagement Comment Automation | n8n | Beginner | 1-2 hrs | Unipile, OpenAI, Google Sheets |
| 18 | LinkedIn Lead Generation with Auto DM via Comment Triggers — Unipile + NocoDB | n8n | Intermediate | 2-3 hrs | Unipile, NocoDB |
| 19 | Automate LinkedIn Profile Search & Cold Email — OpenAI + Hunter.io | n8n | Beginner | 1-2 hrs | OpenAI, Hunter.io, LinkedIn |
| 20 | Automate LinkedIn Outreach with Notion + OpenAI | n8n | Beginner | 1-2 hrs | Notion, OpenAI, LinkedIn |

---

## Detailed Workflow Profiles

---

### Workflow 1 — Personalized LinkedIn Outreach with GPT-4O, PhantomBuster & Google Sheets

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/9080-personalized-linkedin-outreach-with-gpt-4o-phantombuster-and-google-sheets/  
**Complexity:** Intermediate  
**Setup Time:** 4-6 hours  

**Description:**  
Fully automated end-to-end pipeline that transforms raw LinkedIn leads into personalized, high-converting connection requests using GPT-4O AI and PhantomBuster automation. Runs twice daily on schedule (10 AM and 5 PM) with zero manual intervention.

**Step-by-Step Flow:**
```
[Schedule Trigger 10 AM / 5 PM]
        ↓
[Read Lead List from Google Sheets (Source Sheet)]
        ↓
[Batch Leads (groups of 10 — LinkedIn safety limit)]
        ↓
[GPT-4O — Generate unique icebreaker per profile]
   (paraphrases LinkedIn info, never copies directly)
        ↓
[Write enriched leads + icebreakers → Tracking Sheet]
        ↓
[Trigger PhantomBuster Agent]
   (sends LinkedIn connection requests with personalized message)
        ↓
[Cleanup — remove processed leads from Source Sheet]
        ↓
[Send email confirmation notification]
```

**Connected Tools:**
- Google Sheets (lead storage + tracking)
- OpenAI GPT-4O (icebreaker generation)
- PhantomBuster (LinkedIn connection request execution)
- Gmail (notification)

**Architecture Pattern:** Batch-processing + AI Personalization + LinkedIn Agent Execution  
**Safety:** Processes 10 leads/batch; respects LinkedIn weekly connection limits  
**Cost estimate:** ~$0.01-0.05 per lead (Apify), GPT-4O API calls

---

### Workflow 2 — Automated LinkedIn Lead Generation, Scoring & Communication with AI-Agent

**Platform:** n8n (self-hosted only)  
**Source URL:** https://n8n.io/workflows/3490-automated-linkedin-lead-generation-scoring-and-communication-with-ai-agent/  
**Complexity:** Advanced  
**Setup Time:** 6-8 hours  
**Note:** Requires self-hosted n8n — uses the AnySite LinkedIn community node not available on n8n.cloud

**Description:**  
Full-funnel AI-agent automation that converts an ICP description into LinkedIn search parameters, scrapes profiles, enriches from multiple data sources, scores leads by intent signals, and automatically sends personalized messages.

**Step-by-Step Flow:**
```
[Manual Trigger / Webhook — ICP description input]
        ↓
[AI Agent — Convert ICP to LinkedIn search URL/parameters]
        ↓
[AnySite LinkedIn Node — Scrape matching profiles]
        ↓
[Data Enrichment — Company website, LinkedIn posts, news analysis]
        ↓
[AI Lead Scoring — Intent signals ranking]
        ↓
[Filter — only qualified leads pass through]
        ↓
[AI Message Generation — personalized connection request + DM]
        ↓
[AnySite LinkedIn Node — Send connection request + message]
        ↓
[Log to Google Sheets / CRM]
```

**Connected Tools:**
- AnySite LinkedIn Node (community)
- OpenAI (ICP conversion + scoring + messaging)
- Google Sheets (tracking)
- Company website scrapers

**Architecture Pattern:** Agentic Loop — ICP→Search→Scrape→Score→Outreach  
**Special:** Full ICP-driven prospecting, no manual lead list preparation needed

---

### Workflow 3 — Personalized LinkedIn Connection Requests with Apollo + GPT-4 + Apify + PhantomBuster

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/4803-personalized-linkedin-connection-requests-with-apollo-gpt-4-apify-and-phantombuster/  
**Complexity:** Advanced  
**Setup Time:** 5-7 hours  

**Description:**  
Natural language-driven lead targeting via Apollo, Apify scraping for enrichment, GPT-4 icebreaker generation, and PhantomBuster execution. Built by a practitioner who made $1M+ with AI automation.

**Step-by-Step Flow:**
```
[Chat/Form Input — plain English prospect description]
        ↓
[LLM — Generate Apollo search URL from natural language]
        ↓
[Apify — Scrape Apollo results (cost ~$0.01-0.05/profile)]
        ↓
[Data Normalization — Clean, deduplicate leads]
        ↓
[Google Sheets — Deduplication check, write new leads]
        ↓
[GPT-4 — Generate icebreaker from LinkedIn profile + employment history]
        ↓
[PhantomBuster — Execute LinkedIn connection requests with icebreakers]
        ↓
[Google Sheets — Update status + tracking]
```

**Connected Tools:**
- Apollo.io (lead database)
- Apify (data scraping)
- GPT-4 (personalization)
- PhantomBuster (LinkedIn execution)
- Google Sheets (CRM/tracking)

**Architecture Pattern:** Natural Language → Lead Discovery → AI Personalization → Automated Outreach  
**Differentiator:** Natural language ICP targeting, no need to manually configure Apollo filters

---

### Workflow 4 — Automated LinkedIn Lead Gen & AI Personalized Outreach with Apollo & Instantly

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/11647-automated-linkedin-lead-generation-and-ai-personalized-outreach-with-apollo-and-instantly/  
**Complexity:** Advanced  
**Setup Time:** 6-10 hours  

**Description:**  
The most complete end-to-end B2B pipeline found — from a single form submission to a fully launched email campaign in Instantly.ai, with AI-personalized copy, deep company research, and deduplication.

**Step-by-Step Flow:**
```
[n8n Form — Job Title, Keywords, Location, Company Size, Campaign ID]
        ↓
[LLM — Generate structured Apollo search URL]
        ↓
[Apify Apollo Scraper Actor — Retrieve rich lead data]
        ↓
[OpenAI — Clean, normalize, structure each lead]
        ↓
[Google Sheets — Upload + deduplicate leads]
        ↓
[Tavily — Deep company research per lead]
        ↓
[OpenAI — Generate personalized cold email body per lead]
        ↓
[Instantly.ai — Push leads + create and launch campaign automatically]
```

**Connected Tools:**
- Apollo.io (lead discovery)
- Apify (scraping)
- OpenAI (normalization + email writing)
- Tavily (web research)
- Google Sheets (deduplication + tracking)
- Instantly.ai (email campaign execution)

**Architecture Pattern:** Form-triggered full B2B outreach pipeline  
**Differentiator:** Combines LinkedIn sourcing + cold email execution in one automation  
**Best for:** B2B analytics company targeting marketing leaders at scale via email

---

### Workflow 5 — Personalized LinkedIn Network Outreach with Groq AI & Browserflow

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/7530-personalized-linkedin-network-outreach-with-groq-ai-and-browserflow-automation/  
**Complexity:** Intermediate  
**Setup Time:** 3-5 hours  

**Description:**  
Discovers, analyzes, and reaches out to target LinkedIn profiles using Groq's LLaMA (cost-effective, fast) for message generation and Browserflow for actual LinkedIn browser automation. Focuses on genuine networking value over sales pitches.

**Step-by-Step Flow:**
```
[Manual Trigger]
        ↓
[LinkedIn Profile Scraping — via Browserflow/web scraping]
   (focused on target industry/location, e.g., "automation specialists in Lagos")
        ↓
[Split profiles into individual items]
        ↓
[Batch Control — 3 items/batch (rate limit protection)]
        ↓
[AI Agent — Groq LLaMA model]
   (analyze each profile, generate personalized connection message + email alternative)
        ↓
[JS Code Node — extract connection message, URL, add random delay]
        ↓
[Browserflow — Navigate to profile, send connection request]
   (implements intelligent delays for LinkedIn compliance)
```

**Connected Tools:**
- Groq (LLaMA model — fast, cheap AI)
- Browserflow (LinkedIn browser automation)
- Google Sheets (optional tracking)

**Architecture Pattern:** Scrape → AI Analyze → Browser Automation  
**Cost advantage:** Groq LLaMA is significantly cheaper than GPT-4 for message generation

---

### Workflow 6 — Generate Personalized Sales Outreach with GPT across LinkedIn + Email + WhatsApp

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/9813-generate-personalized-sales-outreach-with-gpt-across-linkedin-email-and-whatsapp/  
**Complexity:** Intermediate  
**Setup Time:** 3-4 hours  

**Description:**  
True multichannel automation — one workflow generates and sends hyper-personalized messages across LinkedIn, Email, and WhatsApp for each prospect. Includes a human-in-the-loop approval mechanism before messages are sent.

**Step-by-Step Flow:**
```
[Lead Input — Google Sheets or form]
        ↓
[GPT — Analyze lead data, company, role, context]
        ↓
[GPT — Generate 3 channel-specific messages:]
   → LinkedIn connection request (300 char limit)
   → Personalized cold email (subject + body)
   → WhatsApp message (casual, short)
        ↓
[Human Approval Gate — review all 3 messages]
        ↓ (approved)
[Parallel execution:]
   → Unipile/PhantomBuster → LinkedIn message
   → SMTP/SendGrid → Email
   → WhatsApp Business API → WhatsApp
        ↓
[Log results to Google Sheets]
```

**Connected Tools:**
- GPT-4 (message generation)
- Unipile or PhantomBuster (LinkedIn)
- SMTP / SendGrid (email)
- WhatsApp Business API
- Google Sheets

**Architecture Pattern:** AI → Multi-channel parallel dispatch with approval gate  
**Best for:** High-value accounts where 3-channel touch maximizes response rate

---

### Workflow 7 — LinkedIn Post Reactions → Qualified Leads with AI + Apify

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/7034-convert-linkedin-post-reactions-into-qualified-leads-with-ai-and-apify/  
**Complexity:** Beginner  
**Setup Time:** 1-2 hours  

**Description:**  
Extracts people who reacted to specific LinkedIn posts (high-intent signal), enriches their profiles, and uses AI to classify which ones match your ICP. Particularly powerful for B2B — react-ers to competitor posts or industry content are warm leads.

**Step-by-Step Flow:**
```
[Manual Trigger or Schedule]
        ↓
[HTTP Request — Apify LinkedIn Post Reactions Actor]
   (cookie-free actors only — no account risk)
   (1 page = 50-100 profiles per day — safety limit)
        ↓
[Extract & Clean — name, job title, LinkedIn URL]
        ↓
[AI Classification — evaluate against ICP criteria]
   (filters by job title, company size, industry)
        ↓
[IF qualified → Airtable (or Google Sheets) — log as lead]
        ↓
[Optional: Slack notification for high-priority leads]
        ↓
[Optional: Trigger connection request workflow]
```

**Connected Tools:**
- Apify (LinkedIn reactions scraper, no-login)
- OpenAI (ICP classification)
- Airtable (lead CRM)
- Slack (notifications)

**Architecture Pattern:** Signal-based lead capture → AI qualification → CRM  
**Cost:** ~$0.01-0.05 per profile (Apify)  
**Best for:** Capturing warm B2B leads from relevant content engagement

---

### Workflow 8 — Automate LinkedIn Profile Research & Email Outreach with Apify + Gemini + Sheets

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/8012-automate-linkedin-profile-research-and-email-outreach-with-apify-gemini-and-sheets/  
**Complexity:** Intermediate  
**Setup Time:** 2-3 hours  

**Description:**  
Takes a pre-built Google Sheet with LinkedIn URLs, scrapes full profiles via Apify, and uses Google Gemini to write hyper-personalized cold emails using unique "nuggets" from each person's career journey.

**Step-by-Step Flow:**
```
[Trigger — Schedule or Manual]
        ↓
[Google Sheets — Read lead list (Name, LinkedIn URL)]
        ↓
[Apify — Run LinkedIn Profile Scraper Actor per lead]
        ↓
[Collect full profile data — career, education, skills, posts]
        ↓
[Google Gemini AI (via LangChain)]
   → Act as expert B2B copywriter
   → Find unique "nuggets" from career journey (tenure, achievements, transitions)
   → Write personalized opening hook
   → Generate subject line + full email body
        ↓
[Google Sheets — Write back Subject + Email Body columns]
        ↓
[Ready for manual send or connect to email tool]
```

**Connected Tools:**
- Apify (LinkedIn Profile Scraper)
- Google Gemini (via Vertex AI API)
- Google Sheets

**Architecture Pattern:** Profile Scrape → Gemini AI Copywriting → Sheet Output  
**Differentiator:** Uses Gemini instead of OpenAI — good for cost optimization  
**Requirements:** Google Cloud account with Vertex AI API enabled

---

### Workflow 9 — Generate Personalized Outreach from LinkedIn Job Signals with Apify + Gemini

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/9219-generate-personalized-sales-outreach-from-linkedin-job-signals-with-apify-and-google-gemini/  
**Complexity:** Intermediate  
**Setup Time:** 3-4 hours  

**Description:**  
Intent-signal-based outreach — finds companies actively hiring for roles that indicate they need your solution (e.g., "Data Analyst", "Marketing Analytics Manager"), finds decision-makers via Apollo, and generates AI emails referencing the specific job posting.

**Step-by-Step Flow:**
```
[Trigger — Schedule (daily/weekly)]
        ↓
[Apify — LinkedIn Jobs Scraper]
   (search by role keyword: e.g., "Marketing Analytics Engineer")
        ↓
[Filter — by company size, industry, location]
        ↓
[Apollo.io — Find decision-makers (VPs, Directors) at each company]
   + verify email addresses
        ↓
[Google Sheets — Build enriched lead list]
        ↓
[Google Gemini — Generate cold email per lead]
   (references specific job posting as conversation hook)
        ↓
[Google Sheets — Save Subject + Email Body]
        ↓
[Optional: Push to Instantly.ai / Lemlist for sending]
```

**Connected Tools:**
- Apify (LinkedIn Jobs Scraper)
- Apollo.io (decision-maker discovery + email)
- Google Gemini (email generation)
- Google Sheets

**Architecture Pattern:** Job Signal → Decision-maker Discovery → Contextual Outreach  
**Best for B2B analytics:** "Companies hiring data roles = actively building analytics capability = need analytics tools/consulting"

---

### Workflow 10 — Automate Lead Enrichment & Personalized Outreach — HubSpot + PhantomBuster + GPT

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/7233-automate-lead-enrichment-and-personalized-outreach-with-hubspot-phantombuster-and-gpt/  
**Complexity:** Advanced  
**Setup Time:** 5-6 hours  

**Description:**  
CRM-triggered enrichment and outreach pipeline. When a new contact is created/updated in HubSpot, PhantomBuster automatically enriches their LinkedIn profile + social data, and GPT generates a custom outreach email.

**Step-by-Step Flow:**
```
[HubSpot Webhook — Contact Created/Updated]
        ↓
[Fetch Full HubSpot Contact — email, name, company, LinkedIn URL]
        ↓
[Google Sheets — Log LinkedIn/Twitter handles + tracking status]
        ↓
[Validate — check if social profiles exist]
        ↓
[PhantomBuster — Launch LinkedIn Profile Scraper Agent]
        ↓ (wait 30-60 seconds)
[PhantomBuster — Fetch scraped profile results]
        ↓
[PhantomBuster — Launch Tweet Scraper (optional for Twitter enrichment)]
        ↓ (wait 30-60 seconds)
[PhantomBuster — Fetch tweet results]
        ↓
[Merge HubSpot data + LinkedIn profile + recent social activity]
        ↓
[GPT — Generate personalized outreach email using merged context]
        ↓
[Gmail/Outlook — Send email OR save draft for review]
        ↓
[HubSpot — Update contact with enrichment data + outreach status]
```

**Connected Tools:**
- HubSpot (CRM trigger + update)
- PhantomBuster (LinkedIn + Twitter scraping)
- GPT (email generation)
- Google Sheets (tracking)
- Gmail/Outlook (email delivery)

**Architecture Pattern:** CRM Event → Social Enrichment → AI Email → CRM Update  
**Best for:** Teams already using HubSpot; keeps all data in one place

---

### Workflow 11 — Manage LinkedIn Outreach Sequences with Linked API + Google Sheets

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/12915-manage-linkedin-outreach-sequences-with-linked-api-and-google-sheets/  
**Complexity:** Intermediate  
**Setup Time:** 2-4 hours  

**Description:**  
Complete sequence management — connection requests, acceptance monitoring, first message delivery, and follow-up — all tracked in Google Sheets. Uses Linked API (official LinkedIn API wrapper) for safe automation.

**Step-by-Step Flow:**
```
[Google Sheets — Read prospect list (LinkedIn URLs + sequence state)]
        ↓
[Linked API — Check connection status for each prospect]
        ↓
[IF not connected:]
   → Linked API — Send connection request
   → Sheets — Update: "Request Sent" + timestamp
        ↓
[Scheduled Check (24-48h later):]
   → Linked API — Check if connection accepted
   → IF accepted:
      → Linked API — Send pre-written first message
      → Sheets — Update: "Message 1 Sent" + timestamp
        ↓
[Follow-up check (3-5 days):]
   → IF no reply:
      → Linked API — Send follow-up message
      → Sheets — Update: "Follow-up Sent"
        ↓
[IF replied — Mark "Responded", stop sequence]
```

**Connected Tools:**
- Linked API (LinkedIn automation)
- Google Sheets (sequence state management)
- n8n (orchestration + scheduling)

**Architecture Pattern:** State-machine sequence management  
**Differentiator:** Full sequence control from a single Google Sheet — no specialized tool required

---

### Workflow 12 — Automated LinkedIn DM Outreach with Airtable + Unipile

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/7311-automated-linkedin-lead-generation-and-dm-outreach-with-airtable-and-unipile/  
**Complexity:** Beginner  
**Setup Time:** 30 minutes — 1 hour  

**Description:**  
Zero-code-friendly system for harvesting leads from LinkedIn posts and managing DM outreach. Uses Unipile's official API (not browser automation — account-safe). Configurable entirely from Airtable UI.

**Step-by-Step Flow:**
```
[Airtable — Configure: LinkedIn post URL, filters, DM templates]
        ↓
[n8n — Read Airtable config]
        ↓
[Unipile API — Scrape post engagers (likers/commenters)]
        ↓
[Qualify leads — filter by job title, company, etc.]
        ↓
[Unipile API — Send DM to qualified leads]
        ↓
[Airtable — Update lead status + response tracking]
```

**Connected Tools:**
- Unipile (official LinkedIn API — no browser automation)
- Airtable (no-code UI + CRM)
- n8n (orchestration)

**Architecture Pattern:** Post Engagement → API-based DM Outreach  
**Safety:** Uses Unipile's official API — no account ban risk  
**Setup note:** "Clone and launch in under 30 minutes without dev setup"

---

### Workflow 13 — Make.com LinkedIn Messaging via Browserflow + Google Sheets

**Platform:** Make.com  
**Source URLs:**  
- Community template: https://community.make.com/t/automated-linkedin-messaging-outreach-using-google-spreadsheet/59445  
- Setup guide: https://medium.com/@hello_75619/automating-linkedin-outreach-using-browserflow-make-com-and-google-sheets-694adca56507  
- Without Sales Navigator: https://community.make.com/t/template-send-automated-messages-to-linkedin-connections-with-google-sheets-without-sales-navigator/62047  
**Complexity:** Beginner  
**Setup Time:** 1-2 hours  

**Description:**  
Make.com scenario that sends LinkedIn messages on autopilot using a Google Spreadsheet as the prospect list and Browserflow for browser-based message delivery. No Sales Navigator required.

**Step-by-Step Flow:**
```
[Google Sheets — Read prospect list]
   (columns: LinkedIn URL, First Name, Message, Status, Send flag)
        ↓
[Make.com — Trigger when "Send" column = true]
        ↓
[Make.com — Start Browserflow Session]
        ↓
[Browserflow — Navigate to LinkedIn profile]
        ↓
[Browserflow — Send LinkedIn message]
   (uses stored LinkedIn cookies for auth)
        ↓
[Google Sheets — Update status to "Sent"]
        ↓
[Browserflow — Close session]
```

**Setup Steps:**
1. Copy the Google Sheets prospect template
2. In Make.com Templates tab → search "Send LinkedIn Message" → Download Template
3. Import Blueprint via Make.com three-dot menu
4. Connect Google account + Browserflow API key
5. Store LinkedIn cookies in Browserflow (one-time login)
6. Set "Send" = true in sheet to trigger automation

**Connected Tools:**
- Make.com (scenario orchestration)
- Browserflow (LinkedIn browser automation)
- Google Sheets (prospect list + status)

**Architecture Pattern:** Sheet trigger → Browser automation  
**Limitation:** Browser-based (slower than API), requires Browserflow subscription

---

### Workflow 14 — Make.com + Dux-Soup LinkedIn Lead Gen Workflow

**Platform:** Make.com  
**Source URLs:**  
- Integration page: https://www.make.com/en/integrations/dux-soup/linkedin  
- Dux-Soup guide: https://www.dux-soup.com/blog/dux-soup-make-automating-linkedin-lead-gen-workflows  
**Complexity:** Intermediate  
**Setup Time:** 2-3 hours  
**Requirement:** Dux-Soup Turbo or Cloud license for Make integration

**Description:**  
Combines Dux-Soup (LinkedIn Chrome extension for automated profile visits, connection requests, and messaging) with Make.com for multi-platform workflow orchestration and Google Sheets for dashboard/tracking.

**Step-by-Step Flow:**
```
[Dux-Soup — Automated LinkedIn actions:]
   → Visit target profiles (warms leads)
   → Send connection requests
   → Send welcome messages to new connections
        ↓
[Make.com Scenario 1 — Record profile data]
   → Capture: name, location, title, industry, email
   → Write to Google Sheets dashboard
        ↓
[Make.com Scenario 2 — Log sent messages]
   → Add last sent LinkedIn message to profile row in Sheets
        ↓
[Make.com Scenario 3 — Log received messages]
   → Log incoming LinkedIn messages against profile in Sheets
        ↓
[Google Sheets — Full dashboard: prospects, messages, status]
```

**Connected Tools:**
- Dux-Soup (LinkedIn automation Chrome extension)
- Make.com (workflow orchestration — 3 scenarios)
- Google Sheets (CRM dashboard)

**Architecture Pattern:** Chrome Extension Automation → Make.com Data Routing → Sheets Dashboard

---

### Workflow 15 — PhantomBuster LinkedIn Outreach Campaign (Standalone)

**Platform:** PhantomBuster (native)  
**Source URLs:**  
- Use cases: https://discover.phantombuster.com/goal/linkedin-outreach  
- Campaign builder: https://discover.phantombuster.com/use-cases/build-an-outreach-campaign-from-a-linkedin-search  
- LinkedIn Outreach Phantom: https://phantombuster.com/automations/linkedin/4545709793535249/linkedin-outreach  
**Complexity:** Beginner  
**Setup Time:** 30 minutes — 1 hour  

**Description:**  
PhantomBuster's native LinkedIn Outreach flow — no coding required. Build a complete outreach campaign from a LinkedIn search URL with connection requests + follow-up messages, configurable entirely in PhantomBuster's UI.

**Step-by-Step Flow:**
```
[LinkedIn Search URL input (or Sales Navigator URL)]
        ↓
[LinkedIn Search Scraper Phantom]
   → Collects profiles matching search criteria
        ↓
[LinkedIn Profile Scraper Phantom]
   → Enriches each profile with full data
        ↓
[LinkedIn Outreach Phantom]
   → Sends connection requests (with optional note)
   → Monitors acceptance
   → Sends follow-up messages to accepted connections
   → Can chain up to 3 messages in sequence
        ↓
[Export results to CSV / Google Sheets]
```

**Configuration options:**
- Message personalization variables: `{{firstName}}`, `{{company}}`, `{{jobTitle}}`
- Daily send limits (configurable for safety)
- Cookie-based authentication (LinkedIn session)

**Connected Tools:**
- PhantomBuster (all-in-one — scraping + messaging)
- LinkedIn (native)
- Google Sheets / CSV export

**Architecture Pattern:** LinkedIn Search → Scrape → Connection + Message Sequence  
**Safety:** Built-in rate limiting + daily limits  
**Pricing:** PhantomBuster plans from $59/month

---

### Workflow 16 — HeyReach + n8n LinkedIn Automation (with Clay + Trigify + Slack)

**Platform:** n8n + HeyReach  
**Source URLs:**  
- Guide: https://www.heyreach.io/blog/linkedin-automation-n8n  
- Templates: https://www.heyreach.io/n8n-templates  
- Integration: https://www.heyreach.io/integration/n8n  
- Unlimited leads template: https://www.heyreach.io/n8n-templates/get-unlimited-leads-on-linkedin  
**Complexity:** Advanced  
**Setup Time:** 4-6 hours  

**Description:**  
Enterprise-grade LinkedIn automation stack. HeyReach (multi-account LinkedIn sequencer) + n8n orchestration + Clay (data enrichment + ICP scoring) + Trigify (engagement signals) + Slack (human review). MCP Server integration available for Claude-based orchestration.

**Step-by-Step Flow:**
```
[Trigify — Detect LinkedIn engagement signals]
   (someone commented on relevant post, visited profile, etc.)
        ↓
[n8n — Receive Trigify webhook]
        ↓
[Clay — Enrich lead data (150+ data sources)]
   → Company firmographics
   → ICP scoring
   → Intent signals (job postings, funding, tech stack)
        ↓
[n8n — Route based on score]
   → High score → HeyReach campaign
   → Medium score → Slack alert (human review)
   → Low score → discard
        ↓
[HeyReach — Add to LinkedIn sequence:]
   Step 1: Connection request (Day 1)
   Step 2: First message (Day 2-3 after accept)
   Step 3: Follow-up (Day 5-7)
   Step 4: Final touch (Day 10-14)
        ↓
[HubSpot — Sync accepted connections + replies]
        ↓
[Weekly: n8n → HeyReach stats → AI draft report → Email]
```

**Connected Tools:**
- HeyReach (multi-account LinkedIn sequencer)
- n8n (orchestration)
- Clay (enrichment + ICP scoring, 150+ sources)
- Trigify (LinkedIn engagement capture)
- Slack (human-in-the-loop)
- HubSpot (CRM sync)

**Architecture Pattern:** Signal → Enrich → Score → Route → Sequence → CRM  
**Differentiator:** Only LinkedIn automation platform with MCP Server integration (Claude-compatible)  
**Best for:** Agencies and growth teams running high-volume, multi-account outreach

---

### Workflow 17 — AI-Powered LinkedIn Engagement Comment Automation

**Platform:** n8n  
**Source URLs:**  
- Sentiment analysis version: https://n8n.io/workflows/9385-automate-linkedin-engagement-with-gpt-4o-sentiment-analysis-and-smart-comments/  
- Basic version: https://n8n.io/workflows/4357-automate-your-linkedin-engagement-with-ai-powered-comments/  
- Comment replies: https://n8n.io/workflows/7806-automate-linkedin-comment-replies-with-gpt-35-and-track-in-google-sheets/  
**Complexity:** Beginner  
**Setup Time:** 1-2 hours  

**Description:**  
Monitors LinkedIn for relevant posts by keyword, analyzes sentiment, and auto-posts AI-generated comments. Used for brand visibility and warm lead generation — commenters on competitors' posts become your leads.

**Step-by-Step Flow:**
```
[Schedule Trigger — every 24 hours]
        ↓
[Search LinkedIn posts — by keyword (last 24h)]
   (e.g., "marketing analytics", "B2B data", "attribution modeling")
        ↓
[Filter — posts >350 characters, original content only]
        ↓
[GPT-4o — Sentiment analysis of post]
        ↓
[GPT-4o — Generate contextual, thoughtful comment]
   (tailored to post content, not generic)
        ↓
[Unipile API — Post comment on LinkedIn]
        ↓
[Google Sheets — Log post URL + comment + timestamp]
```

**Variant — Comment Reply Automation:**
```
[Schedule Trigger]
        ↓
[LinkedIn API — Monitor comments on your posts]
        ↓
[Filter — new comments only]
        ↓
[GPT — Generate personalized reply]
        ↓
[LinkedIn API — Post reply]
        ↓
[Google Sheets — Track all interactions]
```

**Connected Tools:**
- Unipile (LinkedIn API)
- GPT-4o / Claude claude-4.5-haiku (comment generation)
- Google Sheets (activity log)

**Architecture Pattern:** Keyword Monitor → Sentiment → AI Comment → Engagement  
**B2B use case:** Build topical authority + collect warm leads from comment engagers

---

### Workflow 18 — LinkedIn Lead Generation Auto-DM System with Comment Triggers — Unipile + NocoDB

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/7844-linkedin-lead-generation-auto-dm-system-with-comment-triggers-using-unipile-and-nocodb/  
**Complexity:** Intermediate  
**Setup Time:** 2-3 hours  

**Description:**  
Monitors specific LinkedIn posts for comments containing trigger words (e.g., "interested", "send me", "link"), then automatically sends a DM with a lead magnet to the commenter. Prevents duplicate outreach via NocoDB tracking.

**Step-by-Step Flow:**
```
[Webhook or Schedule — Monitor LinkedIn post comments]
        ↓
[Unipile API — Fetch new comments on target post]
        ↓
[NocoDB — Check if commenter already contacted]
        ↓ (not contacted)
[Filter — comment contains trigger words]
        ↓
[Unipile API — Check connection status with commenter]
        ↓
[Unipile API — Send DM with lead magnet / offer]
        ↓
[NocoDB — Log contact: commenter ID, timestamp, message sent]
```

**Connected Tools:**
- Unipile (LinkedIn API)
- NocoDB (open-source no-code database — deduplication)
- n8n (orchestration)

**Architecture Pattern:** Comment Trigger → Intent Detection → Auto-DM Lead Magnet  
**B2B use case:** Post a "Comment 'REPORT' for our 2026 B2B Analytics Benchmark" → auto-send PDF link via DM

---

### Workflow 19 — Automate LinkedIn Profile Search & Cold Email with OpenAI + Hunter.io

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/4831-automate-linkedin-profile-search-and-cold-email-outreach-with-openai-and-hunter/  
**Complexity:** Beginner  
**Setup Time:** 1-2 hours  

**Description:**  
Searches LinkedIn profiles based on criteria, uses Hunter.io to find verified email addresses, and generates personalized cold emails via OpenAI. Clean LinkedIn → Email bridge workflow.

**Step-by-Step Flow:**
```
[Trigger — Schedule or Manual]
        ↓
[LinkedIn Profile Search (via LinkedIn API or Apify)]
   → Filter by job title, company, location
        ↓
[Extract: Name, Company, LinkedIn URL]
        ↓
[Hunter.io — Find verified email address by name + domain]
        ↓
[OpenAI — Generate personalized cold email]
   (based on profile data + company context)
        ↓
[Email Send — via SMTP or SendGrid]
        ↓
[Log to Google Sheets]
```

**Connected Tools:**
- LinkedIn API / Apify (profile search)
- Hunter.io (email finder)
- OpenAI (email generation)
- SMTP / SendGrid (email delivery)
- Google Sheets (tracking)

**Architecture Pattern:** LinkedIn Search → Email Discovery → AI Email → Send  
**Limitation:** Hunter.io email finding accuracy ~70-80%

---

### Workflow 20 — Automate LinkedIn Outreach with Notion + OpenAI

**Platform:** n8n  
**Source URLs:**  
- Official template: https://n8n.io/workflows/2288-automate-linkedin-outreach-with-notion-and-openai/  
- GitHub JSON: https://github.com/enescingoz/awesome-n8n-templates/blob/main/Notion/Automate%20LinkedIn%20Outreach%20with%20Notion%20and%20OpenAI.json  
**Complexity:** Beginner  
**Setup Time:** 1-2 hours  

**Description:**  
Uses Notion as the editorial calendar and message database. OpenAI reformats/personalizes content for LinkedIn posting. Good for content-driven outreach and thought leadership.

**Step-by-Step Flow:**
```
[Schedule Trigger — daily]
        ↓
[Notion — Fetch today's post from database]
   (status = "Ready to post", date = today)
        ↓
[OpenAI Assistant — Reformat text for LinkedIn]
   → Add formatting, line breaks, hashtags
   → Boost engagement via formatting
        ↓
[LinkedIn API — Post to LinkedIn profile]
   (combined: reformatted text + image from Notion)
        ↓
[Notion — Update row status to "Done"]
```

**Setup requirements:**
1. Notion Integration secret key
2. LinkedIn App (linked to company page) + OAuth
3. OpenAI API key + Assistant created in Assistants tab

**Connected Tools:**
- Notion (content database)
- OpenAI (content formatting)
- LinkedIn API (posting)

**Architecture Pattern:** Content Calendar → AI Format → LinkedIn Publish  
**Best for:** Content-led inbound + outreach strategy (publish → engage reactors → convert)

---

## Additional Notable Workflows (Quick Reference)

| Workflow | URL | Key Use |
|----------|-----|---------|
| LinkedIn Lead Gen with GPT-4o + Apify + Automated Outreach | https://n8n.io/workflows/7182 | Full scrape-to-outreach pipeline |
| Automate LinkedIn lead gen and connection requests with Browserflow | https://n8n.io/workflows/6257 | Browser-based connection automation |
| LinkedIn Profile Scraper & Personalized Outreach — PhantomBuster + GPT-4 | https://n8n.io/workflows/5069 | Scrape + personalize + send |
| Automate LinkedIn engagement — PhantomBuster + OpenAI + Sheets tracking | https://n8n.io/workflows/4586 | Engagement tracking automation |
| Extract & enrich LinkedIn comments to leads — Apify → Sheets/CSV | https://n8n.io/workflows/4635 | Comment-to-lead pipeline |
| Scrape LinkedIn B2B leads with Apify + GPT-4 + approve emails in Sheets | https://n8n.io/workflows/13007 | Human-in-loop B2B pipeline |
| LinkedIn Auto Message Router and Responder | https://n8n.io/workflows/4889 | Inbox automation |
| AI-powered lead gen system with email personalization and LinkedIn | https://n8n.io/workflows/6027 | Email-centric lead gen |
| Generate qualified leads from LinkedIn with Apify + GPT-4 + Airtable | https://n8n.io/workflows/4340 | Airtable-based pipeline |
| Automate cold outreach with Apollo + LinkedIn + Gmail using GPT-4 | https://n8n.io/workflows/8449 | Apollo + Gmail pipeline |
| LinkedIn lead finder & Gemini-powered outreach with Google Sheets | https://n8n.io/workflows/7983 | Gemini-based lead gen |

---

## Architecture Patterns Summary

### Pattern 1: Scrape → AI Personalize → LinkedIn Bot
```
LinkedIn Search / Sales Nav URL
        ↓
Scraper (Apify / PhantomBuster / Bright Data)
        ↓
Profile Data
        ↓
AI (GPT-4 / Gemini / Groq) → Personalized Message
        ↓
LinkedIn Bot (PhantomBuster / Browserflow / Unipile)
        ↓
Google Sheets (Tracking)
```
_Examples: Workflows 1, 3, 5_

---

### Pattern 2: CRM-Triggered → Social Enrich → AI Email
```
HubSpot / Salesforce (new contact)
        ↓
PhantomBuster (LinkedIn scrape)
        ↓
Merge CRM + LinkedIn data
        ↓
GPT → Personalized email
        ↓
Gmail / Outlook → Send
        ↓
CRM → Update
```
_Examples: Workflows 10, 16_

---

### Pattern 3: Signal → Qualify → Multi-channel Outreach
```
Signal Source (job posting / post reaction / comment / funding round)
        ↓
Enrichment (Apollo / Clay / Dropcontact)
        ↓
AI Scoring (ICP match)
        ↓
Route → LinkedIn sequence + Email sequence + optional WhatsApp
        ↓
CRM Sync
```
_Examples: Workflows 7, 9, 6_

---

### Pattern 4: State-Machine Sequence Manager
```
Google Sheets (prospect list + current state)
        ↓
n8n (scheduled check)
        ↓
For each prospect:
  - IF state=new → send connection request
  - IF state=requested AND accepted → send message 1
  - IF state=message1 AND no reply after 5d → send follow-up
  - IF state=replied → stop + mark converted
        ↓
Linked API / Unipile (execution)
        ↓
Google Sheets (state update)
```
_Examples: Workflows 11, 12_

---

### Pattern 5: Content Engagement → Lead Capture
```
Post relevant LinkedIn content (or monitor others' posts)
        ↓
Detect engagers (likers / commenters / reaction-ers)
        ↓
Apify / Unipile → Extract engager profiles
        ↓
AI → Qualify against ICP
        ↓
Auto-DM with lead magnet OR add to outreach sequence
        ↓
Track in Airtable / Sheets
```
_Examples: Workflows 7, 17, 18_

---

## Platform Comparison for B2B Analytics Company

| Platform | LinkedIn Direct API | Safety | Cost | Multi-channel | Best For |
|----------|---------------------|--------|------|---------------|----------|
| n8n | Via nodes (Unipile/PhantomBuster/Linked API) | Medium-High | Low ($20/mo self-hosted) | Yes | Custom complex pipelines |
| Make.com | Via Browserflow / Dux-Soup | Medium | Medium ($9-16/mo) | Limited | Visual no-code scenarios |
| PhantomBuster | Native | Medium | $59+/mo | Via integrations | Standalone LinkedIn campaigns |
| HeyReach | Native multi-account | High | $79+/mo | Via n8n/Zapier | Agency-scale outreach |
| Activepieces | Via integrations | Medium | Free (self-hosted) | Limited | Open-source alternative |
| Zapier | Very limited direct | Low | High | Via tools | CRM sync only, not outreach |

---

## Recommended Stack for B2B Analytics Company

**Lean stack (beginner, fast to launch):**
- n8n (self-hosted) + PhantomBuster + Apify + GPT-4o + Google Sheets
- Start with: Workflow 1 (GPT-4o + PhantomBuster + Sheets)
- Time to first campaign: 1-2 days

**Mid-scale stack (growth phase):**
- n8n + HeyReach + Apollo.io + OpenAI + HubSpot
- Start with: Workflow 16 (HeyReach + n8n playbooks)
- Adds: multi-account safety, CRM sync, sequence management

**Intent-signal-driven stack (mature):**
- n8n + Trigify + Clay + HeyReach + LinkedIn Job Signals + Instantly.ai (email)
- Combines: Workflows 9 + 16 + 6
- Captures: hiring signals + post engagement + profile visits → multichannel outreach

---

## Key Tools Registry

| Tool | Role | Pricing | Notes |
|------|------|---------|-------|
| PhantomBuster | LinkedIn scraping + connection requests | $59-$140/mo | Cookie-based auth; rate limit built-in |
| Apify | LinkedIn scraping (no login required for some actors) | Pay-per-use ~$0.01-0.05/profile | Safest scraping method |
| Unipile | Official LinkedIn API wrapper | from €49/mo (~$55) | Account-safe; no browser automation |
| Linked API | LinkedIn API wrapper | Custom pricing | Full sequence management |
| HeyReach | Multi-account LinkedIn sequencer | $79+/mo | MCP Server available |
| Browserflow | Browser automation for LinkedIn | Subscription | Used in Make.com + n8n |
| Dux-Soup | LinkedIn Chrome extension automation | $55-99/mo Turbo | Make.com integration |
| Clay | Data enrichment (150+ sources) | $149+/mo | Best ICP enrichment platform |
| Apollo.io | Lead database + email verification | $49+/mo | Best for finding decision-makers |
| Trigify | LinkedIn engagement signal detection | Custom | Integrates with HeyReach + n8n |
| Instantly.ai | Email campaign execution | $37+/mo | Best cold email sending platform |
| Hunter.io | Email finder from LinkedIn profiles | $34+/mo | ~70-80% accuracy |
| Groq | LLaMA inference (fast + cheap) | Pay-per-use | Alternative to OpenAI for messages |
| Google Gemini | AI for email/message generation | Pay-per-use | Good OpenAI alternative; Vertex AI |

---

## Safety & Compliance Notes

1. **LinkedIn Terms of Service:** All browser-based automation (Browserflow, PhantomBuster, Dux-Soup) technically violates LinkedIn ToS. Mitigation: rate limits, human-like delays, cookie rotation.

2. **Safer alternatives:** Unipile and Linked API use official LinkedIn APIs where available — significantly lower ban risk.

3. **Daily limits (safe thresholds):**
   - Connection requests: 20-40/day (not weekly limit of ~100)
   - Messages: 50-100/day
   - Profile views: 80-100/day
   - Post reactions/comments: 20-30/day

4. **Account warming:** New LinkedIn accounts need 2-4 weeks of manual activity before automation. Use dedicated accounts, not founder's personal profile.

5. **GDPR/Privacy:** LinkedIn data scraping for personal data of EU residents requires lawful basis. B2B outreach to professional email addresses generally falls under legitimate interest.

---

## Template Repositories

- **n8n official library:** https://n8n.io/workflows/ (9,167+ templates; filter by "LinkedIn" or "lead generation")
- **n8n lead gen category:** https://n8n.io/workflows/categories/lead-generation/ (627 workflows)
- **Awesome n8n templates (GitHub):** https://github.com/enescingoz/awesome-n8n-templates (280+ templates including LinkedIn)
- **HeyReach n8n templates:** https://www.heyreach.io/n8n-templates (battle-tested GTM playbooks)
- **FlowKit LinkedIn workflow:** https://www.flowkit.in/workflows/linkedin-lead-generation-and-outreach-automation
- **GrowwStacks Apollo+LinkedIn:** https://growwstacks.com/workflows/outreach-for-your-product-using-apollo-linkedin-gpt-41-and-sendgrid
- **PhantomBuster use cases:** https://discover.phantombuster.com/goal/linkedin-outreach
- **Make.com community templates:** https://community.make.com (search "LinkedIn outreach")
