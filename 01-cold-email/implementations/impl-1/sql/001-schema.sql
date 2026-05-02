-- =============================================================================
-- Cold Email Pipeline — Supabase / PostgreSQL Schema
-- Run this in Supabase SQL editor or against local PostgreSQL
-- =============================================================================

-- Enable UUID extension (already enabled on Supabase)
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- =============================================================================
-- LEADS TABLE — core entity
-- =============================================================================
CREATE TABLE IF NOT EXISTS leads (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email           TEXT UNIQUE NOT NULL,
  first_name      TEXT,
  last_name       TEXT,
  company         TEXT NOT NULL,
  position        TEXT,
  linkedin_url    TEXT,
  website         TEXT,
  industry        TEXT,
  company_size    TEXT,                    -- "10-50", "51-200", "201-500", etc.
  inn             TEXT,                    -- Russian INN (ИНН) if available
  city            TEXT,
  country         TEXT DEFAULT 'Russia',

  -- Market routing
  market          TEXT NOT NULL DEFAULT 'global'
                  CHECK (market IN ('ru', 'global')),

  -- Pipeline status
  status          TEXT NOT NULL DEFAULT 'new'
                  CHECK (status IN (
                    'new',          -- just imported, not yet enriched
                    'enriching',    -- currently being processed by Research pipeline
                    'ready',        -- enriched + emails generated, ready to send
                    'sending',      -- currently in sending sequence
                    'replied',      -- lead replied to any email
                    'finished',     -- 4-touch sequence complete, no reply
                    'unsubscribed', -- opted out
                    'invalid',      -- failed ZeroBounce verification
                    'bounced',      -- hard bounce received
                    'error',        -- enrichment/sending error, needs manual review
                    'needs_review'  -- AI quality gate failed after 2 retries
                  )),

  -- Sequence tracking
  stage           INTEGER NOT NULL DEFAULT 0,  -- 0=not sent, 1=sent email 1, up to 4
  next_send_at    TIMESTAMPTZ,                 -- when to send next touch
  last_sent_at    TIMESTAMPTZ,
  last_mailbox    TEXT,                        -- which mailbox was used for last send

  -- Enrichment data (JSON from Research pipeline)
  enrichment      JSONB DEFAULT '{}'::jsonb,
  -- Structure: {
  --   linkedin: { headline, experience, skills, recent_posts },
  --   perplexity: { facts: [...], sources: [...] },
  --   website: { about_text, value_proposition, key_metrics },
  --   email_verified: true/false,
  --   enriched_at: ISO timestamp
  -- }

  -- Generated email content (all 4 touches generated upfront)
  generated_emails JSONB DEFAULT '[]'::jsonb,
  -- Structure: [
  --   { stage: 1, subject: "...", body: "...", generated_at: "..." },
  --   { stage: 2, subject: "...", body: "...", generated_at: "..." },
  --   ...
  -- ]

  -- Reply tracking
  reply_intent    TEXT CHECK (reply_intent IN (
                    'interested', 'not_interested', 'question',
                    'wrong_person', 'unsubscribe', 'out_of_office', 'auto_reply'
                  )),
  reply_at        TIMESTAMPTZ,
  reply_excerpt   TEXT,                        -- first 500 chars of reply

  -- Source tracking
  source          TEXT DEFAULT 'manual',       -- 'apollo', 'kontур', 'csv', 'manual'
  source_id       TEXT,                        -- external ID in source system

  -- Metadata
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Indexes for common query patterns
CREATE INDEX IF NOT EXISTS idx_leads_status ON leads (status);
CREATE INDEX IF NOT EXISTS idx_leads_market ON leads (market);
CREATE INDEX IF NOT EXISTS idx_leads_next_send_at ON leads (next_send_at) WHERE status IN ('sending', 'ready');
CREATE INDEX IF NOT EXISTS idx_leads_email ON leads (email);
CREATE INDEX IF NOT EXISTS idx_leads_created_at ON leads (created_at);

-- Auto-update updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_leads_updated_at
  BEFORE UPDATE ON leads
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at_column();

-- =============================================================================
-- SENDS TABLE — log every individual email sent
-- =============================================================================
CREATE TABLE IF NOT EXISTS sends (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  lead_id         UUID NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
  stage           INTEGER NOT NULL,            -- 1, 2, 3, or 4
  mailbox         TEXT NOT NULL,               -- which mailbox was used
  subject         TEXT NOT NULL,
  body_text       TEXT NOT NULL,
  sent_at         TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  message_id      TEXT,                        -- SMTP Message-ID header for reply matching
  status          TEXT DEFAULT 'sent'
                  CHECK (status IN ('sent', 'bounced', 'delivered'))
);

CREATE INDEX IF NOT EXISTS idx_sends_lead_id ON sends (lead_id);
CREATE INDEX IF NOT EXISTS idx_sends_sent_at ON sends (sent_at);
CREATE INDEX IF NOT EXISTS idx_sends_message_id ON sends (message_id);

-- =============================================================================
-- SUPPRESSION LIST — unsubscribes + hard bounces
-- =============================================================================
CREATE TABLE IF NOT EXISTS suppression_list (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email           TEXT UNIQUE NOT NULL,
  reason          TEXT NOT NULL
                  CHECK (reason IN ('unsubscribed', 'hard_bounce', 'complaint', 'manual')),
  added_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_suppression_email ON suppression_list (email);

-- =============================================================================
-- DAILY SEND COUNTS — track per-mailbox daily limits
-- =============================================================================
CREATE TABLE IF NOT EXISTS daily_send_counts (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  mailbox         TEXT NOT NULL,
  send_date       DATE NOT NULL DEFAULT CURRENT_DATE,
  count           INTEGER NOT NULL DEFAULT 0,
  UNIQUE (mailbox, send_date)
);

-- =============================================================================
-- ENRICHMENT ERRORS — log failed enrichment attempts for debugging
-- =============================================================================
CREATE TABLE IF NOT EXISTS enrichment_errors (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  lead_id         UUID NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
  step            TEXT NOT NULL,               -- 'apify', 'perplexity', 'jina', 'claude'
  error_message   TEXT NOT NULL,
  retry_count     INTEGER DEFAULT 0,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- =============================================================================
-- ROW LEVEL SECURITY (Supabase) — only service_role can access
-- =============================================================================
ALTER TABLE leads ENABLE ROW LEVEL SECURITY;
ALTER TABLE sends ENABLE ROW LEVEL SECURITY;
ALTER TABLE suppression_list ENABLE ROW LEVEL SECURITY;
ALTER TABLE daily_send_counts ENABLE ROW LEVEL SECURITY;
ALTER TABLE enrichment_errors ENABLE ROW LEVEL SECURITY;

-- Service role policy (used by n8n with service role key)
CREATE POLICY "service_role_all" ON leads FOR ALL TO service_role USING (true) WITH CHECK (true);
CREATE POLICY "service_role_all" ON sends FOR ALL TO service_role USING (true) WITH CHECK (true);
CREATE POLICY "service_role_all" ON suppression_list FOR ALL TO service_role USING (true) WITH CHECK (true);
CREATE POLICY "service_role_all" ON daily_send_counts FOR ALL TO service_role USING (true) WITH CHECK (true);
CREATE POLICY "service_role_all" ON enrichment_errors FOR ALL TO service_role USING (true) WITH CHECK (true);
