# Libraries, SDKs & Code Tools for Automated Referral/Affiliate Programs

**Date:** April 2026  
**Context:** B2B marketing analytics company. TypeScript/Python preferred.  
**Goal:** Code-level tools to build and automate referral tracking, payouts, partner management.

---

## Summary Ranking Table

| # | Tool | Category | Language | Stars | B2B Score | Integration Ease |
|---|------|----------|----------|-------|-----------|-----------------|
| 1 | Dub.co SDK | Link attribution + affiliate | TypeScript | 20k+ (platform) | ★★★★★ | ★★★★★ |
| 2 | Refferq | Open-source affiliate system | TypeScript | active | ★★★★★ | ★★★★☆ |
| 3 | better-auth-affiliates | Affiliate plugin | TypeScript | new | ★★★★★ | ★★★★★ |
| 4 | RefRef | Open-source referral platform | TypeScript | 162 | ★★★★☆ | ★★★★☆ |
| 5 | @hubspot/api-client | CRM API | TypeScript | 800+ | ★★★★★ | ★★★★★ |
| 6 | stripe-node (Connect) | Payout infrastructure | TypeScript | 9k+ | ★★★★★ | ★★★★★ |
| 7 | Tremendous Node SDK | Payout/rewards | TypeScript | 50+ | ★★★★★ | ★★★★★ |
| 8 | Resend SDK | Email notifications | TypeScript | 886 | ★★★★★ | ★★★★★ |
| 9 | react-email | Email templates | TypeScript | 18k+ | ★★★★★ | ★★★★★ |
| 10 | Recharts | Analytics dashboards | TypeScript | 27k | ★★★★☆ | ★★★★★ |
| 11 | Chart.js | Analytics dashboards | TypeScript | 67k | ★★★★☆ | ★★★★★ |
| 12 | utm-manager | UTM tracking | TypeScript | small | ★★★★★ | ★★★★★ |
| 13 | analytics (DavidWells) | Tracking abstraction | TypeScript | 2.6k | ★★★★☆ | ★★★★☆ |
| 14 | node-qrcode | QR code generation | TypeScript | 7.7k | ★★★☆☆ | ★★★★★ |
| 15 | voucher-code-generator | Promo/coupon codes | TypeScript | 200+ | ★★★★☆ | ★★★★★ |
| 16 | @paypal/payouts-sdk | PayPal payouts | TypeScript | legacy | ★★★☆☆ | ★★★☆☆ |
| 17 | Wise Platform API | Global payouts | REST/any | N/A | ★★★★☆ | ★★★☆☆ |
| 18 | GA4 Measurement Protocol TS | Conversion tracking | TypeScript | small | ★★★★☆ | ★★★★☆ |
| 19 | yametrikapy | Yandex Metrica | Python | small | ★★★☆☆ (RU) | ★★★☆☆ |
| 20 | yoomoney-sdk | YooMoney payments | TypeScript | small | ★★★★☆ (RU) | ★★★★☆ |
| 21 | yookassa-sdk-python | YooKassa payments | Python | 104 | ★★★★☆ (RU) | ★★★★☆ |
| 22 | @jfkz/tinkoff-payment-sdk | Tinkoff payments | TypeScript | small | ★★★★☆ (RU) | ★★★★☆ |
| 23 | @bitrix24/b24jssdk | Bitrix24 CRM | TypeScript | small | ★★★★☆ (RU) | ★★★★☆ |
| 24 | Tapfiliate JS / npm | Affiliate tracking | TypeScript | small | ★★★★☆ | ★★★★☆ |
| 25 | Raider | Self-hosted affiliate dashboard | Rust+JS | 117 | ★★★☆☆ | ★★☆☆☆ |
| 26 | PostHog JS SDK | Product analytics | TypeScript | 25k+ | ★★★★☆ | ★★★★★ |
| 27 | firstpromoter-node-api | FirstPromoter API | TypeScript | small | ★★★☆☆ | ★★★☆☆ |
| 28 | nodemailer | Email transport | TypeScript | 16k+ | ★★★★☆ | ★★★★★ |

---

## CATEGORY 1: Open Source Referral & Affiliate Systems

### 1. Refferq
- **GitHub:** https://github.com/Refferq/Refferq
- **Website:** https://www.refferq.com/
- **Language:** TypeScript (Next.js 15, PostgreSQL)
- **Stars:** Active project, v1.0.0 released 2025
- **Last Update:** 2025
- **License:** MIT
- **Features:**
  - 38+ fully documented API endpoints with JWT authentication
  - Real-time click and conversion monitoring via lightweight JS tracking snippet
  - Webhook subscriptions supporting 12 event types with HMAC-SHA256 security, automatic retries, delivery tracking
  - Comprehensive dashboard with real-time analytics
  - Payout processing with bank CSV export and Stripe Connect integration
  - Flexible commission rules, batch operations for bulk status changes
  - Personal dashboard for affiliates to track earnings
  - Deployment via Docker, Vercel, or any VPS
- **B2B Suitability:** Excellent — built specifically for SaaS
- **API Quality:** ★★★★★ — 38+ REST endpoints, JWT, webhooks
- **Integration Ease:** ★★★★☆ — Self-hosted, requires setup
- **Code Example:**
```typescript
// Track a conversion via Refferq API
const response = await fetch('https://your-refferq.com/api/conversions', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${JWT_TOKEN}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    affiliate_id: 'aff_123',
    amount: 9900, // in cents
    external_id: 'order_xyz',
    customer_email: 'customer@example.com'
  })
});
```

---

### 2. RefRef (amicalhq/refref)
- **GitHub:** https://github.com/refrefhq/refref
- **Website:** https://refref.ai/
- **Language:** TypeScript (Next.js, React)
- **Stars:** 162+
- **Last Update:** November 2025
- **License:** Open source
- **Features:**
  - Referral attribution via lightweight JS snippet
  - Customizable rewards (cash, credits, discounts)
  - Referrer portal for participants to track rewards
  - Partner portal for affiliate management
  - Personalized landing pages per referrer
  - Automated reminders ("nudges")
  - Fraud monitoring
  - Stripe integration for automatic reward disbursement
  - Docker Compose deployment
- **B2B Suitability:** High — originally built for B2B SaaS, now also supports B2C, e-commerce, fintech, edtech
- **API Quality:** ★★★★☆ — REST API + webhooks
- **Integration Ease:** ★★★★☆ — Self-hosted, one-click Docker
- **Code Example:**
```html
<!-- JS snippet for referral attribution -->
<script>
  (function(r,e,f,l,y){
    r.refref=r.refref||{};
    // ... RefRef tracking snippet
    refref.track('page_view');
    refref.identify({ email: user.email });
    refref.conversion({ amount: 99, plan: 'pro' });
  })(window,...);
</script>
```

---

