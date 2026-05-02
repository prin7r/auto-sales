import { prisma, Market } from '@engine/db';

// ── Analytics queries ─────────────────────────────────────────────────────────

export interface CampaignMetrics {
  market: Market;
  totalContacted: number;
  totalReplied: number;
  totalBounced: number;
  totalUnsubscribed: number;
  replyRatePct: number;
  hotLeads: number;
  avgTouchesToReply: number;
}

export async function getCampaignMetrics(
  market?: Market,
  dateFrom?: Date,
  dateTo?: Date,
): Promise<CampaignMetrics[]> {
  const markets: Market[] = market ? [market] : ['RU', 'GLOBAL'];

  return Promise.all(
    markets.map(async (m) => {
      const where: Record<string, unknown> = { market: m };
      if (dateFrom || dateTo) {
        where.createdAt = {
          ...(dateFrom && { gte: dateFrom }),
          ...(dateTo && { lte: dateTo }),
        };
      }

      const [contacted, replied, bounced, unsubscribed, hotLeads] = await Promise.all([
        prisma.lead.count({ where: { ...where, status: { not: 'NEW' } } }),
        prisma.lead.count({ where: { ...where, status: 'REPLIED' } }),
        prisma.lead.count({ where: { ...where, status: 'BOUNCED' } }),
        prisma.lead.count({ where: { ...where, status: 'UNSUBSCRIBED' } }),
        prisma.lead.count({ where: { ...where, replyIntent: 'INTERESTED' } }),
      ]);

      const replyRatePct = contacted > 0 ? Math.round((replied / contacted) * 1000) / 10 : 0;

      // Average touches to reply
      const repliedLeads = await prisma.lead.findMany({
        where: { ...where, status: 'REPLIED' },
        select: { stage: true },
      });
      const avgTouches = repliedLeads.length > 0
        ? repliedLeads.reduce((s, l) => s + l.stage, 0) / repliedLeads.length
        : 0;

      return {
        market: m,
        totalContacted: contacted,
        totalReplied: replied,
        totalBounced: bounced,
        totalUnsubscribed: unsubscribed,
        replyRatePct,
        hotLeads,
        avgTouchesToReply: Math.round(avgTouches * 10) / 10,
      };
    }),
  );
}

export interface DeliverabilityMetrics {
  mailbox: string;
  sentToday: number;
  remainingToday: number;
  bounceRate: number;
}

export async function getDeliverabilityMetrics(): Promise<DeliverabilityMetrics[]> {
  const today = new Date().toISOString().slice(0, 10);
  const maxPerMailbox = parseInt(process.env.MAX_SENDS_PER_MAILBOX_PER_DAY ?? '30', 10);

  const counts = await prisma.mailboxDailyCount.findMany({
    where: { date: today },
  });

  return counts.map((c) => ({
    mailbox: c.mailbox,
    sentToday: c.count,
    remainingToday: Math.max(0, maxPerMailbox - c.count),
    bounceRate: 0, // Would compute from send/bounce events
  }));
}

export interface SequenceStepAnalysis {
  step: number;
  totalSent: number;
  totalReplied: number;
  replyRatePct: number;
}

export async function getSequenceStepAnalysis(market?: Market): Promise<SequenceStepAnalysis[]> {
  const steps = [1, 2, 3, 4];

  return Promise.all(
    steps.map(async (step) => {
      const where = market ? { market, step } : { step };

      const totalSent = await prisma.send.count({ where });
      const leadsWhoRepliedAtStep = await prisma.lead.count({
        where: {
          ...(market && { market }),
          status: 'REPLIED',
          stage: step,
        },
      });

      return {
        step,
        totalSent,
        totalReplied: leadsWhoRepliedAtStep,
        replyRatePct: totalSent > 0 ? Math.round((leadsWhoRepliedAtStep / totalSent) * 1000) / 10 : 0,
      };
    }),
  );
}

// ── SQL Views (run once via migration) ───────────────────────────────────────

export const ANALYTICS_SQL_VIEWS = `
-- Campaign performance view
CREATE OR REPLACE VIEW campaign_performance AS
SELECT
  market,
  COUNT(*) FILTER (WHERE status != 'NEW') AS total_contacted,
  COUNT(*) FILTER (WHERE status = 'REPLIED') AS total_replies,
  ROUND(
    COUNT(*) FILTER (WHERE status = 'REPLIED')::numeric /
    NULLIF(COUNT(*) FILTER (WHERE status != 'NEW'), 0) * 100, 1
  ) AS reply_rate_pct,
  COUNT(*) FILTER (WHERE reply_intent = 'INTERESTED') AS hot_leads,
  AVG(stage) AS avg_touches_to_reply
FROM "Lead"
GROUP BY market;

-- 7-day rolling metrics
CREATE OR REPLACE VIEW rolling_7d AS
SELECT
  market,
  event_type,
  COUNT(*) AS count,
  DATE_TRUNC('day', occurred_at) AS day
FROM "OutreachEvent"
WHERE occurred_at >= NOW() - INTERVAL '7 days'
GROUP BY market, event_type, DATE_TRUNC('day', occurred_at)
ORDER BY day DESC;
`;
