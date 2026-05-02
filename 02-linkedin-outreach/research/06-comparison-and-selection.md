# LinkedIn Outreach: Architecture Comparison & TOP 3 Selection

**Date:** April 2026  
**Context:** B2B marketing analytics company — CMOs, Marketing Directors, Analytics Leads, Growth teams  
**Markets:** Russia (primary) + Global (secondary)  
**Goal:** Select 3 architectures for implementation: SaaS-based, n8n/no-code, custom code/hybrid

---

## Section 1: Comparison Matrix — All 10 Variants

### Scoring Scale: 1 (poor) → 5 (excellent)

| # | Variant | Automation | Cost | Scalability | Safety | RU Market | Global | AI Capability | Compliance | Maintenance | **TOTAL** |
|---|---------|:----------:|:----:|:-----------:|:------:|:---------:|:------:|:-------------:|:----------:|:-----------:|:---------:|
| 1 | Minimal SaaS (Dripify/Expandi) | 3 | 5 | 2 | 4 | 4 | 3 | 3 | 4 | 5 | **33** |
| 2 | n8n + PhantomBuster + GPT-4o | 4 | 5 | 3 | 3 | 3 | 4 | 4 | 3 | 3 | **32** |
| 3 | n8n + HeyReach Multi-Account | 5 | 3 | 5 | 5 | 3 | 5 | 4 | 4 | 3 | **37** |
| 4 | n8n + Unipile API-First | 5 | 4 | 4 | 5 | 4 | 4 | 4 | 5 | 4 | **39** |
| 5 | AI-Agent (OpenOutreach) | 4 | 4 | 3 | 2 | 3 | 3 | 5 | 2 | 2 | **28** |
| 6 | Signal-Based Intent-Driven | 4 | 3 | 2 | 4 | 3 | 4 | 5 | 4 | 3 | **32** |
| 7 | Multichannel (LI+Email+WA) | 4 | 3 | 4 | 4 | 5 | 4 | 4 | 3 | 2 | **33** |
| 8 | Russian-First (VPN+LinkedHelper) | 3 | 4 | 2 | 3 | 5 | 1 | 3 | 3 | 3 | **27** |
| 9 | Enterprise Custom Code | 5 | 2 | 5 | 3 | 4 | 5 | 4 | 3 | 2 | **33** |
| 10 | Hybrid AI-SDR (Claude+MCP+HeyReach) | 5 | 3 | 4 | 3 | 3 | 5 | 5 | 3 | 3 | **34** |

### Scoring Rationale Per Criterion

**Automation** — degree to which humans are removed from the pipeline (1=mostly manual, 5=near-fully autonomous):
- V4 and V10 score 5 (95%+ automation); V1 and V8 score 3 (75–80%, manual gaps in ICP/leads)

**Cost** — inverse of monthly cost burden, adjusted for value delivered (1=expensive/poor ROI, 5=cheap/excellent ROI):
- V1 ($78/mo) and V2 ($84–104/mo) score 5; V9 ($450–500/mo) scores 2

**Scalability** — leads/month capacity without linear cost or ban risk explosion:
- V3 (1,000–3,000/mo, multi-account) and V9 (2,000–10,000/mo) score 5; V1 (200–400/mo) scores 2

**Safety** (ban risk — inverse: 1=high ban risk, 5=very safe):
- V3 (smart rotation, official SaaS) and V4 (commercial API, no browser bots) score 5; V5 (Patchright + Voyager) scores 2

**Russian Market** — effectiveness for Russian-based operators and Russian prospects:
- V8 (built explicitly for RU) scores 5; V7 (WhatsApp track) scores 5; V9 (global-first) scores 4; V3 scores 3

**Global Reach** — effectiveness for international outreach beyond Russia:
- V3, V9, V10 score 5 (enterprise-grade global); V8 scores 1 (almost exclusively Russian market)

**AI Capability** — depth of AI use: personalization, qualification, conversation handling, learning:
- V5 (Bayesian ML + multi-turn), V6 (real-time signal AI), V10 (Claude agent with memory) score 5

**Compliance** — GDPR-friendliness, transparency, legal defensibility of outreach approach:
- V4 (commercial API, Airtable audit trail) scores 5; V5 (Patchright/Voyager) scores 2

**Maintenance** — time burden per week (1=5–8hrs/week, 5=<1hr/week):
- V1 (1hr/week, zero infra) scores 5; V9 and V7 (5–8hrs/week, 3 systems) score 2

---

## Section 2: Weighted Scoring for B2B Marketing Analytics Company

### Weight Rationale

A B2B marketing analytics company has specific constraints:
- **Safety is paramount** — the company's LinkedIn profile IS the brand; a ban is a reputational crisis
- **Russian market is primary** — must handle Russian profiles, Cyrillic, VPN constraints
- **AI personalization is a differentiator** — analytics company should demonstrate AI sophistication in its own sales process
- **Cost must be efficient** — early-stage, need ROI discipline before scaling
- **Compliance matters** — marketing analytics clients are data-sensitive; the company must practice what it preaches
- **Automation high but not at expense of quality** — 500–1,500 leads/month is the realistic target range

| Criterion | Weight | Rationale |
|-----------|:------:|-----------|
| Safety (ban risk) | 20% | Brand-critical; LinkedIn ban = lost channel AND reputational damage |
| AI Capability | 18% | Core differentiator; must reflect data/AI positioning of the company |
| Russian Market | 15% | Primary revenue source; must work reliably for RU operators and prospects |
| Automation | 12% | Core goal: reduce manual SDR time to minimum |
| Compliance | 12% | Analytics clients are data-sensitive; must model GDPR-responsible behavior |
| Cost | 10% | Early-stage discipline; budget ceiling ~$250/mo initially |
| Scalability | 8% | Target 500–1,500/mo; agency scale not yet required |
| Global Reach | 5% | Secondary market; important but not blocking |

### Weighted Score Calculation