### 3. Weferral
- **GitHub:** https://github.com/WeferralHq/weferral
- **Language:** TypeScript (React, Node.js, PostgreSQL)
- **Stars:** Small community, stable product
- **Last Update:** ~2021 (stable, no breaking changes)
- **License:** MIT
- **Features:**
  - Full REST API for integration with existing websites
  - Webhook support to automate workflows
  - Recurring or one-time commissions
  - Branding customization and affiliate dashboards
  - Real-time data visualization for clicks and conversions
  - Self-hosted deployment
- **B2B Suitability:** Medium — general purpose
- **API Quality:** ★★★☆☆ — REST API + webhooks
- **Integration Ease:** ★★★☆☆ — Older codebase

---

### 4. Raider
- **GitHub:** https://github.com/valeriansaliou/raider
- **Language:** Rust (backend), JavaScript (frontend)
- **Stars:** 117
- **Last Update:** 2024
- **License:** MPL-2.0
- **Features:**
  - Self-hosted affiliates dashboard
  - Affiliates can sign up, generate tracking codes, request payouts
  - Admin can review balances and approve payouts
  - Minimalist, production-ready
  - No external dependencies, single binary
- **B2B Suitability:** Medium — simple but solid
- **API Quality:** ★★★☆☆ — REST API
- **Integration Ease:** ★★☆☆☆ — Rust binary, requires server setup
- **Code Example:**
```cfg
# config.cfg - Raider configuration
[server]
log_level = "warn"
inet = "0.0.0.0:8080"

[store]
path = "./store"

[commission]
currency = "usd"
payout_minimum = 5000  # in cents
```

---

### 5. Reflio (Reflio-com)
- **GitHub:** https://github.com/Reflio-com/reflio
- **Language:** TypeScript (Next.js)
- **Stars:** ~400+
- **Last Update:** 2023 (archived/stable)
- **License:** AGPL-3.0
- **Features:**
  - Affiliate and referral program in one system
  - Stripe integration for automatic commissions
  - Privacy-first (European infrastructure)
  - Self-hosted option
  - GDPR compliant
- **B2B Suitability:** Medium — SaaS focused
- **API Quality:** ★★★☆☆
- **Integration Ease:** ★★★☆☆

---

## CATEGORY 2: Referral/Affiliate SaaS APIs (Managed Services)

### 6. GrowSurf REST API + JS SDK
- **Docs:** https://docs.growsurf.com
- **GitHub Examples:** https://github.com/demelvin/growsurf-js-sdk-examples
- **Language:** JavaScript/TypeScript (SDK)
- **License:** Commercial (API access)
- **Features:**
  - REST API: add participants, trigger referrals, get program/participant data
  - JavaScript SDK: browser-side participant management
  - Webhooks for automated reward triggering
  - Zapier/Make integrations
  - 4 reward types: bilateral, unilateral, milestone, leaderboard
  - MCP server for AI tool integration
- **B2B Suitability:** ★★★★★
- **API Quality:** ★★★★★ — well-documented REST + JS SDK
- **Integration Ease:** ★★★★★ — embed in minutes
- **Code Example:**
```typescript
// GrowSurf REST API - Add participant
const response = await fetch('https://api.growsurf.com/v2/campaign/{campaignId}/participant', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${GROWSURF_API_KEY}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    email: 'user@example.com',
    firstName: 'John',
    lastName: 'Doe',
    referredBy: req.query.grsf  // referral code from URL
  })
});

// GrowSurf JS SDK (browser)
window.growsurf.addParticipant({ email: user.email });
window.growsurf.triggerReferral(); // mark conversion
```

---

### 7. Rewardful REST API
- **Docs:** https://developers.rewardful.com
- **Language:** REST (any client)
- **License:** Commercial (API)
- **Features:**
  - REST API with Basic Auth (like Stripe style)
  - Resources: Campaigns, Affiliates, Affiliate Links, Coupons, Referrals, Commissions, Payouts, Webhooks
  - 45 requests per 30-second rate limit
  - Stripe-verified partner
  - JavaScript API for browser-side tracking
- **B2B Suitability:** ★★★★☆ — SaaS focused, Stripe-centric
- **API Quality:** ★★★★★ — clean REST, predictable URLs
- **Integration Ease:** ★★★★★
- **Code Example:**
```typescript
// Rewardful - Track conversion server-side
import Stripe from 'stripe';

// 1. Browser: capture referral
// <script src="https://r.wdfl.co/rw.js" data-rewardful="YOUR_API_KEY"></script>
// window.rewardful('ready', () => { /* Rewardful.referral available */ });

// 2. Server: attach referral to Stripe customer
const customer = await stripe.customers.create({
  email: user.email,
  metadata: { referral: req.body.rewardful_referral }
});

// 3. REST API - Get affiliates
const affiliates = await fetch('https://api.getrewardful.com/v1/affiliates', {
  headers: {
    'Authorization': 'Basic ' + Buffer.from(`${API_SECRET}:`).toString('base64')
  }
});
```

---

### 8. FirstPromoter Node.js SDK (with TypeScript bindings)
- **GitHub:** https://github.com/elby22/firstpromoter-node-api
- **npm:** `firstpromoter-node-api`
- **Docs:** https://docs.firstpromoter.com
- **Language:** TypeScript (Node.js wrapper)
- **Stars:** Small community project
- **License:** MIT
- **Features:**
  - Full TypeScript bindings for FirstPromoter API
  - Track signups, conversions, cancellations
  - Manage promoters (affiliates)
  - Handle commission calculations
  - Auto-adjusts for upgrades/downgrades/refunds
- **B2B Suitability:** ★★★★☆
- **API Quality:** ★★★★☆
- **Integration Ease:** ★★★★☆
- **Code Example:**
```typescript
import FirstPromoter from 'firstpromoter-node-api';

const fp = new FirstPromoter({ apiKey: process.env.FP_API_KEY! });

// Track a new signup
await fp.track({
  event: 'signup',
  email: 'newuser@example.com',
  uid: 'user_123',
  referral_code: req.cookies['_fprom_ref']
});

// Track conversion (payment)
await fp.track({
  event: 'conversion',
  uid: 'user_123',
  revenue: 9900, // cents
  currency: 'USD',
  plan: 'pro_monthly'
});
```

---

### 9. Tapfiliate JS SDK + REST API
- **GitHub (JS):** https://github.com/Tapfiliate/tapfiliate-js
- **GitHub (node):** https://github.com/Gabcot/tapfiliate
- **npm:** `@tapfiliate/tapfiliate-js`, `tapfiliate`
- **Docs:** https://tapfiliate.com/docs/rest/
- **Language:** TypeScript/JavaScript
- **License:** Commercial (API)
- **Features:**
  - npm module wrapper for REST API
  - Browser-side tracking library
  - Recurring/lifetime commission attribution
  - Customer tracking (first-touch attribution)
  - Multi-currency commissions
  - Click-ID based tracking (more accurate than cookie)
