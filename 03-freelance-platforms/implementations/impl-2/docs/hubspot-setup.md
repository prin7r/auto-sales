# HubSpot CRM Setup Guide

## 1. Account Creation

1. Go to [hubspot.com](https://hubspot.com) → Get started for free
2. Create a free account (no credit card required)
3. Skip all add-on prompts (Free plan is sufficient to start)

## 2. Create Private App Token (API Key)

HubSpot no longer uses legacy API keys. Use Private Apps:

1. HubSpot → Settings (gear icon, top right)
2. Integrations → Private Apps
3. Click **"Create a private app"**
4. **Name:** "Freelance Lead Bot"
5. **Scopes — required:**
   - `crm.objects.deals.write`
   - `crm.objects.deals.read`
   - `crm.schemas.deals.write` (for custom properties)
   - `crm.schemas.deals.read`
6. Click **"Create app"**
7. Copy the token → add to `.env` as `HUBSPOT_API_KEY`

## 3. Run Pipeline Setup Script

```bash
python3 scripts/hubspot-pipeline-setup.py
```

This creates:
- **"Freelance Leads Pipeline"** with 7 stages
- Custom deal properties (platform, AI score, job URL, etc.)

After running, add the pipeline ID to `.env`:
```
HUBSPOT_PIPELINE_ID=<id from script output>
```

## 4. Pipeline Stages

| Stage | Meaning | Automated? |
|-------|---------|-----------|
| New Lead | Job found, not yet sent | Auto (n8n) |
| Proposal Sent | Approved and submitted | Auto (n8n callback) |
| View Confirmed | Client viewed profile | Manual update |
| In Negotiation | Active discussion | Manual update |
| Contract Sent | Contract/SOW sent | Manual update |
| Won | Project started | Manual update |
| Lost | No response / rejected | Manual update |

## 5. HubSpot Views to Create

Create these filtered views for daily work:

### View: "Today's Leads"
- Filter: `Create date = today`
- Sort: `AI Relevance Score` descending
- Columns: Deal Name, Platform, AI Score, Source Tool, Stage

### View: "Pending Follow-Up"
- Filter: `Stage = Proposal Sent` AND `Last Modified = more than 3 days ago`
- This shows proposals that need a follow-up message

### View: "Pipeline This Month"
- Filter: `Create date = this month`
- Sort: `Amount` descending
- Shows all leads with potential deal value

## 6. HubSpot → Telegram Notifications (Optional)

HubSpot Free has built-in Slack integration but not Telegram. Options:

**Option A: n8n HubSpot Webhook**
1. In HubSpot → Settings → Integrations → Private Apps → your app → Webhooks
2. Add webhook for `deal.propertyChange` (stage changes)
3. Target: `https://your-n8n/webhook/hubspot-stage-change`
4. Create an n8n workflow to notify Telegram on stage changes

**Option B: Manual (simplest)**
Update stages manually in HubSpot when you progress a deal.

## 7. Tracking Attribution

For each deal, the n8n workflows automatically set:
- `hs_deal_source_detail_1`: "Vollna/Upwork Auto-Monitor" or "WorkSonar/RU Auto-Monitor"
- `description`: platform, AI score, job URL, AI analysis

This allows reporting on which source (Vollna vs. WorkSonar) generates more revenue.

## 8. Monthly Reporting in HubSpot

HubSpot Free includes basic deal reports. Create:

1. **Deals by Pipeline Stage** — funnel view
2. **Deals by Source** — Vollna vs. WorkSonar vs. Manual
3. **Revenue Closed** — Won deals this month

Access: Reports → Dashboards → Create dashboard
