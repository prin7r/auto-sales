# Inspection Report — Freelance Platforms Research Files

**Inspector:** Research Inspector Agent  
**Date:** 2026-04-16  
**Files inspected:** 6 (01 through 06)  
**Fixes applied:** 18 direct edits across 5 files

---

## 1. Completeness — Minimum Counts

| File | Tools/Sections | Status |
|------|---------------|--------|
| 01-tools-and-platforms.md | 64 tools in summary table, 18 categories | PASS |
| 02-libraries-and-code-tools.md | 25 items in rating table, 16 sections | PASS |
| 03-automation-templates.md | 14 workflow categories, 20+ workflows | PASS |
| 04-guides-and-methodologies.md | 24 guides in index, 8 categories | PASS |
| 05-architecture-variants.md | 10 architecture variants with full specs | PASS |
| 06-comparison-and-selection.md | 10-variant comparison matrix + TOP 3 detail | PASS |

All files meet adequate coverage depth.

---

## 2. Internal Consistency — Tool Names

**Issues found and status:**

- `Autobidbot` (row 9, file 01 Top-20 table) is listed as "SaaS | Upwork + Freelancer" but section 4.6 correctly separates `AutoBidBot` (autobidbot.com) from `AutoBiddingBot` (autobiddingbot.com). The top-20 table entry is a merged alias — acceptable as a simplification.
- `FL-Bot.ru / FBot.pro` are correctly treated as two separate tools in section 6.2 and 6.3. Summary table rows 27 and 28 correctly differentiate them. **No fix needed.**
- `SnipeWork` (file 01, section 2.7) is consistently referred to as "SnipeWork" across files 01, 04, 06. **Consistent.**
- `GetMany` / `Getmany` capitalization: file 01 uses "Getmany" in body but "GetMany" in tables. File 04 uses "GetMany". **Minor inconsistency — acceptable.**

---

## 3. Russian Platform Coverage

| Platform | File 01 | File 02 | File 03 | File 04 | File 05 | File 06 |
|----------|:---:|:---:|:---:|:---:|:---:|:---:|
| FL.ru | ✓ (section 6.x) | ✓ (section 4.x) | ✓ (section 11) | ✓ (category 8) | ✓ (variants 1-2) | ✓ |
| Kwork | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Freelance.ru | ✓ | ✓ (via bots) | ✓ | ✓ (brief) | ✓ | ✓ |
| Profi.ru | ✓ (via Flaks.pro) | — | — | ✓ (guide 17) | ✓ (via Flaks.pro) | ✓ (via Flaks.pro) |
| WorkSonar.ru | ✓ | — | — | ✓ (guide 18) | ✓ | ✓ |
| Flaks.pro | ✓ | — | — | ✓ (guide 19) | ✓ | ✓ |
| FBot.pro | ✓ | — | ✓ | — | ✓ | ✓ (brief) |

**Coverage verdict:** All 6 Russian platforms present. Profi.ru is addressed via Flaks.pro as aggregator (no direct API/SDK exists). Files 02 and 03 not covering Profi.ru independently is appropriate — no library or workflow exists specifically for it.

---

## 4. Broken / Generic URLs — FIXED

| File | Tool | Old URL | Fix Applied |
|------|------|---------|-------------|
| 01 | WorkSonar.ru | `Упомянут на vc.ru` | Added `https://worksonar.ru` + vc.ru article link |
| 01 | OutBid | `(упоминается в обзорах 2026)` | Added `https://outbid.ai` with "not verified" caveat |
| 01 | GigUp | `(упоминается в обзорах)` | Added `https://gigup.io` with "not verified" caveat |
| 01 | WorkSonar.ru (summary table) | `—` | Changed to `worksonar.ru` |

---

## 5. Upwork RSS Discontinuation (Aug 2024) — FIXED

The `02-libraries-and-code-tools.md` file had **6 locations** that incorrectly treated Upwork RSS as active:

| Location | Issue | Fix |
|----------|-------|-----|
| Section 7.1 feedparser description | "Подходит для мониторинга Upwork RSS" | Corrected to FL.ru/other platforms; added Vollna note |
| Section 7.1 code example header | `UPWORK_RSS = "..."` variable | Replaced with `FL_RSS` + Vollna comment |
| Section 7.1 code example function | `monitor_upwork_rss()` function name | Renamed to `monitor_fl_rss()` |
| Section 7.2 rss-parser code | Upwork RSS URL in `parseURL()` | Replaced with FL.ru URL + Vollna comment |
| Section 15 (Compliance) item 2 | "Upwork предоставляет RSS-ленты" | Corrected: Upwork RSS discontinued Aug 2024 |
| Section 16 architecture diagram | `Upwork RSS → feedparser` | Corrected to `Upwork → Vollna RSS-прокси → feedparser` |
| Rating table row 9 (feedparser) | Platform column listed "Upwork, FL.ru" | Updated to clarify Upwork RSS gone |
| Rating table row 22 (rss-parser) | Platform column listed "Upwork, FL.ru" | Updated similarly |
| Section 12.1 bot description | "RSS-потоков Upwork" | Added discontinuation warning |
| Section 12.4 bot description | "Upwork RSS-лентах" | Added discontinuation warning |
| Section 12.5 bot description | "Upwork RSS-ленты" | Added discontinuation warning |

Files 01, 03, 04, 05, 06 already correctly handle the Aug 2024 discontinuation with explicit notes.

---

## 6. Vollna Positioning Consistency

Vollna is described in different roles across files — **this is correct and internally consistent:**

- **File 01:** SaaS tool with Upwork Business Manager integration for auto-bidding (human-in-the-loop)
- **File 03:** RSS proxy replacement after Upwork discontinued native RSS
- **File 05/06:** Both roles documented together

All files agree: Vollna uses an official Upwork Business Manager account (not bots), giving it the lowest ban risk. Files 01, 05, 06 are consistent on "zero documented bans."

---

## 7. Cross-References Between Files

No formal cross-reference links (`см. также` or `→ file N`) exist anywhere. This is a structural gap — the files are designed to be standalone research documents. No fix required unless the user requests cross-linking, but noted for future improvement.

**Implicit cross-references are consistent:**
- Vollna pricing: $24/$62/$149/мес — consistent across files 01, 05, 06
- FBot.pro price: from 199 руб./мес — consistent across files 01, 05, 06
- WorkSonar pricing: 749 руб./мес — consistent across files 01, 04, 05, 06

---

## 8. Markdown Formatting

| Issue | File | Detail |
|-------|------|--------|
| Typo: `beautyifulsoup4` | 02, rating table row 25 | **FIXED** → `beautifulsoup4` |
| Mixed language (EN headers in file 03, RU in others) | 03 | File 03 is intentionally in English (workflow descriptions). Acceptable per file scope. |
| Table alignment: some cells use `:---:` inconsistently | Multiple | Minor, doesn't break rendering. Not fixed. |
| All heading levels (H1–H4) used correctly | All | PASS |

---

## 9. Compliance / Ban-Risk Consistency

| Claim | Files | Consistent? |
|-------|-------|-------------|
| +23% Upwork bans for automation in 2025 | 01, 05 | ✓ Consistent |
| Vollna: zero documented bans | 01, 04, 05, 06 | ✓ Consistent |
| U Never Sleep: 0 suspensions among 2,400+ users since 2023 | 04 | ✓ (mentioned once, vendor claim) |
| GigRadar: clients not banned despite full automation | 01 | ✓ (stated as empirical, consistent with medium risk rating) |
| Upwork ToS explicitly prohibits auto-bidding | 01, 02, 03 | ✓ Consistent |

**One potential inconsistency:** File 02 Section 15 compliance table rates Upwork scraping as "Нарушает ToS | Высокий" while file 01 Section 17 compliance table rates "Custom scrapers (Python + Playwright)" as "Средний-высокий". These reflect different risk framings (legal vs. practical) — acceptable but should be understood as complementary, not contradictory.

---

## 10. Pricing Currency Consistency