- **B2B Suitability:** ★★★★☆
- **API Quality:** ★★★★☆
- **Integration Ease:** ★★★★☆
- **Code Example:**
```typescript
import Tapfiliate from 'tapfiliate';

const tap = Tapfiliate(process.env.TAPFILIATE_API_KEY!);

// Register new customer after signup
const customer = await tap.customers.create({
  customer_id: 'cust_123',
  click_id: req.cookies['tap_cid'] // captured from URL ?tap_a=...
});

// Track conversion (payment)
await tap.conversions.create({
  external_id: 'order_456',
  amount: '99.00',
  customer_id: 'cust_123',
  commission_type: 'default'
});
```

---

### 10. PartnerStack API + PartnerStackJS
- **Docs:** https://docs.partnerstack.com
- **Language:** REST API + JavaScript embed
- **License:** Commercial
- **Features:**
  - REST API for vendor and partner management
  - PartnerStackJS for frontend signup event tracking
  - Bearer token authentication
  - Resource-oriented URLs (Stripe-like)
  - B2B partner program management
  - Referral iFrame for partner portals
- **B2B Suitability:** ★★★★★ — built specifically for B2B SaaS partnerships
- **API Quality:** ★★★★★
- **Integration Ease:** ★★★★☆
- **Code Example:**
```typescript
// PartnerStack REST API - Create customer
const response = await fetch('https://api.partnerstack.com/api/v2/customers', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${PARTNERSTACK_KEY}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    customer_key: 'cust_abc',
    email: 'customer@example.com',
    partner_key: req.cookies['growsumo_pky'] // from PartnerStackJS
  })
});

// PartnerStackJS (browser embed)
// <script src="https://js.partnerstack.com/v1/"></script>
// growsumo.data.name = user.name;
// growsumo.data.email = user.email;
// growsumo.createSignup();
```

---

## CATEGORY 3: Payout & Payment APIs

### 11. Stripe Connect (stripe-node)
- **GitHub:** https://github.com/stripe/stripe-node
- **npm:** `stripe`
- **Docs:** https://docs.stripe.com/connect
- **Language:** TypeScript (official SDK)
- **Stars:** 9k+
- **Last Update:** Weekly releases
- **License:** MIT
- **Features:**
  - Transfer funds to connected affiliate accounts
  - Instant/scheduled payouts to bank accounts
  - Multi-currency support (135+ currencies)
  - Webhook events for payout status
  - Embedded payout components
  - Platform fee collection
- **B2B Suitability:** ★★★★★ — industry standard
- **API Quality:** ★★★★★
- **Integration Ease:** ★★★★★
- **Code Example:**
```typescript
import Stripe from 'stripe';

const stripe = new Stripe(process.env.STRIPE_SECRET_KEY!);

// Transfer commission to affiliate's connected account
const transfer = await stripe.transfers.create({
  amount: 2500,           // $25.00 in cents
  currency: 'usd',
  destination: 'acct_1234567890', // affiliate's Stripe account
  transfer_group: `referral_${referralId}`,
  metadata: {
    referral_id: referralId,
    affiliate_id: affiliateId,
    commission_period: '2026-04'
  }
});

// Trigger payout from connected account balance
const payout = await stripe.payouts.create(
  { amount: transfer.amount, currency: 'usd' },
  { stripeAccount: 'acct_1234567890' }
);
```

---

### 12. Tremendous Node SDK
- **GitHub:** https://github.com/tremendous-rewards/tremendous-node
- **npm:** `tremendous`
- **Docs:** https://developers.tremendous.com
- **Language:** TypeScript (v3 full rewrite)
- **Stars:** 50+
- **Last Update:** February 2026
- **License:** MIT
- **Features:**
  - 2000+ payout methods (gift cards, bank transfers, PayPal/Venmo, charity)
  - Sandbox environment for testing
  - TypeScript-first API (Promises, Axios)
  - Global payouts (US and international)
  - Automated referral and affiliate reward distribution
- **B2B Suitability:** ★★★★★ — excellent for non-cash rewards
- **API Quality:** ★★★★★ — TypeScript, fully typed
- **Integration Ease:** ★★★★★
- **Code Example:**
```typescript
import Tremendous from 'tremendous';

const client = new Tremendous({
  apiKey: process.env.TREMENDOUS_API_KEY!,
  environment: 'sandbox' // or 'production'
});

// Send reward to affiliate
const order = await client.orders.create({
  payment: { funding_source_id: 'BALANCE' },
  rewards: [{
    value: { denomination: 25, currency_code: 'USD' },
    recipient: {
      name: 'Jane Affiliate',
      email: 'jane@example.com'
    },
    products: ['PAYPAL', 'VENMO', 'AMAZON_GIFTCARD'], // let them choose
    campaign_id: 'affiliate_q2_2026'
  }]
});
```

---

### 13. PayPal Payouts SDK (Node.js)
- **npm:** `@paypal/payouts-sdk`
- **Docs:** https://developer.paypal.com
- **Language:** JavaScript (limited TypeScript)
- **Stars:** Legacy, last update ~2021
- **License:** Apache-2.0
- **Features:**
  - Batch payouts to multiple PayPal accounts in single API call
  - Direct send to email address or PayPal ID
  - Webhook notifications for payout status
- **B2B Suitability:** ★★★☆☆ — works but SDK is outdated
- **API Quality:** ★★★☆☆ — SDK deprecated, use REST directly
- **Integration Ease:** ★★★☆☆
- **Code Example:**
```typescript
// Modern approach: PayPal REST API directly (SDK is legacy)
const response = await fetch('https://api-m.paypal.com/v1/payments/payouts', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${accessToken}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    sender_batch_header: {
      sender_batch_id: `affiliate_payout_${Date.now()}`,
      email_subject: 'Your affiliate commission payout',
      email_message: 'Thank you for being our partner!'
    },
    items: [{
      recipient_type: 'EMAIL',
      amount: { value: '25.00', currency: 'USD' },
      receiver: 'affiliate@example.com',
      note: 'Commission for Q1 2026',
      sender_item_id: `comm_${affiliateId}`
    }]
  })
});
```

---

### 14. Wise Platform API
- **Docs:** https://docs.wise.com/api-reference
- **Language:** REST (TypeScript/Python via HTTP clients)
- **License:** Commercial
- **Features:**
  - International payouts to 80+ countries
  - Batch transfers (up to 1,000 in one CSV or API call)
  - Multi-currency accounts
  - Real exchange rates, low fees
  - Webhooks for transfer status
  - Suitable for global affiliate networks
