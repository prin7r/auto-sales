-- ============================================================
-- Cold Email Hybrid Enterprise — Core Schema
-- ============================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ---- Leads table (unified for both pipelines) ----
CREATE TABLE IF NOT EXISTS leads (
  id             UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  email          TEXT UNIQUE NOT NULL,
  first_name     TEXT,
  last_name      TEXT,
  company        TEXT NOT NULL,
  position       TEXT,
  linkedin_url   TEXT,
  website        TEXT,
  industry       TEXT,
  inn            TEXT,                          -- Russian INN (for 152-ФЗ)
  okved          TEXT,                          -- Russian OKVED code
  revenue_rub    BIGINT,                        -- Company revenue in RUB
  market         TEXT CHECK (market IN ('ru', 'global')) NOT NULL DEFAULT 'global',
  source         TEXT,                          -- trigga, apollo, clay, manual
  status         TEXT DEFAULT 'new',
  stage          INTEGER DEFAULT 0,
  enrichment     JSONB DEFAULT '{}'::jsonb,
  generated_emails JSONB DEFAULT '[]'::jsonb,
  next_send_at   TIMESTAMPTZ,
  last_sent_at   TIMESTAMPTZ,
  reply_intent   TEXT,
  created_at     TIMESTAMPTZ DEFAULT NOW(),
  updated_at     TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_leads_market_status ON leads(market, status);
CREATE INDEX idx_leads_next_send_at ON leads(next_send_at) WHERE status = 'ready';
CREATE INDEX idx_leads_email ON leads(email);

-- ---- Sends table ----
CREATE TABLE IF NOT EXISTS sends (
  id             UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  lead_id        UUID REFERENCES leads(id) ON DELETE CASCADE,
  market         TEXT NOT NULL,
  pipeline       TEXT NOT NULL,                -- coldy, instantly, smtp_direct
  campaign_id    TEXT,
  stage          INTEGER NOT NULL,
  subject        TEXT,
  body           TEXT,
  from_email     TEXT,
  sent_at        TIMESTAMPTZ DEFAULT NOW(),
  message_id     TEXT,                         -- SMTP Message-ID for threading
  status         TEXT DEFAULT 'sent'           -- sent, delivered, bounced, opened
);

CREATE INDEX idx_sends_lead_id ON sends(lead_id);
CREATE INDEX idx_sends_sent_at ON sends(sent_at DESC);

-- ---- Replies table ----
CREATE TABLE IF NOT EXISTS replies (
  id             UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  lead_id        UUID REFERENCES leads(id),
  market         TEXT NOT NULL,
  pipeline       TEXT NOT NULL,
  raw_text       TEXT,
  intent         TEXT,                         -- interested, not_interested, question, unsubscribe, out_of_office
  ai_summary     TEXT,
  ai_draft_reply TEXT,
  escalated      BOOLEAN DEFAULT FALSE,
  escalated_at   TIMESTAMPTZ,
  resolved_at    TIMESTAMPTZ,
  received_at    TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_replies_lead_id ON replies(lead_id);
CREATE INDEX idx_replies_intent ON replies(intent);

-- ---- Suppression list (global DNC) ----
CREATE TABLE IF NOT EXISTS suppression_list (
  id             UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  email          TEXT UNIQUE NOT NULL,
  reason         TEXT,                         -- unsubscribe, bounce, complaint
  market         TEXT,
  source_lead_id UUID REFERENCES leads(id),
  added_at       TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_suppression_email ON suppression_list(email);

-- ---- 152-ФЗ audit log ----
CREATE TABLE IF NOT EXISTS fz152_audit (
  id             UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  lead_id        UUID REFERENCES leads(id),
  lead_email     TEXT NOT NULL,
  action_type    TEXT NOT NULL,               -- contacted, unsubscribed, data_deleted, data_exported
  actor          TEXT,                        -- system, human, bot
  details        JSONB,
  occurred_at    TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_fz152_lead_id ON fz152_audit(lead_id);
CREATE INDEX idx_fz152_occurred_at ON fz152_audit(occurred_at DESC);

-- ---- Campaign configurations ----
CREATE TABLE IF NOT EXISTS campaigns (
  id             UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  name           TEXT NOT NULL,
  market         TEXT NOT NULL,
  pipeline       TEXT NOT NULL,
  icp_description TEXT,
  sequence_days  INTEGER[] DEFAULT ARRAY[0, 3, 7, 14],
  active         BOOLEAN DEFAULT TRUE,
  created_at     TIMESTAMPTZ DEFAULT NOW()
);

-- ---- Email templates / prompts ----
CREATE TABLE IF NOT EXISTS email_templates (
  id             UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  campaign_id    UUID REFERENCES campaigns(id),
  stage          INTEGER NOT NULL,
  market         TEXT NOT NULL,
  prompt_system  TEXT NOT NULL,
  prompt_user_template TEXT NOT NULL,
  quality_rules  JSONB DEFAULT '{}'::jsonb,
  active         BOOLEAN DEFAULT TRUE,
  created_at     TIMESTAMPTZ DEFAULT NOW()
);

-- ---- Update trigger for leads.updated_at ----
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER leads_updated_at
  BEFORE UPDATE ON leads
  FOR EACH ROW EXECUTE FUNCTION update_updated_at();
