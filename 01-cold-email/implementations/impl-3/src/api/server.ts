// ============================================================
// Hono API Server — Cold Email Hybrid Enterprise
// ============================================================

import { Hono } from "hono";
import { cors } from "hono/cors";
import { logger } from "hono/logger";
import webhooks from "./webhooks.js";

const app = new Hono();

app.use("*", cors());
app.use("*", logger());

// Health check
app.get("/health", (c) => {
  return c.json({
    status: "ok",
    service: "cold-email-hybrid-enterprise",
    time: new Date().toISOString(),
  });
});

// Webhook routes
app.route("/webhooks", webhooks);

// Analytics endpoints
app.get("/analytics/performance", async (c) => {
  const supabaseUrl = process.env.SUPABASE_URL!;
  const supabaseKey = process.env.SUPABASE_SERVICE_KEY!;

  const response = await fetch(
    `${supabaseUrl}/rest/v1/v_campaign_performance?select=*`,
    {
      headers: {
        apikey: supabaseKey,
        Authorization: `Bearer ${supabaseKey}`,
      },
    }
  );

  const data = await response.json();
  return c.json(data);
});

app.get("/analytics/funnel", async (c) => {
  const supabaseUrl = process.env.SUPABASE_URL!;
  const supabaseKey = process.env.SUPABASE_SERVICE_KEY!;

  const response = await fetch(
    `${supabaseUrl}/rest/v1/v_lead_funnel?select=*`,
    {
      headers: {
        apikey: supabaseKey,
        Authorization: `Bearer ${supabaseKey}`,
      },
    }
  );

  const data = await response.json();
  return c.json(data);
});

app.get("/analytics/hot-leads", async (c) => {
  const supabaseUrl = process.env.SUPABASE_URL!;
  const supabaseKey = process.env.SUPABASE_SERVICE_KEY!;

  const response = await fetch(
    `${supabaseUrl}/rest/v1/v_hot_leads?select=*&limit=50`,
    {
      headers: {
        apikey: supabaseKey,
        Authorization: `Bearer ${supabaseKey}`,
      },
    }
  );

  const data = await response.json();
  return c.json(data);
});

const port = parseInt(process.env.PORT || "3000");
console.log(`[SERVER] Starting on port ${port}`);

export default {
  port,
  fetch: app.fetch,
};
