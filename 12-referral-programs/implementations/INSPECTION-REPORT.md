# Referral Programs — Implementation Inspection Report

**Date:** 2026-04-16  
**Inspector:** Claude Sonnet 4.6 (automated)  
**Scope:** impl-1, impl-2, impl-3

---

## Summary

| Check | impl-1 | impl-2 | impl-3 |
|-------|--------|--------|--------|
| README.md | ✅ | ✅ | ✅ |
| .env.example (all services) | ✅ | ✅ | ✅ |
| Code syntax (TS/Node.js) | ✅ Fixed | N/A | N/A |
| n8n workflow JSON | ✅ | N/A | ✅ |
| Make.com scenario JSON | N/A | ✅ | N/A |
| SQL schemas / Prisma schema | ✅ | N/A | ✅ |
| docker-compose.yml | ✅ Fixed | N/A | ✅ |
| API: YooKassa HTTP Basic + Idempotency | ✅ | ✅ | ✅ |
| API: Stripe Connect transfers | ✅ Fixed | N/A | N/A |
| API: Wise quote→transfer→fund | ✅ | N/A | N/A |
| Model IDs (claude-sonnet-4-6, etc.) | N/A (no LLM calls) | N/A | N/A |
| Setup scripts (bash syntax) | ✅ | ✅ | ✅ Fixed |
| File references (cross-file) | ✅ Fixed | ✅ | ✅ |

**Bugs fixed: 5**  
**Patch created: 1 (Dockerfile)**  
**Issues noted (no fix needed): 2**

---

## impl-1: Refferq OSS + Custom Payout Service

### Files Present
- README.md ✅
- .env.example ✅ — covers Refferq, Stripe Connect, YooKassa, Wise, HubSpot, amoCRM, Telegram, Resend, n8n
- docker-compose.yml ✅ (fixed)
- refferq/prisma/schema.prisma ✅ — Prisma 5 schema, all enums and models correct
- payout-service/src/index.ts ✅ (enhanced)
- payout-service/src/router.ts ✅
- payout-service/src/types.ts ✅ (fixed)
- payout-service/src/providers/stripe.ts ✅ (fixed)
- payout-service/src/providers/yookassa.ts ✅
- payout-service/src/providers/wise.ts ✅
- payout-service/package.json ✅
- payout-service/Dockerfile — patch provided (see patches/)
- n8n-workflows/wf-1,2,3.json ✅ — all valid JSON, correct node wiring
- scripts/setup.sh ✅
- scripts/db-migrate.sh ✅
- scripts/seed-test-data.ts ✅
- scripts/test-payout.ts ✅
- tracking/pixel.js ✅

### Bugs Found and Fixed

#### BUG-1: Missing tsconfig.json (FIXED)
**File:** `impl-1/payout-service/` (new file)  
**Severity:** Critical — `npm run build` calls `tsc` but no tsconfig.json existed.  
**Fix:** Created `impl-1/payout-service/tsconfig.json` with ES2022, ESNext modules, strict mode.

#### BUG-2: `AffiliatePayoutProfile` missing `status` field (FIXED)
**File:** `impl-1/payout-service/src/types.ts`  
**Severity:** Critical — TypeScript compile error. `validatePayoutRequest()` in `router.ts`
checks `affiliate.status !== "ACTIVE"` but `status` was not declared in the interface.  
**Fix:** Added `status: "PENDING" | "ACTIVE" | "SUSPENDED" | "CHURNED"` to the interface.
Also tightened the same type in `refferq/src/lib/payout-router.ts` (was `string`, now union).

#### BUG-3: Stripe API version outdated (FIXED)
**File:** `impl-1/payout-service/src/providers/stripe.ts`  
**Severity:** Low — functional but uses 2024 API version.  
**Change:** `"2024-12-18.acacia"` → `"2025-03-31.basil"` (current stable).

#### BUG-4: docker-compose.yml references non-existent init.sql (FIXED)
**File:** `impl-1/docker-compose.yml`  
**Severity:** Medium — Docker would fail to mount `./refferq/prisma/init.sql` (file does not exist;
Prisma uses migrations, not a raw SQL init file).  
**Fix:** Removed the broken volume mount. Migrations are applied via `db-migrate.sh`.

#### BUG-5: Dockerfile build order error (PATCH PROVIDED)
**File:** `impl-1/payout-service/Dockerfile`  
**Severity:** Critical — original Dockerfile runs `npm install --production` before `npm run build`.
TypeScript (`tsc`) is a devDependency and is not available after a `--production` install.
Build would fail with "tsc: command not found".  
**Fix:** Created `patches/impl1-dockerfile-build-fix/` with a two-stage Dockerfile (builder stage
installs all deps + compiles; final stage uses only production deps). Run `bash patches/impl1-dockerfile-build-fix/apply.sh` to apply.

