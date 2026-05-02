# Cross-Channel Integration & Synergy Map

**Project:** Auto Sales — 12-Channel B2B Marketing Automation  
**Company:** B2B Marketing Analytics (RU primary, Global secondary)  
**Date:** April 2026  
**Source:** Compiled from all 12 `06-comparison-and-selection.md` files

---

## 1. Channel Relationship Diagram

```mermaid
graph TD
    %% SIGNAL SOURCES
    S06[06 Signal-Based Outreach\nHH.ru · LinkedIn signals · Champion tracking]
    S10[10 Programmatic SEO\nHugo · Astro · WordPress pSEO]
    S08[08 Content Articles\nHabr · VC.ru · LinkedIn · Dzen]
    S07[07 SEO + AI Optimize\nYandex · Google · GEO/AEO]
    S11[11 Local SEO\nYandex Maps · GBP · 2GIS]
    S04[04 Targeted Ads\nVK · Yandex Direct · Meta · Telegram Ads]
    S09[09 PPC Search Ads\nYandex.Direct · Google Ads]

    %% OUTREACH CHANNELS
    C01[01 Cold Email\nInstantly.ai · n8n · Apollo]
    C02[02 LinkedIn Outreach\nUnipile · HeyReach · n8n]
    C05[05 TG/WhatsApp Outreach\nAiogram · Kommo · Wazzup]
    C03[03 Freelance Platforms\nUpwork · FL.ru · Kwork]

    %% END STAGE
    R12[12 Referral Programs\nFirstPromoter · Refferq · n8n]

    %% CRM HUB (implicit shared node)
    CRM[(amoCRM / HubSpot\nPostgreSQL · n8n)]

    %% --- SIGNAL FLOWS ---

    %% 06 triggers outreach channels
    S06 -->|"Hiring signal → cold email sequence"| C01
    S06 -->|"Job-change champion → warm LI touch"| C02
    S06 -->|"Signal → TG DM if @username found"| C05

    %% 08 Content → 07 SEO → 10 pSEO → 11 Local SEO cascade
    S08 -->|"Published articles → on-page SEO input"| S07
    S07 -->|"Keyword clusters → pSEO page briefs"| S10
    S07 -->|"Local keyword data → map pack signals"| S11
    S08 -->|"Habr/VC.ru backlinks boost local domain authority"| S11

    %% pSEO feeds Cold Email targeting and PPC landing pages
    S10 -->|"Long-tail landing pages for PPC"| S09
    S10 -->|"ICP company lists from organic leads"| C01

    %% PPC & Ads → warm leads → outreach nurture
    S04 -->|"Retargeting pixel audience → LinkedIn matched"| C02
    S04 -->|"Ad leads into email nurture sequences"| C01
    S09 -->|"Search intent leads → cold email follow-up"| C01
    S09 -->|"PPC landing pages capture TG/WA leads"| C05

    %% All inbound → CRM hub
    S06 --> CRM
    S04 --> CRM
    S09 --> CRM
    S07 --> CRM
    S08 --> CRM
    S11 --> CRM

    %% Outreach → CRM
    C01 --> CRM
    C02 --> CRM
    C05 --> CRM
    C03 --> CRM

    %% CRM → Referral (end stage)
    CRM -->|"Closed Won deal → referral invitation"| R12

    %% Referral feeds back into Content (case studies)
    R12 -->|"Partner case studies → pillar content"| S08

    %% Freelance shares lead enrichment with Cold Email
    C03 -->|"Client contact enriched → outreach list"| C01

    %% LinkedIn engagement → TG/WA outreach escalation
    C02 -->|"No LI reply → TG DM escalation"| C05

    %% Content → LinkedIn organic amplification
    S08 -->|"Article excerpts → LinkedIn posts"| C02
```

---

## 2. Per-Channel Integration Spec

### 01 — Cold Email

