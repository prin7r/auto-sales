# Auto Sales — Sales Channel Automation Research

**Company type:** B2B marketing analytics (attribution, tactical/strategic reports, analytics consulting)  
**Primary market:** Russia (Yandex, VK, Telegram, amoCRM, ЕГРЮЛ, 152-ФЗ)  
**Secondary market:** Global (LinkedIn, Google, Meta, HubSpot, Apollo)  
**Goal:** Fully automated outbound + inbound pipeline across 12 channels, operated by a lean team of 1–2 people

---

## Files at Project Root

| File | Purpose |
|------|---------|
| `README.md` | This file — master navigation and summary |
| `инструметы продаж - каналы продаж.csv` | Original source CSV — channel list with mechanics |
| `INSPECTION-SUMMARY.md` | Cross-channel quality inspection summary |

---

## Channel Index

| # | Channel | Priority | Folder | Impl 1 | Impl 2 | Impl 3 |
|---|---------|:--------:|--------|--------|--------|--------|
| 1 | Cold Email | P1 | [`01-cold-email/`](01-cold-email/) | n8n Full AI Pipeline | Custom TypeScript Monorepo | Hybrid Enterprise RU+Global |
| 2 | LinkedIn Outreach | P1 | [`02-linkedin-outreach/`](02-linkedin-outreach/) | n8n + Unipile API | n8n + HeyReach Multi-Account | Multichannel LI+Email+WA |
| 3 | Freelance Platforms | P1 | [`03-freelance-platforms/`](03-freelance-platforms/) | n8n Multi-Platform | SaaS Hybrid RU+Global | Intelligence Platform |
| 4 | Targeted Ads | P2 | [`04-targeted-ads/`](04-targeted-ads/) | Full Russian Stack | Meta + Google n8n | AI Creative Factory |
| 5 | Telegram/WhatsApp Outreach | P2 | [`05-telegram-whatsapp-outreach/`](05-telegram-whatsapp-outreach/) | Russia CRM Stack (Kommo+Wazzup) | AI Sales Agent | WhatsApp-Primary Global |
| 6 | Signal-Based Outreach | P2 | [`06-signal-based-outreach/`](06-signal-based-outreach/) | Hiring Signal Tracker | Champion/Job-Change Tracker | AI-Native Signal-to-Sequence |
| 7 | SEO + AI Optimize | P2 | [`07-seo-ai-optimize/`](07-seo-ai-optimize/) | Dual-Market Yandex+Google | Technical SEO Sentinel | Full n8n SEO Content Factory |
| 8 | Content Articles | P2 | [`08-content-articles/`](08-content-articles/) | Hybrid Editorial OS | Russian-First Multi-Platform | Repurposing Engine |
| 9 | PPC Search Ads | P3 | [`09-ppc-search-ads/`](09-ppc-search-ads/) | Hybrid Multi-Platform Orchestrator | Custom Python Microservice | Yandex-First + n8n Bridge |
| 10 | Programmatic SEO | P3 | [`10-programmatic-seo/`](10-programmatic-seo/) | Hugo + Yandex-First | Hybrid Budget Stack | Astro + Real Data |
| 11 | Local SEO | P3 | [`11-local-seo/`](11-local-seo/) | Full-Stack Hybrid (OTTO+n8n+RD) | SE Ranking + n8n | Semrush Local + n8n Yandex |
| 12 | Referral Programs | P3 | [`12-referral-programs/`](12-referral-programs/) | Refferq Open-Source | FirstPromoter + Make.com | n8n + YooKassa + amoCRM |

---

## Quickstart Navigation

**I want to read the research:**
```
{channel}/research/01-tools-and-platforms.md     # tool landscape
{channel}/research/02-libraries-and-code-tools.md # libraries & APIs
{channel}/research/03-automation-templates.md     # ready-made templates
{channel}/research/04-guides-and-methodologies.md # strategy & playbooks
{channel}/research/05-architecture-variants.md    # 10 architecture variants each
{channel}/research/06-comparison-and-selection.md # weighted scoring + TOP 3 decision
```

