# Targeted Ads Implementations — Inspection Report

**Date:** 2026-04-16  
**Inspector:** Claude Sonnet 4.6  
**Scope:** impl-1, impl-2, impl-3

---

## Summary

| Check | impl-1 | impl-2 | impl-3 |
|-------|--------|--------|--------|
| README.md | PASS | PASS | PASS (fixed) |
| .env.example | PASS (fixed) | PASS (fixed) | PASS (fixed) |
| Python syntax | PASS (all files) | PASS (all files) | PASS (all files) |
| n8n workflow JSON | N/A | PASS (5/5 valid) | N/A |
| SQL schema | PASS (6 tables) | PASS (fixed) | PASS (6 tables) |
| docker-compose.yml | PASS | PASS | PASS (fixed) |
| API library versions | PASS | PASS | PASS (fixed) |
| Model IDs | N/A | PASS (gemini-2.5-flash) | PASS (fixed) |
| Setup scripts | PASS | PASS | PASS (fixed) |
| File references | PASS | PASS | PASS |

---

## impl-1: Full Russian Stack (Yandex+VK+Telegram / FastAPI+Celery)

### Status: PASS (1 enhancement applied)

**Architecture:** FastAPI + Celery + RedBeat. Yandex Direct v5, VK Ads (vk_api 11.10.0), Telegram Ads via eLama. ROMI-based budget rebalancing every 4h.

**Checks:**
- ✅ README.md — complete, accurate architecture diagram, API endpoint table, setup instructions
- ✅ .env.example — all required keys: AMOCRM, ROISTAT, YANDEX_DIRECT, VK_ADS, ELAMA, CALLTOUCH, TELEGRAM
- ✅ Python syntax — all 17 Python files pass `py_compile`
- ✅ SQL schema (`db/init.sql`) — 6 tables: campaigns, budget_events, audience_segments, offline_conversions, romi_snapshots, task_log; indexes correct
- ✅ docker-compose.yml — 6 services (db, redis, api, worker, beat, flower); healthchecks on all stateful services; correct Celery command with 3 queues
- ✅ Yandex Direct API v5 — `https://api.direct.yandex.com/json/v5` endpoint, correct Bearer auth
- ✅ VK Ads — `vk-api==11.10.0` in requirements.txt, API version 5.236
- ✅ eLama API — `https://api.elama.ru/v1`, async httpx client
- ✅ Setup script (`setup.sh`) — bash syntax valid, 6-step interactive setup
- ✅ Celery beat — RedBeat scheduler, 4 scheduled tasks (audience sync, budget rebalance, creative monitor, daily report)

**Fixed:**
- Added optional `ANTHROPIC_API_KEY` / `ANTHROPIC_MODEL=claude-sonnet-4-6` to `.env.example` (commented out, for future AI analysis use)

---

## impl-2: Meta+Google Dual System (n8n)

### Status: PASS (2 fixes applied)

**Architecture:** n8n orchestrator + Python FastAPI service. facebook-business v22.0.0, google-ads-python v30.0.0. ROAS-based budget rebalancing every 6h. Gemini-2.5-flash for weekly AI insights.

**Checks:**
- ✅ README.md — complete with phased implementation plan, ROAS thresholds documented, budget logic explained
- ✅ .env.example — Google Ads (developer token, OAuth2, customer ID), Meta CAPI (pixel ID, separate CAPI token), GA4, HubSpot, Gemini
- ✅ Python syntax — all 16 Python files pass `py_compile`
- ✅ n8n workflow JSON — all 5 workflows valid JSON:
  - `01-metrics-collector.json` — 6h schedule, metrics → Sheets, ROAS imbalance trigger
  - `02-budget-rebalancer.json` — 6h+30min offset, ROAS compare, human confirmation gate
  - `03-customer-match-sync.json` — Monday 03:00 UTC, HubSpot → Google+Meta audiences
  - `04-daily-report.json` — 09:00 MSK, yesterday + 7d, Monday: Gemini AI analysis
  - `05-offline-conversions.json` — every 4h, HubSpot deal stage → Google EC + Meta CAPI
- ✅ Meta CAPI v22 — `facebook-business==22.0.0`, serverside EventRequest, SHA-256 hashing
- ✅ Google Ads v30 — `google-ads==30.0.0`, GAQL queries, `load_from_dict()` config
- ✅ docker-compose.yml — n8n 1.85.4, python-api, postgres 16, scheduler (optional profile)
- ✅ Setup script — validates required env vars, auto-imports n8n workflows via API

**Fixed:**
1. `db/schema.sql` — added `\c ads_analytics;` at top so tables are created in the correct database (not the default `n8n` DB). The `00-init-dbs.sh` script creates both `n8n` and `ads_analytics`, but the schema SQL was missing the database switch command.
2. `.env.example` — added optional `ANTHROPIC_API_KEY` / `ANTHROPIC_MODEL=claude-sonnet-4-6` (commented) alongside the Gemini config section.

