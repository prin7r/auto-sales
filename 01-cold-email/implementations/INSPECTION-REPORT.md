# Cold Email Implementations — Inspection Report

**Date:** 2026-04-16  
**Inspector:** Automated inspection + fix pass  
**Scope:** impl-1 (n8n AI Pipeline), impl-2 (TypeScript Monorepo), impl-3 (Hybrid RU+Global)

---

## Summary Table

| Check | impl-1 | impl-2 | impl-3 |
|-------|--------|--------|--------|
| README completeness | PASS | PASS | PASS |
| .env.example completeness | PASS | PASS | FIXED |
| TypeScript syntax | PASS | PASS | PASS |
| n8n workflow JSON validity | PASS | N/A | PASS |
| SQL schema syntax | PASS | PASS | PASS |
| docker-compose validity | FIXED | PASS | FIXED |
| API endpoints correct | PASS | PASS | PASS |
| Model IDs | FIXED | FIXED | FIXED |
| Setup scripts syntax | PASS | PASS | PASS |
| File references valid | PASS | FIXED | FIXED |

---

## impl-1: n8n Full AI Research Pipeline

### Issues Found and Fixed

#### CRITICAL — Wrong Model IDs (3 files)

**Problem:** All Claude calls used `claude-sonnet-4-5` (non-existent model ID).

**Files fixed:**
- `ai-scripts/prompts.ts` — comment header
- `ai-scripts/reply-classifier.ts` — `buildClassificationRequest()` model field
- `n8n-workflows/workflow-1-research.json` — HTTP Request body (Claude call)
- `n8n-workflows/workflow-3-reply-monitor.json` — HTTP Request body (Claude call)

**Fix:** Replaced `claude-sonnet-4-5` → `claude-sonnet-4-6` in all 4 locations.

#### MINOR — docker-compose missing healthchecks

**Problem:** `postgres` service had no healthcheck. `n8n` service had no healthcheck. This means dependent services can't use `condition: service_healthy`.

**Fix:** Added healthchecks:
- `postgres`: `pg_isready -U postgres`, interval 10s
- `n8n`: `wget -qO- http://localhost:5678/healthz`, interval 30s, start_period 30s

### All-Clear Items

- `n8n-workflows/workflow-1-research.json` — Valid JSON, no `$undefined` expressions
- `n8n-workflows/workflow-2-sending.json` — Valid JSON, no `$undefined` expressions
- `n8n-workflows/workflow-3-reply-monitor.json` — Valid JSON, no `$undefined` expressions
- `sql/001-schema.sql` — Valid PostgreSQL, proper indexes, FK constraints, RLS policies
- `sql/002-views.sql` — Valid analytics views
- `sql/003-seed.sql` — Sample data
- `.env.example` — All keys referenced in code are present
- `scripts/setup.sh` — Bash syntax OK, prereq checks present, env validation
- `scripts/health-check.sh` — Bash syntax OK
- `scripts/import-leads.sh` — Bash syntax OK
- `scripts/dns-checklist.sh` — Bash syntax OK
- Anthropic API endpoint: `https://api.anthropic.com/v1/messages` — correct
- Anthropic version header: `2023-06-01` — valid (stable header)
- ZeroBounce endpoint: `https://api.zerobounce.net/v2/validate` — correct
- README: complete with setup, prereqs, troubleshooting table

---

## impl-2: TypeScript Monorepo

### Issues Found and Fixed

#### CRITICAL — Wrong Model IDs (3 files)

**Problem:** `claude-sonnet-4-5` used as default fallback and in documentation.

**Files fixed:**
- `packages/ai-writer/src/index.ts` — `WRITING_MODEL` default value
- `.env.example` — `ANTHROPIC_WRITING_MODEL` value
- `README.md` — all 5 occurrences (stack table + sequence flow + AI Prompts section)

**Fix:** `claude-sonnet-4-5` → `claude-sonnet-4-6`. `claude-haiku-4-5` retained (no haiku-4-6 exists).

#### CRITICAL — Missing Dockerfiles Referenced by docker-compose

**Problem:** `infra/docker-compose.yml` references `infra/Dockerfile.api` and `infra/Dockerfile.worker` which did not exist. Running `docker-compose up` would fail immediately.

**Fix:** Created both Dockerfiles with multi-stage Node.js 22 builds:
- `infra/Dockerfile.api` — builds all packages, entrypoint: `packages/api/dist/index.js`
- `infra/Dockerfile.worker` — builds all packages, entrypoint: `packages/queue/dist/worker.js`

#### MINOR — Missing Grafana Provisioning Directories

**Problem:** `infra/docker-compose.yml` mounts `./grafana/dashboards` and `./grafana/datasources` but neither directory existed. Grafana would fail to start with volume mount errors.

