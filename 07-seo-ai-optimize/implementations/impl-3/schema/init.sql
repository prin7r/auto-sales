-- =============================================================================
-- SEO Content Factory — PostgreSQL Schema
-- =============================================================================

-- Also create n8n database
SELECT 'CREATE DATABASE n8n' WHERE NOT EXISTS (
    SELECT FROM pg_database WHERE datname = 'n8n'
)\gexec

-- Keywords queue
CREATE TABLE IF NOT EXISTS keywords (
    id SERIAL PRIMARY KEY,
    keyword TEXT NOT NULL,
    language VARCHAR(5) NOT NULL DEFAULT 'ru', -- 'ru' or 'en'
    search_volume INTEGER,
    keyword_difficulty INTEGER,
    cpc DECIMAL(10,2),
    intent VARCHAR(50), -- informational, commercial, transactional, navigational
    cluster_name TEXT,
    priority INTEGER DEFAULT 5,
    airtable_record_id TEXT,
    status VARCHAR(50) DEFAULT 'queued',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Content briefs
CREATE TABLE IF NOT EXISTS content_briefs (
    id SERIAL PRIMARY KEY,
    keyword_id INTEGER REFERENCES keywords(id),
    keyword TEXT NOT NULL,
    target_url TEXT,
    title_suggestion TEXT,
    meta_description TEXT,
    h2_outline JSONB, -- array of H2 sections
    semantic_terms TEXT[], -- LSI keywords
    competitor_urls TEXT[],
    word_count_target INTEGER DEFAULT 2500,
    schema_type VARCHAR(50) DEFAULT 'Article',
    geo_hint TEXT, -- answer-first hint
    airtable_record_id TEXT,
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Articles
CREATE TABLE IF NOT EXISTS articles (
    id SERIAL PRIMARY KEY,
    brief_id INTEGER REFERENCES content_briefs(id),
    keyword TEXT NOT NULL,
    title TEXT,
    slug TEXT,
    content TEXT, -- HTML content
    meta_title TEXT,
    meta_description TEXT,
    schema_json TEXT, -- JSON-LD schema
    word_count INTEGER,
    wp_post_id INTEGER, -- WordPress post ID after publishing
    wp_post_url TEXT,
    language VARCHAR(5) DEFAULT 'ru',
    status VARCHAR(50) DEFAULT 'draft',
    -- Review
    telegram_message_id BIGINT,
    review_notes TEXT,
    reviewed_by TEXT,
    reviewed_at TIMESTAMPTZ,
    -- Publishing
    published_at TIMESTAMPTZ,
    indexnow_pinged BOOLEAN DEFAULT FALSE,
    yandex_submitted BOOLEAN DEFAULT FALSE,
    gsc_submitted BOOLEAN DEFAULT FALSE,
    airtable_record_id TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Keyword rankings (weekly snapshot)
CREATE TABLE IF NOT EXISTS keyword_rankings (
    id SERIAL PRIMARY KEY,
    article_id INTEGER REFERENCES articles(id),
    keyword TEXT NOT NULL,
    engine VARCHAR(20) NOT NULL, -- 'google' or 'yandex'
    position INTEGER,
    previous_position INTEGER,
    impressions INTEGER,
    clicks INTEGER,
    ctr DECIMAL(5,4),
    snapshot_date DATE DEFAULT CURRENT_DATE
);

-- Audit log
CREATE TABLE IF NOT EXISTS audit_log (
    id SERIAL PRIMARY KEY,
    entity_type VARCHAR(50) NOT NULL,
    entity_id INTEGER,
    action VARCHAR(100) NOT NULL,
    details JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_keywords_status ON keywords(status);
CREATE INDEX IF NOT EXISTS idx_keywords_language ON keywords(language);
CREATE INDEX IF NOT EXISTS idx_articles_status ON articles(status);
CREATE INDEX IF NOT EXISTS idx_articles_keyword ON articles(keyword);
CREATE INDEX IF NOT EXISTS idx_rankings_date ON keyword_rankings(snapshot_date);
CREATE INDEX IF NOT EXISTS idx_rankings_keyword ON keyword_rankings(keyword);

-- Updated_at trigger
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER keywords_updated_at
    BEFORE UPDATE ON keywords
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER articles_updated_at
    BEFORE UPDATE ON articles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();