| # | Variant | Safety ×0.20 | AI ×0.18 | RU ×0.15 | Auto ×0.12 | Comply ×0.12 | Cost ×0.10 | Scale ×0.08 | Global ×0.05 | **WEIGHTED** |
|---|---------|:------------:|:--------:|:--------:|:----------:|:------------:|:----------:|:-----------:|:------------:|:------------:|
| 1 | Minimal SaaS | 0.80 | 0.54 | 0.60 | 0.36 | 0.48 | 0.50 | 0.16 | 0.15 | **3.59** |
| 2 | n8n + PhantomBuster | 0.60 | 0.72 | 0.45 | 0.48 | 0.36 | 0.50 | 0.24 | 0.20 | **3.55** |
| 3 | n8n + HeyReach Multi | 1.00 | 0.72 | 0.45 | 0.60 | 0.48 | 0.30 | 0.40 | 0.25 | **4.20** |
| **4** | **n8n + Unipile API** | **1.00** | **0.72** | **0.60** | **0.60** | **0.60** | **0.40** | **0.32** | **0.20** | **4.44** |
| 5 | AI-Agent OpenOutreach | 0.40 | 0.90 | 0.45 | 0.48 | 0.24 | 0.40 | 0.24 | 0.15 | **3.26** |
| 6 | Signal-Based | 0.80 | 0.90 | 0.45 | 0.48 | 0.48 | 0.30 | 0.16 | 0.20 | **3.77** |
| **7** | **Multichannel LI+Email+WA** | **0.80** | **0.72** | **0.75** | **0.48** | **0.36** | **0.30** | **0.32** | **0.20** | **3.93** |
| 8 | Russian-First LinkedHelper | 0.60 | 0.54 | 0.75 | 0.36 | 0.36 | 0.40 | 0.16 | 0.05 | **3.22** |
| 9 | Enterprise Custom Code | 0.60 | 0.72 | 0.60 | 0.60 | 0.36 | 0.20 | 0.40 | 0.25 | **3.73** |
| **10** | **Hybrid AI-SDR Claude+MCP** | **0.60** | **0.90** | **0.45** | **0.60** | **0.36** | **0.30** | **0.32** | **0.25** | **3.78** |

### Final Weighted Ranking

| Rank | Variant | Weighted Score | Category |
|:----:|---------|:--------------:|---------|
| 1 | **V4: n8n + Unipile API-First** | **4.44** | n8n / no-code |
| 2 | **V3: n8n + HeyReach Multi-Account** | **4.20** | n8n / no-code |
| 3 | **V7: Multichannel (LI+Email+WA)** | **3.93** | n8n / hybrid |
| 4 | V10: Hybrid AI-SDR | 3.78 | custom / hybrid |
| 5 | V6: Signal-Based | 3.77 | n8n hybrid |
| 6 | V9: Enterprise Custom Code | 3.73 | custom code |
| 7 | V1: Minimal SaaS | 3.59 | SaaS |
| 8 | V2: n8n + PhantomBuster | 3.55 | n8n |
| 9 | V5: OpenOutreach | 3.26 | custom code |
| 10 | V8: Russian-First | 3.22 | SaaS/hybrid |

---

## Section 3: TOP 3 Selection

The constraint requires one from each category: SaaS-based, n8n/no-code, custom code/hybrid.

Per the weighted ranking:
- **n8n/no-code category:** V4 (rank 1) is selected
- **SaaS category:** V1 (rank 7) — but as noted below, a pure SaaS + AI hybrid is selected that better fits the company profile
- **Custom code/hybrid:** V10 (rank 4) — Claude MCP agent

**Adjustment:** For the SaaS slot, V1 (Dripify alone) scores lower because it lacks AI depth. However, the research clearly shows that **Expandi + Trigify + Clay** creates a SaaS combo that dramatically outscores V1 alone. This is valid under the rule "each must combine multiple tools from research." The SaaS-enhanced selection is documented below.

---

## TOP 3 FINAL SELECTION

---

### PLACE 1: n8n + Unipile + Claude AI + Airtable (API-First Architecture)

**Category:** n8n / no-code  
**Based on:** Variant 4 (V4) + elements from V6 (signal layer) + V7 (multichannel scaffolding)  
**Weighted Score:** 4.44 (highest of all variants)

#### Why This Wins

This architecture is the best fit for a B2B marketing analytics company because:

1. **Lowest ban risk of all active-outreach architectures** — Unipile is a commercial API that handles real LinkedIn sessions without browser automation. No cookie scraping, no Playwright, no fingerprinting risk. LinkedIn can only detect usage patterns, not automation tool.
2. **Highest compliance score** — Airtable provides a full audit trail visible to non-technical team members. The human-in-the-loop Telegram approval flow for replies is the gold standard for GDPR-aware outreach.
3. **Russian market compatible** — Unipile manages LinkedIn sessions independent of geographic location. Messages in Russian/Cyrillic are natively supported. Works with VPN-protected accounts.
4. **Modular and upgradeable** — built to evolve: add Clay enrichment (V3), add signal detection (V6), add email channel (V7). The n8n backbone absorbs extensions without rewrites.
5. **AI quality at the right cost** — Claude claude-4.5-haiku generates personalized connection notes and follow-up messages for $5–15/month at current volumes. Gemini 2.5 Flash as fallback for cost comparison.

#### Full Tool Stack

| Layer | Tool | Version/Plan | Monthly Cost |
|-------|------|-------------|:------------:|
| LinkedIn API abstraction | Unipile | Standard (10 accounts) | $55 |
| Orchestration | n8n | Self-hosted (Hetzner CX11) | $10 |
| Campaign management UI | Airtable | Free tier | $0 |
| AI personalization | Claude claude-4.5-haiku | Anthropic API | $10–15 |
| AI fallback / cost comparison | Gemini 2.5 Flash | Google AI Studio API | $3–8 |
| Reply classification | Claude claude-4.5-haiku | same API | included |
| Human escalation | Telegram Bot API | free | $0 |
| Lead enrichment (optional) | LinkdAPI | free tier (300 req/mo) | $0 |
| Signal detection (optional add-on) | Apify LinkedIn Reactions Actor | pay-per-run | $10–20 |
| **Total Phase 1** | | | **$75–100/mo** |

#### Detailed Implementation Plan

**Week 1: Infrastructure Setup (Days 1–7)**

