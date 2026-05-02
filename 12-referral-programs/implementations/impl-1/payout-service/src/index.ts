/**
 * Payout Service — HTTP API
 * Receives payout requests from Refferq webhook, routes to payment gateway
 *
 * Endpoints:
 *   POST /payout        — trigger a payout for an affiliate
 *   POST /webhook       — receive Refferq payout events
 *   GET  /health        — health check
 *   GET  /payout/:id    — get payout status
 */

import { createServer, IncomingMessage, ServerResponse } from "http";
import { createHmac, timingSafeEqual } from "crypto";
import { routePayout, validatePayoutRequest } from "./router.js";
import type { AffiliatePayoutProfile, PayoutRequest } from "./types.js";

const PORT = parseInt(process.env.PORT ?? "3001");
const WEBHOOK_SECRET = process.env.REFFERQ_WEBHOOK_SECRET ?? "";

function verifyHMAC(rawBody: string, signature: string): boolean {
  const computed = createHmac("sha256", WEBHOOK_SECRET)
    .update(rawBody, "utf-8")
    .digest("hex");
  try {
    return timingSafeEqual(
      Buffer.from(`sha256=${computed}`),
      Buffer.from(signature)
    );
  } catch {
    return false;
  }
}

async function readBody(req: IncomingMessage): Promise<string> {
  return new Promise((resolve, reject) => {
    let body = "";
    req.on("data", chunk => { body += chunk.toString(); });
    req.on("end", () => resolve(body));
    req.on("error", reject);
  });
}

function send(res: ServerResponse, status: number, data: unknown): void {
  const body = JSON.stringify(data);
  res.writeHead(status, {
    "Content-Type": "application/json",
    "Content-Length": Buffer.byteLength(body),
  });
  res.end(body);
}

async function handlePayout(req: IncomingMessage, res: ServerResponse): Promise<void> {
  const rawBody = await readBody(req);

  // Verify webhook signature
  const signature = req.headers["x-refferq-signature"] as string ?? "";
  if (WEBHOOK_SECRET && !verifyHMAC(rawBody, signature)) {
    send(res, 401, { error: "Invalid signature" });
    return;
  }

  let payload: { affiliate: AffiliatePayoutProfile; request: PayoutRequest };
  try {
    payload = JSON.parse(rawBody);
  } catch {
    send(res, 400, { error: "Invalid JSON body" });
    return;
  }

  const { affiliate, request } = payload;

  // Validate request
  const validation = validatePayoutRequest(affiliate, request);
  if (!validation.valid) {
    send(res, 422, { error: validation.error });
    return;
  }

  // Route payout
  const result = await routePayout(affiliate, request);

  if (result.success) {
    send(res, 200, result);
  } else {
    send(res, 400, result);
  }
}

async function handleWebhook(req: IncomingMessage, res: ServerResponse): Promise<void> {
  const rawBody = await readBody(req);

  // Verify Refferq webhook HMAC
  const signature = req.headers["x-refferq-signature"] as string ?? "";
  if (WEBHOOK_SECRET && !verifyHMAC(rawBody, signature)) {
    send(res, 401, { error: "Invalid signature" });
    return;
  }

  let event: { type: string; data: Record<string, unknown> };
  try {
    event = JSON.parse(rawBody);
  } catch {
    send(res, 400, { error: "Invalid JSON" });
    return;
  }

  // Handle event types
  switch (event.type) {
    case "payout.requested":
      // Payout requested via Refferq UI — route it
      console.log(`[payout-service] Payout requested: ${JSON.stringify(event.data)}`);
      send(res, 200, { received: true });
      break;

    case "affiliate.approved":
      // New affiliate approved — log it
      console.log(`[payout-service] Affiliate approved: ${event.data.affiliateId}`);
      send(res, 200, { received: true });
      break;

    default:
      console.log(`[payout-service] Unhandled event: ${event.type}`);
      send(res, 200, { received: true, unhandled: true });
  }
}

const server = createServer(async (req, res) => {
  const method = req.method ?? "GET";
  const path = new URL(req.url ?? "/", `http://localhost:${PORT}`).pathname;

  try {
    if (method === "GET" && path === "/health") {
      send(res, 200, { status: "ok", service: "payout-service", port: PORT });
      return;
    }

    if (method === "POST" && path === "/payout") {
      await handlePayout(req, res);
      return;
    }

    if (method === "POST" && path === "/webhook") {
      await handleWebhook(req, res);
      return;
    }

    // GET /payout/:id — stub for payout status lookup
    const payoutStatusMatch = method === "GET" && path.match(/^\/payout\/([^/]+)$/);
    if (payoutStatusMatch) {
      const payoutId = payoutStatusMatch[1];
      // TODO: look up from database; for now return the ID received
      send(res, 200, { id: payoutId, status: "unknown", note: "Implement DB lookup" });
      return;
    }

    send(res, 404, { error: "Not found" });
  } catch (error) {
    console.error(`[payout-service] Unhandled error:`, error);
    send(res, 500, { error: "Internal server error" });
  }
});

server.listen(PORT, () => {
  console.log(`[payout-service] Running on port ${PORT}`);
  console.log(`[payout-service] Health: http://localhost:${PORT}/health`);
  console.log(`[payout-service] Gateways: YooKassa (RUB), Stripe (USD/EUR), Wise (other)`);
});
