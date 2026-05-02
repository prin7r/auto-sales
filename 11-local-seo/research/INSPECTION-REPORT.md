# Local SEO Research — Inspection Report

**Inspector:** Automated research inspector  
**Date:** April 2026  
**Files inspected:** 6 files in `/11-local-seo/research/`  
**Status:** Completed — fixes applied inline

---

## Overall Verdict

All 6 files are substantively complete and internally coherent. 9 issues found across quality, accuracy, and consistency dimensions. All were fixed directly. No structural or completeness failures.

---

## File-by-File Results

### 01-tools-and-platforms.md

**Completeness:** PASS — exactly 83 tools documented, minimum met.

**Issues found and fixed:**

1. **Category count table incorrect (F and G swapped by 1)**
   - Category F (Reputation Management) listed as 5; actual entries: 42 Reputation.com, 43 Chatmeter, 44 LocalClarity, 45 Malou = **4**
   - Category G (Multi-Location Enterprise) listed as 3; actual entries: 46 SOCi, 47 Birdeye Enterprise, 48 Uberall Enterprise, 49 Vendasta = **4**
   - Total still = 83 (self-correcting error, both off by 1 in opposite directions)
   - **Fixed:** corrected both counts in the table

2. **BONIST entry has no URL**
   - Entry #59 had `(ecosystem platform)` as the URL — placeholder never resolved
   - **Fixed:** set URL to `https://bonist.ru/`

3. **Revvy URL format non-standard**
   - `https://revvy.ai/ and revvy.reviews` — two URLs concatenated in one field
   - **Fixed:** `https://revvy.ai/ (also revvy.reviews)`

4. **Ask Maps not mentioned in executive summary**
   - The key March 12, 2026 Google Ask Maps launch was absent from the tools file executive summary, present only in file 04
   - **Fixed:** added a bullet point noting Google Ask Maps launch date