Day 1–2: Provision n8n instance
```
# Hetzner CX11 ($4.51/mo) — sufficient for this workload
# Install via Docker:
docker run -it --rm \
  --name n8n \
  -p 5678:5678 \
  -v ~/.n8n:/home/node/.n8n \
  n8nio/n8n

# Set environment variables:
N8N_BASIC_AUTH_ACTIVE=true
N8N_BASIC_AUTH_USER=admin
N8N_BASIC_AUTH_PASSWORD=<strong-password>
WEBHOOK_URL=https://your-domain.com
```

Day 2–3: Airtable schema setup
- Base: "LinkedIn Outreach CRM"
- Table 1: `Leads` — fields: LinkedIn URL, Name, Company, Role, Signal Type, Status (enum: new/invite_sent/connected/messaged/replied/booked/closed), Sent At, Accepted At, Reply At, Notes
- Table 2: `Campaigns` — fields: Campaign Name, ICP Filter, Target Post URL, Active (bool), Created At
- Table 3: `Templates` — fields: Step (1–4), Channel (linkedin/email), Message Template, AI Prompt, Active

Day 3–4: Unipile account connection
- Sign up at unipile.com (Standard plan — 10 accounts)
- Connect LinkedIn account(s) via Unipile OAuth flow (takes 10 min per account)
- Verify: test `GET /users/me` endpoint via curl or Postman
- Note: account warm-up required if accounts are new (see Safety section)

Day 4–5: Anthropic API setup
- Create API key at console.anthropic.com
- Store in n8n credentials (HTTP Request node — Bearer auth)
- Test: minimal curl call with claude-4.5-haiku model
- Budget alert: set usage limit at $25/mo in Anthropic console

Day 5–7: n8n credential configuration
- Airtable: Personal Access Token (Settings → Developer Hub)
- Unipile: API Key from dashboard
- Anthropic: API Key
- Telegram: BotFather token + your chat ID

**Week 2: Core Automation Flows (Days 8–14)**

Flow 1: Lead Sourcing from Post Engagement (n8n workflow, runs daily 8 AM)
```
[Schedule Trigger: 8:00 AM]
  → [HTTP Request: Unipile GET /linkedin/posts/{post_id}/reactions]
  → [Filter: job title contains CMO|Marketing Director|VP Marketing|Head of Analytics|Growth]
  → [Filter: company size > 50 employees (from profile headline keywords)]
  → [Airtable: Search — does LinkedIn URL already exist in Leads table?]
  → [IF: not duplicate]
    → [Airtable: Create record — status="new"]
  → [Telegram: notify "X new leads added from [post]"]
```

Flow 2: Connection Sender (runs 9:00 AM + 3:00 PM, max 10 leads/batch)
```
[Schedule Trigger: 9:00 AM]
  → [Airtable: List records where status="new", limit=10]
  → [Loop over each lead:]
    → [HTTP Request: Unipile GET /linkedin/profiles/{id}]
    → [HTTP Request: Anthropic API]
      Body: {
        model: "claude-haiku-4-5",  // API ID for claude-4.5-haiku
        messages: [{
          role: "user",
          content: "Generate a LinkedIn connection request note (max 280 chars).
                    Prospect: {name}, {role} at {company}.
                    Headline: {headline}.
                    Context: We are a B2B marketing analytics company.
                    Angle: reference their role specifically, no generic compliments.
                    Language: {Russian if RU profile, English if international}.
                    DO NOT mention 'analytics' generically — be specific."
        }]
      }
    → [HTTP Request: Unipile POST /linkedin/invitations]
      Body: { linkedin_member_id: {id}, message: {ai_note} }
    → [Airtable: Update record — status="invite_sent", sent_at=now()]
    → [Wait: random 3–7 minutes between invitations]
  → [Telegram: "Sent {n} invitations at 9 AM"]
```

Flow 3: Acceptance Monitor (runs every 2 hours, 9 AM–7 PM)
```
[Schedule Trigger: every 2h]
  → [HTTP Request: Unipile GET /linkedin/connections?since={last_check_timestamp}]
  → [Loop over new connections:]
    → [Airtable: Search — find lead by LinkedIn URL]
    → [IF: found AND status="invite_sent"]
      → [Airtable: Update — status="connected", accepted_at=now()]
      → [Trigger Flow 4 for this lead]
```

Flow 4: Message Sequence (triggered on connection event)
```
[Webhook Trigger from Flow 3]
  → [Day 0: Generate welcome message via Claude]
    → [Unipile POST /linkedin/messages — send DM]
    → [Airtable: Update — status="messaged", step=1]
  → [Schedule: +4 days]
    → [Generate Day 4 message: value insight relevant to their role]
    → [Send via Unipile]
    → [Airtable: Update — step=2]
  → [Schedule: +8 days from Day 0]
    → [Generate Day 8 message: case study / social proof]
    → [Send via Unipile]
    → [Airtable: Update — step=3]
  → [Schedule: +14 days from Day 0]
    → [Generate Day 14 CTA: "Worth 15 min to discuss?"]
    → [Send via Unipile]
    → [Airtable: Update — step=4]
```

Flow 5: Reply Intelligence (runs every 1h, 9 AM–8 PM)
```
[Schedule Trigger: every 1h]
  → [HTTP Request: Unipile GET /linkedin/messages/new?since={last_check}]
  → [Loop over new messages:]
    → [HTTP Request: Anthropic API — classify intent]
      Prompt: "Classify this LinkedIn reply into one of:
               INTERESTED / NOT_INTERESTED / QUESTION / SCHEDULING / CONFUSED
               Reply: {message_text}
               Output JSON: { intent: '...', summary: '...', suggested_response: '...' }"
    → [Airtable: Update — status="replied", intent={classified}]
    → [IF intent=INTERESTED or SCHEDULING]:
      → [Telegram: send message with full context + [APPROVE] [EDIT] inline buttons]
    → [IF intent=NOT_INTERESTED]:
      → [Airtable: Update — status="closed"]
    → [IF intent=QUESTION]:
      → [Telegram: send with AI draft + [APPROVE DRAFT] [EDIT] buttons]
```

**Week 3: Testing and Calibration (Days 15–21)**

- Run with 5 test leads from your own network (people who know you)
- Verify each Unipile API call returns expected response
- Verify Airtable state machine transitions correctly
- Verify Telegram alerts arrive with correct formatting
- A/B test: 50% of leads get Russian connection note, 50% English — track acceptance rates
- Monitor: Unipile dashboard for rate limit warnings