- **B2B Suitability:** ★★★★☆ — excellent for international payouts
- **API Quality:** ★★★★☆ — good REST API, no official SDK
- **Integration Ease:** ★★★☆☆ — no SDK, requires HTTP client
- **Code Example:**
```typescript
// Wise API - Create transfer
const quoteResponse = await fetch('https://api.wise.com/v3/profiles/{profileId}/quotes', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${WISE_API_KEY}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    sourceCurrency: 'USD',
    targetCurrency: 'EUR',
    sourceAmount: 250.00,
    targetAccount: recipientAccountId
  })
});

const quote = await quoteResponse.json();

// Create transfer from quote
const transfer = await fetch('https://api.wise.com/v1/transfers', {
  method: 'POST',
  headers: { 'Authorization': `Bearer ${WISE_API_KEY}` },
  body: JSON.stringify({
    targetAccount: recipientAccountId,
    quoteUuid: quote.id,
    customerTransactionId: `aff_${affiliateId}_${Date.now()}`,
    details: { reference: 'Affiliate commission Q1 2026' }
  })
});
```

---

## CATEGORY 4: Link Generation & Tracking

### 15. Dub.co TypeScript SDK
- **GitHub (platform):** https://github.com/dubinc/dub
- **GitHub (SDK):** https://github.com/dubinc/dub-ts
- **npm:** `dub`
- **Docs:** https://dub.co/sdks/typescript
- **Language:** TypeScript
- **Stars:** 20k+ (platform), 17 (SDK)
- **Last Update:** Weekly (active in 2026)
- **License:** AGPLv3 (platform), commercial for EE features
- **Features:**
  - Short link creation with analytics
  - Affiliate/referral program tracking built-in
  - Conversion tracking (clicks → signups → revenue)
  - Real-time analytics (UTM, device, geo, referrer)
  - Link expiry, cloaking, custom domains
  - React Native SDK available
  - Processes 100M+ clicks monthly
- **B2B Suitability:** ★★★★★ — used by Framer, Perplexity, Twilio, Buffer
- **API Quality:** ★★★★★
- **Integration Ease:** ★★★★★
- **Code Example:**
```typescript
import { Dub } from 'dub';

const dub = new Dub({ token: process.env.DUB_API_KEY! });

// Create affiliate tracking link
const link = await dub.links.create({
  url: 'https://myapp.com/signup',
  domain: 'refer.myapp.com',
  key: `ref_${affiliateId}`,
  externalId: affiliateId,
  tagIds: ['affiliate', 'q2-2026'],
  utm: {
    source: 'affiliate',
    medium: 'referral',
    campaign: `aff_${affiliateId}`
  }
});

// Track conversion
await dub.conversions.create({
  clickId: req.query.dub_id as string,
  eventName: 'signup',
  customer: {
    externalId: newUser.id,
    email: newUser.email,
    name: newUser.name
  },
  amount: 9900 // subscription value in cents
});
```

---

### 16. utm-manager
- **GitHub:** https://github.com/gokhanarkan/utm-manager
- **npm:** `utm-manager`
- **Language:** TypeScript
- **Stars:** Small
- **Last Update:** December 2025
- **License:** MIT
- **Features:**
  - ~2KB, zero dependencies
  - Framework-agnostic (vanilla JS, React, Next.js)
  - First-touch and last-touch attribution strategies
  - localStorage persistence of UTM data
  - Callback-based custom attribution logic
  - Extract/store UTM on landing → read at conversion
- **B2B Suitability:** ★★★★★ — essential for attribution
- **API Quality:** ★★★★★ — simple, clean API
- **Integration Ease:** ★★★★★
- **Code Example:**
```typescript
import { UTMManager } from 'utm-manager';

const utm = new UTMManager({
  attribution: 'first-touch', // or 'last-touch'
  storage: 'localStorage',
  keys: ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'ref']
});

// On page load - capture UTMs
utm.capture(window.location.href);

// On form submit / signup - retrieve stored UTMs
const attribution = utm.retrieve();
// { utm_source: 'newsletter', utm_campaign: 'q2_launch', ref: 'john123' }

// Send to backend with user data
await fetch('/api/signup', {
  body: JSON.stringify({ ...userFormData, attribution })
});
```

---

### 17. analytics (DavidWells)
- **GitHub:** https://github.com/DavidWells/analytics
- **npm:** `analytics`
- **Language:** TypeScript/JavaScript
- **Stars:** 2.6k
- **Last Update:** 2024
- **License:** MIT
- **Features:**
  - Lightweight analytics abstraction layer
  - Plugin system for any analytics provider (GA4, Segment, Amplitude, etc.)
  - Page views, custom events, user identification
  - UTM tracking built-in
  - Works in browser and Node.js
  - Supports 50+ analytics integrations
- **B2B Suitability:** ★★★★☆
- **API Quality:** ★★★★☆ — excellent plugin architecture
- **Integration Ease:** ★★★★☆
- **Code Example:**
```typescript
import Analytics from 'analytics';
import googleAnalytics from '@analytics/google-analytics';

const analytics = Analytics({
  app: 'myapp',
  plugins: [
    googleAnalytics({ measurementIds: ['G-XXXXX'] })
  ]
});

// Track referral conversion
analytics.track('referral_conversion', {
  referral_code: 'john123',
  plan: 'pro',
  revenue: 99,
  affiliate_id: 'aff_456'
});

// Identify user with referral context
analytics.identify(userId, {
  email: user.email,
  referred_by: 'john123',
  acquisition_channel: 'referral'
});
```

---

## CATEGORY 5: Conversion Tracking APIs

### 18. GA4 Measurement Protocol (TypeScript)
- **GitHub:** https://github.com/adswerve/GA4-Measurement-Protocol-Typescript
- **npm:** `ga-measurement-protocol` or `ga4-mp`
- **Language:** TypeScript
- **Stars:** Small
- **Last Update:** 2024
- **License:** MIT
- **Features:**
  - Server-side event tracking to GA4
  - Works in Node.js, browser, React Native
  - Batch events
  - Track referral conversions server-side (more reliable than browser)
  - TypeScript typed events
- **B2B Suitability:** ★★★★☆
- **API Quality:** ★★★★☆ — maps to GA4 Measurement Protocol
- **Integration Ease:** ★★★★☆
- **Code Example:**
```typescript
import { sendGA4Event } from 'ga4-mp';

// Server-side conversion tracking (on successful referral signup)
await sendGA4Event({
  measurementId: 'G-XXXXXXXX',
  apiSecret: process.env.GA4_API_SECRET!,
  clientId: user.gaClientId, // from _ga cookie
  events: [{
    name: 'referral_conversion',
    params: {
      currency: 'USD',
      value: 99.00,
      transaction_id: `ref_${Date.now()}`,
      referral_code: referralCode,
      affiliate_id: affiliateId
    }
  }]
});
```

---

### 19. Yandex Metrica Python Library (yametrikapy)
- **GitHub:** https://github.com/pikhovkin/yametrikapy
- **Language:** Python
- **Stars:** Small
- **Last Update:** 2023
- **License:** MIT
- **Features:**
  - Python wrapper for Yandex Metrika API
  - Get goals, conversions, traffic data
  - Access counter configuration programmatically
  - Useful for Russian market analytics
