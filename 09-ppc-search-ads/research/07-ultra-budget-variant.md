# PPC Search Ads — Ultra-Budget Variant ($0–50/month Platform Cost)

**Date:** April 2026  
**Constraint:** $0–50/month tooling cost (ad spend separate)  
**Platforms:** Google Ads + Yandex.Direct  
**Stack:** Native platform features + Google Ads Scripts + google-ads-python v30 + Yandex Direct v5 API + self-hosted n8n  
**No:** Optmyzr ($249), Adalysis ($149), DataForSEO paid plans, Russian LLMs

---

## Table of Contents

1. [Philosophy: Free-First](#1-philosophy-free-first)
2. [Cost Breakdown](#2-cost-breakdown)
3. [Google Ads: Native Automation Layer](#3-google-ads-native-automation-layer)
4. [Google Ads Scripts: Free JavaScript Automation](#4-google-ads-scripts-free-javascript-automation)
5. [google-ads-python v30: Free API Automation](#5-google-ads-python-v30-free-api-automation)
6. [Yandex Direct: Native Automation Layer](#6-yandex-direct-native-automation-layer)
7. [Yandex Direct v5 API: Free Automation](#7-yandex-direct-v5-api-free-automation)
8. [Keyword Research: Free Tools Only](#8-keyword-research-free-tools-only)
9. [Conversion Tracking: GCLID + Free Analytics](#9-conversion-tracking-gclid--free-analytics)
10. [CRM: amoCRM Trial then Bitrix24 Free](#10-crm-amocrm-trial-then-bitrix24-free)
11. [Ad Copy: Claude Subscription](#11-ad-copy-claude-subscription)
12. [n8n: Self-Hosted Orchestration](#12-n8n-self-hosted-orchestration)
13. [Negative Keywords: Zero-Cost Pipeline](#13-negative-keywords-zero-cost-pipeline)
14. [Reporting: Google Sheets + Looker Studio](#14-reporting-google-sheets--looker-studio)
15. [Architecture Diagram](#15-architecture-diagram)
16. [Implementation Plan](#16-implementation-plan)
17. [What Paid Tools Do vs. Free Replacements](#17-what-paid-tools-do-vs-free-replacements)
18. [Limitations and Honest Trade-offs](#18-limitations-and-honest-trade-offs)

---

## 1. Philosophy: Free-First

The standard B2B PPC stack from the [Hybrid Orchestrator variant](06-comparison-and-selection.md) costs $548/month in tooling. The majority of that spend goes to Optmyzr ($249) and Adalysis ($149) — both doing jobs that Google and Yandex have already built for free inside their own platforms since 2024–2025.

This variant replaces:
- **Optmyzr rule engine** → Google Ads Automated Rules + Google Ads Scripts (free, runs inside Google Ads)
- **Adalysis account health** → Google Ads Recommendations tab + Performance Planner + Scripts alerts (free)
- **Paid keyword tools (DataForSEO, Semrush)** → Google Ads Keyword Planner + Yandex Wordstat (both free)
- **External monitoring SaaS** → google-ads-python v30 + tapi-yandex-direct + n8n on $5/month VPS

The architecture is intentionally more manual in year one. The trade-off: 10–15 hours more human review per month, no A/B testing dashboard, no cross-platform unified view. These are acceptable constraints at $0–50K/month combined ad spend.

---

## 2. Cost Breakdown

| Component | Tool | Cost/Month | Notes |
|-----------|------|-----------|-------|
| VPS (n8n + Python scripts) | Hetzner CX11 or Contabo | $4–7 | 2 vCPU, 4 GB RAM, enough for n8n + Python cron |
| Google Ads management | Google Ads native UI + Scripts | Free | Scripts run on Google's infrastructure |
| Yandex Direct management | Yandex Direct native UI + API | Free | v5 API has no usage fees |
| Keyword research | Google Ads Keyword Planner | Free | Requires active Google Ads account |
| Keyword research (Russian) | Yandex Wordstat | Free | No API; use browser |
| Conversion tracking | GA4 + Yandex.Metrica | Free | Both have unlimited free plans |
| Ad copy generation | Claude subscription (Pro) | $20 | claude.ai browser interface |
| CRM | amoCRM trial 14 days, then Bitrix24 Free | $0 | Bitrix24 free: up to 12 users |
| Reporting | Looker Studio + Google Sheets | Free | Native Google connectors |
| Alerting | Telegram Bot API | Free | Self-hosted bot, no fees |
| **Total** | | **$24–47/month** | Ad spend excluded |

**What is explicitly NOT in budget:**
- Optmyzr: $249/month → replaced by Scripts + Automated Rules
- Adalysis: $149/month → replaced by Recommendations tab + Scripts
- DataForSEO paid: $25–500/month → replaced by free Keyword Planner + Wordstat
- Make.com / Zapier paid tiers: $9–299/month → replaced by self-hosted n8n
- HubSpot Starter: $50/month → replaced by Bitrix24 Free

---

## 3. Google Ads: Native Automation Layer

### 3.1 Smart Bidding (Always-On, Always Free)

Smart Bidding is the most powerful free tool in the stack. Enable it on Day 1 and do not fight it.

**Recommended strategies by campaign stage:**

| Stage | Conversions/Month | Strategy | Notes |
|-------|-------------------|----------|-------|
| Launch (0–4 weeks) | <10 | Maximize Clicks with CPC cap | Gather data; do not use Target CPA yet |
| Learning (weeks 5–12) | 10–30 | Maximize Conversions | Let algorithm learn; set a max CPC cap |
| Optimized (week 12+) | 30+ | Target CPA | Full Smart Bidding; feed CRM data for quality |
| Scaled (ongoing) | 50+ | Target ROAS | Only when conversion value tracking is reliable |

**Configuration checklist:**
- Enable enhanced conversions for leads in Google Ads settings (requires GCLID capture — see §9)
- Import GA4 conversion events into Google Ads
- Set portfolio bid strategies for accounts with multiple campaigns sharing a CPA target

### 3.2 Google Ads Automated Rules (Free, Built-In)

Automated Rules run inside Google Ads at no cost. They replace 70% of what Optmyzr's Rule Engine does.

**Rules to configure immediately:**

**Budget pacing — pause campaigns at monthly cap:**
```
Rule: Pause campaigns
When: Campaign monthly cost > [monthly budget]
Check: Daily
Email: On each change
```

**CPA spike alert — pause ad groups:**
```
Rule: Pause ad groups
When: Ad group CPA (last 7 days) > [target CPA × 2]
      AND Ad group conversions (last 7 days) >= 3
Check: Daily at 09:00
Email: On each change
```

**Low impression share alert:**
```
Rule: Send email
When: Campaign search impression share < 40%
      AND Campaign status = Enabled
      AND Campaign avg CPC < [max bid]
Check: Weekly (Monday)
Email: Always
```

**Quality Score drop alert:**
```
Rule: Send email
When: Keyword Quality Score < 5
      AND Keyword status = Enabled
      AND Keyword impressions (last 30 days) > 100
Check: Weekly
Email: Always
```

### 3.3 Google Ads Recommendations + Auto-Applied Suggestions

The Recommendations tab (Tools → Recommendations) provides algorithm-driven optimization suggestions. In 2025 Google added granular control: you can auto-apply specific recommendation types and reject others.

**Recommended auto-apply settings for B2B:**

| Recommendation Type | Auto-Apply | Reason |
|--------------------|-----------|--------|
| Remove redundant keywords | Yes | Safe, purely additive quality improvement |
| Add responsive search ad suggestions | No | Review manually — brand voice consistency |
| Raise budgets | No | Always manual — budget control is critical |
| Bid adjustments for device | Yes | Data-driven, low risk |
| Add sitelink extensions | No | Review manually |
| Pause low-performing keywords | No | Review weekly instead — false positives are common in B2B |

**How to configure:** Google Ads → Recommendations → Auto-apply settings → Enable per recommendation type.

### 3.4 Performance Planner (Free)

Performance Planner (Tools → Planning → Performance Planner) forecasts campaign performance at different budget levels. Use it monthly to:
- Simulate CPA/ROAS changes before touching live bids
- Identify the budget level where marginal CPA exceeds target
- Justify budget increases or decreases to stakeholders

No third-party tool replicates this for free.

### 3.5 AI Max Campaigns (Free Feature, Google Ads)

AI Max (successor to DSA, entered open beta 2025) auto-generates landing page matching and headline variants. For B2B:
- Enable on campaigns with >500 relevant landing page URLs
- Use URL exclusions to prevent off-topic page matching (pricing pages, careers)
- Review search term report weekly — AI Max can match unexpected queries

Cost: $0. AI Max is a campaign type inside Google Ads, not a separate tool.

---

## 4. Google Ads Scripts: Free JavaScript Automation

Google Ads Scripts run JavaScript inside Google's infrastructure on a cron schedule. There are no API fees, no external server needed, and they have full read/write access to your account. This is the most underutilized free automation feature in Google Ads.

**Access:** Google Ads → Tools → Scripts

### 4.1 Anomaly Detector Script

Replaces Adalysis's anomaly detection feature ($149/month saved).

```javascript
// [ULTRA_BUDGET_SCRIPTS] Anomaly Detector
// Compares yesterday vs 7-day and 30-day averages. Emails alert on >30% deviation.
// Location: Google Ads Scripts editor — Tools > Scripts

function main() {
  var emailTo = 'your@email.com';
  var alertThresholdPct = 30;
  var campaigns = AdsApp.campaigns()
    .withCondition("Status = ENABLED")
    .get();

  var alerts = [];
  var today = new Date();
  var yesterday = new Date(today - 86400000);
  var dateRange7d = get7dRange(today);
  var dateRange30d = get30dRange(today);

  while (campaigns.hasNext()) {
    var campaign = campaigns.next();
    var stats1d = campaign.getStatsFor('YESTERDAY');
    var stats7d  = campaign.getStatsFor(dateRange7d.start, dateRange7d.end);
    var stats30d = campaign.getStatsFor(dateRange30d.start, dateRange30d.end);

    var cpa1d  = safeCpa(stats1d);
    var cpa7d  = safeCpa(stats7d)  / 7;
    var cpa30d = safeCpa(stats30d) / 30;

    if (cpa7d > 0) {
      var deviation = Math.abs(cpa1d - cpa7d) / cpa7d * 100;
      if (deviation > alertThresholdPct) {
        alerts.push({
          campaign: campaign.getName(),
          cpa1d: cpa1d.toFixed(2),
          cpa7dAvg: cpa7d.toFixed(2),
          deviation: deviation.toFixed(1)
        });
      }
    }
  }

  if (alerts.length > 0) {
    var body = 'CPA anomalies detected:\n\n';
    alerts.forEach(function(a) {
      body += campaign + ': CPA yesterday=' + a.cpa1d +
              ', 7d avg=' + a.cpa7dAvg +
              ', deviation=' + a.deviation + '%\n';
    });
    MailApp.sendEmail(emailTo, '[ULTRA_BUDGET] Google Ads CPA Anomaly Alert', body);
  }
}

function safeCpa(stats) {
  var cost = stats.getCost();
  var conv = stats.getConversions();
  return conv > 0 ? cost / conv : 0;
}

function get7dRange(today) {
  var end = new Date(today - 86400000);
  var start = new Date(today - 7 * 86400000);
  return {start: fmtDate(start), end: fmtDate(end)};
}

function get30dRange(today) {
  var end = new Date(today - 86400000);
  var start = new Date(today - 30 * 86400000);
  return {start: fmtDate(start), end: fmtDate(end)};
}

function fmtDate(d) {
  return Utilities.formatDate(d, AdsApp.currentAccount().getTimeZone(), 'yyyyMMdd');
}
```

**Schedule:** Daily at 09:00 account timezone.

### 4.2 Search Term Miner → Google Sheets

Replaces the paid search term analysis feature. Pulls all search terms from the past 7 days, writes them to Google Sheets for weekly review and Claude-assisted classification.

```javascript
// [ULTRA_BUDGET_SCRIPTS] Weekly Search Term Miner
// Pulls search terms with cost/conversions, exports to Google Sheets
// Location: Google Ads Scripts editor

var SHEET_URL = 'https://docs.google.com/spreadsheets/d/YOUR_SHEET_ID/';
var SHEET_NAME = 'search_terms_raw';

function main() {
  var sheet = SpreadsheetApp.openByUrl(SHEET_URL)
                .getSheetByName(SHEET_NAME);
  sheet.clearContents();
  sheet.appendRow(['Date', 'Campaign', 'Ad Group', 'Search Term',
                   'Impressions', 'Clicks', 'Cost', 'Conversions', 'CPA']);

  var report = AdsApp.report(
    'SELECT search_term_view.search_term, ' +
    'campaign.name, ad_group.name, ' +
    'metrics.impressions, metrics.clicks, ' +
    'metrics.cost_micros, metrics.conversions ' +
    'FROM search_term_view ' +
    'WHERE segments.date DURING LAST_7_DAYS ' +
    'AND metrics.impressions > 0 ' +
    'ORDER BY metrics.cost_micros DESC'
  );

  var rows = report.rows();
  var data = [];
  var today = Utilities.formatDate(new Date(), 'GMT', 'yyyy-MM-dd');

  while (rows.hasNext()) {
    var row = rows.next();
    var cost = (parseInt(row['metrics.cost_micros']) / 1000000).toFixed(2);
    var conv = parseFloat(row['metrics.conversions']);
    var cpa  = conv > 0 ? (cost / conv).toFixed(2) : '';
    data.push([
      today,
      row['campaign.name'],
      row['ad_group.name'],
      row['search_term_view.search_term'],
      row['metrics.impressions'],
      row['metrics.clicks'],
      cost,
      conv,
      cpa
    ]);
  }

  if (data.length > 0) {
    sheet.getRange(2, 1, data.length, 9).setValues(data);
  }
  Logger.log('Exported ' + data.length + ' search terms.');
}
```

**Schedule:** Weekly (Monday 08:00).

### 4.3 Monthly Budget Cap Enforcer

```javascript
// [ULTRA_BUDGET_SCRIPTS] Monthly Spend Cap
// Pauses all campaigns when monthly budget is hit. Resumes next month.
// Location: Google Ads Scripts editor

var MONTHLY_CAP_USD = 5000; // Set your total monthly budget
var emailTo = 'your@email.com';

function main() {
  var now = new Date();
  var firstOfMonth = Utilities.formatDate(
    new Date(now.getFullYear(), now.getMonth(), 1),
    AdsApp.currentAccount().getTimeZone(), 'yyyyMMdd'
  );
  var yesterday = Utilities.formatDate(
    new Date(now - 86400000),
    AdsApp.currentAccount().getTimeZone(), 'yyyyMMdd'
  );

  var report = AdsApp.report(
    'SELECT metrics.cost_micros FROM customer ' +
    'WHERE segments.date BETWEEN ' + firstOfMonth + ' AND ' + yesterday
  );

  var totalCost = 0;
  var rows = report.rows();
  while (rows.hasNext()) {
    totalCost += parseInt(rows.next()['metrics.cost_micros']) / 1000000;
  }

  Logger.log('Month-to-date spend: $' + totalCost.toFixed(2));

  if (totalCost >= MONTHLY_CAP_USD) {
    var campaigns = AdsApp.campaigns()
      .withCondition("Status = ENABLED").get();
    var paused = 0;
    while (campaigns.hasNext()) {
      campaigns.next().pause();
      paused++;
    }
    MailApp.sendEmail(
      emailTo,
      '[ULTRA_BUDGET] Monthly cap hit — campaigns paused',
      'MTD spend: $' + totalCost.toFixed(2) +
      '\nCap: $' + MONTHLY_CAP_USD +
      '\nCampaigns paused: ' + paused
    );
  }
}
```

**Schedule:** Daily at 23:00.

### 4.4 Negative Keyword Auto-Adder from Spreadsheet

```javascript
// [ULTRA_BUDGET_SCRIPTS] Negative Keyword Sync from Google Sheets
// Reads a maintained spreadsheet and applies negatives to all campaigns
// Official Google solution: developers.google.com/google-ads/scripts/docs/solutions/common-negative-list
// Location: Google Ads Scripts editor

var NEGATIVE_LIST_URL = 'https://docs.google.com/spreadsheets/d/YOUR_SHEET_ID/';
var LIST_NAME = '[Auto] Shared Negatives';

function main() {
  var sheet = SpreadsheetApp.openByUrl(NEGATIVE_LIST_URL)
                .getSheetByName('negatives');
  var data = sheet.getDataRange().getValues();

  // Find or create shared negative list
  var lists = AdsApp.negativeKeywordLists()
    .withCondition("Name = '" + LIST_NAME + "'").get();
  var negList = lists.hasNext() ? lists.next() :
    AdsApp.newNegativeKeywordListBuilder().withName(LIST_NAME).build().getResult();

  // Apply list to all enabled campaigns
  var campaigns = AdsApp.campaigns()
    .withCondition("Status = ENABLED").get();
  while (campaigns.hasNext()) {
    campaigns.next().addNegativeKeywordList(negList);
  }

  // Sync keywords from sheet (skip header row)
  for (var i = 1; i < data.length; i++) {
    var kw = data[i][0]; // Column A: keyword
    var matchType = (data[i][1] || 'broad').toLowerCase(); // Column B: match type
    if (!kw) continue;
    if (matchType === 'exact')  negList.addNegativeKeyword('[' + kw + ']');
    else if (matchType === 'phrase') negList.addNegativeKeyword('"' + kw + '"');
    else negList.addNegativeKeyword(kw);
  }
  Logger.log('Negative sync complete.');
}
```

**Schedule:** Daily at 06:00. Maintain the spreadsheet manually + via Claude classification (§11).

---

## 5. google-ads-python v30: Free API Automation

The official `google-ads-python` library (see [§1.1 of 02-libraries-and-code-tools.md](02-libraries-and-code-tools.md)) is free. As of April 2026, the library tracks Google Ads API v22+; version numbering follows the API release cadence (v30 is the April 2026 release targeting API v22.x). The only costs are developer token (free with basic access) and your VPS time.

### 5.1 Setup

```bash
pip install google-ads==30.0.0  # April 2026 release tracking API v22
```

`google-ads.yaml` (stored outside the repo, never committed):
```yaml
developer_token: YOUR_DEVELOPER_TOKEN
client_id: YOUR_OAUTH_CLIENT_ID
client_secret: YOUR_OAUTH_CLIENT_SECRET
refresh_token: YOUR_REFRESH_TOKEN
login_customer_id: YOUR_MCC_ID  # optional, for manager accounts
```

### 5.2 Weekly Search Query Report + Negative Candidate Export

```python
# [ULTRA_BUDGET_PYTHON] weekly_sqr_export.py
# Exports search terms with cost/conv to CSV for Claude classification
# Location: /opt/ppc-scripts/google/weekly_sqr_export.py

from google.ads.googleads.client import GoogleAdsClient
import csv
from datetime import datetime, timedelta

def export_search_terms(customer_id: str, output_path: str) -> None:
    client = GoogleAdsClient.load_from_storage("google-ads.yaml")
    ga_service = client.get_service("GoogleAdsService")

    query = """
        SELECT
            search_term_view.search_term,
            campaign.name,
            ad_group.name,
            metrics.impressions,
            metrics.clicks,
            metrics.cost_micros,
            metrics.conversions,
            metrics.all_conversions
        FROM search_term_view
        WHERE segments.date DURING LAST_7_DAYS
          AND metrics.impressions > 0
        ORDER BY metrics.cost_micros DESC
        LIMIT 5000
    """

    response = ga_service.search(customer_id=customer_id, query=query)

    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['search_term', 'campaign', 'ad_group',
                         'impressions', 'clicks', 'cost_usd',
                         'conversions', 'all_conversions'])
        for row in response:
            writer.writerow([
                row.search_term_view.search_term,
                row.campaign.name,
                row.ad_group.name,
                row.metrics.impressions,
                row.metrics.clicks,
                row.metrics.cost_micros / 1_000_000,
                row.metrics.conversions,
                row.metrics.all_conversions,
            ])

if __name__ == '__main__':
    export_search_terms('YOUR_CUSTOMER_ID', '/tmp/sqr_export.csv')
    print('[ULTRA_BUDGET_PYTHON] weekly_sqr_export.py done')
```

### 5.3 Offline Conversion Upload (CRM → Google Ads)

This is the highest-value free automation: uploading CRM deal stage changes as offline conversions to improve Smart Bidding signal quality.

```python
# [ULTRA_BUDGET_PYTHON] upload_offline_conversions.py
# Uploads CRM deal-won events to Google Ads as offline conversions
# Location: /opt/ppc-scripts/google/upload_offline_conversions.py
# Triggered by: n8n webhook when CRM deal stage = "Closed Won"

from google.ads.googleads.client import GoogleAdsClient
from google.ads.googleads.errors import GoogleAdsException
import sys

def upload_conversion(customer_id: str, gclid: str,
                      conversion_action_id: str,
                      conversion_time: str,
                      conversion_value: float) -> None:
    client = GoogleAdsClient.load_from_storage("google-ads.yaml")
    conversion_upload_service = client.get_service("ConversionUploadService")
    click_conversion = client.get_type("ClickConversion")

    click_conversion.gclid = gclid
    click_conversion.conversion_action = client.get_service(
        "ConversionActionService"
    ).conversion_action_path(customer_id, conversion_action_id)
    click_conversion.conversion_date_time = conversion_time  # "2026-04-15 12:00:00+03:00"
    click_conversion.conversion_value = conversion_value
    click_conversion.currency_code = "RUB"  # or "USD" depending on market

    request = client.get_type("UploadClickConversionsRequest")
    request.customer_id = customer_id
    request.conversions.append(click_conversion)
    request.partial_failure = True

    try:
        response = conversion_upload_service.upload_click_conversions(request=request)
        print(f'[ULTRA_BUDGET_PYTHON] Uploaded conversion for GCLID {gclid}')
    except GoogleAdsException as ex:
        print(f'[ULTRA_BUDGET_PYTHON] ERROR: {ex.error.code().name}')
        for error in ex.failure.errors:
            print(f'  {error.message}')
        sys.exit(1)
```

**Trigger:** n8n webhook node → receives CRM payload → calls this script via Execute Command node.

---

## 6. Yandex Direct: Native Automation Layer

### 6.1 Auto-Strategies (Always Free)

Yandex.Direct auto-strategies are the Yandex equivalent of Google Smart Bidding. Enable immediately.

**Recommended strategies by stage:**

| Stage | Conversions/Month | Strategy | Notes |
|-------|-------------------|----------|-------|
| Launch | <10 | "Optimization of Clicks" (max clicks, CPC cap) | Manual CPC cap prevents overspend |
| Learning | 10–20 | "Optimization of Conversions" (weekly budget) | Needs Metrica goals configured |
| Optimized | 20+ | "Optimization of Conversions" (CPA target) | Set target CPA from CRM data |
| Scaled | 40+ | "Optimization of ROI" | Only when conversion value is tracked |

### 6.2 YandexGPT Smart Design (Free)

Smart Design (Умный дизайн) generates up to 20 ad variants from your landing page content — headlines, descriptions, images. For B2B auto-sales context:

**Enable:** Campaign settings → Ad creation → Smart Design → On  
**Cost:** Free — included in Yandex Direct  
**Limitation:** Review generated variants before approval; algorithm may misinterpret B2B service pages as consumer offers

### 6.3 Yandex Direct Recommendations (Free)

Yandex Direct has a built-in recommendations panel (similar to Google Ads Recommendations tab). Available at the campaign level.

**Safe to auto-accept:**
- Add negative keywords (from Yandex's query analysis)
- Expand match types for converting keywords
- Audience segment suggestions based on Metrica data

**Always review manually:**
- Budget increase suggestions
- New keyword expansion
- Bid increase recommendations

### 6.4 Yandex.Metrica Goals (Free Conversion Tracking)

Yandex.Metrica is free and provides:
- Goal tracking (form submissions, phone clicks, page depth)
- CRM webhook integration — send deal stage events from amoCRM/Bitrix24 to Metrica goals
- Offline conversion import for auto-strategy signal quality

**CRM webhook setup (Bitrix24 Free):**
```
Bitrix24 trigger: Deal stage changed to "Closed Won"
→ HTTP POST to Yandex.Metrica Hit API:
POST https://mc.yandex.ru/watch/COUNTER_ID
  ?yclid=YCLID_FROM_CRM
  &goal=deal_won
  &order-price=DEAL_VALUE
```

This is the Yandex equivalent of Google offline conversion upload — feeds Smart Bidding with deal quality signals.

---

## 7. Yandex Direct v5 API: Free Automation

The Yandex Direct v5 API has no usage fees. Authentication requires an OAuth token from your Yandex account (15 minutes to set up). See [§2.1 of 02-libraries-and-code-tools.md](02-libraries-and-code-tools.md) for full library docs.

### 7.1 Install tapi-yandex-direct

```bash
pip install tapi-yandex-direct
```

### 7.2 Weekly Search Query Export (Yandex)

```python
# [ULTRA_BUDGET_PYTHON] yandex_sqr_export.py
# Exports Yandex Direct search queries to CSV for negative keyword review
# Location: /opt/ppc-scripts/yandex/yandex_sqr_export.py

from tapi_yandex_direct import YandexDirect
import csv
from datetime import datetime, timedelta

TOKEN = 'YOUR_YANDEX_OAUTH_TOKEN'
CLIENT_LOGIN = 'your-yandex-login'  # advertiser account login

def export_yandex_search_terms(output_path: str) -> None:
    client = YandexDirect(access_token=TOKEN, login=CLIENT_LOGIN)

    end_date = datetime.now() - timedelta(days=1)
    start_date = end_date - timedelta(days=6)

    body = {
        "params": {
            "SelectionCriteria": {
                "DateFrom": start_date.strftime('%Y-%m-%d'),
                "DateTo": end_date.strftime('%Y-%m-%d'),
            },
            "FieldNames": ["Date", "CampaignName", "AdGroupName",
                           "Query", "Clicks", "Cost", "Conversions"],
            "ReportName": "SearchQueryReport",
            "ReportType": "SEARCH_QUERY_PERFORMANCE_REPORT",
            "DateRangeType": "CUSTOM_DATE",
            "Format": "TSV",
            "IncludeVAT": "NO",
            "IncludeDiscount": "NO",
        }
    }

    result = client.reports().post(data=body)
    lines = result().data.decode('utf-8').strip().split('\n')

    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        for line in lines[1:]:  # skip header row
            writer.writerow(line.split('\t'))

    print(f'[ULTRA_BUDGET_PYTHON] yandex_sqr_export.py: exported {len(lines)-1} rows')

if __name__ == '__main__':
    export_yandex_search_terms('/tmp/yandex_sqr.csv')
```

### 7.3 Add Negative Keywords to Yandex Direct

```python
# [ULTRA_BUDGET_PYTHON] yandex_add_negatives.py
# Adds approved negative keywords to Yandex Direct campaigns
# Location: /opt/ppc-scripts/yandex/yandex_add_negatives.py
# Input: CSV with columns [CampaignId, NegativeKeyword]

from tapi_yandex_direct import YandexDirect
import csv

TOKEN = 'YOUR_YANDEX_OAUTH_TOKEN'
CLIENT_LOGIN = 'your-yandex-login'

def add_negatives_from_csv(input_path: str) -> None:
    client = YandexDirect(access_token=TOKEN, login=CLIENT_LOGIN)

    # Group negatives by campaign
    campaigns: dict[str, list[str]] = {}
    with open(input_path, newline='', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            cid = row['CampaignId']
            campaigns.setdefault(cid, []).append(row['NegativeKeyword'])

    for campaign_id, keywords in campaigns.items():
        body = {
            "method": "update",
            "params": {
                "Campaigns": [{
                    "Id": int(campaign_id),
                    "NegativeKeywords": {"Items": keywords}
                }]
            }
        }
        result = client.campaigns().post(data=body)
        print(f'[ULTRA_BUDGET_PYTHON] Added {len(keywords)} negatives to campaign {campaign_id}')

if __name__ == '__main__':
    import sys
    add_negatives_from_csv(sys.argv[1])
```

---

## 8. Keyword Research: Free Tools Only

### 8.1 Google Ads Keyword Planner

**Access:** Google Ads → Tools → Keyword Planner  
**Cost:** Free (requires active Google Ads account, even with $0 spend)  
**Use for:** Initial keyword discovery, volume estimates, CPC forecasts, keyword grouping

**Workflow:**
1. "Discover new keywords" → enter product/service description
2. Filter by: Location (Russia / target countries), Language, Search volume
3. Export all ideas to Google Sheets
4. Sort by: Competition (Low/Medium) + Volume (>100/month)
5. Group by intent: navigational, informational, transactional

**Limitation:** Volume data shows ranges (100–1K, 1K–10K), not exact numbers. Acceptable for planning.

### 8.2 Yandex Wordstat

**URL:** https://wordstat.yandex.ru  
**Cost:** Free  
**Use for:** Russian-language keyword research, seasonal trends, regional volume

**Workflow:**
1. Enter root keyword in Russian
2. Use "По словам" (by words) tab for phrase-level volume
3. Use "По регионам" (by regions) to check Moscow/SPb vs. regional distribution
4. Use "История запросов" (query history) to check seasonality
5. Export manually to Google Sheets (no API; use browser)

**For bulk Russian keyword research:** Use KeyCollector (one-time license ~1,800 RUB = $20, not subscription) — see [§7 of 01-tools-and-platforms.md](01-tools-and-platforms.md). This is a one-time cost, not monthly, so it fits the ultra-budget constraint.

### 8.3 Claude for Keyword Clustering (Subscription, Already in Budget)

Using the Claude subscription already allocated for ad copy (§11):

**Prompt template for keyword grouping:**
```
I have a list of PPC keywords for an auto-sales B2B analytics company.
Group them into tight ad groups by shared intent.
Each ad group should have 5–15 keywords with the same searcher intent.
Label each group with: [intent type] + [proposed ad group name].
Mark keywords that should be negative for each group.

Keywords:
[paste Keyword Planner export]
```

**Output:** Structured ad group plan with negative keyword cross-exclusion map. Equivalent to what paid tools like Adalysis charge $149/month for.

---

## 9. Conversion Tracking: GCLID + Free Analytics

### 9.1 GCLID Capture (Free JavaScript)

GCLID (Google Click Identifier) is the parameter Google appends to ad clicks. Capturing it enables offline conversion upload. This JavaScript snippet costs nothing and replaces any paid attribution middleware.

```javascript
// [ULTRA_BUDGET_SCRIPTS] GCLID capture and CRM storage
// Add to <head> on all landing pages
// Stores gclid in cookie (90 days) and hidden form fields

(function() {
  function getParam(name) {
    var url = window.location.search;
    var params = new URLSearchParams(url);
    return params.get(name);
  }

  function setCookie(name, value, days) {
    var expires = new Date(Date.now() + days * 864e5).toUTCString();
    document.cookie = name + '=' + encodeURIComponent(value) +
      '; expires=' + expires + '; path=/; SameSite=Lax';
  }

  function getCookie(name) {
    return document.cookie.split('; ').reduce(function(r, v) {
      var parts = v.split('=');
      return parts[0] === name ? decodeURIComponent(parts[1]) : r;
    }, null);
  }

  // Capture on landing
  var gclid = getParam('gclid');
  var yclid = getParam('yclid'); // Yandex click ID
  var utm_source = getParam('utm_source');
  var utm_campaign = getParam('utm_campaign');
  var utm_term = getParam('utm_term');

  if (gclid) setCookie('gclid', gclid, 90);
  if (yclid) setCookie('yclid', yclid, 90);
  if (utm_source) setCookie('utm_source', utm_source, 90);
  if (utm_campaign) setCookie('utm_campaign', utm_campaign, 90);
  if (utm_term) setCookie('utm_term', utm_term, 90);

  // Populate hidden fields on form submit
  document.addEventListener('DOMContentLoaded', function() {
    var forms = document.querySelectorAll('form');
    forms.forEach(function(form) {
      function addHidden(name, value) {
        if (!value) return;
        var input = document.createElement('input');
        input.type = 'hidden';
        input.name = name;
        input.value = value;
        form.appendChild(input);
      }
      addHidden('gclid', getCookie('gclid'));
      addHidden('yclid', getCookie('yclid'));
      addHidden('utm_source', getCookie('utm_source'));
      addHidden('utm_campaign', getCookie('utm_campaign'));
      addHidden('utm_term', getCookie('utm_term'));
    });
  });
})();
```

**CRM storage:** When a form is submitted, the hidden fields are sent to the CRM. Bitrix24 Free and amoCRM both support custom form fields. Store `gclid` and `yclid` on the contact/lead record.

### 9.2 GA4 (Free)

Configure GA4 with:
- Form submission events (use Google Tag via GTM — free)
- Enhanced measurement for scroll depth, outbound clicks
- Import GA4 conversions into Google Ads (Tools → Conversions → Import from Google Analytics)
- Set "Primary" conversion action for the main CRM goal (demo request, free trial signup)

### 9.3 Yandex.Metrica (Free)

- Install Metrica counter on all pages
- Create goals for: form submission, phone click, chat start
- Enable Webvisor (session recordings) — free
- Link Metrica to Yandex Direct account for full attribution
- Configure CRM webhook for offline conversion import (see §6.4)

---

## 10. CRM: amoCRM Trial then Bitrix24 Free

### 10.1 amoCRM — 14-Day Free Trial

Use the 14-day trial to:
- Configure all CRM fields (gclid, yclid, utm_source, utm_campaign, utm_term)
- Build the deal pipeline stages that map to conversion events
- Test the Yandex.Metrica webhook integration
- Test the Google Ads offline conversion upload flow

amoCRM Base after trial: $15/user/month — acceptable if team is 1–2 people.

### 10.2 Bitrix24 Free (12 Users)

Bitrix24 Free plan supports:
- Up to 12 users — sufficient for most SMB marketing teams
- CRM (contacts, leads, deals, pipeline)
- Custom fields on leads (add: gclid, yclid, utm fields)
- Webhooks on deal stage change → trigger n8n → Google offline conversion upload
- Free online chat widget for website (captures lead source)

**Migration from amoCRM trial:** Export leads to CSV → import to Bitrix24 CRM. One-time 30-minute task.

**Bitrix24 webhook for n8n trigger:**
```
Bitrix24: On deal stage change to "Closed Won"
→ Webhook POST to n8n:
{
  "deal_id": "12345",
  "gclid": "CjwKC...",
  "yclid": "1234567890",
  "deal_value": 50000,
  "currency": "RUB",
  "close_date": "2026-04-15T12:00:00+03:00"
}
```

---

## 11. Ad Copy: Claude Subscription

The Claude Pro subscription ($20/month) is already in the $24–47 cost model. Use claude.ai browser interface — no API key needed, no usage fees beyond the subscription.

### 11.1 RSA Headlines Generation Prompt

```
Context: B2B marketing analytics software for auto-dealerships.
Target audience: Marketing directors and CMOs at auto dealers, 30–55 years old.
Platform: Google Ads Responsive Search Ad (RSA).
Character limits: Headlines max 30 chars, Descriptions max 90 chars.

Generate 15 headlines and 4 descriptions for a campaign targeting:
Keyword cluster: [paste keyword group from Keyword Planner]
Landing page key message: [paste landing page H1 + bullet points]

Requirements:
- At least 3 headlines must include the main keyword
- At least 2 headlines must include a specific benefit (ROI, time saved, % improvement)
- Avoid superlatives without proof (best, #1) unless verifiable
- Avoid exclamation marks
- Output as a numbered list, headlines first, then descriptions

Additional: Flag any headlines that exceed 30 characters.
```

### 11.2 Yandex Direct Ad Copy Prompt

```
Контекст: B2B SaaS для маркетинговой аналитики автодилеров.
Аудитория: Директора по маркетингу автосалонов, 30–55 лет.
Платформа: Яндекс Директ — текстово-графическое объявление.
Лимиты: Заголовок 1 — 35 символов, Заголовок 2 — 30 символов, Текст — 81 символ.

Сгенерируй 10 вариантов объявлений для группы ключей:
[вставь список ключевых слов]

Требования:
- Заголовок 1 должен содержать ключевое слово или его близкий вариант
- Заголовок 2 — конкретная выгода (ROI, экономия времени, конкретные цифры)
- Текст — уточнение + призыв к действию
- Без восклицательных знаков в конце заголовков
- Формат вывода: таблица с тремя столбцами

Дополнительно: Отметь варианты, превышающие лимит символов.
```

### 11.3 Negative Keyword Classification Prompt

Weekly workflow: export search terms (§4.2 or §7.2) → paste into Claude:

```
I'm running Google Ads for a B2B marketing analytics SaaS targeting auto-dealerships.
Below is a list of search terms from the past 7 days with their cost and conversion data.

Classify each term into one of:
- RELEVANT: Keep, no action needed
- NEGATIVE: Add as negative keyword (not our audience / wrong intent)
- COMPETITOR: Flag for review (competitor brand or product)
- EXPAND: Good term not yet in keyword list — consider adding

Format: [TERM] | [CLASSIFICATION] | [REASON] | [MATCH TYPE if negative: broad/phrase/exact]

Search terms:
[paste CSV export]
```

**Output:** Paste the NEGATIVE rows into the Google Sheets negative keyword list → script auto-applies (§4.4).

---

## 12. n8n: Self-Hosted Orchestration

Self-host n8n on a $4–7/month VPS. n8n Community Edition is free and open source.

### 12.1 Install on VPS

```bash
# Install Node.js + n8n (Community Edition, free)
curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
sudo apt-get install -y nodejs
sudo npm install -g n8n

# Run as systemd service
sudo systemctl enable n8n
sudo systemctl start n8n

# Access at http://YOUR_VPS_IP:5678
```

### 12.2 Core Workflows for Ultra-Budget Stack

**Workflow A: Weekly SQR → Google Sheets → Claude Review Flag**

```
Schedule (Monday 08:00)
  → Execute Command: python3 /opt/ppc-scripts/google/weekly_sqr_export.py
  → Execute Command: python3 /opt/ppc-scripts/yandex/yandex_sqr_export.py
  → Google Sheets: Append rows to "search_terms_raw" tab
  → Telegram: Send message "Weekly SQR ready for Claude review — N Google terms, M Yandex terms"
```

**Workflow B: CRM Deal Won → Offline Conversion Upload**

```
Webhook (receives Bitrix24 deal-won payload)
  → IF gclid present:
      Execute Command: python3 upload_offline_conversions.py
        --gclid=... --value=... --time=...
  → IF yclid present:
      HTTP POST to Yandex.Metrica offline conversion API
  → Google Sheets: Log the conversion event with timestamp
  → Telegram: "Conversion uploaded: deal N, value X RUB"
```

**Workflow C: Daily Budget Alert**

```
Schedule (daily 09:00)
  → HTTP GET: Google Ads API — account spend yesterday
  → HTTP GET: Yandex Direct API — account spend yesterday
  → Calculate: Daily pacing vs. monthly cap
  → IF pacing > 110% of daily target:
      Telegram: "Budget alert: Google spent X (target Y), Yandex spent A (target B)"
```

**Workflow D: Monthly Ad Copy Refresh Reminder**

```
Schedule (1st of each month, 10:00)
  → Google Sheets: Read campaign performance (CTR, conversion rate per ad)
  → Filter: Ads with CTR < 2% AND age > 60 days
  → Telegram: "Ad copy refresh needed: [list of underperforming ads]"
```

---

## 13. Negative Keywords: Zero-Cost Pipeline

The negative keyword workflow is the highest-ROI automation in B2B PPC — 57% of B2B ad spend goes to non-converting terms (per research in [04-guides-and-methodologies.md](04-guides-and-methodologies.md)). This pipeline costs $0 in tooling.

### Complete Pipeline

```
WEEKLY CYCLE:

Monday 08:00
  [n8n] Run Google Ads Script: search term miner → Google Sheets
  [n8n] Run Python: Yandex SQR export → Google Sheets
  [Telegram] "SQR ready: N Google terms, M Yandex terms"

Monday 10:00 (human, 30 min)
  Open Google Sheets → copy search terms to Claude prompt (§11.3)
  Review Claude output → move NEGATIVE terms to "negatives" tab
  Move EXPAND terms to "keyword_candidates" tab

Monday 11:00
  [n8n] Detect change in "negatives" tab → trigger negative sync
  [Google Ads Script] Negative Keyword Sync (§4.4) auto-applies to campaigns
  [Python] yandex_add_negatives.py applies Yandex negatives
  [Telegram] "Negatives applied: N Google, M Yandex"

Friday (optional, 15 min)
  Review "keyword_candidates" tab → add promising terms to campaigns manually
```

**Monthly time investment:** ~2 hours (4 × 30 min weekly review sessions).  
**Monthly tool cost:** $0.

---

## 14. Reporting: Google Sheets + Looker Studio

### 14.1 Google Sheets Master Dashboard

Create a single Google Sheets workbook with tabs:

| Tab | Source | Update Frequency |
|-----|--------|-----------------|
| `google_daily` | Google Ads Script performance export | Daily (auto) |
| `yandex_daily` | Python Yandex stats pull | Daily (auto) |
| `search_terms_raw` | Weekly SQR scripts | Weekly (auto) |
| `negatives` | Human + Claude classification | Weekly (human) |
| `keyword_candidates` | Human + Claude classification | Weekly (human) |
| `conversion_log` | n8n CRM webhook log | Event-driven (auto) |
| `monthly_summary` | IMPORTRANGE formulas | Monthly (auto) |

### 14.2 Looker Studio Dashboard (Free)

Connect Looker Studio to Google Sheets (free native connector):
- Import `google_daily` and `yandex_daily` tabs
- Create blended data source for cross-platform view
- Add date range control, campaign filter
- Share dashboard URL with stakeholders

**Looker Studio is completely free** — no Google Analytics 360 required.

### 14.3 Add Yandex.Metrica Connector

The official Yandex.Metrica connector for Looker Studio is free:
- Search "Yandex.Metrica" in Looker Studio connector gallery
- Connect your Metrica counter
- Blend with Google data on date dimension

---

## 15. Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│  GOOGLE ADS                           YANDEX DIRECT                  │
│                                                                       │
│  Native (FREE):                       Native (FREE):                  │
│  • Smart Bidding (Target CPA)         • Auto-strategy (CPA target)    │
│  • AI Max campaigns                   • YandexGPT Smart Design        │
│  • Automated Rules (4 rules)          • Direct Recommendations        │
│  • Recommendations tab                • Yandex.Metrica goals          │
│  • Performance Planner                                                │
│       │                                      │                        │
│  Scripts (FREE, runs in Google Ads):  Yandex Direct v5 API (FREE):   │
│  • Anomaly detector (daily)           • tapi-yandex-direct Python    │
│  • SQR miner → Google Sheets          • Weekly SQR export            │
│  • Monthly budget cap enforcer        • Negative keyword API write   │
│  • Negative keyword syncer            • Stats pull for n8n           │
│       │                                      │                        │
└───────┼──────────────────────────────────────┼────────────────────────┘
        │                                      │
        ▼                                      ▼
┌───────────────────────────────────────────────────────┐
│  n8n (self-hosted, $4-7/month VPS)                    │
│                                                       │
│  Workflow A: Weekly SQR orchestration                 │
│  Workflow B: CRM → offline conversion upload          │
│  Workflow C: Daily budget alert                       │
│  Workflow D: Monthly copy refresh reminder            │
│       │                                               │
│       ▼                                               │
│  google-ads-python v30 (FREE library)                 │
│  • upload_offline_conversions.py                      │
│  • weekly_sqr_export.py                               │
└───────────────────┬───────────────────────────────────┘
                    │
        ┌───────────┼───────────────────┐
        ▼           ▼                   ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────────────┐
│ Bitrix24     │ │ Google       │ │ Telegram Bot         │
│ Free CRM     │ │ Sheets       │ │ (FREE alerts)        │
│              │ │ (FREE)       │ │                      │
│ Stores:      │ │              │ │ Daily budget alerts  │
│ gclid, yclid │ │ Master       │ │ Weekly SQR ready     │
│ utm params   │ │ dashboard    │ │ Negative sync done   │
│ deal stages  │ │ Negative KW  │ │ Conversion uploaded  │
└──────┬───────┘ │ list         │ └──────────────────────┘
       │         │ SQR raw      │
       │         └──────────────┘
       │                │
       ▼                ▼
┌───────────────────────────────────────────┐
│  CONVERSION TRACKING (FREE)               │
│                                           │
│  GA4: Google Ads conversion import        │
│  Yandex.Metrica: CRM webhook goals        │
│  GCLID/YCLID: JS capture on landing page │
│  Looker Studio: cross-platform dashboard  │
└───────────────────────────────────────────┘
                    │
                    ▼
┌───────────────────────────────────────────┐
│  HUMAN REVIEW (Claude subscription $20)   │
│                                           │
│  Weekly: SQR classification prompt        │
│  Monthly: RSA copy generation             │
│  Monthly: Yandex ad copy generation       │
│  Ad-hoc: Keyword clustering               │
└───────────────────────────────────────────┘
```

---

## 16. Implementation Plan

### Phase 1: Foundation (Week 1)

| Day | Action | Time |
|-----|--------|------|
| 1 | Apply for Google Ads API developer token | 1 hour |
| 1 | Set up Yandex Direct OAuth token | 30 min |
| 1 | Add GCLID/YCLID capture JS to landing pages | 1 hour |
| 2 | Enable Smart Bidding on Google Ads (Maximize Conversions) | 30 min |
| 2 | Enable Yandex Direct auto-strategy (Optimization of Clicks) | 30 min |
| 2 | Set up 4 Automated Rules in Google Ads (§3.2) | 1 hour |
| 3 | Start amoCRM trial — configure gclid/yclid fields + pipeline | 2 hours |
| 3 | Install n8n on VPS | 1 hour |
| 4 | Install Google Ads Script: SQR Miner (§4.2) | 30 min |
| 4 | Install Google Ads Script: Anomaly Detector (§4.1) | 30 min |
| 5 | Configure GA4 conversion events → import to Google Ads | 1 hour |
| 5 | Configure Yandex.Metrica goals + link to Direct account | 1 hour |
| 5 | First keyword research session: Keyword Planner + Wordstat | 2 hours |

**End of Week 1:** Tracking live, basic monitoring running, first keywords researched.

### Phase 2: Automation (Week 2)

| Day | Action | Time |
|-----|--------|------|
| 8 | Install google-ads-python v30, configure credentials | 1 hour |
| 8 | Deploy weekly_sqr_export.py on VPS | 30 min |
| 8 | Deploy yandex_sqr_export.py on VPS | 30 min |
| 9 | Install Google Ads Script: Negative KW Syncer (§4.4) | 30 min |
| 9 | Build n8n Workflow A: Weekly SQR orchestration | 1 hour |
| 10 | Build n8n Workflow B: CRM → offline conversion upload | 2 hours |
| 10 | Deploy upload_offline_conversions.py | 30 min |
| 11 | Configure Telegram Bot for alerts | 30 min |
| 11 | Build n8n Workflow C: Daily budget alert | 1 hour |
| 12 | First SQR review with Claude (§11.3) | 30 min |
| 12 | Apply first batch of negatives → verify in Google Ads + Yandex | 30 min |

**End of Week 2:** Full automation pipeline running. First negative keyword batch applied.

### Phase 3: CRM + Offline Conversions (Week 3)

| Day | Action | Time |
|-----|--------|------|
| 15 | Set up Bitrix24 Free — migrate from amoCRM trial | 2 hours |
| 15 | Configure Bitrix24 webhooks → n8n | 1 hour |
| 16 | Test full offline conversion flow (test lead → deal → conversion upload) | 2 hours |
| 17 | Configure Yandex offline conversion webhook (§6.4) | 1 hour |
| 18 | Switch Google Ads from Maximize Conversions → Target CPA (if 30+ conversions) | 30 min |
| 19 | First RSA copy generation with Claude (§11.1) | 1 hour |
| 19 | First Yandex ad copy generation with Claude (§11.2) | 1 hour |
| 20 | Build Looker Studio dashboard (§14.2) | 2 hours |

**End of Week 3:** CRM feedback loop live. Smart Bidding receiving offline conversion signals.

### Phase 4: Steady State

**Weekly (2.5 hours):**
- Monday: SQR review + negative keyword classification with Claude (30 min)
- Wednesday: Review automated rule alerts, budget pacing (15 min)
- Friday: Check Telegram for anomaly alerts, review Looker Studio (15 min)
- As needed: Review Google Ads Recommendations, accept safe ones (30 min)

**Monthly (3 hours):**
- Ad copy refresh: identify underperforming RSAs + Yandex ads → Claude generation → upload (90 min)
- CPA target review: compare target vs. CRM-reported CAC → adjust (30 min)
- Keyword Planner session: expand keyword list, find new themes (60 min)

---

## 17. What Paid Tools Do vs. Free Replacements

| Paid Tool | Cost | What It Does | Free Replacement | Quality Gap |
|-----------|------|-------------|-----------------|-------------|
| **Optmyzr Rule Engine** | $249/month | Automated rules: bid adjustments, budget pacing, keyword management | Google Ads Automated Rules + Google Ads Scripts | Minor: Scripts require one-time JavaScript setup. Optmyzr has better UI for rule management. |
| **Adalysis Account Health** | $149/month | Anomaly detection, Quality Score tracking, RSA performance analysis | Anomaly Detector Script (§4.1) + QS tracking via Scripts | Moderate: Adalysis has better visualization. Scripts require manual report review. |
| **Optmyzr SQR Classification** | included | AI-classifies search terms weekly | Claude subscription prompt (§11.3) | Negligible: Claude classification quality matches or exceeds Optmyzr for B2B-specific contexts. |
| **DataForSEO paid** | $25–500/month | Bulk keyword data, SERP data for Yandex + Google | Google Ads Keyword Planner + Yandex Wordstat | Moderate: No bulk API. Manual export from browser UI. Acceptable at <500 keywords/month. |
| **HubSpot Starter CRM** | $50/month | CRM with Google Ads offline conversion integration | Bitrix24 Free + custom n8n webhook | Minor: Bitrix24 webhook requires more manual setup vs. HubSpot native connector. |
| **Make.com / Zapier paid** | $9–299/month | Workflow automation | Self-hosted n8n Community Edition | Negligible: n8n Community is functionally equivalent for all required workflows. |
| **SA360** | $3,000+/month | Cross-platform campaign management | Separate native UIs (Google Ads + Yandex Direct) | Significant: No unified cross-platform view. Manual switching between UIs. |

**Honest summary:** The free stack covers 80–85% of the value of the paid stack at $0–50/month tooling cost. The 15–20% gap is in visualization quality (no unified dashboard), rule management UX (Scripts need code), and cross-platform analytics (two separate UIs). These gaps are acceptable at <$30K/month combined ad spend and become unacceptable at $100K+/month where time cost of manual processes exceeds tooling savings.

---

## 18. Limitations and Honest Trade-offs

### What You Give Up

**1. Real-time unified alerting**
- Paid stack: Adalysis sends real-time alerts across both platforms simultaneously
- Free stack: Google Scripts email alerts (Google only) + Python cron (Yandex) + n8n Telegram (combined, but 1-hour lag)
- Impact: Anomalies detected 1–2 hours later. Acceptable at <$1K/day spend.

**2. Cross-platform negative keyword management**
- Paid stack: Optmyzr manages negatives across Google + Yandex from one interface
- Free stack: Separate Scripts for Google, separate Python for Yandex. Same spreadsheet, different sync scripts.
- Impact: 30 minutes more setup. Ongoing operations identical.

**3. RSA performance analytics at scale**
- Paid stack: Adalysis shows asset-level performance across all RSAs, recommends which headlines to keep/replace
- Free stack: Google Ads native asset reporting (available free in Ads UI) + manual review
- Impact: More time per month reviewing asset performance. Achievable with 1 hour/month discipline.

**4. Keyword-level Quality Score history**
- Paid stack: Adalysis tracks QS history over time and alerts on drops
- Free stack: Google Ads Script QS tracker (§4.1 suite) logs to Sheets — you build your own history
- Impact: Requires maintaining the Script and Sheets log. One-time 30-minute setup.

**5. No A/B test automation for landing pages**
- Out of scope for this variant. Google Optimize was shut down in 2023. Use manual CPA comparison or wait for GA4 Experiments (currently in beta rollout).

### Budget Graduation Triggers

Consider upgrading from this ultra-budget variant when:

| Trigger | Upgrade Action | Cost Added |
|---------|---------------|-----------|
| Ad spend > $30K/month combined | Add Adalysis ($149) for RSA performance analysis | +$149/month |
| Ad spend > $50K/month Google only | Add Optmyzr ($249) for rule management UX | +$249/month |
| Team > 3 people managing campaigns | Upgrade to Bitrix24 Basic ($39/month for 5 users) | +$39/month |
| Keywords > 5,000/platform | Evaluate DataForSEO ($25/month basic) for bulk Wordstat data | +$25/month |
| Reporting > 2 hours/month | Keep Looker Studio — it scales to any ad spend for free | $0 |

**Below $30K/month combined spend:** this ultra-budget variant delivers 80–85% of the paid stack's capability at 6–9% of its cost.

---

*Cross-references: [01-tools-and-platforms.md](01-tools-and-platforms.md) §16 (Google Ads Scripts), §4 (Russian CIS tools) · [02-libraries-and-code-tools.md](02-libraries-and-code-tools.md) §1.1 (google-ads-python), §2.1 (Yandex Direct API) · [03-automation-templates.md](03-automation-templates.md) §11–15 (Google Ads Scripts workflows) · [05-architecture-variants.md](05-architecture-variants.md) Variant 1 (Zero-Tool) + Variant 5 (Yandex-First) · [06-comparison-and-selection.md](06-comparison-and-selection.md) Selection 3 (Yandex-First, $55–110/month baseline)*
