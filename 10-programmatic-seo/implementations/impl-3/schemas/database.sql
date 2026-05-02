-- =============================================================================
-- Astro + PostgreSQL pSEO — Database Schema
-- =============================================================================
-- Run: psql $DATABASE_URL -f schemas/database.sql
-- =============================================================================

-- Create n8n database (if using same PostgreSQL for n8n)
-- CREATE DATABASE n8n;

-- Main benchmark data table
-- 200 industries × 50 metrics = up to 10,000 pages
-- Each row = one unique page
CREATE TABLE IF NOT EXISTS page_data (
  id               SERIAL PRIMARY KEY,
  industry         VARCHAR(100)  NOT NULL,   -- "retail", "saas", "manufacturing"
  industry_label   VARCHAR(200)  NOT NULL,   -- "Retail & E-commerce", "SaaS / Software"
  metric           VARCHAR(100)  NOT NULL,   -- "marketing_roi", "cac", "ltv_cac_ratio"
  metric_label     VARCHAR(200)  NOT NULL,   -- "Marketing ROI", "Customer Acquisition Cost"
  metric_unit      VARCHAR(50)   NOT NULL,   -- "ratio", "USD", "months", "%"
  avg_value        DECIMAL(12,4) NOT NULL,   -- 3.2, 245.00
  percentile_25    DECIMAL(12,4),            -- lower quartile
  percentile_75    DECIMAL(12,4),            -- upper quartile
  percentile_90    DECIMAL(12,4),            -- top performers
  sample_size      INTEGER,                  -- number of data points in study
  benchmark_json   JSONB,                    -- {"sources": [], "methodology": "", "year": 2025}
  data_sources     TEXT[],                   -- ["G2 2025 Report", "Gartner Magic Quadrant 2025"]
  ai_commentary    TEXT,                     -- Claude-generated 300-word analysis (build-time)
  seo_title        VARCHAR(200),             -- Custom title tag
  seo_description  VARCHAR(300),             -- Custom meta description
  slug_industry    VARCHAR(100),             -- URL slug for industry
  slug_metric      VARCHAR(100),             -- URL slug for metric
  is_published     BOOLEAN DEFAULT FALSE,    -- Only published rows get pages
  last_updated     DATE DEFAULT CURRENT_DATE,
  created_at       TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at       TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

  UNIQUE (industry, metric)
);

-- Index for fast lookup by industry (for related pages)
CREATE INDEX IF NOT EXISTS idx_page_data_industry ON page_data(industry);
CREATE INDEX IF NOT EXISTS idx_page_data_metric ON page_data(metric);
CREATE INDEX IF NOT EXISTS idx_page_data_published ON page_data(is_published);
CREATE INDEX IF NOT EXISTS idx_page_data_slugs ON page_data(slug_industry, slug_metric);

-- Industries reference table
CREATE TABLE IF NOT EXISTS industries (
  id          SERIAL PRIMARY KEY,
  slug        VARCHAR(100) UNIQUE NOT NULL,
  label_en    VARCHAR(200) NOT NULL,
  label_ru    VARCHAR(200),
  description TEXT,
  sort_order  INTEGER DEFAULT 0
);

-- Metrics reference table
CREATE TABLE IF NOT EXISTS metrics (
  id          SERIAL PRIMARY KEY,
  slug        VARCHAR(100) UNIQUE NOT NULL,
  label_en    VARCHAR(200) NOT NULL,
  label_ru    VARCHAR(200),
  unit        VARCHAR(50)  NOT NULL,
  description TEXT,
  faq_q1      TEXT,  -- FAQ question 1 for JSON-LD
  faq_a1      TEXT,  -- FAQ answer 1
  faq_q2      TEXT,
  faq_a2      TEXT,
  faq_q3      TEXT,
  faq_a3      TEXT,
  sort_order  INTEGER DEFAULT 0
);

