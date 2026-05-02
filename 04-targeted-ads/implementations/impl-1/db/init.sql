-- Full Russian Stack — PostgreSQL Schema
-- Applied on first container start

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Campaigns
CREATE TABLE IF NOT EXISTS campaigns (
    id              SERIAL PRIMARY KEY,
    external_id     VARCHAR(128) UNIQUE NOT NULL,
    platform        VARCHAR(32)  NOT NULL CHECK (platform IN ('yandex_direct','vk_ads','telegram_ads')),
    name            VARCHAR(512) NOT NULL,
    status          VARCHAR(32)  NOT NULL DEFAULT 'active',
    daily_budget    NUMERIC(14,2) DEFAULT 0,
    total_spent     NUMERIC(14,2) DEFAULT 0,
    impressions     BIGINT DEFAULT 0,
    clicks          BIGINT DEFAULT 0,
    leads           INTEGER DEFAULT 0,
    revenue         NUMERIC(14,2) DEFAULT 0,
    romi            NUMERIC(8,2) DEFAULT 0,
    ctr             NUMERIC(8,4) DEFAULT 0,
    cpl             NUMERIC(14,2) DEFAULT 0,
    meta            JSONB DEFAULT '{}',
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Budget change audit log
CREATE TABLE IF NOT EXISTS budget_events (
    id          SERIAL PRIMARY KEY,
    campaign_id INTEGER REFERENCES campaigns(id) ON DELETE CASCADE,
    old_budget  NUMERIC(14,2) NOT NULL,
    new_budget  NUMERIC(14,2) NOT NULL,
    reason      TEXT,
    triggered_by VARCHAR(128) DEFAULT 'auto',
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

-- Audience segments
CREATE TABLE IF NOT EXISTS audience_segments (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(256) NOT NULL,
    crm_filter  JSONB DEFAULT '{}',
    platform    VARCHAR(32) NOT NULL,
    external_id VARCHAR(128),
    size        INTEGER DEFAULT 0,
    last_synced TIMESTAMPTZ,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

-- Offline conversions log
CREATE TABLE IF NOT EXISTS offline_conversions (
    id          SERIAL PRIMARY KEY,
    yclid       VARCHAR(256),
    gclid       VARCHAR(256),
    deal_id     VARCHAR(128),
    platform    VARCHAR(32),
    revenue     NUMERIC(14,2) DEFAULT 0,
    goal_id     INTEGER,
    uploaded_at TIMESTAMPTZ,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

-- Daily ROMI snapshots for trending
CREATE TABLE IF NOT EXISTS romi_snapshots (
    id              SERIAL PRIMARY KEY,
    snapshot_date   DATE NOT NULL,
    channel         VARCHAR(64) NOT NULL,
    spend           NUMERIC(14,2) DEFAULT 0,
    revenue         NUMERIC(14,2) DEFAULT 0,
    leads           INTEGER DEFAULT 0,
    romi            NUMERIC(8,2) DEFAULT 0,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (snapshot_date, channel)
);

-- Celery task log (optional, for auditing)
CREATE TABLE IF NOT EXISTS task_log (
    id          SERIAL PRIMARY KEY,
    task_name   VARCHAR(256) NOT NULL,
    task_id     UUID,
    status      VARCHAR(32) DEFAULT 'pending',
    result      JSONB,
    error       TEXT,
    started_at  TIMESTAMPTZ,
    finished_at TIMESTAMPTZ,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

-- Indices
CREATE INDEX IF NOT EXISTS idx_campaigns_platform ON campaigns(platform);
CREATE INDEX IF NOT EXISTS idx_campaigns_status ON campaigns(status);
CREATE INDEX IF NOT EXISTS idx_budget_events_campaign ON budget_events(campaign_id);
CREATE INDEX IF NOT EXISTS idx_romi_snapshots_date ON romi_snapshots(snapshot_date);
CREATE INDEX IF NOT EXISTS idx_offline_conv_yclid ON offline_conversions(yclid);
