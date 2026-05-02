# Referral Programs — Comparison and Selection

**Context:** B2B marketing analytics company, Russian + global markets  
**Date:** April 2026  
**Scope:** Fully automated B2B referral and partner programs for acquiring new customers  
**Decision:** Top 3 architecture variants from 10 candidates

---

## Scoring Methodology

### Weighting Criteria for B2B Marketing Analytics Company

| Criterion | Weight | Rationale |
|-----------|--------|-----------|
| **Dual-market payment support (RU + Global)** | 22% | Must pay Russian affiliates in rubles (YooKassa) and global affiliates in USD/EUR; no single SaaS solves both |
| **Attribution accuracy** | 20% | Marketing analytics company cannot have imprecise referral attribution — data integrity is the product |
| **Automation level** | 15% | High automation = low ops burden; critical for lean B2B marketing team |
| **CRM integration depth** | 15% | B2B referrals are long sales cycles; CRM must be the source of truth for partner pipeline |
| **Cost efficiency** | 12% | Monthly tooling cost relative to referral channel ROI |
| **Partner experience quality** | 10% | B2B advocates are senior professionals; portal quality + communication affect participation rate |
| **Fraud protection** | 6% | Self-referral and duplicate detection; less critical than payment coverage but still required |

### Scoring Scale

Each criterion scored 1–10. Weighted score = sum of (criterion score × weight).

---

## Comparison Matrix

| Variant | Dual-Market Payments (22%) | Attribution (20%) | Automation % (15%) | CRM Integration (15%) | Cost Efficiency (12%) | Partner UX (10%) | Fraud Protection (6%) | **Weighted Score** |
|---------|---------------------------|-------------------|--------------------|-----------------------|-----------------------|------------------|----------------------|-------------------|
| **1. Manual CRM Tracking** | 3 | 3 | 1.2 | 6 | 9 | 2 | 3 | **3.71** |
| **2. n8n Automated Coupon** | 6 | 6 | 8.6 | 7 | 9 | 3 | 7 | **6.41** |
| **3. Rewardful + Stripe** | 2 | 9 | 9.5 | 7 | 8 | 8 | 9 | **6.90** |
| **4. n8n + YooKassa + amoCRM** | 9 | 7 | 9.0 | 8 | 9 | 5 | 6 | **7.80** |
| **5. Cello + HubSpot** | 2 | 9 | 9.7 | 9 | 7 | 10 | 9 | **7.44** |
| **6. PartnerStack + Salesforce** | 5 | 9 | 8.8 | 10 | 2 | 9 | 8 | **7.09** |
| **7. FirstPromoter + Make.com** | 9 | 8.5 | 9.1 | 7 | 6 | 7 | 8 | **8.07** |
| **8. Refferq Open-Source** | 9 | 8 | 9.3 | 7 | 10 | 6 | 8 | **8.34** |
| **9. Referral Factory Gamified** | 5 | 8 | 9.1 | 7 | 5 | 9 | 7 | **7.13** |
| **10. Full Enterprise Stack** | 9 | 9 | 9.1 | 10 | 1 | 9 | 9 | **7.88** |

---

## Top 3 Selected Variants

### RANK 1 — Variant 8: Refferq Open-Source + Custom Payout Service (Score: 8.34)
### RANK 2 — Variant 7: FirstPromoter + Make.com + Multi-CRM Bridge (Score: 8.07)
### RANK 3 — Variant 4: n8n + YooKassa + amoCRM + Telegram Partner Channel (Score: 7.80)

> **Selection Rationale:** Variant 8 (Refferq) wins on combined score because it solves the hardest constraint — dual-market payments (Stripe + YooKassa + Wise) — with zero per-seat platform fees, full data ownership, and 93% automation. A B2B marketing analytics company values data ownership and extensibility. Variant 7 (FirstPromoter) scores second because it achieves the same dual-market payment capability with a no-code Make.com bridge — no engineering required — while providing superior attribution (18 data points). Variant 4 (n8n + YooKassa) is selected as third because it is the most purpose-built Russian market solution, essential when the primary partner audience is Russian-speaking.

---

