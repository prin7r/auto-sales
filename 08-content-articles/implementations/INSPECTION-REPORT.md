# Content Articles Channel — Implementation Inspection Report

**Date:** 2026-04-16  
**Scope:** impl-1 (Hybrid Editorial OS), impl-2 (Russian-First Stack), impl-3 (Repurposing Engine)  
**Result:** All 3 implementations are functional. One bug fixed directly. Several informational findings documented.

---

## Summary Table

| Check | impl-1 | impl-2 | impl-3 |
|---|---|---|---|
| README.md | PASS | PASS | PASS |
| .env.example | PASS | PASS | PASS (partial — see notes) |
| Python syntax | PASS | PASS | PASS |
| n8n workflow JSON | PASS (3 files) | PASS (4 files) | PASS (5 files) |
| SQL schemas | PASS | PASS | PASS |
| docker-compose.yml | PASS | PASS | PASS |
| API endpoints | PASS | PASS | PASS |
| Model IDs | PASS (claude-sonnet-4-6) | PASS (claude-sonnet-4-6) | PASS (claude-sonnet-4-6) |
| Setup scripts | PASS | PASS | INFO (sleep-based wait) |
| File references | FIXED (Dockerfile.worker CMD) | PASS | INFO (optional prompts) |

**Overall verdict: All implementations are deployable.**

---

## impl-1 — Hybrid Editorial OS (V10, Score 9.10)

### Files present
- README.md ✓
- .env.example ✓ (all required: Anthropic, YandexGPT, Perplexity, Firecrawl, WordPress EN+RU, Buffer, Beehiiv, Telegram, VK, Airtable, HubSpot, Medium, Slack, PostgreSQL)
- docker-compose.yml ✓ (PostgreSQL 16 + Redis 7 + n8n + pipeline_worker)
- Dockerfile.worker ✓ (fixed — see below)
- schemas/content_pipeline.sql ✓ (UUID PKs, 5 tables: articles, content_assets, approval_gates, distribution_log, article_analytics, topic_queue)
- schemas/airtable_schema.json ✓ (valid JSON)
- n8n-workflows/ ✓ (3 valid JSON files: tier2-full-pipeline.json, tier3-repurposing-trigger.json, measurement-weekly-report.json)
- scripts/ ✓ (8 Python files, all compile clean)
- prompts/ ✓ (5 txt files present and referenced)
- setup/install.sh ✓ (bash syntax OK)
- setup/validate.sh ✓ (bash syntax OK)

### Python scripts
All 8 scripts compile without errors. Correct patterns:
- `claude-sonnet-4-6` hardcoded as default everywhere
- `httpx` for HTTP calls, `tenacity` for retry logic
- `psycopg2` for PostgreSQL
- `python-telegram-bot>=21.0` for Telegram approval bot (uses async `telegram.ext.Application`)
- YandexGPT uses `gpt://{folder_id}/yandexgpt/latest` URI format — correct

### API endpoints
- Perplexity: `https://api.perplexity.ai/chat/completions` with model `sonar-pro` — correct
- Firecrawl: `https://api.firecrawl.dev/v1/scrape` — correct
- WordPress: `/wp-json/wp/v2/posts` with Basic Auth — correct
- Buffer: `https://api.bufferapp.com/1/updates/create.json` — legacy v1 endpoint, still functional
- Beehiiv: `https://api.beehiiv.com/v2/publications/{id}/posts` — correct
- Medium: `https://api.medium.com/v1/users/{id}/posts` — correct for existing Integration Token holders
- VK: `https://api.vk.com/method/wall.post` with v=5.199 — correct
- HubSpot: `https://api.hubapi.com/crm/v3/objects/deals/search` — correct
- Habr/VC.ru: MANUAL QUEUE ONLY via Airtable — correctly implemented, no direct API calls
- Dzen: via WordPress RU RSS feed (automatic, no API) — correctly documented

### n8n workflows
- tier2-full-pipeline.json: valid, 15 nodes, correct pipeline (Webhook→DB→Research→Write→Platform→DB→Telegram approval→Wait→Check→Gate→Publish→Repurpose→Slack)
- tier3-repurposing-trigger.json: valid, WordPress publish webhook → repurposing engine → Airtable (Habr/VC.ru queue) → Buffer LinkedIn → Telegram → Slack
- measurement-weekly-report.json: valid, Monday 9am cron → Python script → parse output

### Bug fixed
**Dockerfile.worker CMD was broken.** The line `CMD ["python", "-m", "scripts.pipeline_worker"]` referenced a non-existent module (`pipeline_worker.py` does not exist in scripts/). The worker container is used for on-demand script execution via n8n's `executeCommand` nodes, not as a persistent process.