#### BUG-6: GET /payout/:id endpoint documented but not implemented (FIXED)
**File:** `impl-1/payout-service/src/index.ts`  
**Severity:** Low — the header comment lists this endpoint but it was missing from the router.  
**Fix:** Added stub route that returns the payout ID. Full DB lookup marked as TODO.

### API Correctness

| Gateway | Auth | Idempotency | Endpoint | Status |
|---------|------|-------------|----------|--------|
| YooKassa | `Basic base64(shopId:secretKey)` ✅ | `Idempotence-Key` header ✅ | `POST /v3/payouts` ✅ | Correct |
| Stripe Connect | SDK with `idempotencyKey` option ✅ | Stripe SDK handles it ✅ | `transfers.create()` ✅ | Correct |
| Wise | `Bearer token` ✅ | `customerTransactionId` ✅ | quote→transfer→fund (3-step) ✅ | Correct |

### Wise Flow Verification
The `wisePayout()` function correctly implements the 3-step Wise flow:
1. `POST /v3/profiles/{profileId}/quotes` — create quote
2. `POST /v1/transfers` — create transfer with `quoteUuid` + `customerTransactionId` (idempotency)
3. `POST /v3/profiles/{profileId}/transfers/{id}/payments` — fund from balance

### n8n Workflow Routing
- WF-1: `is_russian=true` → branch 0 → amoCRM + Telegram. `false` → branch 1 → HubSpot + Resend email. ✅
- WF-2: Same routing pattern for conversion leads. ✅
- WF-3: Payout notification — RU via Telegram DM, global via Resend email. ✅

---

## impl-2: FirstPromoter + Make.com + Multi-CRM

### Files Present
- README.md ✅ — comprehensive, 11.9K
- .env.example ✅ — covers FirstPromoter, Make.com, HubSpot, amoCRM, YooKassa, Telegram,
  Slack, Stripe, SMTP/Resend, commission settings
- make-scenarios/scenario-1,2,3.json ✅ — all valid JSON
- crm-schemas/amocrm-schema.json ✅ — contact/lead fields, pipeline, tags
- crm-schemas/hubspot-properties.json ✅ — contact/deal properties, pipeline definition
- crm-schemas/firstpromoter-campaign.json ✅ — campaign config, tiers, webhooks
- tracking/tracking-snippet.js ✅
- scripts/setup.sh ✅ — 7-phase validation wizard
- scripts/validate-webhooks.sh ✅
- scripts/seed-test-affiliates.sh ✅
- scripts/test-yookassa-payout.sh ✅
- docs/runbook.md ✅

**No docker-compose.yml** — by design (SaaS-based stack, no self-hosting needed).

### No Bugs Found

All Make.com scenario JSON is valid and structurally correct.

### YooKassa API Correctness (Scenario 3)
- Auth: `Authorization: Basic {{YOOKASSA_BASIC_AUTH}}` ✅
- Idempotency: `Idempotence-Key: {{YOOKASSA_IDEMPOTENCY_PREFIX}}{{1.data.id}}` ✅
- Endpoint: `POST /v3/payouts` ✅
- Payload: `amount.value` as formatted string + `payout_destination_data.type: bank_card` ✅
- Router handles `succeeded` and `pending` as success, `canceled` as failure ✅
- Failure path: Slack alert to #affiliates-ops + Telegram DM to affiliate ✅

### Observation: No HMAC Verification on Make.com Webhook
The Make.com scenarios receive FirstPromoter webhooks without HMAC signature verification.
FirstPromoter sends `X-Firstpromoter-Signature` (HMAC-SHA256). Make.com's native webhook
module can check this via HTTP Header check filter. Current implementation relies on the
webhook URL being secret. This is noted but not a blocking issue for v1.

---

## impl-3: n8n + YooKassa + amoCRM + Telegram

### Files Present
- README.md ✅ — 7.6K, clear architecture diagram
- .env.example ✅ — covers PostgreSQL, n8n, amoCRM, YooKassa, Telegram, Resend
- docker-compose.yml ✅ — PostgreSQL + n8n + nginx landing page
- schemas/database.sql ✅ — 4 tables, indexes, views, update trigger
- n8n-workflows/wf-1,2,3,4.json ✅ — all valid JSON, correct node wiring
- landing-page/index.html ✅
- landing-page/styles.css ✅
- landing-page/submit.js ✅ — honeypot, Yandex.Metrica + GA4 event tracking
- telegram-bot/bot-commands.md ✅
- scripts/setup.sh ✅ (fixed)
- scripts/test-workflows.sh ✅

### Bugs Found and Fixed

