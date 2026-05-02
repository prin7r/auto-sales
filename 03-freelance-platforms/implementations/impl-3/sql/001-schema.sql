-- ============================================================
-- Freelance Intelligence Platform — Core Schema
-- Data warehouse for multi-platform job intelligence
-- ============================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ---- Jobs (unified across all platforms) ----
CREATE TABLE IF NOT EXISTS jobs (
  id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  platform            TEXT NOT NULL,               -- upwork, pph, freelancer, fl_ru, kwork, freelance_ru
  platform_job_id     TEXT NOT NULL,
  title               TEXT NOT NULL,
  description         TEXT,
  skills              TEXT[],
  platform_category   TEXT,
  budget_type         TEXT,                         -- hourly, fixed
  budget_hourly       NUMERIC(10,2),
  budget_fixed_min    NUMERIC(10,2),
  budget_fixed_max    NUMERIC(10,2),
  currency            TEXT DEFAULT 'USD',
  bid_count           INTEGER DEFAULT 0,
  is_featured         BOOLEAN DEFAULT FALSE,
  client_id           TEXT,
  client_country      TEXT,
  client_total_spent  NUMERIC(12,2),
  client_rating       NUMERIC(3,2),
  client_reviews_count INTEGER DEFAULT 0,
  client_hire_rate    NUMERIC(5,2),
  job_url             TEXT,
  posted_at           TIMESTAMPTZ,
  expires_at          TIMESTAMPTZ,
  is_seen             BOOLEAN DEFAULT FALSE,
  intelligence_score  NUMERIC(5,3),
  created_at          TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE (platform, platform_job_id)
);

CREATE INDEX idx_jobs_platform ON jobs(platform, posted_at DESC);
CREATE INDEX idx_jobs_intelligence_score ON jobs(intelligence_score DESC) WHERE is_seen = FALSE;
CREATE INDEX idx_jobs_posted_at ON jobs(posted_at DESC);
CREATE INDEX idx_jobs_bid_count ON jobs(bid_count) WHERE bid_count < 20;
CREATE INDEX idx_jobs_client_spend ON jobs(client_total_spent DESC);

-- ---- Clients (Upwork client profiles) ----
CREATE TABLE IF NOT EXISTS clients (
  id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  platform            TEXT NOT NULL,
  platform_client_id  TEXT NOT NULL,
  company_name        TEXT,
  location_country    TEXT,
  total_spent         NUMERIC(12,2),
  total_hires         INTEGER DEFAULT 0,
  avg_hourly_rate     NUMERIC(10,2),
  rating              NUMERIC(3,2),
  member_since        DATE,
  payment_verified    BOOLEAN DEFAULT FALSE,
  past_projects       JSONB DEFAULT '[]'::jsonb,
  tech_stack          TEXT[],
  enriched_at         TIMESTAMPTZ,
  created_at          TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE (platform, platform_client_id)
);

-- ---- Market trends (aggregated intelligence) ----
CREATE TABLE IF NOT EXISTS market_trends (
  id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  date                DATE NOT NULL DEFAULT CURRENT_DATE,
  platform            TEXT NOT NULL,
  category            TEXT NOT NULL,
  total_jobs          INTEGER DEFAULT 0,
  avg_budget_hourly   NUMERIC(10,2),
  avg_bid_count       NUMERIC(8,2),
  median_client_spend NUMERIC(12,2),
  blue_ocean_count    INTEGER DEFAULT 0,  -- jobs with bid_count < 5 AND budget > $30/hr
  created_at          TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE (date, platform, category)
);

-- ---- Proposals ----
CREATE TABLE IF NOT EXISTS proposals (
  id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  job_id              UUID REFERENCES jobs(id),
  job_title           TEXT,
  platform            TEXT,
  cover_letter        TEXT NOT NULL,
  clarifying_questions TEXT[],
  recommended_rate    TEXT,
  intelligence_score  NUMERIC(5,3),
  client_research     JSONB DEFAULT '{}'::jsonb,
  status              TEXT DEFAULT 'draft',        -- draft, approved, submitted, replied, won, lost
  submitted_at        TIMESTAMPTZ,
  replied_at          TIMESTAMPTZ,
  reply_sentiment     TEXT,
  outcome             TEXT,
  bid_amount          NUMERIC(10,2),
  created_at          TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_proposals_status ON proposals(status);
CREATE INDEX idx_proposals_created_at ON proposals(created_at DESC);

-- ---- Results (won projects) ----
CREATE TABLE IF NOT EXISTS results (
  id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  proposal_id         UUID REFERENCES proposals(id),
  platform            TEXT,
  contract_value      NUMERIC(12,2),
  contract_type       TEXT,
  client_rating       NUMERIC(3,2),
  started_at          DATE,
  completed_at        DATE,
  testimonial         TEXT,
  created_at          TIMESTAMPTZ DEFAULT NOW()
);

-- ---- Company knowledge base ----
CREATE TABLE IF NOT EXISTS company_kb (
  id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  category            TEXT NOT NULL,               -- 'service', 'case_study', 'bio', 'faq'
  title               TEXT NOT NULL,
  content             TEXT NOT NULL,
  tags                TEXT[],
  active              BOOLEAN DEFAULT TRUE,
  created_at          TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE (category, title)
);

CREATE INDEX idx_kb_category ON company_kb(category);
CREATE INDEX idx_kb_tags ON company_kb USING GIN(tags);