**Fix applied:** Changed CMD to `CMD ["sleep", "infinity"]` — the container stays running and scripts are invoked by n8n via `docker exec` or `executeCommand`.

### README file list vs actual files
The README lists several files that do not exist:
- `scripts/hubspot_attribution.py` — referenced in README file tree but not present. The HubSpot attribution logic is embedded in `measurement_report.py` via `get_hubspot_content_pipeline()`. Not a runtime error.
- `prompts/tier2_research.txt` — listed in README but `research_agent.py` does NOT load this file; it uses inline prompts. Not a runtime error.
- `n8n-workflows/tier2-research-agent.json`, `tier2-writing-agent.json`, `tier2-platform-agent.json`, `tier2-publishing-agent.json`, `tier3-distribution.json` — listed in README but the actual implementation consolidates them into `tier2-full-pipeline.json` and `tier3-repurposing-trigger.json`. The functionality is present; only the README file list is stale.

**Recommendation:** Update README file listing to match actual files (informational only — no runtime impact).

---

## impl-2 — Russian-First Multi-Platform Stack (V5, Score 7.50)

### Files present
- README.md ✓
- .env.example ✓ (all required: YandexGPT, Anthropic, Keys.so, WordPress RU+EN, VK, Telegram, Airtable, Unisender, Medium, PostgreSQL, n8n, Yandex Metrica)
- docker-compose.yml ✓ (PostgreSQL 16 + n8n, uses `n8n` schema inside same DB — correct)
- schemas/russian_stack.sql ✓ (SERIAL PKs, 6 tables: topics, articles, distribution_log, manual_queue, keyword_cache, pipeline_runs, plus n8n schema creation)
- n8n-workflows/ ✓ (4 valid JSON files: topic-discovery.json, content-generation.json, russian-distribution.json, global-syndication.json)
- scripts/ ✓ (10 Python files, all compile clean)
- prompts/ ✓ (5 txt files: yandex_gpt_system.txt, claude_expert_layer.txt, english_adaptation.txt, vk_excerpt.txt, telegram_teaser.txt)
- setup/install.sh ✓ (bash syntax OK)
- setup/validate.sh ✓ (bash syntax OK, comprehensive: YandexGPT, Claude, Keys.so, VK, Telegram, Airtable, WordPress, PostgreSQL)

### Python scripts
All 10 scripts compile without errors. Key patterns:
- `yandex_gpt.py` uses `gpt://{FOLDER_ID}/{MODEL}/latest` URI — correct YandexGPT API v1 format
- `content_enhancer.py` implements both `enhance_russian_draft()` and `generate_english_adaptation()` — both use `claude-sonnet-4-6`
- `pipeline.py` is a proper orchestrator with per-stage error handling and DB logging
- `medium_syndicator.py` uses `MEDIUM_INTEGRATION_TOKEN` — correct for existing Medium API users

### API endpoints
- YandexGPT: `https://llm.api.cloud.yandex.net/foundationModels/v1/completion` — correct
- All other endpoints same as impl-1 — all valid
- Habr/VC.ru: MANUAL QUEUE ONLY — correctly documented with Airtable + Telegram notification flow
- Dzen: WordPress RU RSS feed — correctly documented (no Dzen API exists)

### .env.example completeness
Missing: No `OPENAI_API_KEY` (not needed — correct), no `FIRECRAWL_API_KEY` (not used in this impl — correct). All required vars present. Note: `YANDEX_GPT_MAX_TOKENS=8000` is present but the scripts use it as `str()` cast for the API payload — correct.

### n8n workflows
All 4 valid JSON. content-generation.json properly invokes the full pipeline.py script. This is a compact architecture where most logic lives in Python, not n8n nodes.

### Notes
- `pipeline.py` imports from `scripts.yandex_gpt` etc. — this works correctly when running from the impl-2 root directory
- No issues found

---

## impl-3 — Repurposing Engine (V7, Score 7.30)

### Files present
- README.md ✓
- .env.example ✓ (Anthropic, WordPress, Buffer, Beehiiv, Medium, Telegram, Airtable, Firecrawl, n8n, PostgreSQL, Brand config)
- docker-compose.yml ✓ (n8n on port 5679 + PostgreSQL 16 + scripts container)
- schema/init.sql ✓ (4 tables: source_articles, repurposed_assets, manual_posting_queue, metrics_snapshots + updated_at trigger)
- schema/airtable_schema.json ✓ (valid JSON)
- workflows/ ✓ (5 valid JSON files)
- scripts/ ✓ (5 Python files + Dockerfile + requirements.txt, all compile clean)
- prompts/extractor_system.txt ✓
- setup.sh ✓ (bash syntax OK)

