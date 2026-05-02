# Impl-1: Refferq Open-Source + Custom Payout Service

**Rank 1 selection** from comparison matrix. Score: 8.34/10.

## What This Builds

A self-hosted open-source referral platform with multi-market payout routing:
- **Refferq** (MIT license, Next.js 15 + PostgreSQL) — affiliate tracking, portal, REST API
- **Custom TypeScript payout service** — routes by affiliate currency
  - Stripe Connect → global USD/EUR affiliates
  - YooKassa → Russian RUB affiliates
  - Wise API → other international transfers
- **n8n** — CRM enrichment + notification layer
- **HubSpot + amoCRM** — dual CRM routing
- **Telegram Bot + Resend** — affiliate notifications (RU + EN)

Zero per-seat platform fees. Unlimited affiliates. Full data ownership.

## Architecture

```
Website
  └── Refferq tracking pixel / POST /api/conversions
        ↓
  PostgreSQL (Hetzner VPS)
  ├── affiliates table
  ├── conversions table
  ├── payouts table
  └── commissions table
        ↓
  Custom Payout Router (TypeScript)
  ├── currency = RUB  → YooKassa
  ├── currency = USD/EUR → Stripe Connect
  └── currency = other  → Wise API
        ↓
  n8n Notification Layer
  ├── New conversion → HubSpot (global) or amoCRM (RU) lead
  ├── Payout processed → Telegram DM (RU) or email (global)
  └── Weekly digest → Slack/Telegram
```

## Directory Structure

```
impl-1/
├── README.md
├── .env.example
├── docker-compose.yml              ← PostgreSQL + n8n
├── refferq/                        ← Refferq Next.js app (forked)
│   ├── package.json
│   ├── next.config.ts
│   ├── prisma/
│   │   └── schema.prisma
│   └── src/
│       ├── app/
│       │   ├── api/
│       │   │   ├── affiliates/
│       │   │   │   └── route.ts
│       │   │   ├── conversions/
│       │   │   │   └── route.ts
│       │   │   └── payouts/
│       │   │       └── route.ts
│       │   └── portal/
│       │       └── page.tsx
│       └── lib/
│           └── payout-router.ts    ← custom payout routing
├── payout-service/
│   ├── package.json
│   ├── src/
│   │   ├── index.ts                ← payout service entry
│   │   ├── router.ts               ← currency routing logic
│   │   ├── providers/
│   │   │   ├── stripe.ts           ← Stripe Connect integration
│   │   │   ├── yookassa.ts         ← YooKassa integration
│   │   │   └── wise.ts             ← Wise API integration
│   │   └── types.ts
│   └── tsconfig.json
├── n8n-workflows/
│   ├── wf-1-new-affiliate-crm.json     ← dual CRM routing
│   ├── wf-2-conversion-lead.json       ← conversion → CRM lead
│   └── wf-3-payout-notifications.json  ← payout notifications
├── scripts/
│   ├── setup.sh                        ← full infrastructure setup
│   ├── db-migrate.sh                   ← run Prisma migrations
│   ├── seed-test-data.ts               ← seed 5 test affiliates
│   └── test-payout.ts                  ← test each payment gateway
└── tracking/
    └── pixel.js                        ← browser-side tracking pixel
```

## Quick Start

```bash
# 1. Configure environment
cp .env.example .env
# Fill in: Stripe, YooKassa, Wise, HubSpot, amoCRM, Telegram keys

# 2. Start infrastructure
docker-compose up -d
# Starts PostgreSQL + n8n

# 3. Run database migrations
./scripts/db-migrate.sh

# 4. Start Refferq app
cd refferq && npm install && npm run dev

# 5. Start payout service
cd payout-service && npm install && npm run dev

# 6. Import n8n workflows
# Open http://localhost:5678 → import from n8n-workflows/

# 7. Seed test data
deno run -A scripts/seed-test-data.ts

# 8. Test payout routing
deno run -A scripts/test-payout.ts
```

## Phase Timeline

| Phase | Duration | Deliverable |
|-------|----------|-------------|
| 1. Infrastructure | Week 1–2 | Refferq running, DB migrated |
| 2. Core Platform | Week 2–3 | End-to-end: register → track → earn |
| 3. Payout Service | Week 3–5 | All 3 gateways tested (Stripe/YooKassa/Wise) |
| 4. n8n Notifications | Week 5–6 | CRM + Telegram + email live |
| 5. Partner Portal | Week 6–7 | Branded portal with 3 pilot partners |

## Cost

| Tool | Monthly Cost |
|------|-------------|
| Vercel (Pro) | $20 |
| Hetzner CX21 (PostgreSQL + n8n) | $10 |
| Stripe Connect | 1% + $0.25/payout |
| YooKassa | 0.3%/payout |
| Wise API | 0.41–0.9%/transfer |
| HubSpot Starter | $50 |
| amoCRM Base | $15 |
| **Total fixed** | **$35–45/month + tx fees** |

## Success Metrics

- **30-day**: First 10 affiliates onboarded (5 RU, 5 global)
- **90-day**: First payout in each currency (RUB + USD)
- **6-month**: Referral channel ≥10% of new customer acquisition
- **12-month**: Top 20% affiliates driving 80% of referrals (Pareto)

## Why Self-Hosted over SaaS

At 500 affiliates, SaaS alternatives cost $10K+/year in platform fees.
Refferq on Hetzner: $500/year. Data stays in your PostgreSQL.
