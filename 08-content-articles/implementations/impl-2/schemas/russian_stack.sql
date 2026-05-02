-- Russian-First Multi-Platform Stack — PostgreSQL Schema
-- Database: russian_stack

-- ── Topic Queue ──────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS topics (
    id              SERIAL PRIMARY KEY,
    title_ru        TEXT NOT NULL,
    title_en        TEXT,
    source          TEXT,                          -- keys_so / wordstat / spark / habr_monitoring / manual
    keywords_ru     TEXT[],                        -- primary Russian keywords
    search_volume   INTEGER,                       -- Wordstat monthly volume
    competition     TEXT CHECK (competition IN ('low','medium','high')),
    priority        INTEGER DEFAULT 5 CHECK (priority BETWEEN 1 AND 10),
    status          TEXT DEFAULT 'queue'
                    CHECK (status IN ('queue','in_progress','completed','skipped')),
    airtable_id     TEXT UNIQUE,
    notes           TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    scheduled_for   DATE,
    completed_at    TIMESTAMPTZ
);

-- ── Articles ─────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS articles (
    id                  SERIAL PRIMARY KEY,
    topic_id            INTEGER REFERENCES topics(id),
    title_ru            TEXT NOT NULL,
    title_en            TEXT,
    body_ru             TEXT,
    body_en             TEXT,
    slug_ru             TEXT,
    slug_en             TEXT,
    status              TEXT DEFAULT 'draft'
                        CHECK (status IN ('draft','trust_pending','trust_approved','published','archived')),
    -- Generation metadata
    yandex_gpt_tokens   INTEGER,
    claude_tokens       INTEGER,
    word_count_ru       INTEGER,
    word_count_en       INTEGER,
    -- Trust signal fields
    trust_signal_injected   BOOLEAN DEFAULT FALSE,
    trust_signal_approved   BOOLEAN DEFAULT FALSE,
    trust_signal_notes      TEXT,
    trust_signal_reviewer   TEXT,
    -- Yandex quality checklist
    quality_min_words       BOOLEAN DEFAULT FALSE,
    quality_structure       BOOLEAN DEFAULT FALSE,
    quality_data_points     BOOLEAN DEFAULT FALSE,
    quality_actionable      BOOLEAN DEFAULT FALSE,
    quality_no_generic_ai   BOOLEAN DEFAULT FALSE,
    -- Category + tags
    category                TEXT,
    tags_ru                 TEXT[],
    tags_en                 TEXT[],
    -- SEO
    meta_description_ru     TEXT,
    meta_description_en     TEXT,
    focus_keyword_ru        TEXT,
    created_at              TIMESTAMPTZ DEFAULT NOW(),
    updated_at              TIMESTAMPTZ DEFAULT NOW()
);

-- ── Distribution Log ─────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS distribution_log (
    id              SERIAL PRIMARY KEY,
    article_id      INTEGER REFERENCES articles(id),
    channel         TEXT NOT NULL
                    CHECK (channel IN (
                        'wordpress_ru','wordpress_en','dzen','vk',
                        'telegram_channel','medium','unisender',
                        'habr','vcru','spark'
                    )),
    action          TEXT CHECK (action IN ('publish','update','delete','queue')),
    success         BOOLEAN DEFAULT FALSE,
    external_url    TEXT,
    external_id     TEXT,
    response_body   JSONB,
    error_message   TEXT,
    published_at    TIMESTAMPTZ DEFAULT NOW()
);

-- ── Manual Queue (Habr / VC.ru / Spark) ──────────────────────────────────────
CREATE TABLE IF NOT EXISTS manual_queue (
    id              SERIAL PRIMARY KEY,
    article_id      INTEGER REFERENCES articles(id),
    platform        TEXT NOT NULL CHECK (platform IN ('habr','vcru','spark')),
    formatted_content   TEXT NOT NULL,
    platform_notes  TEXT,
    priority        INTEGER DEFAULT 5 CHECK (priority BETWEEN 1 AND 10),
    status          TEXT DEFAULT 'ready'
                    CHECK (status IN ('ready','posted','skipped')),
    airtable_id     TEXT UNIQUE,
    telegram_notification_sent  BOOLEAN DEFAULT FALSE,
    posted_url      TEXT,
    posted_at       TIMESTAMPTZ,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- ── Topic Research Cache ──────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS keyword_cache (
    id              SERIAL PRIMARY KEY,
    keyword_ru      TEXT NOT NULL,
    wordstat_volume INTEGER,
    keysso_data     JSONB,
    competitor_urls TEXT[],
    fetched_at      TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(keyword_ru)
);

-- ── Pipeline Run Log ─────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS pipeline_runs (
    id              SERIAL PRIMARY KEY,
    article_id      INTEGER REFERENCES articles(id),
    stage           TEXT NOT NULL,               -- topic_research / yandex_gpt / claude_enhance / trust_gate / distribute_ru / syndicate_en
    status          TEXT CHECK (status IN ('running','success','failed','skipped')),
    duration_ms     INTEGER,
    error_message   TEXT,
    metadata        JSONB,
    started_at      TIMESTAMPTZ DEFAULT NOW(),
    completed_at    TIMESTAMPTZ
);

-- ── Indexes ───────────────────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_topics_status ON topics(status);
CREATE INDEX IF NOT EXISTS idx_topics_priority ON topics(priority DESC);
CREATE INDEX IF NOT EXISTS idx_articles_status ON articles(status);
CREATE INDEX IF NOT EXISTS idx_articles_topic ON articles(topic_id);
CREATE INDEX IF NOT EXISTS idx_distribution_article ON distribution_log(article_id);
CREATE INDEX IF NOT EXISTS idx_distribution_channel ON distribution_log(channel);
CREATE INDEX IF NOT EXISTS idx_manual_queue_status ON manual_queue(status);
CREATE INDEX IF NOT EXISTS idx_manual_queue_platform ON manual_queue(platform);
CREATE INDEX IF NOT EXISTS idx_pipeline_runs_article ON pipeline_runs(article_id);

-- ── Update trigger ────────────────────────────────────────────────────────────
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER articles_updated_at
    BEFORE UPDATE ON articles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

-- ── Seed: n8n schema (for n8n internal tables) ──────────────────────────────
CREATE SCHEMA IF NOT EXISTS n8n;
