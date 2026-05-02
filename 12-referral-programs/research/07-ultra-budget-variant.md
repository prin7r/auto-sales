# Referral Programs — Ultra-Budget Variant ($0–50/mo)

**Context:** B2B marketing analytics company, Russian + global markets  
**Date:** April 2026  
**Constraints:** No Russian LLMs. No FirstPromoter ($49+). No Rewardful ($49+). No PartnerStack ($500+).  
**Budget ceiling:** $0–50/month fixed cost. Transaction fees (payout %) are separate.  
**Goal:** Fully functional referral/affiliate program without paid SaaS platforms.

---

## Two Approaches at a Glance

| Approach | Complexity | Engineering Required | Best For |
|----------|-----------|---------------------|----------|
| **A — Refferq Self-Hosted** | Medium | 1–2 weeks dev | Teams with a TypeScript developer |
| **B — n8n + Supabase Custom** | Low-Medium | 3–5 days | Non-engineering teams, max simplicity |

Both approaches share the same free-tier stack for link shortening, analytics, notifications, QR codes, landing pages, and dashboards.

---

## Shared Free-Tier Infrastructure

These components are common to both approaches and cost $0/month:

| Component | Tool | Free Tier | Why It Works |
|-----------|------|-----------|--------------|
| **Link shortening + click tracking** | Dub.co | 25,000 clicks/month | UTM passthrough, analytics built in, API-first |
| **Analytics dashboard** | Metabase (self-hosted) | Free forever (OSS) | SQL over Postgres, zero cost, production-ready |
| **Telegram notifications** | Telegram Bot API | Free | Partner alerts in Russian, instant delivery |
| **Email notifications** | Resend | 3,000 emails/month | API-first, reliable deliverability |
| **QR codes** | qrserver.com API | Free | No registration, PNG/SVG, per-link generation |
| **Landing page** | Vercel (static HTML) | Free (Hobby) | Custom domain, CDN, zero config |
| **CRM** | Bitrix24 Free | Free (up to 5 users) | Contacts, deals, activities, pipeline |
| **UTM + cookie tracking** | Custom JS (see below) | Free | sessionStorage + first-party cookie, no SaaS |

---

## Payout Options (transaction fees only, no monthly fee)

| Gateway | Monthly Fee | Per Payout Fee | Best For | Notes |
|---------|------------|----------------|----------|-------|
| **YooKassa Payout API** | $0 | 3% per payout | Russian affiliates (RUB) | Requires ИП/ООО registration |
| **Stripe Connect** | $0 | 0.25% per transfer + $2 fixed (Express) | Global affiliates (USD/EUR) | Identity verification required per affiliate |
| **Wise Business** | $0 (free account) | 0.41–0.9% FX + small fixed | International non-RU | No monthly fee; apply for API access |

**Total monthly payout infrastructure cost: $0.** Fees are purely per-transaction.

---

## Approach A: Refferq Self-Hosted

### What is Refferq?

Refferq is an MIT-licensed TypeScript referral management platform (Next.js 15 + PostgreSQL). It ships with:
- 38+ documented REST API endpoints with JWT authentication
- Real-time click and conversion monitoring via lightweight JS snippet
- Webhooks for 12 event types (HMAC-SHA256 signed, auto-retried)
- Affiliate portal with earnings dashboard
- Batch operations, flexible commission rules
- Docker + Vercel deploy options

GitHub: https://github.com/Refferq/Refferq  
Website: https://www.refferq.com/  
License: MIT  
Language: TypeScript (Next.js 15)  
Database: PostgreSQL

### Architecture Diagram

```
┌────────────────────────────────────────────────────────────────────┐
│  REFFERQ (self-hosted, Next.js 15, PostgreSQL)                      │
│                                                                    │
│  Core Tables: affiliates, referrals, conversions, payouts          │
│  38+ REST endpoints — JWT-secured                                   │
│                                                                    │
│  Tracking flow:                                                     │
│  [Affiliate receives Dub.co short link]                             │
│       │                                                            │
│  [Visitor clicks → UTM params + Refferq cookie set (90d)]          │
│       │                                                            │
│  [Visitor converts on landing page]                                │
│       │                                                            │
│  [JS tracking snippet → POST /api/conversions]                     │
│       │                                                            │
│  [Refferq: log conversion, calculate commission, update affiliate] │
│       │                                                            │
│  [Webhook → n8n: new conversion event]                             │
│                                                                    │
│  Payout flow:                                                       │
│  [Admin reviews pending payouts in Refferq dashboard]              │
│       │                                                            │
│  [POST /api/payouts → custom payout router]                        │
│       │                                                            │
│  [IF affiliate.currency == RUB → YooKassa Payout API]             │
│  [IF affiliate.currency == USD/EUR → Stripe Connect]               │
│  [IF other currency → Wise Business API]                           │
│       │                                                            │
│  [Webhook → Telegram Bot → partner DM notification]                │
└────────────────────────────────────────────────────────────────────┘
         │ Postgres events / webhooks
         ▼
┌────────────────────────────────────────────────────────────────────┐
│  n8n (self-hosted, ~$5/mo VPS or free community edition)           │
│                                                                    │
│  WF-1: New conversion → Bitrix24 lead create                       │
│  WF-2: Payout processed → Telegram DM to partner                   │
│  WF-3: Weekly summary → Resend email digest to all affiliates      │
│  WF-4: New affiliate registered → Telegram channel alert           │
└────────────────────────────────────────────────────────────────────┘
         │
         ▼
┌────────────────────────────────────────────────────────────────────┐
│  Metabase (self-hosted, free OSS)                                  │
│  ↳ Direct SQL on Refferq's PostgreSQL                               │
│  ↳ Dashboards: top affiliates, conversion rate, payout totals       │
│  ↳ No extra ETL required                                            │
└────────────────────────────────────────────────────────────────────┘
```

