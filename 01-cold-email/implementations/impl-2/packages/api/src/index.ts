import { Hono } from 'hono';
import { serve } from '@hono/node-server';
import { logger } from 'hono/logger';
import { cors } from 'hono/cors';
import { bearerAuth } from 'hono/bearer-auth';
import { prisma } from '@engine/db';
import { scheduleEnrich } from '@engine/queue';
import { getCampaignMetrics, getDeliverabilityMetrics, getSequenceStepAnalysis } from '@engine/analytics';
import { runSendBatch } from '@engine/sequence-engine';
import { startSequenceScheduler } from '@engine/sequence-engine';

const app = new Hono();
const API_SECRET = process.env.API_SECRET ?? 'changeme';

// ── Middleware ────────────────────────────────────────────────────────────────

app.use('*', logger());
app.use('*', cors());

// ── Health check ──────────────────────────────────────────────────────────────

app.get('/health', (c) => c.json({ status: 'ok', ts: new Date().toISOString() }));

// ── Protected routes ──────────────────────────────────────────────────────────

const api = new Hono();
api.use('*', bearerAuth({ token: API_SECRET }));

// POST /api/leads — single lead import
api.post('/leads', async (c) => {
  const body = await c.req.json<{
    email: string;
    firstName?: string;
    lastName?: string;
    company: string;
    position?: string;
    linkedinUrl?: string;
    website?: string;
    industry?: string;
    market?: 'RU' | 'GLOBAL';
    inn?: string;
    okved?: string;
  }>();

  if (!body.email || !body.company) {
    return c.json({ error: 'email and company are required' }, 400);
  }

  const { importFromCsv, validateEmail, normalizeEmail } = await import('@engine/lead-ingestion');

  const email = normalizeEmail(body.email);
  if (!validateEmail(email)) {
    return c.json({ error: 'Invalid or non-business email' }, 422);
  }

  const existing = await prisma.lead.findUnique({ where: { email } });
  if (existing) return c.json({ error: 'Duplicate', lead: existing }, 409);

  const market = body.market ?? 'GLOBAL';
  const lead = await prisma.lead.create({
    data: {
      email,
      firstName: body.firstName ?? null,
      lastName: body.lastName ?? null,
      company: body.company,
      position: body.position ?? null,
      linkedinUrl: body.linkedinUrl ?? null,
      website: body.website ?? null,
      industry: body.industry ?? null,
      market,
      inn: body.inn ?? null,
      okved: body.okved ?? null,
    },
  });

  await scheduleEnrich(lead.id, market);
  return c.json({ success: true, lead }, 201);
});

// GET /api/leads — list leads with filters
api.get('/leads', async (c) => {
  const market = c.req.query('market') as 'RU' | 'GLOBAL' | undefined;
  const status = c.req.query('status');
  const page = parseInt(c.req.query('page') ?? '1', 10);
  const limit = Math.min(parseInt(c.req.query('limit') ?? '50', 10), 200);

  const where: Record<string, unknown> = {};
  if (market) where.market = market;
  if (status) where.status = status;

  const [leads, total] = await Promise.all([
    prisma.lead.findMany({
      where,
      take: limit,
      skip: (page - 1) * limit,
      orderBy: { createdAt: 'desc' },
      select: {
        id: true, email: true, firstName: true, lastName: true,
        company: true, position: true, market: true, status: true,
        stage: true, replyIntent: true, nextSendAt: true, createdAt: true,
      },
    }),
    prisma.lead.count({ where }),
  ]);

  return c.json({ leads, total, page, pages: Math.ceil(total / limit) });
});

// GET /api/analytics/campaigns — campaign performance
api.get('/analytics/campaigns', async (c) => {
  const market = c.req.query('market') as 'RU' | 'GLOBAL' | undefined;
  const metrics = await getCampaignMetrics(market);
  return c.json(metrics);
});

// GET /api/analytics/deliverability
api.get('/analytics/deliverability', async (c) => {
  const metrics = await getDeliverabilityMetrics();
  return c.json(metrics);
});

// GET /api/analytics/sequence-steps
api.get('/analytics/sequence-steps', async (c) => {
  const market = c.req.query('market') as 'RU' | 'GLOBAL' | undefined;
  const analysis = await getSequenceStepAnalysis(market);
  return c.json(analysis);
});

// POST /api/sequence/run — manual trigger of send batch
api.post('/sequence/run', async (c) => {
  const { queued, skipped } = await runSendBatch();
  return c.json({ queued, skipped });
});

// GET /api/suppression — suppression list
api.get('/suppression', async (c) => {
  const list = await prisma.suppressionList.findMany({
    orderBy: { addedAt: 'desc' },
    take: 100,
  });
  return c.json(list);
});

// POST /api/suppression — manually add to suppression
api.post('/suppression', async (c) => {
  const { email, reason } = await c.req.json<{ email: string; reason: string }>();
  if (!email) return c.json({ error: 'email required' }, 400);

  const entry = await prisma.suppressionList.upsert({
    where: { email: email.toLowerCase() },
    create: { email: email.toLowerCase(), reason: reason ?? 'manual' },
    update: {},
  });

  return c.json(entry, 201);
});

// GET /api/audit — 152-ФЗ audit log
api.get('/audit', async (c) => {
  const logs = await prisma.auditLog.findMany({
    orderBy: { createdAt: 'desc' },
    take: 200,
  });
  return c.json(logs);
});

app.route('/api', api);

// ── Webhook: Gmail push notifications ─────────────────────────────────────────

app.post('/webhooks/gmail', async (c) => {
  // Google Pub/Sub sends base64-encoded message data
  const body = await c.req.json<{ message: { data: string } }>();
  if (!body.message?.data) return c.json({ ok: true });

  const decoded = Buffer.from(body.message.data, 'base64').toString('utf-8');
  const notification = JSON.parse(decoded) as { emailAddress: string; historyId: number };

  // The actual reply processing happens via Gmail API history pull
  // Here we just log and the reply-monitor picks it up on next poll
  console.log('[WEBHOOK] Gmail push for:', notification.emailAddress, 'historyId:', notification.historyId);

  return c.json({ ok: true });
});

// ── Start ─────────────────────────────────────────────────────────────────────

const PORT = parseInt(process.env.API_PORT ?? '3001', 10);

startSequenceScheduler();

serve({ fetch: app.fetch, port: PORT }, () => {
  console.log(`[API] Cold Email Engine API running on http://0.0.0.0:${PORT}`);
});

export default app;
