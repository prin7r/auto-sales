# Freelance Platforms — Implementation Inspection Report

**Date:** 2026-04-16  
**Implementations inspected:** impl-1 (n8n Multi-Platform), impl-2 (SaaS Hybrid RU+Global), impl-3 (Intelligence Platform)

---

## Overall Status

| # | Implementation | JSON | SQL | Code | Docker | Env | Status |
|---|---|---|---|---|---|---|---|
| 1 | n8n Multi-Platform | PASS | PASS | PASS | PASS | PASS | PASS (1 minor fix) |
| 2 | SaaS Hybrid RU+Global | PASS | PASS | PASS | PASS | PASS | PASS (1 minor fix) |
| 3 | Intelligence Platform | PASS | FIXED | FIXED | FIXED | PASS | FIXED (4 bugs) |

---

## impl-1: n8n Multi-Platform Freelance Lead Monitor

### Checklist

| Item | Status | Notes |
|------|--------|-------|
| README.md | PASS | Complete with prerequisites, step-by-step setup, troubleshooting |
| .env.example | PASS | Vollna, OpenRouter, Telegram, Google Sheets — all present |
| TypeScript (Deno) | PASS | score-job.ts, generate-proposal.ts, test-pipeline.ts — all valid |
| n8n workflow JSON | PASS | workflow.json valid, 28 nodes, correct structure |
| SQL schema | PASS | init.sql — valid PostgreSQL DDL with views and constraints |
| docker-compose.yml | PASS | n8n 1.88.0 pinned, postgres profile optional, healthchecks present |
| API endpoints | PASS | OpenRouter `https://openrouter.ai/api/v1/chat/completions` correct |
| Model IDs | PASS | `anthropic/claude-haiku-4-5` (scoring), `anthropic/claude-sonnet-4-6` (proposals) |
| Setup scripts | PASS | Documented in README; standalone Deno scripts work |
| File references | MINOR | README mentions `scripts/batch-sheets-writer.ts` — was missing |

### Fixes Applied

- **Created** `scripts/batch-sheets-writer.ts` — a working Deno batch writer for Google Sheets rate-limit mitigation (referenced in README troubleshooting section).

---

## impl-2: SaaS Hybrid RU+Global

### Checklist

| Item | Status | Notes |
|------|--------|-------|
| README.md | PASS | Complete dual-track architecture, 30-day strategy |
| .env.example | PASS | Vollna, WorkSonar, OpenRouter, HubSpot, Telegram, Postgres — all present |
| Python | PASS | hubspot-pipeline-setup.py valid syntax, correct HubSpot v3 API |
| n8n workflows (4) | PASS | All 4 JSON files valid: Vollna sync, WorkSonar sync, proposal gen, daily digest |
| SQL schema | PASS | db/schema.sql — valid PostgreSQL with trigger function, views |
| docker-compose.yml | PASS | n8n 1.85.4 pinned, postgres for n8n persistence, redis profile |
| API endpoints | PASS | OpenRouter, HubSpot v3 (`/crm/v3/`), Telegram — all correct |
| Model IDs | PASS | `anthropic/claude-haiku-4-5` and `anthropic/claude-sonnet-4-6` via env vars |
| Setup scripts | PASS | setup.sh and telegram-bot-setup.sh valid bash with `set -euo pipefail` |
| File references | MINOR | README/structure mention `n8n/credentials/credentials-template.json` — was missing |

### Fixes Applied

- **Created** `n8n/credentials/credentials-template.json` — credential configuration template for all 5 credential types (OpenRouter, Telegram, HubSpot, Google Sheets, Vollna webhook).

---

## impl-3: Intelligence Platform (Apify + Tavily + Anthropic + Metabase)

### Checklist

| Item | Status | Notes |
|------|--------|-------|
| README.md | PASS | Architecture, phase plan, cost breakdown, scoring formula |
| .env.example | PASS | Apify, Anthropic, Tavily, WorkSonar, BrightData, Telegram, HubSpot all present |
| Python | PASS | All 6 Python source files pass syntax check |
| n8n workflows (2) | PASS | Both JSONs valid (03-hubspot-sync.json was missing — see below) |
| SQL schema (001) | FIXED | `company_kb` table lacked UNIQUE constraint — `ON CONFLICT DO NOTHING` was a no-op |
| SQL views (002) | PASS | Intelligence scoring formula, all analytics views valid |
| docker-compose.yml | FIXED | `Dockerfile.python` missing; n8n database `n8n_freelance` not auto-created |
| API endpoints | PASS | Apify `https://api.apify.com/v2`, Tavily `https://api.tavily.com/search`, Anthropic SDK |
| Model IDs | PASS | `claude-sonnet-4-6` (proposals), `claude-haiku-4-5` (env var) |
| Setup scripts | FIXED | `import-workflows.sh` and `test-actors.sh` were missing |
| File references | PARTIAL | Several stub files still missing (noted below — non-critical) |

### Bugs Found and Fixed

#### Bug 1 — CRITICAL: `researcher.py` line 44 — query string bug

**File:** `src/intelligence/researcher.py`

```python
# BEFORE (bug): produces literal string "list" in query
f"B2B company marketing analytics {title.split()[:4].__class__.__name__} 2026"

# AFTER (fixed):
f"B2B company marketing analytics {' '.join(title.split()[:4])} 2026"
```

**Impact:** Every Tavily search query had the word `"list"` in it instead of the actual job title keywords, making all research useless.

#### Bug 2 — HIGH: `daily_digest.py` — header sent twice to Telegram

**File:** `src/intelligence/daily_digest.py`

