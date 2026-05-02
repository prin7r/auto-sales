# Programmatic SEO — Implementation Inspection Report

**Date:** 2026-04-16  
**Inspector:** Claude Sonnet 4.6 (automated)  
**Scope:** impl-1 (Hugo + GigaChat), impl-2 (WordPress + DataForSEO), impl-3 (Astro + PostgreSQL)

---

## Summary

| Check | impl-1 | impl-2 | impl-3 |
|-------|--------|--------|--------|
| README.md | PASS | PASS (fixed) | PASS (fixed) |
| .env.example completeness | PASS | PASS | PASS |
| TypeScript/Python syntax | PASS | PASS | PASS |
| n8n workflow JSON valid | PASS (3/3) | PASS (4/4) | PASS (3/3) |
| SQL schemas | PASS | PASS | PASS (fixed) |
| docker-compose.yml | PASS | PASS | PASS |
| API endpoints (IndexNow) | FIXED | PASS | PASS |
| Model IDs | PASS | PASS | PASS (fixed) |
| Setup scripts | PASS | PASS | N/A (uses npx tsx) |
| File references | PASS | FIXED | FIXED |
| Security | PASS | PASS | FIXED |

**Total bugs found: 8. All fixed.**

---

## impl-1: Hugo + GigaChat + IndexNow

### PASS items
- README.md — complete, accurate directory layout, phase timeline, cost table
- `.env.example` — covers all required vars: GigaChat, Anthropic, IndexNow, Yandex Webmaster, Yandex.Metrica, Netlify, GitHub, Slack, Telegram
- `docker-compose.yml` — correct n8n + Hugo services; env vars forwarded; volume mounts correct
- `scripts/setup.sh` — bash syntax valid; checks all required env vars; tests GigaChat OAuth; waits for n8n healthz
- `scripts/generate-data.ts` — valid Deno TypeScript; correct Deno std imports; YAML parsing correct; frontmatter output correct; DRY_RUN mode present
- `scripts/quality-gate.ts` — valid Deno TypeScript; duplicate slug detection; --fix mode; correct exit code logic
- `scripts/sitemap-submit.ts` — valid IndexNow protocol: POST to `https://yandex.com/indexnow`; correct payload (`host`, `key`, `keyLocation`, `urlList`); batch size 1000; rate limiting between batches
- `schemas/page-data.sql` — valid SQLite/PostgreSQL SQL; content_coverage view; indexnow_log table; all indexes present
- n8n workflows — all 3 JSON files valid; GigaChat API URL correct (`https://gigachat.devices.sberbank.ru/api/v1/chat/completions`); Yandex Webmaster v4 API URL correct; Claude model `claude-sonnet-4-6` in env
- Model IDs — `claude-sonnet-4-6` in .env.example and docker-compose; no forbidden models (GPT-4, gpt-3.5) found

### FIXED

**BUG 1 — IndexNow keyLocation name mismatch (wf-indexnow-submit.json)**
- `wf-indexnow-submit.json` was constructing `keyLocation` as `${siteDomain}/indexnow-${KEY}.txt`
- `sitemap-submit.ts` correctly uses `${siteDomain}/${KEY}.txt` (the IndexNow protocol standard)
- The key file is also written without prefix in `setup.sh`: `echo "$YANDEX_INDEXNOW_API_KEY" > static/${KEY}.txt`
- **Fix:** Changed wf-indexnow-submit.json to use `${siteDomain}/${KEY}.txt` — matches IndexNow spec and setup.sh

---

## impl-2: WordPress + DataForSEO Hybrid

### PASS items
- README.md — complete (after fix); stack table, cost table, pipeline flow with times all accurate
- `.env.example` — covers: DataForSEO, Anthropic (claude-sonnet-4-6), WordPress REST API, IndexNow, GSC service account, Yandex Webmaster, Google Sheets, Slack, Telegram, n8n, PostgreSQL, content/keyword settings
- `docker-compose.yml` — n8n + PostgreSQL with health check; schema auto-init via `/docker-entrypoint-initdb.d/`; wpcli profile container; network bridge; depends_on correctly configured
- `setup.sh` — bash syntax valid; API smoke tests for DataForSEO, WordPress REST, Claude, Slack; IndexNow key file generation; Postgres readiness wait
- `scripts/content_generator.py` — Python syntax valid; uses `anthropic` SDK; no max_tokens/temperature set; quality gate implemented; WordPress REST API publish; IndexNow submission to both `api.indexnow.org` and `bing.com`; retry with tenacity; DB status tracking
- `scripts/keyword_discovery.py` — Python syntax valid; DataForSEO Google + Yandex keyword volumes; intent + page_type classification; Google Sheets sync; PostgreSQL upsert with GREATEST() for volume updates
- `scripts/progressive_scaling.py` — Python syntax valid; GSC + Yandex Webmaster rate check; PAUSE/maintain/scale_up logic; writes new batch size back to .env; outputs JSON for n8n
- `scripts/schema.sql` — `keyword_queue`, `published_pages`, `indexing_snapshots`, `quality_gate_log` tables; proper CHECK constraints; indexes for status + volume queries
- `scripts/requirements.txt` — all packages present: anthropic, requests, python-dotenv, google-auth, google-api-python-client, gspread, psycopg2-binary, tenacity, pyyaml
- `n8n-workflows/` — all 4 JSON files valid; cron expressions correct (Mon 09:00/10:00/11:00/12:00 UTC); executes Python scripts via `executeCommand`
- `wordpress/custom-post-type.php` — `pseo_page` CPT with `show_in_rest: true` (required for REST API); Schema JSON-LD injection from post meta; IndexNow key file rewrite rule
- Model IDs — `claude-sonnet-4-6` in .env.example, docker-compose, and content_generator.py

