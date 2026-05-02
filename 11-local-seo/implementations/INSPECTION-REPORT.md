# Local SEO Channel — Implementation Inspection Report

**Date:** 2026-04-16  
**Inspector:** Automated inspection agent  
**Scope:** impl-1 (OTTO + n8n + RocketData), impl-2 (SE Ranking + n8n + GBP/Yandex/SMS), impl-3 (Semrush Local + n8n Yandex Bridge)

---

## Summary Table

| Check | impl-1 | impl-2 | impl-3 |
|-------|--------|--------|--------|
| README.md | PASS | PASS | PASS |
| .env.example completeness | PASS | PASS | FIXED |
| Python syntax | n/a (TS) | PASS | PASS |
| n8n workflow JSON valid | PASS (4 WFs) | PASS (4 WFs) | FIXED → PASS (3 WFs) |
| SQL schema | n/a | PASS | n/a |
| docker-compose.yml | PASS | PASS | PASS |
| GBP API version | n/a | FIXED | n/a |
| Yandex Business API | PASS | PASS | FIXED |
| Model IDs | FIXED | PASS | PASS |
| No banned NPM packages | PASS | PASS | PASS |
| Setup scripts valid | PASS | PASS | PASS |
| File references complete | FIXED | PASS | FIXED |

**Total fixes applied: 7**

---

## impl-1: OTTO + n8n + RocketData

### Findings

#### FIXED — Wrong Claude model ID in setup.sh (line 90)
- **Was:** `"model":"claude-haiku-3-5"` (deprecated 2024 model)
- **Fixed to:** `"model":"claude-haiku-4-5"` (current 2025 model)
- **File:** `scripts/setup.sh`

#### FIXED — Missing referenced config file
- **Missing:** `config/otto-settings.yaml` (referenced in README directory tree)
- **Action:** Created with full OTTO configuration reference including automation scope, posting schedule, content topics, and business context

#### FIXED — Missing template file
- **Missing:** `templates/telegram-digest.txt` (referenced in README directory tree)
- **Action:** Created with bilingual Russian/HTML Telegram digest template including all metric placeholders

#### PASS — .env.example
All required keys present: Yandex Business OAuth, Anthropic, RocketData, SMSC, Telegram, amoCRM, Google Sheets, GBP account IDs.

#### PASS — n8n workflows (4 files)
All 4 JSON files parse as valid. WF-1 (Yandex review monitor), WF-2 (Yandex post publisher), WF-3 (weekly report), WF-4 (amoCRM → SMS pipeline). Logic is correct: high-rating reviews → Claude auto-reply, low-rating → Telegram alert, 7-day wait node for SMS delay.

#### PASS — docker-compose.yml
Single n8n service, correct env var passthrough, volume mounts for workflows and templates.

#### PASS — TypeScript scripts (Deno)
`yandex-oauth.ts`, `rocketdata-sync.ts`, `test-sms.ts` — valid TypeScript/Deno with correct Yandex Business API v1 endpoints (`api.business.yandex.ru/v1`), proper error handling.

#### PASS — Bash setup.sh
`set -euo pipefail`, correct env sourcing, Docker + Deno checks.

---

## impl-2: SE Ranking + n8n + GBP/Yandex/SMS

### Findings

#### FIXED — Deprecated GBP API v4 for reviews endpoint
- **Was:** `GBP_API_BASE = "https://mybusiness.googleapis.com/v4"` used for all GBP operations including reviews listing (`/reviews`) and review reply (`/reviews/{id}/reply`)
- `mybusiness.googleapis.com/v4` was deprecated by Google in 2022. Reviews must use `mybusinessreviews.googleapis.com/v1`
- **Fixed in** `scripts/review_responder.py`:
  - Added `GBP_REVIEWS_API_BASE = "https://mybusinessreviews.googleapis.com/v1"`
  - Updated reviews GET and reply PUT to use the v1 endpoint
- **Fixed in** `scripts/gbp_poster.py`:
  - Split into `GBP_POSTS_API_BASE = "https://mybusiness.googleapis.com/v4"` (localPosts — still at v4, Google has not yet migrated this endpoint)
  - Added `GBP_INFO_API_BASE = "https://mybusinessinformation.googleapis.com/v1"` for location info GET
  - Updated `test_connection()` to use the info API base

#### PASS — Python syntax (all 5 scripts)
`gbp_poster.py`, `review_responder.py`, `se_ranking_reporter.py`, `yandex_poster.py`, `yandex_oauth.py` — all compile without errors.

#### PASS — Model IDs
All scripts use `CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")` — correct 2025 model, env-configurable.

#### PASS — Yandex Business API
Correct endpoint: `https://api.business.yandex.ru/v1/companies/{id}/...` used consistently.

#### PASS — SQL schema
`schema.sql` contains 4 well-structured PostgreSQL tables: `gbp_posts`, `reviews`, `rank_snapshots`, `post_topics`. Correct indexes, unique constraints, and seeded posting topics.

#### PASS — requirements.txt
No banned NPM packages. Uses standard Python packages: `anthropic`, `requests`, `psycopg2-binary`, `gspread`, `tenacity`, `python-dotenv`. No `@googleapis/mybusinessreviews` or `@googleapis/mybusinessposts` (non-existent npm packages).

