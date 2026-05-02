-- =============================================================================
-- PPC Yandex-First — PostgreSQL Schema
-- =============================================================================

-- Create n8n database
SELECT 'CREATE DATABASE n8n_ppc' WHERE NOT EXISTS (
    SELECT FROM pg_database WHERE datname = 'n8n_ppc'
)\gexec

-- Campaign daily stats (pulled from Yandex.Direct API)
CREATE TABLE IF NOT EXISTS campaign_stats (
    id SERIAL PRIMARY KEY,
    campaign_id BIGINT NOT NULL,
    campaign_name TEXT,
    date DATE NOT NULL,
    impressions BIGINT DEFAULT 0,
    clicks BIGINT DEFAULT 0,
    cost DECIMAL(15,2) DEFAULT 0,      -- in rubles
    conversions INTEGER DEFAULT 0,
    ctr DECIMAL(7,4),                  -- click-through rate
    cpa DECIMAL(12,2),                 -- cost per acquisition
    cpc DECIMAL(10,2),                 -- cost per click
    budget_daily DECIMAL(12,2),        -- daily budget
    budget_consumed_percent DECIMAL(5,2),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Negative keyword log (complete audit trail)
CREATE TABLE IF NOT EXISTS negative_keywords (
    id SERIAL PRIMARY KEY,
    keyword TEXT NOT NULL,
    campaign_id BIGINT,
    campaign_name TEXT,
    -- Source search query data
    search_query TEXT NOT NULL,        -- original search term from SQR
    query_impressions INTEGER DEFAULT 0,
    query_clicks INTEGER DEFAULT 0,
    query_cost DECIMAL(10,2) DEFAULT 0,
    query_conversions INTEGER DEFAULT 0,
    -- Classification
    classification VARCHAR(50) NOT NULL, -- irrelevant, competitor, relevant
    confidence DECIMAL(4,3),           -- 0.0-1.0
    classification_reason TEXT,
    -- Action taken
    action VARCHAR(50) DEFAULT 'pending', -- pending, added, skipped, reviewed
    yandex_negative_id BIGINT,         -- Yandex.Direct API negative ID after adding
    -- Review
    reviewed_by TEXT,
    reviewed_at TIMESTAMPTZ,
    -- Timestamp
    week_start DATE,                   -- which weekly SQR this came from
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- CRM conversion events
CREATE TABLE IF NOT EXISTS crm_conversions (
    id SERIAL PRIMARY KEY,
    source VARCHAR(50) NOT NULL,       -- amocrm, bitrix24
    deal_id BIGINT NOT NULL,
    deal_name TEXT,
    stage_from TEXT,
    stage_to TEXT,
    deal_value DECIMAL(15,2),          -- in rubles
    metrica_goal_id BIGINT,
    metrica_registered BOOLEAN DEFAULT FALSE,
    metrica_registered_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Ad copy drafts (Claude-generated RSA)
CREATE TABLE IF NOT EXISTS ad_copy_drafts (
    id SERIAL PRIMARY KEY,
    campaign_id BIGINT,
    persona VARCHAR(100),              -- B2B persona (e.g., "CMO", "Marketing Analyst")
    headlines JSONB,                   -- array of headline strings (max 15)
    descriptions JSONB,                -- array of description strings (max 4)
    yandex_ad_id BIGINT,               -- Yandex.Direct ad ID after upload
    status VARCHAR(50) DEFAULT 'draft', -- draft, pending_review, approved, active, paused
    approved_by TEXT,
    approved_at TIMESTAMPTZ,
    activated_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Weekly performance snapshots
CREATE TABLE IF NOT EXISTS weekly_snapshots (
    id SERIAL PRIMARY KEY,
    week_start DATE NOT NULL,
    total_spend DECIMAL(15,2) DEFAULT 0,
    total_clicks BIGINT DEFAULT 0,
    total_conversions INTEGER DEFAULT 0,
    avg_cpa DECIMAL(12,2),
    avg_ctr DECIMAL(7,4),
    negatives_added INTEGER DEFAULT 0,
    campaigns_count INTEGER DEFAULT 0,
    crm_leads_attributed INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Alert log
CREATE TABLE IF NOT EXISTS alert_log (
    id SERIAL PRIMARY KEY,
    alert_type VARCHAR(100) NOT NULL,  -- cpa_deviation, budget_pacing, ctr_drop
    severity VARCHAR(20) NOT NULL,     -- info, warning, critical
    campaign_id BIGINT,
    campaign_name TEXT,
    message TEXT NOT NULL,
    telegram_sent BOOLEAN DEFAULT FALSE,
    resolved BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_stats_campaign_date ON campaign_stats(campaign_id, date);
CREATE INDEX IF NOT EXISTS idx_negatives_campaign ON negative_keywords(campaign_id);
CREATE INDEX IF NOT EXISTS idx_negatives_classification ON negative_keywords(classification);
CREATE INDEX IF NOT EXISTS idx_negatives_action ON negative_keywords(action);
CREATE INDEX IF NOT EXISTS idx_negatives_week ON negative_keywords(week_start);
CREATE INDEX IF NOT EXISTS idx_crm_deal ON crm_conversions(deal_id);
CREATE INDEX IF NOT EXISTS idx_ad_copy_status ON ad_copy_drafts(status);
CREATE INDEX IF NOT EXISTS idx_alerts_type ON alert_log(alert_type, created_at);