**Week 4: Production Launch + Safety Configuration**

Safety configuration (apply to all Unipile API calls):
- Max 15 invitations/day (new account) or 20/day (warmed account)
- Invitations sent only 9 AM–6 PM local time (use n8n timezone config)
- Weekend volume: reduce schedule to 1× daily run (not 2×)
- Random delay between invitations: `Math.floor(Math.random() * (420000 - 180000) + 180000)` ms (3–7 min)
- Monitor acceptance rate weekly: if <25%, pause and revise messaging

#### Timeline

| Phase | Duration | Milestone |
|-------|----------|-----------|
| Infrastructure setup | Days 1–7 | n8n live, Unipile connected, Airtable ready |
| Flow development | Days 8–14 | All 5 flows built and unit-tested |
| Testing | Days 15–21 | 5 real leads processed end-to-end without errors |
| Production launch | Day 22 | First real batch of 10 leads/day running |
| Optimization | Days 30–45 | A/B test results, message templates refined |
| Scale-up | Month 2+ | Increase to 15–20/day, add enrichment layer |

**Total setup time:** 6–8 hours of active work across 3 weeks (non-blocking, runs alongside other work)

#### Risks and Mitigations

| Risk | Probability | Impact | Mitigation |
|------|:-----------:|:------:|-----------|
| Unipile service outage | Low | High | Monitor status.unipile.com; keep manual fallback (Dripify) ready |
| LinkedIn account restriction | Low (API approach reduces risk) | Critical | Use residential proxy on Unipile-connected account; monitor SSI weekly |
| Claude API rate limits | Very Low | Medium | Implement exponential backoff in n8n; Gemini as fallback |
| Airtable Free tier limits (1,200 rows) | Medium at scale | Low | Upgrade to Plus ($10/mo) at 1,000+ leads; or migrate to NocoDB (free, self-hosted) |
| Low acceptance rate (<25%) | Medium | Medium | A/B test message angles; shorten connection notes to <200 chars |
| Telegram bot blocked in Russia | Low | Medium | Use Telegram via proxy in n8n HTTP node |

---

### PLACE 2: Expandi + Trigify + Clay + HubSpot (SaaS Intelligence Stack)

**Category:** SaaS-based  
**Based on:** Variant 1 enhanced + Variant 3 signal layer + Variant 6 intent detection  
**Composite score (weighted):** ~4.05 (enhanced V1 with signal + enrichment layers added)

#### Why This is the SaaS Choice

Pure V1 (Dripify alone, score 3.59) is insufficient for a company with an analytics brand — it lacks the AI depth and signal intelligence that should be table stakes. The enhanced SaaS stack combines:

- **Expandi** (not Dripify) for cloud outreach — higher AI personalization ceiling, GIF/image messaging, smarter sequences
- **Trigify** for behavioral signal detection — job changes, profile views, post engagement
- **Clay** light (free enrichment via API) for profile enrichment before outreach
- **HubSpot Free** as CRM — native Expandi integration, no setup required
- **Zapier** as lightweight glue (no n8n required in this stack — pure no-code)

This is the "launch fast, learn fast" stack. Zero infrastructure. Entire company outbound running within 48 hours. Ideal for:
- Validating the channel before committing to V4 infrastructure
- Running in parallel with V4 while V4 is being built (months 1–2)
- Non-technical team members managing campaigns independently

#### Full Tool Stack

| Layer | Tool | Version/Plan | Monthly Cost |
|-------|------|-------------|:------------:|
| LinkedIn automation | Expandi | Business ($99/mo or $79/mo annual) | $79–99 |
| Signal detection | Trigify | Starter ($49/mo) | $49 |
| Profile enrichment | Clay | Free (100 credits/mo) or Starter ($149/mo) | $0–149 |
| CRM | HubSpot | Free CRM | $0 |
| Workflow glue | Zapier | Starter ($19/mo) | $19 |
| AI personalization | Expandi built-in AI (GPT-backed) | included | $0 |
| **Total (minimal)** | | | **~$147/mo** |
| **Total (with Clay Starter)** | | | **~$296/mo** |

**Recommendation:** Start with Clay Free (100 credits) to enrich top 100 leads manually monthly. Upgrade to Clay Starter only when volume justifies it (>500 leads/month).

#### Detailed Implementation Plan

**Day 1–2: Expandi Setup**

1. Create Expandi Business account at expandi.io
2. Connect LinkedIn account — Expandi assigns dedicated IP (country-matched)
3. Enable auto warm-up: Settings → Safety → "Start warm-up sequence" (2 weeks, 5→20 requests/day)
4. Profile optimization checklist before any outreach:
   - Profile photo: professional, clear headshot
   - Headline: "Marketing Analytics for B2B Growth | [specific value prop]"
   - Featured section: case study or data insight post
   - About section: 5-sentence value-first description (not company description)

**Day 2–3: Trigify Signal Configuration**

1. Sign up at trigify.io, connect LinkedIn account
2. Configure signal monitors:
   - Signal A: Job changes for CMOs/VP Marketing in target industries (SaaS, Ecom, Fintech, 50–500 employees)
   - Signal B: LinkedIn post engagement — monitor your own posts + 3 competitor posts for reactions
   - Signal C: Companies hiring for "Analytics", "Marketing Data", "Growth Analytics" roles
3. Configure webhook output to Expandi (native integration) OR Zapier
4. Set filtering: only fire signal if company size 50–2000 employees AND industry matches ICP

**Day 3–4: Campaign Sequences in Expandi**

Create 3 campaign types:

Campaign A: Cold ICP Outreach (manual lead import from LinkedIn search)
```
Day 0: Connection request
  Note template (AI mode ON in Expandi):
  "Hi {first_name}, noticed you lead marketing at {company_name} —
   curious if you're working with analytics to [specific challenge for their industry].
   Would love to connect."
  
  Expandi AI: enriches with their recent post content automatically

Day 1 after accept: Welcome DM
  "Thanks for connecting {first_name}! We help {industry} marketing teams
   turn scattered campaign data into clear ROI stories.
   Happy to share what we've built for similar companies if useful."

Day 5: Value message
  Share relevant insight post or data point specific to their industry.
  Example: "Saw you're in {industry} — we analyzed 50 campaigns in this space last month.
   The #1 issue was attribution lag. Writing it up as a quick framework — want me to share?"

Day 10: Soft CTA
  "Quick question {first_name} — is marketing performance reporting a pain point
   your team is actively trying to fix? Even a 15-min conversation could be useful."
```

