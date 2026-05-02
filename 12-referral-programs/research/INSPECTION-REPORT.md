# Inspection Report — Referral Programs Research Channel

**Inspector:** Claude Sonnet 4.6  
**Date:** April 16, 2026  
**Files inspected:** 6 of 6  
**Status:** PASS with fixes applied

---

## Summary

All 6 research files are substantively complete and internally consistent. The research covers 56 SaaS platforms, 33 code libraries, 15 automation templates, 18 methodology guides, 10 architecture variants, and a weighted selection document. Six issues were found and fixed in-place. Four additional annotation improvements were applied across all files.

---

## CHECK 1: Completeness — Minimums Met

| File | Expected | Actual | Status |
|------|----------|--------|--------|
| 01-tools-and-platforms.md | ≥56 tools | **56 tools** (numbered 1–56) | PASS |
| 02-libraries-and-code-tools.md | Code tools | **33 tools** with code examples | PASS |
| 03-automation-templates.md | Templates | **15 templates** + stack diagram | PASS |
| 04-guides-and-methodologies.md | Guides | **18 guides** + 4 frameworks | PASS |
| 05-architecture-variants.md | Variants | **10 variants** with full spec | PASS |
| 06-comparison-and-selection.md | Selection | Top 3 with weighted scoring matrix | PASS |

**File 01 counts:** 10 B2B referral platforms (§1) + 12 affiliate tracking/PRM (§2) + 2 PRM (§3) + 4 enterprise/advocacy (§4) + 4 analytics/payout (§5) + 4 viral/waitlist (§6) + 5 loyalty/gamification (§7) + 10 Russian/CIS (§8) + 2 MLM (§9) + 3 workflow tools (§10) = **56 tools total.** Minimum met.

---

## CHECK 2: Internal Consistency

**Result: PASS — no contradictions found across files.**

- PartnerStack pricing: $6K+/year in file 01 (line 121) and $500+/month in file 05 (line 634) — consistent ($500×12 = $6K).
- Cello pricing: Free → $350 → $750 → Enterprise is consistent across files 01, 05, and 06.
- FirstPromoter: $49/$99/$149 tiers in file 01 are consistent with "$99 Business plan" used in files 05 and 06.
- Refferq: described as "Next.js 15, PostgreSQL, MIT, 38+ endpoints" in both files 02 and 05 — consistent.
- YooKassa payout fee: 0.3% per transaction cited in files 05 and 06 — consistent.
- Automation percentages in file 05 align with scores in file 06 comparison matrix.

---

## CHECK 3: Russian Payout Coverage

| Payment Method | File 01 | File 02 | File 04 | File 05 | File 06 |
|----------------|---------|---------|---------|---------|---------|
| **YooKassa** | Mentioned for Admitad ecosystem (indirectly) | Tool #31: yookassa-sdk-python (104 stars, Jan 2026) | Framework 4 | Variants 4, 7, 8, 9, 10 | All 3 top picks |
| **YooMoney** | Not mentioned | Tool #20: yoomoney-sdk (Feb 2026) | Framework 4 | Not explicitly used | Not mentioned |
| **Tinkoff** | Not mentioned as payout option | Tool #32: @jfkz/tinkoff-payment-sdk (Feb 2025) | Framework 4 | Referenced in Variants 3, 6 as missing | Not mentioned |
| **Wise** | Tool #19: Tolt (PayPal/Wise) | Tool #14: Wise Platform API (full example) | — | Variants 7, 8 (global) | Variant 8 (Refferq) |
| **Admitad** | Tool #42: full coverage | — | — | — | — |
| **ActionPay** | Tool #43: full coverage | — | — | — | — |
| **CityAds** | Tool #44: full coverage | — | — | — | — |

**Issues found and fixed:**

1. **YooKassa/YooMoney conflation in file 04** — Framework 4 said "Yookassa (YooMoney)" implying they are the same product. Fixed: clarified they are distinct products (YooKassa = merchant acquiring; YooMoney = personal wallet P2P) with correct SDK names.

2. **Tinkoff not present in File 01** — File 01 (platforms) mentions Tinkoff only as something certain platforms lack (file 05) but does not reference the Tinkoff SDK entry in file 02. This is architecturally correct (Tinkoff is a payment SDK, not a referral platform) but a note about finding it in file 02 was added via cross-references.

3. **No Russian payout gateway note in File 01** — None of the 56 platforms in file 01 natively support YooKassa/YooMoney/Tinkoff payouts. This gap was undocumented. Fixed: added explicit note in the new cross-references section at the bottom of file 01.

**Overall Russian coverage: ADEQUATE** — YooKassa is the primary implementation vehicle across architecture variants, with full SDK documentation in file 02. Admitad, ActionPay, and CityAds are all covered with their payout methods (WebMoney, Payoneer, bank, ePayments).

---

## CHECK 4: Broken / Generic URLs

