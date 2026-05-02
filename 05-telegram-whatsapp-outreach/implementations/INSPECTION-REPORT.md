# Inspection Report — Telegram/WhatsApp Outreach Implementations

**Date:** 2026-04-16  
**Scope:** All 3 implementations in `05-telegram-whatsapp-outreach/implementations/`

---

## Summary

| # | Impl | Status | Bugs Fixed | Warnings |
|---|------|--------|------------|---------|
| 1 | Russia CRM Stack (Kommo + Wazzup + BotHelp) | PASS (1 fix) | 1 | 1 |
| 2 | AI Sales Agent with Claude | PASS (2 fixes) | 2 | 0 |
| 3 | WhatsApp-Primary Global Stack with CTWA | PASS (4 fixes) | 4 | 1 |

---

## impl-1: Russia CRM Stack (Kommo + Wazzup + BotHelp)

### Checklist

| Item | Status | Notes |
|------|--------|-------|
| README.md | PASS | Complete: architecture, setup, stack, drip schedule, API endpoints |
| .env.example | PASS | All required vars: Kommo, Wazzup, BotHelp, Telegram Bot, Cal.com |
| Python syntax (FastAPI, no aiogram) | PASS | All `.py` files pass `py_compile` |
| n8n workflow JSON | PASS | Both JSONs valid: `wazzup-lead-intake.json`, `bothelp-drip-sync.json` |
| SQL schema | PASS | Tables: leads, messages, drip_events, qualification_questions, weekly_snapshots. Parens balanced. |
| docker-compose.yml | PASS | All 6 services: db (pg16), redis, api, worker, beat, n8n. Health checks on db + redis. |
| API endpoints | PASS | GET /health, POST /webhooks/wazzup, POST /webhooks/kommo, GET /api/analytics, POST /api/broadcast, GET /api/available-slots |
| Model IDs | N/A | No LLM calls — qualification is rule-based Salesbot |
| Wazzup API | PASS | `WAZZUP_API_BASE = "https://api.wazzup24.com/v3"` — correct v3 endpoint |
| Kommo API | PASS | `/api/v4/contacts`, `/api/v4/leads` — correct v4 paths |
| BotHelp API | PASS | `https://bothelp.io/api/v1` — correct base |
| Setup script | PASS | `setup.sh` passes `bash -n` syntax check. 7-step flow. |
| Telethon / Pyrofork | PASS | No Telethon. Bot alerts use plain `httpx` against Telegram Bot API. |

### Bug Fixed

**`app/core/config.py` — Missing `report_look_back_days` field**

`.env.example` declares `REPORT_LOOK_BACK_DAYS=30` but the `Settings` class did not include it, causing a pydantic-settings warning and the value being silently ignored. Added:
```python
# Analytics
report_look_back_days: int = 30
```

### Warning

- `app/services/salesbot.py` uses an in-memory dict `_sessions` for qualification state. Works single-instance but will lose sessions on restart or across multiple workers. README says "replace with Redis for multi-instance" — acceptable for now.

---

## impl-2: AI Sales Agent with Claude

### Checklist

| Item | Status | Notes |
|------|--------|-------|
| README.md | PASS (fixed) | Model ID updated (see below) |
| .env.example | PASS | All required vars: Anthropic, Telegram, WhatsApp Cloud API, Redis, PostgreSQL, Cal.com, Kommo |
| Python syntax (aiogram v3, FastAPI) | PASS | All `.py` files pass `py_compile` |
| n8n workflow JSON | N/A | No n8n workflows in impl-2 (uses direct webhook integration) |
| SQL schema | PASS | Tables: conversations, messages, bant_scores, leads, rep_handoffs, ab_results. Triggers for updated_at. GENERATED ALWAYS column for total_score. |
| docker-compose.yml | PASS (fixed) | Postgres password now fails-fast with error message if not set |
| API endpoints | PASS | GET /health, POST /webhook/telegram, GET /webhook/whatsapp (verify), POST /webhook/whatsapp |
| Model ID — claude-4.5-haiku-20251001 | PASS | `llm_model: str = "claude-4.5-haiku-20251001"` in config.py and .env.example |
| Aiogram v3 | PASS | Uses `aiogram==3.15.0`, `Router`, `Dispatcher`, `Update.model_validate()` — all v3 API |
| WhatsApp Cloud API | PASS | `WA_API_BASE = "https://graph.facebook.com/v21.0"` |
| Setup script | PASS | Validates required env vars, waits for pg/redis health, seeds KB |
| Telethon / Pyrofork | PASS | No Telethon. Telegram via Aiogram v3 only. |

### Bugs Fixed

**1. `README.md` — Stale model ID `claude-4.5-haiku` in description text**

Lines 9 and 15 referenced `claude-4.5-haiku` (no date suffix). Updated to `claude-4.5-haiku-20251001` to match the actual model ID used in `src/config.py` and `.env.example`.

**2. `docker-compose.yml` — Postgres password silent failure**

`POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}` silently created an empty-password postgres container if `.env` was incomplete. Changed to:
```yaml
POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?POSTGRES_PASSWORD must be set in .env}
```
This causes `docker compose up` to fail immediately with a clear error if the var is missing.

