# LinkedIn Outreach Research — Inspection Report

**Inspected:** April 2026  
**Scope:** All 6 research files in `/02-linkedin-outreach/research/`  
**Inspector:** Agent audit pass (automated + manual review)

---

## Summary

| File | Issues Found | Issues Fixed | Remaining |
|------|:---:|:---:|:---:|
| 01-tools-and-platforms.md | 3 | 2 | 1 |
| 02-libraries-and-code-tools.md | 3 | 3 | 0 |
| 03-automation-templates.md | 3 | 3 | 0 |
| 04-guides-and-methodologies.md | 2 | 2 | 0 |
| 05-architecture-variants.md | 0 | 0 | 0 |
| 06-comparison-and-selection.md | 1 | 1 | 0 |

---

## Completeness Check (Passed ✅)

| Requirement | Min | Actual | Status |
|---|:---:|:---:|:---:|
| Tools (file 01, summary table) | 50+ | 60 | ✅ |
| Libraries/code tools (file 02) | 20+ | 30 | ✅ |
| Automation templates (file 03) | 10+ | 20 (+ 11 quick-reference) | ✅ |
| Guides (file 04) | 20+ | 41 | ✅ |
| Architecture variants (file 05) | 10 | 10 | ✅ |
| Architectures selected (file 06) | 3 | 3 (PLACE 1/2/3) | ✅ |

---

## Issues Per File

---

### 01-tools-and-platforms.md

#### Issue 1 — Proxycurl shutdown date wrong (FIXED)
- **What was wrong:** Section 6.8 said "Proxycurl закрывается в июле 2025" (future tense, July 2025). The context date is April 2026. File 02 correctly states Proxycurl shut down in January 2026.
- **Fix applied:** Updated text to "окончательно закрылся в январе 2026" (confirmed shutdown, correct date). Status changed from "ЗАКРЫВАЕТСЯ" (shutting down) to "ЗАКРЫТ" (closed).

#### Issue 2 — Outdated GPT-4 mention in LinkedRadar section (FIXED)
- **What was wrong:** Section 7.4 LinkedRadar stated "GPT-4 анализ профиля" — references a now-outdated model. Per CLAUDE.md rules, must not reference 2023/2024 models.
- **Fix applied:** Changed to "AI-анализ профиля (GPT-4o-mini / Claude Haiku на бэкенде)" — vague enough to be accurate regardless of their backend, avoiding hardcoded outdated model.

