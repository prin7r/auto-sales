# PPC Search Ads — Implementation Inspection Report

**Date:** 2026-04-16  
**Scope:** impl-1 (Hybrid Multi-Platform Orchestrator), impl-2 (Custom Python Microservice), impl-3 (Yandex-First + n8n Bridge)  
**Inspector:** automated audit

---

## Summary

| Check | impl-1 | impl-2 | impl-3 |
|-------|--------|--------|--------|
| README.md | FIXED | PASS | PASS |
| .env.example completeness | FIXED | PASS | FIXED |
| Python syntax (all .py) | PASS | PASS | PASS |
| n8n workflow JSON validity | PASS | PASS | PASS |
| SQL schema | FIXED | PASS | PASS |
| docker-compose.yml | PASS | PASS | PASS |
| API endpoints (Google Ads v30, Yandex v5, amoCRM v4) | FIXED | FIXED | PASS |
| Model IDs (claude-sonnet-4-6) | PASS | PASS | PASS |
| Marin Software references | NONE | NONE | NONE |
| Setup scripts | PASS | PASS | FIXED |
| File reference accuracy | FIXED | PASS | PASS |

---

## Bugs Fixed

### impl-1 — Hybrid Multi-Platform Orchestrator

#### FIX 1: Google Ads library version in docstring (critical correctness)
- **File:** `scripts/google_ads_client.py` line 3
- **Before:** `Wraps google-ads-python v22 for campaigns, SQR, negative keywords, offline conversions.`
- **After:** `Wraps google-ads-python v30 for campaigns, SQR, negative keywords, offline conversions.`
- **Why:** requirements.txt pins `google-ads>=25.0.0` (now bumped to v30). The v22 docstring was stale and misleading.

#### FIX 2: google-ads version pin (spec requires v30)
- **File:** `requirements.txt` line 2
- **Before:** `google-ads>=25.0.0`
- **After:** `google-ads>=30.0.0`
- **Why:** The task spec explicitly requires google-ads-python v30.

#### FIX 3: n8n port mismatch between docker-compose and .env.example
- **File:** `.env.example` lines 66–67
- **Before:** `N8N_PORT=5678` / `WEBHOOK_URL=http://localhost:5678`
- **After:** `N8N_PORT=5679` / `WEBHOOK_URL=http://localhost:5679`
- **Why:** `docker-compose.yml` configures n8n to listen on port 5679 (both `N8N_PORT` default and `ports: "5679:5679"`). If a user copied `.env.example` verbatim, n8n would fail to start because the declared port 5678 and published port 5679 would not match.

#### FIX 4: README references non-existent `weekly_report.py`
- **File:** `README.md` file structure section
- **Removed:** `│   └── weekly_report.py  # Unified cross-platform performance report`
- **Why:** The file does not exist in `scripts/`. This would confuse users during setup.

#### FIX 5: Missing UNIQUE constraint on `negative_keywords` breaks `ON CONFLICT DO NOTHING`
- **File:** `schemas/ppc_pipeline.sql`
- **Added:** `UNIQUE(platform, campaign_id, keyword, match_type)` to `negative_keywords` table
- **Why:** Both `google_ads_client.py` and `yandex_direct_client.py` use `ON CONFLICT DO NOTHING` when inserting negative keywords. Without a unique constraint, PostgreSQL never detects a conflict — duplicate rows accumulate silently across runs.

---

### impl-2 — Custom Python Microservice

#### FIX 6: Google Ads library version in docstring (spec requires v30)
- **File:** `scripts/google_ads_client.py` line 3
- **Before:** `Official google-ads-python v25 wrapper.`
- **After:** `Official google-ads-python v30 wrapper.`

#### FIX 7: google-ads version pin (spec requires v30)
- **File:** `requirements.txt` line 1
- **Before:** `google-ads>=25.0.0`
- **After:** `google-ads>=30.0.0`

---

### impl-3 — Yandex-First + n8n Bridge

#### FIX 8: `setup.sh` uses legacy `docker-compose` (v1) instead of `docker compose` (v2)
- **File:** `setup.sh`
- **Before:** `docker-compose up -d postgres` / `docker-compose up -d n8n scripts`
- **After:** `docker compose up -d postgres` / `docker compose up -d n8n scripts`
- **Why:** The Docker Compose v1 standalone binary (`docker-compose`) is deprecated and removed from Docker Desktop 4.33+. impl-1 and impl-2 both use `docker compose`. Inconsistency would cause setup failures on modern Docker installations.

#### FIX 9: Missing `YANDEX_OAUTH_TOKEN` env var in `.env.example`
- **File:** `.env.example`
- **Added:** `YANDEX_OAUTH_TOKEN=your_yandex_metrica_oauth_token` with explanatory comment
- **Why:** `amocrm_sync.py` references `os.environ.get('YANDEX_METRICA_TOKEN', os.environ.get('YANDEX_OAUTH_TOKEN', ''))` as a fallback. Without this variable documented, the fallback is invisible to operators.