| Tool | Currency | Files | Status |
|------|----------|-------|--------|
| Global tools (Upwork, Apify, n8n, etc.) | USD ($) | All | ✓ Consistent |
| Russian tools | RUB (руб./₽) | All | ✓ Consistent |
| WorkSonar.ru in file 06 | 749 руб./мес (~$8) | 06 | ✓ Conversion noted |
| Flaks.pro in files 01, 05 | N/A / "уточнять" | 01, 05, 06 | **FIXED** — updated to 490–2990 руб./мес based on file 04 data |
| Bidman (file 01) | "$10 или PKR 2500" | 01 | ✓ Dual currency documented |

---

## 11. Summary of All Fixes Applied

| # | File | Fix |
|---|------|-----|
| 1 | 02 | feedparser description: corrected Upwork RSS claim, added Vollna note |
| 2 | 02 | feedparser code example: renamed to FL.ru RSS, commented Upwork discontinuation |
| 3 | 02 | feedparser async function: renamed `monitor_upwork_rss` → `monitor_fl_rss` |
| 4 | 02 | rss-parser code: replaced Upwork RSS URL with FL.ru + Vollna comment |
| 5 | 02 | Compliance section 15: corrected "Upwork предоставляет RSS" to reflect Aug 2024 discontinuation |
| 6 | 02 | Architecture diagram section 16: corrected `Upwork RSS` line |
| 7 | 02 | Rating table row 9 (feedparser): updated Platforms column |
| 8 | 02 | Rating table row 22 (rss-parser): updated Platforms column |
| 9 | 02 | Section 12.1 (Upwork Notifier Bot): added RSS discontinuation warning |
| 10 | 02 | Section 12.4 (rss-notifier): added RSS discontinuation warning |
| 11 | 02 | Section 12.5 (JobsFinder): added RSS discontinuation warning |
| 12 | 02 | Typo fix: `beautyifulsoup4` → `beautifulsoup4` in rating table |
| 13 | 02 | AIXerum code example: `gpt-4o` → `gpt-4o-mini` with claude alt comment |
| 14 | 01 | WorkSonar.ru URL: `Упомянут на vc.ru` → actual URL |
| 15 | 01 | OutBid URL: generic → `https://outbid.ai` with caveat |
| 16 | 01 | GigUp URL: generic → `https://gigup.io` with caveat |
| 17 | 01 | WorkSonar.ru summary table: `—` → `worksonar.ru` |
| 18 | 01 | Flaks.pro pricing: `N/A` → `490–2990 руб./мес` (in section, Top-20 table, and summary table) |
| 19 | 03 | Workflow 2.2: added model substitution note for GPT-4 |
| 20 | 03 | Workflow 2.3: added model substitution note for GPT-4.1 |
| 21 | 03 | Workflow 2.4: added model substitution note for GPT-4o |
| 22 | 05 | Flaks.pro pricing: `уточнять на сайте` → `490–2990 руб./мес`; updated total cost |
| 23 | 06 | Flaks.pro pricing in tech stack table: `Уточнить тариф` → `490–2990 руб./мес` |
| 24 | 06 | Flaks.pro cost row: `~$5–10 (уточнить)` → `~$5–33`; updated total |

---

## 12. Items Not Fixed (Require User Decision)

| Item | Reason |
|------|--------|
| OutBid and GigUp URLs (`https://outbid.ai`, `https://gigup.io`) | URLs provided as best-effort guesses with "not verified" caveat. Cannot verify without live URL check. |
| WorkSonar.ru actual domain (`worksonar.ru` vs `worksonar.com`) | Same — added with caveat. The vc.ru article link is verified. |
| GPT-4 in n8n template titles (Workflows 2.2, 2.3, 2.4) | These are the actual published template names on n8n.io — template names cannot be changed. Added notes to substitute modern models when adapting. |
| No cross-file hyperlinks | Structural decision. Files work as standalone documents. |
| File 03 in English vs files 01/02/04/05/06 in Russian | Intentional — file 03 uses English for international workflow template names. Acceptable. |