```python
# BEFORE (bug): messages = [header] prepopulated then appended again
messages = [header]
current_message = header
# ... loop appending to current_message ...
if current_message:
    messages.append(current_message)  # header+jobs added again
# Result: header sent twice (once alone, once with jobs)

# AFTER (fixed):
messages = []
current_message = header
# ... same loop ...
if current_message:
    messages.append(current_message)  # only sends header+jobs once
```

**Impact:** Every daily digest sent two Telegram messages — the first was a bare header, the second was the full digest. Cosmetically broken, confusing.

#### Bug 3 — HIGH: `sql/001-schema.sql` + `load_company_kb.py` — no-op deduplication

**File:** `sql/001-schema.sql`

```sql
-- BEFORE: no UNIQUE constraint on company_kb
CREATE TABLE IF NOT EXISTS company_kb (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  category TEXT NOT NULL,
  title TEXT NOT NULL,
  ...
);

-- AFTER: added UNIQUE constraint
CREATE TABLE IF NOT EXISTS company_kb (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  category TEXT NOT NULL,
  title TEXT NOT NULL,
  ...
  UNIQUE (category, title)
);
```

**File:** `src/intelligence/load_company_kb.py`

```python
# BEFORE: ON CONFLICT DO NOTHING with no unique key = always inserts (duplicates every run)
ON CONFLICT DO NOTHING

# AFTER: upsert on the new unique constraint
ON CONFLICT (category, title) DO UPDATE SET
    content = EXCLUDED.content,
    tags = EXCLUDED.tags
```

**Impact:** Running `load_company_kb.py` more than once would have inserted duplicate KB entries, inflating all proposal prompts with repeated content and corrupting the knowledge base.

#### Bug 4 — HIGH: `docker-compose.yml` — missing Dockerfile and database

**Issues:**
1. `api` service referenced `dockerfile: Dockerfile.python` which did not exist — `docker compose up` would fail immediately.
2. n8n required database `n8n_freelance`, Metabase required `metabase_freelance` — neither was auto-created on `docker compose up`, causing n8n to crash on startup.

**Fixes:**
- **Created** `Dockerfile.python` — Python 3.12-slim with psycopg2, uvicorn, FastAPI.
- **Created** `scripts/create-multiple-dbs.sh` — PostgreSQL init script that creates `n8n_freelance` and `metabase_freelance` automatically on first container start.
- **Updated** `docker-compose.yml` postgres service to mount `create-multiple-dbs.sh` as an init script.

### Missing Files (Documented, Non-Critical Stubs)

The following files are referenced in the README directory structure but were not implemented. They represent planned functionality, not bugs in the existing code:

| File | Status | Note |
|------|--------|------|
| `src/collectors/worksonar_collector.py` | MISSING | WorkSonar has no public API; manual Telegram forwarding used |
| `src/collectors/brightdata_collector.py` | MISSING | Optional advanced feature |
| `src/proposals/templates.py` | MISSING | Templates are inline in generator.py |
| `src/proposals/quality_gate.py` | MISSING | Quality check is inline in `_parse_proposal_response()` |
| `src/api/analytics.py` | MISSING | Analytics is inline in server.py |
| `company-kb/portfolio.md` | MISSING | Portfolio content is in load_company_kb.py and YAML files |
| `n8n-workflows/03-hubspot-sync.json` | MISSING | HubSpot sync not yet implemented as n8n workflow |

**Created** (from missing scripts that ARE critical to setup flow):
- `scripts/import-workflows.sh` — imports n8n workflows via REST API (referenced in README Quick Start step 7)
- `scripts/test-actors.sh` — tests Apify and API connectivity (referenced in README Quick Start step 6)

---

## Model ID Verification (All Implementations)

| Location | Model | Status |
|----------|-------|--------|
| impl-1 `.env.example` SCORING_MODEL | `anthropic/claude-haiku-4-5` | CORRECT |
| impl-1 `.env.example` PROPOSAL_MODEL | `anthropic/claude-sonnet-4-6` | CORRECT |
| impl-1 `workflow.json` score node | `anthropic/claude-haiku-4-5` | CORRECT |
| impl-1 `workflow.json` proposal node | `anthropic/claude-sonnet-4-6` | CORRECT |
| impl-2 `.env.example` SCORING_MODEL | `anthropic/claude-haiku-4-5` | CORRECT |
| impl-2 `.env.example` PROPOSAL_MODEL | `anthropic/claude-sonnet-4-6` | CORRECT |
| impl-3 `.env.example` ANTHROPIC_MODEL | `claude-sonnet-4-6` | CORRECT |
| impl-3 `.env.example` ANTHROPIC_HAIKU_MODEL | `claude-haiku-4-5` | CORRECT |
| impl-3 `generator.py` MODEL default | `claude-sonnet-4-6` | CORRECT |

No legacy (2023/2024) models found anywhere.

---

## Files Created/Modified Summary

### Created
- `impl-1/scripts/batch-sheets-writer.ts`
- `impl-2/n8n/credentials/credentials-template.json`
- `impl-3/Dockerfile.python`
- `impl-3/scripts/create-multiple-dbs.sh`
- `impl-3/scripts/import-workflows.sh`
- `impl-3/scripts/test-actors.sh`

### Modified
- `impl-3/src/intelligence/researcher.py` — fixed query string bug (`.split()[:4].__class__.__name__` → `' '.join(.split()[:4])`)
- `impl-3/src/intelligence/daily_digest.py` — fixed double-header bug (`messages = [header]` → `messages = []`)
- `impl-3/sql/001-schema.sql` — added `UNIQUE (category, title)` to `company_kb`
- `impl-3/src/intelligence/load_company_kb.py` — changed `ON CONFLICT DO NOTHING` to `ON CONFLICT (category, title) DO UPDATE SET ...`
- `impl-3/docker-compose.yml` — mounted `create-multiple-dbs.sh` init script in postgres service