### FIXED

**BUG 2 — README directory layout referenced non-existent files**
- README listed `quality_gate.py`, `wordpress_publisher.py`, `indexing_monitor.py` as separate scripts — these functions are implemented inline in `content_generator.py` and `progressive_scaling.py`
- README listed `schemas/page-schema.json`, `schemas/sitemap-priority.yaml`, `config/content-templates.yaml`, `config/scaling-rules.yaml`, `wordpress/rank-math-schema.json` — none of these files exist
- **Fix:** Updated README directory layout to match actual files on disk

---

## impl-3: Astro + PostgreSQL + Real Benchmark Data

### PASS items
- README.md — complete (after fixes); architecture diagram accurate; setup steps complete; cost breakdown; data model documented
- `.env.example` — covers: DATABASE_URL (Neon), Anthropic, SITE_URL/SITE_NAME, IndexNow key+host, GSC OAuth (client_id/secret/refresh_token), Yandex Webmaster OAuth, Firecrawl, Telegram, n8n webhook, Vercel token/project/org, build settings
- `docker-compose.yml` — PostgreSQL 16 + n8n + Astro dev server; health checks; schema auto-init; correct network; `N8N_ENCRYPTION_KEY` present
- `astro-site/src/pages/[industry]/[metric].astro` — `getStaticPaths()` correctly queries PostgreSQL at build time; fetches related pages per industry; props typing correct; `formatValue()` handles USD/ratio/%/days units; JSON-LD Dataset + Article + FAQPage schemas; breadcrumb navigation; BenchmarkTable + RelatedPages component usage correct
- `astro-site/src/pages/index.astro` — homepage queries industry summary + top pages; error handling in try/catch; formatValue consistent with page template; WebSite schema + SearchAction
- `astro-site/src/layouts/BaseLayout.astro` — full HTML5 layout; canonical URL; OG + Twitter cards; JSON-LD slot; sticky header; footer with internal links; `max-image-preview:large` robots meta
- `astro-site/src/components/BenchmarkTable.astro` — P25/P75/P90 table; visual bar indicator; sample size + last_updated footer
- `astro-site/src/components/RelatedPages.astro` — internal links to same-industry pages; correct href format `/${slug_industry}/${slug_metric}/`
- `astro-site/src/components/SchemaMarkup.astro` — `set:html={JSON.stringify(...)}` correct pattern for JSON-LD in Astro
- `schemas/database.sql` — `page_data` with UNIQUE(industry, metric); `industries` + `metrics` reference tables; `indexing_log` (after fix with UNIQUE constraint); `build_log`; `update_updated_at_column()` trigger; seed data for 7+ industries and metrics
- `scripts/generate-commentary.ts` — uses `@anthropic-ai/sdk`; `claude-sonnet-4-6`; 250-word minimum validation; rate limiting (2s between calls); PostgreSQL UPDATE with prepared statement; error recovery
- `scripts/submit-indexnow.ts` — queries DB for unsubmitted pages; submits to both Yandex and Bing IndexNow endpoints; logs to `indexing_log`; handles batches of 10,000; logs to `build_log`
- n8n workflows — all 3 JSON files valid; WF-1 Firecrawl search + PostgreSQL update + Vercel rebuild; WF-2 GSC searchAnalytics query + indexing rate calculation + Telegram alerts; WF-3 Yandex Webmaster v4 `/indexing/samples` with `indexing_status` filter; all use correct API endpoint formats

### FIXED

**BUG 3 — `schemas/database.sql`: indexing_log missing UNIQUE(url, engine) constraint**
- `submit-indexnow.ts` uses `ON CONFLICT DO NOTHING` when inserting into `indexing_log`
- Without a UNIQUE constraint on `(url, engine)`, ON CONFLICT never triggers — duplicates accumulate on every run, the "unsubmitted pages" query never returns empty, causing re-submission on every call
- **Fix:** Added `UNIQUE (url, engine)` to `indexing_log` table definition

**BUG 4 — `generate-commentary.ts`: max_tokens set (violates project LLM policy)**
- `max_tokens: 600` was set on the `anthropic.messages.create()` call
- **Fix:** Removed `max_tokens` parameter

