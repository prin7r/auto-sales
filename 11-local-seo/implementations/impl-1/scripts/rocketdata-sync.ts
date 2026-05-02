#!/usr/bin/env deno run -A
/**
 * rocketdata-sync.ts — Sync master NAP data to RocketData for Russian directory distribution
 *
 * RocketData syncs your NAP to 15+ Russian directories:
 * Yandex Maps, 2GIS, Zoon, Flamp, Yell.ru, Avito, and others
 *
 * Usage:
 *   deno run -A scripts/rocketdata-sync.ts
 *   deno run -A scripts/rocketdata-sync.ts --dry-run
 *   deno run -A scripts/rocketdata-sync.ts --verify   # Check sync status
 */

const API_KEY = Deno.env.get("ROCKETDATA_API_KEY") ?? "";
const ORG_ID = Deno.env.get("ROCKETDATA_ORGANIZATION_ID") ?? "";
const ROCKETDATA_BASE = "https://api.rocketdata.io/v1";
const DRY_RUN = Deno.args.includes("--dry-run");
const VERIFY_ONLY = Deno.args.includes("--verify");

interface NAPData {
  name: string;
  name_ru: string;
  phone: string;
  address_ru: string;
  address_en?: string;
  website: string;
  category: string;
  hours: string;
  description_ru?: string;
  description_en?: string;
}

function buildNAPFromEnv(): NAPData {
  return {
    name: Deno.env.get("BUSINESS_NAME") ?? "",
    name_ru: Deno.env.get("BUSINESS_NAME_RU") ?? "",
    phone: Deno.env.get("BUSINESS_PHONE") ?? "",
    address_ru: Deno.env.get("BUSINESS_ADDRESS_RU") ?? "",
    address_en: Deno.env.get("BUSINESS_ADDRESS_EN"),
    website: Deno.env.get("BUSINESS_WEBSITE") ?? "",
    category: Deno.env.get("BUSINESS_CATEGORY") ?? "Маркетинговая аналитика",
    hours: Deno.env.get("BUSINESS_HOURS") ?? "Пн-Пт 09:00-18:00",
  };
}

async function rocketdataRequest(
  method: string,
  path: string,
  body?: unknown
): Promise<{ ok: boolean; status: number; data: unknown }> {
  const url = `${ROCKETDATA_BASE}${path}`;
  const options: RequestInit = {
    method,
    headers: {
      "Authorization": `Token ${API_KEY}`,
      "Content-Type": "application/json",
    },
  };
  if (body) {
    options.body = JSON.stringify(body);
  }

  console.log(`[rocketdata] ${method} ${url}`);

  if (DRY_RUN) {
    console.log(`[rocketdata] DRY RUN — body: ${JSON.stringify(body, null, 2)}`);
    return { ok: true, status: 200, data: { dry_run: true } };
  }

  const response = await fetch(url, options);
  const data = await response.json().catch(() => ({}));
  return { ok: response.ok, status: response.status, data };
}

async function syncNAPData(nap: NAPData): Promise<void> {
  console.log("[rocketdata] Syncing NAP data to RocketData...");
  console.log(`[rocketdata] Organization ID: ${ORG_ID}`);
  console.log(`[rocketdata] Business: ${nap.name_ru}`);
  console.log(`[rocketdata] Phone: ${nap.phone}`);
  console.log(`[rocketdata] Address: ${nap.address_ru}`);

  // RocketData API: update location data
  const payload = {
    name: nap.name_ru,
    phone: nap.phone,
    address: nap.address_ru,
    website: nap.website,
    categories: [nap.category],
    working_hours: nap.hours,
    ...(nap.description_ru && { description: nap.description_ru }),
  };

  const result = await rocketdataRequest("PATCH", `/organizations/${ORG_ID}/locations/`, payload);

  if (result.ok) {
    console.log("[rocketdata] ✅ NAP data sync initiated");
    console.log("[rocketdata] Propagation to 15+ directories takes 24–72 hours");
    console.log("[rocketdata] Monitor at: https://app.rocketdata.io");
  } else {
    console.error(`[rocketdata] ❌ Sync failed: HTTP ${result.status}`);
    console.error("[rocketdata] Response:", JSON.stringify(result.data, null, 2));
  }
}

async function verifySyncStatus(): Promise<void> {
  console.log("[rocketdata] Checking sync status across directories...");
  const result = await rocketdataRequest("GET", `/organizations/${ORG_ID}/locations/status/`);

  if (result.ok) {
    const status = result.data as Record<string, unknown>;
    console.log("[rocketdata] Sync status:");
    const platforms = status.platforms as Array<{ name: string; status: string; last_sync: string }> ?? [];
    for (const platform of platforms) {
      const icon = platform.status === "synced" ? "✅" : platform.status === "pending" ? "⏳" : "❌";
      console.log(`  ${icon} ${platform.name}: ${platform.status} (last sync: ${platform.last_sync})`);
    }
  } else {
    console.error(`[rocketdata] ❌ Status check failed: HTTP ${result.status}`);
  }
}

async function main() {
  if (!API_KEY || !ORG_ID) {
    console.error("[rocketdata] ERROR: ROCKETDATA_API_KEY and ROCKETDATA_ORGANIZATION_ID must be set in .env");
    console.error("[rocketdata] Sign up at: https://rocketdata.io");
    Deno.exit(1);
  }

  if (VERIFY_ONLY) {
    await verifySyncStatus();
    return;
  }

  const nap = buildNAPFromEnv();

  const missingFields = (["name_ru", "phone", "address_ru", "website"] as (keyof NAPData)[])
    .filter(f => !nap[f]);

  if (missingFields.length > 0) {
    console.error(`[rocketdata] Missing NAP fields in .env: ${missingFields.map(f => `BUSINESS_${f.toUpperCase()}`).join(", ")}`);
    Deno.exit(1);
  }

  if (DRY_RUN) {
    console.log("[rocketdata] DRY RUN — showing what would be synced:");
  }

  await syncNAPData(nap);

  if (!DRY_RUN) {
    console.log("\n[rocketdata] After sync, verify data in:");
    console.log("  Yandex Maps: https://yandex.ru/maps/org/your_org_id");
    console.log("  2GIS: https://2gis.ru/search/your_company");
    console.log("  RocketData dashboard: https://app.rocketdata.io");
  }
}

await main();