**I want to deploy something:**
```
{channel}/implementations/impl-1/   # top-ranked implementation
{channel}/implementations/impl-2/   # second-ranked implementation
{channel}/implementations/impl-3/   # third-ranked implementation
```

**I want to inspect quality:**
```
{channel}/research/INSPECTION-REPORT.md         # research quality audit
{channel}/implementations/INSPECTION-REPORT.md  # implementation quality audit
```

---

## Channel Details

### 01 — Cold Email

**Source CSV:** `Cold email (массовый)` + `Персонализированная рассылка`  
**Mechanic:** загрузка базы → SMTP → отправка → цепочки; парсинг сайта → генерация текста → отправка

| # | Implementation | Type | Monthly Cost |
|---|---------------|------|:------------:|
| impl-1 | n8n Full AI Research Pipeline | n8n + Apify + Claude + Instantly.ai | ~$280–380 |
| impl-2 | Custom TypeScript Monorepo | Node.js + Resend + PostgreSQL | ~$800–950 |
| impl-3 | Hybrid Enterprise RU+Global | SaaS orchestration (highest score) | varies |

**Recommended start for B2B marketing analytics:** impl-1 — n8n pipeline with Apify LinkedIn scraping, Perplexity real-time research, Claude Sonnet personalization, and Instantly.ai delivery. Supports both Yandex/Mail.ru (Russian) and Gmail/Outlook. Budget: $280–380/mo.

**Research:** [`01-cold-email/research/`](01-cold-email/research/) | **Implementations:** [`01-cold-email/implementations/`](01-cold-email/implementations/)

---

### 02 — LinkedIn Outreach

**Source CSV:** `LinkedIn outreach`  
**Mechanic:** поиск профилей → коннекты → сообщения

| # | Implementation | Type | Monthly Cost |
|---|---------------|------|:------------:|
| impl-1 | n8n + Unipile + Claude + Airtable | n8n / API-First | ~$194–244 |
| impl-2 | n8n + HeyReach Multi-Account | n8n / SaaS | ~$147–296 |
| impl-3 | Multichannel (LI+Email+WA) | n8n / hybrid | ~$75–100 |

**Recommended start:** impl-1 — Unipile commercial API (no browser automation, lowest ban risk), full Airtable audit trail, human-in-the-loop Telegram approval for replies. Russian-market compatible. Claude Haiku for personalized connection notes.

**Research:** [`02-linkedin-outreach/research/`](02-linkedin-outreach/research/) | **Implementations:** [`02-linkedin-outreach/implementations/`](02-linkedin-outreach/implementations/)

---

### 03 — Freelance Platforms

**Source CSV:** `Фриланс-площадки`  
**Mechanic:** мониторинг → отклик → диалог; covers FL.ru, Kwork, Freelance.ru (RU) + Upwork, Fiverr, Guru, PPH (Global)

| # | Implementation | Type | Monthly Cost |
|---|---------------|------|:------------:|
| impl-1 | n8n Multi-Platform | n8n workflow | $92–107 |
| impl-2 | SaaS Hybrid RU+Global | SaaS / no-code | ~$162–190 |
| impl-3 | Intelligence Platform | Custom Code + SaaS | $292–377 |

**Recommended start:** impl-1 — n8n + Vollna.com (RSS proxy for Upwork post-2024 API shutdown) + OpenRouter → Claude claude-sonnet-4-6 for cover letter generation + Google Sheets dedup. Fastest time-to-value (2–3 days).

**Research:** [`03-freelance-platforms/research/`](03-freelance-platforms/research/) | **Implementations:** [`03-freelance-platforms/implementations/`](03-freelance-platforms/implementations/)

---

### 04 — Targeted Ads

