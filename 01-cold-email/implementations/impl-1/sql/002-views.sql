-- =============================================================================
-- Cold Email Pipeline — Analytics Views
-- Run after 001-schema.sql
-- =============================================================================

-- =============================================================================
-- Campaign Performance — overview by market
-- =============================================================================
CREATE OR REPLACE VIEW v_campaign_performance AS
SELECT
  market,
  COUNT(*)                                                              AS total_leads,
  COUNT(*) FILTER (WHERE status = 'new')                               AS pending_enrichment,
  COUNT(*) FILTER (WHERE status = 'ready')                             AS ready_to_send,
  COUNT(*) FILTER (WHERE status IN ('sending', 'replied', 'finished')) AS total_contacted,
  COUNT(*) FILTER (WHERE status = 'replied')                           AS total_replies,
  COUNT(*) FILTER (WHERE reply_intent = 'interested')                  AS hot_leads,
  COUNT(*) FILTER (WHERE reply_intent = 'not_interested')              AS cold_replies,
  COUNT(*) FILTER (WHERE reply_intent = 'question')                    AS question_replies,
  COUNT(*) FILTER (WHERE status = 'unsubscribed')                      AS unsubscribed,
  COUNT(*) FILTER (WHERE status = 'bounced')                           AS bounced,
  COUNT(*) FILTER (WHERE status = 'invalid')                           AS invalid_emails,
  ROUND(
    COUNT(*) FILTER (WHERE status = 'replied')::numeric /
    NULLIF(COUNT(*) FILTER (WHERE status IN ('sending', 'replied', 'finished')), 0) * 100,
    1
  )                                                                     AS reply_rate_pct,
  ROUND(
    COUNT(*) FILTER (WHERE reply_intent = 'interested')::numeric /
    NULLIF(COUNT(*) FILTER (WHERE status IN ('sending', 'replied', 'finished')), 0) * 100,
    1
  )                                                                     AS positive_reply_rate_pct,
  ROUND(AVG(stage) FILTER (WHERE status = 'replied'), 1)               AS avg_stage_at_reply
FROM leads
GROUP BY market;

-- =============================================================================
-- Daily Send Volume — for monitoring deliverability health
-- =============================================================================
CREATE OR REPLACE VIEW v_daily_sends AS
SELECT
  DATE(sent_at)                          AS send_date,
  mailbox,
  COUNT(*)                               AS emails_sent,
  COUNT(*) FILTER (WHERE status = 'bounced') AS bounces,
  ROUND(
    COUNT(*) FILTER (WHERE status = 'bounced')::numeric / NULLIF(COUNT(*), 0) * 100,
    2
  )                                      AS bounce_rate_pct
FROM sends
GROUP BY DATE(sent_at), mailbox
ORDER BY send_date DESC, mailbox;

-- =============================================================================
-- Touch Analysis — which stage gets most replies
-- =============================================================================
CREATE OR REPLACE VIEW v_touch_analysis AS
SELECT
  l.market,
  l.stage                                AS reply_at_stage,
  COUNT(*)                               AS replies_at_this_stage,
  ROUND(
    COUNT(*)::numeric /
    NULLIF(SUM(COUNT(*)) OVER (PARTITION BY l.market), 0) * 100,
    1
  )                                      AS pct_of_replies
FROM leads l
WHERE l.status = 'replied'
GROUP BY l.market, l.stage
ORDER BY l.market, l.stage;

-- =============================================================================
-- Hot Leads — interested replies needing follow-up
-- =============================================================================
CREATE OR REPLACE VIEW v_hot_leads AS
SELECT
  l.id,
  l.first_name,
  l.last_name,
  l.email,
  l.company,
  l.position,
  l.market,
  l.reply_intent,
  l.reply_at,
  l.reply_excerpt,
  l.linkedin_url,
  l.website,
  l.enrichment -> 'perplexity' -> 'facts'  AS research_facts
FROM leads l
WHERE l.reply_intent IN ('interested', 'question')
ORDER BY l.reply_at DESC NULLS LAST;

-- =============================================================================
-- Pipeline Health — system status snapshot
-- =============================================================================
CREATE OR REPLACE VIEW v_pipeline_health AS
SELECT
  (SELECT COUNT(*) FROM leads WHERE status = 'new')            AS new_leads_awaiting_enrichment,
  (SELECT COUNT(*) FROM leads WHERE status = 'enriching')      AS currently_enriching,
  (SELECT COUNT(*) FROM leads WHERE status = 'ready')          AS ready_to_send,
  (SELECT COUNT(*) FROM leads WHERE status = 'error')          AS enrichment_errors,
  (SELECT COUNT(*) FROM leads WHERE status = 'needs_review')   AS needs_manual_review,
  (
    SELECT COUNT(*) FROM sends
    WHERE DATE(sent_at) = CURRENT_DATE
  )                                                             AS emails_sent_today,
  (
    SELECT COUNT(*) FROM leads
    WHERE status = 'replied' AND DATE(reply_at) = CURRENT_DATE
  )                                                             AS replies_today,
  (
    SELECT COUNT(*) FROM leads
    WHERE reply_intent = 'interested' AND DATE(reply_at) >= CURRENT_DATE - INTERVAL '7 days'
  )                                                             AS hot_leads_last_7_days;
