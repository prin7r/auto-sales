# Implementation 2 — FirstPromoter + Make.com + Multi-CRM Bridge

**Rank:** 2 of 3 (Score: 8.07)  
**Type:** SaaS affiliate platform with no-code dual-market CRM routing and Russian payout extension  
**Timeline:** 1–2 weeks to full production. No engineering required.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    AFFILIATE / PARTNER                          │
│           Signs up via FirstPromoter portal                     │
└─────────────────┬───────────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                   FIRSTPROMOTER (Core)                          │
│  • Affiliate registration + unique referral links               │
│  • 18-point attribution (cookie + fingerprint + email)          │
│  • Commission calculation (20% first-year recurring)            │
│  • Stripe/Paddle billing event sync                             │
│  • Affiliate portal (white-labeled)                             │
│  • Webhooks → Make.com                                          │
└──────────┬──────────────────────────┬───────────────────────────┘
           │ Webhooks                 │ Native integration
           ▼                          ▼
┌──────────────────┐        ┌──────────────────────┐
│    MAKE.COM       │        │      HUBSPOT          │
│  (Automation hub) │        │  (Global CRM)        │
│                  │        │  • Global affiliate   │
│  Scenario 1:     │        │    contacts           │
│  New affiliate   │        │  • International lead │
│  → dual CRM      │        │    attribution        │
│                  │        │  • Deal pipeline      │
│  Scenario 2:     │        └──────────────────────┘
│  Conversion →    │
│  lead creation   │        ┌──────────────────────┐
│                  │        │      AMOCRM           │
│  Scenario 3:     │        │  (Russian CRM)       │
│  RU payout →     │        │  • Russian affiliate  │
│  YooKassa + TG   │        │    contacts           │
│                  │        │  • RU lead attribution│
└──────────┬───────┘        │  • Deal pipeline      │
           │                └──────────────────────┘
           ├──→ YooKassa (RUB payouts to RU affiliates)
           ├──→ Telegram Bot (RU affiliate notifications)
           └──→ Slack (#affiliates team channel)
```

---

## Stack

| Component | Tool | Plan | Cost/Month |
|-----------|------|------|-----------|
| Affiliate tracking + portal | FirstPromoter | Business | $99 |
| No-code automation | Make.com | Pro | $29 |
| Global CRM | HubSpot | Starter | $50 |
| Russian CRM | amoCRM | Base | $15 |
| Russian payouts | YooKassa | Pay-per-use | 0.3% per payout |
| Affiliate comms (RU) | Telegram Bot | Free | $0 |
| Team notifications | Slack | Free/Pro | $0 |
| **Total fixed** | | | **$193–213/month** |

---

## Directory Structure

```
impl-2/
├── README.md                          # This file
├── .env.example                       # All environment variables
├── make-scenarios/
│   ├── scenario-1-affiliate-routing.json   # New affiliate → dual CRM
│   ├── scenario-2-conversion-lead.json     # Conversion → CRM lead
│   └── scenario-3-ru-payout.json           # RU affiliate payout via YooKassa
├── crm-schemas/
│   ├── hubspot-properties.json        # Custom HubSpot contact/deal properties
│   ├── amocrm-schema.json             # amoCRM custom fields + pipeline setup
│   └── firstpromoter-campaign.json    # FirstPromoter campaign config
├── tracking/
│   └── tracking-snippet.js            # FirstPromoter JS snippet + UTM helpers
├── scripts/
│   ├── setup.sh                       # Interactive setup wizard
│   ├── validate-webhooks.sh           # Verify all webhook endpoints alive
│   ├── seed-test-affiliates.sh        # Create test affiliates (RU + global)
│   └── test-yookassa-payout.sh        # End-to-end YooKassa payout test
└── docs/
    └── runbook.md                     # Operations runbook
```

---

## Setup Guide

### Prerequisites

- FirstPromoter account (Business plan) — https://firstpromoter.com/pricing
- Make.com account (Pro plan) — https://www.make.com/en/pricing
- HubSpot account (Starter) — https://app.hubspot.com
- amoCRM account — https://amocrm.ru
- YooKassa merchant account (requires Russian ИП/ООО) — https://yookassa.ru
- Stripe account connected to FirstPromoter
- Telegram Bot (create via @BotFather)
- Slack workspace

### Phase 1: FirstPromoter Setup (Day 1–2)

1. **Create account** at https://firstpromoter.com
2. **Install tracking snippet** (see `tracking/tracking-snippet.js`) on your website `<head>`
3. **Connect Stripe:** Dashboard → Integrations → Stripe → authorize
4. **Configure campaign:**
   - Commission: 20% recurring (first 12 months)
   - Cookie duration: 90 days
   - Import `crm-schemas/firstpromoter-campaign.json` via API or configure manually
5. **Configure affiliate portal:**
   - Dashboard → Portal → Branding → upload logo, set colors
   - Enable languages: English + Russian
   - Set payout methods: PayPal (global) — YooKassa handled by Make.com (RU)
6. **Configure webhooks:**
   - Dashboard → Webhooks → Add webhook
   - URL: your Make.com Scenario 1 webhook URL (get after importing scenario)
   - Events: `affiliate.created`, `conversion.created`, `payout.approved`

### Phase 2: Make.com Scenarios Import (Day 2–3)

1. Go to Make.com → Scenarios → Import
2. Import each JSON file from `make-scenarios/` in order:
   - `scenario-1-affiliate-routing.json` — copy the webhook URL, set in FirstPromoter
   - `scenario-2-conversion-lead.json`
   - `scenario-3-ru-payout.json`
3. For each scenario, reconnect credentials:
   - HubSpot: OAuth2 (click Connect, authorize)
   - amoCRM: OAuth2 (click Connect, authorize)
   - Telegram: provide bot token
   - Slack: OAuth2 (click Connect, authorize)
   - YooKassa HTTP: set Authorization header (see `.env.example`)
4. Activate all three scenarios (toggle ON)

### Phase 3: CRM Configuration (Day 3–4)

**HubSpot:**
1. Import custom properties from `crm-schemas/hubspot-properties.json`
   via Settings → Properties → Import
2. Create "Partner Referrals" deal pipeline (3 stages: New Referral, Qualified, Closed)
3. Create contact list: "Affiliate Partners"

**amoCRM:**
1. Go to Settings → Custom Fields
2. Add fields from `crm-schemas/amocrm-schema.json` to Contacts and Leads
3. Create pipeline "Партнерские лиды" (3 stages: Новый реферал, Квалифицирован, Закрыт)
4. Create tag: "Партнер"

### Phase 4: YooKassa Configuration (Day 4–5)

1. Register at https://yookassa.ru (requires Russian ИП/ООО)
2. Enable Payout API in dashboard (submit request to YooKassa support)
3. Get `shopId` and `secretKey` from dashboard
4. Set in Make.com Scenario 3 HTTP module Authorization header:
   ```
   Basic base64(shopId:secretKey)
   ```
5. Run test: `scripts/test-yookassa-payout.sh`

### Phase 5: Telegram Bot (Day 5)

1. Create bot via @BotFather: `/newbot`
2. Save the token
3. Create private Telegram channel for affiliates
4. Add bot as admin to the channel
5. Get channel ID (send message, check via `getUpdates` API)
6. Update Make.com Scenario 1 and Scenario 3 with bot token + channel ID

### Phase 6: Go Live (Day 6–7)

1. Run `scripts/validate-webhooks.sh` — verify all endpoints respond
2. Run `scripts/seed-test-affiliates.sh` — create 2 test affiliates
3. Test full flow:
   - Sign up as RU affiliate → check amoCRM contact created + Telegram DM received
   - Sign up as global affiliate → check HubSpot contact created + email received
   - Trigger test conversion → check CRM lead created + Slack notification
   - Trigger test payout (RU) → check YooKassa API call + Telegram notification
4. Invite first 10 pilot affiliates (5 RU, 5 global)

---

## Commission Rules

| Tier | Referrals/Month | Commission | Cookie | Notes |
|------|----------------|------------|--------|-------|
| Standard | 0–5 | 20% recurring | 90 days | First 12 months of customer MRR |
| Silver | 6–15 | 25% recurring | 120 days | Auto-upgraded in FirstPromoter |
| Gold | 16+ | 30% recurring | 180 days | Manual upgrade + dedicated Slack channel |

---

## Attribution Model

FirstPromoter uses 18-point attribution:
1. Referral link click (UTM params stored)
2. First-party cookie (90-day, cross-subdomain)
3. Device fingerprint (IP + user agent hash)
4. Email matching (referral email in signup flow)
5. Coupon code redemption
6. Direct affiliate ID parameter (`?fpr=affiliateId`)

Priority order: coupon code > direct link > email match > cookie > fingerprint

---

## Payout Flow

```
Global affiliates (USD/EUR):
FirstPromoter → "Request Payout" → PayPal transfer
(handled natively by FirstPromoter)

Russian affiliates (RUB):
1. Affiliate clicks "Request Payout" in FirstPromoter portal
2. FirstPromoter fires payout.approved webhook
3. Make.com Scenario 3 triggered
4. Checks: affiliate.country == "RU" OR affiliate.currency == "RUB"
5. YooKassa HTTP request: POST /v3/payouts
6. On success: amoCRM payout event logged + Telegram DM sent
7. On failure: Slack alert to #affiliates-ops for manual intervention
```

---

## Monitoring

- **Make.com:** Scenarios → History — view all executions, errors, payloads
- **FirstPromoter:** Analytics → Dashboard — clicks, conversions, MRR by affiliate
- **HubSpot:** Reports → Referral source attribution dashboard
- **amoCRM:** Analytics → Воронка продаж (Partner pipeline)
- **Slack channel:** `#affiliates` — real-time conversion alerts
- **Telegram channel:** `@company_partners` — affiliate community

---

## Troubleshooting

| Issue | Check | Fix |
|-------|-------|-----|
| Make.com scenario not triggering | Scenarios → History → check last run | Verify webhook URL in FirstPromoter matches scenario URL |
| amoCRM contact not created | Make.com execution log for Scenario 1 | Re-authorize amoCRM connection in Make.com |
| YooKassa payout failing | Scenario 3 HTTP module response body | Check YooKassa dashboard for rejection reason; verify Payout API is enabled |
| Affiliate country field missing | FirstPromoter affiliate profile | Add country field to signup form; Make.com falls back to HubSpot if country empty |
| Duplicate contacts in CRM | Scenario 1 Make.com log | Enable deduplication module (see scenario JSON — dedup filter by email) |

---

## Cost Projections

| Affiliates | Referrals/Month | Payout Volume | Estimated Monthly Cost |
|------------|----------------|--------------|----------------------|
| 10 | 5 | ₽50K | $193 + $15 (0.3% of $5K) |
| 50 | 25 | ₽200K | $213 + $60 (0.3% of $20K) |
| 200 | 100 | ₽800K | $213 + $240 (0.3% of $80K) |

At 200 active affiliates, referral channel typically generates $200K+/month in new MRR, making the $450/month total cost a 0.2% overhead.