#### FIX 10: `scripts/Dockerfile` CMD clarification
- **File:** `scripts/Dockerfile`
- **Added:** Comment block explaining that `sleep infinity` is intentional — scripts are invoked by n8n workflows (01–05), not by a scheduler inside the container. Usage instructions added for standalone runs.
- **Why:** `CMD ["sleep", "infinity"]` with no explanation looks like an incomplete template. The comment prevents future maintainers from replacing it with a broken scheduler.

---

## No Issues Found

The following checks passed without changes:

- **All 21 Python files:** syntax-valid (`ast.parse` clean on all)
- **All 12 n8n workflow JSON files:** valid JSON
- **All bash scripts:** pass `bash -n` syntax check
- **No Marin Software references:** codebase clean (Marin Software is shut down — confirmed absent)
- **Model IDs:** all files use `claude-sonnet-4-6` as default; no legacy model strings (no gpt-4, gpt-4-turbo, gpt-3.5, claude-2, claude-instant)
- **Yandex Direct API:** all implementations use v5 JSON-RPC (`https://api.direct.yandex.com/json/v5/`)
- **amoCRM OAuth v2:** impl-1 uses Bearer token (standard amoCRM OAuth v2 access token); impl-2 validates via `refresh_token` grant flow; impl-3 uses Bearer token — all correct
- **Google Ads API pattern:** all Google Ads clients use `GoogleAdsClient.load_from_dict()` with GAQL queries via `GoogleAdsService` — correct for google-ads-python SDK
- **Docker Compose health checks:** all postgres services have `pg_isready` healthchecks with `depends_on: condition: service_healthy`
- **HubSpot API:** uses v3 CRM objects API (`/crm/v3/objects/`) with Bearer token — correct
- **PostgreSQL schemas:** all three schemas are syntactically valid SQL; indexes defined; no missing table references in INSERT statements

---

## Architecture Notes (No Changes Required)

**impl-1:** n8n is the primary orchestrator. Python scripts are mounted read-only into the n8n container and invoked via Execute Command nodes. Port 5679 (not 5678) is used to avoid collisions with default n8n ports.

**impl-2:** APScheduler runs inside the `microservice` Docker container. All jobs are defined in `scheduler.py`. The `campaign_monitor.py`, `hubspot_sync.py`, `amocrm_sync.py`, and `copy_generator.py` all expose the named functions (`run_hourly_check`, `sync_closed_won_deals`, `sync_recent_conversions`, `run_weekly_copy_generation`) that the scheduler imports — verified present.

**impl-3:** n8n workflows (01–05) drive all scheduled actions. The `scripts` container runs `sleep infinity` as a base image for n8n HTTP/Execute-Command invocations. This is the intended architecture, not a missing scheduler.

---

## .env Coverage Verification

### impl-1
Required env vars in code vs `.env.example`:
- Google Ads: `DEVELOPER_TOKEN`, `CLIENT_ID`, `CLIENT_SECRET`, `REFRESH_TOKEN`, `CUSTOMER_ID`, `LOGIN_CUSTOMER_ID` — all present
- Yandex Direct: `YANDEX_DIRECT_TOKEN`, `YANDEX_DIRECT_LOGIN`, `YANDEX_METRICA_TOKEN`, `YANDEX_METRICA_COUNTER_ID` — all present
- Anthropic: `ANTHROPIC_API_KEY`, `CLAUDE_MODEL` — present
- HubSpot: `HUBSPOT_ACCESS_TOKEN`, `HUBSPOT_PORTAL_ID`, `HUBSPOT_GOOGLE_ADS_CONVERSION_ACTION_ID` — present
- amoCRM: `AMOCRM_DOMAIN`, `AMOCRM_ACCESS_TOKEN`, `AMOCRM_CLOSED_STAGE_IDS`, `YANDEX_METRICA_GOAL_ID` — present
- Slack: `SLACK_WEBHOOK_URL`, `SLACK_CHANNEL` — present
- Telegram: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_ALERT_CHAT_ID`, `TELEGRAM_APPROVAL_CHAT_ID` — present
- PostgreSQL: all 5 vars present
- n8n: all vars present (port fixed in FIX 3)

### impl-2
Required env vars in code vs `.env.example`:
- All Google Ads, Yandex, Anthropic, HubSpot, amoCRM, Slack, PostgreSQL vars present
- No Telegram (Slack-only for impl-2) — matches README intent

### impl-3
Required env vars in code vs `.env.example`:
- Yandex Direct, Yandex Metrica, Anthropic, amoCRM, Telegram, Google Sheets, n8n, PostgreSQL — all present
- `YANDEX_OAUTH_TOKEN` — added (FIX 9)
- No HubSpot, no Google Ads (Yandex-first architecture — intentional)
