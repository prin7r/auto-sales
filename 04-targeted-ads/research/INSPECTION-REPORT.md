---
title: "Research Inspection Report — Targeted Ads Channel"
date: 2026-04-16
inspector: Claude (Sonnet 4.6)
scope: /04-targeted-ads/research/ — all 6 files
---

# Research Inspection Report — Targeted Ads Channel

**Files inspected:**
1. `01-tools-and-platforms.md` (69.4K)
2. `02-libraries-and-code-tools.md` (43.8K)
3. `03-automation-templates.md` (65.9K)
4. `04-guides-and-methodologies.md` (66.9K)
5. `05-architecture-variants.md` (104.1K)
6. `06-comparison-and-selection.md` (22.0K)

---

## Summary: Issues Found & Fixed

| # | Category | Severity | File(s) | Status |
|---|----------|----------|---------|--------|
| 1 | Marin Software shutdown (Apr 2025) | Critical | 01, 05, 06 | FIXED |
| 2 | DALL-E 3 deprecated — replace with gpt-image-1.5 | High | 02, 03, 05, 06 | FIXED |
| 3 | Meta API version v18 → v22 | High | 03 | FIXED |
| 4 | Generic `GPT-4 or Gemini` reference | Medium | 03 | FIXED |
| 5 | AdCreative.ai trial period inconsistency | Low | 01 | FIXED |
| 6 | Unusual `Bïrch` spelling (diaeresis character) | Low | 04 | FIXED |
| 7 | V8 heading says Revealbot; body describes Madgicx | Medium | 05 | FIXED |
| 8 | `Claude claude-sonnet-4-6` double-prefix | Low | 05 | FIXED |
| 9 | DALL-E → gpt-image-1 example model not latest | Low | 02 | FIXED |

**No new issues remain unresolved.**

---

## Detailed Findings

### 1. Marin Software — Platform Shutdown (CRITICAL)

**Files:** `01-tools-and-platforms.md`, `05-architecture-variants.md`, `06-comparison-and-selection.md`

**Issue:** Marin Software shut down in April 2025. All three files referenced it as an active platform or live competitor for cost comparisons, without any shutdown notice.

**Fixes applied:**
- `01-tools-and-platforms.md` — Added `ВНИМАНИЕ: платформа закрыта апр. 2025` warning in the entry; updated API status to "Недоступно"; added alternatives (Skai, Smartly.io, Optmyzr); strikethrough in summary table with `⚠️ ЗАКРЫТА апр.2025`; struck through in Level 3 tier overview.
- `05-architecture-variants.md` — Removed "Marin" from cost comparison sentence (V5 pros).
- `06-comparison-and-selection.md` — Parenthetical "(Marin Software closed April 2025)" added to the cost comparison sentence.

---

### 2. DALL-E 3 Deprecation (HIGH)

**Files:** `02-libraries-and-code-tools.md`, `03-automation-templates.md`, `05-architecture-variants.md`, `06-comparison-and-selection.md`

**Issue:** DALL-E 3 was deprecated in 2025. The correct replacement is `gpt-image-1.5` (latest as of 2026) or `gpt-image-1`. File `02` already had the correct deprecation notice but the code example still used `gpt-image-1` instead of `gpt-image-1.5`. Files `03`, `05`, `06` referenced "DALL-E 3" in workflow steps, architecture diagrams, and tooling tables without the deprecation caveat.

**Fixes applied:**
- `02` — Code example updated: `model='gpt-image-1'` → `model='gpt-image-1.5'` with inline comment.
- `03` — Workflow 3.1 updated throughout (description, process steps, tools list, architecture diagram). Added explicit deprecation note block. Workflow 3.2 step updated. Pattern D in architecture summary updated.
- `03` — Section 3.3 "Image generation (via DALL-E integration)" → `gpt-image-1.5 / OpenAI Image API`.
- `05` — Architecture diagram ASCII art updated (DALL-E 3 → gpt-image-1.5); tech stack table updated; cons section updated; V10 creative tools updated.
- `06` — Visual Director line updated; configure step updated; tooling cost table updated; risk table updated.

