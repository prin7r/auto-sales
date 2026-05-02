#!/usr/bin/env deno run -A
/**
 * test-payout.ts — Test each payment gateway with minimal amounts
 *
 * Usage:
 *   deno run -A scripts/test-payout.ts               # Test all gateways
 *   deno run -A scripts/test-payout.ts --stripe       # Test Stripe only
 *   deno run -A scripts/test-payout.ts --yookassa     # Test YooKassa only
 *   deno run -A scripts/test-payout.ts --wise         # Test Wise only
 *   deno run -A scripts/test-payout.ts --health       # Payout service health check
 */

const PAYOUT_SERVICE_URL = Deno.env.get("PAYOUT_SERVICE_URL") ?? "http://localhost:3001";
const STRIPE_SECRET_KEY = Deno.env.get("STRIPE_SECRET_KEY") ?? "";
const YOOKASSA_SHOP_ID = Deno.env.get("YOOKASSA_SHOP_ID") ?? "";
const YOOKASSA_SECRET_KEY = Deno.env.get("YOOKASSA_SECRET_KEY") ?? "";
const WISE_API_TOKEN = Deno.env.get("WISE_API_TOKEN") ?? "";

const TEST_STRIPE = Deno.args.includes("--stripe") || Deno.args.length === 0;
const TEST_YOOKASSA = Deno.args.includes("--yookassa") || Deno.args.length === 0;
const TEST_WISE = Deno.args.includes("--wise") || Deno.args.length === 0;
const HEALTH_ONLY = Deno.args.includes("--health");

function randomId(): string {
  return `test-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
}

async function checkHealth(): Promise<void> {
  console.log(`[test-payout] Checking payout service health: ${PAYOUT_SERVICE_URL}/health`);
  try {
    const response = await fetch(`${PAYOUT_SERVICE_URL}/health`);
    const data = await response.json();
    console.log(`[test-payout] ✅ Payout service: ${JSON.stringify(data)}`);
  } catch (error) {
    console.error(`[test-payout] ❌ Payout service unreachable: ${error}`);
    console.error("[test-payout] Start it with: docker compose up -d payout-service");
  }
}

async function testGateway(
  gateway: string,
  affiliate: Record<string, unknown>,
  payoutRequest: Record<string, unknown>
): Promise<void> {
  console.log(`\n[test-payout] Testing ${gateway.toUpperCase()}...`);
  console.log(`  Amount: ${payoutRequest.amount} ${payoutRequest.currency}`);

  try {
    const payload = { affiliate, request: payoutRequest };
    const response = await fetch(`${PAYOUT_SERVICE_URL}/payout`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const result = await response.json();

    if (result.success) {
      console.log(`  ✅ Payout initiated!`);
      console.log(`     Gateway ID: ${result.gatewayPayoutId}`);
      console.log(`     Status: ${result.gatewayStatus}`);
    } else {
      console.error(`  ❌ Payout failed: ${result.error}`);
    }
  } catch (error) {
    console.error(`  ❌ Request failed: ${error}`);
  }
}

async function testStripe(): Promise<void> {
  if (!STRIPE_SECRET_KEY) {
    console.log("[test-payout] SKIP Stripe — STRIPE_SECRET_KEY not set");
    return;
  }

  // Test Stripe Connect account creation (not actual transfer)
  console.log("[test-payout] Testing Stripe API connectivity...");
  try {
    const response = await fetch("https://api.stripe.com/v1/balance", {
      headers: { "Authorization": `Bearer ${STRIPE_SECRET_KEY}` },
    });
    if (response.ok) {
      const data = await response.json();
      const availableUSD = data.available?.find((b: { currency: string; amount: number }) => b.currency === "usd");
      console.log(`[test-payout] ✅ Stripe connected. Available USD balance: $${((availableUSD?.amount ?? 0) / 100).toFixed(2)}`);
    } else {
      console.error(`[test-payout] ❌ Stripe API: HTTP ${response.status}`);
    }
  } catch (error) {
    console.error(`[test-payout] ❌ Stripe connectivity failed: ${error}`);
  }
}

async function testYooKassa(): Promise<void> {
  if (!YOOKASSA_SHOP_ID || !YOOKASSA_SECRET_KEY) {
    console.log("[test-payout] SKIP YooKassa — credentials not set");
    return;
  }

  console.log("[test-payout] Testing YooKassa API connectivity...");
  const auth = btoa(`${YOOKASSA_SHOP_ID}:${YOOKASSA_SECRET_KEY}`);

  try {
    const response = await fetch("https://api.yookassa.ru/v3/me", {
      headers: { "Authorization": `Basic ${auth}` },
    });

    if (response.ok) {
      const data = await response.json();
      console.log(`[test-payout] ✅ YooKassa connected. Shop: ${data.account_id} (${data.status})`);
    } else {
      const body = await response.text();
      console.error(`[test-payout] ❌ YooKassa: HTTP ${response.status} — ${body}`);
    }
  } catch (error) {
    console.error(`[test-payout] ❌ YooKassa connectivity failed: ${error}`);
  }
}

async function testWise(): Promise<void> {
  if (!WISE_API_TOKEN) {
    console.log("[test-payout] SKIP Wise — WISE_API_TOKEN not set");
    return;
  }

  const WISE_API_URL = Deno.env.get("WISE_API_URL") ?? "https://api.transferwise.com";
  console.log("[test-payout] Testing Wise API connectivity...");

  try {
    const response = await fetch(`${WISE_API_URL}/v1/me`, {
      headers: { "Authorization": `Bearer ${WISE_API_TOKEN}` },
    });

    if (response.ok) {
      const data = await response.json();
      console.log(`[test-payout] ✅ Wise connected. Profile: ${data.name} (${data.email})`);
    } else {
      const body = await response.text();
      console.error(`[test-payout] ❌ Wise: HTTP ${response.status} — ${body}`);
    }
  } catch (error) {
    console.error(`[test-payout] ❌ Wise connectivity failed: ${error}`);
  }
}

async function main() {
  console.log("[test-payout] Payout Gateway Test Suite");
  console.log(`[test-payout] Payout service: ${PAYOUT_SERVICE_URL}\n`);

  await checkHealth();

  if (HEALTH_ONLY) return;

  if (TEST_STRIPE) await testStripe();
  if (TEST_YOOKASSA) await testYooKassa();
  if (TEST_WISE) await testWise();

  console.log("\n[test-payout] Connectivity tests complete.");
  console.log("[test-payout] For live payout tests, use test mode credentials from each gateway.");
  console.log("[test-payout] Stripe test: sk_test_... | YooKassa test: Test shop credentials");
}

await main();
