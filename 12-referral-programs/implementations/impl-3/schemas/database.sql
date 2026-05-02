-- =============================================================================
-- Referral Program Database Schema
-- n8n + YooKassa + amoCRM + Telegram
-- Run: psql $DATABASE_URL -f schemas/database.sql
-- =============================================================================

-- Partners table: one row per registered partner
CREATE TABLE IF NOT EXISTS partners (
  id              SERIAL PRIMARY KEY,
  ref_code        VARCHAR(50)  UNIQUE NOT NULL,  -- RU-MSK-042
  name            VARCHAR(200) NOT NULL,
  email           VARCHAR(200) NOT NULL,
  phone           VARCHAR(50),
  company         VARCHAR(200),
  city            VARCHAR(100),
  telegram_handle VARCHAR(100),                  -- @username (for DMs)
  telegram_chat_id BIGINT,                       -- For bot DMs
  amocrm_contact_id BIGINT,                     -- amoCRM contact ID
  yookassa_bank_card VARCHAR(20),               -- Encrypted card number for payouts
  qr_code_url     TEXT,                         -- URL to QR code image
  commission_tier VARCHAR(20) DEFAULT 'partner', -- partner | silver | gold
  status          VARCHAR(20) DEFAULT 'active',  -- active | paused | terminated
  notes           TEXT,
  created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_partners_ref_code ON partners(ref_code);
CREATE INDEX IF NOT EXISTS idx_partners_email ON partners(email);
CREATE INDEX IF NOT EXISTS idx_partners_status ON partners(status);

-- Referrals table: one row per referred lead/contact
CREATE TABLE IF NOT EXISTS referrals (
  id              SERIAL PRIMARY KEY,
  partner_id      INTEGER REFERENCES partners(id),
  ref_code        VARCHAR(50) NOT NULL,          -- Which ref code was used
  lead_email      VARCHAR(200),                  -- Referred lead email
  lead_name       VARCHAR(200),
  lead_company    VARCHAR(200),
  amocrm_lead_id  BIGINT,                       -- amoCRM lead ID
  referral_source VARCHAR(50) DEFAULT 'link',   -- link | qr | direct
  ip_address      INET,                         -- For fraud detection
  user_agent      TEXT,
  first_seen_at   TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  converted_at    TIMESTAMP WITH TIME ZONE,     -- When lead was created in CRM
  deal_closed_at  TIMESTAMP WITH TIME ZONE,     -- When deal was closed
  deal_value      DECIMAL(12,2),               -- Deal value in RUB
  status          VARCHAR(30) DEFAULT 'referred', -- referred | converted | closed_won | closed_lost | paid
  created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_referrals_partner_id ON referrals(partner_id);
CREATE INDEX IF NOT EXISTS idx_referrals_ref_code ON referrals(ref_code);
CREATE INDEX IF NOT EXISTS idx_referrals_status ON referrals(status);
CREATE INDEX IF NOT EXISTS idx_referrals_amocrm_lead_id ON referrals(amocrm_lead_id);

-- Payouts table: audit trail of all YooKassa payouts
CREATE TABLE IF NOT EXISTS payouts (
  id              SERIAL PRIMARY KEY,
  partner_id      INTEGER REFERENCES partners(id),
  referral_id     INTEGER REFERENCES referrals(id),
  amount          DECIMAL(12,2) NOT NULL,        -- Amount in RUB
  commission_rate DECIMAL(5,2) NOT NULL,         -- e.g. 15.00 for 15%
  deal_value      DECIMAL(12,2) NOT NULL,        -- Original deal value
  yookassa_payout_id VARCHAR(100),               -- YooKassa payout ID
  yookassa_status VARCHAR(50) DEFAULT 'pending', -- pending | succeeded | failed | canceled
  payout_method   VARCHAR(50) DEFAULT 'bank_card',
  bank_card_last4 VARCHAR(4),
  error_message   TEXT,
  requested_at    TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  processed_at    TIMESTAMP WITH TIME ZONE,
  confirmed_at    TIMESTAMP WITH TIME ZONE,
  created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_payouts_partner_id ON payouts(partner_id);
CREATE INDEX IF NOT EXISTS idx_payouts_yookassa_payout_id ON payouts(yookassa_payout_id);
CREATE INDEX IF NOT EXISTS idx_payouts_status ON payouts(yookassa_status);

-- Partner events log (for debugging + audit)
CREATE TABLE IF NOT EXISTS partner_events (
  id              SERIAL PRIMARY KEY,
  partner_id      INTEGER REFERENCES partners(id),
  event_type      VARCHAR(100) NOT NULL,   -- onboarded | referral_added | payout_requested | tier_upgraded
  event_data      JSONB,
  created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_partner_events_partner_id ON partner_events(partner_id);
CREATE INDEX IF NOT EXISTS idx_partner_events_type ON partner_events(event_type);

-- Update trigger
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_partners_updated_at
  BEFORE UPDATE ON partners
  FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_referrals_updated_at
  BEFORE UPDATE ON referrals
  FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- =============================================================================
-- VIEWS for reporting
-- =============================================================================

-- Partner leaderboard view
CREATE OR REPLACE VIEW partner_leaderboard AS
SELECT
  p.id,
  p.name,
  p.company,
  p.city,
  p.ref_code,
  p.commission_tier,
  COUNT(r.id) FILTER (WHERE r.status != 'closed_lost') AS total_referrals,
  COUNT(r.id) FILTER (WHERE r.status = 'closed_won' OR r.status = 'paid') AS closed_deals,
  COALESCE(SUM(r.deal_value) FILTER (WHERE r.status = 'closed_won' OR r.status = 'paid'), 0) AS total_deal_value,
  COALESCE(SUM(py.amount) FILTER (WHERE py.yookassa_status = 'succeeded'), 0) AS total_earned,
  COALESCE(SUM(py.amount) FILTER (WHERE py.yookassa_status = 'pending'), 0) AS pending_payout
FROM partners p
LEFT JOIN referrals r ON r.partner_id = p.id
LEFT JOIN payouts py ON py.partner_id = p.id
WHERE p.status = 'active'
GROUP BY p.id, p.name, p.company, p.city, p.ref_code, p.commission_tier
ORDER BY closed_deals DESC, total_referrals DESC;

-- Monthly stats view
CREATE OR REPLACE VIEW monthly_partner_stats AS
SELECT
  DATE_TRUNC('month', r.created_at) AS month,
  COUNT(DISTINCT r.partner_id) AS active_partners,
  COUNT(r.id) AS total_referrals,
  COUNT(r.id) FILTER (WHERE r.status = 'closed_won' OR r.status = 'paid') AS closed_deals,
  COALESCE(SUM(r.deal_value) FILTER (WHERE r.status = 'closed_won' OR r.status = 'paid'), 0) AS closed_deal_value,
  COALESCE(SUM(py.amount) FILTER (WHERE py.yookassa_status = 'succeeded'), 0) AS paid_commissions
FROM referrals r
LEFT JOIN payouts py ON py.referral_id = r.id
GROUP BY DATE_TRUNC('month', r.created_at)
ORDER BY month DESC;

-- Verify schema
SELECT
  'partners' as table_name, COUNT(*) as row_count FROM partners
UNION ALL SELECT 'referrals', COUNT(*) FROM referrals
UNION ALL SELECT 'payouts', COUNT(*) FROM payouts;