## TOP 3 Detailed Selection

---

### Selection 1 — Refferq Open-Source + Custom Payout Service (Variant 8)

**Type:** Self-hosted open-source referral platform with custom multi-market payout routing

**Why Selected:**

Refferq is a MIT-licensed TypeScript referral management platform (Next.js 15, PostgreSQL) with 38+ REST API endpoints — built for companies that need full data ownership and zero per-seat fees. For a B2B marketing analytics company, this is the most strategically aligned architecture: the company's value proposition is data accuracy, so having referral attribution data in its own PostgreSQL database (not locked in a SaaS vendor's system) is philosophically consistent. The custom payout service routes payments by affiliate currency: Stripe Connect for global (USD/EUR), YooKassa for Russian (RUB), Wise for other international transfers. Total fixed cost: $35/month + transaction fees. Unlimited affiliates. Full extensibility via REST API.

**Architecture Components:**
- Refferq (self-hosted, MIT license) — Next.js 15 + PostgreSQL
- VPS (Hetzner CX21, $10/month) — PostgreSQL hosting
- Vercel (free/Pro) — Next.js frontend
- Custom TypeScript payout service (200 lines) — routes by currency
- Stripe Connect (`stripe-node`) — global USD/EUR payouts
- YooKassa SDK (`yookassa-sdk-python` or `yookassa-sdk-node`) — Russian RUB payouts
- Wise Platform API — international transfers (non-RU, non-USD)
- n8n (self-hosted) — CRM enrichment + notification layer
- HubSpot API + amoCRM API — dual CRM routing
- Telegram Bot + Resend email — affiliate notifications

**REST API Reference (key endpoints):**

```
POST /api/affiliates              → register new affiliate
POST /api/conversions             → record conversion event (from website)
GET  /api/affiliates/:id/earnings → affiliate earnings dashboard
POST /api/payouts                 → trigger payout (routes to correct gateway)
GET  /api/analytics               → aggregate program analytics
POST /api/webhooks                → 12 event types (HMAC-SHA256 secured)
```

**Payout Routing Logic:**

```typescript
// Custom payout service (TypeScript)
async function routePayout(affiliateId: string, amount: number) {
  const affiliate = await db.query('SELECT * FROM affiliates WHERE id = $1', [affiliateId]);
  
  switch (affiliate.currency) {
    case 'RUB':
      // Russian affiliates → YooKassa
      return await yookassaSDK.createPayout({
        amount: { value: amount, currency: 'RUB' },
        payout_destination_data: {
          type: 'bank_card',
          card: { number: affiliate.card_number }
        }
      });
    case 'USD':
    case 'EUR':
      // Global affiliates → Stripe Connect
      return await stripe.transfers.create({
        amount: Math.round(amount * 100),
        currency: affiliate.currency.toLowerCase(),
        destination: affiliate.stripe_account_id
      });
    default:
      // Other currencies → Wise
      return await wiseApi.createTransfer(affiliate, amount);
  }
}
```

**Implementation Plan:**

| Phase | Duration | Actions |
|-------|----------|---------|
| **Phase 1: Infrastructure** | Week 1–2 | Fork Refferq from GitHub; deploy on Vercel; provision Hetzner CX21 VPS for PostgreSQL; run migrations; configure environment variables |
| **Phase 2: Core Platform** | Week 2–3 | Configure affiliate registration flow; set up conversion tracking pixel/API on website; test end-to-end: affiliate registers → referral link → conversion tracked → earnings calculated |
| **Phase 3: Payout Service** | Week 3–5 | Build custom payout routing service; integrate Stripe Connect (global affiliates); integrate YooKassa (Russian affiliates); integrate Wise API (other currencies); test with test accounts on each gateway |
| **Phase 4: n8n Notifications** | Week 5–6 | Build n8n notification layer: Refferq webhook → new conversion → HubSpot/amoCRM lead creation + Slack alert; payout processed → Telegram DM (RU) + email (global) |
| **Phase 5: Partner Portal** | Week 6–7 | Customize Refferq partner portal: add company branding, Russian language support, add referral performance dashboard; configure self-service link generation; test with 3 pilot partners |

