# Impl-3: n8n + YooKassa + amoCRM + Telegram Partner Channel

**Rank 3 — Variant 4 (Score: 7.80)**  
**Type:** Russian-market-first referral system — purpose-built for Russian B2B partners  
**Monthly Cost:** $20–40/month + 0.3% payout fee  
**Setup Time:** 3–5 weeks  
**Automation Level:** 90%

## Why This Architecture

The most complete Russian market referral architecture:
- **Telegram** as primary partner communication channel (dominant in Russian B2B)
- **amoCRM** as the Russian CRM standard for partner pipeline management
- **YooKassa** for ruble payouts to Russian bank cards
- **QR codes per partner** — unique for offline referral tracking at events
- **PostgreSQL** — full audit trail, custom leaderboard reporting

> Best choice when: primary partner audience is Russian-speaking + Russian legal entity (ИП/ООО) exists for YooKassa.
> If no Russian legal entity: use impl-2 (FirstPromoter + Make.com) instead.

## Architecture

```
Partner Signup (landing page: partner.example.ru/join)
    │
    ▼
WF-1: Partner Onboarding
    ├── Generate unique ref code: RU-{city}-{partner_id}
    ├── Generate QR code (node-qrcode)
    ├── amoCRM: create partner contact
    ├── PostgreSQL: insert partner record
    ├── Email: welcome + PDF kit + QR code
    └── Telegram Bot: welcome DM → add to @company_partners channel

Website visit with ?ref=RU-MSK-042
    │
    ▼
WF-2: Referral Conversion Handler
    ├── PostgreSQL: look up partner by ref code
    ├── amoCRM: create lead with "Источник: реферал"
    ├── PostgreSQL: log referral event
    └── Telegram Bot: DM to partner "Новый реферал от вас!"

amoCRM deal closed (webhook)
    │
    ▼
WF-3: Reward Fulfillment
    ├── Calculate commission (deal_value × 15%)
    ├── YooKassa: create payout to partner card
    ├── PostgreSQL: log payout
    └── Telegram: DM "Выплата ₽[amount] отправлена"

Monthly (1st of month)
    │
    ▼
WF-4: Leaderboard
    └── PostgreSQL: TOP 10 partners → Telegram channel post
```

## Directory Structure

```
impl-3/
├── n8n-workflows/
│   ├── wf-1-partner-onboarding.json    # Signup → amoCRM + QR + Telegram
│   ├── wf-2-referral-tracking.json     # ?ref= capture → amoCRM lead
│   ├── wf-3-reward-fulfillment.json    # Deal closed → YooKassa payout
│   └── wf-4-monthly-leaderboard.json   # TOP 10 partners → Telegram channel
├── schemas/
│   └── database.sql                    # PostgreSQL: partners, referrals, payouts
├── scripts/
│   ├── setup.sh                        # Automated setup script
│   └── test-workflows.sh               # End-to-end test script
├── landing-page/
│   ├── index.html                      # Partner signup form
│   ├── styles.css                      # Landing page styles
│   └── submit.js                       # Form → n8n webhook
├── telegram-bot/
│   └── bot-commands.md                 # Telegram bot /commands reference
├── .env.example
├── docker-compose.yml
└── README.md
```

## Setup

### Prerequisites

- Hetzner VPS CX21 ($10/month) or similar
- PostgreSQL (included in Docker Compose, or Supabase free tier)
- n8n (self-hosted)
- YooKassa merchant account (requires Russian ИП/ООО)
- amoCRM account
- Telegram bot (via @BotFather)
- Resend or Postmark account (email)

### Step 1: Infrastructure

```bash
# Clone and configure
cp .env.example .env
nano .env  # Fill in all values

# Start services
docker compose up -d

# Run database schema
docker exec -i referral_postgres psql -U postgres -d referral < schemas/database.sql
```

### Step 2: Telegram Bot Setup

```
1. Open @BotFather in Telegram
2. /newbot → set name + username
3. Copy token to TELEGRAM_BOT_TOKEN in .env
4. Create partner channel: @company_partners (private group)
5. Add bot as admin with post permissions
6. Get channel chat ID (send /getid in channel)
```

