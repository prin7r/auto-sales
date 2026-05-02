-- ============================================================
-- Intelligence Platform — Scoring Views and Analytics
-- ============================================================

-- ---- Main Intelligence Scoring View ----
-- Ranks unseen jobs by weighted opportunity score
CREATE OR REPLACE VIEW v_top_opportunities AS
SELECT
  j.id,
  j.platform,
  j.title,
  j.description,
  j.budget_type,
  j.budget_hourly,
  j.budget_fixed_min,
  j.budget_fixed_max,
  j.currency,
  j.bid_count,
  j.client_total_spent,
  j.client_rating,
  j.client_country,
  j.job_url,
  j.posted_at,
  j.skills,
  j.platform_category,

  -- === INTELLIGENCE SCORE FORMULA ===
  (
    -- 1. Client quality (40%): how much has this client spent before?
    (CASE
      WHEN j.client_total_spent > 10000 THEN 4.0
      WHEN j.client_total_spent > 5000  THEN 3.0
      WHEN j.client_total_spent > 1000  THEN 2.0
      WHEN j.client_total_spent > 0     THEN 1.0
      ELSE 0.5  -- unknown spend
    END) * 0.40

    +

    -- 2. Competition level (30%): lower bids = Blue Ocean opportunity
    (CASE
      WHEN j.bid_count < 5  THEN 3.0   -- Blue Ocean: very high
      WHEN j.bid_count < 10 THEN 2.0
      WHEN j.bid_count < 20 THEN 1.5
      WHEN j.bid_count < 50 THEN 1.0
      ELSE 0.5
    END) * 0.30

    +

    -- 3. Budget realism (20%): does the rate reflect professional work?
    (CASE
      WHEN j.budget_hourly BETWEEN 30 AND 150 THEN 2.0     -- Sweet spot
      WHEN j.budget_hourly > 150               THEN 1.5     -- High but rare
      WHEN j.budget_hourly BETWEEN 20 AND 30   THEN 1.0
      WHEN j.budget_hourly > 0                 THEN 0.5
      -- For fixed projects, estimate hourly equiv
      WHEN j.budget_fixed_min > 5000           THEN 2.0
      WHEN j.budget_fixed_min > 1000           THEN 1.5
      WHEN j.budget_fixed_min > 500            THEN 1.0
      ELSE 0.5
    END) * 0.20

    +

    -- 4. Freshness (10%): first-mover advantage is critical
    (CASE
      WHEN EXTRACT(EPOCH FROM (NOW() - j.posted_at))/3600 < 1  THEN 1.0   -- < 1 hour
      WHEN EXTRACT(EPOCH FROM (NOW() - j.posted_at))/3600 < 3  THEN 0.8   -- 1–3 hours
      WHEN EXTRACT(EPOCH FROM (NOW() - j.posted_at))/3600 < 6  THEN 0.6   -- 3–6 hours
      WHEN EXTRACT(EPOCH FROM (NOW() - j.posted_at))/3600 < 24 THEN 0.4   -- < 1 day
      ELSE 0.2
    END) * 0.10

  ) AS intelligence_score,

  -- Blue Ocean flag
  (j.bid_count < 5 AND COALESCE(j.budget_hourly, 0) > 30) AS is_blue_ocean,

  -- Days since posted
  EXTRACT(EPOCH FROM (NOW() - j.posted_at))/3600 AS hours_since_posted

FROM jobs j
WHERE
  j.is_seen = FALSE
  AND j.posted_at >= NOW() - INTERVAL '48 hours'
  AND (
    j.client_total_spent > 1000
    OR j.client_total_spent IS NULL  -- Include unknown clients for RU platforms
  )
  AND (
    -- Marketing/analytics keywords in title or category
    j.title ILIKE ANY(ARRAY['%analytics%', '%marketing%', '%data%', '%BI%', '%dashboard%',
                             '%аналитик%', '%маркетинг%', '%данных%'])
    OR j.platform_category ILIKE ANY(ARRAY['%analytics%', '%marketing%', '%data%',
                                            '%аналитика%', '%маркетинг%'])
    OR j.skills && ARRAY['data analytics', 'marketing analytics', 'BI', 'Python', 'SQL',
                         'Tableau', 'Power BI', 'Google Analytics', 'attribution', 'GTM']
  )