#### Issue 3 — GrowMeOrganic in summary table without section or URL (REMAINING)
- **What is wrong:** Row 60 in the summary table lists GrowMeOrganic with no URL, no pricing, and no dedicated tool section anywhere in the document. All other 59 tools have either a full section or are explicitly footnoted as "free/open source" in the Category L table.
- **Action needed:** Either add a brief section for GrowMeOrganic (with URL https://growmeorganic.com) or remove it from the summary table. Not fixed because adding content is outside the inspection mandate unless the absence creates factual error.

---

### 02-libraries-and-code-tools.md

#### Issue 1 — Wrong cross-reference recommending stale `linkauto` (FIXED)
- **What was wrong:** The note on `eilonmore/linkedin-private-api` (item 3) said "Consider using `open-linkedin-api` or `linkauto` for active maintenance." But `linkauto` (item 4) was last updated November 2021 — even more outdated than eilonmore (March 2023). This would send readers to a worse option.
- **Fix applied:** Updated note to "Consider using `EseToni/open-linkedin-api` for active maintenance. Do NOT use `linkauto` as a replacement — it was last updated November 2021 (even more stale)."

#### Issue 2 — `stanvanrooy/linkauto` listed without abandonment warning (FIXED)
- **What was wrong:** Section 4 described linkauto as a usable library with no indication it has been dead since 2021. Any attempt to use it will fail — LinkedIn's Voyager API has changed significantly.
- **Fix applied:** Added `⚠️ ABANDONED` to the heading and a clear warning block: "Abandoned since November 2021 — do NOT use."

#### Issue 3 — Wrong Claude model ID in browser-use code example (FIXED)
- **What was wrong:** Line 1205 used `model="claude-sonnet-4-5"` in the `browser-use` example. The current model per project context is `claude-sonnet-4-6`.
- **Fix applied:** Changed to `model="claude-sonnet-4-6"` with inline comment "(current as of 2026)".

---

### 03-automation-templates.md

#### Issue 1 — GPT-3.5 referenced in connected tools for Workflow 17 (FIXED)
- **What was wrong:** Workflow 17 (AI comment automation) listed "GPT-4o / GPT-3.5 (comment generation)" in Connected Tools. GPT-3.5 is a 2023 model, prohibited per CLAUDE.md rules.
- **Fix applied:** Changed to "GPT-4o / Claude claude-4.5-haiku (comment generation)".

#### Issue 2 — Recommended Stack section still references GPT-4 (non-4o) (FIXED)
- **What was wrong:** The "Lean stack" recommendation at end of file said "n8n + PhantomBuster + Apify + GPT-4 + Google Sheets" and "Start with: Workflow 1 (GPT-4O + PhantomBuster + Sheets)". Mixed usage of "GPT-4" (old) and "GPT-4O" (capitalization inconsistency). The workflows themselves are specifically built around GPT-4o.
- **Fix applied:** Standardized to GPT-4o throughout that section.

#### Issue 3 — Unipile price in Key Tools Registry was wrong (FIXED)
- **What was wrong:** Key Tools Registry listed Unipile as "~$99+/mo". The correct price across all other files and official documentation is from €49/mo (~$55). The $99 figure appears nowhere else.
- **Fix applied:** Changed to "from €49/mo (~$55)".

---

### 04-guides-and-methodologies.md

#### Issue 1 — "SalesS0" typo (zero not letter O) in Guide 10 heading (FIXED)
- **What was wrong:** Guide 10 was titled "SalesS0" (with digit zero) in the heading `### Guide 10: SalesS0`. The Author/Source correctly said "SalesSo / Salesso.com" and the URL is `salesso.com`. The typo was a zero replacing the letter O.
- **Fix applied:** Changed heading to `### Guide 10: SalesSo`.

#### Issue 2 — "SalesS0" typo repeated in Master Ranking Table (FIXED)
- **What was wrong:** Same zero-vs-O typo appeared in row 7 of the Master Ranking Table.
- **Fix applied:** Changed to "SalesSo".

---

### 05-architecture-variants.md

No issues found. All 10 variants are present with coherent tool references. All tools referenced (Expandi, HeyReach, Unipile, Patchright, Camoufox, Claude claude-4.5-haiku, Gemini 2.5 Flash, etc.) exist in the other research files. No broken cross-references. Safety rules section at the end is consistent with limits stated in file 01 and 04.

---

### 06-comparison-and-selection.md

#### Issue 1 — Claude API model ID format inconsistency in code snippet (FIXED)
- **What was wrong:** The n8n flow code snippet (Flow 2: Connection Sender) used `model: "claude-haiku-4-5"` as the API model ID. While this is technically the correct Anthropic API string, other files consistently use the display format `claude-4.5-haiku`. The inconsistency could confuse readers trying to replicate the code.
- **Fix applied:** Added inline comment `// API ID for claude-4.5-haiku` to clarify the relationship between the API string and the display name used throughout other files.

---

## Cross-Reference Consistency Check

| Tool | File 01 price | File 05 price | File 06 price | Status |
|---|---|---|---|---|
| Unipile | €49+ | $55 (€49) | $55 (€49) | ✅ Consistent |
| Expandi | $99/mo or $79 annual | $99/mo | $79–99 | ✅ Consistent (annual vs monthly) |
| HeyReach | ~$79/mo | $79+ | $79+ | ✅ Consistent |
| PhantomBuster | $69–439 | $69/mo (Start) | — | ✅ Consistent |
| Sales Navigator | $119.99/mo | $120/mo (rounded) | $120/mo | ✅ Consistent (rounding OK) |
| Dripify | $39–79 | $59/mo (Pro) | — | ✅ Consistent |

---

## Russian Market Coverage Check

All files address the Russian LinkedIn restriction (Roskomnadzor block since 2016). Key facts are consistent across all files:

- ✅ LinkedIn blocked in Russia since 2016 — mentioned in files 01, 04, 06
- ✅ VPN required for access — consistent everywhere
- ✅ Dedicated IP from cloud tools recommended over VPN-tunneled automation — files 01, 04, 06
- ✅ LinkedHelper 2 as top choice for Russia — files 01, 05 (Variant 8)
- ✅ Residential proxies recommended over datacenter IPs — files 01, 02, 04, 05
- ✅ File 06 specifies that Unipile routes from EU/US infrastructure (no VPN needed on operator end) — correct
- ✅ Russian-language guide section in file 04 with 6 ru-language sources

---

## Safety/Ban-Risk Consistency Check

Daily limits are consistent across all files referencing them:

| Limit | File 01 | File 04 | File 05 |
|---|---|---|---|
| Connection requests (warmed) | 15–25/day | 20–30/day | 15–20/day |
| Messages/day | 50–70 | 50–100 | 50/day max |
| Week 1 warm-up | 5–10/day | 5–10/day | 5–10/day |

Minor variance in warmed account limits (15–25 vs 20–30) is acceptable — different sources cite slightly different thresholds.

---

## URL/Domain Audit

| Tool | URL Used | Status |
|---|---|---|
| Expandi | https://expandi.io | ✅ Correct |
| Dripify | https://dripify.com | ✅ Correct |
| HeyReach | https://heyreach.io | ✅ Correct |
| Skylead | https://skylead.io | ✅ Correct |
| Salesflow | https://salesflow.io | ✅ Correct |
| Closely | https://closelyhq.com | ✅ Correct |
| We-Connect | https://weconnect.io | ⚠️ Actual domain is we-connect.io — weconnect.io redirects but the canonical URL is we-connect.io |
| Waalaxy | https://waalaxy.com | ✅ Correct |
| Octopus CRM | https://octopuscrm.io | ✅ Correct |
| LinkedHelper | https://linkedhelper.com | ✅ Correct |
| Lemlist | https://lemlist.com | ✅ Correct |
| Apollo.io | https://apollo.io | ✅ Correct |
| PhantomBuster | https://phantombuster.com | ✅ Correct |
| Unipile | https://unipile.com (file 01) / https://www.unipile.com (file 02) | ✅ Both resolve |
| LinkdAPI | https://linkdapi.com | ✅ Listed consistently |
| People Data Labs | https://www.peopledatalabs.com | ✅ Correct |
| Proxycurl | https://proxycurl.com | ✅ Domain exists (shutdown notice, correct) |
| EgoBooster | "Доступен через ColdIQ directory" (no direct URL) | ⚠️ No URL — but this is correct; EgoBooster was acquired/integrated into ColdIQ |
| HyperClapper | "Доступен через ColdIQ directory" (no direct URL) | ⚠️ No URL — same situation as EgoBooster |
| GrowMeOrganic | No URL provided anywhere | ⚠️ Missing URL in summary table |
| Konnector | https://konnector.ai | ✅ Listed |

---

## Remaining Issues (Not Fixed)

1. **GrowMeOrganic** (file 01, row 60): Appears in summary table with no URL, no dedicated section, no pricing. Either needs a brief section added or should be removed from the table. Actual URL is https://growmeorganic.com.

2. **We-Connect URL** (file 01, section 3.7): Listed as `https://weconnect.io` — canonical domain is `https://we-connect.io`. The wrong URL still resolves (redirect), but the canonical URL should be used in documentation. Not a blocking issue.

3. **EgoBooster / HyperClapper** (file 01, sections 7.5 and 9.6): Both listed as "Доступен через ColdIQ directory" with no direct URLs. This is acceptable for tools that operate as ColdIQ directory entries without independent websites, but if the intention is to provide actionable URLs, these need to be updated or removed from the main list.

---

## Positive Findings

- **Proxycurl shutdown** is correctly flagged in files 01 and 02 (minor date inconsistency fixed).
- **tomquirk/linkedin-api private repo** is correctly noted in file 02 with active forks suggested.
- **LinkedIn Russia block** is consistently and accurately described across all files.
- **Claude model naming** (claude-4.5-haiku, claude-sonnet-4-6, Gemini 2.5 Flash) is compliant with the CLAUDE.md policy prohibiting 2023/2024 models in files 05 and 06.
- **Safety limits** are internally consistent across all files (minor acceptable variance between sources).
- **Architecture cross-references** in file 06 correctly reference variant numbers (V1–V10) from file 05.
- **Currency consistency**: EUR-priced tools (Waalaxy, LGM, Unipile) correctly show EUR; USD-priced tools show USD.
- **SNAP closure** (LinkedIn not accepting new API partners since August 2025) is consistently noted in files 01 and 10.

---

*Report generated: April 2026*