- **B2B Suitability:** ★★★☆☆ (Russia-focused)
- **API Quality:** ★★★☆☆ — covers Metrika API
- **Integration Ease:** ★★★☆☆
- **Code Example:**
```python
from yametrikapy import Metrika

api = Metrika(token='YOUR_OAUTH_TOKEN')

# Get conversion goals for a counter
goals = api.get_counter_goals(counter_id=12345678)

# Get stats for referral traffic
stats = api.get_stat_data(
    ids=12345678,
    metrics='ym:s:goal12345678reaches',
    dimensions='ym:s:referer',
    date1='2026-01-01',
    date2='2026-04-16'
)
```

---

### 20. PostHog JS SDK
- **GitHub:** https://github.com/PostHog/posthog
- **npm:** `posthog-js`, `posthog-node`
- **Docs:** https://posthog.com/docs
- **Language:** TypeScript
- **Stars:** 25k+
- **Last Update:** Weekly (very active)
- **License:** MIT (self-hosted open source)
- **Features:**
  - Full product analytics + feature flags + session replay
  - Self-hostable (Docker, Kubernetes)
  - Conversion funnels, retention analysis
  - Feature flags for A/B testing referral programs
  - Identify users, track events (referral_signup, referral_conversion)
  - TypeScript types via @posthog/types
- **B2B Suitability:** ★★★★★
- **API Quality:** ★★★★★
- **Integration Ease:** ★★★★★
- **Code Example:**
```typescript
import { PostHog } from 'posthog-node';

const posthog = new PostHog(process.env.POSTHOG_API_KEY!, {
  host: 'https://app.posthog.com' // or your self-hosted URL
});

// Track referral signup
posthog.capture({
  distinctId: newUser.id,
  event: 'referral_signup',
  properties: {
    referral_code: referralCode,
    referrer_id: referrerId,
    plan: 'pro',
    revenue: 9900
  }
});

// Identify user with referral context
posthog.identify({
  distinctId: newUser.id,
  properties: {
    email: newUser.email,
    referred_by: referrerId,
    acquisition_source: 'referral'
  }
});

await posthog.shutdown();
```

---

## CATEGORY 6: Email Notifications for Referrals

### 21. Resend Node SDK
- **GitHub:** https://github.com/resend/resend-node
- **npm:** `resend`
- **Docs:** https://resend.com/docs
- **Language:** TypeScript
- **Stars:** 886
- **Last Update:** Active (weekly)
- **License:** MIT
- **Features:**
  - Developer-first email API
  - 4.2M+ weekly npm downloads
  - Native TypeScript (not ported)
  - React Email integration
  - Batch sending
  - Free tier: 3,000 emails/month
  - Webhooks for delivery status
- **B2B Suitability:** ★★★★★
- **API Quality:** ★★★★★
- **Integration Ease:** ★★★★★
- **Code Example:**
```typescript
import { Resend } from 'resend';
import { ReferralRewardEmail } from './emails/referral-reward';

const resend = new Resend(process.env.RESEND_API_KEY!);

// Send referral reward notification
const { data, error } = await resend.emails.send({
  from: 'rewards@myapp.com',
  to: [affiliate.email],
  subject: `You earned $25 in referral commission!`,
  react: ReferralRewardEmail({
    affiliateName: affiliate.name,
    amount: 25,
    referredUser: 'John Smith',
    totalEarned: affiliate.totalEarned,
    dashboardUrl: `https://app.myapp.com/affiliate/dashboard`
  })
});
```

---

### 22. react-email
- **GitHub:** https://github.com/resend/react-email
- **npm:** `@react-email/components`
- **Docs:** https://react.email
- **Language:** TypeScript (React)
- **Stars:** 18k+
- **Last Update:** Weekly (very active)
- **License:** MIT
- **Features:**
  - Build emails with React components and TypeScript
  - Pre-built components (Button, Text, Image, Hr, Section, etc.)
  - Test across Gmail, Apple Mail, Outlook, Yahoo
  - Dark mode support
  - Preview server for development
  - Works with Resend, Nodemailer, SendGrid
- **B2B Suitability:** ★★★★★
- **API Quality:** ★★★★★
- **Integration Ease:** ★★★★★
- **Code Example:**
```typescript
// emails/referral-reward.tsx
import { Button, Html, Text, Section, Container } from '@react-email/components';

interface ReferralRewardEmailProps {
  affiliateName: string;
  amount: number;
  referredUser: string;
}

export const ReferralRewardEmail = ({ affiliateName, amount, referredUser }: ReferralRewardEmailProps) => (
  <Html>
    <Container>
      <Section>
        <Text>Hi {affiliateName},</Text>
        <Text>
          Great news! {referredUser} just signed up using your referral link.
          You've earned <strong>${amount}</strong> in commission!
        </Text>
        <Button href="https://app.myapp.com/affiliate">
          View Your Dashboard
        </Button>
      </Section>
    </Container>
  </Html>
);
```

---

### 23. Nodemailer
- **GitHub:** https://github.com/nodemailer/nodemailer
- **npm:** `nodemailer`
- **Docs:** https://nodemailer.com
- **Language:** TypeScript (via `@types/nodemailer`)
- **Stars:** 16k+
- **Last Update:** Active 2025
- **License:** MIT
- **Features:**
  - Zero-dependency email sending for Node.js
  - Supports SMTP, SES, SendGrid, Mailgun transports
  - HTML + plain text emails
  - Attachments, CC/BCC, DSN (delivery status notifications)
  - Reusable transport configuration
- **B2B Suitability:** ★★★★☆
- **API Quality:** ★★★★☆
- **Integration Ease:** ★★★★★
- **Code Example:**
```typescript
import nodemailer from 'nodemailer';

const transport = nodemailer.createTransport({
  host: 'smtp.sendgrid.net',
  port: 587,
  auth: { user: 'apikey', pass: process.env.SENDGRID_API_KEY }
});

