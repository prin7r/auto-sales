-- SE Ranking + n8n Local SEO — Database Schema

CREATE TABLE IF NOT EXISTS gbp_posts (
    id              SERIAL PRIMARY KEY,
    posted_at       TIMESTAMP DEFAULT NOW(),
    platform        VARCHAR(20) NOT NULL CHECK (platform IN ('google', 'yandex')),
    content         TEXT NOT NULL,
    topic           VARCHAR(100),
    post_type       VARCHAR(50),  -- 'update', 'offer', 'event'
    external_id     TEXT,         -- GBP post ID or Yandex post ID
    status          VARCHAR(20) DEFAULT 'published'
);

CREATE INDEX IF NOT EXISTS idx_posts_platform ON gbp_posts(platform);
CREATE INDEX IF NOT EXISTS idx_posts_date ON gbp_posts(posted_at DESC);

CREATE TABLE IF NOT EXISTS reviews (
    id              SERIAL PRIMARY KEY,
    platform        VARCHAR(20) NOT NULL CHECK (platform IN ('google', 'yandex')),
    review_id       TEXT NOT NULL UNIQUE,
    reviewer_name   TEXT,
    star_rating     INTEGER,
    review_text     TEXT,
    review_date     TIMESTAMP,
    received_at     TIMESTAMP DEFAULT NOW(),
    responded       BOOLEAN DEFAULT FALSE,
    response_text   TEXT,
    responded_at    TIMESTAMP,
    auto_responded  BOOLEAN DEFAULT FALSE,
    routed_to_human BOOLEAN DEFAULT FALSE
);

CREATE INDEX IF NOT EXISTS idx_reviews_platform ON reviews(platform);
CREATE INDEX IF NOT EXISTS idx_reviews_responded ON reviews(responded);
CREATE INDEX IF NOT EXISTS idx_reviews_rating ON reviews(star_rating);

CREATE TABLE IF NOT EXISTS rank_snapshots (
    id              SERIAL PRIMARY KEY,
    snapshot_date   DATE DEFAULT CURRENT_DATE,
    keyword         TEXT NOT NULL,
    search_engine   VARCHAR(20) NOT NULL,  -- 'google', 'yandex'
    position        INTEGER,
    position_delta  INTEGER,               -- vs. previous snapshot
    url             TEXT,
    se_ranking_data JSONB
);

CREATE INDEX IF NOT EXISTS idx_rank_date ON rank_snapshots(snapshot_date DESC);
CREATE INDEX IF NOT EXISTS idx_rank_keyword ON rank_snapshots(keyword, search_engine);
CREATE UNIQUE INDEX IF NOT EXISTS idx_rank_unique ON rank_snapshots(snapshot_date, keyword, search_engine);

CREATE TABLE IF NOT EXISTS post_topics (
    id              SERIAL PRIMARY KEY,
    topic           TEXT NOT NULL,
    language        VARCHAR(5) NOT NULL,   -- 'en' or 'ru'
    last_used       TIMESTAMP,
    use_count       INTEGER DEFAULT 0
);

-- Seed initial posting topics
INSERT INTO post_topics (topic, language) VALUES
  ('Marketing analytics ROI benchmark insights', 'en'),
  ('How to measure marketing attribution', 'en'),
  ('Customer acquisition cost optimization', 'en'),
  ('Marketing funnel conversion benchmarks', 'en'),
  ('Data-driven marketing decision frameworks', 'en'),
  ('B2B marketing metrics that matter in 2026', 'en'),
  ('Маркетинговая аналитика: бенчмарки ROI', 'ru'),
  ('Как измерить атрибуцию маркетинга', 'ru'),
  ('Стоимость привлечения клиентов: оптимизация', 'ru'),
  ('Метрики B2B маркетинга 2026', 'ru'),
  ('Воронка продаж: конверсия и бенчмарки', 'ru')
ON CONFLICT DO NOTHING;
