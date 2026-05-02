# Cold Email Architecture — Comparison & Selection Report

**Date:** April 2026  
**Context:** B2B marketing analytics company (marketing analytics, tactical/strategic services, reports)  
**Markets:** Russia (primary), Global (secondary)  
**Based on:** Architecture variants 1–10 + research files 01–04

---

## Part 1: Comparison Matrix — All 10 Variants

### Scoring Key

Each criterion scored **1–10** (10 = best).

**Criteria definitions:**

| Criterion | What it measures |
|-----------|-----------------|
| Automation Level | % of outreach cycle automated (sourcing → sending → reply handling) |
| Cost Efficiency | Value delivered per dollar spent; low cost = high score |
| Scalability | Ability to grow from 100 to 5,000+ emails/day without architecture change |
| Ease of Setup | Time-to-first-email; technical skill required |
| Russian Market Support | ЕГРЮЛ data access, Yandex/Mail.ru deliverability, 152-ФЗ, RU payment methods |
| Global Reach | Coverage of non-Russian leads (Apollo, Clay enrichment depth) |
| AI Capability | Depth of AI-driven personalization (none / template → signal-aware → autonomous) |
| Deliverability | Inbox placement reliability across both Yandex/Mail.ru and Gmail/Outlook |
| Compliance | GDPR, 152-ФЗ, CAN-SPAM adherence; unsubscribe handling |
| Maintenance Burden | Ongoing operational overhead (inverted: low maintenance = high score) |

---

### Raw Scores

| Criterion | V1 | V2 | V3 | V4 | V5 | V6 | V7 | V8 | V9 | V10 |
|-----------|----|----|----|----|----|----|----|----|-----|-----|
| Automation Level | 4 | 6 | 5 | 8 | 9 | 9 | 9 | 8 | 10 | 9 |
| Cost Efficiency | 9 | 10 | 8 | 5 | 8 | 4 | 7 | 4 | 3 | 3 |
| Scalability | 3 | 4 | 4 | 8 | 7 | 7 | 10 | 7 | 9 | 9 |
| Ease of Setup | 10 | 7 | 10 | 5 | 4 | 2 | 1 | 2 | 6 | 2 |
| Russian Market | 10 | 6 | 10 | 2 | 5 | 3 | 6 | 5 | 1 | 9 |
| Global Reach | 2 | 6 | 1 | 9 | 7 | 8 | 8 | 8 | 9 | 9 |
| AI Capability | 1 | 4 | 1 | 7 | 9 | 9 | 9 | 7 | 10 | 8 |
| Deliverability | 8 | 5 | 9 | 7 | 6 | 6 | 7 | 7 | 7 | 9 |
| Compliance | 10 | 6 | 10 | 4 | 6 | 4 | 7 | 4 | 3 | 8 |
| Maintenance Burden | 9 | 7 | 9 | 5 | 5 | 4 | 5 | 3 | 7 | 3 |

---

### Weighted Scoring

**Weight rationale for B2B marketing analytics company:**

The company sells high-value B2B services (marketing analytics, attribution, strategic reports). Target buyers are CMOs, VP Marketing, Head of Analytics — busy decision-makers who respond to relevance, not volume. Russia is primary market; global is secondary but strategically important. The company has limited technical capacity (1–2 people). Key priorities: AI personalization quality, dual-market reach, automation depth (to minimize headcount), and compliance.

| Criterion | Weight | Rationale |
|-----------|--------|-----------|
| AI Capability | 15% | High-value offer requires genuine personalization to break through; template email will not work for $10K+ analytics contracts |
| Automation Level | 15% | Small team — cannot hand-hold every lead; automation is a force multiplier |
| Russian Market Support | 15% | Primary revenue market; ЕГРЮЛ access + Yandex/Mail.ru deliverability are non-negotiable |
| Global Reach | 12% | Secondary but growing priority; global market has higher ACV |
| Deliverability | 12% | Best email copy in spam = zero revenue; inbox placement is foundational |
| Cost Efficiency | 10% | Early-stage — budget is real constraint; inefficient spend destroys runway |
| Scalability | 8% | Current volume is 50–200/day; architecture must support 1,000+/day in 12 months |
| Compliance | 7% | 152-ФЗ is legally mandatory; GDPR needed for EU expansion |
| Ease of Setup | 4% | One-time cost — low priority vs. ongoing operational leverage |
| Maintenance Burden | 2% | Lower priority — team will learn the tools |
| **Total** | **100%** | |

### Weighted Scores

| Variant | V1 | V2 | V3 | V4 | V5 | V6 | V7 | V8 | V9 | V10 |
|---------|----|----|----|----|----|----|----|----|-----|-----|
| AI Cap (×0.15) | 0.15 | 0.60 | 0.15 | 1.05 | 1.35 | 1.35 | 1.35 | 1.05 | 1.50 | 1.20 |
| Automation (×0.15) | 0.60 | 0.90 | 0.75 | 1.20 | 1.35 | 1.35 | 1.35 | 1.20 | 1.50 | 1.35 |
| RU Market (×0.15) | 1.50 | 0.90 | 1.50 | 0.30 | 0.75 | 0.45 | 0.90 | 0.75 | 0.15 | 1.35 |
| Global Reach (×0.12) | 0.24 | 0.72 | 0.12 | 1.08 | 0.84 | 0.96 | 0.96 | 0.96 | 1.08 | 1.08 |
| Deliverability (×0.12) | 0.96 | 0.60 | 1.08 | 0.84 | 0.72 | 0.72 | 0.84 | 0.84 | 0.84 | 1.08 |
| Cost Eff. (×0.10) | 0.90 | 1.00 | 0.80 | 0.50 | 0.80 | 0.40 | 0.70 | 0.40 | 0.30 | 0.30 |
| Scalability (×0.08) | 0.24 | 0.32 | 0.32 | 0.64 | 0.56 | 0.56 | 0.80 | 0.56 | 0.72 | 0.72 |
| Compliance (×0.07) | 0.70 | 0.42 | 0.70 | 0.28 | 0.42 | 0.28 | 0.49 | 0.28 | 0.21 | 0.56 |
| Ease of Setup (×0.04) | 0.40 | 0.28 | 0.40 | 0.20 | 0.16 | 0.08 | 0.04 | 0.08 | 0.24 | 0.08 |
| Maintenance (×0.02) | 0.18 | 0.14 | 0.18 | 0.10 | 0.10 | 0.08 | 0.10 | 0.06 | 0.14 | 0.06 |
| **TOTAL** | **5.87** | **5.88** | **6.00** | **6.19** | **7.05** | **6.23** | **7.53** | **6.18** | **6.68** | **7.78** |

