# Referral Programs — 10 Architecture Variants

**Context:** B2B marketing analytics company, Russian + global markets  
**Date:** April 2026  
**Scope:** Fully automated B2B referral and partner programs for acquiring new customers through existing clients and partners

---

## Variant 1: Minimal — Manual Referral with CRM Tracking

### Description
The simplest viable referral program. Uses CRM deal tagging to track referrals, with manual review requests sent at the 90-day customer milestone. No dedicated referral platform — just CRM + email + a coupon code system.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│  CRM (HubSpot or amoCRM)                                        │
│                                                                 │
│  Contact Property: "referral_source" = [referrer contact ID]    │
│  Deal Property: "deal_source" = "referral" / organic / paid     │
│  Pipeline Stage: "90-day success milestone" trigger             │
│                                                                 │
│  MANUAL WORKFLOW (human-executed):                               │
│                                                                 │
│  1. Deal closes → sales rep tags "deal_source = referral"       │
│       + links to referrer contact record                        │
│                                                                 │
│  2. 90 days post-close → calendar reminder fires               │
│       → Sales rep sends manual email:                           │
│       "Hi [Name], you're crushing it with [metric]!             │
│        Know anyone else who'd benefit? Here's your link."       │
│                                                                 │
│  3. Referral arrives → sales rep tags source in CRM             │
│                                                                 │
│  4. Referral closes → manual reward:                            │
│       → Apply 1-month credit to referrer's account             │
│       → Log in Sheets: referrer, referred, deal value, reward   │
└─────────────────────────────────────────────────────────────────┘
                    │
                    ▼
             Google Sheets
             (referral log + rewards ledger)
```

### Technology Stack
- HubSpot CRM (Starter, $50/month) or amoCRM (Russian market, $15–50/month)
- Google Sheets (referral tracking ledger)
- Gmail (manual referral request emails)
- Google Calendar (milestone reminders)

### Data Flow
1. Deal closes → sales rep records referral source in CRM properties
2. 90-day calendar reminder → sales rep sends personalized referral request email
3. Referral lead arrives → sales rep links to referring contact in CRM
4. Referral converts → sales rep logs reward in Sheets + manually applies credit
5. Monthly: Sheets reviewed for open rewards, total referral pipeline value

### Automation Level
- **Referral tracking:** 20% (CRM tagging, manual)
- **Referral requests:** 0% (manual)
- **Reward fulfillment:** 0% (manual)
- **Reporting:** 30% (Sheets manual updates)
- **Overall: ~12% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| HubSpot Starter | $50 |
| Google Sheets | Free |
| **Total** | **$50/month** |

### Complexity
- **Setup time:** 1 day (CRM property configuration + Sheets template)
- **Difficulty:** Very Low
- **Maintenance:** 2–3 hours/week (manual execution)

### Pros
- Zero dedicated referral platform cost
- Full control over every touchpoint
- Maximum personalization (human-written outreach)
- Good for validating whether referral channel works before investing
- Works well for high-ACV B2B deals where relationships matter

### Cons
- Highly time-intensive (3+ hours/week)
- Referral requests depend on sales rep memory/discipline
- No systematic tracking — referrals are likely missed
- No partner portal for advocates to track their referrals
- No automation = poor scale

### Best Suited For
Early-stage B2B companies, <50 customers, validating referral channel hypothesis, $0 referral tooling budget, high-ACV sales cycle (>$10K deals) where personalization is essential.

---

## Variant 2: Starter — n8n Automated Referral Request + Coupon System

### Description
Automate the referral request timing and coupon generation using n8n. CRM webhook triggers a 90-day delayed referral request email with a unique tracking code. Coupon generation is automated with fraud protection (email verification). Uses Google Sheets as the referral database.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│  n8n REFERRAL AUTOMATION WORKFLOWS                              │
│                                                                 │
│  WF-1: Referral Request Sequence                                │
│                                                                 │
│  [CRM Webhook: "Deal Stage = Closed Won"]                       │
│       │                                                         │
│  [Wait 90 days]  ← milestone: first success achieved           │
│       │                                                         │
│  [Generate unique referral code: REF-{customer_id}-{timestamp}] │
│       │                                                         │
│  [Gmail: Send referral invitation email]                        │
│  "Hi [Name], you've achieved [metric] — would you refer us?"   │
│  "Your code: REF-ACME-0421 | Reward: 1 month free"             │
│       │                                                         │
│  [Google Sheets: Log referral code + customer]                  │
│                                                                 │
│  WF-2: Referral Conversion Handler (Webhook from website)       │
│                                                                 │
│  [Webhook: New signup with referral_code parameter]             │
│       │                                                         │
│  [Email Verification Node: check domain + MX record]            │
│       │                                                         │
│  [Sheets: Look up referral code → get referrer customer ID]     │
│       │                                                         │
│  [Duplicate Check: has this email been referred before?]        │
│       │                                                         │
│  [Sheets: Log new referral: referee email, code, timestamp]     │
│       │                                                         │
│  [Gmail: Send coupon to referee "Your friend gave you 20% off"] │
│       │                                                         │
│  [CRM API: Create new lead with source=referral + referrer_id]  │
│       │                                                         │
│  [Slack: "#referrals — New referral from [Customer]!"]          │
└─────────────────────────────────────────────────────────────────┘
         │
         ▼
  [WF-3: Reward Fulfillment — when referral deal closes]
  [CRM Webhook: referred deal "Closed Won"]
       │
  [Sheets: Find referrer by referral code]
       │
  [CRM API: Apply 1-month credit to referrer account]
       │
  [Gmail: "Your referral reward: 1 month free has been applied!"]
       │
  [Slack: "#referrals — Reward issued to [Customer]"]
```

### Technology Stack
- n8n (self-hosted or cloud)
- HubSpot or amoCRM (CRM, webhook source)
- Google Sheets (referral code database + ledger)
- Gmail (referral request + coupon emails)
- Slack (team notifications)
- Email verification service (VerifiEmail or abstract API)

### Data Flow
1. Deal closes in CRM → webhook fires to n8n
2. n8n waits 90 days → generates unique referral code → logs to Sheets
3. n8n sends referral request email to customer with their unique code
4. New visitor signs up with code → n8n handles: validate → deduplicate → log → send coupon to referee → create CRM lead → alert Slack
5. Referred deal closes → n8n auto-applies reward to referrer account + sends notification

