-- ============================================================
-- Content Pipeline — PostgreSQL Schema
-- Channel: 08 Content Articles — V10 Hybrid Editorial OS
-- ============================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- --------------------------------------------------------
-- Articles: main content units (Tier 1 and Tier 2)
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS articles (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tier            SMALLINT NOT NULL CHECK (tier IN (1, 2)),  -- 1=pillar, 2=cluster
    language        VARCHAR(5) NOT NULL DEFAULT 'en' CHECK (language IN ('en', 'ru', 'both')),
    status          VARCHAR(30) NOT NULL DEFAULT 'draft'
                    CHECK (status IN ('draft', 'research_complete', 'written', 'platform_formatted',
                                      'pending_approval', 'approved', 'rejected', 'published', 'archived')),
    topic           TEXT NOT NULL,
    slug            VARCHAR(255),
    title_en        TEXT,
    title_ru        TEXT,
    body_en         TEXT,
    body_ru         TEXT,
    word_count_en   INTEGER,
    word_count_ru   INTEGER,
    -- Research data
    research_json   JSONB,        -- raw research output: sources, stats, competitors
    -- Publishing targets
    wp_en_post_id   INTEGER,
    wp_ru_post_id   INTEGER,
    habr_url        TEXT,
    vcru_url        TEXT,
    medium_url      TEXT,
    linkedin_url    TEXT,
    dzen_url        TEXT,
    -- Metadata
    keywords_en     TEXT[],
    keywords_ru     TEXT[],
    utm_campaign    VARCHAR(100),
    hubspot_deal_id VARCHAR(50),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    published_at    TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_articles_tier ON articles(tier);
CREATE INDEX IF NOT EXISTS idx_articles_status ON articles(status);
CREATE INDEX IF NOT EXISTS idx_articles_language ON articles(language);
CREATE INDEX IF NOT EXISTS idx_articles_created ON articles(created_at DESC);

-- --------------------------------------------------------
-- Derived assets: all Tier 3 repurposed content
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS content_assets (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    article_id      UUID NOT NULL REFERENCES articles(id) ON DELETE CASCADE,
    asset_type      VARCHAR(30) NOT NULL
                    CHECK (asset_type IN (
                        'linkedin_post', 'twitter_thread', 'newsletter_digest',
                        'telegram_teaser', 'medium_canonical', 'habr_adaptation',
                        'vcru_adaptation', 'vk_post', 'carousel_text'
                    )),
    language        VARCHAR(5) NOT NULL DEFAULT 'en',
    status          VARCHAR(20) NOT NULL DEFAULT 'generated'
                    CHECK (status IN ('generated', 'scheduled', 'published', 'manual_queue', 'skipped')),
    content         TEXT NOT NULL,
    platform_id     VARCHAR(255),  -- Buffer post ID, Beehiiv post ID, etc.
    platform_url    TEXT,
    scheduled_at    TIMESTAMPTZ,
    published_at    TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_assets_article ON content_assets(article_id);
CREATE INDEX IF NOT EXISTS idx_assets_type ON content_assets(asset_type);
CREATE INDEX IF NOT EXISTS idx_assets_status ON content_assets(status);

-- --------------------------------------------------------
-- Approval gates: Telegram approval workflow
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS approval_gates (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    article_id      UUID NOT NULL REFERENCES articles(id) ON DELETE CASCADE,
    telegram_msg_id INTEGER,
    reviewer_id     BIGINT,        -- Telegram user ID of reviewer
    decision        VARCHAR(20)    CHECK (decision IN ('approved', 'rejected', 'revision_requested')),
    revision_notes  TEXT,
    requested_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    decided_at      TIMESTAMPTZ
);

-- --------------------------------------------------------
-- Distribution log: every publish action
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS distribution_log (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    article_id      UUID REFERENCES articles(id),
    asset_id        UUID REFERENCES content_assets(id),
    channel         VARCHAR(50) NOT NULL,  -- 'wordpress_en', 'buffer_linkedin', 'beehiiv', etc.
    action          VARCHAR(20) NOT NULL,  -- 'publish', 'schedule', 'update'
    success         BOOLEAN NOT NULL,
    response_code   INTEGER,
    response_body   TEXT,
    error_message   TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_distlog_article ON distribution_log(article_id);
CREATE INDEX IF NOT EXISTS idx_distlog_channel ON distribution_log(channel);
CREATE INDEX IF NOT EXISTS idx_distlog_success ON distribution_log(success);

-- --------------------------------------------------------
-- Analytics: per-article performance tracking
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS article_analytics (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    article_id          UUID NOT NULL REFERENCES articles(id) ON DELETE CASCADE,
    snapshot_date       DATE NOT NULL,
    source              VARCHAR(30) NOT NULL,  -- 'ga4', 'yandex_metrica', 'linkedin', 'hubspot'
    sessions            INTEGER DEFAULT 0,
    page_views          INTEGER DEFAULT 0,
    avg_time_on_page    INTEGER DEFAULT 0,  -- seconds
    bounce_rate         NUMERIC(5,2),
    linkedin_impressions INTEGER DEFAULT 0,
    linkedin_clicks     INTEGER DEFAULT 0,
    linkedin_reactions  INTEGER DEFAULT 0,
    twitter_impressions INTEGER DEFAULT 0,
    newsletter_opens    INTEGER DEFAULT 0,
    hubspot_contacts    INTEGER DEFAULT 0,    -- contacts who touched this content
    hubspot_deals       INTEGER DEFAULT 0,    -- deals influenced
    ai_citations        INTEGER DEFAULT 0,    -- ChatGPT/Perplexity citations (Semrush)
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(article_id, snapshot_date, source)
);

-- --------------------------------------------------------
-- Topic queue: article ideas and planning
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS topic_queue (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tier            SMALLINT NOT NULL CHECK (tier IN (1, 2, 3)),
    topic           TEXT NOT NULL,
    target_keyword  TEXT,
    target_persona  TEXT,
    priority        SMALLINT DEFAULT 5 CHECK (priority BETWEEN 1 AND 10),
    source          VARCHAR(30),  -- 'buzzsumo', 'perplexity', 'manual', 'keys_so'
    research_notes  TEXT,
    assigned_to     VARCHAR(50),  -- 'pipeline' or human name for Tier 1
    status          VARCHAR(20) NOT NULL DEFAULT 'queued'
                    CHECK (status IN ('queued', 'in_progress', 'completed', 'dropped')),
    article_id      UUID REFERENCES articles(id),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_topicqueue_status ON topic_queue(status);
CREATE INDEX IF NOT EXISTS idx_topicqueue_priority ON topic_queue(priority DESC);

-- --------------------------------------------------------
-- Trigger: auto-update updated_at
-- --------------------------------------------------------
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER articles_updated_at
    BEFORE UPDATE ON articles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- --------------------------------------------------------
-- Seed data: example topic queue entries
-- --------------------------------------------------------
INSERT INTO topic_queue (tier, topic, target_keyword, target_persona, priority, source) VALUES
(1, 'Marketing analytics ROI: how B2B companies measure what matters', 'marketing analytics ROI', 'CMO at B2B SaaS', 10, 'manual'),
(1, 'Attribution models in B2B: why last-click is killing your pipeline', 'b2b attribution models', 'Head of Marketing', 9, 'manual'),
(2, 'Top 5 marketing analytics dashboards for B2B teams in 2026', 'marketing analytics dashboard b2b', 'Marketing Director', 8, 'buzzsumo'),
(2, 'How to set up UTM tracking for a full B2B funnel', 'utm tracking b2b', 'CMO at B2B SaaS', 7, 'manual'),
(2, 'Yandex.Metrica vs Google Analytics 4: B2B comparison 2026', 'yandex metrica vs google analytics b2b', 'Head of Marketing', 8, 'keys_so')
ON CONFLICT DO NOTHING;
