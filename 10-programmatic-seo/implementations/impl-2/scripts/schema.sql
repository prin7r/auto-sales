-- Hybrid Budget pSEO Stack — Database Schema

CREATE TABLE IF NOT EXISTS keyword_queue (
    id              SERIAL PRIMARY KEY,
    keyword         TEXT NOT NULL UNIQUE,
    keyword_ru      TEXT,                   -- Russian variant if discovered
    volume_google   INTEGER DEFAULT 0,
    volume_yandex   INTEGER DEFAULT 0,
    kd_score        FLOAT DEFAULT 0,
    intent          VARCHAR(50),            -- 'informational', 'commercial', 'navigational'
    page_type       VARCHAR(50),            -- 'benchmark', 'comparison', 'guide', 'definition'
    status          VARCHAR(20) DEFAULT 'pending'
                    CHECK (status IN ('pending', 'generating', 'review', 'published', 'rejected')),
    discovered_at   TIMESTAMP DEFAULT NOW(),
    processed_at    TIMESTAMP,
    published_url   TEXT,
    wp_post_id      INTEGER
);

CREATE INDEX IF NOT EXISTS idx_kw_status ON keyword_queue(status);
CREATE INDEX IF NOT EXISTS idx_kw_volume ON keyword_queue(volume_google DESC);

CREATE TABLE IF NOT EXISTS published_pages (
    id              SERIAL PRIMARY KEY,
    keyword_id      INTEGER REFERENCES keyword_queue(id),
    keyword         TEXT NOT NULL,
    url             TEXT NOT NULL UNIQUE,
    wp_post_id      INTEGER NOT NULL,
    published_at    TIMESTAMP DEFAULT NOW(),
    word_count      INTEGER,
    quality_score   FLOAT,               -- 0.0 to 1.0 from quality gate
    indexnow_sent   BOOLEAN DEFAULT FALSE,
    google_indexed  BOOLEAN DEFAULT FALSE,
    yandex_indexed  BOOLEAN DEFAULT FALSE,
    first_position_google   FLOAT,
    first_position_yandex   FLOAT,
    last_position_check     TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_pages_keyword ON published_pages(keyword);
CREATE INDEX IF NOT EXISTS idx_pages_published ON published_pages(published_at DESC);

CREATE TABLE IF NOT EXISTS indexing_snapshots (
    id              SERIAL PRIMARY KEY,
    snapshot_date   DATE DEFAULT CURRENT_DATE,
    total_submitted INTEGER,
    google_indexed  INTEGER,
    yandex_indexed  INTEGER,
    google_rate     FLOAT,
    yandex_rate     FLOAT,
    batch_size      INTEGER,             -- current daily batch size
    action_taken    VARCHAR(50)         -- 'pause', 'maintain', 'scale_up'
);

CREATE TABLE IF NOT EXISTS quality_gate_log (
    id              SERIAL PRIMARY KEY,
    keyword         TEXT NOT NULL,
    checked_at      TIMESTAMP DEFAULT NOW(),
    word_count      INTEGER,
    unique_stats    INTEGER,
    has_headers     BOOLEAN,
    has_internal_links BOOLEAN,
    meta_desc_ok    BOOLEAN,
    no_placeholders BOOLEAN,
    overall_pass    BOOLEAN,
    fail_reasons    TEXT[]
);