---

## impl-3: AI Creative Factory (Multi-Agent)

### Status: PASS (7 fixes applied)

**Architecture:** FastAPI + Celery. Creative Director (gpt-4.1) → Copy Agent (gpt-4.1-mini) + Image Agent (gpt-image-1.5). Multi-platform deploy: Meta, Google, VK, LinkedIn. Weekly competitive intel via Apify + GPT.

**Checks:**
- ✅ README.md (fixed)
- ✅ .env.example (fixed)
- ✅ Python syntax — all 11 Python files pass `py_compile`
- ✅ SQL schema (`db/init.sql`) — 6 tables: briefs, creative_directions, creatives, creative_metrics, competitive_intel, creative_library; UUID PKs, correct indexes
- ✅ docker-compose.yml (fixed)
- ✅ Setup script (fixed)
- ✅ facebook-business v22.0.0 in requirements.txt — correct
- ✅ google-ads v30.0.0 — fixed (was 25.1.0)
- ✅ vk_api 11.10.0 — fixed (was 11.9.9)
- ✅ Celery beat schedule — competitive intel (weekly Sunday), A/B monitor (daily), metrics pull (6h)

**Fixed (7 issues):**

1. **`requirements.txt` — google-ads version**: Was `google-ads==25.1.0`, corrected to `google-ads==30.0.0` (matching spec requirement of google-ads-python v30.0).

2. **`requirements.txt` — vk_api version**: Was `vk_api==11.9.9`, corrected to `vk_api==11.10.0`.

3. **`docker-compose.yml` — invalid beat scheduler**: Beat service used `django_celery_beat.schedulers:DatabaseScheduler` but `django-celery-beat` is not in requirements.txt and has no Django dependency. This would crash on startup. Fixed to use the default Celery beat scheduler (no `--scheduler` flag = `celery.beat.PersistentScheduler`).

4. **`app/celery_app.py` — missing `self` in bound task**: `deploy_approved_creatives` had `bind=True` decorator but function signature was `def deploy_approved_creatives(brief_id: str)` — missing `self` parameter. Fixed to `def deploy_approved_creatives(self, brief_id: str)`.

5. **Image model — DALL-E 3 → gpt-image-1.5**: All references updated:
   - `.env.example`: `IMAGE_MODEL=dall-e-3` → `IMAGE_MODEL=gpt-image-1.5`
   - `.env.example`: `IMAGE_SIZE=1792x1024` → `IMAGE_SIZE=1536x1024` (gpt-image-1.5 landscape size)
   - `app/agents/image_agent.py`: default model fallback, class docstring, `DALLE_SIZES` dict renamed to `IMAGE_SIZES` with correct gpt-image-1.5 dimensions (1536×1024, 1024×1536, 1024×1024), variable usage updated
   - `requirements.txt`: comment updated
   - `README.md`: 4 references updated

6. **`scripts/setup.sh` — legacy `docker-compose` command**: Used `docker-compose` (deprecated standalone binary) instead of `docker compose` (modern plugin). Also missing `set -a`/`set +a` around `source .env`. Both fixed.

7. **`.env.example` — Anthropic key added**: Optional `ANTHROPIC_API_KEY` / `ANTHROPIC_MODEL=claude-sonnet-4-6` added (commented out).

---

## Validation Results

| Artifact | Result |
|----------|--------|
| JSON (5 n8n workflows) | All valid |
| Bash syntax (4 scripts) | All valid |
| Python compile (44 files) | All valid |
| SQL tables | impl-1: 6, impl-2: 5+views, impl-3: 6 |
| docker-compose.yml services | impl-1: 6, impl-2: 4, impl-3: 5 |

---

## API Library Versions Verified

| Library | Required | impl-1 | impl-2 | impl-3 |
|---------|----------|--------|--------|--------|
| facebook-business | v22.0 | N/A | 22.0.0 ✅ | 22.0.0 ✅ |
| google-ads-python | v30.0 | N/A | 30.0.0 ✅ | 30.0.0 ✅ (fixed) |
| vk_api | v11.10 | 11.10.0 ✅ | N/A | 11.10.0 ✅ (fixed) |
| tapi-yandex-direct | v5 | 3.2.0 + REST v5 ✅ | N/A | N/A |
| Image model | gpt-image-1.5 | N/A | N/A | gpt-image-1.5 ✅ (fixed) |
| Gemini model | gemini-2.5-flash | N/A | gemini-2.5-flash ✅ | N/A |
| Claude model | claude-sonnet-4-6 | optional ✅ | optional ✅ | optional ✅ |