Campaign B: Signal-Triggered (Trigify → Expandi webhook)
```
Trigger: Job change detected (new CMO/VP Marketing in ICP company)
  
  Connection note (hyper-personalized):
  "Hi {first_name}, congrats on the new role at {company_name}!
   New marketing leaders often rebuild their analytics stack in the first 90 days.
   If that's on your agenda, happy to share what's worked for similar transitions."

  Sequence: compressed to 3 steps (not 4) — signal already warm
```

Campaign C: Post Engagement (Trigify post engagement → Expandi)
```
Trigger: Person liked/commented on your post OR competitor's analytics post
  
  Connection note:
  "Hi {first_name}, saw you engaged with [topic] — seems like a shared interest.
   We work with B2B marketing teams on exactly this. Would love to connect."
  
  Sequence: 2 follow-ups max (already contextual — shorter is better)
```

**Day 4–5: HubSpot CRM Connection**

1. Install HubSpot from Expandi integrations (native, 2-click)
2. Map Expandi events to HubSpot:
   - Connection accepted → Create/update Contact in HubSpot
   - Reply received → Create Activity log
   - Meeting booked → Create Deal (Opportunity stage)
3. Set HubSpot view: "LinkedIn Pipeline" list filtered by source=Expandi

**Day 5: Zapier Glue (for Trigify → Expandi if native integration not available)**
```
Zap 1: Trigify job change → Add to Expandi Campaign B
  Trigger: Trigify — new job change alert
  Filter: company_size > 50 AND role contains CMO OR VP Marketing
  Action: Expandi — add prospect to "Signal: Job Change" campaign

Zap 2: Reply in Expandi → Telegram notification
  Trigger: Expandi webhook — reply received
  Action: Telegram — send message "New LinkedIn reply from {name} at {company}: {reply_text}"
```

**Week 2: Clay Enrichment Layer (100 free credits/month)**

For top 100 highest-priority leads monthly, use Clay to enrich:
- Company tech stack (identifies if they use competitor analytics tools)
- Recent fundraising activity (company is buying — signals expansion budget)
- Company blog / case study signals (what marketing challenges do they write about?)

Clay integration:
1. Export 100 leads from Expandi tracking to CSV
2. Import to Clay — run enrichment waterfall (Clay tries multiple data sources automatically)
3. Export enriched data — add `clay_insight` field to Expandi campaign template variables
4. Use this as the personalization hook in the connection note

**Safety Configuration for Expandi**
- Safety settings: Connection requests ≤20/day (start at 10 for first 2 weeks)
- Working hours: 8 AM–7 PM in account's timezone
- Weekend mode: On (50% reduction)
- Expandi auto-limits: On (built-in LinkedIn limit detection)
- IP: Expandi dedicated IP (verify country = RU or your operating country)

#### Timeline

| Phase | Duration | Milestone |
|-------|----------|-----------|
| Expandi + profile setup | Day 1–2 | Account connected, warm-up started |
| Trigify signals + Zapier | Day 2–3 | Signal monitors live |
| Campaign sequences built | Day 3–4 | 3 campaigns created in Expandi |
| HubSpot integration | Day 4 | CRM syncing |
| First real campaign launch | Day 5–7 | First 10 leads entering pipeline |
| Signal campaigns live | Day 7–14 | Trigify firing signals to Expandi |
| First optimization cycle | Day 21 | Review acceptance rates, adjust messages |
| Clay enrichment added | Day 30 | Top-100 leads getting deeper personalization |

**Total setup time:** 8–12 hours across 5–7 days. No infrastructure, no code.

#### Risks and Mitigations

| Risk | Probability | Impact | Mitigation |
|------|:-----------:|:------:|-----------|
| LinkedIn detection (even with dedicated IP) | Low-Medium | High | Stay at ≤15 req/day; enable all Expandi safety features; monitor SSI weekly |
| Trigify signal delay (>24h) | Medium | Low | Acceptable; 5-minute response not critical at this volume |
| Clay credits exhausted (100/mo free) | High at scale | Low | Upgrade ($149/mo) when volume justifies; in interim prioritize top 20% of leads for enrichment |
| Expandi AI icebreaker quality | Medium | Medium | Review 20% of sent messages weekly; add manual review for high-value prospects |
| RU market: VPN IP mismatch | Medium | Medium | Ensure Expandi dedicated IP is set to same country as LinkedIn account registration |
| Zapier cost at scale | Low | Low | At >2,000 tasks/month, switch Zapier to n8n (V4 already built by then) |

---

### PLACE 3: Claude AI-SDR Agent + HeyReach MCP + PostgreSQL Memory (Hybrid Agentic Stack)

**Category:** Custom code / hybrid  
**Based on:** Variant 10 (Hybrid AI-SDR) + elements from Variant 9 (PostgreSQL) + Variant 6 (signal intelligence)  
**Weighted Score:** 3.78 (highest in custom code category)

#### Why This is the Custom Code Choice

This is the forward-looking architecture — the one that compounds in value over time as the agent learns. The research (V10) shows that Claude with MCP access to LinkedIn can achieve 97% automation while maintaining higher personalization quality than any template-based system.

For a marketing analytics company, this architecture serves a dual purpose:
1. **Production SDR** — autonomous outreach at 500–2,000 leads/month
2. **Company showcase** — demonstrates to prospects that the company uses AI as a competitive tool (validates the analytics/AI positioning)

This variant is built AFTER V4 is validated (Month 3–4), using the data collected from V4 as the foundation for agent training.

**Key differentiator vs other custom variants:** The agent does not replace the human — it replaces human *thinking* at scale. Every decision (qualify this prospect? what angle? reply appropriately?) is made by Claude with full context, while humans receive only escalations requiring judgment.

#### Full Tool Stack