| Direction | Channel | Signal / Data Transferred | Tool Bridge |
|-----------|---------|--------------------------|-------------|
| **IN** | 06 Signal-Based | Hiring signal or champion job-change triggers personalized sequence | n8n → Instantly.ai sequence activation |
| **IN** | 04 Targeted Ads | Ad-touched contacts (pixel audiences) → enriched for email targeting | Apollo.io enrichment layer |
| **IN** | 09 PPC Search Ads | Leads who clicked PPC but did not convert → email retargeting | HubSpot/amoCRM → n8n trigger |
| **IN** | 10 Programmatic SEO | Organic visitors identified by intent → Apollo domain match | Apollo.io domain-to-contact lookup |
| **IN** | 03 Freelance Platforms | Upwork/FL.ru client contacts enriched → added to cold list | Apollo.io / Hunter.io |
| **OUT** | 06 Signal-Based | Reply / open data feeds back to signal scoring | n8n → Google Sheets / PostgreSQL |
| **OUT** | 05 TG/WhatsApp | No cold email reply after Day 3 → TG DM fallback if @username known | n8n conditional branch |
| **OUT** | 12 Referral | Closed deal from email → referral program invitation | HubSpot/amoCRM webhook → Refferq/FirstPromoter |

**Primary tools:** Apollo.io (lead source), Instantly.ai (sending), n8n (orchestration), ZeroBounce (validation), Supabase/PostgreSQL (lead store), Claude (AI personalization), Anthropic API

---

### 02 — LinkedIn Outreach

| Direction | Channel | Signal / Data Transferred | Tool Bridge |
|-----------|---------|--------------------------|-------------|
| **IN** | 06 Signal-Based | Job-change champion detected → warm LinkedIn re-connect | LeadIQ → n8n webhook → Unipile send |
| **IN** | 04 Targeted Ads | Retargeting audiences synced → LinkedIn matched audience targeting | LinkedIn Campaign Manager + Unipile |
| **IN** | 08 Content Articles | Article published → LinkedIn post → reaction-based lead capture | Unipile reactions scraper → Airtable |
| **OUT** | 05 TG/WhatsApp | LinkedIn DM with no reply Day 7+ → TG DM escalation | n8n → Aiogram bot |
| **OUT** | 01 Cold Email | LinkedIn connection accepted but no demo booked → warm email | Unipile → n8n → Instantly.ai |
| **OUT** | 12 Referral | Connected champion at ICP company → referral partner invite | HubSpot/amoCRM → FirstPromoter |

**Primary tools:** Unipile (LinkedIn API), HeyReach (multi-account), n8n (orchestration), Airtable (campaign CRM), Claude (AI personalization), Telegram Bot (human approval gate)

---

### 03 — Freelance Platforms

| Direction | Channel | Signal / Data Transferred | Tool Bridge |
|-----------|---------|--------------------------|-------------|
| **IN** | 06 Signal-Based | Hiring signals for analytics roles on platforms → score + apply | Apify / Vollna RSS + n8n |
| **OUT** | 01 Cold Email | Clients met on Upwork/FL.ru → enriched → cold email sequence | Apollo.io enrichment → Instantly.ai |
| **OUT** | 12 Referral | Satisfied freelance clients → referral partner invite | n8n → FirstPromoter / Refferq |

**Primary tools:** Vollna (Upwork feed), WorkSonar.ru (RU platforms), n8n (orchestration), Google Sheets (dedup), OpenRouter → Claude (AI proposals), Telegram Bot (human approval gate)

---

### 04 — Targeted Ads

| Direction | Channel | Signal / Data Transferred | Tool Bridge |
|-----------|---------|--------------------------|-------------|
| **IN** | 08 Content Articles | High-performing articles → retargeting custom audiences | Facebook Pixel / VK pixel → ad audience |
| **IN** | 07 SEO + AI Optimize | Organic traffic cohorts → lookalike modeling | GA4 / Yandex.Metrica → ad platform audiences |
| **IN** | 09 PPC Search Ads | PPC keyword conversion data → creative brief signals | n8n cross-platform ROAS report |
| **OUT** | 01 Cold Email | Ad-engaged leads (video views, landing page clicks) → email nurture | HubSpot → n8n → Instantly.ai |
| **OUT** | 02 LinkedIn Outreach | Ad-touched contacts → LinkedIn matched audience | LinkedIn Campaign Manager |
| **OUT** | 12 Referral | Retargeting existing customers → referral ad unit | amoCRM segment → VK/Meta custom audience |