### Ranked Results

| Rank | Variant | Score | Type |
|------|---------|-------|------|
| 1 | **Variant 10: Hybrid Enterprise RU+Global** | **7.78** | SaaS + Orchestration |
| 2 | **Variant 7: Custom Code TypeScript** | **7.53** | Custom Code |
| 3 | **Variant 5: n8n Full AI Pipeline** | **7.05** | n8n-based |
| 4 | Variant 9: AI SDR Autonomous | 6.68 | SaaS AI SDR |
| 5 | Variant 6: Signal-Based Trigger Engine | 6.23 | Hybrid n8n |
| 6 | Variant 4: Apollo→Clay→Instantly | 6.19 | SaaS Stack |
| 7 | Variant 8: Omnichannel Orchestrator | 6.18 | Multi-channel |
| 8 | Variant 3: Trigga + Coldy RU | 6.00 | Russian SaaS |
| 9 | Variant 2: n8n Google Sheets | 5.88 | n8n-based |
| 10 | Variant 1: Minimal Russian Stack | 5.87 | Russian SaaS |

---

## Part 2: TOP 3 Selected Architectures

The three selected architectures meet the constraint of being **different in nature** and covering complementary approaches:

- **#1 (n8n-based):** Variant 5 — n8n Full AI Research Pipeline
- **#2 (Custom Code):** Variant 7 — Custom TypeScript Monorepo
- **#3 (Hybrid/SaaS):** Variant 10 — Hybrid Enterprise RU+Global

They are presented in recommended **implementation order**: start with #1 (weeks 1–6), grow into #3 (months 3–9), and optionally graduate to #2 (months 6+) for maximum long-term control.

---

## Architecture A: n8n Full AI Research Pipeline (Variant 5)

**Score: 7.05 | Type: n8n-based | Recommended Phase: Month 1–3**

### Why This Architecture Was Selected

Variant 5 is the optimal entry architecture for this company for five specific reasons:

1. **Best cost-to-automation ratio in the top 5.** At $260–350/month, it delivers 90% automation with genuine AI personalization — no other architecture in this price range approaches it. By comparison, Variant 4 costs $440–520 for comparable automation with less AI depth.

2. **Genuine personalization, not cosmetic templating.** The pipeline combines Apify LinkedIn scraping, Perplexity Sonar real-time web research, and Jina.ai website reading — then feeds all research context into Claude Sonnet for email generation. This produces 2–3x higher reply rates vs. template-based approaches (per Variant 5 research notes). For a marketing analytics company selling to CMOs, the email must reference something specific to their business — this architecture makes that automatic.

3. **Works for both markets.** Unlike Variant 3 (Russia-only) or Variant 4 (global-only), Variant 5 can be adapted for Russian leads by adjusting Claude's prompt to use Russian language, formal address style (Добрый день, Уважаемый), and sourcing leads from Контур.Компас + manual ЕГРЮЛ-based lists instead of Apollo.

4. **n8n gives full visibility and control.** Every step is visible in the n8n UI — no black-box SaaS decisions. When something breaks (and it will), the failure is visible and fixable. This is critical for a small team without dedicated DevOps.

5. **Proven workflow templates exist.** Research file 03 documents multiple production-grade n8n workflows for this exact pattern (templates 1.3, 1.4, 1.5 in 03-automation-templates.md), reducing setup time significantly. The Apollo + AI + Instantly.ai template (1.4) covers 70% of the required workflow out of the box.

**The one weakness** is Russian deliverability: Variant 5 does not have a native Yandex/Mail.ru warmup pool. This is solved by provisioning Yandex 360 mailboxes and using a standalone warmup service (Mailreach or Warmbox) rather than relying on Instantly's built-in warmup which is optimized for Gmail/Outlook.

### Detailed Implementation Plan

#### Phase 1: Infrastructure Setup (Week 1)

**Goal:** Email-sending-ready infrastructure before writing a single email.

1. Register 3 domains (1 Russian .ru domain + 2 .com domains for global reach)
   - Russian domain: matches your company brand, e.g., `analytics-outreach.ru`
   - Global domains: `yourcompany-growth.com`, `yourcompany-partners.com`
   - Registrars: Reg.ru for .ru, Namecheap for .com
2. Set up Cloudflare DNS for each domain
3. Configure SPF/DKIM/DMARC for all 3 domains:
   - SPF: `v=spf1 include:_spf.yandex.net include:_spf.google.com ~all`
   - DKIM: 2048-bit key; generate via Yandex 360 admin + Google Workspace admin
   - DMARC: `v=DMARC1; p=quarantine; rua=mailto:dmarc@yourdomain.ru`
4. Provision mailboxes:
   - Yandex 360 Business: 3 mailboxes on the .ru domain (₽300/mo total)
   - Google Workspace: 3 mailboxes on a .com domain ($18/mo total)
5. Start warmup immediately via Mailreach ($25/mailbox/mo × 6 = $150/mo — reduce to 2 after warmup period):
   - Target: 21-day warmup to 30 sends/day/mailbox
   - Monitor: MXToolbox blacklist check twice per week
6. Set up VPS: Hetzner CX21 (4 vCPU, 8GB RAM, €9/mo)
   - Install Docker + Docker Compose
   - Deploy n8n (official Docker image)
   - Deploy Supabase via Docker (or use Supabase.com free tier)

**Tools:** Reg.ru, Namecheap, Cloudflare (free DNS), Yandex 360 Business, Google Workspace, Mailreach, Hetzner, n8n Docker, Supabase

---

#### Phase 2: Lead Pipeline Setup (Week 2)

**Goal:** Functioning lead sourcing and storage pipeline.

