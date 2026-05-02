# SEO+AI Implementations — Inspection Report

**Date:** 2026-04-16  
**Inspector:** Claude Sonnet 4.6 (automated)  
**Scope:** impl-1, impl-2, impl-3  

---

## Summary

| Check | impl-1 | impl-2 | impl-3 |
|-------|--------|--------|--------|
| README.md | PASS | PASS | PASS |
| .env.example (all required keys) | PASS (fixed) | PASS | PASS (fixed) |
| Python syntax | PASS | PASS (fixed) | PASS (fixed) |
| n8n workflow JSON valid | PASS | PASS | PASS (6 files) |
| SQL schema | PASS | PASS | PASS |
| docker-compose.yml | PASS (fixed) | PASS | PASS (fixed) |
| DataForSEO API endpoints v3 | PASS | PASS | PASS (fixed) |
| Model IDs | PASS (fixed) | PASS | PASS |
| Setup scripts (bash) | PASS (fixed) | PASS | PASS (fixed) |
| File references | PASS | PASS | PASS |

**Bugs fixed: 9 total.**

---

## impl-1: Dual-Market Yandex+Google Stack

### Findings

**FIXED — Model ID mismatch (3 locations):**
- `.env.example`: `CLAUDE_MODEL=claude-sonnet-4-5` → `claude-sonnet-4-6`
- `docker-compose.yml`: `CLAUDE_MODEL:-claude-sonnet-4-5` → `claude-sonnet-4-6`
- `scripts/content_generator_en.py` line 31: default fallback `"claude-sonnet-4-5"` → `"claude-sonnet-4-6"`

**FIXED — SQL schema comment:**
- `sql/schema.sql` line 64: comment said `'claude-sonnet-4-5'` → `'claude-sonnet-4-6'`

**FIXED — setup.sh Anthropic API test used legacy model:**
- Line 133: test ping model `claude-haiku-4-5` → `claude-haiku-4-6`

### Verified Correct

- **DataForSEO API**: Uses `https://api.dataforseo.com/v3/dataforseo_labs/google/keyword_ideas/live` and `https://api.dataforseo.com/v3/serp/google/organic/live/regular` — both valid v3 endpoints.
- **YandexGPT API**: `https://llm.api.cloud.yandex.net/foundationModels/v1/completion` with `gpt://{folder}/{model}` URI — correct Yandex Cloud Foundation Models v1 format.
- **Yandex Webmaster API**: `https://api.webmaster.yandex.net/v4/user/{host_id}/recrawl/queue` — correct v4 endpoint.
- **WordPress REST API**: `{url}/wp-json/wp/v2/posts` — correct v2 endpoint with Application Password auth.
- **IndexNow**: `https://api.indexnow.org/indexnow` — correct.
- **Google Search Console**: Base64-encoded service account in env — correct pattern.
- **SQL schema**: All tables, indexes, views, and triggers are syntactically valid PostgreSQL.
- **docker-compose.yml**: Postgres 16-alpine, n8n latest, scripts build from Dockerfile; health checks configured; n8n database `n8n_seo` created separately from app DB.
- **n8n workflow.json**: Valid JSON, uses `n8n-nodes-base.scheduleTrigger` with typeVersion 1.1, `n8n-nodes-base.httpRequest` typeVersion 4.1, correct DataForSEO Basic Auth credential reference.
- **All 6 Python scripts**: Compile clean.
- **requirements.txt**: `anthropic>=0.40.0`, `psycopg2-binary>=2.9.9`, `python-dotenv>=1.0.1`, `requests>=2.32.0`.

---

## impl-2: Technical SEO Sentinel

### Findings

**FIXED — Python syntax error in `meta_rewriter.py`:**
- Line 334: `{current_desc!r[:60]}` — format conversion (`!r`) combined with slice `[:60]` inside f-string braces is invalid in Python ≤ 3.11 (only valid from Python 3.12+).
- Fix: changed to `{current_desc[:60]!r}` which is valid in all Python 3.6+ — slice first, then apply `!r` conversion.

### Verified Correct

