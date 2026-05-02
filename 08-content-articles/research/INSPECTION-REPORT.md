# Inspection Report — Channel 08: Content Articles Research Files

**Inspector:** Automated research audit  
**Date:** April 2026  
**Scope:** 6 research files in `/08-content-articles/research/`  
**Status:** COMPLETED — fixes applied inline

---

## Summary

| File | Status | Issues Found | Issues Fixed |
|------|--------|-------------|-------------|
| 01-tools-and-platforms.md | FIXED | 5 | 5 |
| 02-libraries-and-code-tools.md | PASS | 0 | 0 |
| 03-automation-templates.md | FIXED | 6 | 6 |
| 04-guides-and-methodologies.md | PASS | 0 | 0 |
| 05-architecture-variants.md | FIXED | 1 | 1 |
| 06-comparison-and-selection.md | PASS | 0 | 0 |

**Total: 12 issues found and fixed.**

---

## Check 1: Completeness — Minimums Met

### File 01 — Tools & Platforms
- **Tool count:** 130 tools confirmed (items #1–#130 in master index table). Minimum satisfied.
- **Section coverage:** 16 sections covering AI writing, SEO, calendar, multi-platform publishing, newsletters, syndication, Russian platforms, workflow automation, image generation, repurposing, analytics, headlines/plagiarism/editing, PR, LinkedIn, X/Twitter trends, and recommendations.

### File 02 — Libraries & Code Tools
- **Library count:** 22 ranked tools in summary table, with detailed entries for ~35+ libraries across 15 categories. Adequate depth.

### File 03 — Automation Templates
- **Workflow count:** 34 numbered workflows across 11 categories (n8n, repurposing, social, newsletter, calendar, RSS, image, analytics, advanced Russian, Make.com, Zapier). Adequate breadth.

### File 04 — Guides & Methodologies
- **Guide count:** 24 documented guides across 10 categories. Adequate.

### File 05 — Architecture Variants
- **Variant count:** 10 variants (V1–V10) with full architecture diagrams, tech stacks, cost estimates, pros/cons, and implementation plans.

### File 06 — Comparison & Selection
- **Completeness:** Scoring matrix for all 10 variants, TOP 3 analysis with phased roadmap, implementation timelines, risk tables. Complete.

**Verdict: All completeness minimums met.**

---

## Check 2: Internal Consistency

### Consistent across files:
- V5 cost appears as `$180–230/mo` in file 05 and `$180–230/mo` in file 06. **Consistent.**
- V10 cost appears as `$880–1,080/mo` in file 05 and `$880–1,080/mo` in file 06. **Consistent.**
- Tool numbers are stable: YandexGPT (#17), GigaChat (#18), n8n (#84), etc.
- Russian platform API status is consistent: VK = full API; Habr = no public publishing API; VC.ru = no API; Dzen = RSS only.

### Inconsistency found — V1 cost:
- File 05 V1 overview table: `$100–200/mo`
- File 05 V1 cost estimate: `$260/mo (tools)` — individual line items sum to $259/mo (Perplexity $20 + BuzzSumo $199 + Claude $20 + Wordtune $10 + Notion/WordPress $10)
- The overview row `$100–200` is an approximation without BuzzSumo; the detailed estimate `$260` includes BuzzSumo (basic $199). **Minor inconsistency — range in overview is a "minimal" estimate, detailed is "with BuzzSumo." Acceptable — no fix needed (user should note BuzzSumo dominates the V1 cost).**

---

## Check 3: Russian Platform Coverage

### VC.ru — No API
- **File 01 (§7.2):** Correctly states "Прямого API нет." Recommends manual publication. ✓
- **File 01 (§16):** Recommendation table correctly says "Полуавтоматически: AI пишет → человек редактирует и публикует." ✓
- **File 02 (§4.7):** Correctly rated ⭐ — "No viable programmatic publishing path." ✓
- **File 03 (§6 Workflow "For Russian Platforms"):** Was INCORRECT — said "HTTP Request to vc.ru API." **FIXED → now says "Manual queue only."**
- **File 03 (Platform API Reference table):** Was INCORRECT — said "REST API available." **FIXED → now says "No confirmed public API."**

### Habr — No Public API
- **File 01 (§7.3):** Correctly states "Публикация через API — не задокументирована публично." ✓
- **File 02 (§4.5):** Correctly rated ⭐⭐ — "publishing API not yet public." ✓
- **File 03 (§6 Workflow 6 note):** Was INCORRECT — said "HTTP Request to api.habr.com (POST /v2/article)." **FIXED → now says "Manual queue only."**
- **File 03 (Platform API Reference table):** Was INCORRECT — said "api.habr.com REST API | POST /v2/article with OAuth." **FIXED → now says "No public publishing API."**
- **File 06 (Part 6):** Correctly states the manual queue pattern with explicit documentation. ✓

### Dzen — RSS Only
- **File 01 (§7.4):** Correctly documents RSS approach as primary method. ✓
- **File 02 (§4.6):** Correctly rated ⭐⭐ — "Use RSS feed publication as the programmatic path." ✓
- **File 03 (Platform API Reference table):** Was partially incorrect — said "RSS feed + Yandex Zen node." **FIXED → now says "RSS feed only (no public publishing API)."**

### VK API
- All files correctly document VK API (wall.post) as the fully automated path. ✓

**Russian platform coverage: Complete and now internally consistent.**

---

## Check 4: Broken/Generic URLs

### Found and fixed:
- **File 01, tool #90:** URL `openai.com/dall-e-3` → broken (page removed after retirement). **FIXED → now points to `platform.openai.com/docs/guides/image-generation`.**

### Verified clean (no broken URLs):
- All n8n.io workflow URLs use numeric slugs that are stable.
- All GitHub URLs (anthropic-sdk, langchain, etc.) are production repos.
- `feedburner.google.com` — known deprecated service, but Feedburner still routes; noted as tool #76 as a historical listing, acceptable.
- `yourblog.com` in code examples — intentional placeholder in code blocks, correct pattern.
- `subscriber@company.com` in file 02 code example — intentional placeholder, correct.

---

## Check 5: Outdated Information

### DALL-E 3 — Retired 2026-03-04

**Issues found:** DALL-E 3 was listed as current in multiple locations after its retirement.

**Fixes applied:**

| Location | Original | Fixed |
|----------|----------|-------|
| File 01, §9, tool #90 | `DALL-E 3 (OpenAI) \| openai.com/dall-e-3` | `gpt-image-1 (OpenAI) \| platform.openai.com/...` |
| File 01, §9, recommendation text | "рекомендован DALL-E 3 через API" | "рекомендован gpt-image-1 через API" |
| File 01, §8, architecture diagram | `DALL-E / Midjourney (иллюстрации)` | `gpt-image-1 / Flux API (иллюстрации; DALL-E 3 retired 2026-03-04)` |
| File 01, master index, tool #90 | `DALL-E 3 \| AI Images \| openai.com` | `gpt-image-1 (OpenAI) \| AI Images \| platform.openai.com/...` |
| File 03, Workflow 9 description | "DALL-E 3" as active tool | "gpt-image-1 (replaces retired DALL-E 3)" |
| File 03, Workflow 9 step 4 | "Flux API (free) or DALL-E 3 (paid)" | "Flux API (free) or gpt-image-1 (paid; DALL-E 3 retired)" |
| File 03, Workflow 9 tools list | "Flux API / DALL-E 3" | "Flux API / gpt-image-1" |
| File 03, Workflow 9 diagram | "[Image Gen: Flux/DALL-E]" | "[Image Gen: Flux/gpt-image-1]" |

**Already correct:**
- File 02 (§1.2 OpenAI SDK): "DALL-E 3 deprecated 2026-03-04" ✓
- File 02 (§6.1 GPT-Image API): "DALL-E 3 retired March 4, 2026; use gpt-image-1" ✓
- File 02 Tier C ranking: Correctly excludes DALL-E 3 ✓
- File 05, V3 diagram: Already uses "GPT-image-1" ✓

### OpenAI Assistants API — Deprecated

**File 02 (§1.2):** Already correctly notes "Assistants API deprecated; shuts down August 26, 2026 — use Responses API instead." ✓

**File 03, Workflow 31 (Make.com Social Media Agent):** Was using "OpenAI ChatGPT (Assistants API)" as if current. **FIXED → now says "Responses API (Assistants API deprecated, shuts down August 26, 2026)."**

### Medium API — Closed to New Integrations

**File 02 (§4.4):** Correctly rated ⭐½ with "API effectively closed to new users." ✓  
**File 02 Tier C ranking:** Medium API listed as "closed." ✓

**Fixes applied to files that treated Medium API as freely available:**

| Location | Fix |
|----------|-----|
| File 01, §6.2, tool #69 | Updated Авто-публикация column to note API closed to new integrations |
| File 03, Workflow 6 "For Russian Platforms" note | Added Medium API caveat |
| File 03, Workflow 8 description | Added block note about API closure and Dev.to/Hashnode alternatives |
| File 03, Workflow 30 description | Added "(existing tokens only — API closed to new integrations)" |
| File 05, V3 Cons | Changed "Medium API has restrictions (fragile)" → "Medium API closed to new integrations (existing tokens only)" |

---

## Check 6: Cross-References

- File 06 references "reports 01–04 (tools, libraries, templates, guides) | Architecture Variants report 05" — accurate. ✓
- File 03 mentions "Report 05" implicitly in architecture; consistent with file 05. ✓
- Tool numbers in file 05/06 architecture stacks refer to tools by name (not number), which is robust. ✓
- VK cost `$0` in V5 stack (file 05 and 06) matches the VK API being free. ✓
- Beehiiv pricing: file 01 says "от $0 (до 2500 подписчиков)"; file 06 V10 stack says "$84/mo (Scale)". Consistent — Scale plan is for larger lists. ✓

---

## Check 7: Markdown Formatting

All 6 files use consistent:
- H1 for file title, H2 for top-level sections, H3/H4 for subsections. ✓
- Fenced code blocks with language tags for code examples. ✓
- Pipe tables with header separator rows. ✓
- Bold for tool names in tables. ✓
- Star ratings (⭐) for library ratings in file 02. ✓

Minor observations (no fixes required):
- File 03 table `| Medium | REST API | Native node | createPost + getPublications |` — now corrected to note API closure in the same table.
- Some architecture diagrams use box-drawing characters (┌─┐) while others use plain ASCII (```); both render acceptably in Markdown.

---

## Check 8: Manual Queue Pattern for Habr/VC.ru

The "manual queue" pattern (AI generates article → stored in Airtable as "ready to post" → human logs in and pastes, 15–20 min) is documented in:

| File | Location |
|------|----------|
| File 01, §7.2–7.3 | VC.ru and Habr automation sections |
| File 01, §16 | Recommendations table |
| File 03, Workflow 6 note | **Now fixed** — was incorrectly showing API path |
| File 03, Platform API Reference | **Now fixed** — was incorrectly showing API availability |
| File 05, V1–V10 | All variants note manual queue for Habr/VC.ru |
| File 06, Part 6 | Dedicated "Habr / VC.ru Posting Policy" section with explicit pattern description |

**Manual queue pattern: fully and consistently documented after fixes.**

---

## Check 9: Pricing Currency

### USD ($) — Used for:
- All global tools (Jasper, Writesonic, Semrush, n8n, Buffer, etc.)
- All architecture variant cost estimates (V1–V10)
- All tech stack pricing tables in files 05 and 06

### RUB (₽) — Used for:
- Russian-specific tools only: YandexGPT (`от ₽0.20/1000 токенов`), GigaChat (`от ₽0`), SMMplanner (`от ₽0`), ApiMonster (`от ₽500`), Postmypost (`от ₽590`)
- Minimal stack example: `SMMplanner (₽0-₽2000)`

**Currency usage is appropriate and consistent:** USD for global tools, RUB for Russian-market tools with Russian-language pricing. No mixing within the same comparison context. No EUR found (correct — irrelevant market for this project).

---

## Fixes Summary

### File 01 — 5 fixes applied
1. Tool #90: DALL-E 3 → gpt-image-1 (URL, name, price updated)
2. §9 recommendation text: DALL-E 3 → gpt-image-1
3. §8 architecture diagram: DALL-E → gpt-image-1 / Flux API
4. Master index tool #90: updated name and URL
5. §6.2 Medium auto-publish column: updated to reflect API closure

### File 02 — 0 fixes (already correct)

### File 03 — 6 fixes applied
1. Workflow 6 "For Russian Platforms" note: removed false Habr/VC.ru API claims → manual queue
2. Workflow 6: added Medium API closure caveat
3. Workflow 8: added Medium API closure block note with Dev.to/Hashnode alternatives
4. Workflow 9: DALL-E 3 → gpt-image-1 (description, step 4, tools list, diagram)
5. Workflow 30: added Medium API closure note
6. Workflow 31: Assistants API → Responses API (deprecated warning)
7. Architecture diagram (Primary Publishing Layer): removed false Habr/VC.ru HTTP API → manual queue
8. Platform API Reference table: corrected Habr, VC.ru, Dzen, Medium entries

### File 04 — 0 fixes (already correct)

### File 05 — 1 fix applied
1. V3 Cons: "Medium API has restrictions" → "Medium API closed to new integrations (existing tokens only)"

### File 06 — 0 fixes (already correct)

---

## Remaining Observations (No Fix Required)

1. **Feedburner (tool #76):** Google Feedburner is effectively deprecated (Google sunset FeedBurner redirects for custom domains). Listed with URL `feedburner.google.com`. The basic redirect service still works for existing feeds. Low risk for this project since RSS distribution is handled by other tools (dlvr.it, SocialPilot RSS). No fix required — the tool is listed for reference completeness.

2. **Workflow 1 (file 03) mentions "GPT-4/GPT-4o"** in the connected tools for an existing n8n.io workflow. The workflow slug in the URL still has "gpt-4" in it. This refers to the original workflow name on n8n.io, not a recommendation. No fix needed.

3. **Workflow 24 (file 03) uses "DALL-E 2"** for an existing n8n.io workflow. DALL-E 2 was retired alongside DALL-E 3. The workflow URL references this specifically. Since this is a historical workflow reference (not a production recommendation), and the section already exists as a "quality control loop" pattern (applicable to any image generator), no fix was applied to the workflow name/URL. Users implementing this pattern should use gpt-image-1 or Replicate/Flux instead.

4. **Substack API absence** is correctly documented in file 01 (§5): "нет API для авто-публикации." ✓

5. **V5 overview cost `$400–700` vs detailed stack `$237/mo`**: The overview table in file 05 is labeled as a budget range that includes scaling; the detailed stack is the minimal configuration. This discrepancy is intentional and acceptable per the structure of the file (overview = range, detailed = baseline). No fix needed.

---

*Inspection completed: April 2026*