1. Create Supabase `leads` table:
   ```sql
   CREATE TABLE leads (
     id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
     email TEXT UNIQUE NOT NULL,
     first_name TEXT,
     last_name TEXT,
     company TEXT NOT NULL,
     position TEXT,
     linkedin_url TEXT,
     website TEXT,
     industry TEXT,
     market TEXT CHECK (market IN ('ru', 'global')) DEFAULT 'global',
     status TEXT DEFAULT 'new',
     stage INTEGER DEFAULT 0,
     enrichment JSONB,
     generated_emails JSONB,
     next_send_at TIMESTAMPTZ,
     sent_at TIMESTAMPTZ,
     reply_intent TEXT,
     created_at TIMESTAMPTZ DEFAULT NOW()
   );
   ```
2. Set up Apollo.io Starter ($49/mo): configure ICP filters (global leads — marketing directors, CMO, VP Marketing, Head of Analytics at B2B SaaS/tech, 50–500 employees)
3. Set up Контур.Компас (for Russian leads): OKVED filter 73.11 (advertising), 73.20 (market research), 63.11 (data processing) + region filters
4. Export first batch of 100 global leads from Apollo → CSV → Supabase insert
5. Export first batch of 100 Russian leads from Контур.Компас → validate format → Supabase insert

---

#### Phase 3: Research + AI Writing Pipeline (Weeks 2–3)

**Goal:** n8n workflow that automatically enriches leads and writes AI emails.

Build n8n **Research Pipeline** (triggered per new lead or on-demand):

```
Supabase Trigger (new lead) 
  → Step 1: Apify LinkedIn Profile Scraper
     Actor: "apify/linkedin-profile-scraper" 
     Input: { startUrls: [{ url: lead.linkedin_url }] }
     Output: headline, experience, recent_posts, skills
  
  → Step 2: Perplexity Sonar API (HTTP Request node)
     POST https://api.perplexity.ai/chat/completions
     Query: "{company} marketing analytics strategy challenges news 2025 2026"
     Model: sonar (or sonar-pro for deeper research)
     Output: 3–5 concrete recent facts about company
  
  → Step 3: Jina.ai Reader API (HTTP Request node)  
     GET https://r.jina.ai/{company_website}
     Output: about page text, value proposition, key metrics
  
  → Step 4: Claude Sonnet via Anthropic API (HTTP Request node)
     POST https://api.anthropic.com/v1/messages
     Model: claude-sonnet-4-6
     System: "You are a B2B outreach specialist for a marketing analytics company.
              Write a cold email. Rules: under 80 words. Single CTA.
              Reference ONE specific fact from the research context.
              PAS framework: Pain → Agitate → Solve.
              Subject: under 7 words, no questions."
     User: {full research context + lead data}
     Output: JSON { "subject": "...", "body": "..." }
  
  → Step 5: Quality Gate (n8n IF node)
     Check: word_count < 100 AND no_spam_words AND research_fact_present
     Pass → UPDATE Supabase: enrichment={...}, generated_emails=[email1], status='ready'
     Fail → Retry with stricter prompt (max 2 retries) → mark status='needs_review'
```

**For Russian leads:** add market-specific Claude prompt instruction:
```
"Write in Russian. Use formal address: Добрый день, {first_name}!
 Use тезисный style. Avoid aggressive American sales language.
 CTA: предложите 15-минутный звонок, not 'book a demo'."
```

---

#### Phase 4: Sending Pipeline (Week 3)

**Goal:** Automated sending of emails from Supabase queue.

Build n8n **Sending Pipeline** (scheduled trigger, Monday–Friday 8:30 AM):

```
Schedule Trigger (weekdays 8:30 AM)
  → Supabase query: SELECT * FROM leads 
                    WHERE status='ready' 
                    AND next_send_at <= NOW() 
                    LIMIT 30
  
  → ZeroBounce API verification (HTTP Request node)
     POST https://api.zerobounce.net/v2/validate
     Skip if already verified in enrichment
  
  → IF valid → continue; IF invalid → UPDATE status='invalid'
  
  → Wait Node (random: 60–180 seconds — human-like delay)
  
  → SMTP Send (n8n SMTP node)
     Mailbox rotation: IF market='ru' → Yandex 360 mailboxes
                       IF market='global' → Google Workspace mailboxes
     Track: sent_at, which mailbox used
  
  → Supabase UPDATE: 
     stage++, last_sent_at=NOW(), next_send_at=NOW()+interval '3 days'
     IF stage=1 → next_send_at += 3 days
     IF stage=2 → next_send_at += 4 days  
     IF stage=3 → next_send_at += 7 days
     IF stage=4 → status='finished'
```

**Daily sending limits:** Max 30 total emails/day/mailbox (including warmup). With 6 mailboxes: 180 emails/day capacity.

---

#### Phase 5: Reply Monitor + Alert System (Week 4)

**Goal:** Instant notification on hot leads; automatic sequence stopping.

Build n8n **Reply Monitor** (runs every 15 minutes):

```
Schedule Trigger (every 15 min)
  → IMAP Monitor Node: check all 6 mailboxes
  
  → For each new email in inbox:
     Match to lead by From address → Supabase lookup
     
     → Claude Sonnet classification:
        "Classify this reply: interested / not_interested / question / 
         wrong_person / unsubscribe / out_of_office / auto_reply"
     
     → UPDATE leads: status='replied', reply_intent={classification}
     
     → Route by intent:
        interested → Telegram Bot alert (immediate):
                     "HOT LEAD: {name} at {company} replied!
                      Reply: {reply_excerpt}
                      Lead profile: {enrichment summary}"
                     → HubSpot contact creation (REST API)
        
        unsubscribe → UPDATE status='unsubscribed'
                      → add to suppression_list table
        
        question → Claude generates draft reply → saves to Notion
                   → Telegram alert with draft for human review
        
        out_of_office → UPDATE next_send_at += 7 days (delay sequence)
```

---

#### Phase 6: Monitoring Dashboard (Week 4–5)

A minimal Supabase-based analytics view (no extra tools needed):

