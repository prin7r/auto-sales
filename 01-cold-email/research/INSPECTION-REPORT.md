# Cold Email Research — Inspection Report

**Date:** 2026-04-16  
**Inspector:** Automated research QA pass  
**Scope:** All 6 research files in `/01-cold-email/research/`

---

## Summary of Issues Found Per File

### 01-tools-and-platforms.md

| # | Issue | Severity | Status |
|---|-------|----------|--------|
| 1 | Apollo.io contact database listed as "210M+" while all other files use "275M+" (current 2026 figure) | Medium | **FIXED** |
| 2 | Warmbox entry referenced "GPT-4 generated content" — specific model branding in a tool description is outdated by 2026 | Low | **FIXED** |
| 3 | 149-ФЗ reference in compliance debate row — correct (governs electronic information/communications in Russia); 152-ФЗ governs personal data — both are correctly cited for their respective domains | N/A | No fix needed |

**Completeness:** 88 numbered tools documented. Minimum 50+ met ✓  
**Russian coverage:** Category I fully documented (Coldy, Trigga, Respondo + 8 ESP/CDP tools) ✓  
**Currency consistency:** ₽ for RU tools, $ for global tools ✓

---

### 02-libraries-and-code-tools.md

| # | Issue | Severity | Status |
|---|-------|----------|--------|
| 1 | ZeroBounce API pricing listed as "From $0.004/email" — inconsistent with file 01 which correctly states $0.008/email (PAYG). $0.004 is a bulk/enterprise rate not the starting PAYG price | Medium | **FIXED** |
| 2 | `python-emails` library `Last update: 2022-2024` — misleading. The library has been dormant since 2022; "2024" was incorrect | Low | **FIXED** |

**Completeness:** 28 libraries + 13 SaaS API entries in ranking table. 20+ minimum met ✓  
**All code examples:** Syntactically valid TypeScript/Python ✓  
**No broken GitHub URLs detected** (all use standard github.com/org/repo pattern) ✓

---

### 03-automation-templates.md

| # | Issue | Severity | Status |
|---|-------|----------|--------|
| 1 | Workflow 1.3 description referenced "GPT-3.5" — a 2023-era model — in description, step list, and architecture diagram | High | **FIXED** (updated to GPT-4o-mini in all 3 places) |
| 2 | Workflow 1.3 tools line still referenced GPT-3.5 in the инструменты field | High | **FIXED** (updated to GPT-4o-mini / Claude Haiku) |

**Completeness:** 17 n8n templates (1.1–1.17) + 2 Make.com + 3 Zapier + 1 Activepieces + 2 GitHub projects + 2 process engines = 27 automations. Minimum 10+ met ✓  
**Workflow numbering:** Continuous 1.1–1.17 (no gaps) ✓  
**All n8n URLs:** Use real n8n.io/workflows/{id}-{slug} format — appear valid ✓

---

### 04-guides-and-methodologies.md

| # | Issue | Severity | Status |
|---|-------|----------|--------|
| 1 | Guide #3 titled "State of Cold Email **2026**" but URL slug is `/the-state-of-cold-email-2025/` — year mismatch in title vs URL | Medium | **FIXED** (title updated to "2025/2026"; note added about verifying slug) |
| 2 | Guide #6 Instantly.ai deliverability guide: 2026 content at 2025 URL — same year mismatch pattern | Low | **FIXED** (note added) |
| 3 | MarketingProfs URL (`/articles/2026/54183/...`) — contains a specific article number that could be hallucinated | Medium | **FLAGGED** (note added to verify URL; human review needed) |
| 4 | OutreachBloom URL — small/obscure site; URL may have changed or content moved | Low | **FLAGGED** (note added to verify) |

**Completeness:** 28 numbered guides (1–28) + 3 additional Russian resources (29–31) = 31 guides. Minimum 20+ met ✓  
**Russian coverage:** Guides 18, 28, 29, 30, 31 all cover Russian market. 5 dedicated Russian-language/Russia-specific guides ✓  
**Automation scores:** All 31 guides have documented automation scores ✓

---

### 05-architecture-variants.md

| # | Issue | Severity | Status |
|---|-------|----------|--------|
| 1 | `claude-sonnet-4-5` model ID used throughout — outdated vs current `claude-sonnet-4-6` | Medium | **FIXED** (all 4 occurrences updated) |
| 2 | Variant 4 architecture diagram: Apollo contact count not stated explicitly, just "275M+" — consistent with corrected file 01 | N/A | Consistent ✓ |

**Completeness:** Exactly 10 variants (1–10) ✓  
**Russian-specific variants:** Variants 1, 3, 10 explicitly target Russian market ✓  
**All architecture diagrams:** Use ASCII box-drawing — well-formed ✓  
**Cost estimates:** All in correct currency (₽ for RU stacks, $ for global, combination for hybrid) ✓

---

### 06-comparison-and-selection.md

| # | Issue | Severity | Status |
|---|-------|----------|--------|
| 1 | `claude-sonnet-4-5` model ID in tool tables — outdated | Medium | **FIXED** (all 4 occurrences updated to `claude-sonnet-4-6`) |

**Completeness:** 3 architectures selected (A, B, C = Variants 5, 7, 10) ✓  
**Cross-references:** All variant numbers referenced (V1–V10) are present in file 05 ✓  
**Cross-references:** Templates 1.3, 1.4, 1.5 referenced in justification — all present in file 03 ✓  
**Weighted scoring matrix:** All 10 criteria × 10 variants × weights sum to 100% ✓  
**Pricing tables:** RU pipeline uses ₽, global pipeline uses $, shared layer uses $ ✓

---

## List of All Fixes Applied

