/**
 * BullMQ Worker — processes enrich, write, send, monitor jobs
 * Run: node packages/queue/dist/worker.js
 */
import { Worker } from 'bullmq';
import { redisConnection, QUEUE_NAMES, EnrichJob, WriteJob, SendJob } from './index.js';

console.log('[WORKER] Cold Email Engine worker starting...');

// ── Enrich worker (concurrency=3, one API at a time per lead) ─────────────────

const enrichWorker = new Worker<EnrichJob>(
  QUEUE_NAMES.ENRICH,
  async (job) => {
    const { enrichLead } = await import('@engine/enrichment');
    console.log(`[WORKER] Enriching lead ${job.data.leadId}`);
    await enrichLead(job.data.leadId, job.data.market);
  },
  {
    connection: redisConnection,
    concurrency: 3,
  },
);

// ── Write worker (concurrency=2, AI rate limits) ──────────────────────────────

const writeWorker = new Worker<WriteJob>(
  QUEUE_NAMES.WRITE,
  async (job) => {
    const { writeEmails } = await import('@engine/ai-writer');
    console.log(`[WORKER] Writing emails for lead ${job.data.leadId}`);
    await writeEmails(job.data.leadId, job.data.market);
  },
  {
    connection: redisConnection,
    concurrency: 2,
  },
);

// ── Send worker (concurrency=1 for sequential rate control) ──────────────────

const sendWorker = new Worker<SendJob>(
  QUEUE_NAMES.SEND,
  async (job) => {
    const { sendEmail } = await import('@engine/email-sender');
    console.log(`[WORKER] Sending step ${job.data.step} for lead ${job.data.leadId}`);
    const result = await sendEmail(job.data.leadId, job.data.step);

    if (!result.success) {
      throw new Error(result.error ?? 'Send failed');
    }

    return result;
  },
  {
    connection: redisConnection,
    concurrency: 1,
    limiter: {
      max: 1,
      duration: 45000, // Max 1 send per 45 seconds (additional jitter in scheduleSend delay)
    },
  },
);

// ── Monitor worker ────────────────────────────────────────────────────────────

const monitorWorker = new Worker(
  QUEUE_NAMES.MONITOR,
  async (_job) => {
    const { runReplyMonitor } = await import('@engine/reply-monitor');
    await runReplyMonitor();
  },
  {
    connection: redisConnection,
    concurrency: 1,
  },
);

// ── Error handling ────────────────────────────────────────────────────────────

for (const worker of [enrichWorker, writeWorker, sendWorker, monitorWorker]) {
  worker.on('completed', (job) => {
    console.log(`[WORKER] Job ${job.id} completed (${job.queueName})`);
  });

  worker.on('failed', (job, err) => {
    console.error(`[WORKER] Job ${job?.id} failed (${job?.queueName}):`, err.message);
    // Telegram alert for repeated failures
    if ((job?.attemptsMade ?? 0) >= 2) {
      const token = process.env.TELEGRAM_BOT_TOKEN;
      const chatId = process.env.TELEGRAM_OPS_CHAT_ID ?? process.env.TELEGRAM_CHAT_ID;
      if (token && chatId) {
        fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            chat_id: chatId,
            text: `[WORKER ERROR] Job ${job?.id} in queue ${job?.queueName} failed after ${job?.attemptsMade} attempts: ${err.message}`,
          }),
        }).catch(() => {});
      }
    }
  });
}

console.log('[WORKER] All workers started. Queues:', Object.values(QUEUE_NAMES).join(', '));

// Graceful shutdown
process.on('SIGTERM', async () => {
  console.log('[WORKER] Shutting down gracefully...');
  await Promise.all([
    enrichWorker.close(),
    writeWorker.close(),
    sendWorker.close(),
    monitorWorker.close(),
    redisConnection.quit(),
  ]);
  process.exit(0);
});
