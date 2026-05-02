# Looker Studio Dashboard Setup Guide

## Overview

The unified Looker Studio dashboard connects Google Sheets (metrics_raw tab) to provide a real-time view of both Google and Meta campaign performance.

**Dashboard URL:** Create at lookerstudio.google.com

## Data Sources

### Source 1: Google Sheets (Primary — our metrics_raw)

1. Looker Studio → Add Data → Google Sheets
2. Select your metrics Google Sheet
3. Tab: `metrics_raw`
4. **Fields to include:**
   - `timestamp` (Date type)
   - `google_cost_usd`, `google_roas`, `google_cpa`
   - `meta_spend_usd`, `meta_roas`, `meta_cpa`
   - `total_cost_usd`, `blended_roas`, `blended_cpa`

### Source 2: Google Ads (via native Looker Studio connector)

1. Add Data → Google Ads
2. Select your ad account
3. Useful metrics: Cost, Conversions, ROAS, Impressions, CTR

### Source 3: Google Analytics (GA4)

1. Add Data → Google Analytics 4
2. Select property
3. Useful: Sessions, Conversions, Source/Medium attribution

**Note:** Meta Ads does not have a native Looker Studio connector. Use the Google Sheets data (our n8n exports Meta metrics there every 6h).

## Recommended Pages

### Page 1: Executive Dashboard

**Scorecard widgets (top row):**
- Blended ROAS (7d rolling)
- Total Ad Spend (MTD)
- Total Conversions (MTD)
- Blended CPA (7d rolling)

**Time series chart:**
- X: Date
- Lines: Google ROAS, Meta ROAS, Blended ROAS
- Date range: Last 30 days

**Table: Budget Changes**
- Source: Google Sheets → budget_changes tab
- Columns: Date, Action, Direction, Shift %, Amount, Message

### Page 2: Platform Comparison

**Side-by-side scorecards:**
Left: Google Ads | Right: Meta Ads
- Spend | Spend
- ROAS | ROAS
- CPA | CPA
- Conversions | Conversions

**Combo chart:**
- Bars: Daily spend per platform
- Line: ROAS per platform
- Date range: Last 14 days

**Budget allocation pie chart:**
- Google spend vs Meta spend (last 7 days)

### Page 3: Attribution (GA4 Source)

**Top converting sources (bar chart):**
- Source/medium → conversions
- This shows how GA4 attributes conversions

**Funnel visualization:**
- Sessions → Leads → MQLs → SQLs → Won

**ROAS by campaign (table):**
- Campaign name | Platform | Spend | Conversions | ROAS
- Source: Google Sheets metrics_raw, grouped by campaign

### Page 4: Audience Performance

**Customer Match match rates:**
- Source: Google Sheets → audience_sync_log tab
- Show: Upload count, platform, date, status

**Audience size trends:**
- Google Customer Match size (from budget_changes log)
- Meta Custom Audience size

## Filters to Add

- Date range control (top right, affects all pages)
- Platform filter (Google / Meta / All)

## Setting Up Automated Refresh

Looker Studio + Google Sheets refreshes automatically every 15 minutes.

For more frequent updates (every 6h from our n8n), the Google Sheets data is always current — Looker Studio will pick up changes within ~15 minutes.

## Sharing

1. Click Share (top right)
2. Add viewers: marketing team, CEO
3. Set to: Anyone with link can view
4. Schedule email delivery: Weekly Monday report
   - File → Email delivery → Every Monday 09:00

## Looker Studio Template URL

After creating your dashboard, you can create a template:
File → Make a copy → Share as template

This allows clients to use the same dashboard connected to their own data — a potential upsell for your analytics services.
