import { Queue, Worker, QueueEvents, Job } from 'bullmq';
import IORedis from 'ioredis';

const REDIS_URL = process.env.REDIS_URL ?? 'redis://localhost:6379';

// Singleton Redis connection for BullMQ
export const redisConnection = new IORedis(REDIS_URL, {
  maxRetriesPerRequest: null,
  enableReadyCheck: false,
});

// ── Job Type Definitions ──────────────────────────────────────────────────────

export interface EnrichJob {
  leadId: string;
  market: 'RU' | 'GLOBAL';
  forceRefresh?: boolean;
}

export interface WriteJob {
  leadId: string;
  market: 'RU' | 'GLOBAL';
}

export interface SendJob {
  leadId: string;
  step: 1 | 2 | 3 | 4;
}

export interface MonitorJob {
  checkAll: boolean;
  since?: string; // ISO timestamp
}

export type JobData = EnrichJob | WriteJob | SendJob | MonitorJob;

// ── Queue Names ───────────────────────────────────────────────────────────────

export const QUEUE_NAMES = {
  ENRICH: 'enrich',
  WRITE: 'write',
  SEND: 'send',
  MONITOR: 'monitor',
} as const;

// ── Queue Factory ─────────────────────────────────────────────────────────────

function makeQueue<T>(name: string) {
  return new Queue<T>(name, {
    connection: redisConnection,
    defaultJobOptions: {
      attempts: 3,
      backoff: {
        type: 'exponential',
        delay: 5000,
      },
      removeOnComplete: { count: 500 },
      removeOnFail: { count: 200 },
    },
  });
}

export const enrichQueue = makeQueue<EnrichJob>(QUEUE_NAMES.ENRICH);
export const writeQueue = makeQueue<WriteJob>(QUEUE_NAMES.WRITE);
export const sendQueue = makeQueue<SendJob>(QUEUE_NAMES.SEND);
export const monitorQueue = makeQueue<MonitorJob>(QUEUE_NAMES.MONITOR);

// ── Rate Limiter for Send Queue ───────────────────────────────────────────────

const SEND_DELAY_MIN = parseInt(process.env.SEND_DELAY_MIN_MS ?? '45000', 10);
const SEND_DELAY_MAX = parseInt(process.env.SEND_DELAY_MAX_MS ?? '180000', 10);

export function randomSendDelay(): number {
  return Math.floor(Math.random() * (SEND_DELAY_MAX - SEND_DELAY_MIN) + SEND_DELAY_MIN);
}

// ── Job Scheduling Helpers ────────────────────────────────────────────────────

export async function scheduleEnrich(leadId: string, market: 'RU' | 'GLOBAL') {
  await enrichQueue.add(
    `enrich:${leadId}`,
    { leadId, market },
    { jobId: `enrich:${leadId}` },
  );
}

export async function scheduleWrite(leadId: string, market: 'RU' | 'GLOBAL') {
  await writeQueue.add(
    `write:${leadId}`,
    { leadId, market },
    { jobId: `write:${leadId}` },
  );
}

export async function scheduleSend(leadId: string, step: 1 | 2 | 3 | 4, delayMs?: number) {
  await sendQueue.add(
    `send:${leadId}:step${step}`,
    { leadId, step },
    {
      jobId: `send:${leadId}:step${step}`,
      delay: delayMs ?? randomSendDelay(),
    },
  );
}

export async function scheduleMonitor() {
  await monitorQueue.add(
    'monitor:check',
    { checkAll: true, since: new Date().toISOString() },
    {
      repeat: {
        every: 15 * 60 * 1000, // every 15 minutes
      },
    },
  );
}

export { Queue, Worker, QueueEvents, Job };
