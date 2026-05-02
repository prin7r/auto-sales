-- ============================================================
-- Dual-Market SEO Stack — PostgreSQL Schema
-- ============================================================

-- n8n needs its own database
CREATE DATABASE n8n_seo;

-- ── Keyword queue ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS keyword_queue (
    id                  BIGSERIAL PRIMARY KEY,
    en_keyword          TEXT,
    ru_keyword          TEXT,
    intent              VARCHAR(50),       -- 'informational' | 'commercial' | 'navigational'
    priority            SMALLINT DEFAULT 5, -- 1 = highest
    en_volume           INT DEFAULT 0,     -- monthly search volume EN
    ru_volume           INT DEFAULT 0,     -- monthly Yandex volume
    en_difficulty       NUMERIC(4,1),      -- 0–100 from DataForSEO
    ru_difficulty       NUMERIC(4,1),      -- 0–100 from Keys.so
    cluster_label       VARCHAR(255),      -- topical cluster name
    status              VARCHAR(30) DEFAULT 'queued',
    -- 'queued' | 'briefing' | 'generating' | 'review' | 'published' | 'rejected'
    created_at          TIMESTAMPTZ DEFAULT NOW(),
    updated_at          TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (en_keyword)
);

CREATE INDEX idx_kq_status ON keyword_queue (status);
CREATE INDEX idx_kq_priority ON keyword_queue (priority, en_volume DESC);

