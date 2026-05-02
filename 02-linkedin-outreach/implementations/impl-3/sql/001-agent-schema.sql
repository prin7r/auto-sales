-- ============================================================
-- LinkedIn AI-SDR Agent — PostgreSQL Memory Schema
-- ============================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ---- Agent memory (key-value store for agent knowledge) ----
CREATE TABLE IF NOT EXISTS agent_memory (
  id           SERIAL PRIMARY KEY,
  memory_type  VARCHAR(50) NOT NULL,  -- 'prospect', 'pattern', 'performance', 'icp', 'system'
  key          TEXT NOT NULL,
  value        JSONB NOT NULL,
  created_at   TIMESTAMPTZ DEFAULT now(),
  updated_at   TIMESTAMPTZ DEFAULT now(),
  UNIQUE (memory_type, key)
);

CREATE INDEX idx_memory_type ON agent_memory(memory_type);
CREATE INDEX idx_memory_key ON agent_memory(key);

-- ---- Prospect conversations ----
CREATE TABLE IF NOT EXISTS prospect_conversations (
  id                  SERIAL PRIMARY KEY,
  linkedin_url        TEXT UNIQUE NOT NULL,
  name                TEXT,
  first_name          TEXT,
  last_name           TEXT,
  company             TEXT,
  role                TEXT,
  icp_score           FLOAT,                          -- 0.0–1.0
  icp_score_rationale TEXT,
  conversation_history JSONB DEFAULT '[]'::jsonb,     -- [{role, content, timestamp}]
  status              VARCHAR(50) DEFAULT 'new',       -- new, qualified, invited, connected, messaged, replied, escalated, booked, closed
  campaign_type       VARCHAR(50),                     -- cold, signal, warm
  heyreach_lead_id    TEXT,                            -- HeyReach lead ID
  signal_context      TEXT,                            -- What triggered outreach (job post, comment, etc.)
  last_action_at      TIMESTAMPTZ,
  last_action_type    TEXT,
  outcome             VARCHAR(50),                     -- meeting_booked, not_interested, open, closed, unresponsive
  created_at          TIMESTAMPTZ DEFAULT now(),
  updated_at          TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX idx_prospects_status ON prospect_conversations(status);
CREATE INDEX idx_prospects_linkedin ON prospect_conversations(linkedin_url);
CREATE INDEX idx_prospects_outcome ON prospect_conversations(outcome);

-- ---- Message performance tracking ----
CREATE TABLE IF NOT EXISTS message_performance (
  id                 SERIAL PRIMARY KEY,
  message_angle      VARCHAR(100) NOT NULL,   -- 'analytics_pain', 'roi_angle', 'new_role', 'post_engagement', etc.
  target_role        VARCHAR(100),
  target_industry    VARCHAR(100),
  target_company_size VARCHAR(50),            -- 'seed', 'series_a', 'series_b', 'growth'
  market             VARCHAR(10) DEFAULT 'global',  -- 'ru', 'global'
  language           VARCHAR(10) DEFAULT 'en',      -- 'en', 'ru'
  connection_accepted BOOLEAN,
  reply_received     BOOLEAN,
  reply_intent       VARCHAR(50),
  meeting_booked     BOOLEAN DEFAULT FALSE,
  message_text       TEXT,
  connection_note    TEXT,
  prospect_id        INTEGER REFERENCES prospect_conversations(id),
  created_at         TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX idx_perf_angle ON message_performance(message_angle, target_role);
CREATE INDEX idx_perf_outcome ON message_performance(meeting_booked, reply_received);
CREATE INDEX idx_perf_market ON message_performance(market, created_at DESC);

-- ---- Weekly performance summaries ----
CREATE TABLE IF NOT EXISTS weekly_performance_summaries (
  id                SERIAL PRIMARY KEY,
  week_start        DATE NOT NULL,
  total_prospects   INTEGER DEFAULT 0,
  total_invitations INTEGER DEFAULT 0,
  total_accepted    INTEGER DEFAULT 0,
  total_replied     INTEGER DEFAULT 0,
  total_meetings    INTEGER DEFAULT 0,
  acceptance_rate   FLOAT,
  reply_rate        FLOAT,
  meeting_rate      FLOAT,
  top_angles        JSONB DEFAULT '[]'::jsonb,
  ai_recommendations TEXT,
  created_at        TIMESTAMPTZ DEFAULT now()
);

-- ---- Trigger: update updated_at ----
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = now();
  RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_prospect_conversations_updated_at
  BEFORE UPDATE ON prospect_conversations
  FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_agent_memory_updated_at
  BEFORE UPDATE ON agent_memory
  FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ---- Views ----

-- Agent performance overview
CREATE OR REPLACE VIEW v_agent_performance AS
SELECT
  DATE_TRUNC('week', created_at)::DATE AS week,
  market,
  COUNT(*) AS total_prospects,
  COUNT(*) FILTER (WHERE connection_accepted = true) AS accepted,
  COUNT(*) FILTER (WHERE reply_received = true) AS replied,
  COUNT(*) FILTER (WHERE meeting_booked = true) AS meetings_booked,
  ROUND(
    COUNT(*) FILTER (WHERE connection_accepted = true)::numeric /
    NULLIF(COUNT(*), 0) * 100, 1
  ) AS acceptance_rate_pct,
  ROUND(
    COUNT(*) FILTER (WHERE meeting_booked = true)::numeric /
    NULLIF(COUNT(*) FILTER (WHERE connection_accepted = true), 0) * 100, 1
  ) AS conversion_to_meeting_pct
FROM message_performance
WHERE created_at >= NOW() - INTERVAL '12 weeks'
GROUP BY DATE_TRUNC('week', created_at), market
ORDER BY week DESC, market;

-- Best performing angles
CREATE OR REPLACE VIEW v_best_angles AS
SELECT
  message_angle,
  target_role,
  market,
  COUNT(*) AS total_sent,
  COUNT(*) FILTER (WHERE connection_accepted = true) AS accepted,
  COUNT(*) FILTER (WHERE meeting_booked = true) AS meetings,
  ROUND(
    COUNT(*) FILTER (WHERE connection_accepted = true)::numeric /
    NULLIF(COUNT(*), 0) * 100, 1
  ) AS acceptance_rate_pct,
  ROUND(
    COUNT(*) FILTER (WHERE meeting_booked = true)::numeric /
    NULLIF(COUNT(*), 0) * 100, 1
  ) AS meeting_rate_pct
FROM message_performance
WHERE created_at >= NOW() - INTERVAL '4 weeks'
GROUP BY message_angle, target_role, market
HAVING COUNT(*) >= 5
ORDER BY meeting_rate_pct DESC NULLS LAST;