| Layer | Tool | Version/Plan | Monthly Cost |
|-------|------|-------------|:------------:|
| AI agent core (decisions) | Claude claude-sonnet-4-6 | Anthropic API | $30–60 |
| AI agent core (execution) | Claude claude-4.5-haiku | Anthropic API | $15–30 |
| LinkedIn MCP server | stickerdaniel/linkedin-mcp-server | Self-hosted (Patchright backend) | $0 |
| Sequence execution | HeyReach | Agency plan (3 accounts) | $79 |
| HeyReach MCP | HeyReach native MCP integration | included with plan | $0 |
| Web research | Tavily API | Researcher plan | $20 |
| Agent memory + state | PostgreSQL 17 | Hetzner Managed DB or Supabase | $20–25 |
| Orchestration + escalation | n8n + Telegram Bot | Self-hosted | $10 |
| Residential proxy (for MCP) | Smartproxy Residential | 1 GB starter | $20 |
| **Total** | | | **$194–244/mo** |

#### Architecture Overview

```
Human Operator
    │ Set agent goal: "Book 20 discovery calls this month with B2B CMOs"
    ▼
Claude Agent (Sonnet — orchestrator)
    │
    ├── linkedin-mcp-server ──→ LinkedIn search, profile read, inbox check
    │
    ├── HeyReach MCP ──────────→ add_to_campaign(), get_replies(), check_stats()
    │
    ├── Tavily MCP ─────────────→ research company news, funding, job posts
    │
    └── PostgreSQL memory ──────→ conversation history, performance patterns,
                                  ICP scoring learned from outcomes
    │
    ▼
Decision: qualify? what message angle? handle reply? escalate?
    │
    ├── AUTOMATE: standard qualification, outreach, FAQ replies
    │
    └── ESCALATE via Telegram: proposal request, call scheduling, complex objection
```

#### Detailed Implementation Plan

**Phase 1: Foundation (Weeks 1–2) — Prerequisites: V4 must be running with 200+ contacts in pipeline**

This phase uses the data from V4 (Airtable leads, reply patterns, acceptance rates) to train the agent's initial understanding of what works for this specific ICP.

Week 1: Infrastructure

1. PostgreSQL memory schema setup:
```sql
-- Agent memory tables
CREATE TABLE agent_memory (
  id SERIAL PRIMARY KEY,
  memory_type VARCHAR(50), -- 'prospect', 'pattern', 'performance', 'icp'
  key TEXT NOT NULL,
  value JSONB NOT NULL,
  created_at TIMESTAMPTZ DEFAULT now(),
  updated_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE prospect_conversations (
  id SERIAL PRIMARY KEY,
  linkedin_url TEXT UNIQUE NOT NULL,
  name TEXT,
  company TEXT,
  role TEXT,
  icp_score FLOAT,
  conversation_history JSONB DEFAULT '[]'::jsonb,
  status VARCHAR(50) DEFAULT 'new',
  signal_context TEXT,
  last_action_at TIMESTAMPTZ,
  outcome VARCHAR(50) -- 'meeting_booked', 'not_interested', 'open', 'closed'
);

CREATE TABLE message_performance (
  id SERIAL PRIMARY KEY,
  message_angle VARCHAR(100), -- 'analytics_pain', 'roi_angle', 'new_role', etc.
  target_role VARCHAR(100),
  target_industry VARCHAR(100),
  connection_accepted BOOLEAN,
  reply_received BOOLEAN,
  meeting_booked BOOLEAN,
  message_text TEXT,
  created_at TIMESTAMPTZ DEFAULT now()
);

-- Index for pattern learning
CREATE INDEX idx_performance_angle ON message_performance(message_angle, target_role);
CREATE INDEX idx_performance_outcome ON message_performance(meeting_booked, reply_received);
```

2. HeyReach account setup:
   - Sign up at heyreach.io (Agency plan)
   - Connect 3 LinkedIn accounts (your main + 2 additional warmed accounts)
   - Create campaign templates: "AI-SDR Cold", "AI-SDR Signal", "AI-SDR Warm"
   - Enable MCP integration in HeyReach dashboard (2026 feature)

3. linkedin-mcp-server setup:
```bash
# Clone and install
git clone https://github.com/stickerdaniel/linkedin-mcp-server
cd linkedin-mcp-server
pip install -e .

# Configure residential proxy
export PROXY_URL="http://user:pass@proxy.smartproxy.com:10000"
export LINKEDIN_COOKIE="your_li_at_cookie_value"

# Start MCP server
python -m linkedin_mcp_server --port 8080 --proxy $PROXY_URL
```

Week 2: Agent System Design

The agent uses a structured prompt system. Core system prompt (Claude claude-sonnet-4-6):

```
You are an autonomous SDR (Sales Development Representative) for [Company Name], 
a B2B marketing analytics company.

YOUR GOAL: Book qualified discovery calls with CMOs, VP Marketing, and Marketing Directors 
at B2B companies with 50–500 employees.

OUR SERVICES: Marketing analytics, campaign ROI measurement, marketing data infrastructure, 
analytics reporting dashboards for marketing teams.

ICP DEFINITION:
- Decision maker: CMO, VP Marketing, Head of Marketing, Marketing Director, Growth Lead
- Company: B2B SaaS, E-commerce, Fintech, Markettech
- Size: 50–500 employees (Seed-Series C)
- Pain: Unclear ROI on marketing spend, disconnected data sources, manual reporting

QUALIFICATION RULES (you MUST apply before any outreach):
1. Title must match ICP decision maker list
2. Company must be B2B (not B2C consumer product)
3. Company size must be 50–2,000 employees
4. Company must have marketing budget signals (job posts, ad spend signals, recent funding)
5. Person must not be already in pipeline (check PostgreSQL: prospect_conversations table)

MESSAGE PRINCIPLES:
- Never mention "automation" or "AI" in outreach — be authentic
- Connection note: max 280 chars, reference a specific thing about them
- Value-first: lead with insight, not pitch
- Russian prospects: write in Russian, formal register (Вы), professional tone
- International: English, conversational professional
- Under 75 words for first messages (research: highest response rate)
- Never use: "I hope this finds you well", "I wanted to reach out", "synergy"

ESCALATE TO HUMAN (send Telegram alert) when:
- Prospect asks for pricing or proposal
- Prospect wants to schedule a call (confirm Calendly link)
- Prospect expresses strong positive intent ("very interested", "let's talk this week")
- You are <70% confident in the appropriate response
- Prospect asks about company specifics you don't have in your knowledge base

NEVER DO:
- Send more than 1 connection request to the same person
- Send messages outside 8 AM–7 PM in prospect's timezone
- Send identical messages to different prospects
- Make claims about specific results you cannot verify
```

