-- Technical SEO Sentinel — Database Schema
-- Applied automatically on first docker compose up

CREATE TABLE IF NOT EXISTS crawl_alerts (
    id              SERIAL PRIMARY KEY,
    crawl_date      TIMESTAMP DEFAULT NOW(),
    url             TEXT NOT NULL,
    priority        VARCHAR(2) NOT NULL CHECK (priority IN ('P0','P1','P2','P3')),
    issue_type      VARCHAR(100) NOT NULL,
    issue_detail    TEXT,
    status          VARCHAR(20) DEFAULT 'open' CHECK (status IN ('open','auto_fixed','human_notified','resolved','ignored')),
    fix_applied     TEXT,
    fixed_at        TIMESTAMP,
    notified_at     TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_alerts_status ON crawl_alerts(status);
CREATE INDEX IF NOT EXISTS idx_alerts_priority ON crawl_alerts(priority);
CREATE INDEX IF NOT EXISTS idx_alerts_url ON crawl_alerts(url);

CREATE TABLE IF NOT EXISTS meta_rewrites (
    id                  SERIAL PRIMARY KEY,
    url                 TEXT NOT NULL,
    wp_post_id          INTEGER,
    rewritten_at        TIMESTAMP DEFAULT NOW(),
    old_title           TEXT,
    new_title           TEXT,
    old_description     TEXT,
    new_description     TEXT,
    gsc_position_before FLOAT,
    gsc_ctr_before      FLOAT,
    gsc_position_after  FLOAT,
    gsc_ctr_after       FLOAT,
    measured_at         TIMESTAMP,
    answer_first_added  BOOLEAN DEFAULT FALSE
);

CREATE INDEX IF NOT EXISTS idx_meta_url ON meta_rewrites(url);
CREATE INDEX IF NOT EXISTS idx_meta_date ON meta_rewrites(rewritten_at);

CREATE TABLE IF NOT EXISTS schema_coverage (
    id              SERIAL PRIMARY KEY,
    url             TEXT NOT NULL UNIQUE,
    wp_post_id      INTEGER,
    page_type       VARCHAR(50),  -- 'blog_post', 'faq_page', 'service_page', 'company_page'
    schema_types    TEXT[],       -- ['Article', 'FAQPage']
    has_article     BOOLEAN DEFAULT FALSE,
    has_faqpage     BOOLEAN DEFAULT FALSE,
    has_howto       BOOLEAN DEFAULT FALSE,
    has_organization BOOLEAN DEFAULT FALSE,
    validated       BOOLEAN DEFAULT FALSE,
    last_audited    TIMESTAMP DEFAULT NOW(),
    last_updated    TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_schema_url ON schema_coverage(url);

CREATE TABLE IF NOT EXISTS indexnow_submissions (
    id              SERIAL PRIMARY KEY,
    submitted_at    TIMESTAMP DEFAULT NOW(),
    url             TEXT NOT NULL,
    trigger_reason  VARCHAR(100),  -- 'meta_rewrite', 'schema_update', 'content_update'
    response_code   INTEGER
);

CREATE TABLE IF NOT EXISTS gsc_snapshots (
    id              SERIAL PRIMARY KEY,
    snapshot_date   DATE DEFAULT CURRENT_DATE,
    url             TEXT NOT NULL,
    position        FLOAT,
    clicks          INTEGER,
    impressions     INTEGER,
    ctr             FLOAT,
    source          VARCHAR(20) DEFAULT 'gsc'  -- 'gsc' or 'yandex'
);

CREATE INDEX IF NOT EXISTS idx_gsc_date_url ON gsc_snapshots(snapshot_date, url);
CREATE UNIQUE INDEX IF NOT EXISTS idx_gsc_unique ON gsc_snapshots(snapshot_date, url, source);