**Source CSV:** `Таргетированная реклама`  
**Mechanic:** создание креативов → сегментация → запуск → оптимизация; Russia: VK Ads, Yandex Direct, Telegram Ads; Global: Meta, Google, LinkedIn

| # | Implementation | Type | Monthly Cost |
|---|---------------|------|:------------:|
| impl-1 | Full Russian Stack | Python FastAPI + Celery | ~12,000–20,000 ₽ |
| impl-2 | Meta + Google (n8n) | n8n / cross-platform | $80–880 |
| impl-3 | AI Creative Factory | AI-Native + n8n | $258–358 |

**Recommended start:** impl-1 — Python FastAPI backend with Celery tasks for VK Ads API + Yandex.Direct EPK + Telegram Ads via eLama API, integrated with Roistat (ROMI attribution) + amoCRM + Calltouch call tracking. End-to-end attribution from click to closed deal.

**Research:** [`04-targeted-ads/research/`](04-targeted-ads/research/) | **Implementations:** [`04-targeted-ads/implementations/`](04-targeted-ads/implementations/)

---

### 05 — Telegram/WhatsApp Outreach

**Source CSV:** `Telegram / WhatsApp outreach`  
**Mechanic:** сбор контактов → API → отправка; Telegram dominant in Russia, WhatsApp for global

| # | Implementation | Type | Monthly Cost |
|---|---------------|------|:------------:|
| impl-1 | Russia CRM Stack (Kommo+Wazzup+BotHelp) | Domain-Specific CRM | $125–175 |
| impl-2 | AI Sales Agent | AI-Native Conversational | varies |
| impl-3 | WhatsApp-Primary Global | Channel-Specific | varies |

**Recommended start:** impl-1 — Kommo (amoCRM) + Wazzup messenger bridge (connects personal Telegram accounts to CRM, not just bots) + BotHelp for broadcast and drip sequences. 23% lead-to-customer conversion benchmark for Russian B2B. Zero infrastructure risk.

**Research:** [`05-telegram-whatsapp-outreach/research/`](05-telegram-whatsapp-outreach/research/) | **Implementations:** [`05-telegram-whatsapp-outreach/implementations/`](05-telegram-whatsapp-outreach/implementations/)

---

### 06 — Signal-Based Outreach

**Source CSV:** `Signal-based outreach`  
**Mechanic:** мониторинг → фильтр → сообщение; triggers: job posts, funding, champion job changes, technographic signals

| # | Implementation | Type | Monthly Cost |
|---|---------------|------|:------------:|
| impl-1 | Hiring Signal Tracker | Proactive demand-trigger | $165–265 |
| impl-2 | Champion/Job-Change Tracker | Relationship-leverage warm reactivation | $104–124 |
| impl-3 | AI-Native Signal-to-Sequence Engine | Multi-signal AI automation | $185–283 |

**Recommended start:** impl-2 (Champion Tracker) first for immediate ROI from existing relationship capital (25–40% reply rate), then impl-1 (Hiring Signals) via HH.ru API + Apify LinkedIn for 15–25% reply rates from intent-matched prospects.

**Research:** [`06-signal-based-outreach/research/`](06-signal-based-outreach/research/) | **Implementations:** [`06-signal-based-outreach/implementations/`](06-signal-based-outreach/implementations/)

---

### 07 — SEO + AI Optimize

**Source CSV:** `SEO + AI optimize (классический)`  
**Mechanic:** ключи → статьи → публикация; dual pipeline: Yandex (behavioral signals, Russian) + Google (E-E-A-T, GEO/AEO)

| # | Implementation | Type | Monthly Cost |
|---|---------------|------|:------------:|
| impl-1 | Dual-Market Yandex+Google Stack | Parallel dual-market | $674–794 |
| impl-2 | Technical SEO Sentinel + Content Loop | Continuous optimization | $110–130 |
| impl-3 | Full n8n SEO Content Factory | High-volume automated pipeline | $576–676 |

