# Implementation 2: Custom TypeScript Monorepo (Architecture B)

**Score: 7.53 | Type: Custom Code | Category: Maximum long-term control**

B2B cold email automation engine built as a production-grade TypeScript monorepo. Zero vendor lock-in, custom PostgreSQL analytics, BullMQ job queuing, and AI-generated personalized sequences for both Russian and global markets.

## Architecture Overview

```
cold-email-engine/
├── packages/
│   ├── db/              # Prisma schema, PostgreSQL client
│   ├── queue/           # BullMQ workers, Redis rate limiting
│   ├── lead-ingestion/  # CSV + Apollo import, INN validation, dedup
│   ├── enrichment/      # Hunter.io, Jina.ai reader, Perplexity research
│   ├── ai-writer/       # Anthropic SDK, RU/EN prompts, quality gate
│   ├── email-sender/    # Nodemailer pool, DKIM, Resend fallback
│   ├── sequence-engine/ # State machine, cron scheduler, analytics snapshots
│   ├── reply-monitor/   # IMAP (Yandex), reply classifier, HubSpot sync
│   ├── analytics/       # PostgreSQL views, metrics API
│   └── api/             # Hono HTTP server, admin endpoints, webhooks
└── infra/
    ├── docker-compose.yml
    └── migrations/001_initial.sql
```

## Stack

| Component | Technology |
|-----------|-----------|
| Runtime | Node.js 22 LTS |
| Language | TypeScript 5.x |
| Package manager | pnpm 9 (workspaces) |
| HTTP framework | Hono 4.x |
| ORM | Prisma 6.x |
| Job queue | BullMQ 5.x |
| Cache / rate limiting | Redis 7 |
| Database | PostgreSQL 16 |
| AI writing | Anthropic `claude-sonnet-4-6` |
| AI classification | Anthropic `claude-haiku-4-5` |
| Email SMTP (RU) | Yandex 360 Business |
| Email SMTP (Global) | Google Workspace |
| SMTP fallback | Resend SDK |
| Email verification | ZeroBounce |
| Web enrichment | Jina.ai Reader API |
| Company research | Perplexity Sonar API |
| Email finder | Hunter.io |
| Lead source (Global) | Apollo.io API |
| Reply monitoring | node-imap (Yandex) |
| CRM | HubSpot Free API |
| Notifications | Telegram Bot API |
| Analytics dashboard | Grafana + PostgreSQL |

## Monthly Costs

| Service | Cost |
|---------|------|
| Hetzner CX21 VPS (4 vCPU, 8GB) | €9/mo |
| Anthropic API (~1K leads/mo) | ~$45/mo |
| Perplexity Sonar Pro | $20/mo |
| Apollo.io Starter | $49/mo |
| ZeroBounce PAYG | ~$8/mo |
| Yandex 360 (3 mailboxes) | ~$5/mo |
| Google Workspace (3 mailboxes) | $18/mo |
| Mailreach warmup (6 mailboxes) | $150/mo (first 21 days) → $50/mo |
| **Total (steady state)** | **~$204/mo** |

## Quick Start

### Prerequisites

- Node.js 22+
- pnpm 9+
- Docker + Docker Compose
- API keys (see `.env.example`)

### Setup

```bash
# Clone and enter
cd /path/to/impl-2

# Run setup wizard
./scripts/setup.sh

# This will:
# 1. Check prerequisites
# 2. Create .env from .env.example (edit it)
# 3. Install all dependencies
# 4. Build all packages
# 5. Start PostgreSQL + Redis via Docker
# 6. Run Prisma migrations
```

### Start the Engine

```bash
# Development (two terminals)
pnpm --filter @engine/api dev       # Terminal 1: API + scheduler
node packages/queue/dist/worker.js  # Terminal 2: BullMQ workers

# Production (Docker)
cd infra && docker-compose up -d

# Check health
curl http://localhost:3001/health
```

## Environment Variables

Copy `.env.example` to `.env` and fill in all values. Required minimum:

```bash
# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/cold_email_engine
REDIS_URL=redis://localhost:6379

# AI
ANTHROPIC_API_KEY=sk-ant-...

# SMTP (Yandex 360 — Russian market)
YANDEX_MAILBOXES=user1@domain.ru:pass1,user2@domain.ru:pass2,user3@domain.ru:pass3

# SMTP (Google Workspace — Global)
GOOGLE_MAILBOXES=user1@domain.com:pass1,user2@domain.com:pass2,user3@domain.com:pass3

# Telegram alerts
TELEGRAM_BOT_TOKEN=bot_token
TELEGRAM_CHAT_ID=your_chat_id

# Email verification
ZEROBOUNCE_API_KEY=key
```