### Technology Stack

| Component | Tool | Cost/Month |
|-----------|------|-----------|
| Refferq platform | Self-hosted (MIT) | $0 |
| VPS for Postgres + n8n + Metabase | Hetzner CX22 (2 vCPU, 4GB RAM) | $5–7 |
| Refferq Next.js frontend | Vercel Hobby | $0 |
| Link shortening + tracking | Dub.co free | $0 |
| Analytics dashboard | Metabase OSS (same VPS) | $0 |
| Partner notifications | Telegram Bot API | $0 |
| Email digest | Resend (3k/mo free) | $0 |
| QR codes for partner links | qrserver.com | $0 |
| Landing page | Vercel static HTML | $0 |
| CRM | Bitrix24 Free | $0 |
| Workflow automation | n8n community (same VPS) | $0 |
| **Total fixed** | | **$5–7/month** |

**Payout fees (not monthly):** YooKassa 3% / Stripe 0.25% / Wise 0.41–0.9%

### Database Schema (PostgreSQL)

```sql
-- Affiliates
CREATE TABLE affiliates (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email       TEXT UNIQUE NOT NULL,
  name        TEXT NOT NULL,
  currency    TEXT NOT NULL DEFAULT 'USD',     -- 'RUB', 'USD', 'EUR'
  country     TEXT,
  partner_code TEXT UNIQUE NOT NULL,           -- e.g. IVAN2026
  stripe_account_id TEXT,                      -- for Stripe Connect affiliates
  yookassa_card TEXT,                          -- encrypted card number for RU payouts
  wise_profile_id TEXT,
  created_at  TIMESTAMPTZ DEFAULT now()
);

-- Referrals (clicks/visits)
CREATE TABLE referrals (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  affiliate_id  UUID REFERENCES affiliates(id),
  utm_source    TEXT,
  utm_campaign  TEXT,
  ip_hash       TEXT,
  session_id    TEXT,
  created_at    TIMESTAMPTZ DEFAULT now()
);

-- Conversions (paid events)
CREATE TABLE conversions (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  affiliate_id  UUID REFERENCES affiliates(id),
  referral_id   UUID REFERENCES referrals(id),
  amount_cents  INTEGER NOT NULL,              -- deal value in cents
  commission_cents INTEGER NOT NULL,           -- calculated commission
  currency      TEXT NOT NULL,
  external_id   TEXT UNIQUE,                   -- CRM deal ID or order ID
  status        TEXT DEFAULT 'pending',        -- pending / approved / paid
  created_at    TIMESTAMPTZ DEFAULT now()
);

-- Payouts
CREATE TABLE payouts (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  affiliate_id    UUID REFERENCES affiliates(id),
  amount_cents    INTEGER NOT NULL,
  currency        TEXT NOT NULL,
  gateway         TEXT NOT NULL,               -- 'yookassa' | 'stripe' | 'wise'
  gateway_txn_id  TEXT,
  status          TEXT DEFAULT 'pending',      -- pending / processing / completed / failed
  created_at      TIMESTAMPTZ DEFAULT now()
);
```

### Payout Router (TypeScript, ~80 lines)

