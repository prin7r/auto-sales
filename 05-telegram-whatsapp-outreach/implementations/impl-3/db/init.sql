-- WhatsApp-Primary Global Outreach Stack — PostgreSQL Schema
-- Channel 05: Telegram/WhatsApp Outreach — Implementation 3

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ── Leads ─────────────────────────────────────────────────────────────────────
CREATE TABLE leads (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    phone           VARCHAR(30) UNIQUE NOT NULL,
    name            TEXT,
    email           TEXT,
    company         TEXT,
    company_size    VARCHAR(50),
    industry        TEXT,
    role            TEXT,
    country_code    VARCHAR(5),          -- e.g. RU, US, DE
    language        VARCHAR(10),          -- detected from phone prefix or explicit
    source          VARCHAR(100),         -- ctwa_google | ctwa_meta | form | linkedin | organic
    utm_campaign    TEXT,
    utm_source      TEXT,
    icp_score       INT,                 -- 0–100 ICP fit score
    channel         VARCHAR(20) DEFAULT 'whatsapp', -- whatsapp | telegram
    status          VARCHAR(30) DEFAULT 'new',
                    -- new → contacted → flow_sent → flow_completed → qualified | disqualified → demo_booked
    hubspot_contact_id TEXT,
    hubspot_deal_id    TEXT,
    apollo_enriched BOOLEAN DEFAULT FALSE,
    routing_reason  TEXT,               -- why routed to this channel
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    last_contacted  TIMESTAMPTZ,
    qualified_at    TIMESTAMPTZ
);

-- ── Conversations (WhatsApp message log) ─────────────────────────────────────
CREATE TABLE conversations (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    lead_id         UUID NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
    wamid           TEXT UNIQUE,          -- WhatsApp message ID
    direction       VARCHAR(10) NOT NULL, -- inbound | outbound
    message_type    VARCHAR(30),          -- text | template | flow | image | document
    content         JSONB NOT NULL,       -- full message body
    template_name   TEXT,
    ai_generated    BOOLEAN DEFAULT FALSE,
    sent_at         TIMESTAMPTZ DEFAULT NOW()
);

-- ── WhatsApp Flows Responses ──────────────────────────────────────────────────
CREATE TABLE flow_responses (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    lead_id         UUID NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
    flow_name       VARCHAR(100),
    company_name    TEXT,
    company_size    TEXT,
    industry        TEXT,
    current_tools   TEXT[],
    ad_budget_range TEXT,
    goal            TEXT,
    email           TEXT,
    preferred_call_time TEXT,
    raw_response    JSONB,
    completed_at    TIMESTAMPTZ DEFAULT NOW()
);

-- ── Drip Sequence Enrollments ─────────────────────────────────────────────────
CREATE TABLE drip_enrollments (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    lead_id         UUID NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
    sequence_name   VARCHAR(100) DEFAULT 'standard_5touch',
    current_touch   SMALLINT DEFAULT 0,   -- 0..4
    next_touch_at   TIMESTAMPTZ,
    status          VARCHAR(20) DEFAULT 'active', -- active | completed | unsubscribed | paused
    unsubscribed_at TIMESTAMPTZ,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(lead_id, sequence_name)
);

-- ── BANT Qualification Scores ─────────────────────────────────────────────────
CREATE TABLE qualification_scores (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    lead_id         UUID NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
    budget_score    SMALLINT,     -- 0–3: no budget / exploring / approved / allocated
    authority_score SMALLINT,     -- 0–3: end user / influencer / recommender / decision-maker
    need_score      SMALLINT,     -- 0–3: no need / latent / active / urgent
    timeline_score  SMALLINT,     -- 0–3: 12mo+ / 6–12mo / 3–6mo / <3mo
    total_bant      SMALLINT,     -- sum 0–12
    ai_assessment   TEXT,
    conversation_turns INT,
    scored_at       TIMESTAMPTZ DEFAULT NOW()
);

-- ── Analytics Snapshots (daily) ───────────────────────────────────────────────
CREATE TABLE outreach_analytics (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    snapshot_date   DATE NOT NULL DEFAULT CURRENT_DATE UNIQUE,
    leads_total     INT DEFAULT 0,
    leads_whatsapp  INT DEFAULT 0,
    leads_telegram  INT DEFAULT 0,
    flows_sent      INT DEFAULT 0,
    flows_completed INT DEFAULT 0,
    qualified       INT DEFAULT 0,
    demos_booked    INT DEFAULT 0,
    messages_sent   INT DEFAULT 0,
    delivery_rate   DECIMAL(5,4),
    open_rate       DECIMAL(5,4),
    reply_rate      DECIMAL(5,4),
    cpql_usd        DECIMAL(10,2),       -- cost per qualified lead
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- ── Indexes ───────────────────────────────────────────────────────────────────
CREATE INDEX idx_leads_phone ON leads(phone);
CREATE INDEX idx_leads_status ON leads(status);
CREATE INDEX idx_leads_channel ON leads(channel);
CREATE INDEX idx_leads_source ON leads(source);
CREATE INDEX idx_conversations_lead ON conversations(lead_id);
CREATE INDEX idx_drip_next_touch ON drip_enrollments(next_touch_at) WHERE status = 'active';
CREATE INDEX idx_flow_responses_lead ON flow_responses(lead_id);