---

## impl-3: WhatsApp-Primary Global Stack with CTWA

### Checklist

| Item | Status | Notes |
|------|--------|-------|
| README.md | PASS | Complete: architecture, CTWA setup, routing logic, WhatsApp Flows, drip schedule |
| .env.example | PASS (fixed) | Fixed model ID; added missing TELEGRAM_REPORT_CHANNEL_ID |
| Python syntax (FastAPI) | PASS | All `.py` files pass `py_compile` |
| n8n workflow JSON | PASS | `whatsapp_lead_router.json` valid JSON. Nodes: CTWA webhook → Apollo enrichment → ICP scoring → Russia routing → WA welcome → HubSpot |
| SQL schema | PASS | Tables: leads, conversations, flow_responses, drip_enrollments, qualification_scores, outreach_analytics. UUIDs as PKs. |
| docker-compose.yml | PASS (fixed) | Added health check to `api` service |
| API endpoints | PASS | GET+POST /webhook/whatsapp, POST /webhook/hubspot (doc), GET /api/leads, GET /api/leads/{id}, POST /api/leads/{id}/qualify, POST /api/messages/send, GET /api/analytics, GET /health |
| Model ID — claude-haiku-4-5-20251001 | PASS (fixed) | Fixed wrong ID in .env.example and code default |
| WhatsApp Cloud API | PASS | `WA_API_VERSION = "v20.0"`, correct message payload structure |
| HubSpot CRM v3 | PASS | `/crm/v3/objects/contacts`, `/crm/v3/objects/deals` — correct HubSpot v3 API |
| Apollo.io v1 | PASS | `https://api.apollo.io/v1/mixed_people/search` |
| Setup script | PASS | Validates required env vars, template submission |
| Telethon / Pyrofork | PASS | No Telethon. Telegram routing uses plain httpx POST to Telegram Bot API. |

### Bugs Fixed

**1. `.env.example` — Wrong model ID `claude-haiku-4-5`**

The `AI_QUALIFICATION_MODEL` was set to `claude-haiku-4-5` which is not a valid Anthropic model ID. Fixed to `claude-haiku-4-5-20251001`.

**2. `app/agent/qualification.py` line 52 — Wrong default model ID**

```python
# Before
self.model = os.environ.get("AI_QUALIFICATION_MODEL", "claude-haiku-4-5")
# After
self.model = os.environ.get("AI_QUALIFICATION_MODEL", "claude-haiku-4-5-20251001")
```

**3. `.env.example` — Missing `TELEGRAM_REPORT_CHANNEL_ID` variable**

`app/whatsapp/flows.py` reads `os.environ.get("TELEGRAM_REPORT_CHANNEL_ID")` for sales team notifications but this variable was not documented in `.env.example`. Added with placeholder value.

**4. `docker-compose.yml` — No health check on `api` service**

All other services had health checks (`db`, `redis`) but the `api` container did not. Added:
```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 20s
```

### Warning

- `app/agent/qualification.py` uses `anthropic.Anthropic(...)` (synchronous client) in `respond()`, which is called via FastAPI `background_tasks.add_task()`. This works since background tasks accept sync functions, but switching to `anthropic.AsyncAnthropic` would be cleaner.

---

## Cross-Cutting Checks

| Check | Result |
|-------|--------|
| No Telethon anywhere | PASS — all Telegram access via Aiogram v3 or Bot API HTTP |
| No GPT-4/GPT-3.5/2024 models | PASS — only claude-4.5-haiku-20251001, claude-haiku-4-5-20251001 |
| No Pyrofork needed (no MTProto) | PASS — no personal account MTProto required; Wazzup handles that |
| n8n JSONs valid | PASS — all 3 files parse cleanly |
| Bash scripts syntax | PASS — all 3 setup scripts pass `bash -n` |
| Python syntax | PASS — all Python files pass `py_compile` |
| SQL parenthesis balance | PASS — all 3 schema files balanced |
| .pyc / __pycache__ committed | WARNING — stale pyc files present in impl-2 and impl-3; add `.gitignore` with `**/__pycache__/` and `**/*.pyc` |

---

## Files Changed

| File | Change |
|------|--------|
| `impl-1/app/core/config.py` | Added `report_look_back_days: int = 30` to Settings |
| `impl-2/README.md` | Updated model ID references from `claude-4.5-haiku` to `claude-4.5-haiku-20251001` |
| `impl-2/docker-compose.yml` | Changed postgres password to fail-fast `${POSTGRES_PASSWORD:?...}` |
| `impl-3/.env.example` | Fixed `AI_QUALIFICATION_MODEL` from `claude-haiku-4-5` to `claude-haiku-4-5-20251001`; added `TELEGRAM_REPORT_CHANNEL_ID` |
| `impl-3/app/agent/qualification.py` | Fixed default model ID from `claude-haiku-4-5` to `claude-haiku-4-5-20251001` |
| `impl-3/docker-compose.yml` | Added health check to `api` service |