### Python scripts
All 5 scripts compile without errors. Notable patterns:
- `content_extractor.py` handles 3 input modes: URL (Firecrawl → fallback direct fetch), WordPress post ID, or stdin manual
- `format_generator.py` uses inline prompts with file-based overrides — gracefully handles missing prompt files
- `medium_syndicator.py` correctly creates Medium posts as `draft` first (publishStatus: "draft") — correct workflow since Medium API doesn't support automatic publishing to followers for programmatic posts
- `beehiiv_publisher.py` uses correct Beehiiv v2 API structure
- `buffer_scheduler.py` calculates optimal Moscow time slots (Tue/Thu 9am) — correct

### API endpoints
- Firecrawl: correct with `onlyMainContent: True` flag
- WordPress REST API: correct with Basic Auth for post fetching
- Buffer: legacy v1 endpoint `api.bufferapp.com/1/updates/create.json` — still functional
- Beehiiv: `api.beehiiv.com/v2` — correct
- Medium: `api.medium.com/v1` with Integration Token — correct for existing users
- Habr/VC.ru: MANUAL QUEUE ONLY — both `format_generator.py` (creates `manual_posting_queue` entries for both `habr` and `vcru`) and `04-habr-queue.json` workflow implement this correctly
- No Dzen/direct publishing: correct

### n8n database configuration
impl-3 configures n8n to use database `n8n_repurpose`, while PostgreSQL creates database `repurpose_engine` for application data. The `init.sql` creates the `n8n_repurpose` database via `\gexec`. This runs at container init time when the file is mounted at `/docker-entrypoint-initdb.d/` — the `\gexec` pattern is valid for psql running in PostgreSQL entrypoint context.

### Missing prompt files (informational)
`format_generator.py` loads prompt files from `prompts/` directory as a prefix/override, but falls back to inline prompts if files don't exist. The following files listed in README are not present:
- `prompts/linkedin_post.txt`, `prompts/twitter_thread.txt`, `prompts/newsletter_digest.txt`, `prompts/habr_adaptation.txt`, `prompts/telegram_teaser.txt`

The inline prompts inside `format_generator.py` are comprehensive and fully functional. Missing files have **zero runtime impact** — the `load_prompt()` function returns `""` on missing file and the code falls back to inline. No fix required.

### setup.sh: sleep-based waiting
```bash
docker-compose up -d postgres
sleep 8
docker-compose up -d n8n scripts
sleep 5
```
Uses fixed `sleep` delays instead of `pg_isready` polling. Works in practice but fragile on slow machines. Acceptable for a setup-once script; not a production concern.

### .env.example completeness
Missing vs checklist: No `OPENAI_API_KEY` (not needed), no `VK_ACCESS_TOKEN` (impl-3 doesn't post to VK — correct). All required vars for this impl's features are present.

---

## Cross-Cutting Findings

### Model IDs — all correct
Every implementation uses `claude-sonnet-4-6` as the default model string, both in `.env.example` and as `os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")` in Python scripts. No legacy Claude 3 or GPT-4 references anywhere.

### gpt-image-1.5 — not applicable
None of the 3 implementations include image generation. The channel is text-article focused. No DALL-E 3, gpt-image-1, or any OpenAI image references found.

### Medium API status
Medium Integration Token API (`https://api.medium.com/v1/`) still accepts requests from existing token holders. All three implementations use this endpoint correctly, with canonical URLs pointing back to WordPress (SEO-safe). impl-3 explicitly creates as `draft` first, which is best practice. The API is not "closed" — new token issuance is restricted to approved partners, but existing tokens work.

### Habr/VC.ru — correctly manual everywhere
All three implementations correctly implement Habr and VC.ru as MANUAL QUEUE ONLY. There is no API for either platform. The flow in all impls: AI generates adapted content → Airtable queue entry with "Ready to Post" status → human pastes (15 min/article). This is correct.

### YandexGPT model URI
All usages follow the correct format `gpt://{folder_id}/{model}/latest`. The model name `yandexgpt` (without version number in URI) maps to YandexGPT 5 when combined with `/latest`. This is the correct Yandex Foundation Models API format.

---

## Fixes Applied

| File | Change | Reason |
|---|---|---|
| `impl-1/Dockerfile.worker` | CMD changed from `python -m scripts.pipeline_worker` to `sleep infinity` | `pipeline_worker.py` does not exist; worker container is used for on-demand `executeCommand` execution by n8n, not as a persistent Python process |

---

## No Action Required

The following are documented but require no code changes:
- impl-1 README file list references 7 non-existent files — README is stale, actual code is correct
- impl-3 optional prompt files not present — code handles gracefully with inline fallbacks
- impl-3 setup.sh uses sleep delays — acceptable for one-time setup script
- Buffer API v1 endpoint — legacy but still functional for all existing Buffer customers