## Database Schema

Main tables:
- `Lead` — core lead record with full lifecycle state machine
- `Send` — every email sent (with Message-ID for thread matching)
- `OutreachEvent` — unified event log (sent/opened/replied/bounced)
- `SuppressionList` — global unsubscribe/hard-bounce list
- `AuditLog` — 152-ФЗ compliance audit trail
- `AnalyticsSnapshot` — daily metrics snapshots

Key views (auto-created by migration):
- `campaign_performance` — reply rates by market
- `rolling_7d` — 7-day event window

### Run Migration Manually

```bash
# Via Prisma (recommended)
pnpm db:generate
pnpm db:migrate

# Via raw SQL
psql $DATABASE_URL -f infra/migrations/001_initial.sql
```

## Importing Leads

### From CSV

```bash
# CSV format: email,first_name,last_name,company,position,linkedin_url,website,industry,market,inn,okved

node -e "
import('@engine/lead-ingestion').then(async (m) => {
  const result = await m.importFromCsv('./data/global-leads.csv', 'GLOBAL');
  console.log(result);
});
"
```

### From Apollo.io API

```bash
node -e "
import('@engine/lead-ingestion').then(async (m) => {
  const result = await m.importFromApollo(process.env.APOLLO_API_KEY, {
    person_titles: ['CMO', 'VP Marketing', 'Head of Marketing Analytics'],
    organization_num_employees_ranges: ['51,200', '201,500'],
    person_locations: ['United States', 'United Kingdom'],
  }, 100);
  console.log(result);
});
"
```

## API Endpoints

All `/api/*` routes require `Authorization: Bearer <API_SECRET>`.

```
GET  /health                        — Health check (no auth)

POST /api/leads                     — Import single lead
GET  /api/leads?market=RU&status=REPLIED&page=1

GET  /api/analytics/campaigns       — Reply rates by market
GET  /api/analytics/deliverability  — Per-mailbox daily counts
GET  /api/analytics/sequence-steps  — Which step gets most replies

POST /api/sequence/run              — Trigger send batch manually

GET  /api/suppression               — Suppression list
POST /api/suppression               — Add email to suppression

GET  /api/audit                     — 152-ФЗ audit log

POST /webhooks/gmail                — Gmail Pub/Sub push (no auth, Google-verified)
```

## Sequence Flow

```
Lead imported (CSV or API)
  ↓
[enrich queue] → enrichLead()
  - verifyEmail (ZeroBounce)
  - readWebsite (Jina.ai)
  - researchCompany (Perplexity)
  ↓
[write queue] → writeEmails()
  - Generate all 4 email steps (claude-sonnet-4-6)
  - Quality gate: word count + spam words + format check
  ↓
[send queue] → sendEmail(step=1)
  - Select mailbox (round-robin + daily limit guard)
  - Sign DKIM + send via Nodemailer
  - Record in DB + Redis counter
  - Schedule step 2 (+3 days delay)
  ↓
[cron: every 15min] → runReplyMonitor()
  - Check IMAP inbox (Yandex 360)
  - Classify reply (claude-haiku-4-5)
  - Route: INTERESTED → Telegram + HubSpot
  - Route: UNSUBSCRIBE → suppression + 152-ФЗ audit
  - Route: OUT_OF_OFFICE → delay sequence 7 days
  ↓
[cron: weekdays 8:30] → runSendBatch()
  - Find leads due for next step
  - Queue next send job
```

## AI Prompts

### Russian Market (claude-sonnet-4-6)

- Language: Russian, formal "Вы" register
- Structure: Проблема → Усиление → Решение (PAS)
- Limit: 70 words max
- CTA: "15-минутный звонок" (not "демо")
- Banned: American sales language, spam words from Mail.ru filter list

### Global Market (claude-sonnet-4-6)

- Language: English, professional peer-to-peer tone
- Structure: PAS framework
- Limit: 80 words max
- CTA: 15-minute call request
- Banned: spam trigger words, "I hope this finds you well", "synergy"