await transport.sendMail({
  from: '"Affiliate Program" <rewards@myapp.com>',
  to: affiliate.email,
  subject: `Commission Approved: $${commission.amount}`,
  html: `<p>Hi ${affiliate.name}, your commission of $${commission.amount} 
         for referring ${customer.name} has been approved and will be paid out 
         on ${payoutDate}.</p>`
});
```

---

## CATEGORY 7: Analytics & Dashboard Libraries

### 24. Recharts
- **GitHub:** https://github.com/recharts/recharts
- **npm:** `recharts`
- **Language:** TypeScript (React + D3)
- **Stars:** 27k
- **Last Update:** Active (v3.8.1, April 2026)
- **License:** MIT
- **Features:**
  - Built with React and D3
  - Native SVG, lightweight
  - Declarative components (LineChart, BarChart, PieChart, AreaChart, etc.)
  - Responsive container
  - 127M npm downloads/month
  - Full TypeScript support
  - Customizable tooltips, legends, axes
- **B2B Suitability:** ★★★★★ — ideal for affiliate/referral dashboards
- **API Quality:** ★★★★★
- **Integration Ease:** ★★★★★
- **Code Example:**
```typescript
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const ReferralDashboard = ({ data }: { data: ReferralMetrics[] }) => (
  <ResponsiveContainer width="100%" height={400}>
    <LineChart data={data}>
      <CartesianGrid strokeDasharray="3 3" />
      <XAxis dataKey="date" />
      <YAxis yAxisId="left" />
      <YAxis yAxisId="right" orientation="right" />
      <Tooltip />
      <Legend />
      <Line yAxisId="left" type="monotone" dataKey="referrals" stroke="#8884d8" name="New Referrals" />
      <Line yAxisId="right" type="monotone" dataKey="commissions" stroke="#82ca9d" name="Commissions ($)" />
    </LineChart>
  </ResponsiveContainer>
);
```

---

### 25. Chart.js
- **GitHub:** https://github.com/chartjs/Chart.js
- **npm:** `chart.js`
- **Language:** TypeScript (built-in types)
- **Stars:** 67k
- **Last Update:** Active 2025
- **License:** MIT
- **Features:**
  - Most popular JS charting library (2.4M weekly npm downloads)
  - 8 chart types (bar, line, pie, doughnut, radar, polar, scatter, bubble)
  - Framework agnostic (works with React via `react-chartjs-2`)
  - CDN available, small bundle
  - Animation, zoom/pan plugins
- **B2B Suitability:** ★★★★☆
- **API Quality:** ★★★★★
- **Integration Ease:** ★★★★★
- **Code Example:**
```typescript
import { Chart, registerables } from 'chart.js';
Chart.register(...registerables);

// Affiliate funnel visualization
new Chart(document.getElementById('referralFunnel') as HTMLCanvasElement, {
  type: 'bar',
  data: {
    labels: ['Clicks', 'Signups', 'Trials', 'Paid'],
    datasets: [{
      label: 'Referral Funnel',
      data: [1250, 340, 89, 23],
      backgroundColor: ['#4f46e5', '#7c3aed', '#a855f7', '#22c55e']
    }]
  },
  options: {
    responsive: true,
    plugins: { legend: { display: false } }
  }
});
```

---

## CATEGORY 8: QR Code & Coupon Code Generators

### 26. node-qrcode
- **GitHub:** https://github.com/soldair/node-qrcode
- **npm:** `qrcode`
- **Language:** TypeScript
- **Stars:** 7.7k
- **Last Update:** Active
- **License:** MIT
- **Features:**
  - QR code generation in Node.js and browser
  - Output: PNG, SVG, terminal, data URL
  - Error correction levels
  - Custom colors and sizes
  - Promise/async support
- **B2B Suitability:** ★★★☆☆ — useful for referral link QR codes
- **API Quality:** ★★★★☆
- **Integration Ease:** ★★★★★
- **Code Example:**
```typescript
import QRCode from 'qrcode';

// Generate QR code for affiliate referral link
const referralUrl = `https://refer.myapp.com/${affiliate.code}`;

// As data URL (for embedding in email or HTML)
const qrDataUrl = await QRCode.toDataURL(referralUrl, {
  width: 200,
  margin: 2,
  color: { dark: '#1a1a1a', light: '#ffffff' }
});

// As SVG string
const qrSvg = await QRCode.toString(referralUrl, { type: 'svg' });

// As file
await QRCode.toFile('./affiliate-qr.png', referralUrl, { width: 400 });
```

---

### 27. voucher-code-generator
- **GitHub:** https://github.com/voucherifyio/voucher-code-generator-js
- **npm:** `voucher-code-generator`
- **Language:** TypeScript (via `@types/voucher-code-generator`)
- **Stars:** 200+
- **Last Update:** Stable
- **License:** MIT
- **Features:**
  - Generate unique, random, hard-to-guess promo codes
  - Configurable: length, charset, prefix, suffix, pattern
  - Use cases: promo codes, loyalty coupons, gift vouchers, referral codes, in-app purchases
  - Pattern support (e.g., `XXXX-XXXX-XXXX`)
- **B2B Suitability:** ★★★★☆
- **API Quality:** ★★★★☆
- **Integration Ease:** ★★★★★
- **Code Example:**
```typescript
import generate from 'voucher-code-generator';

// Generate referral codes for affiliates
const codes = generate.multiple(100, {
  length: 8,
  charset: 'alphanumeric',   // or 'alphabetic', 'numbers', custom
  prefix: 'REF-',
  postfix: '',
  pattern: '####-####'       // e.g., REF-A1B2-C3D4
});
// ['REF-A1B2-C3D4', 'REF-X7Y3-P9Q1', ...]

// Generate one code for a specific affiliate
const affiliateCode = generate.one({
  length: 10,
  charset: 'alphabetic',
  prefix: affiliate.name.substring(0, 3).toUpperCase() + '_',
  // e.g., 'JOH_XVKPQRMNTB'
});
```

---

## CATEGORY 9: CRM APIs

### 28. HubSpot API Client (TypeScript)
- **GitHub:** https://github.com/HubSpot/hubspot-api-nodejs
- **npm:** `@hubspot/api-client`
- **Docs:** https://developers.hubspot.com
- **Language:** TypeScript
- **Stars:** 800+
- **Last Update:** Weekly releases (v13.5.0)
- **License:** MIT
- **Features:**
  - Full CRM API: Contacts, Companies, Deals, Associations
  - Built-in rate limiting via Bottleneck
  - OAuth 2.0 support
  - Track referral contacts, custom properties for affiliate attribution
  - Associate referred contacts to affiliate company records
- **B2B Suitability:** ★★★★★
- **API Quality:** ★★★★★
- **Integration Ease:** ★★★★★
- **Code Example:**
```typescript
import * as hubspot from '@hubspot/api-client';

const client = new hubspot.Client({ accessToken: process.env.HUBSPOT_TOKEN! });

// Create referred contact with affiliate attribution
const contact = await client.crm.contacts.basicApi.create({
  properties: {
    email: 'referred@example.com',
    firstname: 'Jane',
    lastname: 'Doe',
    referred_by: affiliateId,          // custom property
    referral_code: referralCode,        // custom property
    acquisition_source: 'affiliate_referral'
  }
});

// Update deal with referral commission info
await client.crm.deals.basicApi.update(dealId, {
  properties: {
    affiliate_id: affiliateId,
    commission_amount: '250',
    commission_status: 'pending'
  }
});
```

---

### 29. Bitrix24 JS SDK (@bitrix24/b24jssdk)
- **GitHub:** https://github.com/bitrix24/b24jssdk
- **npm:** `@bitrix24/b24jssdk`
- **Docs:** https://bitrix24.github.io/b24jssdk/
- **Language:** TypeScript
- **Stars:** Active, v1.0.5 (March 2026)
- **Last Update:** March 2026
- **License:** MIT
- **Features:**
  - Universal JS library for browsers and Node.js
  - Async/await support, automatic data type conversion
  - Works via webhook or OAuth
  - CRM operations: contacts, leads, deals
  - Russia-popular CRM for B2B
- **B2B Suitability:** ★★★★★ (especially for Russian market)
- **API Quality:** ★★★★☆
- **Integration Ease:** ★★★★☆
- **Code Example:**
```typescript
import { B24 } from '@bitrix24/b24jssdk';

