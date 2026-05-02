-- Initial migration — run via: psql $DATABASE_URL -f 001_initial.sql
-- This is the raw SQL version; Prisma migrations generate the same schema

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Enums
CREATE TYPE "Market" AS ENUM ('RU', 'GLOBAL');
CREATE TYPE "LeadStatus" AS ENUM (
  'NEW', 'ENRICHING', 'READY', 'SENDING',
  'SENT_1', 'SENT_2', 'SENT_3', 'SENT_4',
  'REPLIED', 'BOUNCED', 'UNSUBSCRIBED', 'INVALID', 'FINISHED', 'ERROR'
);
CREATE TYPE "ReplyIntent" AS ENUM (
  'INTERESTED', 'NOT_INTERESTED', 'QUESTION',
  'WRONG_PERSON', 'UNSUBSCRIBE', 'OUT_OF_OFFICE', 'AUTO_REPLY'
);
CREATE TYPE "EventType" AS ENUM (
  'SENT', 'OPENED', 'CLICKED', 'REPLIED', 'BOUNCED', 'UNSUBSCRIBED', 'ENRICHED', 'GENERATED'
);

-- Leads table
CREATE TABLE IF NOT EXISTS "Lead" (
  id              UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
  email           TEXT        UNIQUE NOT NULL,
  "firstName"     TEXT,
  "lastName"      TEXT,
  company         TEXT        NOT NULL,
  position        TEXT,
  "linkedinUrl"   TEXT,
  website         TEXT,
  industry        TEXT,
  market          "Market"    NOT NULL DEFAULT 'GLOBAL',
  status          "LeadStatus" NOT NULL DEFAULT 'NEW',
  stage           INTEGER     NOT NULL DEFAULT 0,
  inn             TEXT,
  okved           TEXT,
  enrichment      JSONB,
  "researchContext" TEXT,
  "generatedEmails" JSONB,
  "nextSendAt"    TIMESTAMPTZ,
  "lastSentAt"    TIMESTAMPTZ,
  "lastMailbox"   TEXT,
  "repliedAt"     TIMESTAMPTZ,
  "replyIntent"   "ReplyIntent",
  "replyText"     TEXT,
  "contactedAt"   TIMESTAMPTZ,
  "unsubscribedAt" TIMESTAMPTZ,
  "createdAt"     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  "updatedAt"     TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_lead_status_next_send ON "Lead"(status, "nextSendAt");
CREATE INDEX IF NOT EXISTS idx_lead_market_status ON "Lead"(market, status);
CREATE INDEX IF NOT EXISTS idx_lead_email ON "Lead"(email);

-- Sends table
CREATE TABLE IF NOT EXISTS "Send" (
  id          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
  "leadId"    UUID        NOT NULL REFERENCES "Lead"(id),
  step        INTEGER     NOT NULL,
  mailbox     TEXT        NOT NULL,
  subject     TEXT        NOT NULL,
  "bodyHash"  TEXT        NOT NULL,
  "messageId" TEXT,
  "sentAt"    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  "bounceCode" TEXT,
  "bounceMsg" TEXT
);

CREATE INDEX IF NOT EXISTS idx_send_lead ON "Send"("leadId");
CREATE INDEX IF NOT EXISTS idx_send_message_id ON "Send"("messageId");

-- Outreach events (unified)
CREATE TABLE IF NOT EXISTS "OutreachEvent" (
  id          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
  "leadId"    UUID        REFERENCES "Lead"(id),
  "leadEmail" TEXT        NOT NULL,
  market      "Market"    NOT NULL,
  "eventType" "EventType" NOT NULL,
  pipeline    TEXT        NOT NULL DEFAULT 'custom',
  "campaignId" TEXT,
  metadata    JSONB,
  "occurredAt" TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_event_email ON "OutreachEvent"("leadEmail");
CREATE INDEX IF NOT EXISTS idx_event_type_time ON "OutreachEvent"("eventType", "occurredAt");
CREATE INDEX IF NOT EXISTS idx_event_market ON "OutreachEvent"(market, "eventType");

-- Suppression list
CREATE TABLE IF NOT EXISTS "SuppressionList" (
  id      UUID    PRIMARY KEY DEFAULT gen_random_uuid(),
  email   TEXT    UNIQUE NOT NULL,
  reason  TEXT    NOT NULL,
  "leadId" UUID   UNIQUE REFERENCES "Lead"(id),
  "addedAt" TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_suppression_email ON "SuppressionList"(email);

-- Mailbox daily counts (also tracked in Redis, DB is for audit)
CREATE TABLE IF NOT EXISTS "MailboxDailyCount" (
  id      UUID    PRIMARY KEY DEFAULT gen_random_uuid(),
  mailbox TEXT    NOT NULL,
  date    TEXT    NOT NULL,
  count   INTEGER NOT NULL DEFAULT 0,
  UNIQUE(mailbox, date)
);

-- 152-ФЗ audit log
CREATE TABLE IF NOT EXISTS "AuditLog" (
  id            UUID    PRIMARY KEY DEFAULT gen_random_uuid(),
  actor         TEXT    NOT NULL,
  action        TEXT    NOT NULL,
  "targetEmail" TEXT    NOT NULL,
  "targetInn"   TEXT,
  details       JSONB,
  "createdAt"   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_audit_email ON "AuditLog"("targetEmail");
CREATE INDEX IF NOT EXISTS idx_audit_created ON "AuditLog"("createdAt");

-- Analytics snapshots
CREATE TABLE IF NOT EXISTS "AnalyticsSnapshot" (
  id            UUID    PRIMARY KEY DEFAULT gen_random_uuid(),
  market        "Market" NOT NULL,
  date          TEXT    NOT NULL,
  "totalSent"   INTEGER NOT NULL DEFAULT 0,
  "totalReplied" INTEGER NOT NULL DEFAULT 0,
  "totalBounced" INTEGER NOT NULL DEFAULT 0,
  "replyRate"   FLOAT   NOT NULL DEFAULT 0,
  "hotLeads"    INTEGER NOT NULL DEFAULT 0,
  "createdAt"   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE(market, date)
);

-- Analytics views
CREATE OR REPLACE VIEW campaign_performance AS
SELECT
  market,
  COUNT(*) FILTER (WHERE status != 'NEW') AS total_contacted,
  COUNT(*) FILTER (WHERE status = 'REPLIED') AS total_replies,
  ROUND(
    COUNT(*) FILTER (WHERE status = 'REPLIED')::numeric /
    NULLIF(COUNT(*) FILTER (WHERE status != 'NEW'), 0) * 100, 1
  ) AS reply_rate_pct,
  COUNT(*) FILTER (WHERE "replyIntent" = 'INTERESTED') AS hot_leads,
  ROUND(AVG(stage)::numeric, 1) AS avg_touches_to_reply
FROM "Lead"
GROUP BY market;

CREATE OR REPLACE VIEW rolling_7d AS
SELECT
  market,
  "eventType",
  COUNT(*) AS count,
  DATE_TRUNC('day', "occurredAt") AS day
FROM "OutreachEvent"
WHERE "occurredAt" >= NOW() - INTERVAL '7 days'
GROUP BY market, "eventType", DATE_TRUNC('day', "occurredAt")
ORDER BY day DESC;

-- Auto-update updatedAt
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW."updatedAt" = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER lead_updated_at
  BEFORE UPDATE ON "Lead"
  FOR EACH ROW EXECUTE FUNCTION update_updated_at();
