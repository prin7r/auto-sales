#!/usr/bin/env deno run -A
/**
 * yandex-oauth.ts — Yandex Business API OAuth 2.0 flow helper
 *
 * Yandex Business API requires OAuth 2.0 token with scope:
 * - ybusiness:write
 * - ybusiness:read
 *
 * Usage:
 *   deno run -A scripts/yandex-oauth.ts
 *   deno run -A scripts/yandex-oauth.ts --refresh  # Refresh existing token
 *   deno run -A scripts/yandex-oauth.ts --test     # Test current token
 */

const YANDEX_CLIENT_ID = Deno.env.get("YANDEX_CLIENT_ID") ?? "";
const YANDEX_CLIENT_SECRET = Deno.env.get("YANDEX_CLIENT_SECRET") ?? "";
const YANDEX_OAUTH_TOKEN = Deno.env.get("YANDEX_BUSINESS_OAUTH_TOKEN") ?? "";
const YANDEX_BUSINESS_API_BASE = Deno.env.get("YANDEX_BUSINESS_API_BASE") ?? "https://api.business.yandex.ru/v1";
const COMPANY_ID = Deno.env.get("YANDEX_BUSINESS_COMPANY_ID") ?? "";

const MODE = Deno.args.includes("--refresh") ? "refresh"
  : Deno.args.includes("--test") ? "test"
  : "guide";

async function testCurrentToken(): Promise<void> {
  if (!YANDEX_OAUTH_TOKEN) {
    console.error("[yandex-oauth] YANDEX_BUSINESS_OAUTH_TOKEN is not set in .env");
    Deno.exit(1);
  }

  console.log("[yandex-oauth] Testing current OAuth token...");

  // Test: get company info
  const response = await fetch(`${YANDEX_BUSINESS_API_BASE}/companies/${COMPANY_ID}`, {
    headers: {
      "Authorization": `OAuth ${YANDEX_OAUTH_TOKEN}`,
      "Content-Type": "application/json",
    },
  });

  if (response.ok) {
    const data = await response.json();
    console.log("[yandex-oauth] ✅ Token is valid!");
    console.log(`[yandex-oauth] Company: ${data.name || data.id}`);
    console.log(`[yandex-oauth] Status: ${data.status || "active"}`);
  } else {
    const body = await response.text();
    console.error(`[yandex-oauth] ❌ Token invalid: HTTP ${response.status}`);
    console.error(`[yandex-oauth] Response: ${body}`);
    Deno.exit(1);
  }
}

async function getCompanyReviews(): Promise<void> {
  console.log("\n[yandex-oauth] Fetching recent reviews (test)...");
  const response = await fetch(
    `${YANDEX_BUSINESS_API_BASE}/companies/${COMPANY_ID}/reviews?status=NOT_REPLIED&limit=5`,
    {
      headers: {
        "Authorization": `OAuth ${YANDEX_OAUTH_TOKEN}`,
        "Content-Type": "application/json",
      },
    }
  );

  if (response.ok) {
    const data = await response.json();
    const reviews = data.reviews ?? data ?? [];
    const count = Array.isArray(reviews) ? reviews.length : 0;
    console.log(`[yandex-oauth] Unreplied reviews: ${count}`);
    if (count > 0 && Array.isArray(reviews)) {
      console.log(`[yandex-oauth] Latest: "${reviews[0].text?.slice(0, 100) ?? "(no text)"}..." — ⭐${reviews[0].rating}`);
    }
  } else {
    console.warn(`[yandex-oauth] Reviews fetch: HTTP ${response.status}`);
  }
}

function printOAuthGuide(): void {
  console.log(`
=== Yandex Business API OAuth Setup Guide ===

Step 1: Create OAuth Application
  URL: https://oauth.yandex.ru/client/new
  Name: Your Company Local SEO Bot
  Scopes: ybusiness:write, ybusiness:read
  Redirect URI: https://oauth.yandex.ru/verification_code

Step 2: Get your OAuth token
  URL: https://oauth.yandex.ru/authorize?response_type=token&client_id=YOUR_CLIENT_ID

Step 3: Save the token
  Add to .env:
  YANDEX_BUSINESS_OAUTH_TOKEN=y0_AgAAAA...

Step 4: Test the token
  deno run -A scripts/yandex-oauth.ts --test

Step 5: Get your Company ID
  URL: https://business.yandex.ru/dashboard
  Or API: GET https://api.business.yandex.ru/v1/companies
  Add to .env: YANDEX_BUSINESS_COMPANY_ID=your_id

API Documentation:
  https://yandex.ru/dev/business/doc/ru/

Token validity: Yandex OAuth tokens do not expire unless revoked.
For automation, use a long-lived token from a dedicated service account.
`);
}

async function main() {
  if (MODE === "test") {
    await testCurrentToken();
    await getCompanyReviews();
  } else if (MODE === "refresh") {
    console.log("[yandex-oauth] Yandex Business API uses permanent OAuth tokens.");
    console.log("[yandex-oauth] To refresh: revoke old token and create a new one.");
    printOAuthGuide();
  } else {
    printOAuthGuide();
  }
}

await main();
