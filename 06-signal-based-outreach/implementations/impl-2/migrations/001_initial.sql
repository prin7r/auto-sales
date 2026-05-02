-- =============================================================================
-- Champion/Job-Change Tracker — Database Schema
-- Migration: 001_initial
-- =============================================================================

-- Contacts being monitored for job changes
CREATE TABLE IF NOT EXISTS monitored_contacts (
    id                  BIGSERIAL PRIMARY KEY,
    -- Identity
    full_name           VARCHAR(256) NOT NULL,
    email               VARCHAR(256),
    linkedin_url        VARCHAR(512),
    telegram_username   VARCHAR(128),
    phone               VARCHAR(30),
    -- Previous relationship
    crm_contact_id      VARCHAR(128),             -- HubSpot or Kommo contact ID
    relationship_tier   VARCHAR(30) NOT NULL,     -- 'past_customer' | 'lost_deal' | 'engaged_prospect' | 'demo_attended' | 'cold_contact'
    previous_company    VARCHAR(256),
    previous_role       VARCHAR(256),
    -- Language preference
    language            VARCHAR(5) DEFAULT 'ru',
    -- Monitoring state
    is_active           BOOLEAN DEFAULT TRUE,
    leadiq_monitor_id   VARCHAR(128),             -- LeadIQ monitoring record ID
    -- Meta
    added_at            TIMESTAMPTZ DEFAULT NOW(),
    last_checked_at     TIMESTAMPTZ,
    notes               TEXT
);

-- Job change signals received from LeadIQ
CREATE TABLE IF NOT EXISTS job_change_signals (
    id                  BIGSERIAL PRIMARY KEY,
    contact_id          BIGINT NOT NULL REFERENCES monitored_contacts(id) ON DELETE CASCADE,
    -- Signal data
    leadiq_event_id     VARCHAR(128) UNIQUE,      -- LeadIQ dedup key
    new_company_name    VARCHAR(256),
    new_company_domain  VARCHAR(256),
    new_company_linkedin VARCHAR(512),
    new_role            VARCHAR(256),
    new_company_size    INT,
    -- ICP check
    icp_score           SMALLINT DEFAULT 0,       -- 0-10
    icp_fit             BOOLEAN DEFAULT FALSE,
    icp_industry        VARCHAR(128),
    -- Processing state
    status              VARCHAR(30) DEFAULT 'new', -- 'new' | 'processing' | 'outreach_sent' | 'skipped' | 'error'
    skip_reason         TEXT,                      -- If skipped, why
    -- Timestamps
    detected_at         TIMESTAMPTZ DEFAULT NOW(),
    processed_at        TIMESTAMPTZ,
    CONSTRAINT uq_contact_signal UNIQUE (contact_id, new_company_domain)
);

-- Outreach messages generated and sent
CREATE TABLE IF NOT EXISTS outreach_messages (
    id                  BIGSERIAL PRIMARY KEY,
    signal_id           BIGINT NOT NULL REFERENCES job_change_signals(id) ON DELETE CASCADE,
    contact_id          BIGINT NOT NULL REFERENCES monitored_contacts(id) ON DELETE CASCADE,
    -- Content
    channel             VARCHAR(30) NOT NULL,     -- 'email' | 'telegram'
    subject             TEXT,                      -- Email subject
    body                TEXT NOT NULL,
    prompt_version      VARCHAR(30) DEFAULT 'v1',
    language            VARCHAR(5) DEFAULT 'ru',
    -- Delivery
    status              VARCHAR(30) DEFAULT 'pending', -- 'pending' | 'sent' | 'failed'
    sent_at             TIMESTAMPTZ,
    error_msg           TEXT,
    -- Response tracking
    replied             BOOLEAN DEFAULT FALSE,
    replied_at          TIMESTAMPTZ,
    -- CRM
    crm_deal_id         VARCHAR(128),
    -- Timestamps
    generated_at        TIMESTAMPTZ DEFAULT NOW()
);

-- CRM deals created from champion signals
CREATE TABLE IF NOT EXISTS crm_deals (
    id                  BIGSERIAL PRIMARY KEY,
    signal_id           BIGINT NOT NULL REFERENCES job_change_signals(id) ON DELETE CASCADE UNIQUE,
    crm_type            VARCHAR(20) NOT NULL,     -- 'hubspot' | 'kommo'
    crm_deal_id         VARCHAR(128) NOT NULL,
    deal_name           VARCHAR(256),
    created_at          TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_contacts_linkedin ON monitored_contacts(linkedin_url);
CREATE INDEX IF NOT EXISTS idx_contacts_email ON monitored_contacts(email);
CREATE INDEX IF NOT EXISTS idx_contacts_tier ON monitored_contacts(relationship_tier);
CREATE INDEX IF NOT EXISTS idx_contacts_active ON monitored_contacts(is_active);
CREATE INDEX IF NOT EXISTS idx_signals_contact ON job_change_signals(contact_id, status);
CREATE INDEX IF NOT EXISTS idx_signals_status ON job_change_signals(status, detected_at);
CREATE INDEX IF NOT EXISTS idx_outreach_signal ON outreach_messages(signal_id);
CREATE INDEX IF NOT EXISTS idx_outreach_status ON outreach_messages(status, sent_at);
