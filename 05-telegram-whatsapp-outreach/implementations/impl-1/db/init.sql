-- Russia CRM Stack — PostgreSQL Schema

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Leads table
CREATE TABLE IF NOT EXISTS leads (
    id                      SERIAL PRIMARY KEY,
    external_id             VARCHAR(128),
    kommo_deal_id           INTEGER,
    full_name               VARCHAR(256),
    phone                   VARCHAR(32),
    telegram_username       VARCHAR(128),
    telegram_chat_id        VARCHAR(64),
    whatsapp_phone          VARCHAR(32),
    email                   VARCHAR(256),
    company_name            VARCHAR(256),
    company_size            VARCHAR(64),
    role                    VARCHAR(128),
    ad_budget_range         VARCHAR(128),
    pain_point              VARCHAR(512),
    source                  VARCHAR(32) DEFAULT 'telegram',
    stage                   VARCHAR(32) DEFAULT 'new',
    qualification_status    VARCHAR(32) DEFAULT 'pending',
    qualification_score     INTEGER DEFAULT 0,
    assigned_rep_id         INTEGER,
    drip_enrolled_at        TIMESTAMPTZ,
    drip_step               INTEGER DEFAULT 0,
    demo_booked_at          TIMESTAMPTZ,
    cal_booking_url         VARCHAR(512),
    meta                    JSONB DEFAULT '{}',
    created_at              TIMESTAMPTZ DEFAULT NOW(),
    updated_at              TIMESTAMPTZ DEFAULT NOW()
);

-- Messages (conversation log)
CREATE TABLE IF NOT EXISTS messages (
    id                  SERIAL PRIMARY KEY,
    lead_id             INTEGER REFERENCES leads(id) ON DELETE CASCADE,
    direction           VARCHAR(8) NOT NULL CHECK (direction IN ('in','out')),
    platform            VARCHAR(32) NOT NULL,
    content             TEXT NOT NULL,
    external_message_id VARCHAR(256),
    sent_at             TIMESTAMPTZ DEFAULT NOW()
);

-- Drip sequence events
CREATE TABLE IF NOT EXISTS drip_events (
    id              SERIAL PRIMARY KEY,
    lead_id         INTEGER REFERENCES leads(id) ON DELETE CASCADE,
    sequence_id     VARCHAR(128) NOT NULL,
    step            INTEGER NOT NULL,
    status          VARCHAR(32) DEFAULT 'scheduled',
    scheduled_at    TIMESTAMPTZ NOT NULL,
    sent_at         TIMESTAMPTZ
);

-- Qualification questions (configurable)
CREATE TABLE IF NOT EXISTS qualification_questions (
    id              SERIAL PRIMARY KEY,
    "order"         INTEGER NOT NULL,
    question_text   TEXT NOT NULL,
    question_key    VARCHAR(64) NOT NULL,
    options         JSONB DEFAULT '[]',
    scores          JSONB DEFAULT '{}',
    active          BOOLEAN DEFAULT TRUE
);

-- Weekly analytics snapshots
CREATE TABLE IF NOT EXISTS weekly_snapshots (
    id                  SERIAL PRIMARY KEY,
    week_start          DATE NOT NULL,
    total_leads         INTEGER DEFAULT 0,
    qualified_leads     INTEGER DEFAULT 0,
    demos_booked        INTEGER DEFAULT 0,
    won_deals           INTEGER DEFAULT 0,
    drip_open_rate      NUMERIC(6,2) DEFAULT 0,
    drip_reply_rate     NUMERIC(6,2) DEFAULT 0,
    source_breakdown    JSONB DEFAULT '{}',
    created_at          TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_leads_stage ON leads(stage);
CREATE INDEX IF NOT EXISTS idx_leads_source ON leads(source);
CREATE INDEX IF NOT EXISTS idx_leads_tg_chat ON leads(telegram_chat_id);
CREATE INDEX IF NOT EXISTS idx_leads_kommo_deal ON leads(kommo_deal_id);
CREATE INDEX IF NOT EXISTS idx_messages_lead ON messages(lead_id);
CREATE INDEX IF NOT EXISTS idx_drip_events_lead ON drip_events(lead_id);
CREATE INDEX IF NOT EXISTS idx_drip_events_scheduled ON drip_events(scheduled_at);

-- Seed qualification questions (Russian B2B SaaS)
INSERT INTO qualification_questions ("order", question_text, question_key, options, scores)
VALUES
  (1,
   'Добрый день! Расскажите, какая у вас основная маркетинговая задача?
1️⃣ Хочу понять, куда уходит рекламный бюджет
2️⃣ Нужно больше лидов из рекламы
3️⃣ Хочу сравнить эффективность разных каналов
4️⃣ Просто изучаю рынок',
   'pain_point',
   '["1","2","3","4"]',
   '{"1":1,"2":1,"3":1,"4":0}'
  ),
  (2,
   'Какой у вас ежемесячный бюджет на рекламу?
1️⃣ Менее 100 000 ₽
2️⃣ 100 000 – 500 000 ₽
3️⃣ Более 500 000 ₽
4️⃣ Пока не запускали рекламу',
   'ad_budget',
   '["1","2","3","4"]',
   '{"1":0,"2":1,"3":1,"4":0}'
  ),
  (3,
   'Вы принимаете решения о покупке маркетинговых инструментов?
1️⃣ Да, я принимаю решения
2️⃣ Нет, мне нужно согласовывать
3️⃣ Я готовлю рекомендацию для руководства',
   'is_decision_maker',
   '["1","2","3"]',
   '{"1":1,"2":0,"3":1}'
  )
ON CONFLICT DO NOTHING;