#### PASS — docker-compose.yml
Two services: n8n + postgres:16-alpine. Healthcheck on postgres, n8n depends_on with condition service_healthy. Schema auto-applied via `/docker-entrypoint-initdb.d/`. Correct env passthrough.

#### PASS — n8n workflows (4 files)
All 4 JSON files parse as valid. WF-1 (GBP poster via Python), WF-2 (Yandex poster via Python), WF-3 (review monitor via Python), WF-4 (SE Ranking reporter via Python). Pattern: n8n executeCommand → parse stdout → Telegram confirmation.

#### PASS — .env.example
All required keys present: SE Ranking, Claude, GBP OAuth, Yandex Business OAuth, Telegram, Google Sheets SA, postgres, n8n auth. SMSC not in impl-2 (by design — SMS is impl-1 only).

#### PASS — setup.sh
Full connectivity test suite: SE Ranking API, GBP OAuth token refresh, Yandex Business API, Claude API, Telegram bot. Applies DB schema via docker compose exec. Uses `set -euo pipefail`.

---

## impl-3: Semrush Local + n8n Yandex Bridge

### Findings

#### FIXED — Wrong Yandex API: Yandex Market instead of Yandex Business
- **Critical:** `wf-1-yandex-review-responder.json` used `https://api.partner.market.yandex.ru/businesses/{id}/reviews` — this is the **Yandex Market** (e-commerce) API, not Yandex Business
- **Fixed to:** `https://api.business.yandex.ru/v1/companies/{id}/reviews` (fetch) and `https://api.business.yandex.ru/v1/companies/{id}/reviews/{id}/reply` (post reply)
- Both GET (fetch reviews) and POST (post reply) URLs corrected

#### FIXED — .env.example missing CLAUDE_MODEL
- WF-1 hardcodes `claude-haiku-4-5` inline — the env example lacked documentation of which model is used
- Added `CLAUDE_MODEL=claude-haiku-4-5` with explanatory comment

#### FIXED — Missing template file
- **Missing:** `templates/weekly-report-template.md` (referenced in README directory tree; `templates/` directory was empty)
- **Action:** Created with structured markdown report template covering Yandex.Metrica traffic, Yandex Business reviews, GBP/Semrush metrics, and rank tracking

#### PASS — Model IDs
WF-1 uses `claude-haiku-4-5` (correct current 2025 model, cost-efficient for Russian review responses). No GPT-4 or deprecated models anywhere.

#### PASS — n8n workflows (3 files)
All 3 JSON files parse as valid after Yandex API fix. WF-1 (Yandex review responder), WF-2 (unified Semrush + Metrica reporting), WF-3 (monthly NAP consistency check).

#### PASS — WF-1 logic
Review escalation logic: `needs_escalation` flag set for rating ≤ 3 OR keywords like "мошенники", "суд", "полиция". Escalated → Telegram alert. Non-escalated → Claude prompt → auto-post reply. Response validation (wordCount < 5 throws).

#### PASS — WF-2
Pulls Semrush rank data + Yandex.Metrica traffic in parallel, aggregates by source, writes to Google Sheets, sends Telegram digest.

#### PASS — WF-3
Pulls Semrush Local listing status, checks NAP consistency across directories, alerts team to mismatches.

#### PASS — .env.example
All required keys present: Semrush API + location ID, Anthropic, Yandex Business OAuth + org ID, Yandex.Metrica token + counter, Telegram, Google Sheets SA, business profile NAP.

#### PASS — docker-compose.yml
Single n8n service with SQLite (simple for this lighter stack), correct env passthrough, optional commented-out Caddy reverse proxy for production TLS.

#### PASS — Python yandex-oauth.py
Uses stdlib only (`urllib`, `http.server`, `webbrowser`) — no external imports required. Correct OAuth2 authorization_code flow with local callback server.

#### PASS — Bash setup-semrush.sh
`set -euo pipefail`, Semrush API key validation via live curl test, interactive setup guide with credential table for n8n.

---

## Issues NOT Found (Confirming Good Practices)

- No `@googleapis/mybusinessreviews` or `@googleapis/mybusinessposts` npm packages (these do not exist — the correct approach is REST API via HTTP nodes, which all 3 implementations use correctly)
- No GPT-4, GPT-3.5, or any OpenAI models anywhere
- No hardcoded API keys (all via env vars / n8n credentials)
- All bash scripts use `set -euo pipefail`
- All Python scripts handle missing env vars with clear error messages

---

## Files Changed

| File | Change |
|------|--------|
| `impl-1/scripts/setup.sh` | Fixed model `claude-haiku-3-5` → `claude-haiku-4-5` |
| `impl-1/config/otto-settings.yaml` | Created (was missing, referenced in README) |
| `impl-1/templates/telegram-digest.txt` | Created (was missing, referenced in README) |
| `impl-2/scripts/gbp_poster.py` | Fixed GBP API: split v4/v1 by endpoint type |
| `impl-2/scripts/review_responder.py` | Fixed GBP reviews API: v4 → v1 (mybusinessreviews) |
| `impl-3/n8n-workflows/wf-1-yandex-review-responder.json` | Fixed Yandex API: partner.market → api.business.yandex.ru/v1 |
| `impl-3/.env.example` | Added CLAUDE_MODEL=claude-haiku-4-5 |
| `impl-3/templates/weekly-report-template.md` | Created (was missing, referenced in README) |