**Recommended start:** impl-2 first (lowest cost, immediate ROI from existing content via Screaming Frog + n8n auto-fix loop + Content Performance Loop), then impl-1 for full dual-market production. YandexGPT 5 API mandatory for Russian content; Keys.so for Runet keyword intelligence.

**Research:** [`07-seo-ai-optimize/research/`](07-seo-ai-optimize/research/) | **Implementations:** [`07-seo-ai-optimize/implementations/`](07-seo-ai-optimize/implementations/)

---

### 08 — Content Articles

**Source CSV:** `Контент (статьи)`  
**Mechanic:** генерация → публикация; Russian platforms: Habr, VC.ru, Spark.ru, Dzen; Global: LinkedIn, Medium, Substack

| # | Implementation | Type | Monthly Cost |
|---|---------------|------|:------------:|
| impl-1 | Hybrid Editorial OS (Tiered Quality) | Compound content program | $880–1,080 |
| impl-2 | Russian-First Multi-Platform Stack | Russia-native production | ~$180–230 |
| impl-3 | Repurposing Engine | Distribution leverage on existing content | ~$189–219 |

**Recommended start:** impl-3 (Repurposing Engine, days to launch, works on existing content — 1 article becomes 8+ assets), then impl-2 (YandexGPT 5 for native Russian quality + Dzen RSS + VK), then impl-1 as full compound architecture.

**Research:** [`08-content-articles/research/`](08-content-articles/research/) | **Implementations:** [`08-content-articles/implementations/`](08-content-articles/implementations/)

---

### 09 — PPC Search Ads

**Source CSV:** `Контекстная реклама`  
**Mechanic:** сбор ключей → генерация объявлений → ставки → тест; Yandex.Direct + Google Ads simultaneously

| # | Implementation | Type | Monthly Cost |
|---|---------------|------|:------------:|
| impl-1 | Hybrid Multi-Platform Orchestrator | n8n + Adalysis + Optmyzr | $548 |
| impl-2 | Custom Python Microservice | Engineering-first | $125–175 |
| impl-3 | Yandex-First + n8n Bridge | Yandex-native | varies |

**Recommended start:** impl-1 — n8n orchestration hub + Adalysis (Google health monitoring) + Optmyzr (rule engine) + tapi-yandex-direct + dual CRM feedback loop (HubSpot → Google Ads offline conversions + amoCRM → Yandex.Metrica goals). Modular; each component upgradeable independently.

**Research:** [`09-ppc-search-ads/research/`](09-ppc-search-ads/research/) | **Implementations:** [`09-ppc-search-ads/implementations/`](09-ppc-search-ads/implementations/)

---

### 10 — Programmatic SEO

**Source CSV:** `Programmatic SEO`  
**Mechanic:** шаблон → генерация → публикация; mass page generation for long-tail Yandex + Google queries

| # | Implementation | Type | Monthly Cost |
|---|---------------|------|:------------:|
| impl-1 | Hugo + Yandex-First Pipeline | Static SSG, Yandex-optimized | $49–79 |
| impl-2 | Hybrid Budget Stack (n8n + WP + DataForSEO) | Dual-market balanced | $159–269 |
| impl-3 | Astro + PostgreSQL + Real Benchmark Data | Google penalty-resistant | varies |

**Recommended start:** impl-1 — Hugo (zero-JS output, optimal Yandex ranking signal, 10K pages in <1s build) + GigaChat API (best Russian content quality) + n8n weekly pipeline + Yandex IndexNow API for priority crawl. 5,000–50,000 pages in Year 1 from YAML data matrix.

**Research:** [`10-programmatic-seo/research/`](10-programmatic-seo/research/) | **Implementations:** [`10-programmatic-seo/implementations/`](10-programmatic-seo/implementations/)

---

### 11 — Local SEO

**Source CSV:** `Local SEO`  
**Mechanic:** создание → отзывы → обновление; Google Business Profile + Yandex Business + 2GIS + Russian directories