**Primary tools:** VK Ads API, Yandex.Direct (eLama), Meta Ads (CAPI), Google Ads, Roistat (RU attribution), HubSpot/amoCRM (CRM), n8n (ROAS rebalancing), Looker Studio (dashboard), AI creative generation (Canva AI)

---

### 05 — Telegram / WhatsApp Outreach

| Direction | Channel | Signal / Data Transferred | Tool Bridge |
|-----------|---------|--------------------------|-------------|
| **IN** | 06 Signal-Based | Hiring/champion signal with known TG username → proactive DM | n8n → Aiogram bot send |
| **IN** | 01 Cold Email | Cold email no-reply Day 3 → TG fallback DM | n8n conditional → Aiogram / Wazzup |
| **IN** | 02 LinkedIn Outreach | LinkedIn DM no-reply Day 7 → TG escalation | n8n → Aiogram bot |
| **IN** | 09 PPC Search Ads | PPC landing page with TG widget → inbound TG contact | Telegram @username widget → AI Sales Agent |
| **OUT** | 12 Referral | BANT-qualified lead from TG → CRM deal → referral invitation | Kommo → FirstPromoter / n8n |
| **OUT** | 04 Targeted Ads | TG subscriber list → TG Ads custom audience | Telegram Ads + BotHelp list export |

**Primary tools:** Aiogram v3 (Telegram bot), Wazzup (messenger bridge), Kommo/amoCRM (CRM), BotHelp (broadcast), Claude/Gemini 2.5 Flash (AI qualification), Cal.com (booking), Redis/Upstash (conversation memory)

---

### 06 — Signal-Based Outreach

| Direction | Channel | Signal / Data Transferred | Tool Bridge |
|-----------|---------|--------------------------|-------------|
| **IN** | 07 SEO + AI Optimize | Organic traffic → de-anonymized company intent signal | RB2B / Warmly (global); Dealfront (EU) |
| **IN** | 08 Content Articles | Article reactions/comments → warm signal for outreach | LinkedIn reactions scraper → n8n |
| **IN** | 02 LinkedIn Outreach | Post engagement → reaction-based lead list | Unipile reaction scraper → n8n |
| **OUT** | 01 Cold Email | Hiring/champion/web visitor signal → cold email sequence start | n8n → Apollo enrichment → Instantly.ai |
| **OUT** | 02 LinkedIn Outreach | Job-change champion → LinkedIn reconnect message | n8n → Unipile / HeyReach |
| **OUT** | 05 TG/WhatsApp | Signal + known TG username → proactive DM | n8n → Aiogram bot |

**Primary tools:** HH.ru API / hhpy (Russia hiring signals), Apify LinkedIn Job Scraper (global), LeadIQ (champion tracking), Apollo.io (enrichment), n8n (orchestration), Instantly.ai (email sequences), HeyReach (LinkedIn sequences), Claude/Gemini 2.5 Flash (AI personalization), Google Sheets / PostgreSQL (dedup + audit)

---

### 07 — SEO + AI Optimize

| Direction | Channel | Signal / Data Transferred | Tool Bridge |
|-----------|---------|--------------------------|-------------|
| **IN** | 08 Content Articles | Published pillar content → on-page SEO optimization + schema | Screaming Frog → n8n auto-fix |
| **IN** | 10 Programmatic SEO | pSEO pages → technical audit + schema injection | Screaming Frog Cloud + n8n |
| **IN** | 09 PPC Search Ads | High-converting PPC keywords → SEO cluster priority | DataForSEO + Search Console API |
| **OUT** | 10 Programmatic SEO | Keyword clusters + SERP data → pSEO page brief generation | DataForSEO API → n8n → pSEO pipeline |
| **OUT** | 11 Local SEO | Content signals → local pack ranking improvement | IndexNow + Yandex Webmaster API |
| **OUT** | 06 Signal-Based | De-anonymized organic visitors → outreach trigger | RB2B/Warmly + n8n |
| **OUT** | 04 Targeted Ads | Organic traffic cohorts → ad remarketing audience | GA4 / Yandex.Metrica export |