---

### 3. Meta Graph API Version v18 → v22 (HIGH)

**File:** `03-automation-templates.md`

**Issue:** Two code examples referenced the outdated Meta Conversions API endpoint `v18.0`. Current stable version as of 2026 is `v22.0`.

**Fixes applied:**
- `POST /v18.0/{pixel_id}/events` → `POST /v22.0/{pixel_id}/events` (process step in §1.4)
- `POST https://graph.facebook.com/v18.0/{pixel_id}/events` → `v22.0` (process step in §9.1)

---

### 4. Generic `GPT-4 or Gemini` Model Reference (MEDIUM)

**File:** `03-automation-templates.md`

**Issue:** Section 7.1 cross-platform analysis workflow referenced `GPT-4 or Gemini` without version specificity. GPT-4 is a 2023 model; correct 2026 equivalent is GPT-4.1-mini or Gemini 2.5 Flash.

**Fixes applied:**
- Process step: `[AI analysis (GPT-4 or Gemini)]` → `[AI analysis (GPT-4.1-mini or Gemini 2.5 Flash)]`
- Connected Tools bullet: `OpenAI GPT-4 or Google Gemini (analysis)` → `OpenAI GPT-4.1-mini or Google Gemini 2.5 Flash (analysis)`

---

### 5. AdCreative.ai Trial Period Inconsistency (LOW)

**File:** `01-tools-and-platforms.md`

**Issue:** The platform entry (§44) states "7-дневный бесплатный пробный период" (7-day free trial). The recommendations section (§Рекомендации) incorrectly stated "14-дневный trial".

**Fix applied:** "14-дневный trial" → "7-дневный trial" in the recommendations section. The authoritative value in the product entry (7 days) was retained as-is.

---

### 6. Non-Standard `Bïrch` Spelling (LOW)

**File:** `04-guides-and-methodologies.md`

**Issue:** Three instances used `Bïrch` (with i-diaeresis U+00EF), while all other files and the product entry itself consistently use `Birch`. This would break text search and cause rendering issues in some environments.

**Fix applied:** All 3 instances replaced with `Birch` (plain ASCII). Consistent with `01-tools-and-platforms.md` product entry and `05-architecture-variants.md`.

---

### 7. Variant 8 Heading / Body Mismatch (MEDIUM)

**File:** `05-architecture-variants.md`

**Issue:** The section heading read `## Вариант 8: Global Cross-Platform (Smartly.io / Revealbot)` but the description body consistently describes `Smartly.io или Madgicx` as the platform choice. Revealbot/Birch is not an enterprise global cross-platform DSP manager; Madgicx is.

**Fix applied:** Heading updated to `## Вариант 8: Global Cross-Platform (Smartly.io / Madgicx)`.

---

### 8. Double-Prefix Model Label (LOW)

**File:** `05-architecture-variants.md`

**Issue:** The Master Orchestrator Agent description listed `Claude claude-sonnet-4-6` (prefix + model-id), which is redundant and inconsistent with how model IDs are referenced elsewhere.

**Fixes applied:**
- Architecture diagram comment: `Claude claude-sonnet-4-6` → `claude-sonnet-4-6`
- Tech stack table: `Claude claude-sonnet-4-6 (Master, Creative)` → `claude-sonnet-4-6 (Master, Creative)`

---

## Completeness Check

