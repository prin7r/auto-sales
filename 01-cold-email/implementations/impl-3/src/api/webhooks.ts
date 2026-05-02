// ============================================================
// Webhook handlers for Coldy (RU) and Instantly (Global) events
// ============================================================

import { Hono } from "hono";
import { classifyReplyIntent } from "../shared/anthropic-client.js";
import { alertHotLead, alertOpsError } from "../shared/telegram-bot.js";

const webhooks = new Hono();

// ---- Coldy.ai webhook (RU pipeline events) ----
webhooks.post("/coldy", async (c) => {
  try {
    const payload = await c.req.json<{
      event: string;
      lead_email: string;
      campaign_id: string;
      data: Record<string, unknown>;
    }>();

    const { event, lead_email, campaign_id, data } = payload;

    // Log to unified events table
    await logEvent({
      lead_email,
      market: "ru",
      event_type: mapColdyEvent(event),
      pipeline: "coldy",
      campaign_id,
      metadata: data,
    });

    // Handle reply events
    if (event === "reply" && data.reply_text) {
      await handleReply({
        email: lead_email,
        market: "ru",
        pipeline: "coldy",
        reply_text: String(data.reply_text),
        campaign_id,
      });
    }

    return c.json({ ok: true });
  } catch (err) {
    const msg = err instanceof Error ? err.message : String(err);
    await alertOpsError({
      context: "Coldy webhook handler",
      message: msg,
    });
    return c.json({ error: msg }, 500);
  }
});

// ---- Instantly.ai webhook (Global pipeline events) ----
webhooks.post("/instantly", async (c) => {
  try {
    // Verify webhook secret
    const secret = c.req.header("x-instantly-signature");
    if (secret !== process.env.INSTANTLY_WEBHOOK_SECRET) {
      return c.json({ error: "Unauthorized" }, 401);
    }

    const payload = await c.req.json<{
      event_type: string;
      lead_email: string;
      campaign_id: string;
      data: Record<string, unknown>;
    }>();

    const { event_type, lead_email, campaign_id, data } = payload;

    await logEvent({
      lead_email,
      market: "global",
      event_type: mapInstantlyEvent(event_type),
      pipeline: "instantly",
      campaign_id,
      metadata: data,
    });

    if (event_type === "reply_received" && data.body) {
      await handleReply({
        email: lead_email,
        market: "global",
        pipeline: "instantly",
        reply_text: String(data.body),
        campaign_id,
      });
    }

    return c.json({ ok: true });
  } catch (err) {
    const msg = err instanceof Error ? err.message : String(err);
    await alertOpsError({
      context: "Instantly webhook handler",
      message: msg,
    });
    return c.json({ error: msg }, 500);
  }
});

// ---- Clay.com webhook (enrichment complete) ----
webhooks.post("/clay", async (c) => {
  try {
    const payload = await c.req.json<{
      email: string;
      first_name?: string;
      last_name?: string;
      company?: string;
      position?: string;
      icebreaker?: string;
      company_pain?: string;
      trigger_event?: string;
      relevant_stat?: string;
      email_valid?: boolean;
      zerobounce_score?: number;
    }>();

    if (!payload.email) {
      return c.json({ error: "Missing email" }, 400);
    }

    // Only process verified emails
    const isValid =
      payload.email_valid !== false &&
      (payload.zerobounce_score === undefined || payload.zerobounce_score >= 6);

    if (!isValid) {
      console.log(
        `[CLAY_WEBHOOK] Skipping invalid email: ${payload.email}`
      );
      return c.json({ ok: true, skipped: true });
    }

    // Trigger global email generation via n8n webhook
    const n8nUrl = `${process.env.N8N_HOST}/webhook/clay-enrichment-complete`;
    await fetch(n8nUrl, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-N8N-Secret": process.env.N8N_WEBHOOK_SECRET || "",
      },
      body: JSON.stringify(payload),
    });

    return c.json({ ok: true });
  } catch (err) {
    const msg = err instanceof Error ? err.message : String(err);
    return c.json({ error: msg }, 500);
  }
});

// ---- Internal helpers ----

async function handleReply(params: {
  email: string;
  market: "ru" | "global";
  pipeline: string;
  reply_text: string;
  campaign_id: string;
}): Promise<void> {
  const { email, market, reply_text } = params;

  // Classify intent with Claude
  const classification = await classifyReplyIntent(
    reply_text,
    `Market: ${market}, Email: ${email}`
  );

  // Alert for hot leads
  if (
    classification.intent === "interested" ||
    classification.intent === "scheduling"
  ) {
    await alertHotLead({
      email,
      market,
      company: "Unknown", // Would be fetched from DB in production
      reply_text,
      intent: classification.intent,
      ai_summary: classification.summary,
    });
  }

  console.log(
    `[WEBHOOKS] Reply from ${email} classified as: ${classification.intent} (confidence: ${classification.confidence})`
  );
}

async function logEvent(event: {
  lead_email: string;
  market: string;
  event_type: string;
  pipeline: string;
  campaign_id?: string;
  metadata?: Record<string, unknown>;
}): Promise<void> {
  // Insert into outreach_events table via Supabase
  const supabaseUrl = process.env.SUPABASE_URL!;
  const supabaseKey = process.env.SUPABASE_SERVICE_KEY!;

  await fetch(`${supabaseUrl}/rest/v1/outreach_events`, {
    method: "POST",
    headers: {
      apikey: supabaseKey,
      Authorization: `Bearer ${supabaseKey}`,
      "Content-Type": "application/json",
      Prefer: "return=minimal",
    },
    body: JSON.stringify({
      lead_email: event.lead_email,
      market: event.market,
      event_type: event.event_type,
      pipeline: event.pipeline,
      campaign_id: event.campaign_id,
      metadata: event.metadata || {},
    }),
  });
}

function mapColdyEvent(event: string): string {
  const mapping: Record<string, string> = {
    email_sent: "sent",
    email_opened: "opened",
    reply: "replied",
    bounce: "bounced",
    unsubscribe: "unsubscribed",
  };
  return mapping[event] || event;
}

function mapInstantlyEvent(event: string): string {
  const mapping: Record<string, string> = {
    email_sent: "sent",
    email_opened: "opened",
    reply_received: "replied",
    email_bounced: "bounced",
    unsubscribed: "unsubscribed",
    link_clicked: "clicked",
  };
  return mapping[event] || event;
}

export default webhooks;
