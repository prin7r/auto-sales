-- ============================================================
-- Analytics Views — Campaign Performance by Market
-- ============================================================

-- Overall campaign performance by market
CREATE OR REPLACE VIEW v_campaign_performance AS
SELECT
  market,
  COUNT(*) FILTER (WHERE event_type = 'sent')        AS total_sent,
  COUNT(*) FILTER (WHERE event_type = 'opened')      AS total_opened,
  COUNT(*) FILTER (WHERE event_type = 'replied')     AS total_replied,
  COUNT(*) FILTER (WHERE event_type = 'bounced')     AS total_bounced,
  COUNT(*) FILTER (WHERE event_type = 'unsubscribed') AS total_unsubscribed,
  ROUND(
    COUNT(*) FILTER (WHERE event_type = 'replied')::numeric /
    NULLIF(COUNT(*) FILTER (WHERE event_type = 'sent'), 0) * 100, 2
  ) AS reply_rate_pct,
  ROUND(
    COUNT(*) FILTER (WHERE event_type = 'bounced')::numeric /
    NULLIF(COUNT(*) FILTER (WHERE event_type = 'sent'), 0) * 100, 2
  ) AS bounce_rate_pct,
  MIN(occurred_at) AS first_send,
  MAX(occurred_at) AS last_event
FROM outreach_events
GROUP BY market;

-- Weekly trend view
CREATE OR REPLACE VIEW v_weekly_trend AS
SELECT
  DATE_TRUNC('week', occurred_at) AS week,
  market,
  event_type,
  COUNT(*) AS event_count
FROM outreach_events
WHERE occurred_at >= NOW() - INTERVAL '12 weeks'
GROUP BY week, market, event_type
ORDER BY week DESC, market, event_type;

-- Hot leads view (positive replies from leads table)
CREATE OR REPLACE VIEW v_hot_leads AS
SELECT
  l.id,
  l.email,
  l.first_name,
  l.last_name,
  l.company,
  l.position,
  l.market,
  l.reply_intent,
  r.raw_text AS reply_text,
  r.ai_summary,
  r.received_at AS replied_at,
  l.stage AS touches_before_reply
FROM leads l
JOIN replies r ON r.lead_id = l.id
WHERE r.intent IN ('interested', 'scheduling', 'question')
  AND r.resolved_at IS NULL
ORDER BY r.received_at DESC;

-- Lead funnel by market
CREATE OR REPLACE VIEW v_lead_funnel AS
SELECT
  market,
  COUNT(*) FILTER (WHERE status = 'new')         AS new_leads,
  COUNT(*) FILTER (WHERE status = 'ready')       AS ready_to_send,
  COUNT(*) FILTER (WHERE status IN ('sent', 'stage1', 'stage2', 'stage3', 'stage4')) AS in_sequence,
  COUNT(*) FILTER (WHERE status = 'replied')     AS replied,
  COUNT(*) FILTER (WHERE reply_intent = 'interested') AS interested,
  COUNT(*) FILTER (WHERE status = 'unsubscribed') AS unsubscribed,
  COUNT(*) FILTER (WHERE status = 'bounced')     AS bounced,
  COUNT(*) FILTER (WHERE status = 'finished')    AS finished
FROM leads
GROUP BY market;

-- Cost per reply estimate
CREATE OR REPLACE VIEW v_cost_estimate AS
WITH costs AS (
  SELECT
    'ru' AS market,
    -- RU pipeline total cost in USD equivalent
    134.0 AS monthly_cost_usd
  UNION ALL
  SELECT
    'global' AS market,
    -- Global pipeline cost: Apollo + Clay + Instantly + GlockApps portion
    381.0 AS monthly_cost_usd
),
performance AS (
  SELECT
    market,
    COUNT(*) FILTER (WHERE event_type = 'replied') AS replies_this_month
  FROM outreach_events
  WHERE occurred_at >= DATE_TRUNC('month', NOW())
  GROUP BY market
)
SELECT
  c.market,
  c.monthly_cost_usd,
  COALESCE(p.replies_this_month, 0) AS replies_this_month,
  CASE
    WHEN COALESCE(p.replies_this_month, 0) > 0
    THEN ROUND(c.monthly_cost_usd / p.replies_this_month, 2)
    ELSE NULL
  END AS cost_per_reply_usd
FROM costs c
LEFT JOIN performance p ON p.market = c.market;