### Automation Level
- **Referral requests:** 90% (auto-triggered at 90-day milestone)
- **Code generation:** 100%
- **Lead creation from referral:** 90%
- **Reward fulfillment:** 70% (auto-credit via CRM API; some manual for complex rewards)
- **Fraud protection:** 80% (email verification + deduplication)
- **Overall: ~86% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| n8n cloud | $20 |
| Email verification API (1000 checks) | $5–10 |
| HubSpot Starter | $50 |
| **Total** | **$75–80/month** |

### Complexity
- **Setup time:** 2–3 days (import template + configure credentials)
- **Difficulty:** Low-Medium — template available on n8n marketplace
- **Maintenance:** 1 hour/week

### Pros
- 90-day trigger ensures referral ask at peak customer satisfaction
- Fraud protection built in (email verification + deduplication)
- Full audit trail in Google Sheets
- Reward fulfillment automated on deal close
- No dedicated referral platform subscription

### Cons
- No partner portal for customers to track their referrals/rewards
- Coupon system is basic (code-based, not tracked per click)
- No automated re-engagement for inactive referrers
- Yandex.Metrica / Russian market tracking requires additional setup
- Google Sheets does not scale well beyond 5,000 referrals

### Best Suited For
B2B companies with 50–500 customers, small engineering team, $50–100K ARR, wanting to test referral automation before committing to a dedicated platform.

---

## Variant 3: Intermediate — Rewardful + Stripe Automated SaaS Referral

### Description
Purpose-built for SaaS with Stripe billing. Rewardful integrates directly with Stripe to automatically calculate commissions on all billing events (upgrades, downgrades, renewals, refunds) and provides an affiliate dashboard. 15-minute setup.

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│  REWARDFUL PLATFORM                                              │
│                                                                  │
│  Setup (one-time, 15 minutes):                                   │
│  → Install Rewardful JavaScript snippet on website               │
│  → Connect Stripe account (verified Stripe partner)             │
│  → Define reward: 20% commission / 1-month credit per referral  │
│  → Configure: referral cookie duration (90 days)                 │
│                                                                  │
│  Automated Operations:                                           │
│                                                                  │
│  New Referral Attribution:                                       │
│  Visitor clicks affiliate link → cookie set (90 days)           │
│       │                                                          │
│  Visitor signs up + starts Stripe subscription                   │
│       │                                                          │
│  Rewardful → reads Stripe customer metadata                      │
│  → Links to affiliate record automatically                       │
│  → Calculates commission based on subscription amount            │
│                                                                  │
│  Billing Event Handling (fully automated):                       │
│  ├── Subscription starts → commission created                    │
│  ├── Upgrade → commission adjusted upward                        │
│  ├── Downgrade → commission adjusted downward                    │
│  ├── Cancellation → commission voided                            │
│  └── Refund → commission reversed                                │
│                                                                  │
│  Payout Processing:                                              │
│  → Monthly: all eligible commissions → PayPal or bank transfer  │
│  → Self-referral detection: automatic blocking                   │
│  → Fraud detection: duplicate account detection                  │
│                                                                  │
│  Affiliate Portal (self-service):                                │
│  → Affiliates see: clicks, conversions, earnings, payout history │
│  → Affiliates generate their own links                           │
└──────────────────────────────────────────────────────────────────┘
         │ (for CRM enrichment + additional automation)
         ▼
┌──────────────────────────────────────────────────────────────────┐
│  n8n BRIDGE (optional enhancement)                               │
│                                                                  │
│  Rewardful webhook → new affiliate signs up                      │
│  → HubSpot: create partner contact                               │
│  → Gmail: send personalized welcome + resource kit               │
│  → Slack: "New affiliate: [name]"                                │
│                                                                  │
│  Rewardful webhook → new referral conversion                     │
│  → HubSpot: tag lead as "referral" + link to affiliate           │
│  → Slack: "New referral lead from [Affiliate]"                   │
└──────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- Rewardful ($49–149/month) — affiliate tracking + commission management
- Stripe (billing infrastructure — required by Rewardful)
- n8n (optional CRM enrichment bridge)
- HubSpot (CRM, lead tagging)
- PayPal or Stripe payouts (via Rewardful)

### Data Flow
1. Affiliate gets unique link from Rewardful portal
2. Referred visitor clicks → cookie set (90 days)
3. Visitor signs up + subscribes via Stripe
4. Rewardful automatically attributes to affiliate via Stripe metadata
5. Commission calculated immediately based on subscription tier
6. Rewardful handles all Stripe billing events (upgrades/cancellations) automatically
7. Monthly: Rewardful calculates all eligible commissions → generates PayPal payout batch
8. Optional: n8n bridge fires on webhooks → enriches HubSpot + sends Slack alerts

### Automation Level
- **Attribution:** 100%
- **Commission calculation:** 100%
- **Billing event handling:** 100%
- **Payout processing:** 90% (one-click PayPal batch)
- **Affiliate portal:** 100% (self-service)
- **CRM enrichment:** 80% (with n8n bridge)
- **Overall: ~95% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Rewardful (Essential) | $49 |
| n8n cloud (bridge) | $20 |
| HubSpot Starter | $50 |
| **Total** | **$119/month** |

### Complexity
- **Setup time:** 1–2 days (Rewardful + Stripe connection + n8n bridge)
- **Difficulty:** Low — 15-minute core setup; n8n bridge adds 2–4 hours
- **Maintenance:** 30 min/month (review payout batch)

### Pros
- Truly automated commission management — handles all Stripe billing events
- No manual commission calculation — eliminates errors
- Affiliate self-service portal (no support tickets for link requests)
- 15-minute core setup
- Self-referral + fraud detection built in

### Cons
- Stripe only (no alternative payment processors)
- No Russian payment infrastructure (YooKassa, Tinkoff, Robokassa)
- No multi-tier referral structure (standard plan is flat commission)
- No native CRM integration (requires n8n bridge)

