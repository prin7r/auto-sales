#!/usr/bin/env deno run -A
/**
 * sitemap-submit.ts — Manual Yandex IndexNow sitemap submission
 *
 * Parses the Hugo sitemap.xml and submits all URLs to Yandex IndexNow.
 * Use for initial submission after first deploy.
 *
 * Usage:
 *   deno run -A scripts/sitemap-submit.ts
 *   deno run -A scripts/sitemap-submit.ts --dry-run
 *   deno run -A scripts/sitemap-submit.ts --sitemap=https://your-site.ru/sitemap.xml
 */

const INDEXNOW_API_KEY = Deno.env.get("YANDEX_INDEXNOW_API_KEY") ?? "";
const SITE_DOMAIN = Deno.env.get("SITE_DOMAIN") ?? "https://your-site.ru";
const DRY_RUN = Deno.args.includes("--dry-run");

const sitemapArg = Deno.args.find(a => a.startsWith("--sitemap="));
const SITEMAP_URL = sitemapArg
  ? sitemapArg.replace("--sitemap=", "")
  : `${SITE_DOMAIN}/sitemap.xml`;

if (!INDEXNOW_API_KEY) {
  console.error("ERROR: YANDEX_INDEXNOW_API_KEY not set");
  Deno.exit(1);
}

async function fetchSitemap(url: string): Promise<string[]> {
  console.log(`[sitemap-submit] Fetching sitemap: ${url}`);
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`Failed to fetch sitemap: HTTP ${response.status}`);
  }
  const xml = await response.text();

  // Extract URLs from sitemap XML
  const urls: string[] = [];
  const matches = xml.matchAll(/<loc>(.*?)<\/loc>/g);
  for (const match of matches) {
    const urlStr = match[1].trim();
    if (urlStr && urlStr.startsWith("http")) {
      urls.push(urlStr);
    }
  }
  return urls;
}

async function submitToIndexNow(urls: string[], batchSize = 1000): Promise<void> {
  const host = SITE_DOMAIN.replace(/^https?:\/\//, "");
  const keyLocation = `${SITE_DOMAIN}/${INDEXNOW_API_KEY}.txt`;

  console.log(`[sitemap-submit] Submitting ${urls.length} URLs to Yandex IndexNow`);
  console.log(`[sitemap-submit] Host: ${host}`);
  console.log(`[sitemap-submit] Key location: ${keyLocation}`);

  // Split into batches
  const batches: string[][] = [];
  for (let i = 0; i < urls.length; i += batchSize) {
    batches.push(urls.slice(i, i + batchSize));
  }
  console.log(`[sitemap-submit] Batches: ${batches.length}`);

  for (let i = 0; i < batches.length; i++) {
    const batch = batches[i];
    console.log(`[sitemap-submit] Submitting batch ${i + 1}/${batches.length} (${batch.length} URLs)...`);

    if (DRY_RUN) {
      console.log(`[sitemap-submit] DRY RUN — would submit:`);
      batch.slice(0, 5).forEach(u => console.log(`  ${u}`));
      if (batch.length > 5) console.log(`  ... and ${batch.length - 5} more`);
      continue;
    }

    const payload = {
      host,
      key: INDEXNOW_API_KEY,
      keyLocation,
      urlList: batch,
    };

    const response = await fetch("https://yandex.com/indexnow", {
      method: "POST",
      headers: { "Content-Type": "application/json; charset=utf-8" },
      body: JSON.stringify(payload),
    });

    if (response.ok || response.status === 202) {
      console.log(`[sitemap-submit] Batch ${i + 1}: ✅ Accepted (HTTP ${response.status})`);
    } else {
      const body = await response.text();
      console.error(`[sitemap-submit] Batch ${i + 1}: ❌ Error (HTTP ${response.status}): ${body}`);
    }

    // Respect rate limits between batches
    if (i < batches.length - 1) {
      await new Promise(r => setTimeout(r, 2000));
    }
  }
}

async function main() {
  console.log("[sitemap-submit] Yandex IndexNow Sitemap Submission");
  console.log(`[sitemap-submit] Site: ${SITE_DOMAIN}`);
  if (DRY_RUN) console.log("[sitemap-submit] DRY RUN MODE — no actual requests will be made");

  const urls = await fetchSitemap(SITEMAP_URL);
  console.log(`[sitemap-submit] Found ${urls.length} URLs in sitemap`);

  if (urls.length === 0) {
    console.log("[sitemap-submit] No URLs found. Is the sitemap deployed?");
    Deno.exit(1);
  }

  await submitToIndexNow(urls);

  if (!DRY_RUN) {
    console.log("\n[sitemap-submit] ✅ Submission complete!");
    console.log("[sitemap-submit] Monitor indexing: https://webmaster.yandex.ru");
    console.log("[sitemap-submit] Yandex typically processes IndexNow within 24–48 hours.");
  }
}

await main();