### Step 3: amoCRM Setup

```
1. Register at amocrm.ru
2. Create Custom Fields:
   - Ref Code (text field) on Contacts
   - Partner ID (text field) on Contacts
   - Referral Source (select field) on Leads: "Реферал"
   - Partner Ref Code (text field) on Leads
3. Create Webhook: Deals → Closed Won → POST to n8n webhook URL
4. Get API key from amoCRM → Profile → API
```

### Step 4: YooKassa Setup

```
1. Register at yookassa.ru (requires ИП/ООО)
2. Enable Payouts module (separate application required)
3. Get Shop ID and Secret Key
4. Configure allowed payout methods: bank_card
5. Test with ₽1 payout to your own card
```

### Step 5: n8n Workflows

```bash
# Access n8n at http://localhost:5678
# Import all 4 workflows from n8n-workflows/

# Configure credentials:
# - PostgreSQL connection
# - amoCRM API
# - YooKassa (HTTP Header: Shopid:SecretKey base64)
# - Telegram Bot
# - Resend/Postmark email
```

### Step 6: Deploy Landing Page

```bash
# Copy landing-page/ to your web server
# Configure CORS to allow form submission to n8n webhook
# Test form submission creates partner record
```

### Step 7: Website Integration

Add ref code capture to your website:

```html
<!-- Add to <head> of every page -->
<script>
(function() {
  const urlParams = new URLSearchParams(window.location.search);
  const refCode = urlParams.get('ref');
  if (refCode) {
    localStorage.setItem('ref_code', refCode);
    localStorage.setItem('ref_timestamp', Date.now().toString());
  }
})();
</script>
```

Add to your lead/signup form:

```html
<input type="hidden" name="ref_code" id="ref_code">
<script>
  document.getElementById('ref_code').value = localStorage.getItem('ref_code') || '';
</script>
```

Your form submission should POST to n8n WF-2 webhook with `ref_code` field.

## Commission Structure

| Tier | Referrals/Month | Commission | Payout Timing |
|------|---------------|-----------|--------------|
| Partner | 1–5 | 15% first year | On deal close |
| Silver | 6–15 | 17% first year | On deal close |
| Gold | 16+ | 20% first year | On deal close |

Commission is calculated on deal value at close. YooKassa payout is triggered automatically.

## PostgreSQL Schema

```sql
-- partners: one row per partner
-- referrals: one row per referred lead
-- payouts: audit trail of all YooKassa payouts
```

Full schema in `schemas/database.sql`.

## QR Codes

Each partner receives a unique QR code pointing to:
`https://yourcompany.ru/?ref=RU-MSK-042`

QR codes are generated via `node-qrcode` in WF-1 and emailed to the partner.
Partners use QR codes at:
- Business cards
- Event presentations
- Printed materials
- Webinar slides

## Telegram Bot Commands

Partners can interact with the bot:

| Command | Response |
|---------|---------|
| /stats | Their referral count + pending commissions |
| /qr | Download their QR code image |
| /link | Their unique referral link |
| /help | Command list |

## Cost Breakdown

| Tool | Purpose | Monthly Cost |
|------|---------|-------------|
| Hetzner CX11 VPS | n8n + PostgreSQL | $5 |
| amoCRM (Base) | Russian CRM | $15 |
| YooKassa | Ruble payouts | 0.3% per payout |
| PostgreSQL (on VPS) | Partner database | $0 |
| Telegram Bot | Partner community | Free |
| Resend (email) | Welcome sequences | $0–20 |
| **Total fixed** | | **$20–40/month** |

## Success Metrics

| Metric | 30-day | 90-day | 6-month |
|--------|--------|--------|---------|
| Partners onboarded | 10 | 30 | 100 |
| Active referrers (1+ referral) | 3 | 10 | 40 |
| Referrals generated | 5 | 30 | 200 |
| Payouts processed | 1 | 5 | 30 |
| Referral channel % of new deals | 2% | 8% | 15% |