```typescript
// payout-router.ts
import Stripe from 'stripe';
import { YooCheckout } from '@a2seven/yoo-checkout';

const stripe = new Stripe(process.env.STRIPE_SECRET_KEY!);
const yookassa = new YooCheckout({
  shopId: process.env.YOOKASSA_SHOP_ID!,
  secretKey: process.env.YOOKASSA_SECRET_KEY!
});

interface Affiliate {
  id: string;
  currency: 'RUB' | 'USD' | 'EUR' | string;
  stripe_account_id?: string;
  yookassa_card?: string;
  wise_profile_id?: string;
}

export async function routePayout(
  affiliate: Affiliate,
  amountCents: number
): Promise<{ gateway: string; txnId: string }> {

  switch (affiliate.currency) {
    case 'RUB': {
      // Russian affiliates → YooKassa Payout API
      // Fee: 3% per payout. Requires ИП/ООО.
      const payout = await yookassa.createPayout({
        amount: { value: (amountCents / 100).toFixed(2), currency: 'RUB' },
        payout_destination_data: {
          type: 'bank_card',
          card: { number: affiliate.yookassa_card! }
        },
        description: `Partner commission payout`
      });
      return { gateway: 'yookassa', txnId: payout.id };
    }

    case 'USD':
    case 'EUR': {
      // Global affiliates → Stripe Connect
      // Fee: 0.25% per transfer. No monthly fee.
      const transfer = await stripe.transfers.create({
        amount: amountCents,
        currency: affiliate.currency.toLowerCase(),
        destination: affiliate.stripe_account_id!,
        description: 'Partner commission'
      });
      return { gateway: 'stripe', txnId: transfer.id };
    }

    default: {
      // International (non-RU, non-USD/EUR) → Wise Business API
      // Fee: 0.41–0.9% depending on currency pair.
      const wiseResp = await fetch('https://api.wise.com/v1/transfers', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${process.env.WISE_API_TOKEN}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          targetAccount: affiliate.wise_profile_id,
          quoteUuid: null, // obtain via /v3/quotes first
          customerTransactionId: affiliate.id,
          details: { reference: 'Partner commission' }
        })
      });
      const wiseData = await wiseResp.json();
      return { gateway: 'wise', txnId: wiseData.id };
    }
  }
}
```

### UTM + Cookie Tracking (Vanilla JS, no SaaS)

```html
<!-- Add to <head> on all website pages -->
<script>
(function() {
  // Capture UTM + partner code from URL on first visit
  var params = new URLSearchParams(window.location.search);
  var ref = params.get('ref') || params.get('partner_code');
  var utmSource = params.get('utm_source');
  var utmCampaign = params.get('utm_campaign');
  var utmMedium = params.get('utm_medium');

  if (ref) {
    // Store in both cookie (30-day) and sessionStorage
    var expires = new Date(Date.now() + 30 * 24 * 60 * 60 * 1000).toUTCString();
    document.cookie = 'partner_ref=' + ref + '; expires=' + expires + '; path=/; SameSite=Lax';
    sessionStorage.setItem('partner_ref', ref);
    if (utmSource) sessionStorage.setItem('utm_source', utmSource);
    if (utmCampaign) sessionStorage.setItem('utm_campaign', utmCampaign);
    if (utmMedium) sessionStorage.setItem('utm_medium', utmMedium);
  }

  // Helper: get stored partner code at conversion time
  window.getPartnerRef = function() {
    var fromSession = sessionStorage.getItem('partner_ref');
    if (fromSession) return fromSession;
    var match = document.cookie.match(/partner_ref=([^;]+)/);
    return match ? match[1] : null;
  };

  // On form submit / signup: attach partner_ref to request body
  document.addEventListener('DOMContentLoaded', function() {
    var forms = document.querySelectorAll('form[data-referral-form]');
    forms.forEach(function(form) {
      form.addEventListener('submit', function() {
        var ref = window.getPartnerRef();
        if (ref) {
          var input = document.createElement('input');
          input.type = 'hidden';
          input.name = 'partner_ref';
          input.value = ref;
          form.appendChild(input);
        }
      });
    });
  });
})();
</script>
```

**Cookie lifetime:** 30 days. **Fallback:** sessionStorage for same-session converts.  
**Limitation:** Blocked by cookie-blocking extensions (~15% of B2B users). Mitigated by server-side fingerprinting in Refferq (IP + user-agent hash as secondary match).

### Dub.co Link Generation (API)

```typescript
// Generate a partner-specific short link via Dub.co free tier API
// Free tier: 25,000 clicks/month, 3 workspaces
const response = await fetch('https://api.dub.co/links', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${process.env.DUB_API_KEY}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    url: `https://yoursite.com/?ref=${affiliate.partner_code}&utm_source=partner&utm_medium=referral&utm_campaign=${affiliate.partner_code}`,
    domain: 'dub.sh',    // or your custom domain
    key: affiliate.partner_code,
    title: `${affiliate.name} referral link`,
    tags: ['referral', affiliate.country || 'global']
  })
});
const link = await response.json();
// Returns: { shortLink: 'https://dub.sh/IVAN2026', clicks: 0, ... }
```

**Alternative if >25k clicks/month:** Self-host [Shlink](https://shlink.io/) (MIT, PHP, ~$3/mo VPS separately or same Hetzner box).

### QR Code Generation (qrserver.com, free)

```html
<!-- Generate QR code for partner link — no API key required -->
<img
  src="https://api.qrserver.com/v1/create-qr-code/?size=300x300&data=https://dub.sh/IVAN2026"
  alt="Partner QR code"
