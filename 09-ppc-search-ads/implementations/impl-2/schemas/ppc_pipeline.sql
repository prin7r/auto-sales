-- V6 Custom Python Microservice — PPC Pipeline PostgreSQL Schema
-- Database: ppc_pipeline

-- ── Campaigns ────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS campaigns (
    id                  SERIAL PRIMARY KEY,
    platform            TEXT NOT NULL CHECK (platform IN ('google_ads', 'yandex_direct')),
    platform_campaign_id TEXT NOT NULL,
    campaign_name       TEXT,
    status              TEXT,
    daily_budget        NUMERIC(12,2),
    bidding_strategy    TEXT,
    target_cpa          NUMERIC(12,2),
    currency            TEXT DEFAULT 'RUB',
    created_at          TIMESTAMPTZ DEFAULT NOW(),
    updated_at          TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(platform, platform_campaign_id)
);

-- ── Daily Campaign Stats ──────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS campaign_stats (
    id                  SERIAL PRIMARY KEY,
    campaign_id         INTEGER REFERENCES campaigns(id),
    platform            TEXT NOT NULL,
    platform_campaign_id TEXT NOT NULL,
    stat_date           DATE NOT NULL,
    impressions         INTEGER DEFAULT 0,
    clicks              INTEGER DEFAULT 0,
    cost                NUMERIC(12,2) DEFAULT 0,
    conversions         NUMERIC(8,2) DEFAULT 0,
    conversion_value    NUMERIC(12,2) DEFAULT 0,
    ctr                 NUMERIC(8,4),
    avg_cpc             NUMERIC(10,2),
    cpa                 NUMERIC(10,2),
    roas                NUMERIC(8,4),
    quality_score       NUMERIC(4,1),
    impression_share    NUMERIC(6,4),
    fetched_at          TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(platform, platform_campaign_id, stat_date)
);

-- ── Negative Keywords ─────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS negative_keywords (
    id                      SERIAL PRIMARY KEY,
    platform                TEXT NOT NULL CHECK (platform IN ('google_ads', 'yandex_direct', 'both')),
    platform_campaign_id    TEXT,
    keyword                 TEXT NOT NULL,
    match_type              TEXT DEFAULT 'broad' CHECK (match_type IN ('broad','phrase','exact')),
    added_by                TEXT DEFAULT 'auto_claude'
                            CHECK (added_by IN ('auto_claude', 'human', 'import')),
    claude_classification   TEXT CHECK (claude_classification IN ('irrelevant', 'competitor', 'uncertain', NULL)),
    claude_confidence       NUMERIC(4,3),
    sqr_clicks              INTEGER,
    sqr_impressions         INTEGER,
    sqr_cost                NUMERIC(10,2),
    approved                BOOLEAN DEFAULT TRUE,
    platform_confirmed      BOOLEAN DEFAULT FALSE,
    platform_list_id        TEXT,
    added_at                TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(platform, platform_campaign_id, keyword, match_type)
);

-- ── Search Query Report Raw ───────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS sqr_terms (
    id                  SERIAL PRIMARY KEY,
    platform            TEXT NOT NULL,
    platform_campaign_id TEXT,
    term                TEXT NOT NULL,
    date_from           DATE,
    date_to             DATE,
    impressions         INTEGER DEFAULT 0,
    clicks              INTEGER DEFAULT 0,
    cost                NUMERIC(10,2) DEFAULT 0,
    conversions         NUMERIC(6,2) DEFAULT 0,
    cpa                 NUMERIC(10,2),
    classification      TEXT,
    confidence          NUMERIC(4,3),
    action_taken        TEXT DEFAULT 'pending'
                        CHECK (action_taken IN ('pending','added_negative','kept','flagged','skipped')),
    processed_at        TIMESTAMPTZ,
    fetched_at          TIMESTAMPTZ DEFAULT NOW()
);

-- ── Offline Conversions ───────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS offline_conversions (
    id                  SERIAL PRIMARY KEY,
    platform            TEXT NOT NULL CHECK (platform IN ('google_ads', 'yandex_direct')),
    crm_source          TEXT NOT NULL CHECK (crm_source IN ('hubspot', 'amocrm')),
    crm_deal_id         TEXT NOT NULL,
    crm_deal_value      NUMERIC(12,2),
    crm_closed_at       TIMESTAMPTZ,
    -- Google Ads fields
    gclid               TEXT,
    google_conversion_action TEXT,
    google_upload_status TEXT,
    google_uploaded_at  TIMESTAMPTZ,
    -- Yandex.Direct fields
    yclid               TEXT,
    metrica_goal_id     TEXT,
    metrica_upload_status TEXT,
    metrica_uploaded_at TIMESTAMPTZ,
    -- Sync metadata
    synced_at           TIMESTAMPTZ DEFAULT NOW(),
    error_message       TEXT,
    UNIQUE(crm_source, crm_deal_id, platform)
);

