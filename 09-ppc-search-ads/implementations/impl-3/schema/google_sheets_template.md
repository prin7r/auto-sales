# Google Sheets Dashboard Template

Create a Google Sheet with these tabs. The n8n workflows will append data automatically.

## Tab 1: Daily Stats

Columns (in order):
| date | campaign_id | campaign_name | impressions | clicks | cost | conversions | ctr | cpa | cpc | budget_consumed_percent |

Format:
- date: YYYY-MM-DD
- cost/cpa/cpc: number with 2 decimals (₽)
- ctr: percentage
- budget_consumed_percent: number

Conditional formatting:
- cpa > TARGET_CPA * 1.3 → red background
- cpa < TARGET_CPA → green background

## Tab 2: Negative KW Log

Columns:
| date_added | campaign_id | campaign_name | search_query | classification | confidence | reason | action | week_start |

Format:
- confidence: 0.0-1.0
- action: "added" | "skipped" | "pending"
- Filter: show only classification = "irrelevant"

## Tab 3: Competitor KWs Review

Columns:
| date_flagged | campaign_id | campaign_name | search_query | reason | decision | decision_date |

Purpose: Human reviews competitor queries weekly
- decision: "add_negative" | "keep_running" | "create_separate_campaign"

## Tab 4: Ad Copy Drafts

Columns:
| draft_id | persona | status | created_at | approved_at | sample_headline_1 | sample_headline_2 | sample_description |

## Tab 5: Weekly Snapshots

Columns:
| week_start | total_spend | total_clicks | total_conversions | avg_cpa | avg_ctr | negatives_added | crm_leads_attributed |

Chart: Create line chart with:
- X axis: week_start
- Y1 (left): avg_cpa
- Y2 (right): total_conversions

Target line: horizontal reference at TARGET_CPA value

## Google Sheets Service Account Setup

1. Go to Google Cloud Console → APIs → Google Sheets API → Enable
2. Create Service Account → Download JSON key
3. Save JSON to: /app/credentials/google_service_account.json
4. Share the Google Sheet with the service account email
5. Copy Sheet ID from URL: docs.google.com/spreadsheets/d/{SHEET_ID}/edit
6. Add GOOGLE_SHEETS_ID to .env