**Primary tools:** DataForSEO API, Keys.so (Russian keywords), Ahrefs / Semrush, Screaming Frog Cloud, n8n (orchestration), Claude Sonnet (EN content), YandexGPT 5 (RU content), IndexNow, SE Ranking (rank tracking), Yandex Webmaster API, Search Console API, Airtable (content queue)

---

### 08 — Content Articles

| Direction | Channel | Signal / Data Transferred | Tool Bridge |
|-----------|---------|--------------------------|-------------|
| **IN** | 12 Referral | Partner success stories → case study pillar content | Refferq/FirstPromoter → manual editorial |
| **IN** | 06 Signal-Based | Trending hiring queries → content topic signals | HH.ru trending roles → editorial queue |
| **IN** | 09 PPC Search Ads | High-volume search queries → content brief topics | Google Ads SQR + Search Console |
| **OUT** | 07 SEO + AI Optimize | Published articles → SEO on-page optimization + schema | WordPress → Screaming Frog + n8n |
| **OUT** | 04 Targeted Ads | High-performing content → ad retargeting audience seed | GA4 cohort → Meta/VK pixel |
| **OUT** | 02 LinkedIn Outreach | LinkedIn article excerpts → reaction-based lead capture | Buffer → LinkedIn → Unipile scraper |
| **OUT** | 06 Signal-Based | Article reactions/comments → warm outreach trigger | LinkedIn reactions → n8n → outreach |
| **OUT** | 11 Local SEO | Habr/VC.ru backlinks → domain authority → local ranking | Organic (no tool bridge needed) |

**Primary tools:** YandexGPT 5 (Russian content), Claude Sonnet (EN + analysis layer), Perplexity Pro (research), n8n (orchestration), Airtable (content queue), Buffer (social distribution), Beehiiv (newsletter), BuzzSumo (topic research), Keys.so (Russian keywords), HubSpot (UTM attribution), Semrush AI Visibility (citation tracking)

---

### 09 — PPC Search Ads

| Direction | Channel | Signal / Data Transferred | Tool Bridge |
|-----------|---------|--------------------------|-------------|
| **IN** | 10 Programmatic SEO | pSEO long-tail pages → PPC landing page targets | pSEO page URLs → Google Ads final URL |
| **IN** | 04 Targeted Ads | Cross-platform ROAS data → PPC budget rebalancing signals | n8n ROAS comparator |
| **IN** | 08 Content Articles | Content that ranks → negative keyword input (already organic) | Search Console → n8n |
| **OUT** | 01 Cold Email | Leads who converted on PPC but didn't close → email nurture | HubSpot/amoCRM webhook → n8n |
| **OUT** | 10 Programmatic SEO | Top PPC keywords → pSEO page briefs | Search Console / Ads SQR → DataForSEO |
| **OUT** | 08 Content Articles | High-volume search queries → content brief topics | Google Ads SQR analysis → Airtable |
| **OUT** | 04 Targeted Ads | CPA data → inform Meta/VK creative targeting | Cross-platform attribution report |

**Primary tools:** tapi-yandex-direct (Yandex API), Google Ads Python SDK, n8n (orchestration), Adalysis (Google Ads health), Optmyzr (rule engine), Claude (NL classification + copy generation), HubSpot + amoCRM (CRM feedback loop), Looker Studio (attribution dashboard), Telegram Bot (Russian team alerts), PostgreSQL (audit trail)

---

### 10 — Programmatic SEO

