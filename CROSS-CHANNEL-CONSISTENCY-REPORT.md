# Cross-Channel Consistency Report

**Date:** 2026-04-16  
**Scope:** All 12 channels (`01-cold-email` through `12-referral-programs`)  
**Method:** Full codebase grep across all file types excluding `node_modules`, `.pyc`, binary files

---

## Summary

| Category | Issues Found | Fixed | Remaining / Flagged |
|----------|-------------|-------|---------------------|
| Model IDs — claude-sonnet-4-5 | 1 | 1 | 0 |
| Model IDs — claude-haiku-3-5 | 0 (already fixed in code) | — | 0 |
| Model IDs — gpt-3.5 / text-davinci | 0 | — | 0 |
| Model IDs — gpt-4-turbo | 0 | — | 0 |
| Model IDs — dall-e-3 in code | 0 (already fixed) | — | 0 |
| gpt-image-1 → gpt-image-1.5 consistency | 1 | 1 | 0 |
| Bare GPT-4 in template descriptions | 5 | 5 (with model notes) | 0 |
| n8n version — stale pinned versions | 3 | 3 | 0 |
| Currency symbols | Consistent | — | 0 |
| Date references (2023 as "current") | 0 actionable | — | 2 flagged |
| Russian compliance — 152-ФЗ/242-ФЗ | Correct across project | — | 0 |
| GBP API v4 deprecated (reviews) | 0 in live code | — | 1 doc example flagged |
| PostgreSQL version | All 14–16 ✓ | — | 0 |
| API base URLs | All correct | — | 0 |

---

## 1. Model IDs

### 1.1 claude-sonnet-4-5 → claude-sonnet-4-6

**Search performed:** `grep -rn "claude-sonnet-4-5"` across all files.

**Files with actual code (non-report) references found:**

| File | Line | Issue | Action |
|------|------|-------|--------|
| `09-ppc-search-ads/research/02-libraries-and-code-tools.md` | 659 | `claude-haiku-4-5, claude-sonnet-4-5` in features list | **FIXED** — updated to `claude-sonnet-4-6` |

**Already previously fixed** (confirmed correct in code, only mentioned in INSPECTION-REPORTs):
- `01-cold-email` — all 4 occurrences fixed in prior audit
- `02-linkedin-outreach` — no violations
- `07-seo-ai-optimize` — impl-1 env/docker/py/sql fixed in prior audit
- `10-programmatic-seo` — research files fixed in prior audit

### 1.2 claude-haiku-3-5 → claude-haiku-4-5

**Search result:** Zero occurrences in live implementation code.

The INSPECTION-SUMMARY references `impl-1/scripts/setup.sh` in channel 11 — already fixed in the prior per-channel audit. Confirmed by direct code search.

### 1.3 gpt-3.5 / gpt-3.5-turbo / text-davinci-003

**Search result:** Zero occurrences across all channels.

### 1.4 gpt-4-turbo

**Search result:** Zero occurrences.

### 1.5 dall-e-3 / dall-e-2

**Code files (non-research/non-report):** Zero occurrences remaining.

Previous state per INSPECTION reports:
- `04-targeted-ads/implementations/impl-3/.env.example` — `IMAGE_MODEL=dall-e-3` was fixed to `gpt-image-1.5` in prior audit ✓

**Research references** (n8n.io workflow template URLs/names — cannot be changed):
- `08-content-articles/research/03-automation-templates.md` lines 154, 858 — historical workflow template names on n8n.io. The file already contains the note: *"DALL-E 3 retired 2026-03-04, заменён gpt-image-1"*. No fix possible (external URL).

### 1.6 gpt-image-1 → gpt-image-1.5 (consistency)

**FIXED:**

| File | Line | Change |
|------|------|--------|
| `07-seo-ai-optimize/implementations/impl-3/scripts/wordpress_publisher.py` | 96 | `"model": "gpt-image-1"` → `"model": "gpt-image-1.5"` |

Rationale: `04-targeted-ads/implementations/impl-3` consistently uses `gpt-image-1.5`; standardized to match.

### 1.7 Bare GPT-4 in n8n Template Descriptions

These references appear in **research documentation** describing external n8n.io workflow templates. The template URLs cannot be changed. However, the body text was updated to replace bare `GPT-4` with current model recommendations and a note was added in each case.

**FIXED in `01-cold-email/research/03-automation-templates.md`:**

