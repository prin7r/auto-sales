#!/usr/bin/env deno run -A
/**
 * seed-test-data.ts — Create 5 test affiliates (2 RU, 3 global) via Refferq API
 *
 * Usage:
 *   deno run -A scripts/seed-test-data.ts
 *   deno run -A scripts/seed-test-data.ts --cleanup  # Remove test affiliates
 */

const APP_URL = Deno.env.get("NEXT_PUBLIC_APP_URL") ?? "http://localhost:3000";
const API_SECRET = Deno.env.get("REFFERQ_API_SECRET") ?? "";

const CLEANUP = Deno.args.includes("--cleanup");

interface TestAffiliate {
  email: string;
  firstName: string;
  lastName: string;
  company: string;
  country: string;
  currency: string;
  paymentMethod: string;
  yookassaCardNumber?: string;
  stripeAccountId?: string;
}

const TEST_AFFILIATES: TestAffiliate[] = [
  {
    email: "test-ru-1@example.ru",
    firstName: "Иван",
    lastName: "Петров",
    company: "ООО Тест",
    country: "RU",
    currency: "RUB",
    paymentMethod: "yookassa",
    yookassaCardNumber: "4111111111111111", // Visa test card
  },
  {
    email: "test-ru-2@example.ru",
    firstName: "Мария",
    lastName: "Сидорова",
    company: "ИП Сидорова",
    country: "RU",
    currency: "RUB",
    paymentMethod: "yookassa",
    yookassaCardNumber: "5555555555554444", // Mastercard test card
  },
  {
    email: "test-global-1@example.com",
    firstName: "John",
    lastName: "Smith",
    company: "Smith Consulting",
    country: "US",
    currency: "USD",
    paymentMethod: "stripe_connect",
    stripeAccountId: "acct_test_123", // replace with real test account
  },
  {
    email: "test-global-2@example.com",
    firstName: "Emma",
    lastName: "Müller",
    company: "Müller GmbH",
    country: "DE",
    currency: "EUR",
    paymentMethod: "stripe_connect",
    stripeAccountId: "acct_test_456",
  },
  {
    email: "test-global-3@example.com",
    firstName: "Amir",
    lastName: "Hassan",
    company: "Hassan Ventures",
    country: "AE",
    currency: "AED",
    paymentMethod: "wise",
  },
];

async function apiRequest(method: string, path: string, body?: unknown): Promise<unknown> {
  const response = await fetch(`${APP_URL}/api${path}`, {
    method,
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${API_SECRET}`,
    },
    ...(body && { body: JSON.stringify(body) }),
  });

  if (!response.ok && response.status !== 404) {
    const text = await response.text();
    throw new Error(`API error ${response.status}: ${text}`);
  }

  return response.json().catch(() => null);
}

async function main() {
  console.log(`[seed-test-data] Target: ${APP_URL}`);

  if (CLEANUP) {
    console.log("[seed-test-data] Cleaning up test affiliates...");
    for (const affiliate of TEST_AFFILIATES) {
      const result = await apiRequest("DELETE", `/affiliates?email=${affiliate.email}`).catch(() => null);
      console.log(`  Removed: ${affiliate.email} ${result ? "✅" : "(not found)"}`);
    }
    console.log("[seed-test-data] Cleanup complete");
    return;
  }

  console.log("[seed-test-data] Creating test affiliates...\n");

  for (const affiliate of TEST_AFFILIATES) {
    const market = affiliate.country === "RU" ? "🇷🇺 RU" : `🌍 ${affiliate.country}`;
    console.log(`Creating ${market}: ${affiliate.firstName} ${affiliate.lastName} (${affiliate.email})`);

    try {
      const result = await apiRequest("POST", "/affiliates", {
        ...affiliate,
        status: "ACTIVE", // Skip pending for test data
        commissionPercent: 20,
        commissionPeriodMonths: 12,
      });

      const data = result as Record<string, unknown>;
      console.log(`  ✅ Created — ID: ${data.id}, Code: ${data.referralCode}`);
    } catch (error) {
      console.error(`  ❌ Error: ${error instanceof Error ? error.message : error}`);
    }
  }

  console.log("\n[seed-test-data] Test affiliates created.");
  console.log(`[seed-test-data] View in Refferq: ${APP_URL}/portal`);
  console.log("[seed-test-data] Run test payouts: deno run -A scripts/test-payout.ts");
}

await main();
