-- ============================================================
-- PPC Pipeline — PostgreSQL Schema
-- Channel: 09 PPC Search Ads — V10 Hybrid Multi-Platform Orchestrator
-- ============================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- --------------------------------------------------------
-- Campaigns: unified campaign registry (Google + Yandex)
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS campaigns (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    platform            VARCHAR(20) NOT NULL CHECK (platform IN ('google_ads', 'yandex_direct')),
    platform_campaign_id VARCHAR(50) NOT NULL,
    name                TEXT NOT NULL,
    status              VARCHAR(20),     -- 'enabled', 'paused', 'removed'
    campaign_type       VARCHAR(30),     -- 'search', 'display', 'performance_max'
    target_cpa          NUMERIC(10,2),
    daily_budget        NUMERIC(10,2),
    currency            VARCHAR(5) DEFAULT 'USD',
    last_synced_at      TIMESTAMPTZ,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(platform, platform_campaign_id)
);

-- --------------------------------------------------------
-- Campaign metrics: daily performance snapshots
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS campaign_metrics (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    campaign_id         UUID NOT NULL REFERENCES campaigns(id) ON DELETE CASCADE,
    metric_date         DATE NOT NULL,
    impressions         BIGINT DEFAULT 0,
    clicks              BIGINT DEFAULT 0,
    cost                NUMERIC(12,4) DEFAULT 0,
    conversions         NUMERIC(10,4) DEFAULT 0,
    conversion_value    NUMERIC(12,4) DEFAULT 0,
    ctr                 NUMERIC(8,4),   -- click-through rate
    cpc                 NUMERIC(10,4),  -- cost per click
    cpa                 NUMERIC(10,4),  -- cost per acquisition
    roas                NUMERIC(8,4),   -- return on ad spend
    impression_share    NUMERIC(5,2),   -- search impression share %
    quality_score_avg   NUMERIC(4,2),   -- Google Ads quality score (avg across keywords)
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(campaign_id, metric_date)
);

CREATE INDEX IF NOT EXISTS idx_metrics_campaign ON campaign_metrics(campaign_id);
CREATE INDEX IF NOT EXISTS idx_metrics_date ON campaign_metrics(metric_date DESC);

-- --------------------------------------------------------
-- Search terms: query report data
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS search_terms (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    platform            VARCHAR(20) NOT NULL,
    campaign_id         UUID REFERENCES campaigns(id),
    term                TEXT NOT NULL,
    match_type          VARCHAR(20),
    report_date         DATE NOT NULL,
    impressions         INTEGER DEFAULT 0,
    clicks              INTEGER DEFAULT 0,
    cost                NUMERIC(10,4) DEFAULT 0,
    conversions         NUMERIC(8,4) DEFAULT 0,
    classification      VARCHAR(20)
                        CHECK (classification IN ('relevant', 'irrelevant', 'competitor', 'unclassified', NULL)),
    confidence_score    NUMERIC(4,2),  -- Claude classification confidence 0-1
    auto_negated        BOOLEAN DEFAULT FALSE,
    reviewed_at         TIMESTAMPTZ,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_sqr_platform ON search_terms(platform);
CREATE INDEX IF NOT EXISTS idx_sqr_classification ON search_terms(classification);
CREATE INDEX IF NOT EXISTS idx_sqr_date ON search_terms(report_date DESC);
CREATE INDEX IF NOT EXISTS idx_sqr_negated ON search_terms(auto_negated);

-- --------------------------------------------------------
-- Negative keywords: audit trail of all negative additions
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS negative_keywords (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    platform            VARCHAR(20) NOT NULL CHECK (platform IN ('google_ads', 'yandex_direct')),
    campaign_id         UUID REFERENCES campaigns(id),
    negative_list_id    VARCHAR(50),  -- Platform negative list/group ID
    keyword             TEXT NOT NULL,
    match_type          VARCHAR(20) DEFAULT 'broad',
    added_by            VARCHAR(20) NOT NULL CHECK (added_by IN ('auto_claude', 'manual', 'optmyzr')),
    source_term_id      UUID REFERENCES search_terms(id),
    confidence_score    NUMERIC(4,2),
    status              VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'removed', 'paused')),
    platform_response   TEXT,
    added_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    removed_at          TIMESTAMPTZ,
    UNIQUE(platform, campaign_id, keyword, match_type)
);

CREATE INDEX IF NOT EXISTS idx_negatives_platform ON negative_keywords(platform);
CREATE INDEX IF NOT EXISTS idx_negatives_campaign ON negative_keywords(campaign_id);
CREATE INDEX IF NOT EXISTS idx_negatives_keyword ON negative_keywords USING gin(to_tsvector('english', keyword));