| # | Implementation | Type | Monthly Cost |
|---|---------------|------|:------------:|
| impl-1 | Full-Stack Hybrid (Search Atlas OTTO + n8n + RocketData) | Autonomous dual-market | $302–414 |
| impl-2 | SE Ranking + n8n (Yandex-Aware SEO Suite) | Yandex rank tracking + GBP | $100–125 |
| impl-3 | Semrush Local + n8n Yandex Bridge | Semrush users | varies |

**Recommended start:** impl-2 (SE Ranking + n8n) as lowest-cost entry with genuine Yandex rank tracking (95% of tools don't track Yandex Maps positions). Then impl-1 for full autonomous coverage: Search Atlas OTTO for GBP + RocketData for 15+ Russian directory sync + amoCRM → SMSC.ru SMS review pipeline.

**Research:** [`11-local-seo/research/`](11-local-seo/research/) | **Implementations:** [`11-local-seo/implementations/`](11-local-seo/implementations/)

---

### 12 — Referral Programs

**Source CSV:** `Реферальные программы`  
**Mechanic:** ссылки → трекинг → выплаты; dual-market payout: YooKassa (RUB) + Stripe Connect (USD/EUR) + Wise

| # | Implementation | Type | Monthly Cost |
|---|---------------|------|:------------:|
| impl-1 | Refferq Open-Source + Custom Payout Service | Self-hosted, full data ownership | $35–45 + fees |
| impl-2 | FirstPromoter + Make.com + Multi-CRM Bridge | No-code, dual-market | $193–213 + 0.3% fee |
| impl-3 | n8n + YooKassa + amoCRM + Telegram Partner Channel | Russian-market-first | varies |

**Recommended start:** impl-2 (FirstPromoter) for fastest no-code launch with dual-market payouts; impl-1 (Refferq) for full data ownership — aligns with analytics company positioning (referral attribution data in own PostgreSQL, not a SaaS vendor's system).

**Research:** [`12-referral-programs/research/`](12-referral-programs/research/) | **Implementations:** [`12-referral-programs/implementations/`](12-referral-programs/implementations/)

---

## Cross-Channel Synergies

```
Signal-Based (06)
    ├── feeds Cold Email (01)      — hiring/champion signals → personalized email sequences
    ├── feeds LinkedIn (02)        — job-change signals → LinkedIn connection triggers
    └── feeds Telegram (05)        — real-time alerts → DM outreach

Content Articles (08)
    ├── feeds SEO (07)             — pillar articles → keyword cluster pages; Habr backlinks boost organic
    ├── feeds PPC (09)             — content assets → landing pages for paid campaigns
    └── feeds Referral (12)        — thought leadership → partner credibility

Programmatic SEO (10)
    └── feeds Local SEO (11)       — geo-targeted pages → local search signals; city+industry pages

Local SEO (11)
    └── feeds Targeted Ads (04)    — Yandex Maps ranking improves VK/Yandex retargeting audience quality

Cold Email (01)
    └── feeds LinkedIn (02)        — multichannel: email day 1 + LinkedIn connect day 3

LinkedIn (02)
    └── feeds Telegram (05)        — warm LinkedIn contacts → move to Telegram for relationship deepening

Targeted Ads (04)
    └── feeds Referral (12)        — retargeting warm audience → referral program recruitment ads

Freelance Platforms (03)
    └── feeds Signal-Based (06)    — won freelance projects → champion tracking when client changes job
```

---

## Total Cost Estimates

All costs are monthly platform/tooling costs, excluding ad budgets and one-time setup work.

### Scenario A — Minimal (P1 only, single impl per channel, lowest-cost variant)

| Channel | Variant | Cost/mo |
|---------|---------|:-------:|
| 01 Cold Email | impl-1 n8n AI Pipeline | $280 |
| 02 LinkedIn | impl-3 Multichannel LI+Email+WA | $75 |
| 03 Freelance | impl-1 n8n Multi-Platform | $100 |
| **Subtotal** | | **~$455/mo** |

### Scenario B — Recommended (P1+P2, top impl-1 per channel)

| Channel | Variant | Cost/mo |
|---------|---------|:-------:|
| 01 Cold Email | impl-1 n8n AI Pipeline | $280–380 |
| 02 LinkedIn | impl-1 n8n + Unipile | $194–244 |
| 03 Freelance | impl-1 n8n Multi-Platform | $92–107 |
| 04 Targeted Ads | impl-1 Full Russian Stack | ~$250 (₽ equiv) |
| 05 Telegram/WA | impl-1 Kommo+Wazzup+BotHelp | $125–175 |
| 06 Signal-Based | impl-1+2 Hiring + Champion | $269–389 |
| 07 SEO | impl-2 Technical SEO Sentinel | $110–130 |
| 08 Content | impl-3 Repurposing Engine | $189–219 |
| **Subtotal** | | **~$1,509–1,894/mo** |

### Scenario C — Full (all 12 channels, impl-1 per channel)

| Channel | Cost/mo |
|---------|:-------:|
| 01 Cold Email | $280–380 |
| 02 LinkedIn | $194–244 |
| 03 Freelance | $92–107 |
| 04 Targeted Ads | ~$250 + ad budget |
| 05 Telegram/WA | $125–175 |
| 06 Signal-Based | $165–265 |
| 07 SEO | $674–794 |
| 08 Content | $880–1,080 |
| 09 PPC | $548 + ad budget |
| 10 Programmatic SEO | $49–79 |
| 11 Local SEO | $302–414 |
| 12 Referral | $35–45 + fees |
| **Total tooling** | **~$3,594–4,381/mo** |

> Ad budgets (Yandex Direct, VK Ads, Google Ads) are separate and variable. Typical B2B testing budget: 50,000–200,000 ₽/mo for Russia, $500–2,000/mo for global.

---

## Tech Stack Summary

### Languages & Runtimes

| Language | Used in |
|----------|---------|
| TypeScript / Node.js | Cold Email (impl-2), Referral (Refferq/impl-1), LinkedIn enrichment |
| Python | Targeted Ads (impl-1 FastAPI+Celery), Signal-based (hhpy, LeadIQ), PPC (impl-2) |
| Deno | CosmOS integration layer (company-os kernel) |
| Astro | Programmatic SEO (impl-3) |
| Hugo (Go templates) | Programmatic SEO (impl-1) |

### Central Orchestrator

**n8n** is the orchestration backbone across 9 of 12 channels. Either n8n Cloud Starter ($20/mo) or self-hosted on VPS ($10/mo). Critical workflows: content pipelines, signal monitors, API bridges, approval gates via Telegram.

### Common APIs

| API | Used in |
|-----|---------|
| Anthropic (claude-sonnet-4-6 / claude-haiku-4-5) | All channels — personalization, classification, copy |
| Apollo.io | Cold Email, Signal-Based — contact enrichment |
| Yandex Direct API (tapi-yandex-direct) | PPC, Targeted Ads |
| Google Ads API | PPC, Targeted Ads |
| Yandex Business API | Local SEO |
| Yandex IndexNow API | SEO, Programmatic SEO |
| HH.ru API (hhpy) | Signal-Based — hiring signals for Russia |
| Telegram Bot API | All channels — alerts, approval gates, notifications |
| Unipile API | LinkedIn — commercial session management |
| Instantly.ai API | Cold Email — sequence delivery |
| Apify | Cold Email, Signal-Based — web scraping |

### Common Databases

| Database | Role |
|----------|------|
| PostgreSQL | Referral (Refferq), PPC audit log, signal dedup at scale |
| Airtable | LinkedIn (audit trail), SEO (keyword queue), cross-channel lead data |
| Google Sheets | Freelance dedup, Signal-Based dedup, lightweight CRM bridge |

### Russian-Specific Stack

| Tool | Purpose |
|------|---------|
| YandexGPT 5 API | Russian-language content generation (SEO, Content Articles) |
| GigaChat API (Sber) | Russian pSEO content — best quality for Yandex behavioral signals |
| Yandex Direct EPK / tapi-yandex-direct | Automated bid management |
| VK Ads API (vk_api v11.10.0) | Russian social advertising |
| Telegram Ads / eLama API | Telegram channel advertising |
| Wazzup | Personal Telegram/WhatsApp account → CRM bridge |
| Kommo (amoCRM) | Russian-market CRM standard |
| RocketData | NAP sync to 15+ Russian directories (Yandex, 2GIS, Zoon, Flamp, Yell.ru, Авито) |
| SMSC.ru | Russian SMS gateway for review requests |
| YooKassa | Russian payment processing for referral payouts (RUB) |
| SPARK / Kontur.Компас | Russian company data (ЕГРЮЛ, financial, contact enrichment) |
| Keys.so | Runet keyword intelligence (Russian SEO tool) |
| SE Ranking (Yandex plan) | Yandex rank tracking — rare capability |
| Topvisor | Yandex rank tracking (AllPositions.ru replacement, shut down Nov 2024) |
| Roistat | Russian B2B marketing attribution and ROMI dashboards |
| Calltouch / CoMagic | Russian call tracking |

---

## Standards Applied Everywhere

### Model IDs

| Use case | Model |
|----------|-------|
| Complex generation, research, long-form | `claude-sonnet-4-6` |
| Fast classification, scoring, short copy | `claude-haiku-4-5` |
| Image generation | `gpt-image-1.5` |
| Russian content fallback | YandexGPT 5, GigaChat |
| Cost-efficient routing | Gemini 2.5 Flash |

**Never used:** GPT-4, GPT-3.5, claude-sonnet-4-5, any 2023–2024 model vintage.  
**Never set:** `max_tokens` or `temperature` unless explicitly required by use case.

### Compliance

| Regulation | Coverage |
|------------|---------|
| 152-ФЗ | Data localization for all Russian personal data; storage on Russian infrastructure |
| 242-ФЗ | Personal data of Russian citizens must be processed on servers in Russia |
| GDPR | Unsubscribe handling in Cold Email; Airtable audit trails in LinkedIn |
| CAN-SPAM | Email footer unsubscribe links; sender identification |
| Platform ToS | LinkedIn: Unipile commercial API (no browser bots); Upwork: Vollna official Business Manager integration |

### Architecture Principles

- **Audit trails everywhere** — Airtable, Google Sheets, or PostgreSQL log all automated decisions
- **Human-in-the-loop gates** — Telegram approval buttons for high-stakes actions (LinkedIn replies, ad spend changes, proposal submissions)
- **Graceful degradation** — all pipelines have manual fallback paths; no single point of failure blocks the entire channel
- **Modular and upgradeable** — n8n backbone absorbs new tools without rewrites; SaaS tools replaceable independently
- **Russia-first, global-ready** — all architectures support both markets; no global-only tools selected as primary

---

## Folder Structure (per channel)

```
{channel}/
  research/
    01-tools-and-platforms.md       # tool landscape (~40–75K)
    02-libraries-and-code-tools.md  # libraries, SDKs, code tools
    03-automation-templates.md      # ready-made templates and workflows
    04-guides-and-methodologies.md  # strategy, playbooks, how-to
    05-architecture-variants.md     # 10 architecture variants with full detail
    06-comparison-and-selection.md  # weighted scoring matrix + TOP 3 decision
    INSPECTION-REPORT.md            # research quality audit
  implementations/
    impl-1/                         # top-ranked implementation (code + config)
    impl-2/                         # second-ranked implementation
    impl-3/                         # third-ranked implementation
    INSPECTION-REPORT.md            # implementation quality audit
```

Total research volume: ~12 channels × 7 research files × average 50K characters = approximately **4.2M characters of research documentation**.