**Tools:**

| Tool | Purpose | Cost/Month |
|------|---------|-----------|
| Vercel (Hobby/Pro) | Refferq frontend | $0–20 |
| Hetzner CX21 VPS | PostgreSQL database | $10 |
| Stripe Connect | Global affiliate payouts | 1% + $0.25/payout |
| YooKassa | Russian ruble payouts | 0.3% per payout |
| Wise API | International transfers | 0.41–0.9% per transfer |
| n8n self-hosted | CRM notifications | $5 |
| HubSpot Starter | Global CRM | $50 |
| amoCRM (Base) | Russian CRM | $15 |
| **Total fixed** | | **$35–45/month + fees** |

**Timeline:** 6–8 weeks to full production. Engineering requirement: 1 TypeScript developer, part-time during build.

**Risks and Mitigations:**

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|-----------|
| Significant engineering effort (4–8 weeks) | High | Medium | Break into phases; Phases 1–3 alone deliver core value; Phase 4–5 add polish; community Refferq support on GitHub |
| YooKassa requires registered Russian legal entity (ИП/ООО) | High | High | If no Russian legal entity: use Variant 7 (FirstPromoter) with Make.com YooKassa bridge, or defer Russian affiliate payouts to wire transfer |
| Stripe Connect requires identity verification for each affiliate | Medium | Low | Refferq handles Stripe Connect onboarding flow; affiliates verify once via standard Stripe KYC |
| Security responsibility (own the platform) | Medium | Medium | Use Refferq's built-in HMAC-SHA256 webhook security; enable RLS on PostgreSQL; regular dependency updates; pen-test before launch |
| Wise API approval (commercial account) | Low | Low | Apply during Phase 3; fallback to manual Wise transfer for rare non-USD/RUB currencies during wait period |

---

### Selection 2 — FirstPromoter + Make.com + Multi-CRM Bridge (Variant 7)

**Type:** SaaS affiliate platform with no-code dual-market CRM routing and Russian payout extension

**Why Selected:**

FirstPromoter is trusted by 1,800+ SaaS companies and provides the most comprehensive affiliate attribution available (18 data points per conversion: cookie + fingerprint + email matching). It handles all Stripe/Paddle/Chargebee billing events automatically — upgrades, downgrades, cancellations, refunds — with zero manual calculation. The Make.com bridge adds what FirstPromoter lacks: dual CRM routing (Russian affiliates → amoCRM, global affiliates → HubSpot) and YooKassa ruble payouts via Make.com HTTP module. For a team without engineering resources, this is the most powerful dual-market architecture achievable without writing code. At $213–243/month, it's significantly cheaper than the enterprise options while covering both Russian and global markets.

**Architecture Components:**
- FirstPromoter ($99/month, Business plan) — affiliate tracking, commission calculation, affiliate portal
- Make.com ($29/month, Pro) — no-code automation bridge
- HubSpot (global CRM) — international affiliate lead routing
- amoCRM (Russian market CRM) — Russian affiliate lead routing
- YooKassa (Russian ruble payouts via Make.com HTTP module)
- PayPal / Stripe native (global payouts via FirstPromoter)
- Telegram Bot API — Russian affiliate notifications in Russian
- Slack — team notifications

**Make.com Scenario Architecture:**

```
Scenario 1: New affiliate → dual CRM routing
FirstPromoter webhook (affiliate.created)
├── IF country = RU → amoCRM: create partner contact (tag: Партнер)
│                  → Telegram: add to @company_partners channel
└── IF country != RU → HubSpot: create partner contact (tag: partner)
                    → Gmail: send English welcome + resource kit

Scenario 2: New conversion → CRM lead creation
FirstPromoter webhook (conversion.created)
├── HubSpot: create lead (referral_source + affiliate_id)
└── amoCRM: create lead (Источник: реферал + affiliate_id)
→ Slack: "#affiliates — New referral from [Affiliate]"

Scenario 3: Russian affiliate payout
FirstPromoter webhook (payout.approved) + IF affiliate.country = RU
→ YooKassa HTTP module: create payout to affiliate card
→ amoCRM: log payout event
→ Telegram Bot: DM "Выплата ₽[amount] одобрена и отправлена"
```