ORDER BY intelligence_score DESC, posted_at DESC;


-- ---- Blue Ocean daily count ----
CREATE OR REPLACE VIEW v_blue_ocean_today AS
SELECT
  platform,
  COUNT(*) AS blue_ocean_jobs,
  AVG(budget_hourly) AS avg_budget,
  MIN(bid_count) AS min_bids,
  MAX(bid_count) AS max_bids
FROM jobs
WHERE
  bid_count < 5
  AND budget_hourly > 30
  AND posted_at >= CURRENT_DATE
  AND is_seen = FALSE
GROUP BY platform
ORDER BY blue_ocean_jobs DESC;


-- ---- Proposal performance analytics ----
CREATE OR REPLACE VIEW v_proposal_performance AS
SELECT
  DATE_TRUNC('week', created_at)::DATE AS week,
  platform,
  COUNT(*) AS proposals_sent,
  COUNT(*) FILTER (WHERE status = 'replied') AS replies,
  COUNT(*) FILTER (WHERE outcome = 'won') AS won,
  ROUND(
    COUNT(*) FILTER (WHERE status = 'replied')::numeric /
    NULLIF(COUNT(*) FILTER (WHERE status != 'draft'), 0) * 100, 1
  ) AS reply_rate_pct,
  ROUND(
    COUNT(*) FILTER (WHERE outcome = 'won')::numeric /
    NULLIF(COUNT(*) FILTER (WHERE status != 'draft'), 0) * 100, 1
  ) AS win_rate_pct,
  AVG(bid_amount) AS avg_bid
FROM proposals
WHERE created_at >= NOW() - INTERVAL '12 weeks'
GROUP BY DATE_TRUNC('week', created_at), platform
ORDER BY week DESC, platform;


-- ---- Budget map: where is the money? ----
CREATE OR REPLACE VIEW v_budget_map AS
SELECT
  platform,
  platform_category,
  COUNT(*) AS job_count,
  ROUND(AVG(budget_hourly), 2) AS avg_hourly,
  ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY budget_hourly), 2) AS median_hourly,
  ROUND(AVG(client_total_spent), 2) AS avg_client_spend,
  COUNT(*) FILTER (WHERE bid_count < 5) AS blue_ocean_count,
  MAX(posted_at) AS latest_job
FROM jobs
WHERE
  posted_at >= NOW() - INTERVAL '30 days'
  AND budget_hourly > 0
GROUP BY platform, platform_category
HAVING COUNT(*) >= 3
ORDER BY avg_hourly DESC NULLS LAST;


-- ---- Platform coverage summary ----
CREATE OR REPLACE VIEW v_platform_coverage AS
SELECT
  platform,
  COUNT(*) AS total_jobs_30d,
  COUNT(*) FILTER (WHERE is_seen = FALSE) AS unseen_jobs,
  COUNT(*) FILTER (WHERE posted_at >= NOW() - INTERVAL '24 hours') AS jobs_today,
  AVG(bid_count) AS avg_competition,
  AVG(budget_hourly) AS avg_hourly_budget,
  MAX(posted_at) AS last_job_posted
FROM jobs
WHERE posted_at >= NOW() - INTERVAL '30 days'
GROUP BY platform
ORDER BY jobs_today DESC;


-- ---- Trending skill demands ----
CREATE OR REPLACE VIEW v_trending_skills AS
SELECT
  skill,
  COUNT(*) AS job_count,
  ROUND(AVG(budget_hourly), 2) AS avg_hourly,
  COUNT(*) FILTER (WHERE bid_count < 10) AS low_competition_count
FROM jobs,
  UNNEST(skills) AS skill
WHERE
  posted_at >= NOW() - INTERVAL '30 days'
  AND skill IS NOT NULL
  AND skill != ''
GROUP BY skill
HAVING COUNT(*) >= 3
ORDER BY job_count DESC
LIMIT 30;