-- --------------------------------------------------------
-- CRM conversions: offline conversion log (Google + Yandex)
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS crm_conversions (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    platform            VARCHAR(20) NOT NULL CHECK (platform IN ('google_ads', 'yandex_direct')),
    crm_source          VARCHAR(20) NOT NULL CHECK (crm_source IN ('hubspot', 'amocrm')),
    crm_deal_id         VARCHAR(100) NOT NULL,
    crm_stage           TEXT,
    conversion_action   TEXT,          -- Google Ads conversion action name / Yandex.Metrica goal name
    gclid               TEXT,          -- Google Click ID
    yclid               TEXT,          -- Yandex Click ID
    conversion_value    NUMERIC(12,2),
    currency            VARCHAR(5) DEFAULT 'USD',
    conversion_time     TIMESTAMPTZ NOT NULL,
    upload_status       VARCHAR(20) DEFAULT 'pending'
                        CHECK (upload_status IN ('pending', 'uploaded', 'failed', 'partial')),
    platform_response   TEXT,
    uploaded_at         TIMESTAMPTZ,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(platform, crm_deal_id)
);

CREATE INDEX IF NOT EXISTS idx_conversions_platform ON crm_conversions(platform);
CREATE INDEX IF NOT EXISTS idx_conversions_status ON crm_conversions(upload_status);
CREATE INDEX IF NOT EXISTS idx_conversions_time ON crm_conversions(conversion_time DESC);

-- --------------------------------------------------------
-- RSA copy: generated ad copy for review and upload
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS rsa_copy (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    platform            VARCHAR(20) NOT NULL CHECK (platform IN ('google_ads', 'yandex_direct')),
    campaign_id         UUID REFERENCES campaigns(id),
    ad_group_id         VARCHAR(50),
    persona             TEXT,           -- 'CMO B2B SaaS', 'Head of Marketing', 'Marketing Director'
    headlines           JSONB NOT NULL, -- Array of up to 15 headlines (EN) or 5 titles (YD)
    descriptions        JSONB NOT NULL, -- Array of up to 4 descriptions
    generation_model    TEXT DEFAULT 'claude-sonnet-4-6',
    status              VARCHAR(20) DEFAULT 'draft'
                        CHECK (status IN ('draft', 'pending_approval', 'approved', 'uploaded', 'paused', 'rejected')),
    platform_ad_id      VARCHAR(50),    -- ID of uploaded ad (paused)
    approval_notes      TEXT,
    generated_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    approved_at         TIMESTAMPTZ,
    uploaded_at         TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_rsa_platform ON rsa_copy(platform);
CREATE INDEX IF NOT EXISTS idx_rsa_status ON rsa_copy(status);

-- --------------------------------------------------------
-- Alerts: campaign health alerts log
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS alerts (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    platform            VARCHAR(20) NOT NULL,
    campaign_id         UUID REFERENCES campaigns(id),
    alert_type          VARCHAR(50) NOT NULL,  -- 'cpa_deviation', 'budget_80pct', 'impression_share_drop', 'quality_score_drop'
    severity            VARCHAR(10) NOT NULL CHECK (severity IN ('info', 'warning', 'critical')),
    message             TEXT NOT NULL,
    metric_value        NUMERIC(12,4),
    threshold_value     NUMERIC(12,4),
    notified_channels   TEXT[],         -- ['slack', 'telegram']
    resolved            BOOLEAN DEFAULT FALSE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    resolved_at         TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_alerts_platform ON alerts(platform);
CREATE INDEX IF NOT EXISTS idx_alerts_type ON alerts(alert_type);
CREATE INDEX IF NOT EXISTS idx_alerts_resolved ON alerts(resolved);
CREATE INDEX IF NOT EXISTS idx_alerts_created ON alerts(created_at DESC);

-- --------------------------------------------------------
-- Budget pacing: daily budget tracking
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS budget_pacing (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    campaign_id         UUID NOT NULL REFERENCES campaigns(id) ON DELETE CASCADE,
    check_date          DATE NOT NULL,
    check_time          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    daily_budget        NUMERIC(10,2),
    spend_to_date       NUMERIC(10,2),
    spend_pct           NUMERIC(5,2),
    hour_of_day         SMALLINT,       -- 0-23 hour when checked
    projected_daily     NUMERIC(10,2),  -- projected full-day spend
    status              VARCHAR(20),    -- 'on_track', 'underspending', 'overspending'
    UNIQUE(campaign_id, check_date)
);

-- --------------------------------------------------------
-- Weekly classification batches: track Claude classification runs
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS classification_batches (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    run_date            DATE NOT NULL,
    platform            VARCHAR(20) NOT NULL,
    terms_evaluated     INTEGER DEFAULT 0,
    terms_relevant      INTEGER DEFAULT 0,
    terms_irrelevant    INTEGER DEFAULT 0,
    terms_competitor    INTEGER DEFAULT 0,
    terms_auto_negated  INTEGER DEFAULT 0,
    estimated_waste_usd NUMERIC(10,2),
    claude_tokens_used  INTEGER,
    duration_seconds    INTEGER,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