-- ── Content briefs ────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS content_briefs (
    id                  BIGSERIAL PRIMARY KEY,
    keyword_id          BIGINT REFERENCES keyword_queue(id) ON DELETE CASCADE,
    language            VARCHAR(5) NOT NULL, -- 'en' | 'ru'
    target_keyword      TEXT,
    h1_suggestion       TEXT,
    intent_summary      TEXT,
    h2_outline          JSONB,              -- array of H2 suggestions
    semantic_terms      JSONB,              -- LSI/semantic keyword list
    competitor_urls     JSONB,              -- top 3 SERP URLs analyzed
    schema_type         VARCHAR(50) DEFAULT 'Article', -- 'Article' | 'HowTo' | 'FAQPage'
    word_count_target   INT,
    geo_hints           JSONB,              -- GEO/AEO specific instructions
    status              VARCHAR(20) DEFAULT 'pending',
    created_at          TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_brief_keyword ON content_briefs (keyword_id, language);
CREATE INDEX idx_brief_status ON content_briefs (status);

-- ── Generated articles ────────────────────────────────────────
CREATE TABLE IF NOT EXISTS articles (
    id                  BIGSERIAL PRIMARY KEY,
    brief_id            BIGINT REFERENCES content_briefs(id) ON DELETE CASCADE,
    keyword_id          BIGINT REFERENCES keyword_queue(id),
    language            VARCHAR(5) NOT NULL,
    title               TEXT,
    slug                TEXT,
    meta_description    TEXT,
    body_html           TEXT,
    word_count          INT,
    schema_json_ld      TEXT,              -- JSON-LD string to inject
    focus_keyword       TEXT,
    model_used          VARCHAR(100),      -- 'claude-sonnet-4-6' | 'yandexgpt'
    status              VARCHAR(30) DEFAULT 'draft',
    -- 'draft' | 'pending_review' | 'approved' | 'rejected' | 'published'
    review_requested_at TIMESTAMPTZ,
    review_decision_at  TIMESTAMPTZ,
    reviewer_note       TEXT,
    wp_post_id          INT,               -- WordPress post ID after publish
    wp_post_url         TEXT,
    published_at        TIMESTAMPTZ,
    indexnow_submitted  BOOLEAN DEFAULT FALSE,
    yandex_webmaster_submitted BOOLEAN DEFAULT FALSE,
    created_at          TIMESTAMPTZ DEFAULT NOW(),
    updated_at          TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_article_status ON articles (status);
CREATE INDEX idx_article_language ON articles (language);
CREATE INDEX idx_article_keyword ON articles (keyword_id);

-- ── Rank tracking snapshots ───────────────────────────────────
CREATE TABLE IF NOT EXISTS rank_snapshots (
    id                  BIGSERIAL PRIMARY KEY,
    article_id          BIGINT REFERENCES articles(id),
    keyword_id          BIGINT REFERENCES keyword_queue(id),
    keyword_text        TEXT,
    search_engine       VARCHAR(20),       -- 'google' | 'yandex'
    position            INT,
    url_ranked          TEXT,
    snapshot_date       DATE DEFAULT CURRENT_DATE,
    source              VARCHAR(20) DEFAULT 'se_ranking',
    created_at          TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_rank_keyword_engine ON rank_snapshots (keyword_id, search_engine);
CREATE INDEX idx_rank_date ON rank_snapshots (snapshot_date DESC);
CREATE UNIQUE INDEX idx_rank_unique ON rank_snapshots (keyword_id, search_engine, snapshot_date);

-- ── Pipeline runs ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS pipeline_runs (
    id                  BIGSERIAL PRIMARY KEY,
    run_type            VARCHAR(30),       -- 'keyword_discovery' | 'content_generation' | 'rank_report'
    run_at              TIMESTAMPTZ DEFAULT NOW(),
    keywords_discovered INT DEFAULT 0,
    articles_generated  INT DEFAULT 0,
    articles_published  INT DEFAULT 0,
    errors              JSONB DEFAULT '[]',
    duration_seconds    INT,
    status              VARCHAR(20) DEFAULT 'running'
);

-- ── Telegram review ledger ────────────────────────────────────
-- Tracks pending reviews awaiting human APPROVE/REJECT via Telegram
CREATE TABLE IF NOT EXISTS review_queue (
    id                  BIGSERIAL PRIMARY KEY,
    article_id          BIGINT REFERENCES articles(id) UNIQUE,
    telegram_message_id VARCHAR(100),
    sent_at             TIMESTAMPTZ DEFAULT NOW(),
    decision            VARCHAR(10),       -- 'approved' | 'rejected'
    decided_at          TIMESTAMPTZ,
    reviewer_note       TEXT
);

-- ── Update triggers ───────────────────────────────────────────
CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER AS $$
BEGIN NEW.updated_at = NOW(); RETURN NEW; END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER kq_updated_at BEFORE UPDATE ON keyword_queue
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();
CREATE TRIGGER article_updated_at BEFORE UPDATE ON articles
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- ── Useful views ──────────────────────────────────────────────

-- Content pipeline funnel
CREATE OR REPLACE VIEW v_content_funnel AS
SELECT
    language,
    COUNT(*) FILTER (WHERE status = 'draft') as drafts,
    COUNT(*) FILTER (WHERE status = 'pending_review') as pending_review,
    COUNT(*) FILTER (WHERE status = 'approved') as approved,
    COUNT(*) FILTER (WHERE status = 'published') as published,
    COUNT(*) FILTER (WHERE status = 'rejected') as rejected
FROM articles
GROUP BY language;

-- Ranking progress (latest position per keyword per engine)
CREATE OR REPLACE VIEW v_latest_rankings AS
SELECT DISTINCT ON (keyword_id, search_engine)
    kq.en_keyword, kq.ru_keyword,
    rs.search_engine, rs.position, rs.url_ranked, rs.snapshot_date
FROM rank_snapshots rs
JOIN keyword_queue kq ON kq.id = rs.keyword_id
ORDER BY keyword_id, search_engine, snapshot_date DESC;

-- Monthly output stats
CREATE OR REPLACE VIEW v_monthly_output AS
SELECT
    DATE_TRUNC('month', published_at) as month,
    language,
    COUNT(*) as articles_published,
    AVG(word_count) as avg_word_count
FROM articles
WHERE status = 'published'
GROUP BY DATE_TRUNC('month', published_at), language
ORDER BY month DESC;
