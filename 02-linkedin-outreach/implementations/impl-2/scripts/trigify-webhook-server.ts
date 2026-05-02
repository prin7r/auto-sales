#!/usr/bin/env ts-node
/**
 * Trigify Webhook Server
 *
 * Lightweight Express server that receives Trigify signal webhooks
 * and routes them to the appropriate Expandi campaign.
 *
 * Alternative to Zapier — use if you want to avoid Zapier costs
 * or need custom routing logic beyond what Zapier supports.
 *
 * Usage:
 *   ts-node scripts/trigify-webhook-server.ts
 *   # Expose via ngrok for testing:
 *   npx ngrok http 3100
 */

import { createServer } from 'node:http';
import crypto from 'node:crypto';

const PORT = 3100;

// ── Signature verification ────────────────────────────────────────────────────

function verifyTrigifySignature(payload: string, signature: string, secret: string): boolean {
  const expected = crypto.createHmac('sha256', secret).update(payload).digest('hex');
  return crypto.timingSafeEqual(
    Buffer.from(signature),
    Buffer.from(`sha256=${expected}`),
  );
}

// ── Expandi API helpers ───────────────────────────────────────────────────────

async function addToExpandiCampaign(
  campaignId: string,
  prospect: {
    linkedin_url: string;
    first_name?: string;
    last_name?: string;
    company?: string;
    title?: string;
    signal_type?: string;
    signal_date?: string;
  },
): Promise<{ success: boolean; error?: string }> {
  const apiKey = process.env.EXPANDI_API_KEY;
  if (!apiKey) return { success: false, error: 'EXPANDI_API_KEY not set' };

  try {
    const res = await fetch(
      `https://api.expandi.io/api/v1/campaigns/${campaignId}/prospects`,
      {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${apiKey}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          linkedin_url: prospect.linkedin_url,
          first_name: prospect.first_name,
          last_name: prospect.last_name,
          company_name: prospect.company,
          title: prospect.title,
          custom_fields: {
            signal_type: prospect.signal_type,
            signal_date: prospect.signal_date,
          },
        }),
      },
    );

    if (!res.ok) {
      const text = await res.text();
      return { success: false, error: `Expandi API ${res.status}: ${text}` };
    }

    return { success: true };
  } catch (err) {
    return { success: false, error: String(err) };
  }
}

// ── Signal router ─────────────────────────────────────────────────────────────

const CAMPAIGN_MAP: Record<string, string> = {
  job_change: process.env.EXPANDI_CAMPAIGN_B_ID ?? '',
  post_engagement: process.env.EXPANDI_CAMPAIGN_C_ID ?? '',
  hiring_intent: process.env.EXPANDI_CAMPAIGN_A_ID ?? '',
};

interface TrigifyPayload {
  signal_type: 'job_change' | 'post_engagement' | 'hiring_intent';
  linkedin_url: string;
  first_name?: string;
  last_name?: string;
  company_name?: string;
  title?: string;
  signal_date?: string;
  company_size?: number;
}

async function routeSignal(payload: TrigifyPayload): Promise<void> {
  // Filter: minimum company size
  if (payload.company_size && payload.company_size < 50) {
    console.log(`[WEBHOOK] Skipping ${payload.linkedin_url} — company too small (${payload.company_size})`);
    return;
  }

  const campaignId = CAMPAIGN_MAP[payload.signal_type];
  if (!campaignId) {
    console.warn(`[WEBHOOK] No campaign mapped for signal_type: ${payload.signal_type}`);
    return;
  }

  const result = await addToExpandiCampaign(campaignId, {
    linkedin_url: payload.linkedin_url,
    first_name: payload.first_name,
    last_name: payload.last_name,
    company: payload.company_name,
    title: payload.title,
    signal_type: payload.signal_type,
    signal_date: payload.signal_date ?? new Date().toISOString(),
  });

  if (result.success) {
    console.log(`[WEBHOOK] Added ${payload.linkedin_url} to campaign ${campaignId} (${payload.signal_type})`);

    // Telegram notification
    const token = process.env.TELEGRAM_BOT_TOKEN;
    const chatId = process.env.TELEGRAM_CHAT_ID;
    if (token && chatId) {
      await fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          chat_id: chatId,
          text: `Signal: ${payload.signal_type} — ${payload.first_name ?? ''} ${payload.last_name ?? ''} at ${payload.company_name ?? 'unknown'} → added to Expandi`,
        }),
      });
    }
  } else {
    console.error(`[WEBHOOK] Failed to add ${payload.linkedin_url}: ${result.error}`);
  }
}

// ── HTTP Server ───────────────────────────────────────────────────────────────

const server = createServer(async (req, res) => {
  if (req.method !== 'POST' || req.url !== '/webhook/trigify') {
    res.writeHead(404);
    res.end('Not found');
    return;
  }

  const chunks: Buffer[] = [];
  req.on('data', (chunk: Buffer) => chunks.push(chunk));
  req.on('end', async () => {
    const rawBody = Buffer.concat(chunks).toString('utf-8');

    // Verify signature
    const signature = req.headers['x-trigify-signature'] as string;
    const webhookSecret = process.env.TRIGIFY_WEBHOOK_SECRET;

    if (webhookSecret && signature) {
      const valid = verifyTrigifySignature(rawBody, signature, webhookSecret);
      if (!valid) {
        res.writeHead(401);
        res.end('Invalid signature');
        return;
      }
    }

    try {
      const payload = JSON.parse(rawBody) as TrigifyPayload;
      await routeSignal(payload);

      res.writeHead(200, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ ok: true }));
    } catch (err) {
      console.error('[WEBHOOK] Error processing:', err);
      res.writeHead(500);
      res.end('Internal error');
    }
  });
});

server.listen(PORT, () => {
  console.log(`[WEBHOOK] Trigify webhook server listening on http://0.0.0.0:${PORT}`);
  console.log(`[WEBHOOK] Endpoint: POST /webhook/trigify`);
  console.log('');
  console.log('For local testing with ngrok:');
  console.log('  npx ngrok http 3100');
  console.log('  Then paste the ngrok URL into Trigify signal webhook settings');
});