| Direction | Channel | Signal / Data Transferred | Tool Bridge |
|-----------|---------|--------------------------|-------------|
| **IN** | 07 SEO + AI Optimize | Keyword clusters + SERP data → pSEO brief generation | DataForSEO API → n8n → Hugo/Astro |
| **IN** | 09 PPC Search Ads | High-converting PPC terms → pSEO page topics | Ads SQR → n8n brief queue |
| **IN** | 08 Content Articles | Pillar article backlinks → domain authority for pSEO pages | Organic (no tool bridge) |
| **OUT** | 09 PPC Search Ads | Long-tail landing pages → PPC ad destination URLs | pSEO site URLs → Google Ads campaigns |
| **OUT** | 01 Cold Email | Organic ICP company visitors → lead enrichment | RB2B / Warmly → Apollo → Instantly.ai |
| **OUT** | 11 Local SEO | pSEO pages with geo/industry data → local keyword signals | IndexNow + Yandex Webmaster |

**Primary tools:** Hugo (Yandex-first static SSG), Astro / WordPress (Google + dual-market), n8n (content pipeline), GigaChat API (Russian content), Claude API (English content), DataForSEO (keyword research), IndexNow (Yandex + Bing indexing), Yandex Webmaster API, GSC API (indexing monitoring), PostgreSQL (data store for Astro variant), Firecrawl (data enrichment)

---

### 11 — Local SEO

| Direction | Channel | Signal / Data Transferred | Tool Bridge |
|-----------|---------|--------------------------|-------------|
| **IN** | 07 SEO + AI Optimize | SEO keyword data → local pack keyword targets | Keys.so / SE Ranking |
| **IN** | 08 Content Articles | Habr/VC.ru backlinks → domain authority → local ranking boost | Organic |
| **IN** | 10 Programmatic SEO | pSEO geo-specific pages → local search signal reinforcement | Yandex IndexNow |
| **OUT** | 04 Targeted Ads | Local search visitors → ad retargeting audience | Yandex.Metrica → VK/Yandex Ads |
| **OUT** | 05 TG/WhatsApp | Review request pipeline → post-deal TG/SMS follow-up | amoCRM closed → SMSC.ru SMS |
| **OUT** | 12 Referral | Happy review-giver → referral program invitation | n8n deal-close webhook → FirstPromoter |

**Primary tools:** Search Atlas OTTO (autonomous GBP agent), RocketData (Russian directory sync — 15+ platforms), SE Ranking (Yandex rank tracking), n8n (Yandex Business automation), Claude (bilingual review responses + posts), amoCRM (deal-close trigger), SMSC.ru (SMS review requests), Telegram Bot (team alerts), Yandex.Metrica API

---

### 12 — Referral Programs

| Direction | Channel | Signal / Data Transferred | Tool Bridge |
|-----------|---------|--------------------------|-------------|
| **IN** | ALL channels | Closed Won deal from any channel → referral invitation trigger | amoCRM/HubSpot webhook → Refferq / FirstPromoter |
| **IN** | 02 LinkedIn Outreach | Champion connected → partner invite via LinkedIn DM | n8n → Unipile / FirstPromoter |
| **IN** | 05 TG/WhatsApp | Post-qualification client → Telegram partner channel invite | Aiogram → @company_partners |
| **IN** | 11 Local SEO | Review request pipeline → referral ask at same touchpoint | amoCRM → n8n → SMSC.ru + referral link |
| **OUT** | 08 Content Articles | Partner case studies → pillar content pipeline | Editorial manual input |
| **OUT** | 04 Targeted Ads | Partner segment → referral ad retargeting | amoCRM segment → VK/Meta custom audience |

**Primary tools:** Refferq (open-source, PostgreSQL, self-hosted), FirstPromoter (SaaS, 18-point attribution), n8n (orchestration), YooKassa (Russian RUB payouts), Stripe Connect (global USD/EUR payouts), Wise API (international), amoCRM (Russian CRM), HubSpot (global CRM), Telegram Bot (partner communications + leaderboard)

---

## 3. Recommended Deployment Sequence

### Phase 1 — Foundation (Month 1): Infrastructure & Quick Wins

Deploy the shared data backbone and highest-ROI outreach channels first. These channels provide immediate pipeline while long-term channels are being built.