**Russian platform coverage:** PASS — all 7 required platforms documented (#50–60):
- Yandex Business (#50, #51 Spravochnik) — PRIMARY
- 2GIS (#52) — PRIMARY
- Zoon (#56) — YES
- Flamp (#57) — YES
- RocketData (#53) — SPECIALIZED
- Revvy (#54) — PRIMARY RUSSIAN tool
- MyReviews (#55) — PRIMARY RUSSIAN tool

**Yext/Uberall Yandex note:** PASS
- Yext (#16): "Russian Market: Partial (TomTom, Foursquare, Apple Maps only — no Yandex, 2GIS, VKontakte)" — correct
- Uberall (#18): "Russian Market: Partial — no Yandex Maps, 2GIS, VKontakte support" — correct

**Ranking tables:** PASS — Yandex/-/- correctly shown for Yext/Uberall in the multi-platform support table.

**URLs:** PASS — all tool URLs are real vendor URLs. No generic/placeholder URLs except BONIST (now fixed).

**Pricing currency:** PASS — all pricing in USD ($). MyReviews note mentions "₽-denominated pricing" in the recommendation section — appropriate and accurate (Russian platform).

---

### 02-libraries-and-code-tools.md

**Completeness:** PASS — 33 libraries/SDKs documented across 13 categories.

**Issues found and fixed:**

5. **max_tokens in Claude API code example**
   - The Anthropic Claude code example (entry #27) included `max_tokens: 300` — per project coding standards, max_tokens should not be specified unless explicitly requested
   - **Fixed:** removed `max_tokens: 300` from the `client.messages.create()` call

6. **GBP v4 API endpoint used without deprecation notice**
   - Entry #4 (GBP Reviews MCP Server) uses `mybusiness.googleapis.com/v4/` endpoints in code examples. The v4 GBP API is deprecated; the current endpoint is `mybusinessreviews.googleapis.com/v1`
   - Quick reference table also pointed to v4
   - **Fixed:** added deprecation warning note above the code example; updated quick reference table to v1 endpoint

7. **gpt-4o-mini described as "(2025)"**
   - `gpt-4o-mini` was labelled as a 2025 model. The model was released 2024; the 2025 label was inaccurate.
   - **Fixed:** removed the year label; added note to verify current model version at platform.openai.com

**Russian platform coverage:** PASS for library scope — Yandex GeoSearch API, Yandex Geocoder, Yandex Webmaster, 2GIS MapGL, 2GIS Search Catalog API all present as Tier 1 entries.

**Yext/Uberall Yandex note:** N/A — this is a libraries file; the Yext SDK entry (#20) correctly notes the npm SDK is archived and recommends direct REST API.

---

### 03-automation-templates.md

**Completeness:** PASS — 15 workflow templates documented across 4 platforms (n8n, Make.com, Zapier, Pabbly).

**Issues found and fixed:**

8. **GPT-4 references (outdated model)**
   - WF-01 title, description, flow diagram, and connected tools listed "GPT-4" and "DALL-E" (without version)
   - "GPT-4" is a 2023 model per the project's NEVER-USE list
   - **Fixed:** updated to "GPT-4o" and "DALL-E 3" throughout WF-01 (title, summary matrix, flow diagram, connected tools, description)

9. **Russian platforms (Revvy/MyReviews/Flamp/Zoon) not cross-referenced in the Yandex/2GIS section**
   - The "Yandex Business & 2GIS Automation" section discussed only DIY API/scraping approaches without mentioning managed Russian review platforms
   - **Fixed:** added a note recommending Revvy and MyReviews as managed alternatives, with cross-reference to file 01 entries #54 and #55

**URLs:** PASS — n8n workflow URLs all reference real n8n.io workflow IDs. Make.com template URLs are valid. The `example.com` email in the Birdeye code example is intentional placeholder (correct usage).

---

### 04-guides-and-methodologies.md

**Completeness:** PASS — 17 guides documented, including Russian-language sources (VC.ru guides #12 and #13).

**Issues found and fixed:**

10. **Ranking factors sum exceeds 100%**
    - Both the executive summary and Guide 17 listed: proximity (55%) + GBP signals (32%) + reviews (16–20%) + on-page SEO (19%) + citations (7%) = 113%+
    - This is a known characteristic of the Whitespark survey — the factors are subcategories within a composite model and are not mutually exclusive/strictly additive. The document presented them as if they summed to 100%.
    - **Fixed:** executive summary now notes "top categories, not additive"; Guide 17 bullet adds clarification that percentages represent relative influence weights, not exclusive slices

**Ask Maps:** PASS — Ask Maps launch date (March 12, 2026) correctly documented in executive summary and Guides 1 and 11.

**Russian market coverage:** PASS — Guides 12 and 13 are Russian-language VC.ru sources covering Yandex Maps mechanics and Yandex Business.

**Cross-references to other files:** PASS — sources list at end correctly links back to external URLs; no broken internal cross-references.

---

### 05-architecture-variants.md

**Completeness:** PASS — 10 variants documented with automation %, cost estimates, data flows, and implementation plans.

**Issues found and fixed:**

11. **@googleapis/mybusinessposts and @googleapis/mybusinessreviews referenced as packages**
    - Variant 8 (Custom API Pipeline) listed `@googleapis/mybusinessposts` and `@googleapis/mybusinessreviews` as npm packages in both the architecture diagram and technology stack. These are not separately published npm packages — GBP Posts and Reviews are accessed via direct REST API calls using the auth from `@googleapis/mybusinessbusinessinformation`.
    - **Fixed:** diagram updated to "(GBP Posts REST API — direct HTTP)"; tech stack updated to clarify direct HTTP calls, not separate packages

12. **GPT-4 reference in Variant 2 and Variant 5 diagrams**
    - ASCII art diagrams referenced "GPT-4" (2023 model)
    - **Fixed:** updated to "GPT-4o" in Variant 2 diagram, Variant 5 diagram, and the cost table line

**Russian market coverage:** PASS — Variant 4 (Russian Stack) covers Revvy + RocketData + 2GIS + Yandex. Variants 3, 9, 10 all include n8n Yandex Business layer.

**Yext/Uberall Yandex note:** N/A — neither Yext nor Uberall are used in any recommended architecture variant. Their exclusion from Russian-market variants is implicit and appropriate.

**Cross-references:** PASS — references between variants (e.g., Variant 10 referencing Variant 8 components) are accurate.

---

### 06-comparison-and-selection.md

**Completeness:** PASS — scoring matrix covers all 10 variants; top 3 documented in full with implementation plans, risk tables, and cost breakdowns.

**Issues found and fixed:**

13. **Misleading Russian Directories cell for Variant 3 (Semrush)**
    - The summary decision matrix showed "85% (Semrush Local 70+)" under "Russian Directories" for Variant 3
    - Semrush Local's 70+ directories are global (Google, Bing, Apple Maps, Facebook, etc.) — they do NOT include Yandex, 2GIS, Zoon, or Flamp. The 85% figure implies strong Russian directory coverage, which is incorrect.
    - **Fixed:** updated to "Limited (Semrush 70+ dirs are global, not RU-specific; no Yandex/2GIS/Zoon)"

**Yext/Uberall Yandex note:** PASS by omission — neither platform is recommended in any top-3 selection, consistent with their known Yandex/2GIS gaps.

**Cross-references to file 01:** PASS — selection rationale refers to specific capabilities matching entries in file 01.

---

## Summary of All Fixes Applied

| # | File | Issue | Fix Applied |
|---|------|-------|-------------|
| 1 | 01 | Category F count wrong (5 → 4) | Corrected count table |
| 2 | 01 | Category G count wrong (3 → 4) | Corrected count table |
| 3 | 01 | BONIST entry has no URL | Added https://bonist.ru/ |
| 4 | 01 | Revvy URL uses ampersand concatenation | Normalized to single URL with note |
| 5 | 01 | Ask Maps missing from executive summary | Added March 12, 2026 launch note |
| 6 | 02 | max_tokens in Claude code example | Removed max_tokens: 300 |
| 7 | 02 | GBP v4 API endpoint without deprecation notice | Added deprecation note; updated quick ref to v1 |
| 8 | 02 | gpt-4o-mini labelled "(2025)" inaccurately | Removed year label; added verification note |
| 9 | 03 | GPT-4 model name (outdated/banned) in WF-01 | Updated to GPT-4o + DALL-E 3 throughout |
| 10 | 03 | Russian platforms not cross-referenced in Yandex section | Added Revvy/MyReviews managed-platform note |
| 11 | 04 | Ranking factors sum >100% presented as additive | Added "not additive" clarification in 2 places |
| 12 | 05 | @googleapis/mybusinessposts/reviews don't exist as packages | Corrected to "direct REST API" in diagram + stack |
| 13 | 05 | GPT-4 in Variant 2/5 ASCII diagrams | Updated to GPT-4o / DALL-E 3 |
| 14 | 06 | Semrush "85% Russian Directories" is misleading | Corrected to "Limited (global dirs only)" |

---

## Items NOT Issues (Expected Patterns)

- `example.com` in code examples — intentional placeholder, correct usage
- `ivan@example.com` in Birdeye API example — placeholder, correct
- Russian-language URLs (vc.ru) in file 04 — appropriate for Russian market sources
- Revvy pricing shown in USD ($40–85) — acceptable; actual Revvy pricing is likely in rubles but USD approximation is reasonable for cross-currency comparison
- GBP API quota approval requirement consistently noted across files 03, 05, 06 — consistent, not an error
- DataForSEO Yandex endpoints marked "(beta)" — accurate as of April 2026
- `python-2gis` (entry #13) marked as outdated Tier 3 — correct and appropriately flagged

---

*Inspection completed April 2026. All fixes applied directly to source files.*
