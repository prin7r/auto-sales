-- =============================================================================
-- AI Sales Agent — Initial Database Schema
-- Migration: 001_initial
-- =============================================================================

-- Conversations table: one row per user session
CREATE TABLE IF NOT EXISTS conversations (
    id              BIGSERIAL PRIMARY KEY,
    user_id         VARCHAR(128) NOT NULL,           -- Telegram user_id or WA phone number
    channel         VARCHAR(20) NOT NULL,            -- 'telegram' | 'whatsapp'
    language        VARCHAR(5) DEFAULT 'ru',         -- 'ru' | 'en'
    status          VARCHAR(30) DEFAULT 'active',    -- 'active' | 'qualified' | 'disqualified' | 'booked' | 'human_takeover'
    started_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW(),
    ended_at        TIMESTAMPTZ,
    prompt_variant  CHAR(1) DEFAULT 'A',            -- 'A' | 'B' for A/B testing
    UNIQUE (user_id, channel)
);

-- Messages table: full conversation log
CREATE TABLE IF NOT EXISTS messages (
    id              BIGSERIAL PRIMARY KEY,
    conversation_id BIGINT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role            VARCHAR(20) NOT NULL,            -- 'user' | 'assistant'
    content         TEXT NOT NULL,
    turn_number     INT NOT NULL DEFAULT 0,
    sent_at         TIMESTAMPTZ DEFAULT NOW()
);

-- BANT scores table: qualification data per conversation
CREATE TABLE IF NOT EXISTS bant_scores (
    id                  BIGSERIAL PRIMARY KEY,
    conversation_id     BIGINT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE UNIQUE,
    -- Budget
    budget_score        SMALLINT DEFAULT 0 CHECK (budget_score BETWEEN 0 AND 1),
    budget_raw          TEXT,                       -- raw answer e.g. "500K/month"
    budget_usd          INT,                        -- parsed USD value
    -- Authority
    authority_score     SMALLINT DEFAULT 0 CHECK (authority_score BETWEEN 0 AND 1),
    authority_raw       TEXT,
    is_decision_maker   BOOLEAN,
    -- Need
    need_score          SMALLINT DEFAULT 0 CHECK (need_score BETWEEN 0 AND 1),
    need_raw            TEXT,
    pain_points         TEXT[],                     -- array of identified pain points
    -- Timeline
    timeline_score      SMALLINT DEFAULT 0 CHECK (timeline_score BETWEEN 0 AND 1),
    timeline_raw        TEXT,
    timeline_months     INT,                        -- parsed months to decision
    -- Totals
    total_score         SMALLINT GENERATED ALWAYS AS (
                            budget_score + authority_score + need_score + timeline_score
                        ) STORED,
    is_qualified        BOOLEAN DEFAULT FALSE,
    scored_at           TIMESTAMPTZ DEFAULT NOW(),
    updated_at          TIMESTAMPTZ DEFAULT NOW()
);

-- Leads table: contact info captured during conversation
CREATE TABLE IF NOT EXISTS leads (
    id                  BIGSERIAL PRIMARY KEY,
    conversation_id     BIGINT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE UNIQUE,
    -- Contact info
    first_name          VARCHAR(128),
    last_name           VARCHAR(128),
    phone               VARCHAR(30),
    email               VARCHAR(256),
    telegram_username   VARCHAR(128),
    -- Company info
    company_name        VARCHAR(256),
    company_website     VARCHAR(512),
    role                VARCHAR(256),
    -- CRM integration
    kommo_deal_id       VARCHAR(64),
    kommo_contact_id    VARCHAR(64),
    -- Booking
    calcom_booking_uid  VARCHAR(128),
    demo_scheduled_at   TIMESTAMPTZ,
    -- Meta
    created_at          TIMESTAMPTZ DEFAULT NOW(),
    updated_at          TIMESTAMPTZ DEFAULT NOW()
);

-- Rep handoff table: track human takeovers
CREATE TABLE IF NOT EXISTS rep_handoffs (
    id              BIGSERIAL PRIMARY KEY,
    conversation_id BIGINT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    rep_telegram_id VARCHAR(64) NOT NULL,
    started_at      TIMESTAMPTZ DEFAULT NOW(),
    ended_at        TIMESTAMPTZ,
    notes           TEXT
);

-- A/B test results
CREATE TABLE IF NOT EXISTS ab_results (
    id              BIGSERIAL PRIMARY KEY,
    conversation_id BIGINT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE UNIQUE,
    prompt_variant  CHAR(1) NOT NULL,
    qualified       BOOLEAN DEFAULT FALSE,
    booked          BOOLEAN DEFAULT FALSE,
    turns_to_qualify INT,
    recorded_at     TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_conversations_user_channel ON conversations(user_id, channel);
CREATE INDEX IF NOT EXISTS idx_conversations_status ON conversations(status);
CREATE INDEX IF NOT EXISTS idx_conversations_started_at ON conversations(started_at);
CREATE INDEX IF NOT EXISTS idx_messages_conversation ON messages(conversation_id, turn_number);
CREATE INDEX IF NOT EXISTS idx_leads_email ON leads(email);
CREATE INDEX IF NOT EXISTS idx_leads_company ON leads(company_name);
CREATE INDEX IF NOT EXISTS idx_bant_qualified ON bant_scores(is_qualified, scored_at);

-- Updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER conversations_updated_at
    BEFORE UPDATE ON conversations
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER bant_scores_updated_at
    BEFORE UPDATE ON bant_scores
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER leads_updated_at
    BEFORE UPDATE ON leads
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();