| Channel | Why First | Key Milestone |
|---------|-----------|---------------|
| **07 SEO Technical Sentinel (V8)** | Lowest cost, works on existing site immediately — schema, meta, CTR optimization | P0/P1 alerts flowing within 3 days |
| **06 Signal-Based / Hiring Tracker (V3)** | Fastest path to relevant pipeline; HH.ru free API, Apollo enrichment | First personalized emails within 10 days |
| **01 Cold Email (n8n Full AI Pipeline)** | Core outreach engine; receives signals from 06 | 180 emails/day capacity within Week 3 |
| **PostgreSQL + n8n shared infrastructure** | Shared backbone for all channels | VPS + Docker + n8n live |

**Shared infrastructure to provision in Phase 1:**
- Hetzner CX21 VPS (n8n + PostgreSQL + all automation)
- Apollo.io Starter ($49/mo) — enrichment for channels 01, 02, 06
- Anthropic API key (Claude) — shared across all 12 channels
- HubSpot Free CRM (global) + amoCRM Base (Russian) — shared CRM hub
- Telegram Bot — human approval gates across all channels
- Airtable (content queues for channels 07, 08)

---

### Phase 2 — Acquisition Layer (Month 2–3): Multi-Channel Outreach

Activate all direct outreach channels. Signals from Phase 1 (06) now feed into this layer.

| Channel | Why Now | Dependency |
|---------|---------|------------|
| **02 LinkedIn Outreach (n8n + Unipile API)** | Lowest ban risk, feeds from signal layer (06) | Unipile account + n8n from Phase 1 |
| **05 TG/WhatsApp (Russia CRM Stack)** | Russian primary market; Kommo + Wazzup plug-and-play | Kommo account + Wazzup bridge |
| **03 Freelance Platforms (n8n Multi-Platform)** | Immediate inbound leads; parallel revenue stream | Vollna + n8n from Phase 1 |
| **06 Signal — Champion Tracker (V4)** | Run in parallel with hiring signal; reactivates existing contacts | LeadIQ + CRM data from Phase 1 |

---

### Phase 3 — Content & Organic (Month 3–5): Long-Term Authority

Content and SEO channels take 2–3 months to show results. Start building authority while acquisition channels generate pipeline.

| Channel | Why Now | Dependency |
|---------|---------|------------|
| **08 Content Articles (Russian-First Stack V5)** | Habr/VC.ru credibility; feeds into SEO | Keys.so + YandexGPT 5 API |
| **07 SEO Dual-Market Pipeline (V7)** | Parallel Yandex + Google content pipeline | WordPress dual instance + Ahrefs |
| **10 Programmatic SEO (Hugo Yandex-First V4)** | Mass Russian long-tail pages | Hugo + GigaChat API |
| **11 Local SEO (SE Ranking + n8n V9)** | Yandex Maps + GBP automation; low cost | SE Ranking + Yandex Business API |

---

### Phase 4 — Conversion Layer (Month 4–6): Paid Acquisition at Scale

Deploy paid channels only after organic and outreach data informs targeting. CRM data now trains bidding algorithms.

| Channel | Why Now | Dependency |
|---------|---------|------------|
| **09 PPC — Yandex-First (V5)** | 2–3 weeks to deploy; CRM data trains Yandex autostrategy | amoCRM + Yandex.Metrica + tapi-yandex-direct |
| **04 Targeted Ads — Russian Full Stack (V7)** | VK + Yandex + Telegram Ads with Roistat attribution | Roistat + amoCRM + Python backend |
| **09 PPC → Hybrid Orchestrator (V10)** | Add Google Ads after Yandex proven | Adalysis + Optmyzr + HubSpot |

---

### Phase 5 — Retention & Expansion (Month 6+): Compounding Returns

The final layer activates after customers exist. Referral and full content infrastructure compound all previous investment.