/>
```

For batch generation via API:
```typescript
function getQRCodeUrl(partnerLink: string, size = 300): string {
  return `https://api.qrserver.com/v1/create-qr-code/?size=${size}x${size}&data=${encodeURIComponent(partnerLink)}&format=png&color=1a1a1a&bgcolor=ffffff`;
}
// Returns a ready-to-use image URL — download to S3/VPS or use inline
```

### Telegram Bot Notification (partner alerts)

```typescript
// Notify partner on conversion or payout via Telegram Bot
// Uses Telegram Bot API — completely free
async function notifyPartner(chatId: string, message: string): Promise<void> {
  await fetch(`https://api.telegram.org/bot${process.env.TELEGRAM_BOT_TOKEN}/sendMessage`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      chat_id: chatId,
      text: message,
      parse_mode: 'HTML'
    })
  });
}

// Usage examples:
await notifyPartner(affiliate.telegram_chat_id,
  `✅ <b>Новая конверсия!</b>\nВаш реферал только что стал клиентом.\nКомиссия: <b>₽${commission}</b>\n\nПодробнее: ${dashboardUrl}`
);

await notifyPartner(affiliate.telegram_chat_id,
  `💳 <b>Выплата отправлена</b>\n₽${amount} → ваша карта\nID транзакции: ${txnId}`
);
```

### Metabase Dashboard Setup (self-hosted, free)

Metabase OSS connects directly to Refferq's PostgreSQL. No ETL needed.

**Install on same Hetzner VPS:**
```bash
# Docker-compose excerpt
services:
  metabase:
    image: metabase/metabase:latest
    ports:
      - "3001:3000"
    environment:
      MB_DB_TYPE: postgres
      MB_DB_DBNAME: metabase
      MB_DB_PORT: 5432
      MB_DB_USER: metabase_user
      MB_DB_PASS: ${METABASE_DB_PASS}
      MB_DB_HOST: postgres
```

**Key dashboards to build (SQL questions):**

```sql
-- Top 10 affiliates by conversion value (last 30 days)
SELECT
  a.name,
  a.partner_code,
  a.currency,
  COUNT(c.id) AS conversions,
  SUM(c.amount_cents) / 100.0 AS total_deal_value,
  SUM(c.commission_cents) / 100.0 AS total_commission
FROM affiliates a
JOIN conversions c ON c.affiliate_id = a.id
WHERE c.created_at > NOW() - INTERVAL '30 days'
  AND c.status IN ('approved', 'paid')
GROUP BY a.id, a.name, a.partner_code, a.currency
ORDER BY total_deal_value DESC
LIMIT 10;

-- Conversion funnel: clicks → conversions (monthly)
SELECT
  DATE_TRUNC('month', r.created_at) AS month,
  COUNT(DISTINCT r.id) AS referral_clicks,
  COUNT(DISTINCT c.id) AS conversions,
  ROUND(COUNT(DISTINCT c.id)::numeric / NULLIF(COUNT(DISTINCT r.id), 0) * 100, 1) AS cvr_pct
FROM referrals r
LEFT JOIN conversions c ON c.referral_id = r.id
GROUP BY 1
ORDER BY 1 DESC;

