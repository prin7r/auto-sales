-- ============================================================
-- Meta + Google Dual System — Ads Analytics Schema
-- ============================================================

-- Switch to ads_analytics database (created by 00-init-dbs.sh)
\c ads_analytics;

-- Campaign metrics — raw data from API
CREATE TABLE IF NOT EXISTS campaign_metrics (
    id              SERIAL PRIMARY KEY,
    collected_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    date_from       DATE NOT NULL,
    date_to         DATE NOT NULL,
    platform        VARCHAR(20) NOT NULL,       -- 'google' | 'meta'
    campaign_id     VARCHAR(100) NOT NULL,
    campaign_name   TEXT,
    status          VARCHAR(50),

    -- Financial
    spend_usd       NUMERIC(12,2) DEFAULT 0,
    budget_usd      NUMERIC(12,2) DEFAULT 0,

    -- Performance
    impressions     BIGINT DEFAULT 0,
    clicks          INTEGER DEFAULT 0,
    conversions     NUMERIC(10,2) DEFAULT 0,
    conversion_value_usd NUMERIC(12,2) DEFAULT 0,

    -- Derived metrics
    roas            NUMERIC(8,3) DEFAULT 0,
    cpa_usd         NUMERIC(10,2) DEFAULT 0,
    ctr_pct         NUMERIC(6,3) DEFAULT 0,
    cpm_usd         NUMERIC(10,2) DEFAULT 0,
    avg_cpc_usd     NUMERIC(10,2) DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_metrics_platform_date ON campaign_metrics(platform, date_from);
CREATE INDEX IF NOT EXISTS idx_metrics_campaign ON campaign_metrics(campaign_id, date_from);
CREATE INDEX IF NOT EXISTS idx_metrics_collected ON campaign_metrics(collected_at);

-- Budget change history
CREATE TABLE IF NOT EXISTS budget_changes (
    id              SERIAL PRIMARY KEY,
    changed_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    platform        VARCHAR(20) NOT NULL,
    campaign_id     VARCHAR(100),
    action          VARCHAR(50),                -- 'shift_to_google' | 'shift_to_meta' | 'maintain' | 'no_change'
    direction       VARCHAR(50),                -- 'meta→google' | 'google→meta'
    shift_pct       NUMERIC(5,2) DEFAULT 0,
    shift_amount_usd NUMERIC(10,2) DEFAULT 0,
    old_budget_usd  NUMERIC(10,2),
    new_budget_usd  NUMERIC(10,2),
    google_roas     NUMERIC(8,3),
    meta_roas       NUMERIC(8,3),
    triggered_by    VARCHAR(50) DEFAULT 'n8n_auto',
    message         TEXT,
    dry_run         BOOLEAN DEFAULT FALSE
);

-- Conversion upload log
CREATE TABLE IF NOT EXISTS conversion_uploads (
    id              SERIAL PRIMARY KEY,
    uploaded_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    platform        VARCHAR(20) NOT NULL,       -- 'google' | 'meta'
    deal_id         VARCHAR(100),
    event_name      VARCHAR(50),                -- 'Lead' | 'MQL' | 'Purchase' | 'Deal Won'
    conversion_value_usd NUMERIC(12,2) DEFAULT 0,
    gclid           VARCHAR(200),
    email_hash      VARCHAR(64),                -- SHA-256 of email
    status          VARCHAR(20) DEFAULT 'uploaded',
    api_response    JSONB
);

CREATE INDEX IF NOT EXISTS idx_conv_platform_date ON conversion_uploads(platform, uploaded_at);

-- Audience sync log
CREATE TABLE IF NOT EXISTS audience_sync_log (
    id              SERIAL PRIMARY KEY,
    synced_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    platform        VARCHAR(20) NOT NULL,
    audience_id     VARCHAR(100),
    audience_name   TEXT,
    total_contacts  INTEGER DEFAULT 0,
    uploaded        INTEGER DEFAULT 0,
    skipped         INTEGER DEFAULT 0,
    status          VARCHAR(20),
    error_message   TEXT
);

-- Daily performance snapshots (aggregated)
CREATE TABLE IF NOT EXISTS daily_performance (
    id              SERIAL PRIMARY KEY,
    report_date     DATE NOT NULL,
    platform        VARCHAR(20) NOT NULL,
    total_spend_usd NUMERIC(12,2) DEFAULT 0,
    total_conversions NUMERIC(10,2) DEFAULT 0,
    total_conv_value_usd NUMERIC(12,2) DEFAULT 0,
    roas            NUMERIC(8,3) DEFAULT 0,
    cpa_usd         NUMERIC(10,2) DEFAULT 0,
    campaigns_count INTEGER DEFAULT 0,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(report_date, platform)
);

-- ============================================================
-- Views
-- ============================================================

-- 7-day ROAS comparison
CREATE OR REPLACE VIEW v_roas_comparison_7d AS
SELECT
    platform,
    SUM(spend_usd) as total_spend,
    SUM(conversions) as total_conversions,
    SUM(conversion_value_usd) as total_conv_value,
    CASE WHEN SUM(spend_usd) > 0
         THEN ROUND(SUM(conversion_value_usd) / SUM(spend_usd), 3)
         ELSE 0
    END as roas_7d,
    CASE WHEN SUM(conversions) > 0
         THEN ROUND(SUM(spend_usd) / SUM(conversions), 2)
         ELSE 0
    END as cpa_7d
FROM campaign_metrics
WHERE date_from >= CURRENT_DATE - INTERVAL '7 days'
GROUP BY platform;

-- Budget change history (last 30 days)
CREATE OR REPLACE VIEW v_budget_history_30d AS
SELECT
    changed_at::date as change_date,
    action,
    direction,
    shift_pct,
    shift_amount_usd,
    google_roas,
    meta_roas,
    message
FROM budget_changes
WHERE changed_at >= NOW() - INTERVAL '30 days'
ORDER BY changed_at DESC;

-- Blended performance dashboard
CREATE OR REPLACE VIEW v_blended_performance AS
SELECT
    report_date,
    SUM(total_spend_usd) as total_spend,
    SUM(total_conversions) as total_conversions,
    SUM(total_conv_value_usd) as total_conv_value,
    CASE WHEN SUM(total_spend_usd) > 0
         THEN ROUND(SUM(total_conv_value_usd) / SUM(total_spend_usd), 3)
         ELSE 0
    END as blended_roas
FROM daily_performance
WHERE report_date >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY report_date
ORDER BY report_date DESC;