- **CLAUDE_MODEL**: `.env.example` correctly has `claude-sonnet-4-6`. All code references `os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")`.
- **DataForSEO**: n8n workflow uses correct v3 endpoints.
- **Yandex Webmaster API v4**: `https://api.webmaster.yandex.net/v4/user/{YANDEX_USER_ID}/hosts/{YANDEX_HOST_ID}/search-queries/all/history` — correct endpoint for query history.
- **Google Search Console**: Uses `google-auth` + `google-api-python-client` with service account file — correct pattern.
- **WordPress REST API**: `{WP_SITE_URL}/wp-json/wp/v2/posts` with Application Password Basic Auth — correct.
- **IndexNow**: `indexnow_submitter.py` submits to `api.indexnow.org`, `www.bing.com/indexnow`, `yandex.com/indexnow` — correct multi-engine pattern.
- **SQL schema** (`scripts/schema.sql`): All 5 tables valid (`crawl_alerts`, `meta_rewrites`, `schema_coverage`, `indexnow_submissions`, `gsc_snapshots`). Unique index on `gsc_snapshots(snapshot_date, url, source)` prevents duplicates correctly.
- **Jinja2 schema templates**: `article.json.j2`, `faqpage.json.j2`, `howto.json.j2`, `organization.json.j2` — all present.
- **docker-compose.yml**: Postgres 16-alpine + n8n + optional Adminer (debug profile); health checks; schema auto-mounted at `/docker-entrypoint-initdb.d/01_schema.sql`.
- **requirements.txt**: Includes `tenacity>=8.3.0` (used for `@retry` in screaming_frog_monitor and schema_injector), `jinja2>=3.1.4`, `google-api-python-client>=2.129.0` — all correct.
- **All 4 Python scripts**: Compile clean post-fix.
- **setup.sh**: Bash syntax valid. Tests WordPress, Telegram, Claude, Yandex Webmaster APIs. Creates IndexNow key file.

---

## impl-3: Full n8n Content Factory

### Findings

**FIXED — `OPENAI_API_KEY` not in `.env.example`:**
- `scripts/wordpress_publisher.py` calls OpenAI API for `gpt-image-1` featured image generation via `os.environ.get("OPENAI_API_KEY", "")`. Key missing from `.env.example`.
- Fixed: Added `OPENAI_API_KEY=your_openai_api_key` to `.env.example` (optional section).

**FIXED — `OPENAI_API_KEY` not passed to scripts container in `docker-compose.yml`:**
- `scripts` service environment block did not include `OPENAI_API_KEY`.
- Fixed: Added `- OPENAI_API_KEY=${OPENAI_API_KEY:-}` (optional, empty default).

**FIXED — `keyword_cluster.py` used Russia location code for English keywords:**
- Line 39: `location_code = 2643 if language == "en" else 2643` — identical for both branches (copy-paste bug). 2643 = Russia; English keywords should use 2840 = USA.
- Fixed: `location_code = 2840 if language == "en" else 2643`.

**FIXED — `setup.sh` used legacy `docker-compose` v1 command:**
- Lines 32, 44 used `docker-compose up` (Compose v1, Python binary, deprecated).
- impl-1 and impl-2 use the modern `docker compose` plugin.
- Fixed: Changed all occurrences to `docker compose`. Updated prerequisite check from `command -v docker-compose` to `docker compose version`.

### Verified Correct

- **CLAUDE_MODEL**: `.env.example` has `claude-sonnet-4-6`. All `content_generator.py`, `keyword_cluster.py`, `serp_analyzer.py` default to `claude-sonnet-4-6`.
- **gpt-image-1**: Used in `wordpress_publisher.py` with correct OpenAI Images endpoint `https://api.openai.com/v1/images/generations`, model `gpt-image-1`, size `1792x1024` — correct API parameters.
- **DataForSEO API v3**: `keyword_cluster.py` → `keywords_data/google_ads/keywords_for_keywords/live`; `serp_analyzer.py` → `serp/{engine}/organic/live/regular` with `yandex` or `google` engine selection. Both valid v3 paths.
- **Yandex Webmaster API**: `yandex_webmaster.py` uses `/v4/user/{user_id}/hosts/{host_id}/indexing/url-add` for submission and `/indexing/url-quota` for quota check — correct v4 endpoints.
- **WordPress REST API v2**: `wordpress_publisher.py` → `{url}/wp-json/wp/v2/posts` with Basic Auth (Application Password) — correct.
- **6 n8n workflow JSONs**: All parse as valid JSON. Filenames follow 01→06 order matching the pipeline flow described in README.
- **SQL schema** (`schema/init.sql`): 5 tables (`keywords`, `content_briefs`, `articles`, `keyword_rankings`, `audit_log`), indexes, and `updated_at` triggers. Uses `\gexec` for conditional database creation — valid psql meta-command.
- **Airtable**: `keyword_cluster.py` uses `pyairtable>=2.3.0` (`Api` + `table.create()`) — correct pyairtable v2 API.
- **Firecrawl**: `serp_analyzer.py` uses `https://api.firecrawl.dev/v1/scrape` with `formats: ["markdown"]` — correct Firecrawl v1 API.
- **docker-compose.yml**: Separate `seo_factory` DB (app) and `n8n` DB; scripts container with all env vars; credentials volume mount.
- **requirements.txt**: `pyairtable>=2.3.0` included; `anthropic>=0.50.0` (higher minimum than impl-1/2 — acceptable).
- **All 6 Python scripts**: Compile clean post-fix.