**Implementation Plan:**

| Phase | Duration | Actions |
|-------|----------|---------|
| **Phase 1: FirstPromoter Setup** | Week 1 | Create FirstPromoter account; install JS tracking snippet on website; connect Stripe account; define commission rules (20% first-year recurring); configure 90-day cookie; set up affiliate portal branding |
| **Phase 2: CRM Integration** | Week 1–2 | Connect HubSpot to FirstPromoter (native integration); create Make.com account; build Scenario 1 (dual CRM routing); test with 2 test affiliate accounts (one RU, one global) |
| **Phase 3: Russian Payout Extension** | Week 2–3 | Set up YooKassa merchant account; build Make.com Scenario 3 (YooKassa payout on FirstPromoter approval); test end-to-end with $10 test payout; build Telegram notification for Russian affiliates |
| **Phase 4: Conversion Tracking** | Week 3 | Build Scenario 2 (conversion → CRM lead); verify lead attribution in HubSpot and amoCRM; confirm commission calculation on Stripe billing events |
| **Phase 5: Affiliate Activation** | Week 4 | Recruit first 10 pilot affiliates (5 Russian, 5 global); test full flow per affiliate type; review Make.com execution logs; adjust Slack/Telegram notification format |

**Tools:**

| Tool | Purpose | Cost/Month |
|------|---------|-----------|
| FirstPromoter (Business) | Affiliate tracking + portal | $99 |
| Make.com (Pro) | No-code automation bridge | $29 |
| HubSpot Starter | Global CRM | $50 |
| amoCRM (Base) | Russian CRM | $15 |
| YooKassa | Russian ruble payouts | 0.3% per payout |
| Telegram Bot | Russian affiliate comms | Free |
| **Total fixed** | | **$193–213/month + 0.3% fee** |

**Timeline:** 1–2 weeks to full production. No engineering required. Fastest dual-market deployment.

**Risks and Mitigations:**

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|-----------|
| FirstPromoter is Stripe/Paddle only — no direct Russian payment | High | Medium | Mitigated by Make.com YooKassa extension; YooKassa payout is triggered by Make.com HTTP module after FirstPromoter approval event |
| Make.com scenario execution limits on Pro plan | Medium | Low | Pro plan includes 10K operations/month — sufficient for initial affiliate program (increases at $29/month) |
| Two CRM systems create duplicate attribution risk | Medium | Medium | Make.com routing logic must be deterministic (country field required at signup); add deduplication check in Make.com before CRM creation |
| YooKassa payout via Make.com is custom (not native) | Medium | Low | Test with multiple YooKassa test payouts before launch; Make.com HTTP module is reliable; document the API call format |
| FirstPromoter JS snippet affects page load performance | Low | Low | Load snippet asynchronously; test with Lighthouse before + after; FirstPromoter snippet is <5KB |

---

### Selection 3 — n8n + YooKassa + amoCRM + Telegram Partner Channel (Variant 4)

**Type:** Russian-market-first custom referral system — purpose-built for Russian B2B partners

**Why Selected:**

This is the most complete Russian market referral architecture. It uses the dominant Russian communication channel (Telegram) as the primary partner hub, the dominant Russian CRM (amoCRM), Russian SMS payments (YooKassa), and generates unique QR codes per partner for offline referral tracking at events and on printed materials — a uniquely important channel for Russian B2B. For a B2B marketing analytics company with significant Russian-speaking partner/customer base, this architecture maximizes Russian partner engagement. PostgreSQL provides full audit trail and custom leaderboard reporting. The Telegram partner channel creates community dynamics that increase referral activity. At $50–135/month + 0.3% fee, it is the lowest-cost architecture for the Russian market.

**Architecture Components:**
- n8n (self-hosted on Hetzner VPS) — full referral engine orchestration
- amoCRM — Russian CRM, partner contact management, pipeline attribution
- YooKassa SDK — ruble payouts to Russian bank cards/accounts
- PostgreSQL — partner database, referral ledger, payout audit log
- Telegram Bot API — partner channel, DM notifications, leaderboard
- node-qrcode — unique QR code per partner (offline referral tracking)
- Resend or Postmark — Russian-language email sequences
- Landing page (simple) — partner signup form (partner.example.ru/join)