| Channel | Why Last | Dependency |
|---------|---------|------------|
| **12 Referral Programs (FirstPromoter V7)** | Requires existing satisfied customers; closes the loop | Closed deals in CRM + YooKassa merchant |
| **08 Content — Hybrid Editorial OS (V10)** | Full 4-tier architecture; requires baseline analytics from earlier articles | Phase 3 content data + HubSpot attribution |
| **11 Local SEO — Full Stack Hybrid (V10)** | Search Atlas OTTO + RocketData; higher cost, proven ROI needed | Phase 3 local SEO data + amoCRM |
| **10 pSEO — Astro + Real Data (V5)** | Requires proprietary benchmark data collection | Months of client analytics data |

---

## 4. Shared Infrastructure Across All 12 Channels

### Core Backbone (required for every channel)

| Infrastructure | Used By | Role |
|----------------|---------|------|
| **n8n** (self-hosted, Hetzner) | All 12 channels | Universal workflow orchestration |
| **PostgreSQL** | All 12 channels | Lead store, audit trail, conversion log, dedup |
| **Anthropic Claude API** | All 12 channels | AI personalization, classification, content generation |
| **Telegram Bot API** | All 12 channels | Human approval gates, team alerts, escalation |
| **amoCRM** | 01, 02, 04, 05, 06, 09, 11, 12 (Russian market) | Russian CRM hub, deal pipeline |
| **HubSpot** | 01, 02, 04, 06, 09, 12 (global market) | Global CRM hub, attribution |

### Lead Intelligence Layer

| Tool | Used By | Role |
|------|---------|------|
| **Apollo.io** | 01, 02, 06 (+ 03, 09 secondary) | Contact enrichment, company data, email finding |
| **DataForSEO API** | 07, 09, 10 | Keyword data for both Yandex + Google |
| **Keys.so** | 07, 08, 10 | Russian Runet keyword intelligence |
| **Airtable** | 02, 07, 08 | Content queues, campaign CRM, editorial calendar |

### Automation & Sending

| Tool | Used By | Role |
|------|---------|------|
| **Instantly.ai** | 01, 06 (email sequences) | Email sequence delivery |
| **Unipile / HeyReach** | 02, 06 | LinkedIn API abstraction |
| **Yandex.Metrica** | 04, 07, 09, 10, 11 | Russian behavioral analytics |
| **IndexNow** | 07, 10, 11 | Yandex + Bing instant crawl submission |
| **Yandex Webmaster API** | 07, 10, 11 | Russian indexing monitoring |
| **n8n AI Agent node** | 01, 02, 06, 07, 08 | AI-driven workflow decisions |

### Payment & Partner Layer (Phase 5)

| Tool | Used By | Role |
|------|---------|------|
| **YooKassa** | 04, 09, 12 | Russian RUB payments (ads + partner payouts) |
| **Stripe Connect** | 12 | Global affiliate payouts |
| **FirstPromoter / Refferq** | 12 | Referral tracking + affiliate portal |

---

## 5. Anti-Patterns to Avoid

### Outreach Collision Anti-Patterns

| Anti-Pattern | Risk | Rule |
|--------------|------|------|
| **Same prospect: cold email + LinkedIn DM on the same day** | Prospect feels stalked; both channels lose credibility | Enforce minimum 3-day gap between channels for same contact in PostgreSQL dedup table |
| **LinkedIn connection request + InMail sent simultaneously** | LinkedIn may flag as suspicious; wastes InMail credits | Connection request ONLY until accepted, then DM; InMail as fallback after 7 days no accept |
| **Cold email sequence + Telegram mass DM to same list** | TG bans personal accounts for mass DMs; duplicates touchpoint | TG DM only as escalation if email opens > 0 but no reply; never cold TG blast to email list |
| **PPC ad + cold email cold outreach on day 1** | Disconnected experience; ad budget wasted on already-in-sequence leads | Sync CRM to exclude active email sequences from PPC retargeting audiences |
| **Freelance platform response + immediate cold email follow-up** | Platform ToS violation; signals desperation | Wait for off-platform relationship before cold email outreach to Upwork client |

### Content & SEO Anti-Patterns