```sql
-- Campaign performance view
SELECT 
  market,
  COUNT(*) FILTER (WHERE status != 'new') AS total_contacted,
  COUNT(*) FILTER (WHERE status = 'replied') AS total_replies,
  ROUND(COUNT(*) FILTER (WHERE status = 'replied')::numeric / 
        NULLIF(COUNT(*) FILTER (WHERE status != 'new'), 0) * 100, 1) AS reply_rate_pct,
  COUNT(*) FILTER (WHERE reply_intent = 'interested') AS hot_leads,
  AVG(stage) AS avg_touches_to_reply
FROM leads
GROUP BY market;
```

Access via Supabase Studio UI or connect to Grafana (Postgres datasource, free).

---

### Specific Tools and Libraries

| Component | Tool | Version / Plan | Cost |
|-----------|------|---------------|------|
| Orchestration | n8n (self-hosted Docker) | Latest stable | €0 (on own VPS) |
| VPS | Hetzner CX21 | 4 vCPU 8GB | €9/mo |
| Database | Supabase | Free tier (500MB) or Pro | $0–25/mo |
| LinkedIn scraping | Apify `apify/linkedin-profile-scraper` | Pay-per-run ~$49/mo | $49/mo |
| Web research | Perplexity Sonar API | Pro $20/mo (1K requests) | $20/mo |
| Website reading | Jina.ai Reader API | Free (moderate usage) | $0 |
| AI writing | Anthropic Claude Sonnet `claude-sonnet-4-6` | API pay-per-use | ~$45/mo (1K leads) |
| Email verification | ZeroBounce | PAYG $0.008/email | ~$8–15/mo |
| SMTP (RU) | Yandex 360 Business | 3 mailboxes | ₽450/mo (~$5) |
| SMTP (Global) | Google Workspace | 3 mailboxes | $18/mo |
| Warmup | Mailreach | $25/inbox/mo (reduce after 21d) | $50–150/mo |
| Lead source (Global) | Apollo.io Starter | $49/mo | $49/mo |
| Lead source (RU) | Контур.Компас | Monthly subscription | ~₽3,000/mo |
| Domains | Namecheap + Reg.ru | 3 domains | ~$5–8/mo |
| Notifications | Telegram Bot API | Free | $0 |
| CRM | HubSpot Free | Free tier | $0 |
| **Total** | | | **~$280–380/mo** |

---

### Estimated Timeline

| Week | Milestone |
|------|-----------|
| 1 | Domains registered, DNS configured, mailboxes provisioned, warmup started, VPS + n8n + Supabase deployed |
| 2 | Lead pipeline running; first 200 leads in Supabase (100 RU + 100 Global); Apollo and Kontур connected |
| 3 | Research + AI writing pipeline live; first 20 leads enriched and emails generated; quality review |
| 4 | Sending pipeline live; first 30 emails sent; reply monitor live; Telegram alerts tested |
| 5 | Full campaign running at 60–100 emails/day; first replies analyzed |
| 6 | Scale to 150–180 emails/day; A/B test subject lines (2 variants, 100 emails each) |

**Total time to first email:** 3–4 weeks (including warmup)  
**Time to optimized operation:** 6–8 weeks

---

### Risk Assessment

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|------------|
| Apify LinkedIn scraping blocked | Medium | High | Pre-scrape profiles in batches; use rotating proxies (Apify built-in); have manual enrichment as fallback; Apollo provides LinkedIn URL without scraping |
| Yandex/Mail.ru deliverability issues | Low | High | Warmup to 30 sends/day (not 50); maintain bounce < 1%; use RU-language copy; test weekly with mail-tester.com |
| Perplexity API quality for Russian companies | Medium | Medium | For RU market, substitute Perplexity with Google News RSS + Habr RSS via n8n HTTP node (free); keep Perplexity for global |
| n8n workflow errors at scale | Medium | Low | n8n error workflow: catch errors → Telegram alert; Supabase status='error' for failed leads; retry logic with exponential backoff |
| Claude generating low-quality emails | Low | Medium | Quality gate catches most failures; maintain a test set of 10 sample leads; run monthly prompt quality audit |

---

## Architecture B: Custom TypeScript Monorepo (Variant 7)

**Score: 7.53 | Type: Custom Code | Recommended Phase: Month 6+ or parallel development**

### Why This Architecture Was Selected

Variant 7 scores highest among individual architectures (7.53) due to its superior scalability and long-term cost efficiency. It was selected as the custom code option because:

1. **Maximum control and zero vendor lock-in.** Every component is owned. As the business scales to 5,000+ emails/day, SaaS per-seat costs become prohibitive. Variant 7's cost is essentially flat beyond infrastructure — no per-seat fees, no Clay API credits, no Instantly plan upgrades.

2. **Custom analytics unavailable in any SaaS.** A marketing analytics company should have the deepest possible analytics on their own outreach. Custom PostgreSQL schemas enable cohort analysis, attribution modeling, and A/B testing at a granularity no SaaS dashboard provides.

3. **Russian-specific logic is programmable.** 152-ФЗ audit trail (who was contacted, when, unsubscribe record) can be built into the state machine. ЕГРЮЛ INN validation, Yandex/Mail.ru-specific bounce code handling, and Russian spam word filtering are all implementable in TypeScript with full control.

4. **BullMQ + Redis enables enterprise-grade rate control.** The n8n-based approach handles rate limiting through Wait nodes and Schedule Triggers — workable but fragile. BullMQ provides production-grade queuing with retry logic, dead-letter queues, priority lanes, and per-mailbox concurrency controls that survive process crashes.

5. **The foundation for a product.** If the company later wants to offer outreach automation as a service (which fits the marketing analytics positioning), the custom codebase becomes a product. Variant 5 (n8n) does not.

**The main constraint** is development time: 40–80 hours to build the initial version. This is why it is positioned as Phase 2 (parallel development starting month 3, production deployment month 6) — use Architecture A to generate revenue while building Architecture B.

### Detailed Implementation Plan

#### Phase 1: Monorepo Scaffold and Core Services (Weeks 1–3, 40–60h total)

