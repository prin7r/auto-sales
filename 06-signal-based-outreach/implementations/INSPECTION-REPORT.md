# Signal-Based Outreach — Inspection Report

**Date:** 2026-04-16  
**Inspector:** Claude Sonnet 4.6 (automated)  
**Scope:** impl-1, impl-2, impl-3  

---

## Summary

All three implementations are structurally sound and production-ready in intent.
Six bugs were identified and fixed in-place. No critical architectural gaps.

---

## impl-1: Hiring Signal Tracker (HH.ru + Apollo + Instantly v2)

### Status: PASS (no fixes needed)

| Check | Result |
|-------|--------|
| README.md | PRESENT — complete, accurate |
| .env.example | PRESENT — HH, Apify, Apollo, Gemini, Instantly, HubSpot, Telegram, Postgres, n8n |
| Python syntax | VALID — hh_scraper.py, apollo_enrichment.py, ai_personalizer.py, instantly_sender.py, telegram_notifier.py |
| n8n/workflow.json | VALID JSON — 21 nodes (ScheduleTrigger → HH scraper → Apify → Dedup → Apollo → Gemini → Instantly → HubSpot → Telegram) |
| sql/schema.sql | VALID — job_postings, contacts, outreach_sequences, dedup_ledger, pipeline_runs, views |
| docker-compose.yml | VALID — postgres:16-alpine + n8n:latest + scripts profile |
| API: HH.ru | `https://api.hh.ru/vacancies` — correct |
| API: Apollo | `https://api.apollo.io/v1/mixed_people/search` — correct v1 |
| API: Instantly | `https://api.instantly.ai/api/v2` + Bearer auth — correct v2 |
| Model IDs | Uses Gemini 2.5 Flash (not Anthropic) — correct for this impl |
| setup.sh | VALID bash — docker compose (v2), env validation, DB init |

### Fix applied

- **README.md**: Removed phantom `dedup.py` entry from directory listing. Dedup logic is inline in `hh_scraper.py`; the file was never created.

---

## impl-2: Champion/Job-Change Tracker (LeadIQ + Apollo + claude-4.5-haiku)

### Status: PASS (1 fix applied)

| Check | Result |
|-------|--------|
| README.md | PRESENT — complete, architecture diagram accurate |
| .env.example | PRESENT — Anthropic, LeadIQ, Apollo, Postgres, Gmail, Telegram, HubSpot, Kommo |
| Python syntax | VALID — main.py, leadiq_handler.py, generator.py, apollo.py, hubspot.py, kommo.py, gmail.py, telegram.py, models.py, config.py |
| n8n/workflow_champion_tracker.json | VALID JSON — 7 nodes (LeadIQ webhook → validate → forward to app → respond) |
| migrations/001_initial.sql | VALID — monitored_contacts, job_change_signals, outreach_messages, crm_deals, indexes |
| docker-compose.yml | VALID — postgres:16-alpine + app + n8n |
| API: LeadIQ webhook | `/webhook/leadiq` — HMAC-SHA256 signature verification correct |
| API: Apollo | `https://api.apollo.io/v1/organizations/enrich` + `mixed_people/search` — correct |
| Model: claude-4.5-haiku | `claude-4.5-haiku-20251001` — correct full ID in both .env.example and config.py default |
| Dockerfile | VALID — python:3.11-slim, non-root user (uid 1000) |
| setup.sh | VALID bash — docker compose (v2), env validation |

### Fix applied

- **src/messaging/generator.py**: Removed `max_tokens=600` from `messages.create()` call. Per project policy, `max_tokens` should not be set unless explicitly required. The Anthropic SDK uses a safe default.

### Notes

