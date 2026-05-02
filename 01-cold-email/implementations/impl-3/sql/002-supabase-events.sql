-- ============================================================
-- Unified Outreach Events Table (Supabase / PostgreSQL)
-- Captures events from BOTH Coldy (RU) and Instantly (Global)
-- ============================================================

CREATE TABLE IF NOT EXISTS outreach_events (
  id           UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  lead_email   TEXT NOT NULL,
  market       TEXT CHECK (market IN ('ru', 'global')) NOT NULL,
  event_type   TEXT NOT NULL,   -- sent, opened, replied, bounced, unsubscribed, clicked
  pipeline     TEXT NOT NULL,   -- coldy, instantly, smtp_direct
  campaign_id  TEXT,
  lead_id      UUID,
  metadata     JSONB DEFAULT '{}'::jsonb,
  occurred_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_events_market ON outreach_events(market, occurred_at DESC);
CREATE INDEX idx_events_type ON outreach_events(event_type);
CREATE INDEX idx_events_email ON outreach_events(lead_email);
CREATE INDEX idx_events_pipeline ON outreach_events(pipeline, occurred_at DESC);
