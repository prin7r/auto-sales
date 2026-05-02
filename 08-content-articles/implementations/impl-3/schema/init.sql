-- =============================================================================
-- Content Repurposing Engine — PostgreSQL Schema
-- =============================================================================

-- Also create n8n database
SELECT 'CREATE DATABASE n8n_repurpose' WHERE NOT EXISTS (
    SELECT FROM pg_database WHERE datname = 'n8n_repurpose'
)\gexec

-- Source articles registry
CREATE TABLE IF NOT EXISTS source_articles (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    url TEXT NOT NULL UNIQUE,
    language VARCHAR(5) DEFAULT 'ru',
    word_count INTEGER,
    published_at TIMESTAMPTZ,
    source_platform VARCHAR(50) DEFAULT 'wordpress', -- wordpress, manual
    -- Extracted intelligence
    main_arguments JSONB,          -- array of {argument, supporting_data}
    key_statistics JSONB,          -- array of {stat, source, context}
    frameworks JSONB,              -- array of {name, steps}
    reader_questions JSONB,        -- array of {question, answer}
    contrarian_insight TEXT,
    -- Processing status
    extraction_status VARCHAR(50) DEFAULT 'pending',
    repurposing_status VARCHAR(50) DEFAULT 'pending',
    airtable_record_id TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Generated content formats
CREATE TABLE IF NOT EXISTS repurposed_assets (
    id SERIAL PRIMARY KEY,
    source_article_id INTEGER REFERENCES source_articles(id),
    format VARCHAR(50) NOT NULL,  -- linkedin_post, twitter_thread, newsletter_digest, habr_adaptation, telegram_teaser, medium_article, linkedin_carousel
    content TEXT NOT NULL,
    platform VARCHAR(50),
    status VARCHAR(50) DEFAULT 'generated', -- generated, scheduled, published, failed
    -- Publication tracking
    buffer_update_id TEXT,
    beehiiv_post_id TEXT,
    medium_post_id TEXT,
    telegram_message_id BIGINT,
    scheduled_for TIMESTAMPTZ,
    published_at TIMESTAMPTZ,
    -- Metrics (updated weekly)
    impressions INTEGER DEFAULT 0,
    engagements INTEGER DEFAULT 0,
    clicks INTEGER DEFAULT 0,
    airtable_record_id TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Habr/VC.ru manual posting queue
CREATE TABLE IF NOT EXISTS manual_posting_queue (
    id SERIAL PRIMARY KEY,
    source_article_id INTEGER REFERENCES source_articles(id),
    platform VARCHAR(50) NOT NULL,  -- habr, vcru, sparkru
    adapted_content TEXT NOT NULL,
    status VARCHAR(50) DEFAULT 'ready', -- ready, posted, skipped
    reminder_sent BOOLEAN DEFAULT FALSE,
    posted_url TEXT,
    posted_at TIMESTAMPTZ,
    airtable_record_id TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Weekly metrics snapshots
CREATE TABLE IF NOT EXISTS metrics_snapshots (
    id SERIAL PRIMARY KEY,
    asset_id INTEGER REFERENCES repurposed_assets(id),
    platform VARCHAR(50),
    impressions INTEGER DEFAULT 0,
    engagements INTEGER DEFAULT 0,
    clicks INTEGER DEFAULT 0,
    snapshot_date DATE DEFAULT CURRENT_DATE
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_source_articles_url ON source_articles(url);
CREATE INDEX IF NOT EXISTS idx_source_articles_status ON source_articles(repurposing_status);
CREATE INDEX IF NOT EXISTS idx_assets_format ON repurposed_assets(format);
CREATE INDEX IF NOT EXISTS idx_assets_status ON repurposed_assets(status);
CREATE INDEX IF NOT EXISTS idx_assets_source ON repurposed_assets(source_article_id);
CREATE INDEX IF NOT EXISTS idx_queue_status ON manual_posting_queue(status);

-- Updated_at trigger
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER source_articles_updated_at
    BEFORE UPDATE ON source_articles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();
