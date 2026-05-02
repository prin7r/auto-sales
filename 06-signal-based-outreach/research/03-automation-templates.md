# Signal-Based Outreach: Automation Workflows & Templates

**Research Date:** April 2026  
**Context:** B2B marketing analytics company — automations for detecting buying signals and triggering fully automated outreach  
**Scope:** n8n, Make.com, process engine automations, intent-based pipelines

---

## Table of Contents

1. [Workflow #1: LinkedIn Hiring Signal → Personalized Outreach (n8n)](#workflow-1)
2. [Workflow #2: Multi-Company Website Visitor Detection (n8n + RB2B)](#workflow-2)
3. [Workflow #3: Website Visitor Page-View History & Multi-Day Engagement (n8n + RB2B)](#workflow-3)
4. [Workflow #4: Crunchbase Funding Round Intelligence → Google Sheets (n8n)](#workflow-4)
5. [Workflow #5: Real-Time Crunchbase Monitoring + AI Summaries + Email Alerts (n8n)](#workflow-5)
6. [Workflow #6: Automated Lead Capture, Scoring & CRM Integration (n8n)](#workflow-6)
7. [Workflow #7: Website Lead Capture → Apollo Enrichment → HubSpot + Gmail (n8n)](#workflow-7)
8. [Workflow #8: LinkedIn Job Change Monitoring with Airtop (n8n)](#workflow-8)
9. [Workflow #9: LinkedIn Profile Change Tracking → Slack Alerts (n8n)](#workflow-9)
10. [Workflow #10: Buying-Intent Lead Detection on Twitter & Instagram (n8n)](#workflow-10)
11. [Workflow #11: Competitor Monitoring Across 6 Platforms (n8n + Piloterr)](#workflow-11)
12. [Workflow #12: Signal-Led ICP Pipeline (HeyReach + n8n + Clay)](#workflow-12)
13. [Workflow #13: Social Media Analysis → Automated Email Generation (n8n)](#workflow-13)
14. [Workflow #14: Lead Enrichment & Personalized Outreach via HubSpot + PhantomBuster + GPT (n8n)](#workflow-14)
15. [Workflow #15: LinkedIn Lead Gen + AI Outreach via Apollo & Instantly (n8n)](#workflow-15)
16. [Workflow #16: Leadfeeder + Clearbit Visitor Enrichment → Google Sheets (n8n)](#workflow-16)
17. [Workflow #17: Cold Outreach Pipeline: Apollo + LinkedIn + Gmail + GPT-4o (n8n)](#workflow-17)
18. [Workflow #18: Post Engager Auto-DM Flow (Trigify + n8n + HeyReach)](#workflow-18)
19. [Workflow #19: Sales Prospect Research & Outreach Prep: Apollo + Linkup AI + LinkedIn (n8n)](#workflow-19)
20. [Workflow #20: Narrative Threat/Opportunity Detection → Early-Warning Outreach (n8n + AskRally)](#workflow-20)

---

## Workflow #1 {#workflow-1}

### Generate Personalized Sales Outreach from LinkedIn Job Signals

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/9219-generate-personalized-sales-outreach-from-linkedin-job-signals-with-apify-and-google-gemini/  
**Category:** LinkedIn Hiring Signal Detection + Outreach  
**Complexity:** Intermediate  
**Estimated Setup Time:** 45–90 minutes

#### Signal Logic

Companies actively hiring for specific roles (e.g., "ML Engineer," "Data Analyst," "Marketing Analytics Manager") are a direct proxy for budget availability and unsolved problems. This workflow turns LinkedIn job postings into a fully automated outreach pipeline.

#### Step-by-Step Process

```
[SIGNAL TRIGGER]
     |
     v
1. Apify Actor (LinkedIn Job Scraper)
   — Scrapes LinkedIn job listings matching configurable search terms
   — Filters by: company size, industry, location, posting date (<30 days)
   — Outputs: company name, job URL, job description, company URL
     |
     v
2. Filter / Qualification Node
   — Removes listings outside ICP criteria
   — Deduplicates by company domain
     |
     v
3. Apollo.io API (Decision-Maker Lookup)
   — Queries Apollo for VP / Director / C-Level contacts at each company
   — Enriches with: verified email, LinkedIn URL, title, seniority
     |
     v
4. Google Sheets (Lead Register)
   — Appends enriched lead: name, title, email, company, job signal URL
     |
     v
5. Google Gemini AI (Personalization)
   — Generates unique cold email referencing the specific job they're hiring for
   — Draft format: pain point reference → value prop → CTA
     |
     v
6. [OUTPUT] Email draft ready in sheet / Gmail draft / Instantly campaign
```

#### Connected Tools
| Tool | Role |
|------|------|
| Apify | LinkedIn job listing scraper |
| Apollo.io | Decision-maker lookup + email enrichment |
| Google Gemini | AI email personalization |
| Google Sheets | Lead register & output |
| n8n | Orchestration |

#### Architecture Diagram

```
LinkedIn (Apify scrape)
        |
   [Job Filter]
        |
   [Apollo Lookup]
        |
   [Google Sheets log]
        |
   [Gemini AI draft]
        |
   [Email / CRM push]
```

---

## Workflow #2 {#workflow-2}

### Multi-Company Website Visitor Detection → Slack Alert

**Platform:** n8n + RB2B  
**Source URL:** https://support.rb2b.com/en/articles/12858721-n8n-workflow-detecting-when-multiple-people-from-the-same-company-visit-your-website  
**Category:** Website Visitor Identification + Account-Level Signal  
**Complexity:** Moderate (10 nodes)  
**Estimated Setup Time:** 30–45 minutes

#### Signal Logic

When 2+ individuals from the same company visit your site, it signals active team evaluation — a strong buying signal. This workflow fires a Slack alert the moment that threshold is crossed, enabling immediate sales follow-up.

#### Step-by-Step Process

```
[SIGNAL TRIGGER]
RB2B Webhook — fires on every identified website visitor
     |
     v
1. Visitor Normalization (Code Node)
   — Extracts: identity_key (LinkedIn URL preferred, email fallback),
     company name, email, visitor name, timestamp
     |
     v
2. Account Lookup (Google Sheets: RB2B_Account_Visits)
   — Queries sheet using company name as key
     |
     v
3. IF Branch: Is this company already tracked?
   |                        |
[FALSE: New Company]   [TRUE: Existing Company]
     |                        |
4a. Build initial record   4b. Parse stored visitor JSON array
    (company + 1 visitor)      Deduplicate by email/name
    Append to Sheet            Increment unique_visitor_count
                               Update last_seen timestamp
                               Update Google Sheet row
                                    |
                               5. IF Alert Trigger:
                                  unique_visitor_count > 1
                                  AND company_name populated?
                                    |
                               6. Slack Notification
                                  — Company name + website
                                  — Bulleted list of individual visitors
                                  — Sent to designated sales channel
```

#### Connected Tools
| Tool | Role |
|------|------|
| RB2B | Person-level website visitor identification |
| Google Sheets (3 sheets) | Person Visits, Page Visits, Account Visits |
| Slack | Real-time sales alert |
| n8n | Orchestration + conditional logic |

#### Architecture Diagram

```
[RB2B Webhook] → [Normalize] → [Sheet Lookup]
                                      |
                          [New] ←→ [Existing]
                            |          |
                         [Append]  [Update + Dedup]
                                       |
                               [Threshold IF]
                                       |
                               [Slack Alert]
```

**Prerequisites:** Working RB2B account + pixel installed, Normalize Visitor code node from RB2B docs, Google Sheets with 3-tab structure, Slack workspace admin access.

---

## Workflow #3 {#workflow-3}

### RB2B Visitor Page-View History & Multi-Day Engagement Tracking

**Platform:** n8n + RB2B  
**Source URL:** https://support.rb2b.com/en/articles/12844304-n8n-workflow-tracking-page-views-visit-history-and-multi-day-engagement-with-rb2b  
**Category:** Website Visitor Identification + Engagement Scoring  
**Complexity:** Moderate  
**Estimated Setup Time:** 2–4 hours

#### Signal Logic

A prospect who visits your pricing page 3 times across 4 different days is far hotter than a one-time visitor. This workflow builds a full chronological engagement profile per visitor enabling intent scoring based on multi-day behavior.

#### Step-by-Step Process

```
[SIGNAL TRIGGER]
RB2B Webhook (every page visit)
     |
     v
1. Data Normalization (Code Node)
   — identity_key: LinkedIn URL (preferred) → Business Email (fallback)
   — Standardize: names, company, page URL, referrer, timestamp
     |
     v
2. Raw Event Log
   — Append to RB2B_Page_Visits sheet (17 columns)
   — Full audit trail: identity_key, timestamp, URL, referrer, all profile fields
     |
     v
3. Profile Lookup
   — Query RB2B_Person_Visits using identity_key
     |
     v
4. IF Branch: New vs. Returning Visitor
   |                              |
[NEW VISITOR]              [RETURNING VISITOR]
Initialize row:            Update existing row:
- page_views: 1            - Increment page_views
- first_seen = last_seen   - Refresh last_seen
- single page history      - Append to all_pages array
- unique_days: [today]     - Recalculate unique_days_count
                           - Preserve first_seen
     |                              |
     v                              v
5. Write to RB2B_Person_Visits (21 columns)
   — Aggregated profile: page_views, unique_days_count,
     all_pages (JSON), first_seen, last_seen, profile data
```

#### Connected Tools
| Tool | Role |
|------|------|
| RB2B | Person-level visitor identification |
| Google Sheets (2 sheets) | RB2B_Page_Visits (raw), RB2B_Person_Visits (aggregated) |
| n8n | Orchestration + JSON array manipulation |

#### Output Data Enables
- Lead scoring based on visit frequency and recency
- Trigger outreach when `unique_days_count >= 3` (configurable)
- Feed into CRM as enriched intent signals

#### Architecture Diagram

```
[RB2B Webhook] → [Normalize] → [Log to Page_Visits]
                                       |
                              [Profile Lookup]
                                       |
                         [New] ←────→ [Returning]
                           |               |
                       [Init Row]   [Update + Recalculate]
                                       |
                              [Write Person_Visits]
                                       |
                              [→ Lead Scoring Trigger]
```

---

## Workflow #4 {#workflow-4}

### Automated Funding Intelligence: Crunchbase → Google Sheets

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/4730-automated-funding-intelligence-crunchbase-to-google-sheets-tracking-workflow/  
**Category:** Funding Event Alert Pipeline  
**Complexity:** Moderate  
**Estimated Setup Time:** 15–30 minutes

#### Signal Logic

Companies that just closed a funding round have budget, momentum, and pressure to deploy capital. This is prime time for outreach — especially if they're hiring or expanding into analytics. This workflow monitors Crunchbase continuously and feeds funding events directly into a spreadsheet for sales review or CRM push.

#### Step-by-Step Process

```
[SCHEDULE TRIGGER] (daily/hourly cron)
     |
     v
1. Crunchbase API Query
   — Parameters: funding_type (Series A/B/C, Seed), date range, geography, sector
   — Returns: company name, funding amount, round type, investor list, date
     |
     v
2. Data Transformation (n8n Set/Code Node)
   — Parse and normalize API response
   — Extract: company URL, LinkedIn, monthly traffic, company size, HQ location
     |
     v
3. Deduplication Check
   — Compare against existing Google Sheet rows
   — Skip already-logged rounds
     |
     v
4. Google Sheets Append
   — Adds row: company, funding_amount, round, investors, date, LinkedIn, traffic, size
     |
     v
5. [OPTIONAL] CRM Push / Alert
   — Trigger Slack notification for rounds above threshold (e.g., >$5M)
   — Push company to HubSpot as new prospect
```

#### Connected Tools
| Tool | Role |
|------|------|
| Crunchbase API | Funding data source (10+ data points) |
| Google Sheets | Funding event tracking database |
| n8n | Orchestration + dedup logic |
| Slack / HubSpot (optional) | Alert + CRM enrichment |

#### Architecture Diagram

```
[Cron Trigger]
      |
[Crunchbase API]
      |
[Transform + Normalize]
      |
[Dedup Check (Sheet)]
      |
[Append to Sheet]
      |
[IF amount > threshold]
      |
[Slack Alert + CRM Push]
```

**Required Credentials:** Crunchbase Basic or Pro API key, Google Sheets OAuth.

---

## Workflow #5 {#workflow-5}

### Real-Time Crunchbase Monitoring + AI Summaries + Email Alerts

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/4792-real-time-startup-intelligence-crunchbase-monitoring-with-ai-summaries-and-email-alerts/  
**Category:** Funding Event Alert Pipeline + AI Summarization  
**Complexity:** Moderate  
**Estimated Setup Time:** 30–45 minutes

#### Signal Logic

Extends Workflow #4 with AI-powered summarization — instead of raw data rows, sales reps receive a curated narrative explaining *why* a specific funding event matters and what the company is likely spending on. Enables personalized outreach within hours of announcement.

#### Step-by-Step Process

```
[SCHEDULE TRIGGER]
     |
     v
1. Crunchbase API Query
   — Pulls recent funding events for monitored sectors/geographies
     |
     v
2. AI Summary Generation (Claude AI)
   — Inputs: company description, funding amount, round type, sector, investor names
   — Outputs: 2-3 sentence summary explaining business context + relevance to ICP
     |
     v
3. Alert Content Assembly
   — Combines: company name, funding amount, summary, LinkedIn URL, outreach suggestion
     |
     v
4. Email Dispatch
   — Sends formatted HTML email to sales team / SDR
   — Frequency: configurable (daily digest or real-time)
     |
     v
5. [OPTIONAL] Log to Google Sheets
```

#### Connected Tools
| Tool | Role |
|------|------|
| Crunchbase | Startup + funding data source |
| Claude AI | AI summarization of funding context |
| Email Service (SMTP/Gmail) | Alert distribution |
| Google Sheets (optional) | Logging |
| n8n | Orchestration |

#### Architecture Diagram

```
[Schedule Trigger]
       |
[Crunchbase API]
       |
[Claude AI Summary]
       |
[Alert Assembly]
       |
[Email Dispatch] → [Sales Team]
       |
[Sheet Log (optional)]
```

---

## Workflow #6 {#workflow-6}

### Automated Lead Capture, Scoring & CRM Integration

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/7343-automated-lead-capture-scoring-and-crm-integration-with-hubspot-clearbit-and-slack/  
**Category:** CRM Enrichment + Intent Scoring  
**Complexity:** Intermediate–Advanced  
**Estimated Setup Time:** 30–60 minutes

#### Signal Logic

Inbound form submissions or demo requests trigger immediate enrichment + scoring. High-intent leads (Clearbit firmographic fit + engagement signals) are routed to immediate sales follow-up; lower-scored leads enter nurture sequences.

#### Step-by-Step Process

```
[WEBHOOK / FORM TRIGGER]
Lead data arrives (name, email, company)
     |
     v
1. Data Validation
   — Email format check, domain verification
   — Flag disposable/personal email domains
     |
     v
2. Clearbit Enrichment
   — Company: size, industry, tech stack, funding, revenue estimate
   — Person: title, seniority, LinkedIn URL
     |
     v
3. Lead Scoring Engine (Code Node)
   — Score 0–100 based on:
     * Company size (ICP fit)
     * Industry match
     * Technology signals (uses competing/complementary tools?)
     * Role seniority
     * Engagement depth (pages visited, content downloaded)
     |
     v
4. Conditional Routing (IF nodes)
   — Score >= 70: Hot lead → immediate routing
   — Score 40–69: Warm → nurture sequence
   — Score <40: Low priority → newsletter only
     |
     v
5. HubSpot CRM Sync
   — Create/update contact + company record
   — Set lifecycle stage + lead score property
   — Assign to sales rep based on territory rules
     |
     v
6. Slack Alert
   — Notifies assigned rep with enriched summary
   — Company name, score, role, key signals
```

#### Connected Tools
| Tool | Role |
|------|------|
| HubSpot | CRM for lead storage and pipeline management |
| Clearbit | Firmographic + technographic enrichment |
| Slack | Real-time sales team notification |
| n8n | Orchestration + scoring logic |

#### Architecture Diagram

```
[Webhook Trigger]
       |
[Validate Email]
       |
[Clearbit Enrich]
       |
[Score (0-100)]
       |
[Route: Hot / Warm / Cold]
       |        |        |
[HubSpot] [Nurture] [Newsletter]
       |
[Slack Alert]
```

**Prerequisites:** HubSpot, Clearbit, Slack accounts; ~30–45 min for API credential setup.

---

## Workflow #7 {#workflow-7}

### Website Lead Capture → Apollo Enrichment → HubSpot + Gmail

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/4618-website-lead-capture-with-apolloio-enrichment-hubspot-storage-and-gmail-notifications/  
**Category:** CRM Enrichment Workflow  
**Complexity:** Moderate  
**Estimated Setup Time:** 30–45 minutes

#### Signal Logic

Website form completion (demo request, trial signup, content download) is a strong intent signal. This workflow enriches the lead with Apollo firmographic data immediately, routes to HubSpot, and triggers an instant Gmail notification to SDR.

#### Step-by-Step Process

```
[FORM SUBMISSION TRIGGER]
     |
     v
1. Lead Capture
   — Extract: name, email, company, role, message
     |
     v
2. Apollo.io Enrichment
   — Lookup by email domain: company size, industry, location
   — Lookup by email: job title, seniority, LinkedIn profile URL
   — Verify email deliverability
     |
     v
3. HubSpot CRM Sync
   — Create contact record with enriched data
   — Set deal stage and assign pipeline
   — Link company record
     |
     v
4. Gmail Notification
   — SDR receives: lead name, company, title, LinkedIn, Apollo enrichment summary
   — Subject: "[HOT LEAD] {company} — {role} just signed up"
     |
     v
5. [OPTIONAL] Assign follow-up task in HubSpot
```

#### Connected Tools
| Tool | Role |
|------|------|
| Apollo.io | Contact + company enrichment |
| HubSpot | CRM storage and pipeline |
| Gmail | SDR notification |
| n8n | Orchestration |

#### Architecture Diagram

```
[Form Trigger] → [Apollo Enrich] → [HubSpot Sync] → [Gmail Alert]
```

---

## Workflow #8 {#workflow-8}

### LinkedIn Job Change Monitoring with Airtop

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/4207-monitoring-job-changes-on-linkedin-with-airtop/  
**Category:** Job Change Monitoring + Outreach Trigger  
**Complexity:** Intermediate  
**Estimated Setup Time:** 30–60 minutes

#### Signal Logic

A former champion who moves to a new company is your warmest possible lead — they already know your product. A new decision-maker who just joined is a fresh relationship to build before incumbents lock in. This workflow monitors LinkedIn job change feeds and triggers alerts + CRM updates automatically.

#### Step-by-Step Process

```
[MANUAL / SCHEDULED TRIGGER]
     |
     v
1. Airtop Browser Automation
   — Navigates to LinkedIn "Job Changes" feed (your network)
   — Extracts: person name, old company → new company, new role, LinkedIn URL
   — Processes 5 job changes at a time (pagination loop)
     |
     v
2. Data Extraction & Normalization
   — Parse structured job change data
   — Classify: champion_moved / new_decision_maker / former_customer
     |
     v
3. CRM Lookup (HubSpot / Salesforce)
   — Check if person already exists in CRM
   — Retrieve deal history, past interactions
     |
     v
4. Conditional Routing
   — Former customer at new company → Hot alert to AE
   — Known champion who moved → AE notification + LinkedIn draft
   — New DM at existing prospect → SDR assignment
     |
     v
5. Slack / Email Alert
   — Person name, new role, company, LinkedIn URL
   — Suggested outreach angle based on classification
     |
     v
6. CRM Update
   — Create/update contact record at new company
   — Tag: "job_change_signal"
```

#### Connected Tools
| Tool | Role |
|------|------|
| Airtop | Browser automation for LinkedIn scraping |
| LinkedIn | Job change data source |
| HubSpot / Salesforce (optional) | CRM lookup + update |
| Slack | Sales team alert |
| n8n | Orchestration + classification logic |

#### Architecture Diagram

```
[Trigger] → [Airtop LinkedIn Scrape] → [Normalize]
                                             |
                                       [CRM Lookup]
                                             |
                               [Champion / New DM / Former Customer]
                                             |
                                    [Slack Alert + CRM Update]
```

---

## Workflow #9 {#workflow-9}

### LinkedIn Profile Change Tracking → Google Sheets + Slack

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/5052-track-linkedin-profile-changes-with-google-sheets-and-slack-notifications/  
**Category:** Job Change Monitoring / Technographic Signal  
**Complexity:** Moderate  
**Estimated Setup Time:** 15–30 minutes

#### Signal Logic

Profile updates (new title, new company, new skills) on LinkedIn signal career transitions, promotions, or new technology adoptions — all relevant buying signal triggers.

#### Step-by-Step Process

```
[SCHEDULED TRIGGER] (daily)
     |
     v
1. LinkedIn Profile Data Fetch
   — Ghost Genius API: fetches profile snapshot for monitored contacts
   — Fields: current title, company, skills, education, summary
     |
     v
2. Change Detection
   — Compare fetched data vs. baseline stored in Google Sheets
   — Flag: title_changed, company_changed, skills_added
     |
     v
3. Google Sheets Update
   — Store new profile snapshot as current baseline
   — Log change event with timestamp
     |
     v
4. Conditional Alert (IF change detected)
   — Slack message: contact name + what changed + LinkedIn URL
   — Route to appropriate rep/sequence based on change type
```

#### Connected Tools
| Tool | Role |
|------|------|
| Ghost Genius API | LinkedIn profile data extraction |
| Google Sheets | Profile baseline storage + change log |
| Slack | Change alert notification |
| n8n | Orchestration + diff logic |

#### Architecture Diagram

```
[Schedule] → [LinkedIn Fetch (Ghost Genius)] → [Compare vs. Sheet]
                                                       |
                                              [Change Detected?]
                                                       |
                                          [Update Sheet + Slack Alert]
```

---

## Workflow #10 {#workflow-10}

### Buying-Intent Lead Detection on Twitter & Instagram → Notion CRM + Slack

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/12600-identify-buying-intent-leads-on-twitter-and-instagram-with-slack-and-notion-crm/  
**Category:** Social Listening + Intent Signal Detection  
**Complexity:** Moderate  
**Estimated Setup Time:** 2–4 hours

#### Signal Logic

People posting on Twitter/Instagram with language like "looking for analytics tool," "anyone use X for B2B attribution," or "our current solution isn't working" are expressing buying intent in public. This workflow monitors for those signals 24/7 and routes qualified leads to CRM.

#### Step-by-Step Process

```
[SCHEDULE / WEBHOOK TRIGGER]
     |
     v
1. Social Media Monitoring
   — Twitter API: keyword search for intent phrases + competitor mentions
   — Instagram scrape: hashtag + mention monitoring
   — Keywords: configurable (e.g., "marketing analytics," "B2B attribution," "looking for [tool category]")
     |
     v
2. Intent Classification (AI Node)
   — Classify each post: Low / Medium / High intent
   — Extract: problem statement, mentioned competitors, contact info signals
   — Filter noise: remove retweets, bots, irrelevant mentions
     |
     v
3. Profile Enrichment
   — Look up Twitter/Instagram user → company via LinkedIn
   — Classify: ICP fit, company size, industry
     |
     v
4. Notion CRM Entry
   — Create lead record: username, platform, post content, intent level, company, LinkedIn
     |
     v
5. Slack Alert
   — Notify sales team: "High-intent lead on Twitter — [username] at [company]"
   — Include post excerpt + suggested response angle
     |
     v
6. [OPTIONAL] Automated reply draft or DM sequence trigger
```

#### Connected Tools
| Tool | Role |
|------|------|
| Twitter API | Intent signal source |
| Instagram (scraper) | Intent signal source |
| AI/LLM Node | Intent classification + noise filtering |
| Notion | CRM for lead storage |
| Slack | Real-time alert |
| n8n | Orchestration |

#### Architecture Diagram

```
[Twitter API] ──┐
                ├──→ [Intent Classifier] → [ICP Filter] → [Notion CRM]
[Instagram] ───┘                                                |
                                                         [Slack Alert]
```

---

## Workflow #11 {#workflow-11}

### Automated Competitor Monitoring Across 6 Platforms

**Platform:** n8n + Piloterr  
**Source URL:** https://www.piloterr.com/templates/how-create-automated-competitor-monitoring-system-n8n  
**Category:** Competitor Monitoring + Technographic Change Detection  
**Complexity:** Intermediate  
**Estimated Setup Time:** 45–90 minutes

#### Signal Logic

Competitor pricing changes, new product launches, employee headcount shifts, and review spikes are all signals. When a competitor raises prices or loses G2 rating, it's the perfect window to reach out to their customers. This workflow monitors all of it daily.

#### Step-by-Step Process

```
[DAILY SCHEDULE TRIGGER]
     |
     v
1. Competitor List Load (Google Sheets)
   — Reads competitor names, domains, LinkedIn URLs from input sheet
     |
     v
2. Multi-Source Extraction via Piloterr API (parallel)
   — LinkedIn Company Info: headcount, recent posts, job openings
   — G2 Product Info: rating, review count, category ranking
   — Trustpilot: rating changes, new reviews
   — Indeed: employer rating, recent reviews (hiring signal)
   — Crunchbase: funding status, recent rounds
   — Website: change detection via hash comparison
     |
     v
3. Change Detection Logic
   — Compare each metric vs. last stored value
   — Flag: rating_drop, headcount_change, new_funding, website_change, new_reviews
     |
     v
4. Data Consolidation
   — Aggregate all changes into unified competitive intelligence report
     |
     v
5. Google Sheets Update
   — Write latest values + change flags with timestamp
     |
     v
6. Alert (conditional on significant change)
   — Slack/email: what changed, which competitor, recommended action
     (e.g., "Competitor X dropped 0.4 stars on G2 → outreach their unhappy customers")
```

#### Connected Tools
| Tool | Role |
|------|------|
| Piloterr API | Multi-platform data extraction (LinkedIn, G2, Trustpilot, Indeed, Crunchbase, Web) |
| Google Sheets | Input (competitor list) + Output (intelligence database) |
| Slack / Email | Alert on significant changes |
| n8n | Orchestration + change detection |

#### Architecture Diagram

```
[Google Sheets: Competitor List]
           |
    [For Each Competitor]
           |
   ┌───────┼────────┐
[LinkedIn][G2][Trustpilot][Indeed][Crunchbase][Website]
   └───────┼────────┘
           |
    [Change Detection]
           |
   [Update Sheet + Alert]
```

---

## Workflow #12 {#workflow-12}

### Signal-Led ICP Pipeline: Clay + AI + HeyReach Dual Campaign

**Platform:** n8n + HeyReach + Clay  
**Source URL:** https://www.heyreach.io/blog/linkedin-automation-n8n  
**Category:** Signal-Based LinkedIn Outreach  
**Complexity:** Intermediate  
**Estimated Setup Time:** 60–90 minutes

#### Signal Logic

Two layered signals qualify and route prospects automatically: (A) company is actively hiring for a role your product helps with (growth signal), and (B) a key employee recently left (pain signal — restructuring / new leadership gap). Each signal type gets its own campaign with tailored messaging.

#### Step-by-Step Process

```
[LEAD IMPORT TRIGGER]
Leads imported into Clay workbook
     |
     v
1. ICP Filtering (Clay)
   — Company size: 2–50 employees
   — Target roles: configurable by vertial
   — Industry match check
     |
     v
2. AI Classifier (Claude / GPT)
   — Output: { icp: true|false, reason: "...", alt_industry: "..." }
   — Log classifier reasoning for audit trail
   — Skip if FirstName missing
     |
     v
3. Signal Layer A: Job Postings
   — Check: does company have relevant job postings ≤30 days old?
   — Source: LinkedIn job scraper / Piloterr
     |
     v
4. Signal Layer B: Employee Exits
   — Check: did a key employee leave ≤120 days ago?
   — Source: LinkedIn job change data
     |
     v
5. Campaign Routing (n8n IF nodes)
   — Signal A only → HeyReach Campaign 1
     Message references the job they're hiring for
   — Signal B only → HeyReach Campaign 2
     Message references departed employee / restructuring
   — Both signals → Campaign 1 (stronger signal priority)
   — No signals → Hold/queue for future check
     |
     v
6. HeyReach LinkedIn Outreach
   — Automated connection request + follow-up message sequence
   — Personalized opener referencing the specific signal detected
```

#### Connected Tools
| Tool | Role |
|------|------|
| Clay | Lead import + ICP filtering |
| Claude / GPT | AI ICP classification |
| Piloterr / LinkedIn scraper | Job posting + employee exit data |
| HeyReach | LinkedIn outreach automation (dual campaigns) |
| n8n | Orchestration + routing logic |

#### Architecture Diagram

```
[Clay Import]
      |
[AI ICP Classifier]
      |
[Signal A Check] [Signal B Check]
      |                 |
[Job Postings]    [Employee Exits]
      |                 |
      └────────┬─────────┘
               |
    [Campaign Router (n8n)]
        |              |
[HeyReach C1]   [HeyReach C2]
(Hiring msg)   (Exit msg)
```

---

## Workflow #13 {#workflow-13}

### Social Media Analysis → Automated Email Generation

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/2823-social-media-analysis-and-automated-email-generation/  
**Category:** Social Listening + Outreach Trigger  
**Complexity:** Moderate–Advanced  
**Estimated Setup Time:** 30–60 minutes

#### Signal Logic

Monitors social media engagement patterns and audience discussions about your product category. When significant trend or sentiment shift is detected, automatically generates and sends targeted email campaigns to relevant prospect segments.

#### Step-by-Step Process

```
[SCHEDULE / WEBHOOK TRIGGER]
     |
     v
1. Social Media Data Collection
   — Extract posts, engagement metrics, audience interactions
   — Platforms: Twitter, LinkedIn, Reddit (configurable)
   — Filter by: keywords, hashtags, competitor mentions, category discussions
     |
     v
2. Content Analysis
   — Identify trends, sentiment shifts, key themes
   — Categorize: product complaints, category research, competitor switching signals
     |
     v
3. Insight Generation
   — Synthesize findings: what are prospects struggling with?
   — Segment: which ICP segments are most active?
     |
     v
4. Email Content Generation (AI Node)
   — Draft email copy referencing the observed trend/pain point
   — Personalize by segment
     |
     v
5. Email Distribution
   — Send to relevant prospect lists via SMTP/email platform
   — Log: sent count, segment, trigger event
```

#### Connected Tools
| Tool | Role |
|------|------|
| Social Media APIs / Scrapers | Data collection (Twitter, LinkedIn, Reddit) |
| AI/LLM Node | Analysis + email generation |
| Email service (SMTP/Mailchimp) | Distribution |
| Database (optional) | Audit log |
| n8n | Orchestration |

#### Architecture Diagram

```
[Social APIs] → [Collect] → [Analyze] → [AI Draft] → [Email Send]
```

---

## Workflow #14 {#workflow-14}

### Lead Enrichment & Personalized Outreach: HubSpot + PhantomBuster + GPT

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/7233-automate-lead-enrichment-and-personalized-outreach-with-hubspot-phantombuster-and-gpt/  
**Category:** CRM Enrichment + Signal-Based Outreach  
**Complexity:** Moderate  
**Estimated Setup Time:** 15–30 minutes

#### Signal Logic

Takes existing HubSpot leads and enriches them with social signals (recent LinkedIn activity, recent company news) via PhantomBuster, then generates highly personalized outreach using an LLM (GPT-4o or claude-4.5-haiku recommended). Outreach references real-time context, dramatically improving reply rates.

#### Step-by-Step Process

```
[SCHEDULE / MANUAL TRIGGER]
     |
     v
1. HubSpot Lead Pull
   — Fetch contacts from specified list/stage
   — Filter: uncontacted leads added in last 7 days
     |
     v
2. PhantomBuster Enrichment
   — LinkedIn profile scrape: recent posts, activity, job history
   — Company enrichment: recent news, team growth
     |
     v
3. GPT Personalization
   — Input: lead name, title, company, LinkedIn activity, news
   — Output: personalized 3-sentence opener + CTA
   — Format: plain text (email) or LinkedIn message
     |
     v
4. HubSpot Outreach Delivery
   — Create task for SDR with generated message
   — Log outreach attempt in contact timeline
   — OR: Send via connected email sequence
```

#### Connected Tools
| Tool | Role |
|------|------|
| HubSpot | CRM source + outreach delivery |
| PhantomBuster | LinkedIn + social signal enrichment |
| GPT-4o / claude-4.5-haiku | Message personalization |
| n8n | Orchestration |

#### Architecture Diagram

```
[HubSpot] → [PhantomBuster Enrich] → [AI Draft] → [HubSpot Task/Send]
```

---

## Workflow #15 {#workflow-15}

### Automated LinkedIn Lead Gen + AI Outreach: Apollo + Instantly

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/11647-automated-linkedin-lead-generation-and-ai-personalized-outreach-with-apollo-and-instantly/  
**Category:** Full-Stack Outbound Pipeline  
**Complexity:** Intermediate  
**Estimated Setup Time:** 30–45 minutes

#### Signal Logic

Combines LinkedIn prospect discovery with Apollo enrichment and Claude-generated personalization, delivered at scale via Instantly. The signal trigger is ICP criteria match (job title + company size + industry) rather than a behavioral event.

#### Step-by-Step Process

```
[FORM / AIRTABLE TRIGGER]
ICP targeting criteria input: job titles, company size, location, keywords, campaign ID
     |
     v
1. LinkedIn Lead Discovery
   — LinkedIn search or Apify actor
   — Extract: names, company, title, LinkedIn URL
     |
     v
2. Apollo Enrichment
   — Verified email addresses
   — Firmographic data, seniority, direct dial
     |
     v
3. Claude AI Personalization
   — Generate unique email for each prospect
   — Reference: company context, role, potential pain points
     |
     v
4. Instantly Campaign Launch
   — Add lead to active email campaign
   — Track: opens, clicks, replies
     |
     v
5. Results Logging
   — Campaign analytics to Google Sheets / Airtable
   — Flag responders for CRM sync
```

#### Connected Tools
| Tool | Role |
|------|------|
| LinkedIn / Apify | Lead discovery |
| Apollo | Contact enrichment + email verification |
| Claude AI | Message personalization |
| Instantly | Email campaign delivery |
| Google Sheets / Airtable | Campaign tracking |
| n8n | Orchestration |

#### Architecture Diagram

```
[ICP Criteria Input]
        |
[LinkedIn Discovery]
        |
[Apollo Enrich]
        |
[Claude Personalize]
        |
[Instantly Campaign]
        |
[Analytics Log]
```

---

## Workflow #16 {#workflow-16}

### Leadfeeder + Clearbit Visitor Enrichment → Google Sheets

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/2113-enrich-website-visitors-with-leadfeeder-and-clearbit-and-save-to-google-sheets/  
**Category:** Website Visitor Identification  
**Complexity:** Moderate  
**Estimated Setup Time:** 15–30 minutes

#### Signal Logic

Identifies anonymous website visitors at the company level (Leadfeeder via reverse-IP) and enriches them with rich firmographic data (Clearbit), filtering by engagement threshold (e.g., 3+ visits). Classic ABM intent signal.

#### Step-by-Step Process

```
[DAILY SCHEDULE TRIGGER]
     |
     v
1. Leadfeeder Data Pull
   — Retrieve companies that visited your website
   — Filter: engagement threshold (e.g., 3+ page visits, specific pages visited)
     |
     v
2. Clearbit Company Enrichment
   — Company size, industry, technology stack, funding, employee count
   — Append: estimated revenue, HQ location, tech stack (detects current tools)
     |
     v
3. Data Transformation
   — Normalize field names across Leadfeeder + Clearbit schemas
   — Flatten nested objects for spreadsheet compatibility
     |
     v
4. Google Sheets Append
   — Enriched company record: domain, name, size, industry, tech stack, visit count, dates
   — Deduplicate by domain
     |
     v
5. [OPTIONAL] CRM Push / Outreach Trigger
   — If company matches ICP criteria → flag for outreach
   — Push to HubSpot as new company record
```

#### Connected Tools
| Tool | Role |
|------|------|
| Leadfeeder | Reverse-IP website visitor identification |
| Clearbit | Company firmographic + technographic enrichment |
| Google Sheets | Enriched visitor database |
| HubSpot (optional) | CRM integration |
| n8n | Orchestration |

#### Architecture Diagram

```
[Schedule] → [Leadfeeder] → [Clearbit Enrich] → [Normalize] → [Google Sheets]
                                                                      |
                                                              [ICP Match? → HubSpot]
```

---

## Workflow #17 {#workflow-17}

### Cold Outreach Pipeline: Apollo + LinkedIn + Gmail + GPT-4o

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/8449-automate-cold-outreach-with-apollo-linkedin-and-gmail-using-gpt-4/  
**Category:** Multi-Channel Outreach Automation  
**Complexity:** Moderate–Advanced  
**Estimated Setup Time:** 30–60 minutes

**Note:** The original n8n template uses GPT-4; substitute GPT-4o or claude-4.5-haiku for production use.

#### Step-by-Step Process

```
[TRIGGER: New prospect data / Apollo list]
     |
     v
1. Apollo Data Retrieval
   — Pull prospect: name, title, company, email, LinkedIn URL
     |
     v
2. AI Message Generation (GPT-4o or claude-4.5-haiku)
   — Research company context (optional Firecrawl web scrape)
   — Generate: LinkedIn message (300 char) + email variant (150 words)
     |
     v
3. LinkedIn Outreach
   — Automated connection request via LinkedIn API
   — Follow-up DM after acceptance
     |
     v
4. Gmail Email Delivery
   — Personalized email with AI-generated copy
   — Schedule: Day 1 (email) → Day 3 (LinkedIn) → Day 7 (follow-up)
     |
     v
5. Engagement Tracking
   — Monitor: email opens, LinkedIn connections, replies
   — Flag responders for human handoff
```

#### Connected Tools
| Tool | Role |
|------|------|
| Apollo | Lead database |
| GPT-4o / claude-4.5-haiku | Message personalization |
| LinkedIn (API/automation) | Connection + DM channel |
| Gmail | Email delivery |
| n8n | Orchestration + sequencing |

#### Architecture Diagram

```
[Apollo] → [AI Draft] → [LinkedIn Message] + [Gmail Email]
                                    |
                           [Engagement Monitor]
                                    |
                           [Human Handoff on Reply]
```

---

## Workflow #18 {#workflow-18}

### Post Engager Auto-DM Flow: Trigify + n8n + HeyReach

**Platform:** n8n + Trigify + HeyReach  
**Source URL:** https://www.heyreach.io/blog/linkedin-automation-n8n  
**Category:** Social Signal → LinkedIn Outreach  
**Complexity:** Beginner–Friendly  
**Estimated Setup Time:** 30–45 minutes

#### Signal Logic

Someone who likes or comments on a LinkedIn post in your category (or a competitor's post) has demonstrated active interest. This is a warm signal for outreach. The workflow captures those engagement events and triggers a personalized connection request within minutes.

#### Step-by-Step Process

```
[SIGNAL TRIGGER]
Trigify detects engagement event on monitored LinkedIn posts
     |
     v
1. Webhook to n8n
   — Payload: { engagement_type, profile_name, post_summary, LinkedIn_URL }
     |
     v
2. Filter + Validate
   — Is engagement_type == "like" or "comment"? (not repost noise)
   — Is the profile name populated? (skip anonymous)
     |
     v
3. AI Message Draft (Claude / GPT)
   — Generate 2-sentence personalized opener
   — Reference the post they engaged with
     |
     v
4. [OPTIONAL] Slack Approval Gate
   — Send to Slack with Approve/Decline buttons
   — Timeout: 10 minutes → auto-approve if no response
     |
     v
5. HeyReach Campaign Push
   — Push lead to active LinkedIn campaign
   — Send connection request + message via HeyReach
```

#### Connected Tools
| Tool | Role |
|------|------|
| Trigify | LinkedIn engagement signal capture |
| Claude / GPT | Message personalization |
| Slack | Human-in-the-loop approval gate |
| HeyReach | LinkedIn outreach execution |
| n8n | Orchestration |

#### Architecture Diagram

```
[Trigify → Webhook] → [Filter] → [AI Draft] → [Slack Gate] → [HeyReach Send]
                                                    |
                                             [10min timeout]
                                                    |
                                             [Auto-approve]
```

**n8n Node Patterns:**
- `Slack "Send and Wait"` — Approve/Decline buttons with timeout
- `IF: event_type !== comment` — filter engagement type
- `IF: message_approved === true` — conditional send

---

## Workflow #19 {#workflow-19}

### Sales Prospect Research & Outreach Prep: Apollo + Linkup AI + LinkedIn

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/6492-sales-prospect-research-and-outreach-preparation-with-apollo-linkup-ai-and-linkedin/  
**Category:** CRM Enrichment + Research Automation  
**Complexity:** Moderate–Advanced  
**Estimated Setup Time:** 1–2 hours

#### Step-by-Step Process

```
[MANUAL / BATCH TRIGGER]
Input: List of target companies or contacts
     |
     v
1. Apollo Data Pull
   — Enrich: contact details, firmographics, email verification
     |
     v
2. Linkup AI Deep Research
   — Web research on each prospect/company
   — Extract: recent news, product launches, leadership changes, pain indicators
     |
     v
3. LinkedIn Data Enhancement
   — Profile scrape: recent posts, activity, connections
   — Company page: recent updates, team growth signals
     |
     v
4. Data Consolidation
   — Unified prospect brief: all intelligence in one structured record
     |
     v
5. Outreach Prep Output
   — SDR receives: enriched contact card + suggested talking points
   — CRM entry created with all signals logged
```

#### Connected Tools
| Tool | Role |
|------|------|
| Apollo | Contact enrichment + email verification |
| Linkup AI | Deep web research |
| LinkedIn (scraper) | Profile + company intelligence |
| n8n | Orchestration |
| CRM (HubSpot) | Output destination |

#### Architecture Diagram

```
[Input List] → [Apollo] → [Linkup AI Research] → [LinkedIn Scrape]
                                                         |
                                              [Consolidate Brief]
                                                         |
                                              [CRM Entry + SDR Output]
```

---

## Workflow #20 {#workflow-20}

### Narrative Threat/Opportunity Detection → Early-Warning Outreach

**Platform:** n8n + AskRally  
**Source URL:** https://n8n.io/workflows/5234-narrative-threat-opportunity-detection-askrally/  
**Category:** News Monitoring + Intent Trigger  
**Complexity:** Moderate  
**Estimated Setup Time:** 30–60 minutes

#### Signal Logic

Continuously monitors Google Alerts RSS feeds and news sources for narrative shifts that predict buyer behavior changes — competitor news, market events, regulatory changes, economic signals. When a spike in relevant intent signals is detected, triggers early-warning email to sales team for proactive outreach.

#### Step-by-Step Process

```
[SCHEDULE TRIGGER] (hourly)
     |
     v
1. Google Alerts RSS Ingestion
   — Pull all new articles matching configured alert keywords
   — Sources: Google Alerts, industry news feeds, press wires
     |
     v
2. Full Article Extraction
   — Fetch and extract full text of each article (Firecrawl/Jina)
   — Remove boilerplate, focus on content
     |
     v
3. Intent Modeling (AskRally AI)
   — Analyze article content: relevance to target buyer problems
   — Score: narrative_relevance (0–100)
   — Classify: opportunity / threat / neutral
     |
     v
4. Spike Detection
   — Track rolling intent score over time
   — Alert threshold: score spike > 20 points vs. 7-day average
     |
     v
5. Early-Warning Email
   — Summary: which narrative is spiking
   — Why it matters for your buyers
   — Suggested outreach talking point
   — List of target companies likely affected
     |
     v
6. [OPTIONAL] Auto-trigger personalized outreach campaign
   — Push affected companies to SDR queue with news-based messaging
```

#### Connected Tools
| Tool | Role |
|------|------|
| Google Alerts | News/narrative monitoring source |
| RSS Feeds | News ingestion |
| Firecrawl / Jina AI | Full article extraction |
| AskRally | Intent modeling + narrative analysis |
| Email (SMTP/Gmail) | Early-warning alert delivery |
| n8n | Orchestration |

#### Architecture Diagram

```
[Google Alerts RSS] → [Article Fetch] → [AskRally Intent Model]
                                                  |
                                         [Spike Detection]
                                                  |
                                     [Early-Warning Email]
                                                  |
                                     [SDR Queue / Campaign Trigger]
```

---

## Summary Comparison Table

| # | Workflow Name | Platform | Signal Type | Complexity | Setup Time | Tools |
|---|---------------|----------|-------------|------------|------------|-------|
| 1 | LinkedIn Hiring Signal → Outreach | n8n | Hiring signal | Intermediate | 45–90 min | Apify, Apollo, Gemini, Sheets |
| 2 | Multi-Visitor Account Detection | n8n + RB2B | Website visit | Moderate | 30–45 min | RB2B, Sheets, Slack |
| 3 | RB2B Multi-Day Engagement Tracking | n8n + RB2B | Website visit | Moderate | 2–4 hr | RB2B, Sheets |
| 4 | Crunchbase Funding → Sheets | n8n | Funding event | Moderate | 15–30 min | Crunchbase, Sheets |
| 5 | Crunchbase + AI Summaries + Alerts | n8n | Funding event | Moderate | 30–45 min | Crunchbase, Claude, Email |
| 6 | Lead Capture + Scoring + CRM | n8n | Inbound form | Intermediate–Advanced | 30–60 min | HubSpot, Clearbit, Slack |
| 7 | Website Lead → Apollo → HubSpot | n8n | Inbound form | Moderate | 30–45 min | Apollo, HubSpot, Gmail |
| 8 | LinkedIn Job Change Monitoring | n8n | Job change | Intermediate | 30–60 min | Airtop, LinkedIn, Slack |
| 9 | LinkedIn Profile Change → Slack | n8n | Profile change | Moderate | 15–30 min | Ghost Genius, Sheets, Slack |
| 10 | Twitter/Instagram Intent Detection | n8n | Social signal | Moderate | 2–4 hr | Twitter, Instagram, Notion, Slack |
| 11 | Competitor Monitoring 6 Platforms | n8n + Piloterr | Competitor signal | Intermediate | 45–90 min | Piloterr, Sheets, Slack |
| 12 | Signal-Led ICP Pipeline | n8n + HeyReach + Clay | Hiring + exit signals | Intermediate | 60–90 min | Clay, HeyReach, Piloterr |
| 13 | Social Analysis → Email Generation | n8n | Social signal | Moderate–Advanced | 30–60 min | Social APIs, LLM, Email |
| 14 | HubSpot + PhantomBuster + LLM | n8n | CRM trigger | Moderate | 15–30 min | HubSpot, PhantomBuster, GPT-4o/claude-4.5-haiku |
| 15 | Apollo + Instantly + Claude | n8n | ICP match | Intermediate | 30–45 min | Apollo, Claude, Instantly |
| 16 | Leadfeeder + Clearbit → Sheets | n8n | Website visit | Moderate | 15–30 min | Leadfeeder, Clearbit, Sheets |
| 17 | Apollo + LinkedIn + Gmail + GPT-4o | n8n | ICP match | Moderate–Advanced | 30–60 min | Apollo, GPT-4o/claude-4.5-haiku, LinkedIn, Gmail |
| 18 | Post Engager Auto-DM (Trigify) | n8n + HeyReach | Social engagement | Beginner | 30–45 min | Trigify, HeyReach, Slack |
| 19 | Apollo + Linkup AI + LinkedIn Research | n8n | Research trigger | Moderate–Advanced | 1–2 hr | Apollo, Linkup, LinkedIn |
| 20 | Narrative Detection → Early-Warning | n8n + AskRally | News/narrative | Moderate | 30–60 min | Google Alerts, AskRally, Email |

---

## Key GitHub Repositories

| Repository | URL | Description |
|------------|-----|-------------|
| awesome-n8n-templates (enescingoz) | https://github.com/enescingoz/awesome-n8n-templates | 280+ free n8n templates — largest open-source collection |
| n8n-workflow-templates (Danitilahun) | https://github.com/Danitilahun/n8n-workflow-templates | 2,053 workflows with lightning-fast search system |
| n8n-free-templates (wassupjay) | https://github.com/wassupjay/n8n-free-templates | 200+ plug-and-play workflows with AI/vector DB stack |
| n8n-workflows (Zie619) | https://github.com/Zie619/n8n-workflows | Community-sourced workflow collection |
| n8n-workflows (scholarpeak) | https://github.com/scholarpeak/n8n-workflows | AI-powered workflow templates for Gmail, Telegram, Drive |

---

## Signal Type Coverage Map

```
SIGNAL CATEGORY             WORKFLOW(S)         TRIGGER SOURCE
─────────────────────────────────────────────────────────────────
Website visitor (company)   #16                 Leadfeeder + Clearbit
Website visitor (person)    #2, #3              RB2B webhook
Funding events              #4, #5              Crunchbase API
LinkedIn hiring signal      #1, #12             LinkedIn/Apify job scraper
Job change                  #8, #9              Airtop + Ghost Genius API
Social listening            #10, #13, #18       Twitter, Instagram, Trigify
Competitor monitoring       #11                 Piloterr (G2, Trustpilot, etc.)
News/narrative signals      #20                 Google Alerts RSS
Inbound form intent         #6, #7              Webhook / form submission
CRM enrichment trigger      #14, #19            HubSpot contacts
ICP-match cold outbound     #15, #17            Apollo search
```

---

## Recommended Stack for B2B Marketing Analytics Company

**Tier 1 (High Impact, Low Setup):**
- Workflow #2 (RB2B multi-visitor) — catches active evaluators visiting your site
- Workflow #4 (Crunchbase funding) — funded companies buying analytics tools
- Workflow #1 (LinkedIn hiring signals) — hiring "Data Analyst" / "Marketing Analytics" = budget + need

**Tier 2 (Medium complexity, broad coverage):**
- Workflow #6 (Lead scoring + CRM) — every inbound gets scored and routed
- Workflow #11 (Competitor monitoring) — G2 rating drops = switch moment
- Workflow #20 (News monitoring) — macro signals driving category demand

**Tier 3 (Advanced, high personalization):**
- Workflow #12 (Signal-led ICP pipeline) — dual-signal campaign routing
- Workflow #18 (Post engager auto-DM) — warm social signal → immediate outreach
- Workflow #3 (RB2B multi-day engagement) — full visitor intent scoring

---

*Sources consulted: n8n.io workflow library, RB2B knowledge base, HeyReach blog, Piloterr templates, GitHub repositories.*