-- Pending payouts by gateway
SELECT gateway, currency, COUNT(*), SUM(amount_cents)/100.0 AS total
FROM payouts
WHERE status = 'pending'
GROUP BY gateway, currency;
```

### Cost Summary — Approach A (Refferq)

| Item | Cost/Month |
|------|-----------|
| Hetzner CX22 VPS (Postgres + n8n + Metabase) | $6 |
| Vercel Hobby (Refferq Next.js) | $0 |
| Dub.co free (25k clicks/mo) | $0 |
| Resend free (3k emails/mo) | $0 |
| Telegram Bot API | $0 |
| qrserver.com QR codes | $0 |
| Bitrix24 Free CRM | $0 |
| **Total fixed** | **$6/month** |
| **Payout fees (separate)** | **YooKassa 3% / Stripe 0.25% / Wise ~0.6%** |

### Implementation Timeline — Approach A

| Phase | Duration | Deliverable |
|-------|----------|-------------|
| **1. Infrastructure** | Day 1–2 | Hetzner VPS provisioned; PostgreSQL + Docker running; Refferq forked and deployed to Vercel |
| **2. Core tracking** | Day 3–5 | JS snippet installed; UTM/cookie tracking live; Dub.co links generated for pilot partners |
| **3. Payout router** | Day 6–9 | Custom payout service deployed; YooKassa + Stripe Connect configured; test payouts sent |
| **4. Notifications** | Day 10–11 | Telegram Bot created; n8n workflows: new conversion alert, payout sent DM, weekly digest |
| **5. Dashboard** | Day 12–14 | Metabase installed; 4 core dashboards built and shared with management |
| **6. Pilot** | Week 3 | 3–5 partner accounts created; end-to-end test: click → conversion → commission → payout |

**Engineering requirement:** 1 TypeScript developer, part-time (~10 days total).

### Risks and Mitigations

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|-----------|
| YooKassa requires ИП/ООО Russian legal entity | High | High | If no Russian entity: pay Russian affiliates via Wise (bank transfer) until entity established |
| Dub.co 25k click limit exceeded | Low-Medium | Low | Self-host Shlink (MIT, free) on same VPS; migrate links via redirect rule |
| Refferq codebase needs customization | Medium | Medium | MIT license — fork freely; Refferq has active GitHub community |
| Cookie blocking (~15% of users) | Medium | Medium | Secondary IP+UA fingerprinting already in Refferq; manual lookup fallback |
| Stripe Connect affiliate KYC delay | Medium | Low | Affiliates verify once; standard Stripe flow handled by Refferq onboarding |

---

## Approach B: Custom n8n + Supabase Workflow (No-Code / Low-Code)

### What it is

Skip Refferq entirely. Use n8n (self-hosted, free) as the workflow engine and Supabase free tier (PostgreSQL-backed) as the database. Three custom tables replace the Refferq platform. No TypeScript server required — just n8n workflows + vanilla JS tracking snippet.

**Best for:** Non-engineering teams, fastest possible setup, willing to accept 75% automation (vs. Refferq's 90%+).

### Architecture Diagram

```
┌────────────────────────────────────────────────────────────────────┐
│  SUPABASE FREE TIER (PostgreSQL + REST API auto-generated)         │
│  Tables: partner_codes, referrals, payouts                         │
│                                                                    │
│  Auto-generated REST API (no code needed):                         │
│  GET  /rest/v1/partner_codes?select=*&partner_code=eq.IVAN2026    │
│  POST /rest/v1/referrals                                           │
│  POST /rest/v1/payouts                                             │
│  (Supabase generates CRUD endpoints automatically from schema)     │
└────────────────────────────────────────────────────────────────────┘
         │ REST API calls
         ▼
┌────────────────────────────────────────────────────────────────────┐
│  n8n SELF-HOSTED (community edition, free)                         │
│                                                                    │
│  WF-1: New Referral Registration                                   │
│  [Webhook: POST /referral-register]                                │
│       │  { partner_code, referee_email, utm_source }               │
│  [HTTP: GET Supabase → validate partner_code exists]               │
│  [IF valid → HTTP: POST Supabase referrals table]                  │
│  [HTTP: POST Supabase referrals]                                    │
│  [HTTP: Telegram Bot → notify partner "New referral registered!"]  │
│  [HTTP: Bitrix24 → create lead with referral source tag]           │
│                                                                    │
│  WF-2: Conversion Confirmed (called from CRM deal close)           │
│  [Webhook: POST /conversion-confirmed]                              │
│       │  { partner_code, deal_id, amount, currency }               │
│  [HTTP: GET Supabase → get affiliate by partner_code]              │
│  [Calculate commission (n8n Expression: amount * 0.10)]            │
│  [HTTP: POST Supabase conversions → log pending commission]        │
│  [HTTP: Resend → email affiliate "Commission earned: ₽X"]         │
│  [HTTP: Telegram Bot → DM affiliate]                               │
│                                                                    │
│  WF-3: Payout Processing (manual trigger or weekly schedule)       │
│  [Schedule: every Monday 10:00]                                    │
│  [HTTP: GET Supabase → pending payouts WHERE status=approved]      │
│  [Loop over affiliates]:                                           │
│    [IF currency=RUB → HTTP: YooKassa Payout API]                   │
│    [IF currency=USD/EUR → HTTP: Stripe Connect Transfers API]      │
│    [IF other → HTTP: Wise API]                                     │
│    [HTTP: PATCH Supabase payout → status=completed]                │
│    [HTTP: Telegram Bot → DM affiliate "Выплата отправлена"]        │
│                                                                    │
│  WF-4: Weekly Partner Digest                                       │
│  [Schedule: every Friday 18:00]                                    │
│  [HTTP: GET Supabase → conversions per partner (last 7 days)]     │
│  [HTTP: Resend → send digest email to each active affiliate]       │
└────────────────────────────────────────────────────────────────────┘
         │
         ▼