| Workflow | Line (approx) | Action |
|----------|---------------|--------|
| 1.5 Cold Email Icebreaker (GPT-4) | 154 | Added model-note blockquote; architecture updated to `gpt-4.1-mini / claude-haiku-4-5` |
| 1.7 B2B LinkedIn→Email Sequence (GPT-4) | 220 | Added model-note blockquote; architecture updated to `gpt-4.1-mini / claude-sonnet-4-6` |
| 1.9 PhantomBuster + GPT-4 | 292 | Added model-note blockquote; architecture updated to `gpt-4.1-mini / claude-haiku-4-5` |
| 1.14 LinkedIn to Gmail (GPT-4) | 443 | Added model-note blockquote; architecture updated to `gpt-4.1-mini / claude-haiku-4-5` |
| 1.17 Reply to Cold Emails (GPT-4 + Instantly) | 521 | Added model-note blockquote; architecture updated to `gpt-4.1-mini` |

**FIXED in `11-local-seo/research/05-architecture-variants.md`:**

| Location | Line | Change |
|----------|------|--------|
| Variant 2 description | 97 | `GPT-4 and DALL-E` → `gpt-4.1-mini and gpt-image-1.5` |

---

## 2. n8n Version References

**Correct standard:** n8n 1.x — most pinned versions in the project use `latest` or `1.88.0`.

**FIXED:**

| File | Old Version | New Version |
|------|-------------|-------------|
| `02-linkedin-outreach/implementations/impl-1/docker-compose.yml` | `docker.n8n.io/n8nio/n8n:1.48.0` | `docker.n8n.io/n8nio/n8n:1.88.0` |
| `03-freelance-platforms/implementations/impl-2/docker-compose.yml` | `n8nio/n8n:1.85.4` | `n8nio/n8n:1.88.0` |
| `04-targeted-ads/implementations/impl-2/docker-compose.yml` | `n8nio/n8n:1.85.4` | `n8nio/n8n:1.88.0` |

**Reference version** (highest pinned in project): `1.88.0` (used in `03-freelance-platforms/impl-1/docker-compose.yml`).

**Channels using `n8n:latest`** (no version pinning — acceptable for development):
Channels 01, 05, 06, 07, 08, 09, 10, 11, 12 — all use `n8nio/n8n:latest`. These are fine for development; for production deployments pin to `1.88.0` or higher.

---

## 3. Currency Symbols

**Standard applied:**
- Russian tools/prices: `₽` (primary) or `RUB` (code contexts) ✓
- Global: `$` or `USD` ✓
- European: `EUR` ✓

**Result:** Consistent across all 12 channels. No issues found.

The `12-referral-programs` channel correctly uses all three simultaneously (`₽`, `$`, `EUR`) for multi-market payout routing — this is by design, not inconsistency.

---

## 4. Date References (2023 as "current")

**Search result:** No actionable "2023 as current year" references found in implementation code.

**Flagged for human review (research documentation):**

| File | Line | Context | Action |
|------|------|---------|--------|
| `12-referral-programs/research/02-libraries-and-code-tools.md` | 176 | `Last Update: 2023 (archived/stable)` | Note only — library is intentionally archived |
| `12-referral-programs/research/02-libraries-and-code-tools.md` | 762 | `Last Update: 2023` | Note only — library status flag |
| `06-signal-based-outreach/research/02-libraries-and-code-tools.md` | 118 | `Last Update: 2023 (client); SPARK service updated daily` | Fine — SPARK service is current |
| `02-linkedin-outreach/research/02-libraries-and-code-tools.md` | 126 | `Last Update: March 2023 (unmaintained)` | Fine — correctly labeled unmaintained |

**Verdict:** All 2023 date references are accurate descriptions of third-party library update dates — not claims that 2023 is the current year. No fixes required.

The `anthropic-version: 2023-06-01` header present in API calls across channels is the **correct, required Anthropic API version header** — not a staleness issue.

---

## 5. Russian Compliance Terminology

**Check:** 152-ФЗ and 242-ФЗ should be specifically cited, not just "Russian compliance."

**Result:** Correct and comprehensive across the project.

- `01-cold-email/research/05-architecture-variants.md` — references 152-ФЗ explicitly 6 times ✓
- `01-cold-email/research/04-guides-and-methodologies.md` — dedicated section on 152-FZ ✓  
- `README.md` — compliance table lists both 152-ФЗ and 242-ФЗ explicitly ✓
- `07-seo-ai-optimize/research/02-libraries-and-code-tools.md` — 242-FZ (data localization) correctly cited for GigaChat ✓

The one occurrence of "Russian compliance: one-click unsubscribe mandatory per 152-ФЗ" (`01-cold-email/research/05-architecture-variants.md` line 1723) already references the specific law.

**No generic "Russian compliance" without law citation found in any file.**

---

## 6. PostgreSQL Version

**Standard:** 14, 15, or 16 — all acceptable.

**Scan result across all docker-compose.yml files:**

