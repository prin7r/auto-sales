# n8n Workflow — Champion/Job-Change Tracker

## Overview

The n8n workflow (`workflow_champion_tracker.json`) acts as the entry point for LeadIQ job change webhooks. It validates incoming payloads and forwards them to the Python backend for processing.

## Setup

### 1. Access n8n UI
```
http://localhost:5678
Username: admin
Password: (from N8N_PASSWORD in .env, default: changeme)
```

### 2. Import Workflow
1. Open n8n → Workflows → Import from File
2. Select `workflow_champion_tracker.json`
3. Activate the workflow (toggle in top right)

### 3. Configure LeadIQ Webhook URL

After importing, copy the webhook URL from the "LeadIQ Job Change Webhook" node:
```
https://your-n8n-domain.com/webhook/leadiq-job-change
```

Paste this URL in your LeadIQ Pro dashboard:
- Settings → Integrations → Webhook
- Event: "Job Change"
- URL: (paste the n8n webhook URL)

### 4. Test with Sample Payload

```bash
curl -X POST http://localhost:5678/webhook-test/leadiq-job-change \
  -H "Content-Type: application/json" \
  -d '{
    "event_id": "test-001",
    "person": {
      "full_name": "Иван Иванов",
      "email": "ivan@example.com",
      "linkedin_url": "https://linkedin.com/in/ivanivanov"
    },
    "previous_job": {
      "company_name": "OldCorp",
      "title": "Marketing Manager"
    },
    "new_job": {
      "company_name": "NewCorp",
      "company_domain": "newcorp.ru",
      "title": "Head of Marketing"
    }
  }'
```

## Workflow Logic

```
LeadIQ Webhook → Validate (has new company?) → Forward to Python App
                                              → Invalid: return 400
```

The Python app (`src/main.py`) handles the full processing pipeline:
1. Dedup check (is this event_id already processed?)
2. Contact lookup (is this person in our monitoring list?)
3. Apollo ICP enrichment
4. AI message generation
5. Email + Telegram outreach
6. CRM deal creation
7. Rep notification

## Alternative: Direct Python Webhook

If you don't need n8n, you can configure LeadIQ to webhook directly to the Python app:
```
https://your-domain.com/webhook/leadiq
```
(requires LEADIQ_WEBHOOK_SECRET to be set for signature verification)