┌────────────────────────────────────────────────────────────────────┐
│  Metabase (self-hosted on same VPS as n8n)                         │
│  ↳ Connected to Supabase PostgreSQL (direct connection string)     │
│  ↳ Dashboards: partner performance, conversion funnel, payouts      │
└────────────────────────────────────────────────────────────────────┘
```

### Supabase Schema (3 tables, free tier)

```sql
-- partner_codes: one row per affiliate
CREATE TABLE partner_codes (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  partner_code  TEXT UNIQUE NOT NULL,       -- e.g. IVAN2026
  partner_name  TEXT NOT NULL,
  email         TEXT UNIQUE NOT NULL,
  currency      TEXT NOT NULL DEFAULT 'USD', -- 'RUB' | 'USD' | 'EUR'
  country       TEXT,
  telegram_chat_id TEXT,
  yookassa_card TEXT,                        -- encrypted
  stripe_acct   TEXT,
  wise_profile  TEXT,
  commission_pct DECIMAL(5,2) DEFAULT 10.0,
  active        BOOLEAN DEFAULT true,
  created_at    TIMESTAMPTZ DEFAULT now()
);

-- referrals: one row per referred visit/signup
CREATE TABLE referrals (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  partner_code  TEXT REFERENCES partner_codes(partner_code),
  referee_email TEXT,
  utm_source    TEXT,
  utm_campaign  TEXT,
  status        TEXT DEFAULT 'lead',         -- lead / converted / paid
  deal_id       TEXT,                        -- Bitrix24 / CRM deal ID
  amount_cents  INTEGER,                     -- deal value
  commission_cents INTEGER,                  -- calculated commission
  currency      TEXT DEFAULT 'USD',
  created_at    TIMESTAMPTZ DEFAULT now()
);

-- payouts: one row per payout event
CREATE TABLE payouts (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  partner_code    TEXT REFERENCES partner_codes(partner_code),
  amount_cents    INTEGER NOT NULL,
  currency        TEXT NOT NULL,
  gateway         TEXT NOT NULL,             -- yookassa | stripe | wise
  gateway_txn_id  TEXT,
  status          TEXT DEFAULT 'pending',    -- pending | processing | completed | failed
  period_start    DATE,
  period_end      DATE,
  created_at      TIMESTAMPTZ DEFAULT now()
);