All 4 sequence steps are pre-generated upfront and stored in `generatedEmails` JSONB — no API calls at send time.

## Deliverability Setup

### DKIM Configuration

```bash
# Generate private key
openssl genrsa 2048 -out dkim_private.pem

# Get public key for DNS TXT record
openssl rsa -in dkim_private.pem -pubout -out dkim_public.pem

# Base64 encode for .env
base64 -i dkim_private.pem -o dkim_private_b64.txt
# Paste content into DKIM_PRIVATE_KEY_RU / DKIM_PRIVATE_KEY_GLOBAL in .env

# DNS TXT record format:
# mail._domainkey.yourdomain.ru
# "v=DKIM1; k=rsa; p=<base64_public_key>"
```

### SPF Records

```
# For Yandex 360:
yourdomain.ru TXT "v=spf1 include:_spf.yandex.net ~all"

# For Google Workspace:
yourdomain.com TXT "v=spf1 include:_spf.google.com ~all"
```

### DMARC Records

```
# Monitoring only (first 30 days)
_dmarc.yourdomain.ru TXT "v=DMARC1; p=none; rua=mailto:dmarc@yourdomain.ru"

# After 30 days (switch to quarantine)
_dmarc.yourdomain.ru TXT "v=DMARC1; p=quarantine; rua=mailto:dmarc@yourdomain.ru"
```

## Russian Market Specifics

### 152-ФЗ Compliance

Every contact, send, and unsubscribe is logged in `AuditLog` table with:
- `actor` (system or human)
- `action` (CONTACT, SEND, UNSUBSCRIBE, DELETE_DATA)
- `targetEmail` + `targetInn`
- Timestamp and metadata

To export audit report:
```bash
psql $DATABASE_URL -c "SELECT * FROM \"AuditLog\" WHERE \"targetEmail\" = 'someone@company.ru' ORDER BY \"createdAt\""
```

### INN Validation

The `validateInn()` function in `lead-ingestion` validates 10-digit (legal entity) and 12-digit (individual) INNs using the official Russian checksum algorithm.

### Yandex Bounce Code Mapping

Yandex uses non-standard SMTP codes. The `email-sender` package maps them:
- 4xx → SOFT bounce (retry after delay)
- 5xx → HARD bounce (suppress immediately)

## Grafana Dashboard

Access at `http://localhost:3000` (admin/admin).

Add PostgreSQL datasource:
- Host: `postgres:5432`
- Database: `cold_email_engine`
- User: `postgres`
- Password: `password`

Useful queries for panels:
```sql
-- Reply rate by market
SELECT market, reply_rate_pct, hot_leads FROM campaign_performance;

-- Daily volume (last 7 days)
SELECT day, market, "eventType", count FROM rolling_7d;

-- Mailbox health
SELECT mailbox, date, count FROM "MailboxDailyCount" ORDER BY date DESC;
```

## Production Deployment (Hetzner)

```bash
# 1. Create Hetzner CX21 (Ubuntu 24.04)
# 2. SSH in and install Docker
curl -fsSL https://get.docker.com | sh

# 3. Copy files
rsync -avz --exclude node_modules --exclude .git . root@server-ip:/opt/cold-email-engine/

# 4. Set up .env on server
ssh root@server-ip "cd /opt/cold-email-engine && cp .env.example .env && nano .env"

# 5. Start
ssh root@server-ip "cd /opt/cold-email-engine/infra && docker-compose up -d"

# 6. Check logs
ssh root@server-ip "docker logs cee-worker -f"
ssh root@server-ip "docker logs cee-api -f"
```

## Development Notes

- `pnpm build` — compile all packages
- `pnpm typecheck` — TypeScript check without emit
- `pnpm lint` — ESLint
- Package imports use `@engine/*` workspace aliases
- All `Promise.allSettled` is used in enrichment so one API failure never blocks others
- BullMQ `concurrency=1` on send worker ensures sequential sending with proper delays
- Redis counters reset at midnight UTC — adjust if server is in different timezone

## Scaling Path

| Volume | Change needed |
|--------|-------------|
| 200/day | Current config |
| 500/day | Add 3 more mailboxes (Yandex + Google) |
| 1,000/day | Hetzner CX31 (8 vCPU), Redis sentinel |
| 5,000/day | Multi-node BullMQ, pgBouncer connection pool |
