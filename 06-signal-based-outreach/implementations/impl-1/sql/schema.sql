-- ============================================================
-- Hiring Signal Tracker — PostgreSQL Schema
-- ============================================================

-- Create n8n database if running alongside n8n
CREATE DATABASE n8n;

-- Switch to hiring_tracker context
-- (this file runs in hiring_tracker DB via docker-entrypoint-initdb.d)

-- ── Job postings seen ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS job_postings (
    id                  BIGSERIAL PRIMARY KEY,
    source              VARCHAR(20) NOT NULL,         -- 'hh' | 'linkedin'
    external_id         VARCHAR(255) NOT NULL,        -- HH vacancy ID or Apify item ID
    company_name        VARCHAR(500),
    company_domain      VARCHAR(255),
    company_size_min    INT,
    company_size_max    INT,
    job_title           VARCHAR(500),
    job_url             TEXT,
    published_at        TIMESTAMPTZ,
    keyword_matched     VARCHAR(255),                 -- which keyword triggered this
    keyword_tier        SMALLINT DEFAULT 2,           -- 1 = top (CMO/VP), 2 = mid, 3 = support
    icp_score           NUMERIC(4,2) DEFAULT 0,
    raw_data            JSONB,
    created_at          TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (source, external_id)
);

CREATE INDEX idx_job_postings_company_domain ON job_postings (company_domain);
CREATE INDEX idx_job_postings_published_at ON job_postings (published_at);
CREATE INDEX idx_job_postings_icp_score ON job_postings (icp_score DESC);
CREATE INDEX idx_job_postings_source ON job_postings (source);

-- ── Enriched contacts ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS contacts (
    id                  BIGSERIAL PRIMARY KEY,
    job_posting_id      BIGINT REFERENCES job_postings(id) ON DELETE CASCADE,
    company_domain      VARCHAR(255),
    first_name          VARCHAR(255),
    last_name           VARCHAR(255),
    email               VARCHAR(500),
    email_confidence    NUMERIC(4,2),                 -- 0–1 from Apollo/Hunter
    linkedin_url        TEXT,
    job_title           VARCHAR(500),
    seniority           VARCHAR(100),                 -- 'director' | 'vp' | 'c_suite' etc.
    enrichment_source   VARCHAR(50),                  -- 'apollo' | 'hunter' | 'pdl'
    apollo_person_id    VARCHAR(255),
    hubspot_contact_id  VARCHAR(255),
    enriched_at         TIMESTAMPTZ DEFAULT NOW(),
    created_at          TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (email)
);

CREATE INDEX idx_contacts_company_domain ON contacts (company_domain);
CREATE INDEX idx_contacts_job_posting_id ON contacts (job_posting_id);
CREATE INDEX idx_contacts_seniority ON contacts (seniority);