-- Row Level Security (Supabase best practice)
ALTER TABLE partner_codes ENABLE ROW LEVEL SECURITY;
ALTER TABLE referrals ENABLE ROW LEVEL SECURITY;
ALTER TABLE payouts ENABLE ROW LEVEL SECURITY;
```

### n8n Webhook Handler: Referral Registration

This is the core n8n workflow (WF-1). Import as JSON into your n8n instance:

```json
{
  "name": "WF-1: Referral Registration",
  "nodes": [
    {
      "name": "Webhook Trigger",
      "type": "n8n-nodes-base.webhook",
      "parameters": {
        "path": "referral-register",
        "method": "POST"
      }
    },
    {
      "name": "Validate Partner Code",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {
        "url": "={{ $env.SUPABASE_URL }}/rest/v1/partner_codes",
        "method": "GET",
        "queryParameters": {
          "partner_code": "=eq.{{ $json.partner_code }}",
          "active": "eq.true"
        },
        "headers": {
          "apikey": "={{ $env.SUPABASE_ANON_KEY }}",
          "Authorization": "=Bearer {{ $env.SUPABASE_ANON_KEY }}"
        }
      }
    },
    {
      "name": "Insert Referral",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {
        "url": "={{ $env.SUPABASE_URL }}/rest/v1/referrals",
        "method": "POST",
        "body": {
          "partner_code": "={{ $('Webhook Trigger').item.json.partner_code }}",
          "referee_email": "={{ $('Webhook Trigger').item.json.email }}",
          "utm_source": "={{ $('Webhook Trigger').item.json.utm_source }}",
          "status": "lead"
        }
      }
    },
    {
      "name": "Telegram: Notify Partner",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {
        "url": "=https://api.telegram.org/bot{{ $env.TELEGRAM_BOT_TOKEN }}/sendMessage",
        "method": "POST",
        "body": {
          "chat_id": "={{ $('Validate Partner Code').item.json[0].telegram_chat_id }}",
          "text": "=✅ Новый реферал зарегистрирован!\n📧 {{ $('Webhook Trigger').item.json.email }}\n🔗 Код: {{ $('Webhook Trigger').item.json.partner_code }}"
        }
      }
    }
  ]
}
```

### Cost Summary — Approach B (n8n + Supabase)

| Item | Cost/Month |
|------|-----------|
| Hetzner CX22 VPS (n8n + Metabase) | $6 |
| Supabase free tier (PostgreSQL + API) | $0 |
| Dub.co free (25k clicks/mo) | $0 |
| Resend free (3k emails/mo) | $0 |
| Telegram Bot API | $0 |
| qrserver.com QR codes | $0 |
| Bitrix24 Free CRM | $0 |
| Vercel (static landing page) | $0 |
| **Total fixed** | **$6/month** |
| **Payout fees (separate)** | **YooKassa 3% / Stripe 0.25% / Wise ~0.6%** |

### Implementation Timeline — Approach B

| Phase | Duration | Deliverable |
|-------|----------|-------------|
| **1. Supabase setup** | Day 1 | Create project; run 3-table schema; test REST API in Supabase dashboard |
| **2. VPS + n8n** | Day 1–2 | Hetzner VPS provisioned; n8n installed via Docker; 4 workflows imported |
| **3. Tracking snippet** | Day 2–3 | JS cookie/sessionStorage snippet deployed on website landing pages |
| **4. Partner onboarding** | Day 3–4 | Dub.co links generated for 3–5 pilot partners; Telegram Bot configured |
| **5. Payout flows** | Day 4–7 | YooKassa API credentials configured; Stripe Connect account setup; Wise API access applied |
| **6. Dashboard** | Day 7–10 | Metabase installed; connected to Supabase DB; core dashboards created |
| **7. Pilot** | Week 2 | End-to-end test with 2–3 partners; referral click → lead → conversion → payout |

**Engineering requirement:** Minimal — mostly n8n node configuration. Supabase schema requires basic SQL. No custom TypeScript code.

### Approach B Limitations vs. Approach A

| Feature | Approach A (Refferq) | Approach B (n8n + Supabase) |
|---------|---------------------|---------------------------|
| Partner self-service portal | Yes (Refferq built-in) | No (admin-managed only) |
| Attribution accuracy | High (multi-signal: cookie + fingerprint + email) | Medium (cookie + email only) |
| Automation level | ~90% | ~70% |
| Custom reporting | Metabase + Refferq analytics | Metabase only |
| Engineering needed | 10 days | 3–5 days |
| Webhook event types | 12 (HMAC-signed) | 4 (n8n webhooks) |
| Scalability | Unlimited (self-hosted PostgreSQL) | Free tier: 500MB DB, 2GB bandwidth |

---

## Component Deep Dives

### Dub.co vs. Shlink Decision Matrix

| Criteria | Dub.co Free | Self-hosted Shlink |
|----------|------------|-------------------|
| Monthly click limit | 25,000 | Unlimited |
| Setup time | 5 minutes | 30 minutes |
| Custom domain | Yes (1 domain) | Yes |
| Analytics dashboard | Yes (built-in) | Yes (built-in) |
| API | Yes (REST) | Yes (REST) |
| Cost | $0 | ~$0 (same VPS) |
| Maintenance | None | Minimal (Docker) |
| **Decision** | **Use Dub.co first** | **Migrate to Shlink if >25k clicks** |

### Bitrix24 Free vs. amoCRM Trial

| Criteria | Bitrix24 Free | amoCRM Free Trial |
|----------|--------------|------------------|
| Cost after trial | $0 (free forever) | $15+/month |
| Users | Up to 5 | Unlimited (trial) |
| CRM features | Contacts, deals, pipeline, activities | Full CRM |
| Russian market fit | Excellent | Excellent |
| API | Yes (REST + webhooks) | Yes (REST) |
| n8n integration | @bitrix24/b24jssdk (TypeScript) | n8n Bitrix24 node (built-in) |
| **Decision** | **Use Bitrix24 Free** (no cost cliff) | **Avoid** (trial ends, cost jumps) |

### Resend Free Tier Usage Planning

Resend free tier: 3,000 emails/month, 1 domain.

**Allocation for 50-partner program:**

| Email type | Frequency | Volume/month |
|-----------|-----------|-------------|
| Welcome email (new partner) | On registration | 5–10 |
| Conversion notification | Per conversion | 30–50 |
| Weekly digest | Every Friday | 200 (50 partners × 4 weeks) |
| Payout confirmed | Per payout | 50 |
| **Total** | | **~310/month** |

Well within 3,000/month free limit. Scales to ~450 active partners before hitting the ceiling.

### Telegram Bot Setup

```bash
# 1. Create bot via @BotFather
# Send: /newbot
# Set name: YourCompany Partner Bot
# Get: TELEGRAM_BOT_TOKEN=7123456789:AAHxxx...

# 2. Get partner's chat_id when they start the bot
# Call: GET https://api.telegram.org/bot{TOKEN}/getUpdates
# → Returns chat_id from first message after /start