const b24 = await B24.initializeByWebhook({
  b24Url: 'https://yourcompany.bitrix24.ru',
  userId: 1,
  secret: process.env.BITRIX24_WEBHOOK_SECRET!
});

// Create lead from referral
const result = await b24.callMethod('crm.lead.add', {
  fields: {
    TITLE: `Referral from ${affiliateName}`,
    NAME: prospect.firstName,
    LAST_NAME: prospect.lastName,
    EMAIL: [{ VALUE: prospect.email, VALUE_TYPE: 'WORK' }],
    SOURCE_ID: 'PARTNER',
    UTM_SOURCE: 'affiliate',
    UTM_MEDIUM: 'referral',
    UTM_CAMPAIGN: referralCode
  }
});
```

---

## CATEGORY 10: Russian Payment APIs

### 30. YooMoney SDK (TypeScript/Node.js)
- **GitHub:** https://github.com/AlexXanderGrib/yoomoney-sdk
- **npm:** `yoomoney-sdk`
- **Language:** TypeScript
- **Stars:** Small
- **Last Update:** February 2026
- **License:** MIT
- **Features:**
  - Fully typed TypeScript SDK
  - Only 2 dependencies
  - CodeQL + Snyk security scanning
  - YooMoney Wallet API (personal wallets)
  - OAuth authorization flow
  - Payment history, balance, transfer operations
- **B2B Suitability:** ★★★☆☆ (Russian market)
- **API Quality:** ★★★★☆
- **Integration Ease:** ★★★★☆
- **Code Example:**
```typescript
import { YooMoney } from 'yoomoney-sdk';

const client = new YooMoney({ token: process.env.YOOMONEY_TOKEN! });

// Send payment to affiliate wallet
const transfer = await client.request_payment({
  pattern_id: 'p2p',
  to: affiliate.walletNumber, // e.g., '4100116075156746'
  amount_due: affiliateCommission.toString(),
  comment: `Referral commission: ${referralCount} referrals`,
  message: `Thank you for ${referralCount} successful referrals!`
});

await client.process_payment({ request_id: transfer.request_id });
```

---

### 31. YooKassa SDK (Python)
- **GitHub:** https://github.com/yoomoney/yookassa-sdk-python
- **PyPI:** `yookassa`
- **Language:** Python
- **Stars:** 104
- **Last Update:** January 2026 (v3.10.0)
- **License:** MIT
- **Features:**
  - Official Yandex/YooMoney SDK for merchant payments
  - Supports all payment methods (cards, wallets, SBP)
  - Refund and payout APIs
  - Separate Payout SDK: `yookassa-payout-sdk-python`
  - Webhooks for payment events
- **B2B Suitability:** ★★★★☆ (Russia-focused)
- **API Quality:** ★★★★☆ — official SDK
- **Integration Ease:** ★★★★☆
- **Code Example:**
```python
from yookassa import Configuration, Payment
from yookassa_payout import Configuration as PayoutConfig, Payout

# Configure
Configuration.account_id = 'YOUR_SHOP_ID'
Configuration.secret_key = 'YOUR_SECRET_KEY'

# Create payout to affiliate's bank card
PayoutConfig.account_id = 'YOUR_AGENT_ID'
PayoutConfig.secret_key = 'YOUR_AGENT_SECRET'

payout = Payout.create({
    'amount': {
        'value': str(commission_amount),
        'currency': 'RUB'
    },
    'payout_destination_data': {
        'type': 'bank_card',
        'card': {'number': affiliate.card_number}
    },
    'description': f'Commission for referral: {referral_id}',
    'metadata': {
        'affiliate_id': affiliate_id,
        'referral_count': referral_count
    }
})
```

---

### 32. Tinkoff Payment SDK (TypeScript)
- **GitHub:** https://github.com/jfkz/tinkoff-payment-sdk
- **npm:** `@jfkz/tinkoff-payment-sdk`
- **Language:** TypeScript
- **Stars:** Small
- **Last Update:** February 2025 ⚠️ — community SDK, last release 14+ months ago; verify compatibility with current Tinkoff Acquiring API before production use
- **License:** MIT
- **Features:**
  - Tinkoff Acquiring API client
  - Webhook handler for payment events
  - HTTP transport agnostic
  - Auto-transform JS data types
  - CryptoPro and RSA signature support
  - Type-safe with full TypeScript declarations
- **B2B Suitability:** ★★★★☆ (Russian market)
- **API Quality:** ★★★★☆
- **Integration Ease:** ★★★★☆
- **Code Example:**
```typescript
import { TinkoffPaymentAPI } from '@jfkz/tinkoff-payment-sdk';

const tinkoff = new TinkoffPaymentAPI({
  terminalKey: process.env.TINKOFF_TERMINAL_KEY!,
  secretKey: process.env.TINKOFF_SECRET_KEY!
});

// Create payment for referral reward (affiliate buys out their commissions)
const payment = await tinkoff.init({
  Amount: commission.amount * 100, // kopecks
  OrderId: `aff_payout_${Date.now()}`,
  Description: `Commission payout: ${commission.referralCount} referrals`,
  CustomerKey: affiliate.id,
  DATA: {
    affiliate_id: affiliate.id,
    payout_period: '2026-Q1'
  }
});

// Webhook handler
app.post('/tinkoff/webhook', tinkoff.handleWebhook(async (event) => {
  if (event.Status === 'CONFIRMED') {
    await markPayoutComplete(event.OrderId);
  }
}));
```

---

## CATEGORY 11: Affiliate System Plugins

### 33. better-auth-affiliates
- **npm:** `better-auth-affiliates` — https://www.npmjs.com/package/better-auth-affiliates
- **Docs:** https://www.better-auth.com/docs/plugins/affiliates (Better Auth plugin system)
- **Language:** TypeScript
- **Stars:** New (v0.1.0, January 2026)
- **Last Update:** January 2026
- **License:** MIT
- **Features:**
  - Complete affiliate + referral plugin for Better Auth framework
  - Affiliate link generation with custom commission structures
  - Click tracking and conversion monitoring
  - Stripe webhook integration for recurring commissions
  - Tiered commissions (reward top performers)
  - Pre-built React partner dashboard
  - Zero-config integration with Better Auth
  - Full TypeScript + Zod validation
  - Database agnostic
- **B2B Suitability:** ★★★★★ — ideal if using Better Auth
- **API Quality:** ★★★★★
- **Integration Ease:** ★★★★★ — plugin, auto-wired
- **Code Example:**
```typescript
import { betterAuth } from 'better-auth';
import { affiliates } from 'better-auth-affiliates';