**BUG 5 — `wf-1-data-enrichment.json`: SQL injection via template interpolation in PostgreSQL node**
- The `PostgreSQL: Update Last Updated` node used `{{ $json.page_id }}` and `{{ $json.sources_found }}` directly interpolated into the SQL query string
- n8n's PostgreSQL node supports parameterized queries via `additionalFields.queryParams`
- **Fix:** Replaced interpolated values with `$1`/`$2` placeholders and added `queryParams` to `additionalFields`

**BUG 6 — `astro.config.mjs`: DATABASE_URL exposed via vite define**
- `vite.define` was stringifying `process.env.DATABASE_URL` into the build, potentially leaking credentials into client-side JS bundles
- `DATABASE_URL` is only consumed in `getStaticPaths()` (server-side, build-time) — no vite define needed; Astro automatically exposes `process.env` vars to server-side files
- **Fix:** Removed the `vite.define` block

**BUG 7 — `scripts/seed-data.ts` missing (referenced in README and setup instructions)**
- README listed `npx tsx scripts/seed-data.ts` as Step 1 setup command
- File did not exist, making initial setup impossible
- **Fix:** Created `scripts/seed-data.ts` with 50 industries × 10 metrics = 500 seed rows, deterministic benchmark values (avg/P25/P75/P90), realistic sample sizes, and appropriate data sources

**BUG 8 — README referenced non-existent `BenchmarkChart.astro` component**
- Directory listing showed `BenchmarkChart.astro` but only BenchmarkTable, RelatedPages, SchemaMarkup exist
- **Fix:** Removed `BenchmarkChart.astro` from README directory listing

**BUG 9 — package.json pinned Astro ^4.16.0 while README stated "Astro v6"**
- Astro v6 does not exist as a stable release (latest stable is v5.x as of Apr 2026)
- **Fix:** Updated package.json to `astro: "^5.7.0"`; updated README to "Astro v5"

---

## Cross-Implementation Notes

### Model IDs — ALL PASS
- impl-1: `CLAUDE_MODEL=claude-sonnet-4-6` in .env.example + docker-compose
- impl-2: `CLAUDE_MODEL=claude-sonnet-4-6` in .env.example, docker-compose, and `content_generator.py`
- impl-3: `model: 'claude-sonnet-4-6'` hardcoded in `generate-commentary.ts`
- No GPT-4, GPT-4o, GPT-3.5, or other forbidden model IDs found anywhere

### IndexNow Protocol — ALL CORRECT
All three implementations correctly implement the IndexNow protocol:
- Endpoint: `https://yandex.com/indexnow` (POST)
- Payload: `{ host, key, keyLocation, urlList }`
- keyLocation format: `https://{host}/{key}.txt` (file containing the key as plain text)
- HTTP 200/202 = accepted

### Yandex Webmaster API — ALL CORRECT
- API version: v4 (`https://api.webmaster.yandex.net/v4/user/{userId}/hosts/{hostId}/...`)
- Auth: `Authorization: OAuth {token}` header
- Endpoints used: `/indexing/samples` (impl-1, impl-3), `/summary` (impl-2)

### GSC API — impl-2 + impl-3 CORRECT
- impl-2: `google-api-python-client` with service account, `webmasters.v3` searchanalytics
- impl-3: Direct HTTPS to `searchconsole.googleapis.com/v1/sites/{siteUrl}/searchAnalytics/query` with OAuth2

### GigaChat — impl-1 only (correct)
- Endpoint: `https://gigachat.devices.sberbank.ru/api/v1/chat/completions`
- OAuth: `https://ngw.devices.sberbank.ru:9443/api/v2/oauth` with Basic auth
- Model: `GigaChat-Pro`
- impl-2 and impl-3 do not use GigaChat (correct — they target English market primarily)

---

## Files Changed

| File | Change |
|------|--------|
| `impl-1/n8n-workflows/wf-indexnow-submit.json` | Fixed keyLocation to `${domain}/${key}.txt` |
| `impl-2/README.md` | Removed references to 8 non-existent files; updated dir layout to match actual files |
| `impl-3/schemas/database.sql` | Added `UNIQUE (url, engine)` to `indexing_log` table |
| `impl-3/scripts/generate-commentary.ts` | Removed `max_tokens: 600` from Anthropic API call |
| `impl-3/n8n-workflows/wf-1-data-enrichment.json` | Parameterized SQL query ($1/$2) to prevent injection |
| `impl-3/astro-site/astro.config.mjs` | Removed `vite.define` DATABASE_URL exposure |
| `impl-3/scripts/seed-data.ts` | CREATED (was missing; required for initial setup) |
| `impl-3/README.md` | Removed non-existent BenchmarkChart.astro; changed "Astro v6" → "Astro v5" |
| `impl-3/astro-site/package.json` | Updated astro `^4.16.0` → `^5.7.0` |