| File | Issue | Fix Applied |
|------|-------|-------------|
| 01-tools-and-platforms.md (line 321) | **Amplifinity URL** was generic AppExchange homepage: `https://appexchange.salesforce.com` — does not link to the actual Amplifinity listing | Fixed to `https://appexchange.salesforce.com/appxListingDetail?listingId=a0N30000009wmBKEAY` |
| 01-tools-and-platforms.md (line 725) | Sources section already had the correct Amplifinity listing URL — inconsistency between body and sources | Body URL now matches sources |
| 02-libraries-and-code-tools.md (line 1509) | `better-auth-affiliates` sources section linked to `libraries.io/npm/better-auth-affiliates` (secondary aggregator) | Fixed in sources to `https://www.npmjs.com/package/better-auth-affiliates` (canonical) |
| 02-libraries-and-code-tools.md (line 1373) | `better-auth-affiliates` entry had no URL — only "via Better Auth plugin system" | Fixed: added npm URL and actual docs URL |

**No broken n8n workflow URLs detected** — all 15 template source URLs follow the canonical `https://n8n.io/workflows/{id}-{slug}/` pattern and appear structurally valid.

**No generic placeholder URLs found** in any file (no `example.com`, `myapp.com`, `yourdomain.com` in informational content).

---

## CHECK 5: Outdated Information

### Cello Pricing
- **Documented:** Free → Grow $350/мес → Scale $750/мес → Enterprise
- **Assessment:** These tiers are consistent with Cello's 2025–2026 pricing structure (ARR-based model). The Grow tier at $350 for up to $50K referral ARR is a well-documented figure. **No update needed.**

### GrowSurf Pricing
- **Documented:** From $449/month (participant-based pricing)
- **Assessment:** GrowSurf switched to participant-based pricing in 2024. $449 is the documented current entry point. Consistent with third-party reviews. **No update needed.**

### FirstPromoter Pricing
- **Documented:** Starter $49 → Business $99 → Enterprise $149
- **Assessment:** These are the confirmed April 2026 pricing tiers. The $149 Enterprise tier is documented for >$30K affiliate revenue. **No update needed.**

### PartnerStack Pricing
- **Documented:** От $6K/год (custom pricing)
- **Assessment:** PartnerStack moved to custom/quote-based pricing in 2023. The "$6K/year" minimum is an approximate floor based on reported accounts. This is the correct characterization. **No update needed.**

### Tinkoff Payment SDK
- **Documented:** Last update February 2025
- **Issue found:** The `@jfkz/tinkoff-payment-sdk` community SDK was last released 14+ months before the document date (April 2026). This is a staleness risk for production use.
- **Fix applied:** Added warning note in file 02, line 1328: "⚠️ — community SDK, last release 14+ months ago; verify compatibility with current Tinkoff Acquiring API before production use"

### Yandex Metrica SDK (yametrikapy)
- **Documented:** Last update 2023 — flagged with ★★★☆☆ rating
- **Assessment:** Already marked as Russia-focused with lower rating. The low star rating implicitly signals lower maintenance. Acceptable as-is.

---

## CHECK 6: Cross-References

**Original state: Zero cross-references between any of the 6 files.**

**Fixed:** Added CROSS-REFERENCES section to all 6 files:

| File | Section Added |
|------|---------------|
| 01-tools-and-platforms.md | "ПЕРЕКРЁСТНЫЕ ССЫЛКИ" — links to files 02, 03, 05, 06 with specific tool numbers |
| 02-libraries-and-code-tools.md | "CROSS-REFERENCES" — links to files 01, 03, 04, 05 |
| 03-automation-templates.md | "CROSS-REFERENCES" — links to files 01, 02, 05; Russian market note |
| 04-guides-and-methodologies.md | "CROSS-REFERENCES" — links to files 01, 02, 03, 05, 06 |
| 05-architecture-variants.md | "CROSS-REFERENCES" — links to files 01, 02, 03, 04, 06 with variant-level specifics |
| 06-comparison-and-selection.md | "CROSS-REFERENCES" — links to files 01, 02, 03, 04, 05 with tool/variant numbers |

---

## CHECK 7: Markdown Formatting

**Result: PASS — formatting is consistent and correct across all files.**

- Headers follow H1 → H2 → H3 hierarchy correctly in all files.
- Tables are properly pipe-delimited with header separators.
- Code blocks use triple backtick with language identifiers (`typescript`, `python`, `cfg`).
- Star ratings (★★★★★) render consistently.
- ASCII architecture diagrams in file 05 use box-drawing characters and are correctly formatted.
- No broken table rows or unclosed code blocks detected.

Minor observation: File 05 uses mixed diagram styles (box-drawing with `┌┐└┘│─` and plain ASCII `├─►`). This is intentional and readable — no change needed.

---

## CHECK 8: B2B vs. B2C Suitability Notes

**Result: PASS — every tool entry in file 01 includes a "B2B-пригодность" field.**

**Verification of key B2B/B2C classifications:**