**Workflow Architecture:**

```
WF-1: Partner Onboarding (webhook: partner signup form)
├── Generate unique ref code: RU-{city}-{partner_id}
├── Generate QR code (node-qrcode) → store in CDN
├── amoCRM API: create contact with tag "Партнер" + ref code property
├── PostgreSQL: insert partner record
├── Gmail/Resend: welcome email (RU) with PDF partner kit + QR code
└── Telegram Bot: welcome DM → auto-add to @company_partners channel

WF-2: Referral Conversion Handler (webhook: new lead with ?ref=)
├── PostgreSQL: look up partner by ref code
├── amoCRM: create lead with "Источник: реферал" + partner_id
├── PostgreSQL: log referral event
└── Telegram Bot: DM to partner "Новый реферал от вас! 🎉"

WF-3: Reward Fulfillment (webhook: amoCRM deal closed)
├── PostgreSQL: find referrer by referral code
├── Calculate commission: deal_value × 15%
├── YooKassa API: create payout to partner's card/account
├── PostgreSQL: log payout record
└── Telegram Bot: DM "Выплата ₽[amount] отправлена на вашу карту"

WF-4: Monthly Leaderboard (schedule: 1st of month)
├── PostgreSQL: SELECT TOP 10 partners by referrals_closed this month
└── Telegram: post to @company_partners channel: "Топ партнёров за [month]"
```

**Implementation Plan:**

| Phase | Duration | Actions |
|-------|----------|---------|
| **Phase 1: Infrastructure** | Week 1–2 | Provision Hetzner VPS; deploy n8n; set up PostgreSQL with schema (partners, referrals, payouts tables); deploy simple partner landing page at partner.example.ru |
| **Phase 2: Partner Onboarding** | Week 2–3 | Build WF-1; test partner signup → amoCRM contact creation → QR code generation → Telegram welcome; verify all steps with 3 test partners |
| **Phase 3: Referral Tracking** | Week 3–4 | Integrate ?ref= parameter capture on main website → n8n webhook; build WF-2; test referral attribution with 5 test clicks; verify amoCRM lead creation with correct source tag |
| **Phase 4: YooKassa Payouts** | Week 4–5 | Register YooKassa merchant account (requires Russian ИП/ООО); implement WF-3; test payout with ₽100 to real bank card; verify Telegram notification delivery |
| **Phase 5: Community Features** | Week 5–6 | Set up Telegram partner channel; configure WF-4 monthly leaderboard; create initial partner resource kit (PDF, in Russian); recruit 10 pilot partners |

**Tools:**

| Tool | Purpose | Cost/Month |
|------|---------|-----------|
| n8n self-hosted (Hetzner CX11) | Full referral engine | $5 |
| amoCRM (Base) | Russian CRM | $15 |
| YooKassa | Ruble payouts | 0.3% per payout |
| PostgreSQL (VPS included) | Partner database | $0 |
| Telegram Bot | Partner community + DMs | Free |
| Resend (email) | Russian email sequences | $0–20 |
| **Total fixed** | | **$20–40/month + 0.3% fee** |

**Timeline:** 3–5 weeks to full production. Engineering requirement: 1 developer familiar with n8n + PostgreSQL.

**Risks and Mitigations:**

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|-----------|
| YooKassa requires Russian legal entity registration | High | High | Confirm Russian ИП/ООО status before selecting this variant; if not registered, use Variant 7 (FirstPromoter) as alternative |
| No global affiliate support (USD/EUR payouts) | High | Medium | Variant 4 is Russian-market-only; for global partners, combine with Rewardful (Variant 3) as a parallel program; n8n can route by country |
| PostgreSQL on self-hosted VPS requires maintenance | Medium | Low | Enable automated backups (pg_dump daily to S3/Backblaze); monitor disk space; use managed PostgreSQL (Supabase free tier) to reduce ops burden |
| Telegram channel moderation burden | Low | Low | n8n WF-4 leaderboard automates the highest-engagement touchpoint; set rules pinned in channel; approve partners manually before adding to channel |
| n8n workflow complexity at 200+ active partners | Low | Medium | n8n handles 10K+ executions/month with no degradation; PostgreSQL scales to millions of referral records; test load at 1K mock records |