**Repository structure:**
```
cold-email-engine/
├── packages/
│   ├── db/              # Prisma schema, migrations, query helpers
│   ├── queue/           # BullMQ setup, worker factory, rate limiter
│   ├── lead-ingestion/  # CSV/API import, validation, dedup
│   ├── enrichment/      # Hunter, Apollo, Jina, Perplexity clients
│   ├── ai-writer/       # Anthropic SDK, prompt library, quality gate
│   ├── email-sender/    # Nodemailer pool, Resend fallback, DKIM
│   ├── sequence-engine/ # State machine, cron scheduler
│   ├── reply-monitor/   # Gmail API push, IMAP fallback, classifier
│   ├── analytics/       # PostgreSQL aggregations, metrics API
│   └── api/             # Hono HTTP server, webhooks, admin UI
├── infra/
│   ├── docker-compose.yml
│   └── migrations/
└── package.json         # pnpm workspace
```

**Week 1 — Core infrastructure:**
- pnpm workspace setup with TypeScript 5.x, ESLint, Prettier
- `packages/db`: Prisma with PostgreSQL schema (leads, sends, replies, suppression_list, analytics_events)
- `packages/queue`: BullMQ v5 with Redis; define job types: `enrich`, `write`, `send`, `monitor`
- Docker Compose: PostgreSQL 16 + Redis 7 + app services

**Week 2 — Lead ingestion + enrichment:**
- `packages/lead-ingestion`: CSV parser (papaparse), email syntax validator (validator.js), ZeroBounce integration, dedup by email hash
- `packages/enrichment`: Hunter.io domain search client, Apollo People API client, Jina.ai reader (fetch-based), Perplexity Sonar client; parallel enrichment with Promise.allSettled (never let one API failure block others)
- BullMQ enrichment worker: concurrency=3, retry with exponential backoff

**Week 3 — AI writer + sequence engine:**
- `packages/ai-writer`: Anthropic SDK integration, prompt library (RU prompt / Global prompt), batch generation (all 4 email steps upfront), quality gate (word count, spam word regex, research fact detection)
- `packages/sequence-engine`: state machine (PENDING → SENT_1 → SENT_2 → SENT_3 → SENT_4 → REPLIED/BOUNCED/UNSUBSCRIBED/FINISHED), cron scheduler (node-cron)

#### Phase 2: Email Sending and Reply Monitoring (Weeks 4–5, 20–30h)

**Week 4 — Email sender:**
- `packages/email-sender`:
  - Nodemailer connection pool: 6 SMTP transports (3 Yandex 360 + 3 Google Workspace)
  - Mailbox rotation: round-robin with daily limit guard (max 30 sends/mailbox/day tracked in Redis)
  - Rate limiting: BullMQ limiter — 1 job every 45–180 seconds (random jitter via `Math.random() * 135000 + 45000`)
  - DKIM: built into Nodemailer transport config (`dkim: { domainName, keySelector, privateKey }`)
  - Bounce handling: parse DSN bounce codes (4xx = soft, 5xx = hard); hard bounce → state=BOUNCED + suppression list
  - Resend SDK as fallback transport for when SMTP fails

**Week 5 — Reply monitor:**
- `packages/reply-monitor`:
  - Gmail API (push notifications via Cloud Pub/Sub) for Google Workspace mailboxes — zero polling latency
  - IMAP (node-imap) for Yandex 360 mailboxes (Gmail API not available)
  - Thread matching: match `From` address to lead email; match `In-Reply-To` header to sent message ID
  - Claude Sonnet reply classifier: interested / not_interested / question / wrong_person / unsubscribe / out_of_office
  - Routing: interested → Telegram Bot API + HubSpot `@hubspot/api-client` REST; unsubscribe → suppression table

#### Phase 3: Analytics API and Admin Interface (Week 6, 10–15h)

- `packages/analytics`: Hono HTTP server with routes:
  - `GET /campaigns`: reply rate, bounce rate, cost per reply by campaign and date range
  - `GET /deliverability`: per-domain inbox placement stats (integrate with GlockApps API)
  - `GET /cohorts`: performance by lead batch, source, industry
  - `GET /sequences`: which email step gets the most replies (step analysis)
- Optional lightweight admin: React + Shadcn (or Grafana with Postgres datasource — zero dev time)

#### Phase 4: Russian-Specific Extensions (Week 7, 8–10h)

- ЕГРЮЛ INN validator: check INN format (10 or 12 digits + checksum algorithm)
- 152-ФЗ audit table: log every contact, every send, every unsubscribe with timestamp and actor
- Russian spam word filter: maintain a `.txt` list of banned terms for Russian B2B email (specific to Mail.ru spam filters)
- Yandex bounce code mapping: Yandex uses non-standard SMTP codes — map them to internal statuses

---

### Specific Tools and Libraries

| Component | Library / Tool | Version | Source |
|-----------|---------------|---------|--------|
| Runtime | Node.js | 22 LTS | nodejs.org |
| Language | TypeScript | 5.x | npmjs.com |
| Package manager | pnpm | 9.x | pnpm.io |
| HTTP framework | Hono | 4.x | hono.dev |
| ORM | Prisma | 6.x | prisma.io |
| Queue | BullMQ | 5.x | bullmq.io |
| In-memory store | Redis | 7 (Docker) | redis.io |
| Email SMTP | nodemailer | 6.x | nodemailer.com |
| Email API fallback | resend | 6.x (`resend` npm) | resend.com |
| AI writing | @anthropic-ai/sdk | latest | npmjs.com |
| AI model | claude-sonnet-4-6 | current | Anthropic API |
| Enrichment — email find | Hunter.io REST API | v2 | hunter.io |
| Enrichment — firmographics | Apollo.io API | v1 | apollo.io |
| Enrichment — web read | Jina.ai Reader | Free API | jina.ai |
| Enrichment — web research | Perplexity Sonar | API | perplexity.ai |
| Email verification | ZeroBounce | Node SDK | zerobounce.net |
| Email validation | validator.js | 13.x | npm |
| Gmail push | googleapis | latest (`google-auth-library`) | npm |
| IMAP (Yandex) | node-imap | 0.9.x | npm |
| Scheduler | node-cron | 3.x | npm |
| CRM | @hubspot/api-client | latest | npm |
| Database | PostgreSQL | 16 (Docker) | postgresql.org |
| Analytics dashboard | Grafana (optional) | 10.x | grafana.com |
| Infrastructure | Hetzner CX21 | €9/mo | hetzner.com |
| Deliverability test | GlockApps | $79/mo Starter | glockapps.com |