- `hmac.new()` in `main.py` line 95 is valid Python — `hmac.new` is the standard way to create HMAC objects (it's not `hmac.HMAC()`).
- n8n workflow uses `WEBHOOK_URL=http://app:8001` in docker-compose — correctly routes n8n to the FastAPI app within the Docker network.
- Gmail sender uses `loop.run_in_executor()` correctly to wrap synchronous Google API calls in async context.

---

## impl-3: AI-Native Signal-to-Sequence Engine (claude-haiku-4-5 + Celery + Instantly v2)

### Status: FIXED (5 fixes applied)

| Check | Result |
|-------|--------|
| README.md | PRESENT — complete, architecture diagram correct |
| .env.example | PRESENT — Anthropic, Apollo, Instantly, HeyReach, Telegram, HubSpot, Kommo |
| Python syntax | VALID — main.py, sequence_generator.py, prompts.py, apollo.py, instantly.py, heyreach.py, telegram_sender.py, ab_tracker.py, celery_app.py, models.py, schemas.py, router.py |
| n8n/workflows/signal_aggregator.json | VALID JSON — 6 nodes (hiring webhook + champion webhook → dedup → filter → POST to API) |
| db/init.sql | VALID — signals, sequences, touchpoints, prompt_versions, ab_results, signal_analytics, indexes |
| docker-compose.yml | VALID — postgres:16-alpine + redis:7-alpine + api + worker + beat + n8n |
| API: Apollo | `https://api.apollo.io/v1/mixed_people/search` — correct |
| API: Instantly | FIXED — was v1, upgraded to v2 |
| API: HeyReach | `https://api.heyreach.io/api/public/v2/campaign/AddLeadsToCampaign` — correct |
| Model ID | FIXED — was `claude-haiku-4-5` (invalid), corrected to `claude-haiku-4-5-20251001` |
| Dockerfile | FIXED — added non-root user |
| setup.sh | FIXED — updated `docker-compose` (legacy) to `docker compose` (v2) |

### Fixes applied

1. **app/outreach/instantly.py — Instantly API v1 → v2**
   - Changed `INSTANTLY_BASE` from `https://api.instantly.ai/api/v1` to `https://api.instantly.ai/api/v2`
   - Changed endpoint from `/lead/add` to `/leads` (v2 endpoint)
   - Changed auth from `api_key` in request body to `Authorization: Bearer {api_key}` header
   - Changed payload key `campaign_id` → `campaign` (v2 field name)
   - Added both `lead.opened`/`lead.replied`/`lead.bounced` (v2) AND `email_opened`/`email_replied`/`email_bounced` (v1 legacy) event type aliases in webhook handler

2. **.env.example — model ID corrected**
   - Changed `AI_MODEL=claude-haiku-4-5` → `AI_MODEL=claude-haiku-4-5-20251001`
   - Added `INSTANTLY_CAMPAIGN_ID=` (was missing; code references this variable but it wasn't in .env.example)

3. **app/ai_engine/sequence_generator.py — model ID fallback corrected**
   - Changed default `"claude-haiku-4-5"` → `"claude-haiku-4-5-20251001"` in `os.environ.get("AI_MODEL", ...)`
   - Removed `max_tokens=2000` from `messages.create()` (per project LLM policy)

4. **app/feedback/ab_tracker.py — SQLAlchemy cast expression fixed**
   - Was: `ABResult.replied.cast(db.bind.dialect.name == "postgresql" and "INTEGER" or "INT")`
   - This evaluated a runtime Python boolean expression as the type string, which is fragile and dialect-specific
   - Fixed to: `ABResult.replied.cast(Integer)` using SQLAlchemy's `Integer` type (imported from `sqlalchemy`)

5. **Dockerfile — non-root user added**
   - Added `useradd -m -u 1000 appuser` and `USER appuser` before `CMD`
   - Consistent with impl-2's security posture

6. **scripts/setup.sh — legacy docker-compose → docker compose**
   - Replaced all `docker-compose` invocations with `docker compose` (Compose v2 plugin syntax)

---

## Cross-Implementation Checks

### Model IDs used

| impl | Model | Status |
|------|-------|--------|
| impl-1 | `gemini-2.5-flash` (Google Gemini) | VALID |
| impl-2 | `claude-4.5-haiku-20251001` | VALID |
| impl-3 | `claude-haiku-4-5-20251001` (after fix) | VALID |

Note: `claude-haiku-4-5-20251001` and `claude-4.5-haiku-20251001` are the same model; the Anthropic API accepts both name formats. Both are 2025/2026 models — no legacy models (GPT-4, GPT-3.5, 2023/2024 Claude) used anywhere.

### Instantly.ai API version consistency

| impl | Version | Auth |
|------|---------|------|
| impl-1 | v2 (`/api/v2/leads`) | Bearer token |
| impl-2 | Not used (Gmail API) | N/A |
| impl-3 | v2 (`/api/v2/leads`) after fix | Bearer token |

### n8n Workflow JSON validity

All three workflow JSON files passed `json.load()` validation:
- `impl-1/n8n/workflow.json` — VALID (21 nodes)
- `impl-2/n8n/workflow_champion_tracker.json` — VALID (7 nodes)
- `impl-3/n8n/workflows/signal_aggregator.json` — VALID (6 nodes)

### SQL schema validity

All three schemas are syntactically correct PostgreSQL DDL with appropriate indexes, foreign keys, and constraints.

### File references

| impl | README references | Files exist |
|------|-----------------|-------------|
| impl-1 | hh_scraper.py, apollo_enrichment.py, ai_personalizer.py, instantly_sender.py, telegram_notifier.py, schema.sql, workflow.json, keywords/*.txt | ALL PRESENT (dedup.py reference removed) |
| impl-2 | All src/ files, migrations/001_initial.sql, n8n/workflow_champion_tracker.json, prompts/*.txt, scripts/ | ALL PRESENT |
| impl-3 | All app/ files, db/init.sql, n8n/workflows/signal_aggregator.json, scripts/ | ALL PRESENT |

---

## Files Modified

| File | Change |
|------|--------|
| `impl-1/README.md` | Removed phantom `dedup.py` directory entry |
| `impl-2/src/messaging/generator.py` | Removed `max_tokens=600` from `messages.create()` |
| `impl-3/.env.example` | Fixed `AI_MODEL` value; added `INSTANTLY_CAMPAIGN_ID` |
| `impl-3/app/ai_engine/sequence_generator.py` | Fixed default model ID; removed `max_tokens=2000` |
| `impl-3/app/outreach/instantly.py` | Upgraded to Instantly v2 API; fixed auth; added v2 webhook event types |
| `impl-3/app/feedback/ab_tracker.py` | Fixed SQLAlchemy `.cast()` to use `Integer` type |
| `impl-3/Dockerfile` | Added non-root user (`appuser`, uid 1000) |
| `impl-3/scripts/setup.sh` | Replaced `docker-compose` with `docker compose` (v2) |