---

## Summary Decision Matrix

| Criterion | V8 Refferq OSS (Rank 1) | V7 FirstPromoter+Make (Rank 2) | V4 n8n+YooKassa+TG (Rank 3) |
|-----------|------------------------|-------------------------------|------------------------------|
| **Dual-Market Payments** | Stripe + YooKassa + Wise | FirstPromoter + YooKassa (Make.com) | YooKassa (RU only) |
| **Attribution Quality** | High (Refferq API) | Highest (18 data points) | Medium (URL params) |
| **Monthly Fixed Cost** | $35–45 + tx fees | $193–213 + 0.3% fee | $20–40 + 0.3% fee |
| **Engineering Required** | Medium-High (TypeScript) | None (no-code) | Low-Medium (n8n + SQL) |
| **Setup Time** | 6–8 weeks | 1–2 weeks | 3–5 weeks |
| **Automation Level** | 93% | 91% | 90% |
| **Russian Market Depth** | High (YooKassa + Telegram) | High (YooKassa via Make.com) | Highest (amoCRM + TG + QR) |
| **Global Market Depth** | High (Stripe + Wise) | High (FirstPromoter native) | Low (manual) |
| **Data Ownership** | Full (PostgreSQL) | None (SaaS) | Full (PostgreSQL) |
| **Scalability** | Unlimited | Unlimited | Up to 200 active partners |

### Recommended Implementation Sequence

**For non-technical teams (fastest launch):**
Start with **Variant 7 (FirstPromoter + Make.com)**. Live in 1–2 weeks. Handles 80% of use cases without writing any code. The Make.com YooKassa extension covers Russian affiliate payouts. Add Russian Telegram notifications via Make.com's Telegram module.

**For teams with engineering capacity:**
Start with **Variant 4 (n8n + YooKassa)** for the Russian market (3–5 weeks). In parallel, add **Variant 3 (Rewardful)** for global Stripe-based affiliates. This gives you a two-program architecture: Russian partners through amoCRM + Telegram + YooKassa, global partners through Rewardful + HubSpot + PayPal.

**For long-term data ownership:**
Invest in **Variant 8 (Refferq)** when the referral channel has proven ROI and the team has engineering bandwidth. The zero per-seat pricing model delivers compounding savings at scale — at 500 affiliates, the SaaS alternatives cost $10K+/year in platform fees versus $500/year in Refferq hosting.

**Key success metrics:**
- **30-day:** First 10 affiliates onboarded (5 Russian, 5 global); all receiving automated commission tracking
- **90-day:** First payout processed in each currency (RUB + USD); referral channel contributes first 3 closed deals
- **6-month:** Referral channel contributing ≥10% of new customer acquisition; affiliate LTV > program cost 3× or higher
- **12-month:** Top 20% of affiliates driving 80% of referrals (Pareto pattern); identify and activate "super-affiliates" with enhanced tier rewards

---

## CROSS-REFERENCES

- **Full variant descriptions** (all 10 architectures scored here): `05-architecture-variants.md`
- **Platform detail** for FirstPromoter, Refferq, Rewardful, n8n: `01-tools-and-platforms.md` (tools #3, #5, #54)
- **SDK implementations** (YooKassa, Wise, Stripe Connect, Tinkoff): `02-libraries-and-code-tools.md` (tools #31, #32, #14, #11)
- **Automation templates** implementing top 3 variants: `03-automation-templates.md` (Templates #2, #11, #15 for V7/V8; #1, #6 for V4)
- **Decision frameworks** (B2B vs. B2C, maturity level, reward structure): `04-guides-and-methodologies.md` (Guides 5, 14, 16)
- **Ultra-budget variant ($0–50/mo)** — Refferq self-hosted + n8n/Supabase alternative, full implementation guide: `07-ultra-budget-variant.md`