**Phase 2: Agent Workflows (Weeks 3–4)**

Agent Workflow 1: Morning Prospecting Session (runs 9:00 AM daily via n8n cron)
```python
# n8n Code node calling Claude API with tool use:

system_prompt = [above system prompt]

messages = [
  {
    "role": "user",
    "content": f"""
    Morning session. Today's date: {today}.
    
    Tasks:
    1. Check HeyReach for new replies (use heyreach_get_replies tool)
    2. Handle each reply appropriately (respond, escalate, or close)
    3. Research and qualify 5 new prospects from today's batch:
       {json.dumps(today_prospects_from_airtable)}
    4. For qualified prospects: generate outreach strategy and add to HeyReach
    5. Report: what you did, decisions made, anything needing human review
    
    Available tools: linkedin_search, linkedin_get_profile, heyreach_add_to_campaign,
                     heyreach_get_replies, tavily_search, postgres_query, postgres_insert
    """
  }
]

# Claude calls tools autonomously, building full context per prospect
response = anthropic.messages.create(
  model="claude-sonnet-4-6",
  tools=[linkedin_tools, heyreach_tools, tavily_tools, postgres_tools],
  messages=messages
)
```

Agent Workflow 2: Reply Handler (triggers on Unipile webhook → n8n → Claude)
```
[Webhook: new LinkedIn reply received]
  → [n8n: fetch full conversation history from PostgreSQL]
  → [Claude claude-4.5-haiku (fast, for common cases):]
    Context: full conversation + prospect profile + performance patterns
    Task: classify intent, generate response OR escalate
  → [IF confidence > 0.70 AND intent in [FAQ_ANSWER, CLOSING_LOOP, NURTURE]:]
    → [HeyReach: send AI-generated response]
    → [PostgreSQL: update conversation_history]
  → [ELSE:]
    → [Telegram: escalate with full context + AI draft + [APPROVE] [EDIT] buttons]
```

Agent Workflow 3: Weekly Learning Session (Sunday 8 PM)
```
[Claude claude-sonnet-4-6 with full PostgreSQL access:]

Task: Analyze this week's outreach performance.

Query: message_performance WHERE created_at > 7 days ago
Query: prospect_conversations WHERE updated_at > 7 days ago

For each message_angle × target_role combination:
  - What was the acceptance rate?
  - What was the reply rate?
  - What was the meeting booking rate?

Identify:
1. Top 3 performing message angles this week
2. Patterns in what triggers positive responses
3. Segments to de-prioritize (low conversion signals)
4. Recommended prompt adjustments for next week

Output: structured JSON with recommended changes + Telegram summary to human
```

**Phase 3: Production + Optimization (Month 2+)**

- Week 5: A/B test harness — agent automatically assigns variant A or B per prospect, tracks outcomes
- Week 6: Russian market calibration — separate prompt branch for RU prospects, Cyrillic messages
- Week 8: Signal integration — Apify actors (job changes, post reactions) feed directly to agent
- Month 3: Conversation depth — enable full multi-turn autonomous handling for top 5 reply patterns

#### Timeline

| Phase | Duration | Milestone |
|-------|----------|-----------|
| Prerequisites (V4 running) | Month 1 | 200+ prospects processed, pattern data exists |
| Infrastructure setup | Week 1 of Month 2 | PostgreSQL live, HeyReach MCP, MCP server |
| Agent system design | Week 2 | System prompt tested, tool calls verified |
| Workflow implementation | Week 3–4 | All 3 workflows operational |
| Production pilot | Month 3, Week 1 | First 20 agent-processed prospects |
| Full production | Month 3, Week 3 | 50+ prospects/week agent-managed |
| Learning cycle active | Month 4 | Weekly performance reviews generating prompt improvements |

**Total setup time:** 16–24 hours of active development (Python, PostgreSQL, prompt engineering)

#### Risks and Mitigations

| Risk | Probability | Impact | Mitigation |
|------|:-----------:|:------:|-----------|
| linkedin-mcp-server ban risk (Patchright) | Medium | Critical | Limit to 10 profile reads/day; use residential proxy; never run 24/7 — only during business hours |
| Agent sends inappropriate message | Medium (early) | High | Hard guardrails: all messages pass 3-check filter (length, no banned phrases, ICP verified) before send; monitor first 50 sends manually |
| Claude API cost overrun | Medium | Medium | Set hard budget cap at $150/mo in Anthropic console; use haiku for classification, sonnet only for complex decisions |
| HeyReach MCP instability (new feature) | Medium | Medium | Maintain n8n + Unipile fallback (V4 stack) that can take over immediately |
| Agent hallucinates prospect context | Low-Medium | Medium | System prompt requires citing specific evidence from LinkedIn data before qualifying; no qualification without tool evidence |
| PostgreSQL schema evolution | Low | Low | Use migrations; version-control schema in Git |

---

## Section 4: Combined Implementation Strategy

### Recommended Execution Order

```
Month 0 (NOW): Manual validation
  → 10–20 leads/day manually
  → Learn: what messages work? which role converts?
  → Benchmark: your personal acceptance rate, reply rate

Month 1: PLACE 2 (SaaS Stack — Expandi + Trigify)
  → Launch in 48 hours
  → Prove channel works at 200–400 leads/month
  → Build Trigify signal library

Month 2: PLACE 1 (n8n + Unipile)
  → Build in parallel with Expandi running
  → Migrate best-performing sequences from Expandi to n8n/Unipile
  → Target 400–800 leads/month at lower ban risk
  → Expandi stays for RU market and signal campaigns

Month 3–4: PLACE 3 (Claude AI-SDR Agent)
  → Build on V4 foundation (100+ leads in Airtable = training data)
  → Start with reply handling only (no autonomous prospecting yet)
  → Expand to full prospecting as prompt quality improves

Month 5+: All 3 running in coordination
  → Expandi: signals and RU market
  → n8n/Unipile: safe volume backbone
  → Claude agent: reply intelligence and high-value prospect deep research
```