---

### Estimated Timeline

| Phase | Duration | Deliverable |
|-------|----------|-------------|
| Monorepo scaffold + core services | Weeks 1–3 | Lead ingestion, enrichment, AI writer working in isolation |
| Email sender + reply monitor | Weeks 4–5 | End-to-end email flow functional (test campaign 10 leads) |
| Analytics API + admin | Week 6 | Campaign metrics dashboard live |
| Russian extensions | Week 7 | 152-ФЗ audit trail, ЕГРЮЛ validator, RU spam filter |
| Load testing + production deploy | Week 8 | 200 emails/day proven, ready to scale |

**Total development time:** 80–100 hours (6–8 weeks for 1 developer, ~10–15h/week)  
**First production email:** Week 5  
**Parallel operation:** Run Architecture A (n8n) throughout Architecture B development; cut over when stable

---

### Risk Assessment

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|------------|
| Development time underestimated | High | Medium | Implement in phases; Architecture A covers production while B is built; do not wait for perfection |
| Gmail API OAuth setup complexity | Medium | Medium | Use service account + domain-wide delegation; Google Workspace admin docs cover this well |
| BullMQ Redis failure | Low | High | Redis persistence: `appendonly yes`; BullMQ job retry with 3 attempts; dead-letter queue alerting |
| SMTP pool rotation bugs causing over-sending | Medium | High | Redis counter per mailbox per day; reset at midnight; hard guard in send worker (if counter ≥ 30, skip mailbox) |
| Nodemailer DKIM misconfiguration | Low | High | Test DKIM signing with mail-tester.com before first campaign; automated DKIM check on startup |
| Russian deliverability without native warmup | Medium | High | Use Mailreach ($25/mailbox/mo) for all 3 Yandex mailboxes; do not use Warmbox (no RU inbox network documented) |

---

## Architecture C: Hybrid Enterprise RU+Global (Variant 10)

**Score: 7.78 (highest overall) | Type: Hybrid SaaS + n8n Orchestration | Recommended Phase: Month 3–9**

### Why This Architecture Was Selected

Variant 10 is the highest-scoring architecture overall (7.78) and the explicit target architecture for this company as stated in the research context. It was selected as the hybrid/SaaS option because:

1. **The only architecture that fully serves both markets simultaneously.** Russia and global markets have fundamentally incompatible tooling requirements: Russian market needs Yandex 360 + Coldy + ЕГРЮЛ data; global market needs Apollo + Clay + Instantly. Variant 10 runs both pipelines in parallel with unified orchestration (n8n) and unified analytics (Supabase). No other variant achieves this without compromise.

2. **Best deliverability score (9/10).** The Russian pipeline uses Coldy.ai's native Yandex/Mail.ru warmup pool — the best available option for Russian inbox placement. The global pipeline uses Instantly.ai with its 4.2M+ inbox warmup network. Each market gets the optimal infrastructure.

3. **Modular upgrade path.** Each pipeline can be upgraded independently. Start with basic RU pipeline (Variant 3) + basic global pipeline (Variant 4), then add Clay enrichment to global, then add Claude AI personalization to both, then add signal-based triggering (elements of Variant 6) as an overlay. Architecture A (n8n Full AI) is effectively an intermediate step on the path to Architecture C.

4. **Unified analytics creates competitive intelligence.** Running both markets in parallel with a unified Supabase events table enables direct comparison: which market responds better to which messages, which industry segments are hottest, what cost-per-meeting looks like per market. For a marketing analytics company, this data is both operationally valuable and a proof point for the product.

5. **Claude AI writing layer is market-aware.** The shared Claude Sonnet layer with market-specific prompts (Russian formal style vs. English AIDA framework) means prompt improvements immediately benefit both markets. This is the highest-leverage single improvement possible in the architecture.

**The main constraint** is cost ($770–950/mo) and complexity (two parallel stacks). This is why it is positioned as Phase 2 (implement after Architecture A proves the channel in months 1–3). The revenue from Architecture A's results should fund Architecture C's cost.

### Detailed Implementation Plan

#### Phase 1: Russian Pipeline (Weeks 1–3)

This pipeline is built first because Russia is the primary market and requires more careful compliance management.

**Week 1 — Russian infrastructure:**
1. Trigga.ru account: subscribe to Business plan (₽4,990/mo for 5K contacts with enrichment)
   - Define ICP filters: OKVED 73.11 + 73.20 + 63.11, revenue ₽50M+, Moscow/SPb/Kazan geography, company age 3+ years
   - Pull first 200 contacts: director name, email, INN, company
2. Coldy.ai account setup:
   - Connect 6 Yandex 360 mailboxes (3 .ru domains, 2 mailboxes each)
   - Enable warmup: Coldy's RU inbox network (native Yandex/Mail.ru warmup)
   - Create 3-email sequence template (Russian language) with personalization tokens: `{first_name}`, `{company}`, `{company_pain}`, `{icebreaker}`
3. AmoCRM basic setup: pipeline stages (New Lead → Replied → Qualified → Demo → Proposal → Won/Lost)
4. ZeroBounce PAYG setup for pre-verification before Coldy import

**Week 2 — Russian AI personalization layer:**
- n8n workflow: **RU Enrichment + Writing**
  ```
  Supabase RU leads table (status=new)
    → Контур.Компас data append (API or CSV merge)
    → Claude Sonnet (RU prompt):
       "Ты — B2B-специалист по аутричу. Напиши холодное письмо для {name} ({position}) 
        в {company} (ОКВЭД: {okved}, оборот: {revenue}).
        Мы: компания по маркетинговой аналитике — помогаем B2B-компаниям точно измерять 
        ROI маркетинговых вложений.
        Формат: Добрый день, {name}! 
        Структура: проблема отрасли → наше решение → результат (цифра) → CTA (15 мин звонок)
        Лимит: 70 слов. Без маркетинговых клише."
    → Quality gate: word count < 90, no banned words
    → Save to Supabase: generated_ru_email
    → Export to Coldy.ai via API (or CSV upload)
  ```