export const auth = betterAuth({
  database: db,
  plugins: [
    affiliates({
      commissionRate: 0.20,       // 20% commission
      cookieDuration: 90,         // 90-day attribution window
      minimumPayout: 50,          // $50 minimum payout
      stripeWebhookSecret: process.env.STRIPE_WEBHOOK_SECRET,
      tiers: [
        { minReferrals: 0,  rate: 0.20 },
        { minReferrals: 10, rate: 0.25 },
        { minReferrals: 25, rate: 0.30 }
      ]
    })
  ]
});

// Auto-generated endpoints:
// POST /api/affiliate/create-link
// GET  /api/affiliate/stats
// POST /api/affiliate/track-click
// GET  /api/affiliate/commissions
```

---

## Recommendations by Use Case

### Fastest time-to-launch (< 1 week)
1. **better-auth-affiliates** — if already using Better Auth
2. **Dub.co SDK + Stripe Connect** — link tracking + payouts
3. **Refferq** — full system, Docker deploy

### Best for global B2B SaaS
1. **Dub.co** (link attribution) + **Stripe Connect** (payouts) + **Recharts** (dashboard)
2. **PartnerStack API** (managed) + **Resend** (emails) + **HubSpot** (CRM)

### Best for Russian market (RU + global)
1. **YooKassa Python SDK** or **YooMoney SDK** (payouts RU)
2. **Tinkoff Payment SDK** (cards)
3. **Bitrix24 SDK** (CRM)
4. **Yandex Metrica** (analytics)
5. + Dub.co / utm-manager (tracking)

### Full self-hosted stack (zero SaaS fees)
1. **Refferq** (affiliate management)
2. **PostHog** (analytics)
3. **Stripe Connect** (payouts)
4. **Resend** (emails)
5. **Recharts** (dashboards)
6. **utm-manager** (UTM tracking)

### Minimal code, maximum automation
1. **Dub.co** (links + conversions)
2. **Tremendous** (multi-method payouts)
3. **Resend + react-email** (notifications)
4. **HubSpot API** (CRM sync)

---

## Implementation Architecture (Recommended)

```
┌─────────────────────────────────────────────────────────────┐
│                    REFERRAL SYSTEM STACK                     │
├──────────────────┬──────────────────┬───────────────────────┤
│  LINK TRACKING   │  ATTRIBUTION     │  ANALYTICS            │
│  Dub.co SDK      │  utm-manager     │  PostHog              │
│  (short links)   │  (UTM storage)   │  (conversion funnels) │
├──────────────────┼──────────────────┼───────────────────────┤
│  MANAGEMENT      │  EMAIL           │  DASHBOARD            │
│  Refferq/        │  Resend +        │  Recharts             │
│  better-auth-aff │  react-email     │  (custom UI)          │
├──────────────────┼──────────────────┼───────────────────────┤
│  PAYOUTS (GLOBAL)│  PAYOUTS (RU)    │  CRM SYNC             │
│  Stripe Connect  │  YooKassa SDK    │  HubSpot API          │
│  Tremendous      │  Tinkoff SDK     │  Bitrix24 SDK         │
│  Wise API        │  YooMoney SDK    │                       │
├──────────────────┼──────────────────┼───────────────────────┤
│  UTILITIES                                                   │
│  node-qrcode (QR) | voucher-code-generator (promo codes)    │
│  nodemailer (SMTP) | GA4 Measurement Protocol (tracking)     │
└─────────────────────────────────────────────────────────────┘
```

---

## Sources
- [GrowSurf API Reference](https://docs.growsurf.com/developer-tools/rest-api)
- [Rewardful Developer Center](https://developers.rewardful.com)
- [FirstPromoter Node API (GitHub)](https://github.com/elby22/firstpromoter-node-api)
- [Tapfiliate REST API Docs](https://tapfiliate.com/docs/rest/)
- [PartnerStack API Docs](https://docs.partnerstack.com)
- [Dub.co TypeScript SDK](https://dub.co/sdks/typescript)
- [Stripe Connect Payouts Docs](https://docs.stripe.com/connect/add-and-pay-out-guide)
- [Tremendous Node SDK (GitHub)](https://github.com/tremendous-rewards/tremendous-node)
- [Wise Platform API Docs](https://docs.wise.com/api-reference)
- [PostHog GitHub](https://github.com/PostHog/posthog)
- [Resend Node SDK (GitHub)](https://github.com/resend/resend-node)
- [react-email (GitHub)](https://github.com/resend/react-email)
- [Recharts (GitHub)](https://github.com/recharts/recharts)
- [Chart.js (GitHub)](https://github.com/chartjs/Chart.js)
- [utm-manager (GitHub)](https://github.com/gokhanarkan/utm-manager)
- [DavidWells analytics (GitHub)](https://github.com/DavidWells/analytics)
- [node-qrcode (GitHub)](https://github.com/soldair/node-qrcode)
- [voucher-code-generator (GitHub)](https://github.com/voucherifyio/voucher-code-generator-js)
- [HubSpot API NodeJS (GitHub)](https://github.com/HubSpot/hubspot-api-nodejs)
- [Bitrix24 JS SDK (GitHub)](https://github.com/bitrix24/b24jssdk)
- [YooMoney SDK (GitHub)](https://github.com/AlexXanderGrib/yoomoney-sdk)
- [YooKassa Python SDK (GitHub)](https://github.com/yoomoney/yookassa-sdk-python)
- [Tinkoff Payment SDK (GitHub)](https://github.com/jfkz/tinkoff-payment-sdk)
- [better-auth-affiliates (npm)](https://www.npmjs.com/package/better-auth-affiliates)
- [Refferq (GitHub)](https://github.com/Refferq/Refferq)
- [RefRef (GitHub)](https://github.com/refrefhq/refref)
- [Raider affiliates (GitHub)](https://github.com/valeriansaliou/raider)
- [Yandex Metrika Python (GitHub)](https://github.com/pikhovkin/yametrikapy)
- [GA4 Measurement Protocol TS (GitHub)](https://github.com/adswerve/GA4-Measurement-Protocol-Typescript)

---

## CROSS-REFERENCES

- **SaaS platforms using these SDKs:** See `01-tools-and-platforms.md` for Tapfiliate, FirstPromoter, GrowSurf, PartnerStack platform entries
- **Architecture implementations:** Refferq, YooKassa, Tinkoff, Wise integrations assembled into full stacks in `05-architecture-variants.md` (Variants 4, 7, 8)
- **n8n + Wise payout workflow:** Template #15 in `03-automation-templates.md` (Tapfiliate + Wise Pipeline)
- **Russian payment selection guide:** Framework 4 in `04-guides-and-methodologies.md`