-- ── RSA Copy Variants ─────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS rsa_copy (
    id                  SERIAL PRIMARY KEY,
    platform            TEXT NOT NULL,
    persona             TEXT NOT NULL,
    headline_1          TEXT,
    headline_2          TEXT,
    headline_3          TEXT,
    headline_4          TEXT,
    headline_5          TEXT,
    description_1       TEXT,
    description_2       TEXT,
    description_3       TEXT,
    description_4       TEXT,
    generation_model    TEXT,
    status              TEXT DEFAULT 'pending_review'
                        CHECK (status IN ('pending_review','approved','uploaded','paused','enabled','rejected')),
    platform_ad_id      TEXT,
    platform_campaign_id TEXT,
    performance_score   NUMERIC(4,2),
    impressions         INTEGER DEFAULT 0,
    clicks              INTEGER DEFAULT 0,
    conversions         INTEGER DEFAULT 0,
    generated_at        TIMESTAMPTZ DEFAULT NOW(),
    approved_at         TIMESTAMPTZ,
    uploaded_at         TIMESTAMPTZ
);

-- ── CPA Alerts ────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS cpa_alerts (
    id                  SERIAL PRIMARY KEY,
    platform            TEXT NOT NULL,
    platform_campaign_id TEXT NOT NULL,
    campaign_name       TEXT,
    alert_type          TEXT NOT NULL
                        CHECK (alert_type IN ('cpa_deviation','budget_pacing','zero_conversions','high_cpc')),
    baseline_cpa        NUMERIC(10,2),
    current_cpa         NUMERIC(10,2),
    deviation_pct       NUMERIC(6,2),
    budget_consumed_pct NUMERIC(6,2),
    slack_message_sent  BOOLEAN DEFAULT FALSE,
    resolved            BOOLEAN DEFAULT FALSE,
    alert_date          DATE DEFAULT CURRENT_DATE,
    created_at          TIMESTAMPTZ DEFAULT NOW()
);

-- ── Audit Log ─────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS audit_log (
    id              SERIAL PRIMARY KEY,
    action          TEXT NOT NULL,
    platform        TEXT,
    entity_type     TEXT,
    entity_id       TEXT,
    old_value       JSONB,
    new_value       JSONB,
    performed_by    TEXT DEFAULT 'microservice',
    success         BOOLEAN DEFAULT TRUE,
    error_message   TEXT,
    metadata        JSONB,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- ── Scheduler Runs ────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS scheduler_runs (
    id              SERIAL PRIMARY KEY,
    job_name        TEXT NOT NULL,
    status          TEXT CHECK (status IN ('running','success','failed','skipped')),
    started_at      TIMESTAMPTZ DEFAULT NOW(),
    completed_at    TIMESTAMPTZ,
    duration_ms     INTEGER,
    records_processed INTEGER DEFAULT 0,
    error_message   TEXT,
    metadata        JSONB
);

-- ── Indexes ───────────────────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_stats_date ON campaign_stats(stat_date DESC);
CREATE INDEX IF NOT EXISTS idx_stats_platform ON campaign_stats(platform, platform_campaign_id);
CREATE INDEX IF NOT EXISTS idx_negatives_platform ON negative_keywords(platform);
CREATE INDEX IF NOT EXISTS idx_negatives_keyword ON negative_keywords(keyword);
CREATE INDEX IF NOT EXISTS idx_sqr_terms_action ON sqr_terms(action_taken);
CREATE INDEX IF NOT EXISTS idx_sqr_terms_platform ON sqr_terms(platform, date_from);
CREATE INDEX IF NOT EXISTS idx_offline_conv_crm ON offline_conversions(crm_source, crm_deal_id);
CREATE INDEX IF NOT EXISTS idx_offline_conv_status ON offline_conversions(google_upload_status, metrica_upload_status);
CREATE INDEX IF NOT EXISTS idx_rsa_status ON rsa_copy(status);
CREATE INDEX IF NOT EXISTS idx_alerts_date ON cpa_alerts(alert_date DESC);
CREATE INDEX IF NOT EXISTS idx_audit_created ON audit_log(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_scheduler_runs ON scheduler_runs(job_name, started_at DESC);

-- ── Helper views ──────────────────────────────────────────────────────────────
CREATE OR REPLACE VIEW negative_keyword_summary AS
SELECT
    platform,
    added_by,
    COUNT(*) AS total_keywords,
    AVG(claude_confidence) AS avg_confidence,
    SUM(sqr_clicks) AS total_clicks_saved,
    SUM(sqr_cost) AS total_cost_saved
FROM negative_keywords
WHERE approved = TRUE
GROUP BY platform, added_by;

CREATE OR REPLACE VIEW weekly_sqr_classification AS
SELECT
    platform,
    classification,
    action_taken,
    COUNT(*) AS term_count,
    AVG(confidence) AS avg_confidence,
    SUM(clicks) AS total_clicks,
    SUM(cost) AS total_cost
FROM sqr_terms
WHERE fetched_at > NOW() - INTERVAL '7 days'
GROUP BY platform, classification, action_taken
ORDER BY term_count DESC;
