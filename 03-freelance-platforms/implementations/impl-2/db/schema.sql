-- ============================================================
-- Freelance Leads Data Warehouse Schema
-- SaaS Hybrid RU+Global — Optional local tracking DB
-- ============================================================

-- Create leads database (separate from n8n DB)
-- Run this manually or extend docker-compose to create second DB

CREATE TABLE IF NOT EXISTS job_leads (
    id              SERIAL PRIMARY KEY,
    platform        VARCHAR(50) NOT NULL,          -- 'upwork', 'kwork', 'fl.ru', 'freelance.ru', 'profi.ru'
    external_id     VARCHAR(255),                  -- Platform-native job ID
    title           TEXT NOT NULL,
    description     TEXT,
    budget_min      NUMERIC(12,2),
    budget_max      NUMERIC(12,2),
    budget_currency VARCHAR(10) DEFAULT 'USD',
    budget_type     VARCHAR(20),                   -- 'hourly', 'fixed'
    client_rating   NUMERIC(3,2),
    client_spent    NUMERIC(12,2),                 -- Total client spent on platform
    proposals_count INTEGER,                       -- Number of bids already submitted
    posted_at       TIMESTAMPTZ,
    url             TEXT,
    source          VARCHAR(50),                   -- 'vollna', 'worksonar', 'flaks', 'rss'

    -- Scoring
    ai_score        INTEGER CHECK (ai_score BETWEEN 1 AND 10),
    ai_rationale    TEXT,

    -- Processing status
    status          VARCHAR(30) DEFAULT 'new',     -- 'new', 'scored', 'notified', 'approved', 'submitted', 'skipped', 'won', 'lost'

    -- Proposal
    proposal_draft  TEXT,
    proposal_final  TEXT,
    proposal_sent_at TIMESTAMPTZ,

    -- CRM
    hubspot_deal_id VARCHAR(100),

    -- Metadata
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_job_leads_platform ON job_leads(platform);
CREATE INDEX IF NOT EXISTS idx_job_leads_status ON job_leads(status);
CREATE INDEX IF NOT EXISTS idx_job_leads_ai_score ON job_leads(ai_score);
CREATE INDEX IF NOT EXISTS idx_job_leads_created_at ON job_leads(created_at);
CREATE UNIQUE INDEX IF NOT EXISTS idx_job_leads_platform_external ON job_leads(platform, external_id)
    WHERE external_id IS NOT NULL;

-- Proposals log
CREATE TABLE IF NOT EXISTS proposals (
    id              SERIAL PRIMARY KEY,
    job_lead_id     INTEGER REFERENCES job_leads(id),
    version         INTEGER DEFAULT 1,
    content         TEXT NOT NULL,
    model_used      VARCHAR(100),
    approved_by     VARCHAR(100),                  -- 'telegram_user_id'
    submitted_at    TIMESTAMPTZ,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- HubSpot sync log
CREATE TABLE IF NOT EXISTS hubspot_sync_log (
    id              SERIAL PRIMARY KEY,
    job_lead_id     INTEGER REFERENCES job_leads(id),
    hubspot_deal_id VARCHAR(100),
    action          VARCHAR(50),                   -- 'created', 'updated', 'stage_changed'
    old_stage       VARCHAR(100),
    new_stage       VARCHAR(100),
    synced_at       TIMESTAMPTZ DEFAULT NOW()
);

-- Daily metrics snapshot
CREATE TABLE IF NOT EXISTS daily_metrics (
    id              SERIAL PRIMARY KEY,
    date            DATE NOT NULL UNIQUE,
    platform        VARCHAR(50),
    jobs_seen       INTEGER DEFAULT 0,
    jobs_scored     INTEGER DEFAULT 0,
    jobs_notified   INTEGER DEFAULT 0,
    proposals_sent  INTEGER DEFAULT 0,
    replies_received INTEGER DEFAULT 0,
    deals_won       INTEGER DEFAULT 0,
    avg_score       NUMERIC(4,2),
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Auto-update updated_at
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER job_leads_updated_at
    BEFORE UPDATE ON job_leads
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

-- View: Today's pipeline
CREATE OR REPLACE VIEW v_today_pipeline AS
SELECT
    platform,
    status,
    COUNT(*) as count,
    AVG(ai_score) as avg_score,
    MAX(ai_score) as max_score
FROM job_leads
WHERE DATE(created_at) = CURRENT_DATE
GROUP BY platform, status
ORDER BY platform, status;

-- View: Top opportunities (score >= 7, not yet submitted)
CREATE OR REPLACE VIEW v_top_opportunities AS
SELECT
    id,
    platform,
    title,
    budget_min,
    budget_max,
    budget_currency,
    client_rating,
    ai_score,
    ai_rationale,
    url,
    created_at
FROM job_leads
WHERE ai_score >= 7
  AND status IN ('scored', 'notified')
  AND created_at >= NOW() - INTERVAL '24 hours'
ORDER BY ai_score DESC, created_at DESC;