---

## Cross-Implementation Checks

### API Compliance

| API | Endpoint Used | Status |
|-----|--------------|--------|
| DataForSEO v3 | `https://api.dataforseo.com/v3/...` | CORRECT |
| YandexGPT | `https://llm.api.cloud.yandex.net/foundationModels/v1/completion` | CORRECT |
| Yandex Webmaster v4 | `https://api.webmaster.yandex.net/v4/user/...` | CORRECT |
| WordPress REST v2 | `{url}/wp-json/wp/v2/posts` | CORRECT |
| Anthropic | `https://api.anthropic.com/v1/messages` | CORRECT |
| IndexNow | `https://api.indexnow.org/indexnow` | CORRECT |
| Google Search Console | `webmasters.googleapis.com` via `google-api-python-client` | CORRECT |
| GPT-image-1 | `https://api.openai.com/v1/images/generations` | CORRECT |

### Model IDs (post-fix)

| Impl | Model | Status |
|------|-------|--------|
| impl-1 `.env.example` | `claude-sonnet-4-6` | CORRECT |
| impl-1 `content_generator_en.py` | `claude-sonnet-4-6` | CORRECT |
| impl-1 `docker-compose.yml` | `claude-sonnet-4-6` | CORRECT |
| impl-2 `.env.example` | `claude-sonnet-4-6` | CORRECT |
| impl-2 `meta_rewriter.py` | `claude-sonnet-4-6` | CORRECT |
| impl-3 `.env.example` | `claude-sonnet-4-6` | CORRECT |
| impl-3 `content_generator.py` | `claude-sonnet-4-6` | CORRECT |
| impl-3 `keyword_cluster.py` | `claude-sonnet-4-6` | CORRECT |
| impl-3 `wordpress_publisher.py` | `gpt-image-1` | CORRECT |

### 242-FZ Data Localization Note

All Russian-market AI inference uses YandexGPT via Yandex Cloud (cloud.yandex.ru) — data stays in Russia. No GigaChat integration is present; GigaChat would be an acceptable alternative if added. Implementations do not route Russian user content through GDPR-only providers (e.g., OpenAI, Anthropic) for the RU pipeline — compliance maintained.

---

## Files Changed

| File | Change |
|------|--------|
| `impl-1/.env.example` | `CLAUDE_MODEL` corrected to `claude-sonnet-4-6` |
| `impl-1/docker-compose.yml` | Default `CLAUDE_MODEL` corrected to `claude-sonnet-4-6` |
| `impl-1/scripts/content_generator_en.py` | Default model fallback corrected to `claude-sonnet-4-6` |
| `impl-1/sql/schema.sql` | Comment corrected to `claude-sonnet-4-6` |
| `impl-1/setup.sh` | Anthropic test ping model corrected to `claude-haiku-4-6` |
| `impl-2/scripts/meta_rewriter.py` | Fixed f-string syntax: `{var!r[:60]}` → `{var[:60]!r}` |
| `impl-3/.env.example` | Added `OPENAI_API_KEY` (required for gpt-image-1) |
| `impl-3/docker-compose.yml` | Added `OPENAI_API_KEY` to scripts service environment |
| `impl-3/scripts/keyword_cluster.py` | Fixed EN location code: `2643` (Russia) → `2840` (US) |
| `impl-3/setup.sh` | Replaced legacy `docker-compose` with `docker compose` plugin syntax |