#### BUG-7: Bash operator precedence in env var validation (FIXED)
**File:** `impl-3/scripts/setup.sh` lines 76–77  
**Severity:** Medium — validation of `POSTGRES_PASSWORD` and `N8N_ENCRYPTION_KEY` had
incorrect operator precedence. `[ -z ... ] || [ ... ] && MISSING+=()` parses as
`[ -z ... ] || ([ ... ] && MISSING+=())` due to `&&` having higher precedence than `||`.
This meant an empty password would NOT be added to MISSING (the `||` short-circuits).  
**Fix:** Wrapped the `||` expression in braces: `{ [ -z ... ] || [ ... ]; } && MISSING+=()`.

### YooKassa API Correctness (WF-3)
- Auth: `httpBasicAuth` with `YOOKASSA_SHOP_ID` / `YOOKASSA_SECRET_KEY` ✅
  (n8n's `genericCredentialType: httpBasicAuth` sends `Authorization: Basic base64(user:pass)`)
- Idempotency: `Idempotence-Key: payout-{partner_id}-{deal_id}` header ✅
- Endpoint: `https://api.yookassa.ru/v3/payouts` ✅
- Payload: correct `amount.value + currency`, `payout_destination_data.bank_card` ✅

### SQL Injection Risk Note (WF-3)
The n8n Postgres nodes use string interpolation in raw SQL queries, e.g.:
```sql
INSERT INTO payouts (...) VALUES ({{ $json.partner_id }}, ...)
```
n8n's `executeQuery` mode does not use parameterized queries when values are
interpolated via `{{ }}`. If `partner_id` or `deal_id` values came from untrusted
user input, this would be a SQL injection vector. In this architecture the values come
from internal PostgreSQL lookups and amoCRM webhooks (trusted), so risk is low.
For production hardening: use n8n's expression mode with typed fields instead of
raw SQL string interpolation, or switch to parameterized queries via n8n's `parameters` option.

### Workflow Architecture Review
- WF-1: Partner signup → ref code generation (RU-{CITY}-{3-digit}) → PostgreSQL + amoCRM + QR + Resend email + Telegram alert ✅
- WF-2: `?ref=` capture → validate format → look up partner → insert referral → amoCRM lead + Telegram ✅
- WF-3: amoCRM deal-closed webhook → parse → commission calc (tier-based) → YooKassa payout → Telegram DM ✅
- WF-4: Monthly schedule (1st of month 12:00) → leaderboard SQL → Telegram channel post ✅

**WF-5 (bot commands /stats /qr /link) is documented in telegram-bot/bot-commands.md but not yet implemented as a workflow file.** This is flagged in the docs file itself as a quality-of-life addition.

---

## Cross-Implementation Consistency

| Feature | impl-1 | impl-2 | impl-3 |
|---------|--------|--------|--------|
| YooKassa HTTP Basic Auth | ✅ | ✅ | ✅ |
| YooKassa Idempotency-Key | ✅ | ✅ | ✅ |
| Minimum payout check (RUB) | ₽3000 | ₽1000 | ₽100 (calculated) |
| Commission rate | 20% | 20–30% tiered | 15–20% tiered |
| RU routing logic | currency=RUB or country=RU | country=RU or payout_currency=RUB | amoCRM-primary (RU-only) |
| Global payout | Stripe Connect | FirstPromoter PayPal (native) | N/A (RU-only) |
| International transfers | Wise API | N/A | N/A |

---

## Files Changed

| File | Change |
|------|--------|
| `impl-1/payout-service/tsconfig.json` | Created (new file) |
| `impl-1/payout-service/src/types.ts` | Added `status` field to `AffiliatePayoutProfile` |
| `impl-1/payout-service/src/providers/stripe.ts` | Updated Stripe API version to `2025-03-31.basil` |
| `impl-1/payout-service/src/index.ts` | Added stub `GET /payout/:id` route |
| `impl-1/refferq/src/lib/payout-router.ts` | Tightened `status` type from `string` to union |
| `impl-1/docker-compose.yml` | Removed broken `init.sql` volume mount |
| `impl-3/scripts/setup.sh` | Fixed bash operator precedence in env validation |
| `patches/impl1-dockerfile-build-fix/` | Created patch (README.md, corrected-Dockerfile, apply.sh) |

---

## No Issues Found In

- All JSON files: 14/14 pass `python3 -m json.tool` validation ✅
- All bash scripts: 8/8 pass `bash -n` syntax check ✅
- Prisma schema: valid syntax, all relations correct ✅
- PostgreSQL SQL schema (impl-3): valid DDL, triggers, views ✅
- Wise API 3-step flow: correct endpoint sequence ✅
- n8n workflow node connections: all `main` array indices match expected routing ✅
- .env.example coverage: all required service keys documented with comments ✅