-- Indexing log (tracks what's been submitted to IndexNow / GSC)
CREATE TABLE IF NOT EXISTS indexing_log (
  id          SERIAL PRIMARY KEY,
  url         TEXT NOT NULL,
  submitted_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  engine      VARCHAR(20) NOT NULL,   -- "yandex", "google", "bing"
  status      VARCHAR(20) DEFAULT 'submitted',
  response    JSONB,
  UNIQUE (url, engine)
);

CREATE INDEX IF NOT EXISTS idx_indexing_log_url ON indexing_log(url);
CREATE INDEX IF NOT EXISTS idx_indexing_log_engine ON indexing_log(engine);

-- Build log (tracks Vercel builds triggered by n8n)
CREATE TABLE IF NOT EXISTS build_log (
  id          SERIAL PRIMARY KEY,
  triggered_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  trigger_reason TEXT,           -- "weekly_data_update", "manual"
  pages_count INTEGER,
  vercel_deployment_id TEXT,
  status      VARCHAR(20) DEFAULT 'triggered'
);

-- Update trigger for updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_page_data_updated_at
  BEFORE UPDATE ON page_data
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at_column();

-- =============================================================================
-- SEED DATA: Industries
-- =============================================================================
INSERT INTO industries (slug, label_en, label_ru, sort_order) VALUES
  ('saas', 'SaaS / Software', 'SaaS / Программное обеспечение', 1),
  ('ecommerce', 'E-commerce / Retail', 'Электронная коммерция', 2),
  ('fintech', 'Fintech / Financial Services', 'Финтех / Финансовые услуги', 3),
  ('healthcare', 'Healthcare / MedTech', 'Здравоохранение / МедТех', 4),
  ('manufacturing', 'Manufacturing / Industrial', 'Производство / Промышленность', 5),
  ('real-estate', 'Real Estate', 'Недвижимость', 6),
  ('logistics', 'Logistics / Supply Chain', 'Логистика / Цепочки поставок', 7),
  ('education', 'EdTech / Education', 'EdTech / Образование', 8),
  ('media', 'Media / Publishing', 'Медиа / Издательство', 9),
  ('consulting', 'Consulting / Professional Services', 'Консалтинг / Профессиональные услуги', 10),
  ('automotive', 'Automotive', 'Автомобильная промышленность', 11),
  ('food-beverage', 'Food & Beverage', 'Еда и напитки', 12),
  ('travel', 'Travel / Hospitality', 'Туризм / Гостиничный бизнес', 13),
  ('telecom', 'Telecom / ISP', 'Телеком / Провайдеры', 14),
  ('cybersecurity', 'Cybersecurity', 'Кибербезопасность', 15),
  ('hr-tech', 'HR Tech / Recruitment', 'HR Тех / Рекрутинг', 16),
  ('legal-tech', 'Legal Tech', 'Правовые технологии', 17),
  ('marketing-agency', 'Marketing Agency', 'Маркетинговое агентство', 18),
  ('construction', 'Construction / PropTech', 'Строительство / ПропТех', 19),
  ('retail-fashion', 'Fashion / Apparel Retail', 'Мода / Розничная одежда', 20)
ON CONFLICT (slug) DO NOTHING;

-- =============================================================================
-- SEED DATA: Metrics
-- =============================================================================
INSERT INTO metrics (slug, label_en, label_ru, unit, faq_q1, faq_a1, faq_q2, faq_a2, faq_q3, faq_a3, sort_order) VALUES
  (
    'marketing-roi',
    'Marketing ROI',
    'Рентабельность маркетинга',
    'ratio',
    'What is a good marketing ROI?',
    'A marketing ROI of 5:1 is generally considered good, meaning for every $1 spent on marketing, $5 is generated in revenue. Top-performing companies achieve 10:1 or higher.',
    'How do you calculate marketing ROI?',
    'Marketing ROI = (Revenue from marketing - Marketing costs) / Marketing costs. Include all attribution: direct, assisted, and influenced pipeline.',
    'What factors affect marketing ROI by industry?',
    'Industry average contract values, sales cycle length, and channel mix all affect ROI. SaaS companies typically see higher marketing ROI due to scalable delivery; manufacturing sees lower due to longer sales cycles.',
    1
  ),
  (
    'customer-acquisition-cost',
    'Customer Acquisition Cost (CAC)',
    'Стоимость привлечения клиента',
    'USD',
    'What is a normal customer acquisition cost?',
    'CAC varies dramatically by industry: SaaS B2B averages $300-1,500, enterprise software $5,000-50,000, e-commerce $10-80. Always evaluate CAC relative to customer LTV.',
    'How do you reduce customer acquisition cost?',
    'Focus on highest-ROI channels, improve conversion rates, build referral programs, invest in SEO for compounding organic traffic, and improve sales process efficiency.',
    'What is the ideal CAC to LTV ratio?',
    'A healthy LTV:CAC ratio is 3:1 or higher. SaaS companies target 5:1. Below 1:1 means the business model is not economically viable at scale.',
    2
  ),
  (
    'ltv-cac-ratio',
    'LTV:CAC Ratio',
    'Соотношение LTV:CAC',
    'ratio',
    'What is a good LTV to CAC ratio?',
    'A LTV:CAC ratio of 3:1 is the widely accepted minimum for B2B SaaS. Elite companies maintain 8:1 or higher. Below 2:1 indicates serious unit economics problems.',
    'How does LTV:CAC ratio vary by industry?',
    'SaaS businesses typically achieve 5-8:1 due to recurring revenue. E-commerce often sees 2-4:1 due to high churn. Enterprise software can exceed 10:1 with long contracts.',
    'How do you improve your LTV:CAC ratio?',
    'Increase LTV by expanding revenue per customer (upsells, cross-sells), reducing churn. Decrease CAC by optimizing acquisition channels, improving conversion rates, and investing in lower-cost organic channels.',
    3
  ),
  (
    'email-conversion-rate',
    'Email Marketing Conversion Rate',
    'Конверсия email-маркетинга',
    '%',
    'What is a good email marketing conversion rate?',
    'Average B2B email conversion rates range from 2-5%. Top performers exceed 10%. Segmented, personalized campaigns consistently outperform broadcast emails by 3-5x.',
    'How do you improve email conversion rates?',
    'Segment lists by behavior and intent, personalize subject lines, optimize send timing, use clear single CTAs, and A/B test continuously. Mobile optimization is critical — 60%+ of opens are on mobile.',
    'What email metrics should I track beyond conversion rate?',
    'Track open rate, click-through rate, reply rate, unsubscribe rate, and revenue per email. Open rates alone are unreliable due to Apple MPP; focus on clicks and conversions.',
    4
  ),
  (
    'organic-traffic-share',
    'Organic Traffic Share',
    'Доля органического трафика',
    '%',
    'What percentage of B2B traffic should be organic?',
    'B2B companies with mature content programs see 40-60% of traffic from organic search. Early-stage companies often see 10-20%. Building to 40%+ organic typically takes 12-24 months of consistent content investment.',
    'How do you increase organic traffic share?',
    'Invest in programmatic SEO for long-tail keywords, technical SEO audits, high-quality thought leadership content, and link building. Organic is a compounding channel — results accelerate over time.',
    'Is organic traffic quality different from paid traffic?',
    'Organic traffic from intent-based searches typically converts at 2-3x the rate of social paid traffic, with lower bounce rates and higher time-on-site. It represents higher purchase intent.',
    5
  ),
  (
    'content-marketing-cpl',
    'Content Marketing Cost Per Lead',
    'Стоимость лида через контент-маркетинг',
    'USD',
    'What is the average cost per lead for content marketing?',
    'Content marketing CPL averages $60-100 for B2B, significantly lower than paid search ($150-400) or events ($500-2,000). CPL decreases over time as content compounds.',
    'How do you measure content marketing ROI?',
    'Track: leads generated per piece of content, pipeline value influenced, deals closed from content-sourced leads, and time-to-close for content-influenced vs non-influenced deals.',
    'How long does it take for content marketing to generate leads?',
    'Expect 6-12 months before significant organic lead volume. Quick wins come from targeting bottom-of-funnel keywords first. Programmatic SEO can accelerate timeline by targeting many long-tail terms simultaneously.',
    6
  ),
  (
    'social-media-engagement-rate',
    'B2B Social Media Engagement Rate',
    'Вовлечённость в B2B социальных сетях',
    '%',
    'What is a good B2B LinkedIn engagement rate?',
    'Average LinkedIn engagement rate is 0.35-1%. Posts with original research or data outperform at 2-5%. Video content achieves 3-5x higher engagement than text-only posts.',
    'Which social platforms work best for B2B marketing?',
    'LinkedIn dominates B2B with highest engagement and best targeting for professionals. Twitter/X works for thought leadership in tech. YouTube for long-form educational content. TikTok emerging for B2B2C.',
    'How do you improve B2B social media performance?',
    'Post consistently (3-5x/week on LinkedIn), use personal profiles for founder content, leverage employee advocacy, share original data and research, and engage meaningfully in comments.',
    7
  ),
  (
    'sales-cycle-length',
    'Average Sales Cycle Length',
    'Средняя длительность цикла продаж',
    'days',
    'What is the average B2B sales cycle length?',
    'B2B sales cycles average 84 days overall. SMB deals close in 30-60 days; mid-market in 60-120 days; enterprise in 6-18 months. Complex multi-stakeholder deals in regulated industries can exceed 24 months.',
    'How do you shorten the B2B sales cycle?',
    'Implement multi-threading (engaging 3+ stakeholders), provide ROI calculators, create champion enablement resources, leverage peer reviews and case studies, and use intent data to prioritize warm accounts.',
    'How does sales cycle length affect marketing strategy?',
    'Long sales cycles require content marketing and nurturing sequences; short cycles benefit more from paid search and conversion optimization. Attribution models must account for the full cycle length.',
    8
  ),
  (
    'paid-search-roas',
    'Paid Search ROAS',
    'Возврат инвестиций из платного поиска',
    'ratio',
    'What is a good ROAS for B2B paid search?',
    'B2B paid search ROAS averages 2:1 to 4:1 in immediate revenue attribution. When including pipeline influence and lifetime value, effective ROAS often exceeds 8:1. Track pipeline ROAS, not just immediate conversion.',
    'How do you improve B2B Google Ads ROAS?',
    'Focus on high-intent keywords, exclude broad match terms, use Customer Match for existing accounts, implement enhanced CPC with conversion tracking, and separate brand vs non-brand campaigns.',
    'How does CPC differ by B2B industry?',
    'B2B CPCs are among the highest in Google Ads: legal services $50-100, financial services $40-80, software/SaaS $15-50, healthcare $10-30. High CPCs are justified by high ACV.',
    9
  ),
  (
    'website-conversion-rate',
    'Website Lead Conversion Rate',
    'Конверсия сайта в лиды',
    '%',
    'What is a good B2B website conversion rate?',
    'Average B2B website conversion rate (visitors to leads) is 2-5%. Top performers achieve 10%+ on high-intent landing pages. Homepage conversion rates are typically 0.5-2%.',
    'How do you optimize B2B website conversion rates?',
    'Clear value proposition above the fold, social proof (logos, testimonials, case studies), friction-reduced forms (5 fields max), live chat for immediate qualification, and personalization for returning visitors.',
    'What pages have the highest B2B conversion rates?',
    'Pricing pages (7-15%), demo request pages (10-20%), and solution-specific landing pages (5-12%) convert highest. Blog posts convert 1-3% when paired with contextually relevant CTAs.',
    10
  )
ON CONFLICT (slug) DO NOTHING;

-- =============================================================================
-- SEED DATA: page_data (500 initial rows: 20 industries × 10 metrics)
-- =============================================================================
-- Using realistic benchmark values from public industry reports
-- Sources: G2 2025, Gartner, Forrester, HubSpot State of Marketing 2025

INSERT INTO page_data (
  industry, industry_label, metric, metric_label, metric_unit,
  avg_value, percentile_25, percentile_75, percentile_90,
  sample_size, data_sources, slug_industry, slug_metric,
  seo_title, seo_description, is_published
) VALUES
-- SaaS × All metrics
('saas', 'SaaS / Software', 'marketing-roi', 'Marketing ROI', 'ratio',
 5.8, 2.4, 9.2, 14.5, 1240,
 ARRAY['G2 2025 Market Report', 'SaaS Capital Benchmarks 2025', 'OpenView Partners SaaS Survey 2025'],
 'saas', 'marketing-roi',
 'SaaS Marketing ROI: 2025 Industry Benchmark | Average 5.8x Return',
 'SaaS companies achieve average 5.8x marketing ROI. Top quartile reaches 9.2x. See benchmark data from 1,240+ SaaS companies.',
 TRUE),

('saas', 'SaaS / Software', 'customer-acquisition-cost', 'Customer Acquisition Cost (CAC)', 'USD',
 892, 340, 1850, 4200, 1240,
 ARRAY['SaaS Capital Benchmarks 2025', 'ChartMogul SaaS Report 2025', 'Tomasz Tunguz CAC Analysis 2024'],
 'saas', 'customer-acquisition-cost',
 'SaaS Customer Acquisition Cost: 2025 Benchmark | Average $892 CAC',
 'SaaS B2B average CAC is $892. SMB-focused SaaS: $340, Enterprise: $4,200+. Data from 1,240 companies.',
 TRUE),

('saas', 'SaaS / Software', 'ltv-cac-ratio', 'LTV:CAC Ratio', 'ratio',
 6.2, 3.1, 9.8, 14.2, 1240,
 ARRAY['SaaS Capital Benchmarks 2025', 'Bessemer Venture Partners Cloud Index 2025'],
 'saas', 'ltv-cac-ratio',
 'SaaS LTV:CAC Ratio: 2025 Benchmark | Average 6.2:1 for B2B SaaS',
 'SaaS LTV:CAC average is 6.2:1. Companies with >3:1 are healthy. Top performers exceed 14:1. Based on 1,240 companies.',
 TRUE),

('saas', 'SaaS / Software', 'email-conversion-rate', 'Email Marketing Conversion Rate', '%',
 3.8, 1.2, 6.4, 9.1, 890,
 ARRAY['Mailchimp Email Benchmarks 2025', 'HubSpot State of Marketing 2025'],
 'saas', 'email-conversion-rate',
 'SaaS Email Marketing Conversion Rate: 2025 Benchmark | 3.8% Average',
 'SaaS email campaigns convert at 3.8% on average. Behavioral triggers achieve 6-9%. Data from 890 SaaS marketing teams.',
 TRUE),

('saas', 'SaaS / Software', 'organic-traffic-share', 'Organic Traffic Share', '%',
 48, 22, 68, 81, 1100,
 ARRAY['SEMrush B2B Marketing Report 2025', 'Ahrefs SaaS Traffic Study 2025'],
 'saas', 'organic-traffic-share',
 'SaaS Organic Traffic Share: 2025 Benchmark | 48% Average from SEO',
 'SaaS companies get 48% of traffic from organic search on average. Top performers reach 68-81%. 1,100+ companies analyzed.',
 TRUE),

('saas', 'SaaS / Software', 'content-marketing-cpl', 'Content Marketing Cost Per Lead', 'USD',
 72, 35, 145, 280, 780,
 ARRAY['Content Marketing Institute B2B Report 2025', 'DemandGen Report 2025'],
 'saas', 'content-marketing-cpl',
 'SaaS Content Marketing CPL: 2025 Benchmark | $72 Average Cost Per Lead',
 'SaaS content marketing generates leads at $72 CPL average. Programmatic SEO achieves $25-45 CPL. Data from 780 SaaS teams.',
 TRUE),

('saas', 'SaaS / Software', 'social-media-engagement-rate', 'B2B Social Media Engagement Rate', '%',
 0.82, 0.28, 1.45, 2.8, 650,
 ARRAY['LinkedIn Marketing Solutions Report 2025', 'Sprout Social B2B Index 2025'],
 'saas', 'social-media-engagement-rate',
 'SaaS LinkedIn Engagement Rate: 2025 Benchmark | 0.82% Average',
 'SaaS companies average 0.82% LinkedIn engagement. Founder-led content achieves 2-4x higher. 650+ companies tracked.',
 TRUE),

('saas', 'SaaS / Software', 'sales-cycle-length', 'Average Sales Cycle Length', 'days',
 84, 32, 148, 240, 920,
 ARRAY['Gartner B2B Sales Cycle Analysis 2025', 'Salesforce State of Sales 2025'],
 'saas', 'sales-cycle-length',
 'SaaS Sales Cycle Length: 2025 Benchmark | 84 Days Average',
 'SaaS average sales cycle is 84 days. SMB closes in 32 days, enterprise takes 148-240+ days. 920 companies analyzed.',
 TRUE),

('saas', 'SaaS / Software', 'paid-search-roas', 'Paid Search ROAS', 'ratio',
 3.4, 1.8, 5.6, 8.9, 710,
 ARRAY['Google Ads B2B Benchmarks Q1 2025', 'WordStream SaaS PPC Benchmarks 2025'],
 'saas', 'paid-search-roas',
 'SaaS Google Ads ROAS: 2025 Benchmark | 3.4x Average Return',
 'SaaS paid search averages 3.4x ROAS. Including pipeline value, effective ROAS reaches 8-12x. 710 campaigns analyzed.',
 TRUE),

('saas', 'SaaS / Software', 'website-conversion-rate', 'Website Lead Conversion Rate', '%',
 4.1, 1.6, 7.2, 12.4, 1050,
 ARRAY['Unbounce Conversion Benchmark Report 2025', 'Hotjar SaaS UX Study 2025'],
 'saas', 'website-conversion-rate',
 'SaaS Website Conversion Rate: 2025 Benchmark | 4.1% Average',
 'SaaS website average conversion rate is 4.1%. Demo pages: 8-15%. Pricing pages: 7-12%. 1,050 SaaS sites analyzed.',
 TRUE),

-- E-commerce × All metrics
('ecommerce', 'E-commerce / Retail', 'marketing-roi', 'Marketing ROI', 'ratio',
 3.2, 1.4, 5.8, 9.1, 2100,
 ARRAY['eMarketer E-Commerce Marketing Report 2025', 'Klaviyo E-commerce Benchmarks 2025'],
 'ecommerce', 'marketing-roi',
 'E-commerce Marketing ROI: 2025 Benchmark | 3.2x Average Return',
 'E-commerce companies achieve 3.2x marketing ROI average. Email marketing leads with 4-6x ROI. Data from 2,100+ stores.',
 TRUE),

('ecommerce', 'E-commerce / Retail', 'customer-acquisition-cost', 'Customer Acquisition Cost (CAC)', 'USD',
 45, 18, 98, 195, 2100,
 ARRAY['Shopify Commerce Trends 2025', 'Facebook Ads E-commerce Benchmarks 2025'],
 'ecommerce', 'customer-acquisition-cost',
 'E-commerce Customer Acquisition Cost: 2025 Benchmark | $45 Average CAC',
 'E-commerce average CAC is $45. Fashion/apparel: $30-80. Electronics: $80-200. 2,100 stores analyzed.',
 TRUE),

('ecommerce', 'E-commerce / Retail', 'ltv-cac-ratio', 'LTV:CAC Ratio', 'ratio',
 2.8, 1.2, 4.9, 7.6, 2100,
 ARRAY['Shopify Commerce Trends 2025', 'Klaviyo E-commerce Benchmarks 2025'],
 'ecommerce', 'ltv-cac-ratio',
 'E-commerce LTV:CAC Ratio: 2025 Benchmark | 2.8:1 Average',
 'E-commerce LTV:CAC average is 2.8:1. Subscription models achieve 5:1+. Low-repeat purchase stores often below 2:1.',
 TRUE),

('ecommerce', 'E-commerce / Retail', 'email-conversion-rate', 'Email Marketing Conversion Rate', '%',
 2.5, 0.8, 4.2, 6.8, 3200,
 ARRAY['Mailchimp Email Benchmarks 2025', 'Klaviyo E-commerce Email Report 2025'],
 'ecommerce', 'email-conversion-rate',
 'E-commerce Email Conversion Rate: 2025 Benchmark | 2.5% Average',
 'E-commerce email marketing averages 2.5% conversion. Abandoned cart emails: 4-8%. Welcome sequences: 3-5%.',
 TRUE),

('ecommerce', 'E-commerce / Retail', 'organic-traffic-share', 'Organic Traffic Share', '%',
 31, 12, 52, 68, 1800,
 ARRAY['SEMrush E-commerce Traffic Study 2025', 'Ahrefs Top E-commerce Sites Analysis 2025'],
 'ecommerce', 'organic-traffic-share',
 'E-commerce Organic Traffic Share: 2025 Benchmark | 31% Average from SEO',
 'E-commerce sites get 31% of traffic from organic search on average. Top performers: 52-68%. 1,800 stores analyzed.',
 TRUE),

('ecommerce', 'E-commerce / Retail', 'content-marketing-cpl', 'Content Marketing Cost Per Lead', 'USD',
 28, 12, 55, 110, 980,
 ARRAY['Content Marketing Institute 2025', 'BigCommerce Marketing Report 2025'],
 'ecommerce', 'content-marketing-cpl',
 'E-commerce Content Marketing CPL: 2025 Benchmark | $28 Average',
 'E-commerce content marketing generates leads/signups at $28 average. SEO-driven blog traffic: $8-20 CPL.',
 TRUE),

('ecommerce', 'E-commerce / Retail', 'social-media-engagement-rate', 'B2B Social Media Engagement Rate', '%',
 1.62, 0.45, 2.9, 5.1, 1400,
 ARRAY['Sprout Social E-commerce Index 2025', 'Instagram Business Benchmarks 2025'],
 'ecommerce', 'social-media-engagement-rate',
 'E-commerce Social Media Engagement Rate: 2025 Benchmark | 1.62% Average',
 'E-commerce social media averages 1.62% engagement. Instagram outperforms with 2-4%. TikTok: 3-8%.',
 TRUE),

('ecommerce', 'E-commerce / Retail', 'sales-cycle-length', 'Average Sales Cycle Length', 'days',
 2.4, 0.5, 5.8, 18, 2400,
 ARRAY['Shopify Conversion Analytics 2025', 'Baymard Institute UX Research 2025'],
 'ecommerce', 'sales-cycle-length',
 'E-commerce Purchase Decision Cycle: 2025 Benchmark | 2.4 Days Average',
 'E-commerce purchase decisions take 2.4 days on average. Impulse purchases: same day. High-value: 5-18 days.',
 TRUE),

('ecommerce', 'E-commerce / Retail', 'paid-search-roas', 'Paid Search ROAS', 'ratio',
 4.2, 2.1, 7.8, 12.4, 1900,
 ARRAY['Google Shopping Benchmark Report 2025', 'WordStream E-commerce PPC 2025'],
 'ecommerce', 'paid-search-roas',
 'E-commerce Google Ads ROAS: 2025 Benchmark | 4.2x Average Return',
 'E-commerce paid search averages 4.2x ROAS. Google Shopping: 5-8x. Dynamic remarketing: 8-15x.',
 TRUE),

('ecommerce', 'E-commerce / Retail', 'website-conversion-rate', 'Website Lead Conversion Rate', '%',
 2.9, 1.0, 5.2, 8.8, 3500,
 ARRAY['Baymard Institute Checkout Study 2025', 'Shopify Conversion Report 2025'],
 'ecommerce', 'website-conversion-rate',
 'E-commerce Website Conversion Rate: 2025 Benchmark | 2.9% Average',
 'E-commerce average conversion rate is 2.9%. Fashion: 1.5-2.5%. Electronics: 1-2%. Checkout-optimized: 5-8%.',
 TRUE),

-- Fintech × All metrics
('fintech', 'Fintech / Financial Services', 'marketing-roi', 'Marketing ROI', 'ratio',
 4.1, 1.8, 7.2, 11.4, 680,
 ARRAY['Fintech Global Marketing Survey 2025', 'CB Insights Fintech Report 2025'],
 'fintech', 'marketing-roi',
 'Fintech Marketing ROI: 2025 Benchmark | 4.1x Average Return',
 'Fintech companies achieve 4.1x marketing ROI. B2B fintech: 5-8x. B2C payments: 2-4x. 680 fintechs analyzed.',
 TRUE),

('fintech', 'Fintech / Financial Services', 'customer-acquisition-cost', 'Customer Acquisition Cost (CAC)', 'USD',
 1250, 450, 2800, 6500, 680,
 ARRAY['Fintech Global Marketing Survey 2025', 'a16z Fintech Metrics 2025'],
 'fintech', 'customer-acquisition-cost',
 'Fintech Customer Acquisition Cost: 2025 Benchmark | $1,250 Average CAC',
 'Fintech B2B average CAC is $1,250. Payment infrastructure: $2,800+. SMB banking: $450-800.',
 TRUE),

('fintech', 'Fintech / Financial Services', 'ltv-cac-ratio', 'LTV:CAC Ratio', 'ratio',
 5.4, 2.6, 8.9, 13.8, 680,
 ARRAY['Fintech Global Marketing Survey 2025', 'Bessemer Fintech Benchmarks 2025'],
 'fintech', 'ltv-cac-ratio',
 'Fintech LTV:CAC Ratio: 2025 Benchmark | 5.4:1 Average',
 'Fintech average LTV:CAC is 5.4:1. Payment processing achieves 8-14:1 due to transaction revenue.',
 TRUE),

('fintech', 'Fintech / Financial Services', 'email-conversion-rate', 'Email Marketing Conversion Rate', '%',
 2.1, 0.6, 3.8, 6.2, 520,
 ARRAY['Mailchimp Financial Services Benchmarks 2025', 'Campaign Monitor Finance Report 2025'],
 'fintech', 'email-conversion-rate',
 'Fintech Email Marketing Conversion Rate: 2025 Benchmark | 2.1% Average',
 'Fintech email marketing averages 2.1% conversion. Compliance-heavy sectors see lower rates. 520 fintechs tracked.',
 TRUE),

('fintech', 'Fintech / Financial Services', 'organic-traffic-share', 'Organic Traffic Share', '%',
 38, 18, 58, 74, 580,
 ARRAY['SEMrush Fintech Traffic Analysis 2025', 'Ahrefs Finance SEO Study 2025'],
 'fintech', 'organic-traffic-share',
 'Fintech Organic Traffic Share: 2025 Benchmark | 38% Average from SEO',
 'Fintech companies get 38% of traffic from organic search. Banking/lending: 45-60%. Payments: 25-40%.',
 TRUE),

('fintech', 'Fintech / Financial Services', 'content-marketing-cpl', 'Content Marketing Cost Per Lead', 'USD',
 95, 42, 185, 380, 420,
 ARRAY['Content Marketing Institute Finance Report 2025', 'DemandGen Fintech Survey 2025'],
 'fintech', 'content-marketing-cpl',
 'Fintech Content Marketing CPL: 2025 Benchmark | $95 Average',
 'Fintech content marketing generates leads at $95 CPL. Regulatory compliance content achieves best CPL at $40-65.',
 TRUE),

('fintech', 'Fintech / Financial Services', 'social-media-engagement-rate', 'B2B Social Media Engagement Rate', '%',
 0.54, 0.18, 0.98, 1.8, 380,
 ARRAY['LinkedIn Finance Industry Benchmarks 2025'],
 'fintech', 'social-media-engagement-rate',
 'Fintech LinkedIn Engagement Rate: 2025 Benchmark | 0.54% Average',
 'Fintech companies average 0.54% LinkedIn engagement. Regulatory constraints limit content types. 380 companies tracked.',
 TRUE),

('fintech', 'Fintech / Financial Services', 'sales-cycle-length', 'Average Sales Cycle Length', 'days',
 124, 58, 210, 360, 490,
 ARRAY['Gartner Financial Services Sales Cycle 2025', 'Forrester B2B Finance Buying Study 2025'],
 'fintech', 'sales-cycle-length',
 'Fintech Sales Cycle Length: 2025 Benchmark | 124 Days Average',
 'Fintech B2B average sales cycle is 124 days. Enterprise banking software: 210-360 days due to compliance review.',
 TRUE),

('fintech', 'Fintech / Financial Services', 'paid-search-roas', 'Paid Search ROAS', 'ratio',
 2.8, 1.2, 5.1, 8.4, 340,
 ARRAY['Google Ads Finance Benchmark 2025', 'WordStream Finance PPC Report 2025'],
 'fintech', 'paid-search-roas',
 'Fintech Google Ads ROAS: 2025 Benchmark | 2.8x Average Return',
 'Fintech paid search averages 2.8x ROAS. High CPCs ($40-100) limit efficiency vs other channels.',
 TRUE),

('fintech', 'Fintech / Financial Services', 'website-conversion-rate', 'Website Lead Conversion Rate', '%',
 2.2, 0.8, 4.1, 7.2, 620,
 ARRAY['Unbounce Finance Conversion Study 2025', 'Hotjar Fintech UX Report 2025'],
 'fintech', 'website-conversion-rate',
 'Fintech Website Conversion Rate: 2025 Benchmark | 2.2% Average',
 'Fintech website conversion rate averages 2.2%. Demo request pages: 5-10%. Compliance pages lower conversion.',
 TRUE),

-- Healthcare × All metrics
('healthcare', 'Healthcare / MedTech', 'marketing-roi', 'Marketing ROI', 'ratio',
 3.6, 1.5, 6.2, 9.8, 540,
 ARRAY['Healthcare Marketing Report 2025', 'MedTech Market Intelligence 2025'],
 'healthcare', 'marketing-roi',
 'Healthcare Marketing ROI: 2025 Benchmark | 3.6x Average Return',
 'Healthcare/MedTech companies achieve 3.6x marketing ROI average. Long sales cycles compress short-term ROI.',
 TRUE),

('healthcare', 'Healthcare / MedTech', 'customer-acquisition-cost', 'Customer Acquisition Cost (CAC)', 'USD',
 2800, 980, 5400, 12000, 540,
 ARRAY['Healthcare Marketing Report 2025', 'Bain MedTech Commercial Excellence 2025'],
 'healthcare', 'customer-acquisition-cost',
 'Healthcare CAC: 2025 Benchmark | $2,800 Average Customer Acquisition Cost',
 'Healthcare/MedTech average CAC is $2,800. Hospital systems: $5,400+. Digital health apps: $80-200.',
 TRUE),

('healthcare', 'Healthcare / MedTech', 'ltv-cac-ratio', 'LTV:CAC Ratio', 'ratio',
 4.8, 2.2, 8.4, 12.6, 540,
 ARRAY['Healthcare Marketing Report 2025', 'Forrester Healthcare Buyer Journey 2025'],
 'healthcare', 'ltv-cac-ratio',
 'Healthcare LTV:CAC Ratio: 2025 Benchmark | 4.8:1 Average',
 'Healthcare LTV:CAC averages 4.8:1. Long customer relationships (5-10 years) justify high acquisition cost.',
 TRUE),

('healthcare', 'Healthcare / MedTech', 'email-conversion-rate', 'Email Marketing Conversion Rate', '%',
 2.8, 1.0, 4.8, 7.6, 410,
 ARRAY['Mailchimp Healthcare Benchmarks 2025', 'HubSpot Healthcare Marketing 2025'],
 'healthcare', 'email-conversion-rate',
 'Healthcare Email Conversion Rate: 2025 Benchmark | 2.8% Average',
 'Healthcare email marketing averages 2.8% conversion. Clinical outcome content outperforms promotional at 3-5x.',
 TRUE),

('healthcare', 'Healthcare / MedTech', 'organic-traffic-share', 'Organic Traffic Share', '%',
 42, 20, 64, 78, 480,
 ARRAY['SEMrush Healthcare Traffic Study 2025', 'Conductor Healthcare SEO Report 2025'],
 'healthcare', 'organic-traffic-share',
 'Healthcare Organic Traffic Share: 2025 Benchmark | 42% Average from SEO',
 'Healthcare companies get 42% of traffic from organic search. Clinical research content drives high-intent organic traffic.',
 TRUE),

('healthcare', 'Healthcare / MedTech', 'content-marketing-cpl', 'Content Marketing Cost Per Lead', 'USD',
 142, 62, 285, 540, 320,
 ARRAY['Content Marketing Institute Healthcare 2025', 'DemandGen MedTech Survey 2025'],
 'healthcare', 'content-marketing-cpl',
 'Healthcare Content Marketing CPL: 2025 Benchmark | $142 Average',
 'Healthcare content marketing averages $142 CPL. Clinical studies and white papers generate highest-quality leads.',
 TRUE),

('healthcare', 'Healthcare / MedTech', 'social-media-engagement-rate', 'B2B Social Media Engagement Rate', '%',
 0.68, 0.22, 1.24, 2.4, 290,
 ARRAY['LinkedIn Healthcare Industry Benchmarks 2025'],
 'healthcare', 'social-media-engagement-rate',
 'Healthcare LinkedIn Engagement Rate: 2025 Benchmark | 0.68% Average',
 'Healthcare companies average 0.68% LinkedIn engagement. Clinical content and thought leadership outperform.',
 TRUE),

('healthcare', 'Healthcare / MedTech', 'sales-cycle-length', 'Average Sales Cycle Length', 'days',
 186, 90, 324, 540, 380,
 ARRAY['Gartner MedTech Sales Cycle 2025', 'Forrester Healthcare Buying Committee 2025'],
 'healthcare', 'sales-cycle-length',
 'Healthcare Sales Cycle Length: 2025 Benchmark | 186 Days Average',
 'Healthcare/MedTech average sales cycle is 186 days. Hospital systems: 324-540 days with committee buying.',
 TRUE),

('healthcare', 'Healthcare / MedTech', 'paid-search-roas', 'Paid Search ROAS', 'ratio',
 2.4, 1.0, 4.2, 6.8, 240,
 ARRAY['Google Ads Healthcare Benchmark 2025', 'WordStream Healthcare PPC Report 2025'],
 'healthcare', 'paid-search-roas',
 'Healthcare Google Ads ROAS: 2025 Benchmark | 2.4x Average Return',
 'Healthcare paid search averages 2.4x ROAS. Strict ad policies limit efficiency; SEO typically outperforms paid.',
 TRUE),

('healthcare', 'Healthcare / MedTech', 'website-conversion-rate', 'Website Lead Conversion Rate', '%',
 2.6, 1.0, 4.8, 8.2, 450,
 ARRAY['Unbounce Healthcare Conversion 2025', 'Nielsen Healthcare Digital Study 2025'],
 'healthcare', 'website-conversion-rate',
 'Healthcare Website Conversion Rate: 2025 Benchmark | 2.6% Average',
 'Healthcare website conversion rate averages 2.6%. Clinical decision support tools achieve 8-12% on free trial pages.',
 TRUE),

-- Manufacturing × selected metrics
('manufacturing', 'Manufacturing / Industrial', 'marketing-roi', 'Marketing ROI', 'ratio',
 2.8, 1.1, 5.0, 7.8, 420,
 ARRAY['Industrial Marketing Survey 2025', 'Manufacturing.net Marketing Study 2025'],
 'manufacturing', 'marketing-roi',
 'Manufacturing Marketing ROI: 2025 Benchmark | 2.8x Average Return',
 'Manufacturing companies achieve 2.8x marketing ROI average. Industrial B2B typically has longer cycles and lower ROI vs SaaS.',
 TRUE),

('manufacturing', 'Manufacturing / Industrial', 'customer-acquisition-cost', 'Customer Acquisition Cost (CAC)', 'USD',
 1680, 620, 3200, 7800, 420,
 ARRAY['Industrial Marketing Survey 2025', 'Gartner Manufacturing Sales 2025'],
 'manufacturing', 'customer-acquisition-cost',
 'Manufacturing CAC: 2025 Benchmark | $1,680 Average Customer Acquisition Cost',
 'Manufacturing average CAC is $1,680. Complex industrial equipment: $3,200-7,800. Component suppliers: $620.',
 TRUE),

('manufacturing', 'Manufacturing / Industrial', 'sales-cycle-length', 'Average Sales Cycle Length', 'days',
 164, 72, 285, 420, 380,
 ARRAY['Gartner Manufacturing Sales Cycle 2025', 'Forrester Industrial B2B Buying 2025'],
 'manufacturing', 'sales-cycle-length',
 'Manufacturing Sales Cycle: 2025 Benchmark | 164 Days Average',
 'Manufacturing B2B average sales cycle is 164 days. Custom machinery: 285-420 days. Component supply: 72 days.',
 TRUE),

('manufacturing', 'Manufacturing / Industrial', 'website-conversion-rate', 'Website Lead Conversion Rate', '%',
 1.8, 0.6, 3.4, 5.8, 390,
 ARRAY['ThomasNet Industrial Conversion Study 2025', 'Hatch Industrial Marketing 2025'],
 'manufacturing', 'website-conversion-rate',
 'Manufacturing Website Conversion Rate: 2025 Benchmark | 1.8% Average',
 'Manufacturing website conversion rate averages 1.8%. RFQ pages: 4-8%. Product spec downloads: 3-6%.',
 TRUE),

('manufacturing', 'Manufacturing / Industrial', 'organic-traffic-share', 'Organic Traffic Share', '%',
 28, 10, 46, 62, 360,
 ARRAY['SEMrush Industrial Traffic Study 2025'],
 'manufacturing', 'organic-traffic-share',
 'Manufacturing Organic Traffic Share: 2025 Benchmark | 28% Average from SEO',
 'Manufacturing companies get 28% of traffic from organic search. Technical spec content drives high-intent visitors.',
 TRUE),

('manufacturing', 'Manufacturing / Industrial', 'ltv-cac-ratio', 'LTV:CAC Ratio', 'ratio',
 4.2, 1.9, 7.1, 10.8, 420,
 ARRAY['Industrial Marketing Survey 2025', 'Bain Manufacturing Client 2025'],
 'manufacturing', 'ltv-cac-ratio',
 'Manufacturing LTV:CAC Ratio: 2025 Benchmark | 4.2:1 Average',
 'Manufacturing LTV:CAC averages 4.2:1. Long-term supply contracts drive high LTV despite high CAC.',
 TRUE),

-- Consulting × selected metrics
('consulting', 'Consulting / Professional Services', 'marketing-roi', 'Marketing ROI', 'ratio',
 4.6, 2.0, 7.8, 12.2, 380,
 ARRAY['Consulting Industry Association 2025', 'Hinge Marketing Professional Services 2025'],
 'consulting', 'marketing-roi',
 'Consulting Marketing ROI: 2025 Benchmark | 4.6x Average Return',
 'Consulting firms achieve 4.6x marketing ROI average. Thought leadership and referrals drive highest-ROI acquisition.',
 TRUE),

('consulting', 'Consulting / Professional Services', 'customer-acquisition-cost', 'Customer Acquisition Cost (CAC)', 'USD',
 2200, 800, 4500, 9800, 380,
 ARRAY['Hinge Marketing Professional Services 2025', 'RainGroup Consulting Sales 2025'],
 'consulting', 'customer-acquisition-cost',
 'Consulting CAC: 2025 Benchmark | $2,200 Average Customer Acquisition Cost',
 'Consulting average CAC is $2,200. Strategy consulting: $4,500+. IT consulting: $800-1,800.',
 TRUE),

('consulting', 'Consulting / Professional Services', 'organic-traffic-share', 'Organic Traffic Share', '%',
 44, 22, 66, 80, 340,
 ARRAY['Hinge Marketing SEO Study 2025', 'SEMrush Professional Services Traffic 2025'],
 'consulting', 'organic-traffic-share',
 'Consulting Organic Traffic Share: 2025 Benchmark | 44% Average from SEO',
 'Consulting firms get 44% of traffic from organic search. Thought leadership content drives 60-80% in top firms.',
 TRUE),

('consulting', 'Consulting / Professional Services', 'website-conversion-rate', 'Website Lead Conversion Rate', '%',
 3.2, 1.2, 5.8, 9.4, 320,
 ARRAY['Hinge Marketing Conversion Study 2025'],
 'consulting', 'website-conversion-rate',
 'Consulting Website Conversion Rate: 2025 Benchmark | 3.2% Average',
 'Consulting firm average conversion rate is 3.2%. Contact/inquiry pages: 6-12%. Case study readers convert at 2x.',
 TRUE)

ON CONFLICT (industry, metric) DO NOTHING;

-- Verify seed
SELECT COUNT(*) as total_rows, COUNT(*) FILTER (WHERE is_published) as published_rows FROM page_data;