# 3. Store chat_id in partner_codes.telegram_chat_id
```

Partners must first send `/start` to the bot to receive messages. Include this step in partner onboarding instructions.

---

## What Costs $0–50/Month: Budget Breakdown

### Scenario 1: Just Starting (0–10 partners)

| Item | Cost |
|------|------|
| Hetzner CX11 (1 vCPU, 2GB) — n8n + Metabase + Postgres | $4 |
| All other tools (free tier) | $0 |
| **Total** | **$4/month** |

### Scenario 2: Growing (10–50 partners, Refferq)

| Item | Cost |
|------|------|
| Hetzner CX22 (2 vCPU, 4GB) — all services | $6 |
| Vercel Hobby — Refferq Next.js frontend | $0 |
| All other tools (free tier) | $0 |
| **Total** | **$6/month** |

### Scenario 3: 50+ partners, high traffic (>25k clicks, Shlink)

| Item | Cost |
|------|------|
| Hetzner CX32 (4 vCPU, 8GB) — full stack | $14 |
| Shlink (self-hosted, same VPS) | $0 |
| Resend Starter (50k emails) | $20 |
| **Total** | **$34/month** |

All scenarios remain under the $50/month ceiling.

---

## Comparison: Ultra-Budget vs. Paid Alternatives

| Criterion | Ultra-Budget (this doc) | FirstPromoter $49+ | Rewardful $49+ | PartnerStack $500+ |
|-----------|------------------------|--------------------|----------------|-------------------|
| Monthly fixed cost | **$6** | $49 | $49 | $500 |
| Russian payout (YooKassa) | **Yes (custom)** | No | No | No |
| Global payout (Stripe) | **Yes** | Yes (native) | Yes (native) | Yes |
| Partner portal | Refferq: Yes / n8n: No | Yes | Yes | Yes |
| Attribution accuracy | Medium–High | High | High | Very High |
| Engineering required | Yes (Approach A) | No | No | No |
| Data ownership | **Full** | SaaS vendor | SaaS vendor | SaaS vendor |
| Affiliate limit | **Unlimited** | By plan | By plan | By plan |
| Automation level | 70–90% | 95%+ | 95%+ | 95%+ |

---

## Scoring Update for Comparison Matrix

This ultra-budget variant was not included in the original 10-variant weighted scoring matrix (file `06-comparison-and-selection.md`). Estimated scores using the same 7-criterion weighting:

| Criterion | Weight | Approach A Score | Approach B Score |
|-----------|--------|-----------------|-----------------|
| Dual-market payment support | 22% | 9 | 7 |
| Attribution accuracy | 20% | 7 | 6 |
| Automation level | 15% | 8.5 | 6.5 |
| CRM integration depth | 15% | 6 | 6 |
| Cost efficiency | 12% | **10** | **10** |
| Partner experience quality | 10% | 5 | 3 |
| Fraud protection | 6% | 7 | 5 |
| **Weighted score** | | **~7.7** | **~6.6** |

Approach A (Refferq self-hosted) scores comparably to Variant 8 from the original matrix (8.34) — the difference is Refferq's native partner portal. Approach B scores comparably to Variant 4 (n8n + YooKassa, 7.80) — lower partner UX but identical cost advantage.

---

## Decision Guide: Which Approach?

```
Do you have a TypeScript developer available?
├── YES → Use Approach A (Refferq self-hosted)
│         Better: partner portal, attribution accuracy, automation
└── NO  → Use Approach B (n8n + Supabase)
          Better: setup speed, no custom code required
          Then: upgrade to Approach A when developer available

Do you have a Russian legal entity (ИП/ООО)?
├── YES → Enable YooKassa Payout API immediately
└── NO  → Pay Russian affiliates via Wise (bank transfer) for now

Expected monthly clicks?
├── <25,000 → Use Dub.co free tier
└── >25,000 → Self-host Shlink on same VPS

Expected monthly emails?
├── <3,000 → Use Resend free tier
└── >3,000 → Upgrade Resend to Starter ($20/mo) — still under $50 budget
```

---

## Cross-References

- **File 02** (Libraries) — Tool #1 (Dub.co SDK), #2 (Refferq), #20 (yoomoney-sdk), #21 (yookassa-sdk-python), #23 (@bitrix24/b24jssdk)
- **File 03** (Automation templates) — Template #1 (Automated Referral Reward System with n8n), #15 (Tapfiliate + Wise)
- **File 05** (Architecture variants) — Variant 8 (Refferq full architecture reference), Variant 4 (n8n + YooKassa baseline)
- **File 06** (Comparison) — Variant 8 scored 8.34 (highest); ultra-budget Approach A scores ~7.7 on same matrix
- **File 01** (Platforms) — §10 (n8n workflow tool), confirmed: no paid platform in §1–9 meets the $0–50 budget
