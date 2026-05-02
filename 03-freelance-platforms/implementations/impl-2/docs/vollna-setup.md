# Vollna Setup Guide

## 1. Account Registration

1. Go to [vollna.com](https://vollna.com)
2. Sign up with your email
3. Select **Agency Plan ($149/mo)** — required for auto-bidding and webhooks
4. Alternatively, start with **Starter ($62/mo)** for monitoring-only mode

## 2. Connect Upwork Business Manager

This is the most important step. Vollna uses Upwork's official Business Manager API (not scraping), which is why it has zero ban risk.

1. In Vollna dashboard → **Settings → Upwork Connection**
2. Click **"Connect Upwork Account"**
3. You'll be redirected to Upwork OAuth
4. Grant permissions (read-only job feed access)
5. Back in Vollna, confirm the connection shows your profile name

**Time required:** 30–60 minutes (OAuth can be slow on first connection)

## 3. Apply Job Filters

Use the configuration from `config/vollna-filters.yaml`. In Vollna:

1. Go to **Job Filters**
2. Set budget filters:
   - Hourly min: $25
   - Fixed min: $500
3. Set client quality:
   - Rating: 4.5+
   - Total spent: $1,000+
   - Payment verified: YES
4. Set competition: Max proposals: 20
5. Set freshness: Posted within: 2 hours
6. Add positive keywords (copy from vollna-filters.yaml)
7. Add negative keywords (copy from vollna-filters.yaml)

## 4. Configure Webhook (n8n Integration)

1. In Vollna → **Settings → Webhook**
2. Set Webhook URL:
   ```
   https://YOUR_N8N_DOMAIN/webhook/vollna-webhook
   ```
   For local testing:
   ```
   http://localhost:5678/webhook/vollna-webhook
   ```
3. Set Webhook Secret: copy value from `VOLLNA_WEBHOOK_SECRET` in `.env`
4. Enable webhook
5. Click **"Test Webhook"** — you should see a test request in n8n execution log

## 5. Configure Notifications

For the first 30 days (new Upwork profile), use monitoring-only:

1. **Disable** auto-bidding toggle
2. Enable Telegram notifications (Vollna can also send to Telegram directly)
3. Set notification frequency: Immediate

## 6. Auto-bidding Configuration (After 5+ Reviews)

Once you have 5+ positive Upwork reviews:

1. Enable **Auto-bidding** in Vollna settings
2. Set daily limit: 5 bids/day (conservative start)
3. Configure AI Cover Letter:
   - Option A: Use Vollna's built-in AI (easier but less personalized)
   - Option B: Disable Vollna AI, use n8n workflow 01 for better proposals

## 7. Vollna Analytics Dashboard

Monitor these metrics weekly:
- **PVR (Profile View Rate)**: % of proposals where client viewed your profile
  - Target: >35% (industry avg: 15–25%)
- **Reply Rate**: % of proposals getting a response
  - Target: >10%
- **Hired Rate**: % of replies ending in hire
  - Target: >5%

## Troubleshooting

**Webhook not receiving data:**
- Ensure n8n container is running: `docker compose ps`
- Check n8n webhook URL is publicly accessible (use ngrok for local dev)
- Check Vollna webhook logs in their dashboard

**No jobs appearing:**
- Filters may be too restrictive. Try temporarily removing the 2-hour freshness filter
- Check that keyword list is correct (no typos)
- Verify Upwork Business Manager connection is active

**Auto-bidding not working:**
- Requires Agency Plan ($149/mo)
- New profiles need manual warm-up period (first 30 days)
