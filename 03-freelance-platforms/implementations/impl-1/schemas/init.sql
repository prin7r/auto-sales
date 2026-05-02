-- =============================================================================
-- Freelance Lead Monitor — PostgreSQL Schema
-- =============================================================================
-- Used when running docker-compose --profile postgres up
-- Replaces Google Sheets for high-volume (> 500 jobs/day) deployments
-- =============================================================================

-- ---------------------------------------------------------------------------
-- Deduplication store (replaces jobs_seen sheet tab)
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS jobs_seen (
    job_id      VARCHAR(100) PRIMARY KEY,
    platform    VARCHAR(20)  NOT NULL,
    seen_at     TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_jobs_seen_platform ON jobs_seen (platform);
CREATE INDEX IF NOT EXISTS idx_jobs_seen_seen_at ON jobs_seen (seen_at);

-- ---------------------------------------------------------------------------
-- Full audit log (replaces jobs_log sheet tab)
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS jobs_log (
    id               SERIAL PRIMARY KEY,
    job_id           VARCHAR(100) NOT NULL UNIQUE,
    platform         VARCHAR(20)  NOT NULL,
    title            VARCHAR(300) NOT NULL,
    url              TEXT         NOT NULL,
    budget           VARCHAR(100),
    description      TEXT,
    category         VARCHAR(100),
    score            SMALLINT     NOT NULL DEFAULT 0,
    score_rationale  TEXT,
    key_skills       TEXT,         -- comma-separated
    budget_assessment VARCHAR(20),
    red_flags        TEXT,         -- comma-separated
    published_at     TIMESTAMPTZ,
    scored_at        TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    status           VARCHAR(30)  NOT NULL DEFAULT 'new',

    CONSTRAINT score_range CHECK (score BETWEEN 0 AND 10),
    CONSTRAINT valid_platform CHECK (platform IN ('upwork', 'freelancer', 'guru', 'pph', 'unknown')),
    CONSTRAINT valid_status CHECK (status IN ('new', 'reviewed', 'applied', 'skipped', 'hired', 'declined'))
);

CREATE INDEX IF NOT EXISTS idx_jobs_log_platform ON jobs_log (platform);
CREATE INDEX IF NOT EXISTS idx_jobs_log_score ON jobs_log (score);
CREATE INDEX IF NOT EXISTS idx_jobs_log_scored_at ON jobs_log (scored_at);
CREATE INDEX IF NOT EXISTS idx_jobs_log_status ON jobs_log (status);

-- ---------------------------------------------------------------------------
-- Proposals (replaces proposals sheet tab)
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS proposals (
    id                    SERIAL PRIMARY KEY,
    job_id                VARCHAR(100) NOT NULL UNIQUE REFERENCES jobs_log(job_id),
    platform              VARCHAR(20)  NOT NULL,
    title                 VARCHAR(300) NOT NULL,
    url                   TEXT         NOT NULL,
    budget                VARCHAR(100),
    score                 SMALLINT     NOT NULL,
    score_rationale       TEXT,
    proposal_text         TEXT         NOT NULL,
    hook_question         TEXT,
    estimated_hours       SMALLINT,
    suggested_rate        VARCHAR(100),
    status                VARCHAR(30)  NOT NULL DEFAULT 'pending_review',
    generated_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW(),

    -- Filled in manually / via webhook after interaction
    submitted_at          TIMESTAMPTZ,
    client_viewed         BOOLEAN,
    client_replied        BOOLEAN,
    outcome               VARCHAR(30),
    notes                 TEXT,

    CONSTRAINT valid_proposal_status CHECK (status IN (
        'pending_review', 'approved', 'edited', 'submitted', 'skipped', 'withdrawn'
    )),
    CONSTRAINT valid_outcome CHECK (outcome IN ('hired', 'declined', 'no_response') OR outcome IS NULL)
);

CREATE INDEX IF NOT EXISTS idx_proposals_status ON proposals (status);
CREATE INDEX IF NOT EXISTS idx_proposals_platform ON proposals (platform);
CREATE INDEX IF NOT EXISTS idx_proposals_generated_at ON proposals (generated_at);

-- ---------------------------------------------------------------------------
-- Daily metrics rollup (for dashboard / reporting)
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS pipeline_metrics (
    id                    SERIAL PRIMARY KEY,
    metric_date           DATE        NOT NULL,
    platform              VARCHAR(20) NOT NULL,
    jobs_fetched          INT         NOT NULL DEFAULT 0,
    jobs_new              INT         NOT NULL DEFAULT 0,
    jobs_scored           INT         NOT NULL DEFAULT 0,
    jobs_above_threshold  INT         NOT NULL DEFAULT 0,
    proposals_generated   INT         NOT NULL DEFAULT 0,
    proposals_sent        INT         NOT NULL DEFAULT 0,
    avg_score             NUMERIC(4,2),
    api_cost_usd          NUMERIC(8,4),
    created_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (metric_date, platform)
);

-- ---------------------------------------------------------------------------
-- Useful views
-- ---------------------------------------------------------------------------

-- Today's high-value leads
CREATE OR REPLACE VIEW v_todays_leads AS
SELECT
    j.job_id,
    j.platform,
    j.title,
    j.url,
    j.budget,
    j.score,
    j.score_rationale,
    j.key_skills,
    p.status        AS proposal_status,
    p.submitted_at
FROM jobs_log j
LEFT JOIN proposals p ON j.job_id = p.job_id
WHERE j.score >= 7
  AND j.scored_at >= CURRENT_DATE
ORDER BY j.score DESC, j.scored_at DESC;

-- Conversion funnel summary
CREATE OR REPLACE VIEW v_funnel_summary AS
SELECT
    platform,
    COUNT(*)                                              AS total_jobs,
    COUNT(*) FILTER (WHERE score >= 7)                    AS qualified,
    COUNT(p.job_id)                                       AS proposals_generated,
    COUNT(p.job_id) FILTER (WHERE p.status = 'submitted') AS proposals_submitted,
    COUNT(p.job_id) FILTER (WHERE p.client_viewed = TRUE) AS client_viewed,
    COUNT(p.job_id) FILTER (WHERE p.client_replied = TRUE) AS client_replied,
    COUNT(p.job_id) FILTER (WHERE p.outcome = 'hired')    AS hired,
    ROUND(AVG(score), 2)                                  AS avg_score
FROM jobs_log j
LEFT JOIN proposals p ON j.job_id = p.job_id
WHERE j.scored_at >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY platform
ORDER BY platform;

-- ---------------------------------------------------------------------------
-- Seed data for testing (comment out in production)
-- ---------------------------------------------------------------------------

-- INSERT INTO jobs_seen (job_id, platform) VALUES ('test_001', 'upwork');