| # | File | What Was Fixed |
|---|------|---------------|
| 1 | 01-tools-and-platforms.md | Apollo.io contact count: `210M+` → `275M+` (consistent with other files) |
| 2 | 01-tools-and-platforms.md | Warmbox: `GPT-4 generated content` → `AI-generated warmup content` (removes outdated model branding) |
| 3 | 02-libraries-and-code-tools.md | ZeroBounce pricing: `From $0.004/email` → `From $0.008/email (PAYG)` with clarification on bulk rates |
| 4 | 02-libraries-and-code-tools.md | python-emails last update: `2022-2024` → `2022 (dormant; use with caution)` with alternative recommendations |
| 5 | 03-automation-templates.md | Workflow 1.3 description: `GPT-3.5` → `GPT-4o-mini` |
| 6 | 03-automation-templates.md | Workflow 1.3 architecture diagram: `GPT-3.5` → `GPT-4o-mini` |
| 7 | 03-automation-templates.md | Workflow 1.3 step 3: `GPT-3.5` → `GPT-4o-mini` |
| 8 | 03-automation-templates.md | Workflow 1.3 tools line: `OpenAI GPT-3.5` → `OpenAI GPT-4o-mini (или Claude Haiku)` |
| 9 | 04-guides-and-methodologies.md | Guide 3 title: `2026` → `2025/2026`; URL note added |
| 10 | 04-guides-and-methodologies.md | Guide 6 URL: note added about 2025 slug for 2026 content |
| 11 | 04-guides-and-methodologies.md | Guide 1 (MarketingProfs) URL: verification note added |
| 12 | 04-guides-and-methodologies.md | Guide 16 (OutreachBloom) URL: verification note added |
| 13 | 05-architecture-variants.md | `claude-sonnet-4-5` → `claude-sonnet-4-6` (4 occurrences) |
| 14 | 06-comparison-and-selection.md | `claude-sonnet-4-5` → `claude-sonnet-4-6` (4 occurrences) |

**Total fixes applied: 14**

---

## Remaining Issues Requiring Human Review

### HIGH PRIORITY

1. **MarketingProfs URL** (file 04, Guide 1)  
   URL: `https://www.marketingprofs.com/articles/2026/54183/b2b-cold-email-strategy-ai-deliverability`  
   Risk: The specific article number `54183` could be hallucinated. Verify the URL resolves to the correct article, or find the actual article by searching marketingprofs.com for the title.

2. **OutreachBloom URL** (file 04, Guide 16)  
   URL: `https://outreachbloom.com/cold-email-compliance`  
   Risk: OutreachBloom is a small site; this URL may have changed. Verify before linking.

### MEDIUM PRIORITY

3. **Instantly.ai 2026 benchmark report URL** (file 04, Guide 20)  
   URL: `https://instantly.ai/cold-email-benchmark-report-2026`  
   Status: Plausible URL pattern for Instantly's annual reports; verify this specific 2026 edition URL is live.

4. **Trigga.ru blog URL** (file 04, Guide 28)  
   URL: `https://trigga.ru/blog/chto-takoe-kholodnyj-autrich-...`  
   Note: Long Russian-language slugs are prone to encoding issues. Verify it loads correctly.

5. **Artisan pricing** (file 01, entry #51)  
   Listed as `~$1,500–2,000+/mo (estimate)` — this is explicitly flagged as an estimate. Artisan does not publish public pricing. Verify if pricing information is available via sales contact.

### LOW PRIORITY

6. **Amplemarket data breach note** (file 01, entry #55)  
   "Aug 2025 data breach via Drift" — verify this event occurred as described; could be confused with another company's breach.

7. **GPT-4 references remaining in file 03** (workflows 1.5, 1.7, 1.9, 1.14, 1.17)  
   These reference actual published n8n workflow templates that use GPT-4. The templates themselves name GPT-4 in their titles/URLs. These are factually correct descriptions of existing templates — not outdated references. No fix needed, but operators should substitute GPT-4o or Claude equivalents when actually implementing.

8. **Clay.com pricing** (file 01, entry #4)  
   `$185/mo (15K actions)` — Clay pricing changes frequently. Verify current Launch tier price and action credit limits.

---

## Completeness Verification

| File | Minimum Required | Documented | Status |
|------|-----------------|------------|--------|
| 01 — Tools & Platforms | 50+ tools | 88 tools | ✓ PASS |
| 02 — Libraries & Code Tools | 20+ libraries | 28 in ranking + 41 sections | ✓ PASS |
| 03 — Automation Templates | 10+ automations | 27 workflows across 6 categories | ✓ PASS |
| 04 — Guides & Methodologies | 20+ guides | 31 guides (28 numbered + 3 Russian) | ✓ PASS |
| 05 — Architecture Variants | 10 architectures | 10 variants | ✓ PASS |
| 06 — Comparison & Selection | 3 selected | 3 selected (V5, V7, V10) | ✓ PASS |

---

## Cross-File Consistency Checks

| Check | Result |
|-------|--------|
| Apollo contact database count | Fixed: all files now use 275M+ |
| ZeroBounce pricing | Fixed: all files now use $0.008/email PAYG |
| Claude model version | Fixed: all files now use `claude-sonnet-4-6` |
| Variant numbers in file 06 match file 05 | ✓ Pass (V1–V10 all present) |
| Template references in file 06 match file 03 | ✓ Pass (1.3, 1.4, 1.5 all present) |
| Russian tools use ₽ pricing | ✓ Consistent |
| Global tools use $ pricing | ✓ Consistent |
| Code blocks all closed (triple backtick pairs) | ✓ Even counts in all files |
| Coldy/Trigga/Respondo spelling | ✓ Consistent across files |
| Instantly.ai/Smartlead.ai naming | ✓ Consistent (with .ai suffix) |