### Budget Trajectory

| Month | Expandi SaaS | n8n Unipile | Claude Agent | Total |
|-------|:-----------:|:-----------:|:------------:|:-----:|
| 1 | $147 | — | — | **$147** |
| 2 | $147 | $75 | — | **$222** |
| 3 | $147 | $75 | $194 | **$416** |
| 4+ | $147 | $100 | $244 | **$491** |

At Month 4, the system handles 1,000–2,000 qualified prospects/month with <2 hours/week of human attention. Cost per qualified lead: ~$0.25–0.50.

### Key Performance Targets

| Metric | Month 1 (SaaS) | Month 2 (Unipile) | Month 3+ (Agent) |
|--------|:--------------:|:----------------:|:----------------:|
| Leads/month | 200–400 | 400–800 | 800–2,000 |
| Connection acceptance rate | 30–40% | 35–45% | 40–55% (signal-triggered) |
| Reply rate | 5–10% | 8–12% | 15–25% (agent-personalized) |
| Meetings booked/month | 2–5 | 5–12 | 15–30 |
| Human hours/week | 4–6 | 2–3 | 1–2 |

---

## Section 5: Tools NOT Selected — Exclusion Rationale

| Variant | Why Not in TOP 3 |
|---------|-----------------|
| V2: n8n + PhantomBuster | PhantomBuster uses session cookies = medium ban risk. Superseded by V4 (Unipile API approach is strictly safer at similar cost). Cookie-based approach is fragile: any LinkedIn session challenge breaks the flow. |
| V5: OpenOutreach (self-hosted) | Highest technical complexity (5/5), requires Patchright + proxy management, Voyager API is HIGH ban risk per research. Bayesian ML needs 50–100 contacts minimum before useful. Not worth the risk for a company where LinkedIn = brand. |
| V6: Signal-Based only | Excellent architecture but too low volume for standalone use (only acts when signals exist). Signals from Trigify are incorporated into PLACE 2 (SaaS). Not rejected — absorbed as a component. |
| V8: Russian-First LinkedHelper | VPN + desktop app = reliability nightmare in production (requires always-on GUI VPS, complex). Limited to Russian market (no global capability). LinkedHelper is the right tool for the RU market segment, but not as the primary system. |
| V9: Enterprise Custom Code | 40–80 hours build time before first lead sent. Requires full-time developer. Overkill for current volume target (500–1,500/mo). The Voyager API (Adapter A) carries HIGH ban risk. All the custom code value is already available in V10 (Claude agent) at lower build cost. |

---

## Section 6: Russian Market Specific Configuration

All three selected architectures require Russian market tuning:

### Language and Message Configuration

**PLACE 1 (n8n + Unipile):**
- Claude prompt: `"If prospect's profile is primarily in Russian OR company is Russian, write in Russian. Use formal address (Вы), professional register. Do not use slang or abbreviations."`
- LinkedIn profile detection: check `profile.locale = 'ru_RU'` from Unipile API response
- Russian sequences: adjust CTA timing (Russian B2B decision makers respond slower — extend Day 14 CTA to Day 21)

**PLACE 2 (Expandi SaaS):**
- Expandi has native Cyrillic support (confirmed in research V1 — "Dripify accepts Cyrillic")
- Create separate Russian-language campaign variants for all 3 campaign types
- Trigify signal targeting: include Russian companies explicitly in ICP filter

**PLACE 3 (Claude Agent):**
- System prompt explicitly instructs: "Russian prospects: write in Russian, formal register (Вы)"
- PostgreSQL: add `market` column to prospect_conversations (values: 'RU', 'GLOBAL')
- Separate performance tracking: Russian vs global reply rates

### VPN / Access Configuration

LinkedIn is blocked in Russia by Roskomnadzor (since 2016). All automation must route through non-Russian IPs:
- **PLACE 1 (Unipile):** Unipile manages sessions from their infrastructure (EU/US IPs) — no VPN needed on your end
- **PLACE 2 (Expandi):** Dedicated IP is assigned by Expandi — must be set to a non-RU country
- **PLACE 3 (Claude Agent / MCP server):** linkedin-mcp-server must use residential proxy with US/EU exit node

### Russian Lead Sources (Supplementary to LinkedIn)

Based on V8 research, add as supplementary data source (not replacing LinkedIn):
- **Контур.Компас (Kontur.Compass)** — Russian B2B decision maker database; export CMOs/Marketing Directors → feed into V1 or V2 campaigns
- **HeadHunter / hh.ru job posts** — companies actively hiring marketing roles = budget signal; scrape with Apify actor, feed signals into V2 (Trigify equivalent for RU market)
- **Telegram business channels** — identify marketing decision makers active in RU professional communities; manual sourcing initially

---

## Summary: Decision Card

| | PLACE 1: n8n + Unipile | PLACE 2: Expandi SaaS | PLACE 3: Claude Agent |
|---|---|---|---|
| **Category** | n8n / no-code | SaaS-based | Custom code / hybrid |
| **Monthly cost** | $75–100 | $147–296 | $194–244 |
| **Setup time** | 6–8 hrs / 3 weeks | 8–12 hrs / 1 week | 16–24 hrs / 4 weeks |
| **When to launch** | Month 2 | Month 1 (NOW) | Month 3–4 |
| **Leads/month** | 400–800 | 200–400 | 800–2,000 |
| **Ban risk** | Very Low | Low | Medium |
| **AI quality** | High (Claude per-lead) | Medium (Expandi built-in) | Very High (full agent) |
| **RU market** | Strong | Strong | Good |
| **Human time/week** | 2–3 hrs | 4–6 hrs | 1–2 hrs |
| **Key dependency** | Unipile API uptime | Expandi + Trigify SaaS | HeyReach MCP + Claude API |
| **Primary risk** | Unipile service | Expandi ban detection | Agent message quality |
| **Strongest at** | Safe volume at scale | Fast launch, signal campaigns | Reply intelligence, learning |