- AmoCRM integration: n8n workflow monitors Coldy webhook → creates AmoCRM lead on positive reply

**Week 3 — Russian pipeline testing:**
- Soft launch: 30 emails/day across 6 mailboxes (warmup still running in background)
- Monitor: Coldy dashboard (open rate, reply rate, bounce rate)
- Deliverability check: mail-tester.com score ≥ 9/10 before full launch
- First replies: route to AmoCRM; human responds manually

---

#### Phase 2: Global Pipeline (Weeks 4–6)

**Week 4 — Global infrastructure:**
1. Apollo.io Pro ($99/mo): ICP filter configuration
   - Target: CMO, VP Marketing, Head of Marketing Analytics, Director of Growth
   - Company: B2B SaaS/Tech, 50–500 employees, US/EU/UK
   - Signals: "marketing analytics" in tech stack OR HubSpot + Google Analytics user
   - Pull first batch: 200 leads with email + LinkedIn URL
2. Clay.com Launch ($185/mo): table setup
   - Import Apollo CSV → Clay table
   - Configure waterfall enrichment: Hunter → Findymail → Apollo verify → ZeroBounce
   - Configure Claygent AI research: website scraper → LinkedIn post reader → news search
   - Output fields: `icebreaker`, `company_pain`, `trigger_event`, `relevant_stat`
3. Instantly.ai Growth ($37/mo → upgrade to Hypergrowth $97/mo at scale):
   - Connect 10 Google Workspace mailboxes (2 .com domains, 5 per domain)
   - Enable Instantly warmup (built-in, 4.2M inbox network)
   - Create master campaign template with Clay personalization merge tags

**Week 5 — Global AI layer + n8n glue:**
- Clay webhook → n8n:
  ```
  Clay table row complete (all enrichment done)
    → n8n receives webhook
    → IF email_valid (ZeroBounce score ≥ 6) → continue
    → Claude Sonnet (EN prompt):
       "You are a B2B sales specialist. Write a cold email to {name} ({title}) at {company}.
        Context from research: {claygent_output}
        Our service: marketing analytics and attribution. 
        Proof: typical result is 30% CAC reduction in 90 days for our clients.
        Framework: AIDA. Under 80 words. CTA: request for 15-min call.
        Subject: under 7 words."
    → Instantly.ai API: POST /leads (add lead with personalized first message)
  ```
- Instantly reply monitor (n8n polls Instantly API every 5 min):
  ```
  IF reply detected:
    → Claude classify: interested / not_interested / question / unsubscribe
    → interested → HubSpot contact create + deal create (stage: SDR Qualified)
    → Telegram alert: hot lead notification with full context
  ```

**Week 6 — Unified analytics:**
- Supabase `outreach_events` unified table:
  ```sql
  CREATE TABLE outreach_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    lead_email TEXT NOT NULL,
    market TEXT CHECK (market IN ('ru', 'global')),
    event_type TEXT, -- sent, opened, replied, bounced, unsubscribed
    pipeline TEXT,   -- coldy, instantly
    campaign_id TEXT,
    metadata JSONB,
    occurred_at TIMESTAMPTZ DEFAULT NOW()
  );
  ```
- n8n webhooks: Coldy API → Supabase insert; Instantly API → Supabase insert
- Weekly automated report (n8n cron, Friday 17:00):
  ```
  Supabase query (weekly metrics by market)
    → Claude Sonnet: generate bilingual summary report
       "RU pipeline: {ru_stats}. Global pipeline: {global_stats}.
        Write a 200-word executive summary comparing performance.
        Highlight: best-performing segment, worst-performing segment, recommended action."
    → Telegram: send report to ops channel
  ```

---

#### Phase 3: Signal-Based Overlay (Months 5–7, optional enhancement)

This phase adds signal-based triggering (elements of Variant 6) as an enhancement to the global pipeline:

- **HH.ru vacancy scraper (n8n + Apify):** detect companies hiring "marketing analyst" / "growth analyst" → trigger personalized email referencing the hire
- **LinkedIn post monitor (Apify LinkedIn scraper):** watch for posts from target companies mentioning "attribution" / "ROAS" / "marketing spend" → send within 72h of post (per research: trigger-event personalization achieves 54.7% open rates)
- **RSS feeds:** vc.ru, Habr, TechCrunch — parse for company mentions in watchlist → trigger outreach
- These signals add to the standard pipeline as priority leads, not replacements

---

### Specific Tools and Libraries

**Russian Pipeline:**

| Component | Tool | Plan | Cost |
|-----------|------|------|------|
| Lead source | Trigga.ru | Business | ₽4,990/mo |
| Sending platform | Coldy.ai | Pro | ₽5,900/mo |
| SMTP (RU) | Yandex 360 Business | 6 mailboxes | ₽900/mo |
| CRM | AmoCRM | Base | ₽4,000/mo |
| Verification | ZeroBounce | PAYG | ~₽2,000/mo |
| Domains (.ru) | Reg.ru | 3 domains | ₽600/mo |

**Global Pipeline:**

| Component | Tool | Plan | Cost |
|-----------|------|------|------|
| Lead source | Apollo.io | Pro $99/mo | $99/mo |
| Enrichment + AI research | Clay.com | Launch $185/mo | $185/mo |
| Sending platform | Instantly.ai | Hypergrowth $97/mo | $97/mo |
| CRM | HubSpot | Free → Starter $15/mo | $0–15/mo |
| Deliverability testing | GlockApps | Starter $79/mo | $79/mo |
| Domains (.com) | Namecheap | 2 domains | $3/mo |

**Shared Layer:**

| Component | Tool | Plan | Cost |
|-----------|------|------|------|
| Orchestration | n8n self-hosted | Hetzner CX31 €16/mo | €16/mo |
| AI writing | Claude Sonnet `claude-sonnet-4-6` | Anthropic API | ~$60/mo |
| Web research | Perplexity Sonar API | Pro $20/mo | $20/mo |
| Analytics database | Supabase | Pro $25/mo | $25/mo |
| Notifications | Telegram Bot API | Free | $0 |
| **Total** | | | **~$800–950/mo** |

---

### Estimated Timeline