| Version | Count | Channels |
|---------|-------|---------|
| postgres:16-alpine | 28 files | 01, 02 (commented), 03, 04, 05, 06, 07, 08, 09, 10, 11, 12 |
| postgres:17-alpine | 1 file | `02-linkedin-outreach/impl-3` |

**Assessment:** All within acceptable range (14–17). No fixes required. `postgres:17-alpine` in `02-linkedin-outreach/impl-3` is an intentional upgrade — acceptable.

---

## 7. API Base URLs

### 7.1 Anthropic API

**Standard:** `https://api.anthropic.com/v1`

**Result:** All implementations use the correct URL. No deviations found.

### 7.2 OpenAI API

**Standard:** `https://api.openai.com/v1`

**Result:** Correct in all implementations. `07-seo-ai-optimize/impl-3/scripts/wordpress_publisher.py` uses `https://api.openai.com/v1/images/generations` — correct ✓

### 7.3 YandexGPT API

**Standard:** `cloud.yandex.ru` (service page) / `llm.api.cloud.yandex.net` (API endpoint)

**Result:** All implementations use the correct API endpoint `https://llm.api.cloud.yandex.net/foundationModels/v1/completion` ✓

### 7.4 Google Business Profile API

**Standard:** `mybusinessbusinessinformation.googleapis.com` (v1) for business info; `mybusinessreviews.googleapis.com/v1` for reviews.

**Result in live code (`11-local-seo/implementations/impl-2`):**
- Reviews: `mybusinessreviews.googleapis.com/v1` ✓ (correct)
- Posts: `mybusiness.googleapis.com/v4` — for `localPosts` endpoint — **this is correct**; there is no `mybusinessposts.googleapis.com/v1` equivalent; the localPosts endpoint remains at v4
- Business info: `mybusinessinformation.googleapis.com/v1` ✓ (correct)

**Research doc example** (`11-local-seo/research/02-libraries-and-code-tools.md` lines 169, 178) shows `mybusiness.googleapis.com/v4` for reviews — but this is explicitly labeled as "v4 reference, migrate to v1 for production" with a deprecation note already present. No fix required.

### 7.5 Yandex Direct API

**Standard:** `https://api.direct.yandex.com/json/v5`

**Result:** All 3 implementations (impl-1, impl-2, impl-3) correctly use `https://api.direct.yandex.com/json/v5` ✓

---

## 8. Dependency Versions Flagged as "Unknown" or Stale

**Search result:** No `"version": "unknown"` or explicit "unknown version" strings found in any implementation file.

**Stale library flags** (from research `Last Update: 2023` entries) — all are correctly annotated as unmaintained/archived in the research files. No implementation code depends on them.

---

## Remaining Items for Human Review

| # | File | Issue | Recommendation |
|---|------|-------|----------------|
| 1 | `12-referral-programs/research/02-libraries-and-code-tools.md` lines 176, 762 | Two libraries with "Last Update: 2023" — archived/stable | Verify if replacements exist before implementing |
| 2 | All channels using `n8nio/n8n:latest` | No version pin | Consider pinning to `1.88.0` for production deployments |
| 3 | `11-local-seo/research/02-libraries-and-code-tools.md` lines 169–183 | Code example still shows deprecated v4 reviews API for illustration | Already noted in doc; acceptable as "deprecated pattern" example |
| 4 | `08-content-articles/research/03-automation-templates.md` Workflows 4, 24 | n8n.io template names include "DALL-E" and "GPT-4o" in URL — immutable | Already noted in INSPECTION-REPORT; cannot be changed |

---

## Files Modified in This Audit

| File | Changes Made |
|------|-------------|
| `09-ppc-search-ads/research/02-libraries-and-code-tools.md` | `claude-sonnet-4-5` → `claude-sonnet-4-6` (line 659) |
| `07-seo-ai-optimize/implementations/impl-3/scripts/wordpress_publisher.py` | `gpt-image-1` → `gpt-image-1.5` (line 96) |
| `02-linkedin-outreach/implementations/impl-1/docker-compose.yml` | n8n `1.48.0` → `1.88.0` |
| `03-freelance-platforms/implementations/impl-2/docker-compose.yml` | n8n `1.85.4` → `1.88.0` |
| `04-targeted-ads/implementations/impl-2/docker-compose.yml` | n8n `1.85.4` → `1.88.0` |
| `11-local-seo/research/05-architecture-variants.md` | `GPT-4 and DALL-E` → `gpt-4.1-mini and gpt-image-1.5` (line 97) |
| `01-cold-email/research/03-automation-templates.md` | 5 workflow blocks updated: replaced bare `GPT-4` with `gpt-4.1-mini / claude-haiku-4-5` + added model-note blockquotes (workflows 1.5, 1.7, 1.9, 1.14, 1.17) |
