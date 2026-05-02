-- =============================================================================
-- Cold Email Pipeline — Sample Test Leads
-- Use for testing the Research + Sending pipelines before going live
-- =============================================================================

-- Sample global leads (market = 'global')
INSERT INTO leads (email, first_name, last_name, company, position, linkedin_url, website, industry, company_size, market, source)
VALUES
  (
    'test-cmo@example-global-1.com',
    'Alex',
    'Johnson',
    'Acme Analytics Inc',
    'Chief Marketing Officer',
    'https://linkedin.com/in/alex-johnson-example',
    'https://acme-analytics-example.com',
    'Software & SaaS',
    '51-200',
    'global',
    'csv'
  ),
  (
    'test-vp@example-global-2.com',
    'Sarah',
    'Chen',
    'DataDriven Corp',
    'VP Marketing',
    'https://linkedin.com/in/sarah-chen-example',
    'https://datadriven-example.com',
    'E-commerce & Retail',
    '201-500',
    'global',
    'csv'
  ),
  (
    'test-head@example-global-3.com',
    'Michael',
    'Brown',
    'GrowthMetrics Ltd',
    'Head of Growth',
    'https://linkedin.com/in/michael-brown-example',
    'https://growthmetrics-example.com',
    'FinTech',
    '10-50',
    'global',
    'csv'
  )
ON CONFLICT (email) DO NOTHING;

-- Sample Russian leads (market = 'ru')
INSERT INTO leads (email, first_name, last_name, company, position, website, industry, company_size, inn, city, country, market, source)
VALUES
  (
    'test-marketing@primer-ru-1.ru',
    'Алексей',
    'Петров',
    'Пример Аналитика ООО',
    'Директор по маркетингу',
    'https://primer-analitika-example.ru',
    'Маркетинг и реклама',
    '51-200',
    '7701234567',
    'Москва',
    'Russia',
    'ru',
    'csv'
  ),
  (
    'test-cmo@primer-ru-2.ru',
    'Мария',
    'Иванова',
    'ДатаМаркет ЗАО',
    'CMO',
    'https://datamarket-example.ru',
    'Розничная торговля',
    '201-500',
    '7709876543',
    'Санкт-Петербург',
    'Russia',
    'ru',
    'csv'
  )
ON CONFLICT (email) DO NOTHING;

-- Suppression list test entry
INSERT INTO suppression_list (email, reason)
VALUES ('do-not-contact@example.com', 'manual')
ON CONFLICT (email) DO NOTHING;
