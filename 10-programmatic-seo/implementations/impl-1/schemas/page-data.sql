-- pSEO Page Data Schema (SQLite / PostgreSQL compatible)
-- Use when YAML data files exceed 10K rows
-- Migrate from YAML with: deno run -A scripts/yaml-to-db.ts

CREATE TABLE IF NOT EXISTS industries (
  id TEXT PRIMARY KEY,
  name_ru TEXT NOT NULL,
  name_en TEXT NOT NULL,
  slug TEXT NOT NULL UNIQUE,
  category TEXT NOT NULL,
  avg_marketing_budget_pct REAL,
  avg_cac_rub INTEGER,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS cities (
  id TEXT PRIMARY KEY,
  name_ru TEXT NOT NULL,
  name_en TEXT NOT NULL,
  slug TEXT NOT NULL UNIQUE,
  region TEXT,
  population_millions REAL,
  b2b_market_index REAL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS topics (
  id TEXT PRIMARY KEY,
  name_ru TEXT NOT NULL,
  name_en TEXT NOT NULL,
  slug TEXT NOT NULL UNIQUE,
  search_intent TEXT,
  keyword_pattern TEXT,
  avg_search_volume_ru INTEGER,
  kd_yandex INTEGER,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Content table: generated pages
CREATE TABLE IF NOT EXISTS pages (
  id TEXT PRIMARY KEY, -- industry_id[-city_id][-topic_id]
  industry_id TEXT NOT NULL REFERENCES industries(id),
  city_id TEXT REFERENCES cities(id),
  topic_id TEXT REFERENCES topics(id),
  slug TEXT NOT NULL UNIQUE,
  title_ru TEXT NOT NULL,
  title_en TEXT,
  description_ru TEXT,
  description_en TEXT,
  content_ru TEXT,         -- GigaChat-generated Russian content
  content_en TEXT,         -- Claude-generated English content
  word_count_ru INTEGER,
  word_count_en INTEGER,
  quality_score INTEGER,   -- 0-5 quality gate score
  indexnow_submitted_at TIMESTAMP,
  indexed_by_yandex BOOLEAN DEFAULT FALSE,
  yandex_position INTEGER,
  organic_visits_7d INTEGER,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for Hugo content queries
CREATE INDEX IF NOT EXISTS idx_pages_industry ON pages(industry_id);
CREATE INDEX IF NOT EXISTS idx_pages_city ON pages(city_id);
CREATE INDEX IF NOT EXISTS idx_pages_topic ON pages(topic_id);
CREATE INDEX IF NOT EXISTS idx_pages_quality ON pages(quality_score);
CREATE INDEX IF NOT EXISTS idx_pages_indexed ON pages(indexed_by_yandex);

-- Content generation queue
CREATE TABLE IF NOT EXISTS content_queue (
  id TEXT PRIMARY KEY,
  page_id TEXT NOT NULL REFERENCES pages(id),
  status TEXT NOT NULL DEFAULT 'pending', -- pending | generating | done | failed
  language TEXT NOT NULL DEFAULT 'ru',    -- ru | en
  attempt_count INTEGER DEFAULT 0,
  last_attempt_at TIMESTAMP,
  error_message TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_queue_status ON content_queue(status);

-- Indexing log
CREATE TABLE IF NOT EXISTS indexnow_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  urls_submitted INTEGER,
  http_status INTEGER,
  response_body TEXT,
  submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Views for monitoring
CREATE VIEW IF NOT EXISTS content_coverage AS
SELECT
  i.name_ru AS industry,
  COUNT(p.id) AS total_pages,
  SUM(CASE WHEN p.content_ru IS NOT NULL AND p.content_ru != '' THEN 1 ELSE 0 END) AS pages_with_content,
  SUM(CASE WHEN p.indexed_by_yandex THEN 1 ELSE 0 END) AS indexed_pages,
  AVG(p.word_count_ru) AS avg_word_count,
  AVG(p.quality_score) AS avg_quality
FROM industries i
LEFT JOIN pages p ON p.industry_id = i.id
GROUP BY i.id, i.name_ru
ORDER BY total_pages DESC;
