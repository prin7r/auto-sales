-- AI Creative Factory — PostgreSQL Schema
-- Channel 04: Targeted Ads — Implementation 3

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ── Campaign Briefs ──────────────────────────────────────────────────────────
CREATE TABLE briefs (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    icp             TEXT NOT NULL,
    offer           TEXT NOT NULL,
    kpi             VARCHAR(50) NOT NULL,
    platforms       TEXT[] NOT NULL,       -- {meta, google, vk, linkedin}
    budget_usd      DECIMAL(10,2),
    language        VARCHAR(10) DEFAULT 'ru', -- ru | en | both
    competitor_brands TEXT[],
    brand_voice     TEXT,
    status          VARCHAR(30) DEFAULT 'pending',
                    -- pending → generating → staged → approved → deployed → completed
    competitive_intel_json JSONB,          -- latest intel snapshot used
    drive_folder_url TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    approved_at     TIMESTAMPTZ,
    deployed_at     TIMESTAMPTZ
);

-- ── Creative Directions ──────────────────────────────────────────────────────
CREATE TABLE creative_directions (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    brief_id        UUID NOT NULL REFERENCES briefs(id) ON DELETE CASCADE,
    direction_index SMALLINT NOT NULL,     -- 1..5
    angle           TEXT NOT NULL,         -- e.g. "Pain-focused: data chaos"
    hook            TEXT NOT NULL,
    emotional_angle TEXT,
    recommended_format TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- ── Creatives ────────────────────────────────────────────────────────────────
CREATE TABLE creatives (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    brief_id        UUID NOT NULL REFERENCES briefs(id) ON DELETE CASCADE,
    direction_id    UUID REFERENCES creative_directions(id),
    platform        VARCHAR(20) NOT NULL,  -- meta | google | vk | linkedin
    format          VARCHAR(50),           -- 1080x1080 | RSA | 1200x628 | etc
    headline        TEXT,
    description     TEXT,
    body_copy       TEXT,
    cta             VARCHAR(100),
    image_prompt    TEXT,
    image_url       TEXT,                  -- local storage or Drive URL
    drive_file_id   TEXT,
    platform_ad_id  TEXT,                  -- ID once deployed to platform
    status          VARCHAR(30) DEFAULT 'generating',
                    -- generating → staged → approved | rejected → active → paused | winner
    approved_by     TEXT,
    rejection_reason TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    deployed_at     TIMESTAMPTZ
);

-- ── A/B Performance Metrics ──────────────────────────────────────────────────
CREATE TABLE creative_metrics (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    creative_id     UUID NOT NULL REFERENCES creatives(id) ON DELETE CASCADE,
    platform        VARCHAR(20) NOT NULL,
    metric_date     DATE NOT NULL,
    impressions     BIGINT DEFAULT 0,
    clicks          BIGINT DEFAULT 0,
    ctr             DECIMAL(8,6),
    spend_usd       DECIMAL(10,2),
    conversions     INT DEFAULT 0,
    cpa_usd         DECIMAL(10,2),
    roas            DECIMAL(8,4),
    fetched_at      TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(creative_id, metric_date)
);

-- ── Competitive Intelligence Reports ────────────────────────────────────────
CREATE TABLE competitive_intel (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    run_date        DATE NOT NULL DEFAULT CURRENT_DATE,
    brands_analyzed TEXT[],
    countries       TEXT[],
    total_ads_found INT,
    top_hooks       JSONB,                 -- [{hook, count, example_ad_id}]
    top_ctas        JSONB,
    winning_formats JSONB,
    emotional_angles JSONB,
    raw_apify_dataset_id TEXT,
    analysis_json   JSONB,
    summary_text    TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- ── Creative Library (winners archive) ──────────────────────────────────────
CREATE TABLE creative_library (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    creative_id     UUID REFERENCES creatives(id),
    platform        VARCHAR(20) NOT NULL,
    hook_type       VARCHAR(100),
    audience_segment TEXT,
    format          VARCHAR(50),
    headline        TEXT,
    peak_ctr        DECIMAL(8,6),
    peak_roas       DECIMAL(8,4),
    runs_count      INT DEFAULT 1,
    added_at        TIMESTAMPTZ DEFAULT NOW()
);

-- ── Indexes ──────────────────────────────────────────────────────────────────
CREATE INDEX idx_briefs_status ON briefs(status);
CREATE INDEX idx_creatives_brief ON creatives(brief_id);
CREATE INDEX idx_creatives_status ON creatives(status);
CREATE INDEX idx_creatives_platform ON creatives(platform);
CREATE INDEX idx_metrics_creative_date ON creative_metrics(creative_id, metric_date);
CREATE INDEX idx_intel_run_date ON competitive_intel(run_date DESC);