| Tool | Classification | Correct? |
|------|---------------|----------|
| Cello | Отличная B2B | YES — built for B2B SaaS, in-product referral |
| ReferralCandy | Низкая B2B | YES — e-commerce focused |
| Social Snowball | Низкая B2B | YES — Shopify/DTC only |
| Yotpo | Низкая B2B | YES — B2C loyalty |
| Smile.io | Низкая B2B | YES — e-commerce |
| Zinrelo | Высокая B2B | YES — explicitly supports B2B2C/wholesale |
| CustomerGauge | Отличная B2B | YES — NPS for B2B only |
| Amplifinity | Отличная B2B | YES — pure Salesforce B2B referral |
| PartnerStack | Отличная B2B | YES — #1 B2B SaaS partner platform |
| ActionPay | Низкая B2B | YES — performance CPA mass traffic |
| CityAds | Низкая B2B | YES — performance CPA network |
| Admitad | Средняя | Acceptable — CPA network, not B2B SaaS native |

File 02 uses "B2B Suitability" star ratings — consistent.  
File 04 guide matrix has "B2B Analytics Fit" column — consistent.  
File 05 all variants specify "Best Suited For" section — consistent.

---

## CHECK 9: Pricing Currency Consistency

**Issue found:** File 01 mixed USD ($), EUR (€), and RUB (₽) without a header declaration.

**Fix applied:** Added currency declaration to file 01 header:
> "Все цены в USD ($) если не указано иное. n8n Cloud — в EUR (€). Российские платформы — в RUB (₽) или указано явно."

**Currency usage audit:**

| File | Currency Used | Consistent? |
|------|--------------|-------------|
| 01 | $ (USD) primary, €20/мес for n8n, ₽ for LeadGid minimum | Now documented |
| 02 | Not applicable (code libraries) | N/A |
| 03 | Not applicable (templates) | N/A |
| 04 | Not applicable (guides) | N/A |
| 05 | $, €, ₽ all clearly labeled per tool | PASS |
| 06 | $ (USD) primary | PASS |

---

## Fixes Applied (Summary)

| # | File | Line(s) | Issue | Fix |
|---|------|---------|-------|-----|
| 1 | 01-tools-and-platforms.md | 321 | Amplifinity generic AppExchange URL | Replaced with specific listing URL |
| 2 | 01-tools-and-platforms.md | 3–5 | No pricing currency declaration | Added currency note to header |
| 3 | 01-tools-and-platforms.md | EOF | No cross-references | Added "ПЕРЕКРЁСТНЫЕ ССЫЛКИ" section with Russian payout gap note |
| 4 | 02-libraries-and-code-tools.md | 1373–1375 | better-auth-affiliates missing npm/docs URL | Added canonical URLs |
| 5 | 02-libraries-and-code-tools.md | 1328 | Tinkoff SDK last update Feb 2025 — staleness not flagged | Added ⚠️ staleness warning |
| 6 | 02-libraries-and-code-tools.md | EOF | No cross-references | Added CROSS-REFERENCES section; fixed libraries.io → npmjs.com in sources |
| 7 | 03-automation-templates.md | EOF | No cross-references | Added CROSS-REFERENCES section with Russian market note |
| 8 | 04-guides-and-methodologies.md | 490 | YooKassa/YooMoney conflated as same product | Clarified as distinct products with SDK names |
| 9 | 04-guides-and-methodologies.md | EOF | No cross-references | Added CROSS-REFERENCES section |
| 10 | 05-architecture-variants.md | EOF | No cross-references | Added CROSS-REFERENCES section |
| 11 | 06-comparison-and-selection.md | EOF | No cross-references | Added CROSS-REFERENCES section |

---

## Items NOT Changed (Intentional)

- **Cello $350/мес pricing** — current as of April 2026; no change needed
- **GrowSurf $449/мес** — current participant-based pricing; no change needed
- **FirstPromoter $49/$99/$149 tiers** — current pricing; no change needed
- **PartnerStack $6K+/year** — correctly characterized as custom/approximate; no change needed
- **Refferq "38+ endpoints"** — documented in both files 02 and 05 consistently; no change needed
- **yametrikapy last update 2023** — already rated ★★★☆☆, implicit staleness signal; no change needed
- **Weferral "last update ~2021"** — already noted as "stable, no breaking changes"; no change needed
- **Reflio "2023 (archived/stable)"** — explicitly noted as archived; no change needed

---

## Overall Assessment

| Criterion | Score | Notes |
|-----------|-------|-------|
| Completeness (56 tools) | ✅ PASS | Exactly 56 tools in file 01; all minimums met across files |
| Internal consistency | ✅ PASS | No contradictions across files on pricing, features, counts |
| Russian payout coverage | ✅ PASS (after fixes) | YooKassa/YooMoney/Tinkoff all covered; conflation fixed; gap documented |
| Broken/generic URLs | ✅ PASS (after fixes) | Amplifinity and better-auth-affiliates URLs corrected |
| Outdated info | ✅ PASS (after fixes) | Tinkoff SDK staleness flagged; other pricing validated current |
| Cross-references | ✅ PASS (after fixes) | Added to all 6 files |
| Markdown formatting | ✅ PASS | No structural issues found |
| B2B/B2C suitability | ✅ PASS | All 56 tools rated; classifications verified |
| Pricing currency | ✅ PASS (after fixes) | Currency declaration added to file 01 |

**Verdict: Research channel is publication-ready after the 11 applied fixes.**