**Fix:** Created directories with minimal provisioning configs:
- `infra/grafana/datasources/postgres.yaml` — PostgreSQL datasource
- `infra/grafana/dashboards/provider.yaml` — Dashboard file provider

### All-Clear Items

- `packages/ai-writer/src/index.ts` — TypeScript valid, Anthropic SDK used correctly
- `packages/enrichment/src/index.ts` — Hunter.io, Jina.ai, Perplexity, ZeroBounce all use correct endpoints
- `packages/email-sender/src/index.ts` — Nodemailer + Resend fallback, DKIM signing, Redis counters
- `packages/lead-ingestion/src/index.ts` — Apollo API v1 (`/v1/mixed_people/search`) — correct
- `packages/db/prisma/schema.prisma` — Valid Prisma schema, enums match migration SQL
- `infra/migrations/001_initial.sql` — Valid PostgreSQL, enums, views, trigger
- `infra/docker-compose.yml` — Healthchecks present on postgres and redis
- `.env.example` — All keys present: DATABASE_URL, REDIS_URL, ANTHROPIC_API_KEY, DKIM keys, SMTP, GMAIL OAuth, HUNTER, APOLLO, PERPLEXITY, JINA, ZEROBOUNCE, RESEND, HUBSPOT, TELEGRAM, API_SECRET
- `scripts/setup.sh` — Bash syntax OK, checks pnpm + node + docker
- `pnpm-workspace.yaml` — valid, lists all packages

---

## impl-3: Hybrid RU+Global Enterprise

### Issues Found and Fixed

#### CRITICAL — Wrong Model IDs (3 files)

**Problem:** `claude-sonnet-4-5` used in code defaults and n8n workflow JSON.

**Files fixed:**
- `src/shared/anthropic-client.ts` — `MODELS.SONNET` default
- `.env.example` — `ANTHROPIC_MODEL` value
- `n8n-workflows/01-ru-enrichment-writing.json` — HTTP Request body

**Fix:** `claude-sonnet-4-5` → `claude-sonnet-4-6`. `claude-haiku-4-5` in `03-reply-monitor.json` retained.

#### CRITICAL — Missing Source Files Referenced in README (9 files)

**Problem:** README directory tree listed 9 files that did not exist. Code in `webhooks.ts` and other files would import from non-existent modules at runtime.

**Files created:**
- `src/ru-pipeline/trigga-client.ts` — Trigga.ru REST API client (search, INN lookup, email verify)
- `src/ru-pipeline/amocrm-client.ts` — AmoCRM v4 API client (contacts, deals, notes, OAuth refresh)
- `src/global-pipeline/apollo-client.ts` — Apollo.io v1 API client (people search, person enrich)
- `src/global-pipeline/clay-client.ts` — Clay.com webhook receiver + validation + qualification logic
- `src/global-pipeline/hubspot-client.ts` — HubSpot CRM v3 API client (contacts, deals, intent update)

**n8n workflows listed in README but missing** (noted, not blocking — Phase 2/3 workflows):
- `n8n-workflows/02-global-clay-pipeline.json` — Phase 2, not yet needed
- `n8n-workflows/04-unified-analytics.json` — Phase 3
- `n8n-workflows/05-signal-overlay.json` — Phase 3
- `scripts/deliverability-test.sh` — GlockApps integration, Phase 2

These 4 are future-phase and not needed for Phase 1 launch.

#### CRITICAL — Missing Dockerfile Referenced by docker-compose

**Problem:** `docker-compose.yml` `app` service references `Dockerfile` which did not exist.

**Fix:** Created `Dockerfile` with Node.js 22 multi-stage build targeting `dist/api/server.js`.

#### MODERATE — Missing Env Vars in .env.example

**Problem:** `docker-compose.yml` uses these env vars as `${VAR:-default}` substitutions, but they were absent from `.env.example`, leaving users to discover them by reading the compose file:
- `POSTGRES_PASSWORD`
- `REDIS_PASSWORD`
- `N8N_USER`
- `N8N_PASSWORD`
- `N8N_ENCRYPTION_KEY`
- `N8N_WEBHOOK_URL`
- `N8N_HOST_NAME`

`webhooks.ts` reads `INSTANTLY_WEBHOOK_SECRET` (line 60) but it was missing from `.env.example`.

**Fix:** Added all 8 missing variables to `.env.example` with descriptions.

#### MINOR — docker-compose n8n missing healthcheck

**Problem:** n8n service had no healthcheck, but `app` service depends on it.

**Fix:** Added healthcheck: `wget -qO- http://localhost:5678/healthz`, interval 30s.

### All-Clear Items