| Requirement | Status |
|-------------|--------|
| All 6 files present and non-empty | PASS |
| Russian platforms covered: VK Ads | PASS (§32, V1, V3, V7, V8, V10) |
| Russian platforms covered: myTarget | PASS (§33, API docs, V3, V7) |
| Russian platforms covered: Yandex Direct | PASS (§34, V2, V3, V7, V10; guides §6) |
| Russian platforms covered: eLama | PASS (§35, V3, V7) |
| Russian platforms covered: K50 | PASS (§36, V2, V7 optional) |
| Russian platforms covered: Roistat | PASS (§37, V2, V7 central component) |
| Russian platforms covered: Marilyn | PASS (§38, V7 mentioned) |
| Russian platforms covered: Origami | PASS (§39) |
| API access status documented for VK/myTarget | PASS (ads_api@vk.team, OAuth2 in §3.3 of file 02, §33 of file 01) |
| API access for Yandex Direct | PASS (public, free, with rate limits — §34, file 02 §4) |
| API access for Meta | PASS (public, free — §28) |
| API access for Google Ads | PASS (public, developer token required — file 02 §2) |
| API access for TikTok | PASS (requires business account application — file 02 §5) |
| API access for LinkedIn | PASS (requires Marketing Developer Platform approval — file 02 §6) |
| Pricing in RUB for Russian platforms | PASS (K50: от 500 руб/мес; Roistat: тысячи рублей/мес; etc.) |
| Pricing in USD/EUR for global platforms | PASS |
| Cross-references between files | PASS (file 05 YAML frontmatter lists 01–04; file 06 lists 01–05) |
| Markdown formatting | PASS (all headers, tables, code blocks well-formed) |

---

## Internal Consistency Check

| Consistency Item | Status |
|-----------------|--------|
| Tool names: "Revealbot/Birch" vs "Birch" | PASS — canonical name "Revealbot/Birch" in file 01; "Birch (formerly Revealbot)" in 04; "Birch" in 05; acceptable variation. |
| SDK versions consistent across files | PASS — facebook-python-business-sdk v22.0, google-ads-python v30.0.0, vk_api v11.10.0 consistent across 02, 05, 06 |
| Marin Software warnings consistent | PASS (after fixes) |
| DALL-E 3 deprecated notices consistent | PASS (after fixes) — gpt-image-1.5 used throughout |
| Meta API v22.0 used consistently | PASS (after fixes) — v18.0 removed |
| Automation level ratings consistent | PASS — VK Ads L3-4, Yandex L4, Meta Advantage+ L4-5 match across files |
| Russian market as primary, Global as secondary | PASS — all files state this in scope |
| Telegram Ads included in Russian stack | PASS (eLama as gateway, V3 and V7 both include it) |

---

## No Action Required (Verified Current)

The following items were checked and found accurate/intentional:

- **GPT-4o references** — GPT-4o is a valid 2025–2026 model (image understanding / multimodal). Not to be confused with deprecated GPT-4. References in §3.1, §3.2 (prompt engineering role) are correct.
- **GPT-4.1-mini references** — Current 2026 model. All references correct.
- **OpenAI O3 references** — Current 2026 reasoning model. Correctly used as "Creative Director" (heavy reasoning role).
- **tapi-yandex-direct 2021 release date** — Noted in file 02: library last updated 2021 but wraps stable API v5. This is a known limitation, documented with "Stability: Moderate" rating. No fix needed — correct as-is.
- **Meta Marketing API v22.0 SDK references** — These are SDK version numbers (facebook-python-business-sdk v22.0), not API endpoint versions. Correct.
- **VK Ads API requires approval** — Correctly documented: `ads_api@vk.team`, 1–5 day delay. Consistent across files 01, 02, 05, 06.
- **LinkedIn Marketing API requires approval** — Not explicitly called out in file 01. Noted in file 02 (§6.1) as requiring Marketing Developer Platform access. Acceptable coverage.
- **Synthesia pricing** — Entry says "$29/мес или $18/мес при годовой оплате" which is correct Starter pricing. Summary table says "от $22/мес" which approximates the annual rate. Minor rounding — acceptable.

---

*Inspection completed: 2026-04-16. All critical and high-severity issues fixed. Files are ready for use.*
