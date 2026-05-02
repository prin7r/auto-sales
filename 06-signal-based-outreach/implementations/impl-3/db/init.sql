-- AI-Native Signal-to-Sequence Engine — PostgreSQL Schema
-- Channel 06: Signal-Based Outreach — Implementation 3

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ── Signal Events ─────────────────────────────────────────────────────────────
CREATE TABLE signals (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    signal_type     VARCHAR(50) NOT NULL,
                    -- hiring | champion_job_change | funding | web_visit | content_engagement
    company_name    TEXT NOT NULL,
    company_domain  TEXT,
    company_size    VARCHAR(50),
    industry        TEXT,
    country         VARCHAR(10),
    signal_detail   TEXT,                  -- e.g. "Hiring 3x Analytics Engineers"
    source          VARCHAR(100),          -- hhru | linkedin_jobs | leadiq | crunchbase | rb2b
    source_url      TEXT,
    contact_name    TEXT,
    contact_title   TEXT,
    contact_email   TEXT,
    contact_linkedin TEXT,
    contact_telegram TEXT,
    contact_phone   TEXT,
    language        VARCHAR(10) DEFAULT 'en',  -- detected: ru | en
    relationship_tier VARCHAR(30) DEFAULT 'cold',
                    -- cold | engaged | lost_deal | trial | past_customer
    priority        SMALLINT DEFAULT 2,    -- 1=critical 2=high 3=medium 4=low
    apollo_enriched BOOLEAN DEFAULT FALSE,
    sequence_id     UUID,                  -- linked sequence (once generated)
    raw_data        JSONB,                 -- original signal payload
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- ── AI Sequences ──────────────────────────────────────────────────────────────
CREATE TABLE sequences (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    signal_id       UUID REFERENCES signals(id) ON DELETE SET NULL,
    contact_email   TEXT NOT NULL,
    contact_name    TEXT,
    company_name    TEXT,
    language        VARCHAR(10) NOT NULL,
    signal_type     VARCHAR(50),
    relationship_tier VARCHAR(30),
    prompt_variant  CHAR(1) DEFAULT 'A',   -- A or B (for A/B testing)
    prompt_version  INT DEFAULT 1,
    status          VARCHAR(30) DEFAULT 'generating',
                    -- generating → active → completed | paused | replied | bounced
    instantly_sequence_id TEXT,            -- Instantly.ai sequence ID
    replied         BOOLEAN DEFAULT FALSE,
    reply_at        TIMESTAMPTZ,
    generated_at    TIMESTAMPTZ DEFAULT NOW(),
    started_at      TIMESTAMPTZ,
    completed_at    TIMESTAMPTZ
);

-- ── Sequence Touchpoints ──────────────────────────────────────────────────────
CREATE TABLE touchpoints (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    sequence_id     UUID NOT NULL REFERENCES sequences(id) ON DELETE CASCADE,
    touch_index     SMALLINT NOT NULL,     -- 0..4
    channel         VARCHAR(20) NOT NULL,  -- email | telegram | linkedin
    subject         TEXT,
    body            TEXT NOT NULL,
    scheduled_at    TIMESTAMPTZ,
    sent_at         TIMESTAMPTZ,
    status          VARCHAR(20) DEFAULT 'pending',
                    -- pending → sent → opened | bounced | replied
    opens           INT DEFAULT 0,
    clicks          INT DEFAULT 0,
    replied         BOOLEAN DEFAULT FALSE,
    UNIQUE(sequence_id, touch_index)
);

-- ── System Prompt Versions ────────────────────────────────────────────────────
CREATE TABLE prompt_versions (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    version         INT NOT NULL UNIQUE,
    variant         CHAR(1) NOT NULL,      -- A or B
    signal_types    TEXT[],                -- which signal types this prompt covers
    language        VARCHAR(10),           -- ru | en | both
    system_prompt   TEXT NOT NULL,
    rationale       TEXT,                  -- why this version was created
    is_active       BOOLEAN DEFAULT TRUE,
    reply_rate      DECIMAL(6,4),          -- tracked post-deploy
    sequences_count INT DEFAULT 0,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    retired_at      TIMESTAMPTZ
);

-- ── A/B Feedback ─────────────────────────────────────────────────────────────
CREATE TABLE ab_results (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    sequence_id     UUID NOT NULL REFERENCES sequences(id) ON DELETE CASCADE,
    prompt_variant  CHAR(1) NOT NULL,
    prompt_version  INT NOT NULL,
    signal_type     VARCHAR(50),
    language        VARCHAR(10),
    opened          BOOLEAN DEFAULT FALSE,
    replied         BOOLEAN DEFAULT FALSE,
    reply_sentiment VARCHAR(20),          -- positive | negative | neutral
    days_to_reply   INT,
    recorded_at     TIMESTAMPTZ DEFAULT NOW()
);

-- ── Analytics Snapshots ───────────────────────────────────────────────────────
CREATE TABLE signal_analytics (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    snapshot_date   DATE NOT NULL DEFAULT CURRENT_DATE,
    signal_type     VARCHAR(50) NOT NULL,
    language        VARCHAR(10),
    signals_received INT DEFAULT 0,
    sequences_generated INT DEFAULT 0,
    emails_sent     INT DEFAULT 0,
    opens           INT DEFAULT 0,
    replies         INT DEFAULT 0,
    qualified_meetings INT DEFAULT 0,
    open_rate       DECIMAL(6,4),
    reply_rate      DECIMAL(6,4),
    cost_per_sequence DECIMAL(8,4),
    UNIQUE(snapshot_date, signal_type, language)
);

-- ── Indexes ───────────────────────────────────────────────────────────────────
CREATE INDEX idx_signals_type ON signals(signal_type);
CREATE INDEX idx_signals_created ON signals(created_at DESC);
CREATE INDEX idx_signals_priority ON signals(priority);
CREATE INDEX idx_sequences_status ON sequences(status);
CREATE INDEX idx_sequences_signal ON sequences(signal_id);
CREATE INDEX idx_touchpoints_sequence ON touchpoints(sequence_id);
CREATE INDEX idx_touchpoints_status ON touchpoints(status);
CREATE INDEX idx_touchpoints_scheduled ON touchpoints(scheduled_at) WHERE status = 'pending';
CREATE INDEX idx_ab_results_variant ON ab_results(prompt_variant, signal_type);
