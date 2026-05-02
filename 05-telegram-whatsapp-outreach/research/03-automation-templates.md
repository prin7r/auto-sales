# Automation Templates: Telegram & WhatsApp Outreach
## Ready-Made Workflows for B2B Marketing Analytics Companies

**Research date:** April 2026  
**Scope:** Fully automated outreach workflows on n8n, Make.com, Zapier, Activepieces  
**Context:** B2B marketing analytics company seeking messenger-based outreach automation

---

## Executive Summary

This document catalogs 18 production-ready automation workflows for Telegram and WhatsApp outreach, spanning lead capture, AI-powered chatbots, bulk broadcasting, CRM sync, drip sequences, and multi-platform sales agents. The majority of templates are free and importable directly into n8n. Make.com and Zapier cover narrower use cases (AI responses, CRM notifications). Activepieces is still maturing in this space.

**Key finding:** n8n has the deepest ecosystem by far — 9,000+ community workflows, 18+ Telegram templates, 30+ WhatsApp templates. For a B2B analytics company, the highest-ROI automations are: Lead Gen Agent (Telegram + Apollo), WhatsApp Bulk Broadcast from Google Sheets, and Multi-Platform AI Sales Agent.

---

## Category Index

1. [n8n Telegram Bot Workflows](#1-n8n-telegram-bot-workflows)
2. [n8n WhatsApp Business API Workflows](#2-n8n-whatsapp-business-api-workflows)
3. [Make.com Telegram & WhatsApp Scenarios](#3-makecom-telegram--whatsapp-scenarios)
4. [Zapier WhatsApp Zaps](#4-zapier-whatsapp-zaps)
5. [AI Chatbot Response Workflows](#5-ai-chatbot-response-workflows)
6. [Lead Capture via Messenger Bots](#6-lead-capture-via-messenger-bots)
7. [CRM + Messenger Sync Workflows](#7-crm--messenger-sync-workflows)
8. [Broadcast / Bulk Message Automations](#8-broadcast--bulk-message-automations)
9. [Drip / Message Sequence Automations](#9-drip--message-sequence-automations)
10. [Multi-Platform Agent Workflows](#10-multi-platform-agent-workflows)

---

## 1. n8n Telegram Bot Workflows

### Workflow 1: Telegram Bot Starter Template + AI Agent Chatbot

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/2402-telegram-bot-starter-template-setup-and-ai-agent-chatbot/  
**GitHub JSON:** https://github.com/enescingoz/awesome-n8n-templates/tree/main/Telegram  
**Complexity:** Low (beginner)  
**Setup Time:** 30–60 minutes  

**Description:**  
The canonical starting point for any n8n Telegram bot. Handles incoming messages, photos, files, and voice notes. Includes modular design for easy integration with payment modules, user registration, and external services like Google Sheets. Uses a Switch node to route different message types.

**Step-by-Step:**
1. Create Telegram bot via BotFather → get API token
2. Configure Telegram Trigger node (listens for all updates)
3. Switch node routes by message type: text / photo / file / voice / callback_query
4. Text branch → AI Agent node (OpenAI) → Telegram Send Message
5. Photo branch → download file → optional vision analysis → reply
6. Voice branch → transcribe (Whisper) → process → reply
7. Error handler catches failures → sends error message to user

**Connected Tools:**
- Telegram Bot API
- OpenAI (GPT / Whisper)
- Google Sheets (optional for user data)

**Architecture:**
```
[Telegram Trigger]
    └── [Switch: message type]
            ├── text     → [AI Agent] → [Send Message]
            ├── photo    → [Download File] → [Vision] → [Send Message]
            ├── voice    → [Transcribe] → [AI Agent] → [Send Message]
            ├── file     → [Process File] → [Send Message]
            └── callback → [Handle Button] → [Edit Message]
```

---

### Workflow 2: Lead Gen Agent (Telegram + Apollo)

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/6532-lead-gen-agent-telegram/  
**Related:** https://n8n.io/workflows/5611-ai-powered-lead-generation-with-apollo-gpt-4-and-telegram-to-database/  
**Complexity:** Medium  
**Setup Time:** 2–3 hours  

**Description:**  
Turns your Telegram bot into a B2B lead generation machine. Voice or text commands are interpreted by GPT-4 to extract search parameters (industry, job title, location), which trigger Apollo.io scraping to return verified prospect lists saved directly to a database. Built specifically for outbound sales teams.

**Step-by-Step:**
1. Telegram Trigger receives voice or text command (e.g., "Find 50 CTOs in fintech in Berlin")
2. If voice: OpenAI Whisper transcribes audio to text
3. GPT-4 parses intent → extracts: industry, job title, location, company size
4. Apollo.io API call with dynamic URL constructed from extracted params
5. Filter: verified emails only; deduplicate against existing DB records
6. Store leads in PostgreSQL / Google Sheets / Airtable
7. Telegram sends confirmation message with count and sample leads

**Connected Tools:**
- Telegram Bot API
- OpenAI (GPT-4, Whisper)
- Apollo.io API
- PostgreSQL / Google Sheets / Airtable

**Architecture:**
```
[Telegram Trigger: text/voice]
    └── [Voice?] → YES → [Whisper Transcribe]
                          ↓
    [GPT-4: extract search params]
        └── [Apollo API: scrape leads]
                └── [Filter: verified + no duplicates]
                        └── [DB Insert]
                                └── [Telegram: send summary]
```

---

### Workflow 3: Capture & Store CRM Contacts via Telegram + Gemini AI

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/9700-capture-and-store-crm-contacts-with-telegram-and-gemini-ai/  
**Tutorial:** https://bestworkflow.app/workflows/build-ai-telegram-bot-crm-contact-capture-n8n-workflow-tutorial  
**Complexity:** Medium  
**Setup Time:** 2–3 hours  

**Description:**  
AI agent in Telegram form that captures contact information through natural conversation. Supports text, voice, and business card images. Checks for duplicates, asks clarifying questions for missing mandatory fields, and saves to Google Sheets (easily swappable with HubSpot, Pipedrive, Monday). Uses per-user session IDs stored in n8n Data Table.

**Step-by-Step:**
1. Telegram Trigger receives message (text / voice / image)
2. Message type router: text → direct to Gemini; voice → Whisper → Gemini; image → vision extraction
3. Gemini AI conducts natural conversation: asks for name, email, company if missing
4. Duplicate check: search Google Sheets by email
5. If duplicate found: ask user — create new or update existing?
6. On confirmation: write to Google Sheets / CRM
7. Send confirmation summary back to Telegram

**Connected Tools:**
- Telegram Bot API
- Google Gemini AI
- OpenAI Whisper (voice)
- Google Sheets (or HubSpot / Pipedrive)
- n8n Data Table (session memory)

**Architecture:**
```
[Telegram Trigger]
    └── [Type Router]
            ├── text  → [Gemini: guided dialogue]
            ├── voice → [Whisper] → [Gemini]
            └── image → [Vision Extract] → [Gemini]
                              ↓
                [Duplicate Check: Sheets lookup by email]
                    ├── Duplicate → [Ask: update or new?]
                    └── New       → [Write to CRM]
                                          └── [Telegram: confirmation]
```

---

### Workflow 4: Conversational Telegram Bot (GPT-5 / GPT-4o) for Text & Voice

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/4696-conversational-telegram-bot-with-gpt-5gpt-4o-for-text-and-voice-messages/  
**Complexity:** Low–Medium  
**Setup Time:** 1–2 hours  

**Description:**  
Production-ready conversational bot that processes both text and voice messages. Shows "typing..." action while processing to simulate human behavior. Supports GPT-5 (configurable in the OpenAI node). Maintains per-session conversation history for context-aware replies. Ideal as a customer-facing assistant or internal team bot.

**Step-by-Step:**
1. Telegram Trigger fires on any message
2. Telegram Send Chat Action → "typing..." shown to user
3. If voice: download audio file → OpenAI Whisper transcription
4. AI Agent (GPT-5/GPT-4o) processes message with conversation memory
5. Generate response
6. Telegram Send Message → reply in same chat

**Connected Tools:**
- Telegram Bot API
- OpenAI (GPT-5, GPT-4o, Whisper)
- n8n memory (Window Buffer)

**Architecture:**
```
[Telegram Trigger]
    └── [Send "typing..." action]
            └── [Voice?] → YES → [Download + Whisper]
                    ↓
            [AI Agent: GPT-5 + memory]
                    └── [Telegram: Send Reply]
```

---

## 2. n8n WhatsApp Business API Workflows

### Workflow 5: WhatsApp AI-Powered RAG Chatbot (Complete Business)

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/2845-complete-business-whatsapp-ai-powered-rag-chatbot-using-openai/  
**GitHub JSON:** https://github.com/enescingoz/awesome-n8n-templates/blob/main/WhatsApp/Complete%20business%20WhatsApp%20AI-Powered%20RAG%20Chatbot%20using%20OpenAI.json  
**Complexity:** High  
**Setup Time:** 4–6 hours  

**Description:**  
Enterprise-grade WhatsApp chatbot using Retrieval-Augmented Generation (RAG) with Qdrant vector database. Answers customer questions based on your company's knowledge base (product manuals, FAQs, pricing). Handles the full Meta webhook verification flow. Supports GPT-4o-mini for cost efficiency at scale.

**Step-by-Step:**
1. Set up Meta Business Account + WhatsApp Business App + System User token
2. n8n Webhook node (GET) handles Meta verification challenge
3. n8n Webhook node (POST) receives incoming WhatsApp messages
4. Check: is there a user message? If not → send generic acknowledgment
5. AI Agent (GPT-4o-mini) with Qdrant vector store tool
6. Knowledge base loaded from Google Drive → embedded with OpenAI → stored in Qdrant
7. AI retrieves relevant chunks → generates answer
8. WhatsApp Business Cloud node sends reply

**Connected Tools:**
- WhatsApp Business Cloud API (Meta)
- OpenAI (GPT-4o-mini, Embeddings)
- Qdrant Vector Database
- Google Drive (knowledge docs)
- n8n Webhook

**Architecture:**
```
[Meta Webhook: GET verify] ─── [Return challenge]

[Meta Webhook: POST message]
    └── [Has user message?]
            ├── NO  → [Send generic reply]
            └── YES → [AI Agent: GPT-4o-mini]
                            └── [Qdrant: retrieve relevant docs]
                                    └── [Generate answer]
                                            └── [WhatsApp: Send Message]
```

---

### Workflow 6: AI-Powered WhatsApp Chatbot (Text, Voice, Images, PDFs + Memory)

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/3586-ai-powered-whatsapp-chatbot-for-text-voice-images-and-pdfs-with-memory/  
**Complexity:** High  
**Setup Time:** 4–6 hours  

**Description:**  
Multimodal WhatsApp assistant handling every content type: text, voice notes (transcribed via Whisper), images (analyzed via GPT-4o Vision), and PDF documents (extracted and indexed). Maintains conversation memory per user session. Designed for complex B2B use cases where clients send varied content.

**Step-by-Step:**
1. WhatsApp Webhook receives message
2. Route by media type: text / audio / image / document
3. Audio → Whisper transcription → pass to AI
4. Image → GPT-4o Vision analysis → pass to AI
5. PDF → extract text → pass to AI
6. Text → direct to AI Agent
7. AI Agent (GPT-4o) with user session memory (Redis / n8n memory)
8. Send reply via WhatsApp Business Cloud

**Connected Tools:**
- WhatsApp Business Cloud API
- OpenAI (GPT-4o, GPT-4o Vision, Whisper)
- Redis (session memory) or n8n Window Buffer
- PDF parser

**Architecture:**
```
[WhatsApp Webhook]
    └── [Media Router]
            ├── text     → [AI Agent + Memory]
            ├── audio    → [Whisper] → [AI Agent + Memory]
            ├── image    → [GPT-4o Vision] → [AI Agent + Memory]
            └── document → [PDF Extract] → [AI Agent + Memory]
                                    └── [WhatsApp: Send Reply]
```

---

### Workflow 7: Automated WhatsApp Welcome Messages for Sales Leads (Google Sheets + Rapiwa)

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/8572-automated-whatsapp-welcome-messages-for-sales-leads-with-google-sheets-and-rapiwa/  
**Complexity:** Low  
**Setup Time:** 1–2 hours  

**Description:**  
Simple but effective sales automation: reads new leads from Google Sheets, validates their WhatsApp number via Rapiwa API, sends a personalized welcome message using their name, and updates the sheet with delivery status. Runs every 5 minutes. Processes up to 60 messages per cycle with 5-second delays for API safety. Does NOT require official WhatsApp Business API — uses Rapiwa (connected personal WhatsApp).

**Step-by-Step:**
1. Schedule Trigger: every 5 minutes
2. Google Sheets: read rows where Status = empty (unprocessed)
3. For each lead: Rapiwa API → validate WhatsApp number
4. If valid: construct personalized message with {{name}}
5. Rapiwa API: send message
6. Google Sheets: update row Status = "sent" or "failed"
7. Wait 5 seconds between sends (rate limiting)

**Connected Tools:**
- Google Sheets
- Rapiwa API (personal WhatsApp proxy)
- n8n Schedule Trigger

**Architecture:**
```
[Schedule: every 5 min]
    └── [Sheets: read pending rows]
            └── [For Each Lead]
                    └── [Rapiwa: validate number]
                            ├── Invalid → [Sheets: mark failed]
                            └── Valid   → [Rapiwa: send message]
                                                └── [Sheets: mark sent]
                                                └── [Wait 5s]
```

---

### Workflow 8: Automate Lead Capture with AI-Personalized WhatsApp Messages (Unipile + Google Sheets CRM)

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/5907-automate-lead-capture-with-ai-personalized-whatsapp-messages-via-unipile-and-google-sheets-crm/  
**Complexity:** Medium  
**Setup Time:** 2–3 hours  

**Description:**  
Triggered by form submission, this workflow uses OpenAI to craft a personalized first-touch WhatsApp message for each lead, sends it via Unipile API (which allows messaging without prior chat history — a key advantage), and logs success/failure to separate Google Sheets tabs. Unipile connects to your personal WhatsApp account, enabling outbound without Meta Business API approval.

**Step-by-Step:**
1. Form submission webhook triggers workflow
2. Extract lead data: name, company, phone, inquiry details
3. OpenAI: generate personalized WhatsApp message based on inquiry
4. Unipile API: send WhatsApp message to lead's number
5. If success (HTTP 200): log to "Successful" sheet tab with chat ID + message ID
6. If failure: log to "Failed" sheet tab with error reason
7. Optional: schedule follow-up check after 24h

**Connected Tools:**
- Form submission webhook (any form tool)
- OpenAI (GPT personalization)
- Unipile API (personal WhatsApp)
- Google Sheets (dual-tab CRM)

**Architecture:**
```
[Form Webhook Trigger]
    └── [Extract lead fields]
            └── [OpenAI: craft personalized message]
                    └── [Unipile API: send WhatsApp]
                            ├── Success → [Sheets: log to "Successful" tab]
                            └── Failure → [Sheets: log to "Failed" tab]
```

---

## 3. Make.com Telegram & WhatsApp Scenarios

### Workflow 9: Make.com — WhatsApp + ChatGPT Automated Response Bot

**Platform:** Make.com  
**Source URL:** https://www.make.com/en/templates/13212-send-whatsapp-messages-and-watch-events-using-chatgpt-for-automated-responses  
**Alternative (Make AI):** https://www.make.com/en/templates/14948-send-whatsapp-messages-and-watch-events-using-make-ai-tools-for-automated-responses  
**Complexity:** Low–Medium  
**Setup Time:** 1–2 hours  

**Description:**  
Make.com's no-code visual scenario for WhatsApp AI automation. Watches for new WhatsApp Business Cloud events (incoming messages), routes to ChatGPT with a configurable system prompt, and sends the AI-generated reply back through WhatsApp Business Cloud. Available in two variants: ChatGPT-powered or Make's built-in AI tools.

**Step-by-Step:**
1. Trigger: WhatsApp Business Cloud → Watch Events (new messages)
2. Router: is this a user message? (filter out status updates)
3. OpenAI ChatGPT module: send message + system prompt → get AI response
4. WhatsApp Business Cloud → Send a Text Message (reply)
5. (Optional) Log conversation to Google Sheets or Airtable

**Connected Tools:**
- WhatsApp Business Cloud (Meta)
- OpenAI / ChatGPT
- Make.com AI Tools (alternative to OpenAI)
- Google Sheets (optional logging)

**Architecture:**
```
[WhatsApp: Watch Events]
    └── [Filter: user message only]
            └── [ChatGPT: generate reply]
                    └── [WhatsApp: Send Message]
                            └── [Sheets: log (optional)]
```

---

### Workflow 10: Make.com — Facebook Lead Ads → Telegram Notification + WhatsApp Follow-up

**Platform:** Make.com  
**Source URL:** https://www.make.com/en/integrations/facebook-lead-ads/telegram  
**WhatsApp variant:** https://www.make.com/en/integrations/whatsapp-business-cloud/facebook-lead-ads  
**Complexity:** Low  
**Setup Time:** 30–60 minutes  

**Description:**  
Every time a Facebook/Instagram Lead Ad form is submitted, this Make.com scenario instantly: (1) sends a Telegram notification to your sales team with full lead details, (2) sends a personalized WhatsApp message to the lead's phone number, (3) optionally creates a CRM record (Pipedrive, HubSpot, etc.). Zero-latency lead response automation — critical for B2B where speed-to-lead determines conversion.

**Step-by-Step:**
1. Trigger: Facebook Lead Ads → Watch Lead Ad Responses (new form submission)
2. Parse lead fields: name, phone, email, ad name, form answers
3. Telegram Bot → Send Message to sales team channel with lead details
4. WhatsApp Business Cloud → Send Template Message to lead (approved Meta template)
5. CRM module (Pipedrive/HubSpot) → Create Person + Deal

**Connected Tools:**
- Facebook Lead Ads
- Telegram Bot API
- WhatsApp Business Cloud (Meta)
- Pipedrive / HubSpot / Zoho CRM

**Architecture:**
```
[Facebook Lead Ads: Watch]
    └── [Parse lead fields]
            ├── [Telegram: notify sales team]
            ├── [WhatsApp: send template to lead]
            └── [CRM: create person + deal]
```

---

### Workflow 11: Make.com — Create Request from Telegram Message

**Platform:** Make.com  
**Source URL:** https://www.make.com/en/templates/5650-create-a-request-from-a-telegram-message  
**Complexity:** Low  
**Setup Time:** 30 minutes  

**Description:**  
Simple but high-utility: any message sent to your Telegram bot creates a structured request/ticket in a downstream system (project management tool, CRM, helpdesk). Useful for internal ops teams sending B2B outreach requests via Telegram that get automatically logged and assigned.

**Step-by-Step:**
1. Trigger: Telegram Bot → Watch Updates (new messages)
2. Parse message text: extract request type, contact info, notes
3. Create record in target system (Notion / Jira / Pipedrive / Zendesk)
4. Telegram Bot → Send confirmation reply with ticket/task ID
5. (Optional) Notify relevant team member via email/Slack

**Connected Tools:**
- Telegram Bot API
- Notion / Jira / Pipedrive / Zendesk (configurable)
- Email / Slack (optional notification)

**Architecture:**
```
[Telegram: Watch Updates]
    └── [Parse message]
            └── [Create record in CRM/PM tool]
                    └── [Telegram: send confirmation]
```

---

## 4. Zapier WhatsApp Zaps

### Workflow 12: Zapier — Zoho CRM New Lead → WhatsApp Notification

**Platform:** Zapier  
**Source URL:** https://zapier.com/apps/whatsapp-notifications/integrations/zoho-crm  
**Direct zap:** https://zapier.com/apps/whatsapp-notifications/integrations/zoho-crm/1582374/send-messages-in-whatsapp-notifications-for-new-leads-in-zoho-crm  
**Complexity:** Low  
**Setup Time:** 15–30 minutes  

**Description:**  
The simplest CRM-to-WhatsApp automation on Zapier. When a new lead is created in Zoho CRM, an automated WhatsApp notification is sent via the WhatsApp Notifications app to a designated number (sales rep or team). Supports dynamic field mapping: name, company, source, email, phone. Available equivalent versions for HubSpot, Salesforce, Pipedrive.

**Important note:** Zapier does NOT have direct WhatsApp Messenger integration. This uses WhatsApp Notifications app (for notifications to your own number) or third-party bridges (Interakt, Trengo, Rasayel) for full API access including outbound messaging to leads.

**Step-by-Step:**
1. Trigger: Zoho CRM → New Lead
2. (Optional) Filter: only leads from specific source or campaign
3. Action: WhatsApp Notifications → Send Message (to sales rep)
4. Message template with dynamic fields: "New lead: {{Name}} from {{Company}} — {{Phone}}"
5. (Optional) Additional action: email notification, Slack alert, update CRM field

**Connected Tools:**
- Zoho CRM (or HubSpot, Salesforce, Pipedrive)
- WhatsApp Notifications (Zapier app)
- Zapier Filters (optional)

**Architecture:**
```
[Zoho CRM: New Lead]
    └── [Filter: source = target campaign (optional)]
            └── [WhatsApp Notifications: Send Message]
                    └── [Additional actions: Slack/Email (optional)]
```

---

### Workflow 13: Zapier — Facebook Lead Ads → WhatsApp Business (via Interakt)

**Platform:** Zapier  
**Source URL:** https://zapier.com/apps/facebook-lead-ads/integrations/whatsapp-notifications  
**Full guide:** https://learn.rasayel.io/en/blog/zapier-whatsapp-automation/  
**Complexity:** Low–Medium  
**Setup Time:** 1–2 hours (includes Interakt/Rasayel account setup)  

**Description:**  
Complete lead-to-WhatsApp outreach pipeline. New Facebook/Instagram lead ads trigger an immediate WhatsApp message to the lead using an approved Meta message template. Requires a WhatsApp Business API provider (Interakt, Rasayel, Trengo) connected to Zapier. This is the correct approach for B2B outbound — sending messages to leads, not just internal notifications.

**Step-by-Step:**
1. Connect Facebook Lead Ads to Zapier (trigger)
2. Connect WhatsApp Business API provider to Zapier (Interakt / Rasayel account required)
3. Trigger: Facebook Lead Ads → New Lead
4. Map fields: phone number, name, form answers
5. Action: WhatsApp provider → Send Template Message (pre-approved by Meta)
6. Template example: "Hi {{name}}, thanks for your interest in [Product]. Our team will reach out within 24h."
7. Optional: Add delay → Send follow-up template after 24h if no reply

**Connected Tools:**
- Facebook Lead Ads
- Interakt / Rasayel / Trengo (WhatsApp Business API)
- Zapier Delays (for follow-up sequences)

**Architecture:**
```
[Facebook Lead Ads: New Lead]
    └── [Map: phone, name, form answers]
            └── [WhatsApp API (Interakt): Send Template Message]
                    └── [Zapier Delay: 24h]
                            └── [WhatsApp API: Send Follow-up Template]
```

---

## 5. AI Chatbot Response Workflows

### Workflow 14: n8n — Multi-Platform AI Sales Agent (WhatsApp, FB, IG, Telegram + RAG + CRM + Calendar)

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/4508-multi-platform-ai-sales-agent-with-rag-crm-logging-and-appointment-booking/  
**Commercial listing:** https://gainflowai.gumroad.com/l/salesagent  
**Complexity:** Very High (enterprise)  
**Setup Time:** 8–16 hours (full production setup)  

**Description:**  
The most comprehensive ready-made sales automation available on n8n. A 24/7 AI sales agent deployed simultaneously across WhatsApp, Instagram DM, Facebook Messenger, Telegram, and web chat. Transcribes voice messages, answers using a PostgreSQL RAG knowledge base, manages CRM in Airtable via sub-workflows, and books appointments in Google Calendar via sub-workflows. Modular sub-workflow architecture allows independent scaling of CRM, calendar, and knowledge base components.

**Step-by-Step:**
1. Parallel webhook listeners: WhatsApp webhook + Meta webhook (FB/IG) + Telegram trigger + n8n chat widget
2. Message normalization: convert all platform messages to unified format (text + media)
3. If voice/audio: OpenAI Whisper transcription
4. AI Agent (GPT-4o) receives normalized message + conversation history from PostgreSQL
5. Agent selects tools: `knowledge_base` (RAG retrieval from Postgres+pgvector) / `crm_agent` (Airtable sub-workflow) / `calendar_agent` (Google Calendar sub-workflow)
6. CRM sub-workflow: create/update contact, log interaction, update opportunity stage
7. Calendar sub-workflow: check availability, book/update/cancel appointment
8. Generate response → route back to originating platform → send reply

**Connected Tools:**
- WhatsApp Business Cloud (Meta)
- Facebook Messenger API
- Instagram DM API
- Telegram Bot API
- OpenAI (GPT-4o, Whisper, Embeddings)
- PostgreSQL + pgvector (RAG knowledge base + chat memory)
- Airtable (CRM)
- Google Calendar
- Google Drive (knowledge doc upload)

**Architecture:**
```
[WhatsApp Webhook] ─┐
[FB Messenger]     ─┤
[Instagram DM]     ─┼── [Message Normalizer]
[Telegram Trigger] ─┤         └── [Voice?] → [Whisper Transcribe]
[Web Chat Widget]  ─┘                 ↓
                              [AI Agent: GPT-4o]
                               ├── [knowledge_base] → [Postgres pgvector: RAG]
                               ├── [crm_agent]      → [Airtable sub-workflow]
                               └── [calendar_agent] → [Google Calendar sub-workflow]
                                         ↓
                              [Platform Router: send reply to origin]
                               ├── WhatsApp reply
                               ├── FB Messenger reply
                               ├── Instagram reply
                               └── Telegram reply
```

---

### Workflow 15: n8n — AI-Powered Telegram & WhatsApp Business Agent (GPT-4 Turbo)

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/5311-ai-powered-telegram-and-whatsapp-business-agent-workflow/  
**Detailed breakdown:** https://yastime.net/en/blogs/n8n-workflows/ai-powered-telegram-whatsapp-business-agent-workflow  
**Complexity:** High  
**Setup Time:** 4–6 hours  
**Note:** Requires self-hosted n8n (uses community nodes)  

**Description:**  
Unified AI agent covering both Telegram and WhatsApp simultaneously. Uses GPT-4 Turbo with customer context pulled from Google Sheets. Normalizes messages from both platforms into a standard format, detects intents (order, appointment, escalation), logs all interactions, and sends Slack alerts for escalations. Smart routing ensures platform-appropriate formatting (Telegram markdown vs WhatsApp plain text).

**Step-by-Step:**
1. Telegram Bot Trigger OR WhatsApp Webhook receives message
2. Platform normalizer: convert to unified JSON {platform, userId, text, timestamp}
3. Google Sheets lookup: fetch customer context for this user ID
4. GPT-4 Turbo call with system prompt + customer context + conversation history
5. Intent detection from AI response: order / appointment / escalation / general
6. If escalation intent: Slack notification to team
7. Format response for platform (Telegram = Markdown, WhatsApp = plain text)
8. Send reply via appropriate platform node
9. Log full interaction to Google Sheets

**Connected Tools:**
- Telegram Bot API
- WhatsApp Business Cloud API
- OpenAI (GPT-4 Turbo)
- Google Sheets (customer context + interaction log)
- Slack (escalation alerts)

**Architecture:**
```
[Telegram Trigger] ─┐
[WhatsApp Webhook]  ─┴── [Platform Normalizer]
                               └── [Sheets: fetch customer context]
                                       └── [GPT-4 Turbo: generate response]
                                               └── [Intent Detector]
                                                    ├── escalation → [Slack alert]
                                                    └── [Format for platform]
                                                              ├── [Telegram: Send]
                                                              └── [WhatsApp: Send]
                                                              └── [Sheets: log]
```

---

## 6. Lead Capture via Messenger Bots

### Workflow 16: n8n — AI Customer Support Bot + Lead Management (Telegram)

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/11165-create-an-ai-powered-telegram-customer-support-bot-with-lead-management/  
**Complexity:** High  
**Setup Time:** 4–8 hours  

**Description:**  
Full-stack customer support + lead qualification bot on Telegram. Combines knowledge-base querying (RAG) with lead management: captures contact info during conversations, qualifies prospects based on their questions, routes hot leads to CRM, and escalates complex cases to human agents. Context-aware answers with conversation memory.

**Step-by-Step:**
1. Telegram Trigger receives message
2. Check: is user known in CRM? (Sheets / HubSpot lookup)
3. If unknown: AI agent starts lead capture flow — asks name, email, company, need
4. Knowledge base query (vector search) for product/service questions
5. Generate context-aware response using captured lead profile
6. Intent classifier: hot lead (pricing, demo request) → CRM entry + team alert
7. Complex/unresolved → escalation flag → human handoff notification
8. All interactions logged with timestamps

**Connected Tools:**
- Telegram Bot API
- OpenAI (GPT-4, Embeddings)
- Vector database (Qdrant / Supabase / Pinecone)
- Google Sheets / HubSpot (CRM)
- Slack / Email (escalation)

**Architecture:**
```
[Telegram Trigger]
    └── [CRM Lookup: known user?]
            ├── Unknown → [Lead Capture Flow: ask name/email/company]
            └── Known   → [Load profile]
                    ↓
            [Knowledge Base: RAG query]
                    └── [AI: generate response with context]
                            └── [Intent Classifier]
                                 ├── Hot lead    → [CRM entry + team alert]
                                 ├── Escalation  → [Human handoff]
                                 └── General     → [Send reply]
```

---

## 7. CRM + Messenger Sync Workflows

### Workflow 17: n8n — Automated WhatsApp Lead Nurturing with Gallabox + Supabase Drip Campaigns

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/7064-automated-whatsapp-lead-nurturing-with-gallabox-api-and-supabase-drip-campaigns/  
**Postgres variant:** https://n8n.io/workflows/7712-automated-whatsapp-lead-nurturing-with-personalized-messages-via-postgres-and-gallabox/  
**Complexity:** Medium–High  
**Setup Time:** 3–5 hours  

**Description:**  
Full drip campaign engine for WhatsApp. Contacts are stored in Supabase with Disposition (new_lead, qualified, nurturing, closed) and message count. Every hour, the workflow picks up leads in each disposition state, sends the appropriate WhatsApp template message via Gallabox API, increments the count, and updates last_message_sent. Rules prevent over-messaging. Supports full multi-step nurture sequences.

**Step-by-Step:**
1. Schedule Trigger: every hour
2. Supabase query: SELECT * FROM contacts WHERE next_message_due <= NOW()
3. Disposition Switch: route each contact to appropriate message sequence
4. Count Switch: within each disposition, select message N based on Count field
5. HTTP Request → Gallabox API (POST to /devapi/messages/whatsapp) with template payload
6. Check response: HTTP 202 = success
7. Supabase UPDATE: Count += 1, last_message_sent = now(), next_message_due = now() + interval
8. If max messages reached for disposition: update Disposition to next stage

**Connected Tools:**
- n8n Schedule Trigger
- Supabase (PostgreSQL contact database)
- Gallabox API (WhatsApp Business messaging)
- HTTP Request node

**Architecture:**
```
[Schedule: every hour]
    └── [Supabase: get contacts due for message]
            └── [For Each Contact]
                    └── [Disposition Switch]
                            ├── new_lead    → [Count Switch] → [Gallabox: template msg 1/2/3]
                            ├── qualified   → [Count Switch] → [Gallabox: template msg 1/2/3]
                            └── nurturing   → [Count Switch] → [Gallabox: template msg 1/2/3]
                                                    └── [Supabase: update count + timestamps]
```

---

## 8. Broadcast / Bulk Message Automations

### Workflow 18: n8n — WhatsApp Marketing Dashboard with Dynamic Broadcasts (Google Sheets → Meta Templates)

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/9553-whatsapp-marketing-dashboard-with-dynamic-broadcasts-from-google-sheets-to-meta-templates/  
**Related bulk templates:**
- WasenderAPI: https://n8n.io/workflows/6175-send-bulk-whatsapp-messages-from-google-sheets-using-wasenderapi/
- Rapiwa API: https://n8n.io/workflows/8558-send-bulk-whatsapp-messages-from-google-sheets-using-rapiwa-api/
- WOZTELL: https://n8n.io/workflows/13642-send-whatsapp-bulk-template-messages-from-google-sheets-or-csv-via-woztell/
- Official Meta API: https://n8n.io/workflows/6237-send-whatsapp-bulk-messages-from-google-sheets/  
**Complexity:** High  
**Setup Time:** 4–8 hours  

**Description:**  
The most complete WhatsApp marketing broadcast solution. Provides a full backend for a custom marketing dashboard: syncs approved Meta message templates to an n8n Data Table, exposes a webhook API for your frontend to trigger broadcasts, dynamically personalizes each message (name, user ID in button URL, image URL per contact), and sends via Meta's official WhatsApp Business Cloud API. Handles high-volume lists from Google Sheets.

**Step-by-Step:**
1. **Template Sync (scheduled):** Periodic trigger → fetch all approved templates from Meta Business API → store in n8n Data Table
2. **Template List API:** Webhook (GET) → return JSON list of available templates for dashboard dropdown
3. **Broadcast Trigger:** Webhook (POST from dashboard) receives: template_name, sheet_id
4. **Load Contacts:** Google Sheets → read all contacts (name, phone, image_url, user_id, etc.)
5. **For Each Contact:** Code node dynamically constructs personalized API request:
   - Merge `{{name}}` into message body
   - Embed `user_id` in button URL
   - Pull `image_url` from sheet for header
6. **WhatsApp Business Cloud API:** send personalized template message to each number
7. **Error handling:** log failures, continue with next contact

**Connected Tools:**
- Meta WhatsApp Business Cloud API (official)
- Google Sheets (contact list)
- n8n Data Table (template cache)
- n8n Webhook (dashboard API)
- Code node (dynamic personalization)

**Architecture:**
```
[Schedule: template sync]
    └── [Meta API: fetch approved templates]
            └── [n8n Data Table: store templates]

[Webhook GET: /templates]
    └── [Return template list JSON]

[Webhook POST: /broadcast {template, sheet_id}]
    └── [Sheets: load all contacts]
            └── [For Each Contact]
                    └── [Code: build personalized payload]
                            └── [WhatsApp Business API: send template]
                                    ├── Success → continue
                                    └── Failure → log error
```

---

## 9. Drip / Message Sequence Automations

*(Cross-reference: Workflow 17 above covers the primary drip architecture.)*

### Additional Drip Workflow: n8n — Automate WhatsApp Lead Follow-ups with WATI + Airtable + OpenAI

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/13723-automate-whatsapp-lead-follow-ups-and-nurturing-with-wati-airtable-and-openai/  
**Complexity:** Medium–High  
**Setup Time:** 3–5 hours  

**Description:**  
WATI-based drip alternative using Airtable as the contact database and OpenAI for dynamic message personalization. WATI is a WhatsApp Business API provider with built-in conversation management. Sequence: immediate AI-personalized welcome → 24h follow-up → 72h value-add → 7-day check-in. Each message is generated by OpenAI based on lead profile, not just static templates.

**Step-by-Step:**
1. Trigger: new Airtable record (new lead) OR scheduled check for follow-up-due contacts
2. Airtable query: leads where next_followup_date <= today AND status != closed
3. For each lead: OpenAI generates personalized message body based on industry + role + last interaction
4. WATI API: send WhatsApp message
5. Airtable UPDATE: last_contacted = now(), follow_up_count += 1, next_followup_date = now() + sequence_interval[count]
6. After N follow-ups with no response: update status = "cold", stop sequence

**Connected Tools:**
- Airtable (lead database with sequence tracking)
- WATI (WhatsApp Business API provider)
- OpenAI (dynamic message personalization)
- n8n Schedule Trigger

**Architecture:**
```
[Airtable Trigger: new lead] OR [Schedule: daily check]
    └── [Airtable: get leads due for follow-up]
            └── [For Each Lead]
                    └── [OpenAI: personalize message]
                            └── [WATI: send WhatsApp]
                                    └── [Airtable: update sequence tracking]
                                            └── [Max messages? → mark cold]
```

---

## 10. Multi-Platform Agent Workflows

*(Cross-reference: Workflow 14 above covers the primary multi-platform architecture.)*

### Additional: n8n — AI Sales Agent (WhatsApp + FB + IG + OpenAI + Airtable + Supabase + Auto-booking)

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/4083-ai-sales-agent-whatsapp-fb-ig-openai-airtable-supabase-auto-booking/  
**Complexity:** Very High  
**Setup Time:** 8–16 hours  

**Description:**  
Predecessor to Workflow 14, focused specifically on service businesses (paint protection, ceramic coating, window tint — but easily adapted for analytics SaaS). Uses GPT-4o with Supabase vector store for knowledge base and PostgreSQL for chat memory. The AI agent qualifies leads, provides service/pricing info, logs CRM data to Airtable, and books consultations. Runs across WhatsApp, Facebook Messenger, Instagram DM, and n8n's built-in chat.

**Connected Tools:**
- WhatsApp Business Cloud
- Facebook Messenger
- Instagram DM
- OpenAI GPT-4o
- Supabase (vector knowledge base)
- PostgreSQL (conversation memory)
- Airtable (CRM)
- Google Calendar (appointment booking)

---

## Platform Comparison Summary

| Platform | Telegram | WhatsApp | AI/LLM | Bulk Send | CRM Sync | Free Tier | Best For |
|---|---|---|---|---|---|---|---|
| **n8n** | Excellent (18+ templates) | Excellent (30+ templates) | Yes (OpenAI, Gemini) | Yes | Yes | Self-hosted | Full custom automation |
| **Make.com** | Good | Good | Yes (ChatGPT) | Limited | Yes | 1,000 ops/mo | Visual no-code |
| **Zapier** | Basic | Notification-only* | No | No | Yes | 100 tasks/mo | Simple CRM alerts |
| **Activepieces** | Growing | Beta | Limited | No | Limited | Open source | Simple triggers |

*Zapier requires third-party WhatsApp API provider (Interakt, Rasayel, Trengo) for outbound messaging to leads.

---

## Quick-Start Recommendations for B2B Marketing Analytics

### Priority 1: Lead Capture (Start Here)
- **Workflow 2** (Lead Gen Agent Telegram + Apollo) — command your bot to find B2B leads by voice/text
- **Workflow 8** (Lead Capture + AI WhatsApp via Unipile) — auto-respond to inbound inquiries

### Priority 2: Nurturing Sequences
- **Workflow 17** (WhatsApp Drip with Gallabox + Supabase) — multi-step lead nurturing
- **Workflow 7** (WhatsApp Welcome Messages from Google Sheets) — immediate lead engagement

### Priority 3: Scale with Broadcasting
- **Workflow 18** (WhatsApp Marketing Dashboard + Meta Templates) — bulk personalized campaigns

### Priority 4: Full AI Agent
- **Workflow 14** (Multi-Platform AI Sales Agent) — 24/7 autonomous sales agent across all channels

---

## Resource Repository

- **n8n Template Library:** https://n8n.io/workflows/ (9,000+ workflows)
- **GitHub: awesome-n8n-templates (280+ exportable JSONs):** https://github.com/enescingoz/awesome-n8n-templates
- **n8n WhatsApp templates (curated):** https://github.com/enescingoz/awesome-n8n-templates/tree/main/WhatsApp
- **n8n Telegram templates (curated):** https://github.com/enescingoz/awesome-n8n-templates/tree/main/Telegram
- **Make.com Telegram integration docs:** https://www.make.com/en/help/app/telegram-bot
- **Make.com WhatsApp templates:** https://www.make.com/en/integrations/whatsapp-business-cloud
- **Zapier WhatsApp guide (B2B):** https://learn.rasayel.io/en/blog/zapier-whatsapp-automation/
- **Zapier Telegram integrations:** https://zapier.com/apps/telegram/integrations
- **n8n WhatsApp Business Cloud node docs:** https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-base.whatsapp/
- **n8n Telegram node docs:** https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-base.telegram/
- **GitHub: n8n WhatsApp order automation:** https://github.com/mubashir-786/n8n-whatsapp-automation
- **GitHub: Daily WhatsApp Group Summary:** https://github.com/firstlinkai/Daily-WhatsApp-Group-Summary
- **n8n Lead Generation category (627 workflows):** https://n8n.io/workflows/categories/lead-generation/