| Month | Milestone |
|-------|-----------|
| Month 1, Weeks 1–3 | Russian pipeline live: Trigga → Coldy → AmoCRM; 100 emails/day RU |
| Month 1, Weeks 4–6 | Global pipeline live: Apollo → Clay → Instantly; 100 emails/day Global |
| Month 2 | Unified analytics running; first weekly automated reports; first A/B tests on subject lines |
| Month 3 | Scale: 200 emails/day RU + 150 emails/day Global; first cohort analysis; ICP refinement |
| Month 4–5 | Signal-based overlay for global pipeline: HH.ru + LinkedIn signals |
| Month 6+ | Scale to 400+ emails/day total; consider Architecture B (custom code) for cost efficiency |

**Total investment to full operation:** 6 weeks  
**Break-even estimate:** 1–2 closed deals (assuming $5K–20K ACV for marketing analytics services)

---

### Risk Assessment

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|------------|
| Clay.com cost escalation | Medium | Medium | Clay credits: 15K/mo on Launch; 1 credit ≈ 1 Claygent action; monitor credit burn; waterfall only triggers on misses |
| Russian card payment for global tools | Medium | High | Use Revolut Business or WISE virtual card; Apollo, Clay, Instantly all accept these; GlockApps is US-only — use virtual card |
| Two CRMs creating data fragmentation | Medium | Medium | Unified Supabase events table is source of truth; CRMs are action layers only; do not create manual records in both |
| Coldy.ai API availability for n8n webhook | Low | Low | Coldy has native AmoCRM integration; use that directly; CSV export as backup |
| Instantly.ai deliverability issues | Low | Medium | GlockApps weekly test; maintain sending ≤ 30/mailbox/day; Instantly warmup covers the rest |
| LinkedIn automation risk (Apify in signal overlay) | Low | Low | Signal overlay is read-only (scraping posts, not sending); no LinkedIn account risk |

---

## Part 3: Implementation Roadmap — All 3 Architectures

### Recommended Sequencing

```
Month 1–2: Architecture A (n8n Full AI Pipeline)
  Purpose: Validate ICP and offer with minimal investment
  Target: 100–180 emails/day; both markets; prove reply rate > 3%
  Investment: ~$300/mo

Month 3: Decision Gate
  IF reply rate > 3% AND > 2 qualified leads → proceed to Architecture C
  IF reply rate < 3% → debug ICP/offer first (do not scale a broken message)

Month 3–6: Architecture C (Hybrid Enterprise)
  Purpose: Scale both markets simultaneously; optimize by market
  Target: 300–400 emails/day; 5% reply rate target
  Investment: ~$850/mo

Month 6+ (parallel): Architecture B (Custom TypeScript)
  Purpose: Build owned infrastructure for long-term cost efficiency + product potential
  Target: Replace Architecture A; eventually reduce Architecture C SaaS spend
  Development: 80–100 hours over 2–3 months
  Investment: $240–350/mo at scale (vs $850 SaaS)
```

### Key Metrics to Track Across All Architectures

| Metric | Minimum Acceptable | Target |
|--------|-------------------|--------|
| Reply rate (all emails sent) | 3% | 8–12% |
| Positive reply rate (of all replies) | 30% | 50% |
| Bounce rate | < 2% | < 0.5% |
| Inbox placement (Gmail) | > 80% | > 95% |
| Inbox placement (Yandex/Mail.ru) | > 75% | > 90% |
| Cost per positive reply | < $50 | < $15 |
| Cost per qualified meeting | < $500 | < $150 |
| Time from send to reply detection | < 30 min | < 5 min |

### Architecture Comparison Summary

| Criterion | A: n8n Full AI | B: Custom Code | C: Hybrid Enterprise |
|-----------|---------------|----------------|---------------------|
| Type | n8n-based | Custom Code | Hybrid/SaaS |
| Monthly Cost | $280–380 | $240–350 | $800–950 |
| Setup Time | 3–4 weeks | 6–8 weeks (dev) | 6 weeks |
| Automation % | 90% | 95% | 90% |
| AI Depth | High | High | High |
| RU Market | Good | Good | Excellent |
| Global Market | Good | Good | Excellent |
| Deliverability | Good | Good | Excellent |
| Scalability | Medium | Very High | High |
| Maintenance | Medium | Medium | High |
| Vendor Lock-in | Low | None | High |
| Development Required | Low | Very High | Low |
| Recommended Phase | Month 1–3 | Month 6+ | Month 3–9 |

---

## Appendix: Key Architecture Principles (Apply to All Three)

From research file 05 and validated by guides in file 04:

1. **Deliverability first.** No emails until SPF/DKIM/DMARC are configured and warmup is running. Bounce rate > 2% = stop immediately and fix infrastructure.

2. **50 emails/day/mailbox maximum** (conservative: use 30 for RU market). Infrastructure sizing: 1 domain per 2–3 mailboxes.

3. **Verify before sending.** ZeroBounce before every campaign batch. Target: 95%+ verified rate. Never bulk-send to catch-all addresses.

4. **Under 80 words per email.** Single CTA per email. Emails under 80 words consistently outperform longer ones in 2025–2026 data (Instantly.ai Benchmark Report).

5. **Follow-ups generate 55% of all replies.** Never skip them. Sequence: Day 0, Day 3, Day 7, Day 14 (4 touches). Stop on any reply.

6. **Reply rate is the only metric that matters.** Open rate is distorted by tracking pixels (which also hurt deliverability). Focus: reply rate → qualified meetings → revenue.

7. **A/B test one variable at a time.** Minimum 200 emails per variant. Wait 5–7 business days. Test order: subject line → opening line → CTA → sequence structure.

8. **Suppression list is mandatory.** All unsubscribes removed within 24 hours. Russian law (152-ФЗ): one-click unsubscribe required. Add unsubscribed emails to a global DNC list across all campaigns.

9. **Quality gate on every generated email.** Word count check. Spam word filter. Research fact present (not template). Regenerate if failing — do not send garbage.

10. **Monday + Wednesday = highest-performing cadence.** Per MarketingProfs guide (file 04): Monday launch + Wednesday follow-up consistently outperforms other day combinations in 2025–2026 data.
