# Google Ads Setup Guide

## 1. Developer Token

1. Sign in to your Google Ads Manager Account (MCC)
2. Tools → API Center → Developer Token
3. Apply for token (basic access = test only, standard = production)
4. For standard access, submit a form explaining use case
5. Add to `.env`: `GOOGLE_ADS_DEVELOPER_TOKEN=your_token`

**Note:** Basic access is sufficient for testing. Standard access required for production (review takes 1–5 business days).

## 2. OAuth2 Credentials

1. console.cloud.google.com → Create Project (or use existing)
2. APIs & Services → Enable: **Google Ads API**
3. OAuth consent screen → External → Fill required fields
4. Credentials → Create OAuth 2.0 Client ID
   - Application type: Desktop app
   - Name: "Google Ads Python Client"
5. Download JSON → extract `client_id` and `client_secret`

### Get Refresh Token

```bash
# Install google-ads-python
pip install google-ads==30.0.0

# Use OAuth2 flow to get refresh token
python3 -c "
from google_ads.oauth2 import get_google_ads_refresh_token
get_google_ads_refresh_token('YOUR_CLIENT_ID', 'YOUR_CLIENT_SECRET')
"
# Follow browser auth flow — copy refresh token from output
```

## 3. Create Campaigns

Follow `config/campaign-structure.yaml`. Campaigns to create:

### Performance Max Campaign
1. Google Ads → Campaigns → New Campaign
2. Goal: Leads
3. Campaign type: Performance Max
4. Budget: $50/day (start conservative)
5. Bidding: Maximize conversions (first 4 weeks)
6. Upload 3+ images in required formats
7. Write 3+ headlines and 2 descriptions
8. Set audience signal (Marketing Analytics interests)
9. Copy campaign ID from URL → add to `.env`

### Search Campaign
1. Campaign type: Search
2. Goal: Leads
3. Budget: $30/day
4. Keywords: see `config/campaign-structure.yaml`
5. Match type: Broad initially (add negatives weekly)
6. Copy campaign ID → add to `.env`

## 4. Enhanced Conversions Setup

1. Google Ads → Tools → Conversions → New Conversion
2. Type: Website
3. Name: "Lead Form Submission"
4. Value: $50 (adjust based on LTV)
5. Count: One (per form submission)
6. Attribution model: Data-driven → Last click (until 400+ conversions)
7. Enable Enhanced Conversions: Yes

Copy the Conversion Action ID → add to `.env`:
`GOOGLE_ADS_CONVERSION_ACTION_ID=your_id`

## 5. Customer Match Permissions

Customer Match requires:
- Account in good standing
- $50,000+ lifetime spend OR
- Account 90+ days old

If not eligible:
- Continue without Customer Match initially
- Enable after account has enough history

## 6. Smart Bidding Migration

| Phase | Weeks | Bidding | When to Switch |
|-------|-------|---------|----------------|
| Learning | 1–4 | Maximize Conversions | Start here |
| Target CPA | 5+ | Target CPA ($150) | After 30 conversions |
| Target ROAS | 10+ | Target ROAS (4.0x) | After 50+ conversions |

**Important:** Don't change budgets or bids during learning phase (1–2 weeks after switching strategy).

## 7. Negative Keywords to Add Immediately

```
free, tutorial, how to, course, certification, job, salary,
entry level, DIY, cheap, affordable, discount, trial (if not offered)
```

## 8. Linking to GA4

1. Google Ads → Tools → Linked Accounts → Google Analytics
2. Click "Link" next to your GA4 property
3. Enable "Google Signals" and conversion import

This enables GA4 data-driven attribution to feed back into Google Smart Bidding.
