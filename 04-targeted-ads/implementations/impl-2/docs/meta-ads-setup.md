# Meta Ads Setup Guide

## 1. Business Manager Setup

1. business.facebook.com → Create Business Account
2. Add your Ad Account: Business Settings → Ad Accounts → Add
3. Add your Facebook Page (needed for ads)
4. Add your Instagram Account (optional but recommended)

## 2. App Creation (for Marketing API)

1. developers.facebook.com → Create App
2. Type: Business
3. Use case: Manage business assets
4. Business: your business
5. Add products: **Marketing API**, **Conversions API**
6. Copy: App ID → `META_APP_ID`, App Secret → `META_APP_SECRET`

## 3. Access Token

### Option A: Long-lived User Token (Development)

1. developers.facebook.com → Tools → Graph API Explorer
2. Select your App
3. Add permissions:
   - `ads_management`
   - `ads_read`
   - `business_management`
   - `pages_read_engagement`
4. Generate token → Copy
5. Exchange for 60-day long-lived token:
   ```
   https://graph.facebook.com/v21.0/oauth/access_token?
   grant_type=fb_exchange_token&
   client_id={APP_ID}&
   client_secret={APP_SECRET}&
   fb_exchange_token={SHORT_LIVED_TOKEN}
   ```
6. Add to `.env`: `META_ACCESS_TOKEN=your_60_day_token`

**For production:** Use System User token (permanent, no expiry).

### Option B: System User Token (Production)

1. Business Settings → System Users → Add System User
2. Name: "AdsAutomation", Role: Admin
3. Assign assets: add your Ad Account
4. Generate Token → Add all ads permissions
5. This token never expires → ideal for production

## 4. Ad Account ID

1. business.facebook.com → Ad Accounts
2. Copy Account ID (format: 123456789)
3. Prefix with `act_`: `act_123456789`
4. Add to `.env`: `META_AD_ACCOUNT_ID=act_123456789`

## 5. Meta Pixel + Conversions API

### Create Pixel

1. Meta Business Suite → Events Manager → Connect Data Sources → Web
2. Choose: Meta Pixel
3. Name: "B2B Analytics Website Pixel"
4. Install on website (use Google Tag Manager for easier management)
5. Copy Pixel ID → `META_PIXEL_ID`

### Install Pixel via GTM

1. Google Tag Manager → Tags → New
2. Type: Custom HTML
3. Paste Meta Pixel base code with your Pixel ID
4. Trigger: All Pages

### CAPI Token

1. Events Manager → your Pixel → Settings
2. Scroll to "Conversions API"
3. Generate Access Token
4. Copy → `META_CAPI_ACCESS_TOKEN`

### Test CAPI

```bash
# In Events Manager → Test Events tab
python3 -c "
import sys; sys.path.insert(0, 'python')
from meta_ads.capi import test_connection
test_connection()
"
# Then submit a test event from Events Manager → Test Events
```

## 6. Create Campaigns

Follow `config/campaign-structure.yaml`:

### Advantage+ Leads Campaign

1. Meta Ads Manager → Create
2. Objective: Leads
3. Campaign name: "[Advantage+] B2B Analytics Leads"
4. Campaign budget optimization: ON
5. Budget: $50/day

**Ad Set:**
- Audience: Advantage+ audience (recommended — let Meta optimize)
- Geo: United States, United Kingdom, Canada, Australia
- Placements: Advantage+ placements

**Minimum 15 ads required for Advantage+ to work properly.**

Creative formats needed:
- Square (1:1) — 1080x1080
- Portrait (4:5) — 1080x1350
- Horizontal (1.91:1) — 1200x628
- Stories/Reels (9:16) — 1080x1920

### Lead Form

Create a native Facebook Lead Form:
1. In Ad creation → Instant Form → Create New
2. Form type: More volume (simpler) or Higher intent (confirmation screen)
3. Questions: Email (required) + Company + Challenge
4. Privacy policy URL: required
5. Thank you screen: include your website URL

Copy the campaign ID from URL → `META_ADVANTAGE_CAMPAIGN_ID`

## 7. Custom Audiences

After pixel has collected 1,000+ visits:
1. Events Manager → Audiences → Create
2. Type: Custom Audience → Website traffic
3. All website visitors — Last 30 days
4. All website visitors — Last 7 days (for retargeting)

Weekly HubSpot sync creates: "HubSpot Leads — B2B Analytics" (via our automation)

## 8. CAPI Deduplication

Meta CAPI and browser pixel can double-count. Prevent with event_id:

Both the browser pixel AND CAPI server call must use the same `event_id` for the same event. Our Python `capi.py` generates: `lead_{email}_{timestamp}`.

Pass the same ID in the browser pixel:
```javascript
fbq('track', 'Lead', {}, {eventID: 'lead_' + user_email + '_' + Date.now()});
```

This requires your form JS to know the user's email at submission time.

## 9. Performance Benchmarks

| Metric | Week 1–4 | Week 5–8 | Week 9+ |
|--------|----------|----------|---------|
| CPM | $15–30 | $12–25 | $10–20 |
| CTR | >0.5% | >0.8% | >1.0% |
| CPA (Lead) | $50–150 | $30–100 | $20–80 |
| ROAS | >1.5x | >2.0x | >2.5x |

**Meta takes 7–14 days learning period per campaign.** Don't edit budgets or targeting during learning.