| Anti-Pattern | Risk | Rule |
|--------------|------|------|
| **Publishing AI pSEO pages directly to Habr/VC.ru** | Community bans; permanent reputation damage | Tier 1 (pillar) content on Habr/VC.ru is ALWAYS human-written; pSEO pages stay on own domain only |
| **Using the same article for Habr AND pSEO pages** | Duplicate content penalty on both Yandex and Google | Canonical tags mandatory; Habr content must be genuinely unique and expert |
| **Running Yandex.Direct + SEO on the same keyword cluster simultaneously without deconfliction** | SEO ranking improves → PPC costs rise for own brand terms | Exclude ranking keywords from PPC (automated via Search Console → negative KW sync) |
| **Letting pSEO pages index faster than authority articles** | Thin pages indexed first can trigger Scaled Content Abuse review | Launch V8 Technical SEO Sentinel BEFORE pSEO to establish domain health baseline |
| **Translating Habr articles word-for-word to English** | Both versions penalized; Yandex sees thin content | Full rewrite from same brief; different angle for different audience |

### Referral & CRM Anti-Patterns

| Anti-Pattern | Risk | Rule |
|--------------|------|------|
| **Sending referral invitation during active sales process** | Kills deal; prospect feels used | Referral program triggered ONLY by Closed Won status in CRM; never during negotiation stage |
| **Dual CRM (HubSpot + amoCRM) without deduplication logic** | Same lead created twice; split attribution | Country field mandatory at lead creation; Make.com / n8n routing must check CRM before creating |
| **Running referral program before product-market fit** | No genuine advocates; program dies from fake referrals | Minimum 20 satisfied clients before launching referral program |
| **Paying referral commissions from ad budget** | Attribution confusion; ROMI distortion | Referral payouts tracked in dedicated budget line; separate from ad spend in Roistat |

### Timing & Sequence Anti-Patterns

| Anti-Pattern | Risk | Rule |
|--------------|------|------|
| **Launching paid ads before organic baseline established** | Paying for traffic data you could get free; poor targeting | Minimum 90 days organic data (GA4 + Yandex.Metrica) before scaling PPC to $10K+/month |
| **Starting LinkedIn outreach without content/social proof** | No credibility signal; invite acceptance rate < 10% | LinkedIn outreach + content articles (08) should launch in same month |
| **Deploying pSEO before V8 Technical SEO Sentinel** | No baseline domain health; thin pages can trigger manual penalty | V8 must be running ≥30 days before pSEO at scale |
| **Champion/job-change outreach with stale CRM data** | Wrong timing, wrong company; wasted high-intent signals | CRM hygiene sprint required before activating LeadIQ monitoring |

---

## 6. Quick Reference: Channel-to-Tool Matrix

| Channel | n8n | Apollo | HubSpot | amoCRM | Claude | Telegram | Airtable | PostgreSQL |
|---------|:---:|:------:|:-------:|:------:|:------:|:--------:|:--------:|:----------:|
| 01 Cold Email | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ (gate) | — | ✓ |
| 02 LinkedIn | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ (gate) | ✓ | — |
| 03 Freelance | ✓ | ✓ | — | — | ✓ | ✓ (gate) | — | — |
| 04 Targeted Ads | ✓ | — | ✓ | ✓ | ✓ | ✓ (alert) | — | ✓ |
| 05 TG/WhatsApp | ✓ | — | — | ✓ | ✓ | ✓ (core) | — | — |
| 06 Signals | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ (alert) | — | ✓ |
| 07 SEO | ✓ | — | — | — | ✓ | ✓ (alert) | ✓ | — |
| 08 Content | ✓ | — | ✓ | — | ✓ | ✓ (gate) | ✓ | — |
| 09 PPC | ✓ | — | ✓ | ✓ | ✓ | ✓ (alert) | — | ✓ |
| 10 pSEO | ✓ | — | — | — | ✓ | — | — | ✓ |
| 11 Local SEO | ✓ | — | — | ✓ | ✓ | ✓ (alert) | — | — |
| 12 Referral | ✓ | — | ✓ | ✓ | — | ✓ (core) | — | ✓ |

---

*Generated from: all 12 × `research/06-comparison-and-selection.md` files*  
*Last updated: April 2026*