- `n8n-workflows/01-ru-enrichment-writing.json` — Valid JSON, no `$undefined` expressions
- `n8n-workflows/03-reply-monitor.json` — Valid JSON, no `$undefined` expressions
- `sql/001-schema.sql` — Valid PostgreSQL, uuid-ossp extension, indexes, FK, triggers
- `sql/002-supabase-events.sql` — Valid, `outreach_events` table with correct indexes
- `sql/003-analytics-views.sql` — Valid views: `v_campaign_performance`, `v_weekly_trend`, `v_hot_leads`, `v_lead_funnel`, `v_cost_estimate`
- `src/shared/anthropic-client.ts` — Anthropic SDK used correctly, JSON parsing, bilingual report
- `src/shared/zerobounce-client.ts` — correct endpoint
- `src/shared/telegram-bot.ts` — correct Telegram Bot API, HTML parse mode
- `src/shared/quality-gate.ts` — valid
- `src/global-pipeline/instantly-client.ts` — Instantly API v1, correct Auth header
- `src/ru-pipeline/coldy-client.ts` — correct structure
- `src/api/server.ts` — Hono server, analytics endpoints query Supabase REST API correctly
- `src/api/webhooks.ts` — Coldy + Instantly + Clay handlers, reply classification pipeline
- `src/workers/report-worker.ts` — weekly stats fetch from Supabase, bilingual report generation
- `scripts/setup.sh` — Bash syntax OK
- `scripts/import-workflows.sh` — Bash syntax OK
- `scripts/warmup-check.sh` — Bash syntax OK
- `.env.example` — All keys now documented (after fixes)
- Apollo.io API v1 (`/v1`) — correct (stable endpoint)
- Instantly.ai API v1 (`/api/v1`) — correct (stable endpoint)
- Coldy.ai API v1 (`/v1`) — correct
- Trigga.ru API v1 (`/v1`) — correct
- README: complete with phased rollout plan, cost breakdown, architecture principles

---

## Cross-Implementation Notes

### Model ID Policy (all impls)

| Model role | Correct ID | Status |
|-----------|-----------|--------|
| Email writing (Sonnet) | `claude-sonnet-4-6` | Fixed in all impls |
| Reply classification (Haiku) | `claude-haiku-4-5` | Correct — no haiku-4-6 exists yet |

### API Endpoints Verification

| Service | Endpoint used | Status |
|---------|-------------|--------|
| Anthropic | `https://api.anthropic.com/v1/messages` | Correct |
| Apollo.io | `https://api.apollo.io/v1/mixed_people/search` | Correct (v1 stable) |
| Instantly.ai | `https://api.instantly.ai/api/v1` | Correct |
| Perplexity | `https://api.perplexity.ai/chat/completions` | Correct |
| ZeroBounce | `https://api.zerobounce.net/v2/validate` | Correct |
| Jina.ai Reader | `https://r.jina.ai/{url}` | Correct |
| Hunter.io | `https://api.hunter.io/v2/domain-search` | Correct |
| Telegram | `https://api.telegram.org/bot{token}/sendMessage` | Correct |

### Files Created

| File | Reason |
|------|--------|
| `impl-2/infra/Dockerfile.api` | Referenced by docker-compose, was missing |
| `impl-2/infra/Dockerfile.worker` | Referenced by docker-compose, was missing |
| `impl-2/infra/grafana/datasources/postgres.yaml` | Mounted by docker-compose, was missing |
| `impl-2/infra/grafana/dashboards/provider.yaml` | Mounted by docker-compose, was missing |
| `impl-3/Dockerfile` | Referenced by docker-compose app service, was missing |
| `impl-3/src/ru-pipeline/trigga-client.ts` | Listed in README, needed for RU pipeline |
| `impl-3/src/ru-pipeline/amocrm-client.ts` | Listed in README, needed for RU pipeline |
| `impl-3/src/global-pipeline/apollo-client.ts` | Listed in README, needed for global pipeline |
| `impl-3/src/global-pipeline/clay-client.ts` | Listed in README, webhook handler depends on it |
| `impl-3/src/global-pipeline/hubspot-client.ts` | Listed in README, needed for CRM sync |

### Fixes Not Made (Out of Scope / By Design)

- **impl-3 n8n workflows 02, 04, 05** — Phase 2/3 features not yet needed; noted in README
- **impl-3 `scripts/deliverability-test.sh`** — GlockApps Phase 2 script; not blocking launch
- **impl-2 `APOLLO_BASE_URL` vs `APOLLO_API_KEY`** — Both present; `APOLLO_BASE_URL` is informational, actual URL is hardcoded in `lead-ingestion/src/index.ts` correctly at `/v1/mixed_people/search`
- **Anthropic API header `anthropic-version: 2023-06-01`** in impl-1 n8n workflows — This is the documented required header value for the Anthropic API (it pins the response format, not the model); it is correct.