### Best Suited For
SaaS B2B companies with Stripe billing, global market (USD/EUR), 50–2000 affiliates/partners, $100K–$2M ARR.

---

## Variant 4: Russian-Market-First — n8n + YooKassa + amoCRM + Telegram Partner Channel

### Description
Custom-built referral system optimized for the Russian market. YooKassa handles ruble payouts to Russian affiliates; amoCRM tracks referral pipeline; Telegram channel serves as the partner community hub. n8n orchestrates everything.

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│  PARTNER PORTAL (simple landing page)                            │
│                                                                  │
│  partner.example.ru/join                                         │
│  → Form: name, email, phone, company, Telegram username          │
│  → Generates unique ref code: RU-{city}-{id}                    │
│  → Submits to n8n webhook                                        │
└──────────────────────────────────────────────────────────────────┘
                    │ webhook
                    ▼
┌──────────────────────────────────────────────────────────────────┐
│  n8n REFERRAL ENGINE (self-hosted)                               │
│                                                                  │
│  WF-1: Partner Onboarding                                        │
│  [Webhook: new partner signup]                                   │
│       │                                                          │
│  [Generate unique referral code + QR code (node-qrcode)]         │
│       │                                                          │
│  [amoCRM API: Create contact with tag "Партнер" + ref code]      │
│       │                                                          │
│  [Gmail: Welcome email (RU) with PDF partner kit]               │
│  [Telegram Bot: "Добро пожаловать в партнерский канал!"]        │
│  [Telegram: Add user to @example_partners channel]              │
│       │                                                          │
│  [PostgreSQL: Insert partner record]                             │
│                                                                  │
│  WF-2: Referral Conversion Handler                               │
│  [Webhook: new lead with ?ref=RU-XXX-YYY]                        │
│       │                                                          │
│  [PostgreSQL: Look up partner by ref code]                       │
│       │                                                          │
│  [amoCRM: Create lead with "Источник: реферал" + partner_id]     │
│       │                                                          │
│  [Telegram Bot: DM to partner "Новый реферал от вас!"]          │
│                                                                  │
│  WF-3: Reward Fulfillment (on deal close)                        │
│  [amoCRM webhook: deal closed]                                   │
│       │                                                          │
│  [Calculate commission: deal_value × 15%]                        │
│       │                                                          │
│  [YooKassa API: Create payout to partner's card/account]         │
│       │                                                          │
│  [Telegram Bot: DM to partner "Выплата ₽[amount] получена!"]    │
│       │                                                          │
│  [PostgreSQL: Log payout record]                                 │
└──────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- **Orchestration:** n8n (self-hosted on VPS)
- **CRM:** amoCRM (Russian-native, widely used)
- **Payments:** YooKassa SDK (yookassa-sdk-python) for ruble payouts
- **Database:** PostgreSQL (partner records, referral log, payout ledger)
- **Communication:** Telegram Bot API (partner channel + DM notifications)
- **QR codes:** node-qrcode (unique QR per partner)
- **Email:** Resend or Postmark (Russian-language email sequences)

### Data Flow
1. Partner fills signup form → n8n creates amoCRM contact + PostgreSQL partner record + generates QR code
2. Partner gets welcome email (Russian) + Telegram channel invite + personal referral link
3. Referred visitor uses partner's link or QR → ?ref parameter captured in landing page → n8n webhook fired
4. amoCRM lead created with referral source + partner ID
5. Deal closes in amoCRM → n8n calculates commission → YooKassa payout created to partner
6. Partner receives Telegram DM: commission amount + new balance
7. Monthly: n8n generates Telegram channel message with top partners leaderboard

### Automation Level
- **Partner onboarding:** 90%
- **Referral attribution:** 85%
- **Commission calculation:** 95%
- **Payout (YooKassa):** 85%
- **Partner notifications:** 95%
- **Overall: ~90% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| n8n self-hosted (VPS Hetzner CX11) | $5 |
| amoCRM (Base) | $15 |
| YooKassa (0.3% per transaction) | ~$30–100 |
| PostgreSQL (free tier or VPS) | $0–15 |
| Telegram Bot | Free |
| **Total** | **$50–135/month + 0.3% payout fee** |

### Complexity
- **Setup time:** 3–5 weeks (partner portal page + n8n workflows + YooKassa setup)
- **Difficulty:** Medium-High — requires some engineering (PostgreSQL + API integrations)
- **Maintenance:** 2 hours/week

### Pros
- Full Russian market stack (amoCRM + YooKassa + Telegram)
- Ruble payouts directly to Russian bank cards/accounts
- Telegram is the dominant partner communication channel in Russia
- QR codes for offline referral tracking (business cards, events)
- PostgreSQL provides full audit trail + custom reporting

### Cons
- Engineering effort required for initial setup
- No partner self-service portal (Telegram DMs are primary channel)
- YooKassa requires legal entity registration in Russia (ИП/ООО)
- No multi-tier commission structure without additional custom code

### Best Suited For
Russian B2B companies, ruble payments required, existing Telegram presence, 10–200 active partners, amoCRM as primary CRM.

---

## Variant 5: B2B SaaS Platform — Cello + HubSpot + Automated Onboarding

### Description
Deploy Cello (purpose-built for B2B SaaS user-led growth) with HubSpot integration. Referral widget is embedded in the product UI — activated at the moment of product success (e.g., first dashboard created). Automated onboarding sequence drives partner activation.

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│  PRODUCT (In-App)                                                │
│                                                                  │
│  Trigger: User creates first analytics dashboard                 │
│       │                                                          │
│  Cello Widget: in-product referral prompt appears                │
│  "You've built your first dashboard! Share [product] with your  │
│   team and earn 1 free month for each referral who subscribes." │
│       │                                                          │
│  User clicks → Cello generates personal referral link           │
│  Options: copy link / share via email / WhatsApp / Telegram     │
└─────────────────────────────────────────────────────────────────┘
                    │
                    ▼
┌──────────────────────────────────────────────────────────────────┐
│  CELLO PLATFORM                                                  │
│                                                                  │
│  Attribution Engine:                                             │
│  Referred visitor → tracked across sessions (90-day cookie)      │
│  Signs up → linked to referrer account automatically            │
│  Converts to paid → triggers reward chain                        │
│                                                                  │
│  Reward Engine:                                                  │
│  Referrer reward: 1 month free credit (applied to account)       │
│  Referee reward: 20% discount for first 3 months                │
│  GDPR + CCPA compliant (auto-applied)                            │
│  Fraud detection: auto-flags self-referrals + suspicious patterns│
│                                                                  │
│  Payout: PayPal or Venmo (automated monthly)                    │
└──────────────────────────────────────────────────────────────────┘
                    │ Cello → HubSpot native integration
                    ▼
┌──────────────────────────────────────────────────────────────────┐
│  HubSpot CRM AUTOMATION                                          │
│                                                                  │
│  Cello event: "new referral conversion" → HubSpot contact update │
│  → Tag: "referral_source: [referrer_id]"                        │
│  → Enroll in "Referred Lead Onboarding" sequence                │
│                                                                  │
│  HubSpot Sequence: Referred Partner Activation (automated):      │
│  Day 0: Welcome + product setup guide                            │
│  Day 3: "Have you shared with a colleague yet?" nudge            │
│  Day 14: "Your first referral is halfway there" update           │
│  Day 30: Milestone reward notification                           │
│  Day 90: Re-engagement for inactive referrers                    │
└──────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- Cello ($0–350/month depending on referral ARR) — in-product referral platform
- HubSpot (CRM + email sequences) — native Cello integration
- Stripe or Paddle (billing, required by Cello)
- PayPal / Venmo (automated payouts via Cello)

### Data Flow
1. User achieves "first dashboard" milestone → Cello widget fires in product
2. User shares referral link
3. Referred visitor signs up → Cello attributes to referrer (90-day cookie)
4. Referred user converts to paid → Cello applies rewards automatically
5. Cello syncs event to HubSpot → contact tagged + enrolled in email sequence
6. HubSpot sequence nurtures referrer with milestone updates + activation nudges
7. Monthly: Cello auto-calculates all commissions → PayPal payout batch

### Automation Level
- **In-product widget display:** 100% (event-triggered)
- **Attribution:** 100%
- **Reward fulfillment:** 95%
- **Compliance (GDPR/CCPA):** 100% (automated)
- **Partner activation sequence:** 90% (HubSpot automated)
- **Overall: ~97% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Cello (Free until $5K referral ARR) | $0–350 |
| HubSpot Starter | $50 |
| **Total** | **$50–400/month** |

### Complexity
- **Setup time:** 1–2 weeks (Cello JS integration + HubSpot sequence setup)
- **Difficulty:** Low-Medium — JS snippet + HubSpot workflow configuration
- **Maintenance:** 30 min/week (review Cello dashboard)

### Pros
- In-product widget = highest conversion rate (Dropbox model)
- Timing is optimal: triggered at "peak excitement" moment
- Highest automation level of all variants
- GDPR/CCPA compliance automated
- Works for global market (USD/EUR payouts)

### Cons
- Requires product engineering (JS integration in app)
- Cello pricing scales with referral revenue (gets expensive at scale)
- Stripe/Paddle required (no Russian payment infrastructure)
- No Russian market support (ruble payouts, Russian CRMs)

### Best Suited For
B2B SaaS companies with product-led growth motion, existing Stripe/Paddle + HubSpot stack, global market, $0–$1M referral ARR stage.

---

## Variant 6: Partner Program — PartnerStack + Salesforce Enterprise

### Description
Enterprise-grade B2B partner program using PartnerStack as the partner management platform with Salesforce integration for pipeline attribution. Covers the full partner lifecycle: recruitment, onboarding, activation, commission, and payout across 100K+ active PartnerStack partners.

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│  PARTNERSTACK MARKETPLACE                                        │
│  (100K+ active B2B partners)                                     │
│                                                                  │
│  Inbound: Partners discover your program in marketplace          │
│  Apply → PartnerStack reviews against your criteria              │
│  → Auto-approved if criteria met, else manual review             │
│  → Auto-onboarding: account setup, resources, link generation    │
└──────────────────────────────────────────────────────────────────┘
                    │ PartnerStack → Salesforce connector
                    ▼
┌──────────────────────────────────────────────────────────────────┐
│  SALESFORCE CRM                                                  │
│                                                                  │
│  Partner as Account record → related Contacts, Opportunities     │
│  Attribution: Opportunity source = "partnerstack_partner_id"     │
│  Commission tiers auto-set based on partner tier in PartnerStack │
│                                                                  │
│  Lead Routing:                                                   │
│  PartnerStack referral lead → Salesforce Lead created           │
│  → Assignment rule: route to sales rep + partner account        │
│  → Partner notified: "Your referral has been received"          │
└──────────────────────────────────────────────────────────────────┘
                    │
                    ▼
┌──────────────────────────────────────────────────────────────────┐
│  PARTNERSTACK AUTOMATION                                         │
│                                                                  │
│  Commission Engine (fully automated):                            │
│  ├── Deal closes in Salesforce → webhook to PartnerStack         │
│  ├── Commission calculated (tiered: Bronze 10% / Silver 15% / Gold 20%)
│  ├── Monthly invoice generated per partner                       │
│  └── Payout in 100+ currencies (global)                         │
│                                                                  │
│  Partner Engagement (automated):                                 │
│  ├── Inactivity trigger: 30 days no referral → nurture email    │
│  ├── Milestone: first referral converted → celebration email    │
│  ├── Monthly newsletter: product updates + commission summary   │
│  └── Tier promotion: auto-upgrade when thresholds met           │
│                                                                  │
│  AI Partner Recommendations (PartnerStack AI):                   │
│  → Identifies highest-potential partners to activate             │
│  → Suggests outreach topics based on partner profile            │
└──────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- PartnerStack ($6,000+/year) — enterprise partner management platform
- Salesforce CRM (Enterprise) — with PartnerStack native connector
- PartnerStack Marketplace (100K+ partners, built-in)
- Email (PartnerStack native automation)
- Payouts in 100+ currencies (PartnerStack native)

### Data Flow
1. Partner applies via PartnerStack marketplace → auto-reviewed → onboarded
2. Partner generates referral link from PartnerStack portal
3. Referred lead → PartnerStack creates Salesforce Lead automatically
4. Salesforce sales rep works the deal → closes Won → webhook to PartnerStack
5. PartnerStack calculates commission (tier-based) → monthly invoice → payout in partner's currency
6. PartnerStack AI monitors partner activity → triggers engagement sequences for inactive partners
7. Monthly: PartnerStack report → Salesforce pipeline attribution → revenue from partner channel

### Automation Level
- **Partner recruitment:** 70% (marketplace inbound + auto-screening)
- **Partner onboarding:** 90%
- **Commission calculation:** 100%
- **Payout:** 90%
- **Partner engagement sequences:** 85%
- **Salesforce integration:** 95%
- **Overall: ~88% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| PartnerStack | $500+ |
| Salesforce Enterprise | $300–500/user |
| **Total** | **$800–1500+/month** |

### Complexity
- **Setup time:** 4–8 weeks (Salesforce integration + program design + tier structure)
- **Difficulty:** High — requires Salesforce admin + PartnerStack specialist
- **Maintenance:** 5–10 hours/week (partner management team needed)

### Pros
- Access to 100K+ pre-qualified B2B partners (immediate partner pool)
- Only platform designed specifically for B2B SaaS partner management
- Salesforce native integration = perfect pipeline attribution
- Multi-tier commissions drive partner upgrade behavior
- Global payout in 100+ currencies

### Cons
- $6,000+/year minimum — only justified at $500K+ partner-driven revenue
- Requires dedicated partner program manager
- No Russian market support (no YooKassa/Tinkoff payouts)
- Complex implementation

### Best Suited For
Enterprise B2B SaaS companies, $5M+ ARR, existing Salesforce investment, dedicated partnership team, global market.

---

## Variant 7: Affiliate-Focused — FirstPromoter + Make.com + Multi-CRM Bridge

### Description
FirstPromoter handles affiliate and referral tracking with automatic commission adjustments for all billing events. Make.com provides a no-code bridge to HubSpot (global) and amoCRM (Russian market). Supports both global and Russian affiliate audiences.

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│  FIRSTPROMOTER PLATFORM                                          │
│                                                                  │
│  Tracking (18 data points per conversion):                       │
│  ├── Click attribution (cookie + fingerprint)                    │
│  ├── Email matching (for referred signups without cookie)        │
│  ├── Stripe/Paddle/Chargebee event handling                      │
│  └── Offline conversion import (for deals closed manually)      │
│                                                                  │
│  Commission Rules:                                               │
│  ├── Stripe subscription starts: 20% first-year commission       │
│  ├── Upgrade: commission increases automatically                 │
│  ├── Downgrade: commission decreases automatically               │
│  ├── Cancellation: commission stops (no clawback)               │
│  └── Refund: commission reversed                                 │
│                                                                  │
│  Affiliate Dashboard (self-service):                             │
│  ├── Generate personal links + custom promo codes               │
│  ├── View clicks, conversions, earnings in real-time            │
│  ├── Request payout (PayPal or Stripe auto)                     │
│  └── Access marketing materials                                  │
│                                                                  │
│  Anti-Fraud:                                                     │
│  └── Self-referral detection (same IP, device, email patterns)  │
└──────────────────────────────────────────────────────────────────┘
                    │ Webhook events
                    ▼
┌──────────────────────────────────────────────────────────────────┐
│  MAKE.COM BRIDGE (no-code)                                       │
│                                                                  │
│  Scenario 1: New affiliate → dual CRM routing                   │
│  FirstPromoter webhook → affiliate created                       │
│  ├── IF country = RU → amoCRM: create partner contact (RU)      │
│  └── IF country != RU → HubSpot: create partner contact (global) │
│                                                                  │
│  Scenario 2: New referral conversion → CRM lead creation        │
│  FirstPromoter webhook → new conversion                          │
│  ├── HubSpot: create lead (referral source + affiliate_id)       │
│  └── amoCRM: create lead (referral source + affiliate_id)        │
│  → Slack: "#affiliates — New referral from [Affiliate]"         │
│                                                                  │
│  Scenario 3: Reward fulfillment (Russian affiliates)             │
│  FirstPromoter webhook → payout approved                         │
│  IF affiliate is Russian → YooKassa: initiate ruble payout       │
│  → amoCRM: log payout event                                      │
│  → Telegram: DM affiliate "Выплата ₽[amount] одобрена"          │
└──────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- FirstPromoter ($49–149/month) — affiliate tracking platform
- Make.com ($16–29/month) — no-code automation bridge
- HubSpot (global CRM)
- amoCRM (Russian market CRM)
- YooKassa (Russian ruble payouts, via Make.com HTTP module)
- Telegram Bot API (Russian affiliate communications)
- PayPal/Stripe (global payouts, via FirstPromoter native)
- Slack (team notifications)

### Data Flow
1. New affiliate signs up in FirstPromoter → Make.com routes to HubSpot or amoCRM based on country
2. Affiliate shares their unique link + promo code
3. Referred visitor converts → FirstPromoter tracks via cookie/email matching
4. Stripe billing event → FirstPromoter auto-adjusts commission
5. Make.com: new conversion → creates lead in appropriate CRM
6. Payout request by affiliate → FirstPromoter approves → Make.com routes: Russian affiliates get YooKassa payout; others get PayPal via FirstPromoter
7. Make.com Telegram DM notifies Russian affiliates of payouts in Russian

### Automation Level
- **Attribution:** 95%
- **Commission calculation:** 100%
- **CRM routing (RU vs. global):** 90%
- **Russian payouts (YooKassa):** 80%
- **Global payouts (PayPal/Stripe):** 90%
- **Overall: ~91% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| FirstPromoter (Business) | $99 |
| Make.com (Pro) | $29 |
| HubSpot Starter | $50 |
| amoCRM (Base) | $15 |
| YooKassa (0.3% per transaction) | ~$20–50 |
| **Total** | **$213–243/month + 0.3% fee** |

### Complexity
- **Setup time:** 1–2 weeks
- **Difficulty:** Medium — FirstPromoter setup + Make.com scenarios + YooKassa integration
- **Maintenance:** 1–2 hours/week

### Pros
- Only non-custom architecture supporting both Russian (YooKassa) and global (PayPal) payouts
- 18 tracking data points — most comprehensive attribution available
- Make.com no-code bridge requires no engineering
- Self-referral detection built in
- FirstPromoter is trusted by 1800+ SaaS companies

### Cons
- Two CRM systems to maintain (HubSpot + amoCRM)
- YooKassa payout via Make.com is custom (not native FirstPromoter)
- No in-product widget (unlike Cello)
- No built-in partner marketplace (unlike PartnerStack)

### Best Suited For
B2B companies serving both Russian and global affiliates, $50–500K ARR, non-technical marketing team comfortable with Make.com, wanting the best cross-market payout coverage.

---

## Variant 8: Open-Source Self-Hosted — Refferq + Custom Payout Service

### Description
Deploy Refferq (open-source TypeScript, MIT license) as a self-hosted affiliate management system. Add a custom payout service using Stripe Connect (global) and YooKassa (Russian). Full ownership, no per-transaction fees, unlimited affiliates.

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│  REFFERQ (self-hosted, Next.js 15, PostgreSQL)                   │
│  https://github.com/Refferq/Refferq                              │
│                                                                  │
│  38+ REST API endpoints:                                         │
│  POST /api/affiliates → create affiliate                         │
│  POST /api/conversions → register conversion event              │
│  GET  /api/affiliates/:id/earnings → earnings per affiliate      │
│  POST /api/payouts → trigger payout                             │
│  GET  /api/analytics → real-time dashboard data                 │
│  POST /api/webhooks → configure webhook subscriptions           │
│  ...and 32 more endpoints                                        │
│                                                                  │
│  Features:                                                       │
│  ├── Real-time click + conversion monitoring                    │
│  ├── 12 webhook event types (HMAC-SHA256 security)              │
│  ├── Flexible commission rules                                   │
│  ├── Affiliate self-service portal                              │
│  ├── Bank CSV export for payouts                                │
│  └── Stripe Connect integration                                  │
└──────────────────────────────────────────────────────────────────┘
                    │ webhooks
                    ▼
┌──────────────────────────────────────────────────────────────────┐
│  PAYOUT SERVICE (custom TypeScript, VPS)                         │
│                                                                  │
│  On payout request approved:                                     │
│  IF affiliate.currency = USD/EUR → Stripe Connect transfer       │
│  IF affiliate.currency = RUB → YooKassa payout API               │
│  IF affiliate.currency = OTHER → Wise API (global transfers)     │
│                                                                  │
│  Payout ledger logged to PostgreSQL                              │
└──────────────────────────────────────────────────────────────────┘
                    │ events → n8n
                    ▼
┌──────────────────────────────────────────────────────────────────┐
│  n8n NOTIFICATION LAYER                                          │
│                                                                  │
│  Refferq webhook → new_conversion                               │
│  → HubSpot / amoCRM: create/update lead                         │
│  → Slack: "#affiliates — New conversion!"                       │
│                                                                  │
│  Refferq webhook → payout_processed                             │
│  → Email: "Your payout has been sent: [amount]"                 │
│  → Telegram (RU affiliates): "Выплата отправлена: ₽[amount]"   │
└──────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- **Platform:** Refferq (open source, MIT, TypeScript, Next.js 15, PostgreSQL)
- **Hosting:** Vercel (Next.js frontend) + VPS (PostgreSQL)
- **Global payouts:** Stripe Connect (`stripe-node`, 9K+ GitHub stars)
- **Russian payouts:** YooKassa SDK (`yookassa-sdk-python`)
- **International payouts:** Wise Platform API
- **Notifications:** n8n + Telegram Bot + Resend (email)
- **CRM:** HubSpot API + amoCRM API (via n8n)

### Data Flow
1. Affiliate registers → Refferq creates account + affiliate link + portal access
2. Referred visitor clicks link → cookie set → tracked across sessions
3. Conversion event fires from website → `POST /api/conversions` to Refferq API
4. Refferq calculates commission, updates affiliate earnings in real-time
5. Affiliate requests payout from portal → triggers Refferq payout webhook
6. Custom payout service: routes to Stripe Connect / YooKassa / Wise based on affiliate currency
7. n8n fires: CRM update + Slack alert + email/Telegram to affiliate

### Automation Level
- **Attribution:** 95%
- **Commission calculation:** 100%
- **Payout routing:** 90%
- **CRM enrichment:** 85%
- **Notifications:** 95%
- **Overall: ~93% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| VPS (Hetzner CX21 — PostgreSQL) | $10 |
| Vercel (Next.js) | $20 |
| Stripe Connect fees (1% + $0.25/payout) | Variable |
| YooKassa (0.3% per payout) | Variable |
| n8n self-hosted | $5 |
| **Total fixed** | **$35/month + transaction fees** |

### Complexity
- **Setup time:** 4–8 weeks
- **Difficulty:** High — requires TypeScript/Next.js engineer + database setup + payment gateway integrations
- **Maintenance:** 3–5 hours/week

### Pros
- Zero platform fees (only payment gateway transaction fees)
- Full data ownership (PostgreSQL on your infrastructure)
- Unlimited affiliates — no per-seat pricing
- Supports all payment methods (Stripe + YooKassa + Wise)
- 38+ REST API endpoints — fully extensible
- MIT license — can modify as needed

### Cons
- Significant engineering investment
- You own all maintenance and security
- No built-in marketplace (affiliate recruitment must be done separately)
- Compliance (GDPR/CCPA, tax forms) must be built separately

### Best Suited For
B2B companies with in-house engineering team, wanting full ownership and no platform fees, operating in multiple payment markets (global + Russian), $200K+ ARR where SaaS fees become significant.

---

## Variant 9: Gamified Tiered — Referral Factory + n8n + Leaderboard + Milestone Rewards

### Description
Gamified referral program with tiered rewards, leaderboards, and milestone unlocks. Referral Factory provides the gamification mechanics; n8n adds automated milestone celebrations, leaderboard updates, and escalating reward fulfillment. Increases participation by 34%.

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│  REFERRAL FACTORY (gamification platform)                        │
│  https://referral-factory.com                                    │
│                                                                  │
│  Reward Tiers (automated):                                       │
│  Tier 1 (1–2 referrals):   ₽5,000 / $50 gift card              │
│  Tier 2 (3–5 referrals):   1 month free + featured case study    │
│  Tier 3 (6–10 referrals):  3 months free + co-marketing budget  │
│  Tier 4 (11+ referrals):   Revenue share 15% for 12 months      │
│                                                                  │
│  Gamification Elements:                                          │
│  ├── Progress bar: "3 more referrals to unlock Tier 2!"         │
│  ├── Leaderboard: Top 10 referrers (monthly, public)            │
│  ├── Badges: "First Referral", "Top Referrer", "Loyal Advocate" │
│  └── Streak tracking: "You've referred someone 3 months in a row"│
│                                                                  │
│  Integrations: n8n native connector                              │
│  → Real-time webhook events for all referral actions             │
└──────────────────────────────────────────────────────────────────┘
                    │ Referral Factory n8n connector
                    ▼
┌──────────────────────────────────────────────────────────────────┐
│  n8n AUTOMATION (milestone + celebration layer)                  │
│                                                                  │
│  WF-1: Milestone Celebrator                                      │
│  [Referral Factory: referral_count_reached = 1]                  │
│  → Email: "You've made your first referral! 🎉 Here's your $50"  │
│  → CRM: tag "active_referrer" + update partner tier             │
│  → Slack: "#referrals — [Customer] just made their first referral!"
│                                                                  │
│  WF-2: Tier Upgrade Handler                                      │
│  [Referral Factory: tier_upgraded to Tier 2]                     │
│  → Email: personalized upgrade congratulations                   │
│  → Apply 1-month free credit via CRM API                         │
│  → Telegram (RU): "Вы перешли на уровень Партнер Плюс!"        │
│  → CRM: update partner tier field                               │
│                                                                  │
│  WF-3: Monthly Leaderboard                                       │
│  [Schedule: 1st of each month, 09:00]                            │
│  [Referral Factory API: get top 10 referrers]                    │
│  → Email to all participants: "Last month's top referrers"       │
│  → Apply bonus rewards to top 3                                  │
│  → Telegram channel post: leaderboard update                    │
│                                                                  │
│  WF-4: Re-Engagement (90-day inactivity)                         │
│  [Referral Factory: partner inactive 90 days]                    │
│  → Email: "It's been a while — here's a new incentive!"         │
│  → SMS/Telegram: "Мы скучаем по вашим рефералам!"             │
└──────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- Referral Factory ($95–1400/month) — gamified referral platform, n8n native connector
- n8n (self-hosted) — milestone + celebration automations
- HubSpot + amoCRM (dual CRM via n8n routing)
- Tango Card API (gift card reward fulfillment, global)
- YooKassa (ruble gift card / payout, Russian market)
- Telegram Bot (Russian leaderboard + celebrations)
- Resend (email)

### Data Flow
1. Customer joins program → receives personal link + sees gamified progress bar
2. First referral → n8n WF-1: celebration email + $50 gift card via Tango Card + CRM tag
3. Referral count milestone → n8n WF-2: tier upgrade email + credit applied + Telegram notification
4. Monthly: n8n WF-3: leaderboard email to all participants + bonus for top 3
5. 90-day inactivity → n8n WF-4: re-engagement email + new incentive offer
6. Referral Factory shows partner their progress bar, badges, history at all times

### Automation Level
- **Tier progression:** 100% (Referral Factory)
- **Reward fulfillment:** 85% (Tango Card / YooKassa API)
- **Milestone celebrations:** 90% (n8n)
- **Leaderboard:** 90% (n8n monthly)
- **Re-engagement:** 90% (n8n inactivity trigger)
- **Overall: ~91% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Referral Factory (Business) | $400 |
| Tango Card API | 0% markup on rewards |
| n8n self-hosted | $10 |
| HubSpot + amoCRM | $65 |
| **Total** | **$475/month + reward costs** |

### Complexity
- **Setup time:** 2–4 weeks
- **Difficulty:** Medium — tier configuration + n8n milestone workflows
- **Maintenance:** 2 hours/week

### Pros
- Tiered rewards generate 27% more referrals than flat programs
- Gamification increases participation by 34%
- Leaderboard creates social pressure / peer competition
- Re-engagement automation recovers inactive partners
- n8n native connector makes integration easy

### Cons
- Referral Factory is expensive at $400/month for Business plan
- Tango Card doesn't support Russian ruble gift cards
- Gamification may feel inappropriate for very senior B2B executives
- Complex reward fulfillment for Russian market

### Best Suited For
B2B companies with large customer bases (500+), product communities, wanting viral growth dynamics, $100K+ ARR, global market with strong community.

---

## Variant 10: Full-Stack Enterprise — Custom Referral Engine + PartnerStack + Multi-Market Payouts

### Description
The most comprehensive architecture combining a custom referral tracking engine (for customer referrals) with PartnerStack (for formal partner/reseller programs) and a multi-market payout layer supporting USD, EUR, and RUB simultaneously. Designed for a company with $1M+ ARR operating at scale.

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│  CUSTOMER REFERRAL ENGINE (custom TypeScript service)            │
│                                                                  │
│  Customer referrals (peer-to-peer, lightweight):                 │
│  ├── Cello SDK embedded in product (in-app widget)               │
│  ├── Automatic reward: 1 month free per closed referral          │
│  ├── Double-sided: referee gets 20% off first 3 months          │
│  └── GDPR/CCPA automated compliance                             │
└──────────────────────────────────────────────────────────────────┘
         │
         ├─ (separate tracking, integrated attribution model)
         │
┌──────────────────────────────────────────────────────────────────┐
│  PARTNER PROGRAM ENGINE (PartnerStack)                           │
│                                                                  │
│  Formal resellers, consultants, agencies, tech partners:         │
│  ├── PartnerStack Marketplace recruitment (100K+ partners)      │
│  ├── Tiered commissions: 10% / 15% / 20% by partner tier        │
│  ├── Lead registration + deal registration system               │
│  ├── Monthly payouts in 100+ currencies                          │
│  └── Salesforce native integration                               │
└──────────────────────────────────────────────────────────────────┘
         │                    │
         ▼                    ▼
┌────────────────┐   ┌────────────────────────────────────────────┐
│  SALESFORCE    │   │  PAYOUT ORCHESTRATION SERVICE (n8n)        │
│  CRM           │   │                                            │
│                │   │  Source: Cello events + PartnerStack events │
│  Attribution   │   │       │                                    │
│  model:        │   │  IF partner.country = RU:                  │
│  ├── Cello     │   │  → YooKassa: ruble payout                  │
│  │  referral   │   │  → amoCRM: log payout event                │
│  ├── Partner-  │   │  → Telegram: "Выплата ₽[N] отправлена"    │
│  │  Stack      │   │                                            │
│  │  partner    │   │  IF partner.country != RU:                 │
│  └── Direct    │   │  → PartnerStack handles automatically       │
│                │   │  → Stripe Connect or Wise or PayPal        │
└────────────────┘   └────────────────────────────────────────────┘
         │                    │
         ▼                    ▼
   Looker Studio         Telegram (RU)
   Attribution           Slack (global)
   Dashboard
```

### Technology Stack
- **Customer referrals:** Cello ($350/month at scale) — in-product widget
- **Partner program:** PartnerStack ($500+/month) — formal B2B partners
- **CRM:** Salesforce (Enterprise) + amoCRM (Russian market)
- **Payouts (RU):** YooKassa SDK
- **Payouts (global):** PartnerStack native (100+ currencies) + Stripe Connect
- **Attribution:** Salesforce attribution model + Looker Studio
- **Orchestration:** n8n (Russian payout routing)
- **Analytics:** PostHog (product analytics) + Salesforce pipeline analytics

### Data Flow
1. **Customer referral path:** Cello in-product widget → referred customer signs up → Cello auto-applies reward → Salesforce contact tagged
2. **Partner path:** PartnerStack marketplace → partner applies → auto-onboarded → generates referral links → lead arrives → Salesforce lead created → deal closes → PartnerStack commission calculated
3. **Russian partners:** PartnerStack commission approved → n8n webhook → YooKassa payout in rubles → amoCRM logged → Telegram DM sent
4. **Global partners:** PartnerStack handles payout natively (100+ currencies)
5. **Attribution:** Salesforce deals tagged by source (Cello referral / PartnerStack partner / direct) → Looker Studio shows revenue contribution per channel

### Automation Level
- **Customer referrals:** 97% (Cello)
- **Partner recruitment + onboarding:** 85% (PartnerStack marketplace)
- **Commission calculation:** 100%
- **Global payouts:** 90% (PartnerStack)
- **Russian payouts:** 85% (n8n + YooKassa)
- **Attribution:** 90% (Salesforce)
- **Overall: ~91% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Cello (Scale, ~$150K referral ARR) | $350 |
| PartnerStack | $500+ |
| Salesforce Enterprise (3 users) | $600 |
| amoCRM | $30 |
| n8n self-hosted | $10 |
| YooKassa (0.3% on RU payouts) | ~$50–200 |
| **Total** | **$1,540–1,690/month** |

### Complexity
- **Setup time:** 8–16 weeks
- **Difficulty:** Very High — requires Salesforce admin + PartnerStack specialist + engineering team
- **Maintenance:** 8–15 hours/week (dedicated partner operations team)

### Pros
- Only architecture fully covering both customer referrals (in-product) AND formal partner program
- PartnerStack marketplace = free partner recruitment (100K+ active B2B partners)
- Full attribution model in Salesforce
- Russian market fully covered (YooKassa + amoCRM + Telegram)
- Scales to $10M+ ARR without architectural changes

### Cons
- Highest cost of all variants ($1,540+/month)
- Requires dedicated partner operations team
- Long implementation timeline
- Multiple vendor relationships to manage

### Best Suited For
B2B companies with $1M+ ARR, wanting both customer referral and formal partner programs simultaneously, operating in Russian and global markets, dedicated partnership team, Salesforce as CRM.

---

## Summary Comparison Matrix

| Variant | Automation % | Monthly Cost | Setup Time | Market Coverage | Best For |
|---------|-------------|--------------|------------|-----------------|----------|
| 1. Manual CRM Tracking | 12% | $50 | 1 day | Global + RU | Early validation |
| 2. n8n + Coupon System | 86% | $75–80 | 2–3 days | Global + RU | 50–500 customers |
| 3. Rewardful + Stripe | 95% | $119 | 1–2 days | Global (Stripe only) | SaaS + Stripe stack |
| 4. Russian Stack (YooKassa+TG) | 90% | $50–135 | 3–5 weeks | Russian market | Russian B2B primary |
| 5. Cello + HubSpot In-Product | 97% | $50–400 | 1–2 weeks | Global | PLG SaaS companies |
| 6. PartnerStack + Salesforce | 88% | $800–1500+ | 4–8 weeks | Global | Enterprise B2B |
| 7. FirstPromoter + Make.com | 91% | $213–243 | 1–2 weeks | Global + RU (dual) | Dual-market affiliates |
| 8. Open-Source Refferq | 93% | $35 + fees | 4–8 weeks | All markets | Engineering team |
| 9. Gamified Referral Factory | 91% | $475 | 2–4 weeks | Global + partial RU | Community-led growth |
| 10. Enterprise Full-Stack | 91% | $1,540+ | 8–16 weeks | Global + RU | $1M+ ARR companies |

---

## CROSS-REFERENCES

- **Platform detail** for each tool used in variants: `01-tools-and-platforms.md` (Rewardful →#5, FirstPromoter →#3, Cello →#1, PartnerStack →#11, Referral Factory →#8, n8n →#54)
- **SDK code** for YooKassa, Tinkoff, YooMoney, Wise, Stripe Connect, Refferq: `02-libraries-and-code-tools.md`
- **n8n workflow templates** used in Variants 2, 4, 7, 9: `03-automation-templates.md` (Templates #1, #2, #6, #11, #15)
- **Weighted selection matrix** ranking these variants: `06-comparison-and-selection.md`
- **B2B design principles** underlying variant selection: `04-guides-and-methodologies.md` (Framework 1–4)
- **Ultra-budget implementation** of Variant 8 (Refferq) at $6/month fixed + n8n/Supabase alternative: `07-ultra-budget-variant.md`
