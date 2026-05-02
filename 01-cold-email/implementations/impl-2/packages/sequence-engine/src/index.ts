import cron from 'node-cron';
import { prisma } from '@engine/db';
import { scheduleSend } from '@engine/queue';

// ── Sequence state machine ────────────────────────────────────────────────────
// States: NEW → ENRICHING → READY → SENDING → SENT_1 → SENT_2 → SENT_3 → SENT_4 → REPLIED/FINISHED/BOUNCED/UNSUBSCRIBED

const ACTIVE_STATUSES = ['READY', 'SENT_1', 'SENT_2', 'SENT_3'] as const;

// ── Daily sequence scheduler ──────────────────────────────────────────────────
// Runs Mon–Fri at 08:30 AM to pick leads due for sending

export function startSequenceScheduler(): void {
  // Schedule: Mon-Fri 8:30 AM (server time — deploy to UTC+3 for RU market)
  cron.schedule('30 8 * * 1-5', async () => {
    console.log('[SEQUENCE] Running daily send batch');
    await runSendBatch();
  });

  // Reply monitor: every 15 minutes
  cron.schedule('*/15 * * * *', async () => {
    const { runReplyMonitor } = await import('@engine/reply-monitor' as string);
    await runReplyMonitor();
  });

  // Analytics snapshot: daily at midnight
  cron.schedule('0 0 * * *', async () => {
    await takeAnalyticsSnapshot();
  });

  console.log('[SEQUENCE] Scheduler started');
}

export async function runSendBatch(limit = 30): Promise<{ queued: number; skipped: number }> {
  const now = new Date();
  let queued = 0;
  let skipped = 0;

  // Find leads due for sending
  const leads = await prisma.lead.findMany({
    where: {
      status: { in: ACTIVE_STATUSES },
      nextSendAt: { lte: now },
    },
    take: limit,
    orderBy: { nextSendAt: 'asc' },
  });

  for (const lead of leads) {
    const nextStep = (lead.stage + 1) as 1 | 2 | 3 | 4;
    if (nextStep > 4) {
      await prisma.lead.update({
        where: { id: lead.id },
        data: { status: 'FINISHED' },
      });
      continue;
    }

    // Check suppression
    const suppressed = await prisma.suppressionList.findUnique({ where: { email: lead.email } });
    if (suppressed) {
      await prisma.lead.update({ where: { id: lead.id }, data: { status: 'UNSUBSCRIBED' } });
      skipped++;
      continue;
    }

    await scheduleSend(lead.id, nextStep);
    queued++;
  }

  console.log(`[SEQUENCE] Batch: queued=${queued}, skipped=${skipped}`);
  return { queued, skipped };
}

export async function takeAnalyticsSnapshot(): Promise<void> {
  const today = new Date().toISOString().slice(0, 10);

  for (const market of ['RU', 'GLOBAL'] as const) {
    const [sent, replied, bounced] = await Promise.all([
      prisma.outreachEvent.count({ where: { market, eventType: 'SENT', occurredAt: { gte: new Date(today) } } }),
      prisma.outreachEvent.count({ where: { market, eventType: 'REPLIED', occurredAt: { gte: new Date(today) } } }),
      prisma.outreachEvent.count({ where: { market, eventType: 'BOUNCED', occurredAt: { gte: new Date(today) } } }),
    ]);

    const hotLeads = await prisma.lead.count({
      where: { market, replyIntent: 'INTERESTED', repliedAt: { gte: new Date(today) } },
    });

    await prisma.analyticsSnapshot.upsert({
      where: { market_date: { market, date: today } },
      create: {
        market,
        date: today,
        totalSent: sent,
        totalReplied: replied,
        totalBounced: bounced,
        replyRate: sent > 0 ? replied / sent : 0,
        hotLeads,
      },
      update: {
        totalSent: sent,
        totalReplied: replied,
        totalBounced: bounced,
        replyRate: sent > 0 ? replied / sent : 0,
        hotLeads,
      },
    });
  }
}