-- ── Outreach sequences ────────────────────────────────────────
CREATE TABLE IF NOT EXISTS outreach_sequences (
    id                  BIGSERIAL PRIMARY KEY,
    contact_id          BIGINT REFERENCES contacts(id) ON DELETE CASCADE,
    job_posting_id      BIGINT REFERENCES job_postings(id),
    instantly_lead_id   VARCHAR(255),
    instantly_campaign_id VARCHAR(255),
    sequence_status     VARCHAR(50) DEFAULT 'pending',
    -- 'pending' | 'active' | 'replied' | 'unsubscribed' | 'bounced' | 'completed'
    touch_count         SMALLINT DEFAULT 0,
    last_touch_at       TIMESTAMPTZ,
    first_open_at       TIMESTAMPTZ,
    first_reply_at      TIMESTAMPTZ,
    hubspot_deal_id     VARCHAR(255),
    ai_generated_subject TEXT,
    ai_generated_body_t1 TEXT,                        -- touch 1 body
    ai_generated_body_t2 TEXT,                        -- touch 2 body
    ai_generated_body_t3 TEXT,                        -- touch 3 body
    created_at          TIMESTAMPTZ DEFAULT NOW(),
    updated_at          TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_outreach_contact ON outreach_sequences (contact_id);
CREATE INDEX idx_outreach_status ON outreach_sequences (sequence_status);
CREATE INDEX idx_outreach_instantly ON outreach_sequences (instantly_lead_id);

-- ── Dedup ledger (fast lookup) ────────────────────────────────
-- Tracks all company+source pairs we've seen to prevent re-sends
CREATE TABLE IF NOT EXISTS dedup_ledger (
    id                  BIGSERIAL PRIMARY KEY,
    lookup_key          VARCHAR(500) NOT NULL UNIQUE, -- 'company_domain:source'
    first_seen_at       TIMESTAMPTZ DEFAULT NOW(),
    last_seen_at        TIMESTAMPTZ DEFAULT NOW(),
    sequence_count      INT DEFAULT 1,                -- how many times targeted
    do_not_contact      BOOLEAN DEFAULT FALSE
);

CREATE INDEX idx_dedup_key ON dedup_ledger (lookup_key);

-- ── Run log ───────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS pipeline_runs (
    id                  BIGSERIAL PRIMARY KEY,
    run_at              TIMESTAMPTZ DEFAULT NOW(),
    source              VARCHAR(20),                  -- 'hh' | 'linkedin' | 'both'
    jobs_fetched        INT DEFAULT 0,
    jobs_new            INT DEFAULT 0,
    jobs_filtered_out   INT DEFAULT 0,
    contacts_enriched   INT DEFAULT 0,
    sequences_started   INT DEFAULT 0,
    errors              JSONB DEFAULT '[]',
    duration_seconds    INT,
    status              VARCHAR(20) DEFAULT 'running' -- 'running' | 'success' | 'error'
);

-- ── Trigger: update updated_at on outreach_sequences ─────────
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_outreach_sequences_updated_at
    BEFORE UPDATE ON outreach_sequences
    FOR EACH ROW
    EXECUTE PROCEDURE update_updated_at_column();

-- ── Views ─────────────────────────────────────────────────────

-- Daily stats view
CREATE OR REPLACE VIEW v_daily_stats AS
SELECT
    DATE(created_at) as date,
    COUNT(DISTINCT jp.id) as jobs_found,
    COUNT(DISTINCT c.id) as contacts_enriched,
    COUNT(DISTINCT os.id) as sequences_started,
    COUNT(DISTINCT CASE WHEN os.first_reply_at IS NOT NULL THEN os.id END) as replies,
    ROUND(
        COUNT(DISTINCT CASE WHEN os.first_reply_at IS NOT NULL THEN os.id END)::numeric /
        NULLIF(COUNT(DISTINCT os.id), 0) * 100, 1
    ) as reply_rate_pct
FROM job_postings jp
LEFT JOIN contacts c ON c.job_posting_id = jp.id
LEFT JOIN outreach_sequences os ON os.contact_id = c.id
GROUP BY DATE(created_at)
ORDER BY date DESC;

-- Top companies by ICP score
CREATE OR REPLACE VIEW v_top_icp_companies AS
SELECT
    company_name,
    company_domain,
    MAX(icp_score) as max_icp_score,
    COUNT(*) as job_postings_count,
    array_agg(DISTINCT keyword_matched) as keywords_matched,
    MAX(published_at) as latest_posting
FROM job_postings
WHERE icp_score >= 5
GROUP BY company_name, company_domain
ORDER BY max_icp_score DESC, job_postings_count DESC;

-- Pipeline funnel
CREATE OR REPLACE VIEW v_pipeline_funnel AS
SELECT
    COUNT(DISTINCT jp.id) as total_jobs,
    COUNT(DISTINCT c.id) as enriched_contacts,
    COUNT(DISTINCT os.id) as sequences_started,
    COUNT(DISTINCT CASE WHEN os.first_open_at IS NOT NULL THEN os.id END) as opened,
    COUNT(DISTINCT CASE WHEN os.first_reply_at IS NOT NULL THEN os.id END) as replied
FROM job_postings jp
LEFT JOIN contacts c ON c.job_posting_id = jp.id
LEFT JOIN outreach_sequences os ON os.contact_id = c.id;
