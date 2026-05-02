#!/usr/bin/env npx tsx
// =============================================================================
// Submit all published pages to IndexNow (Yandex + Bing instant crawl)
// Run: npx tsx scripts/submit-indexnow.ts
// =============================================================================

import { Client } from 'pg';

const DATABASE_URL = process.env.DATABASE_URL!;
const INDEXNOW_KEY = process.env.INDEXNOW_KEY!;
const INDEXNOW_HOST = process.env.INDEXNOW_HOST!;
const SITE_URL = process.env.SITE_URL!;

if (!DATABASE_URL || !INDEXNOW_KEY || !INDEXNOW_HOST || !SITE_URL) {
  console.error('Required: DATABASE_URL, INDEXNOW_KEY, INDEXNOW_HOST, SITE_URL');
  process.exit(1);
}

const db = new Client({ connectionString: DATABASE_URL });

interface PageSlug {
  slug_industry: string;
  slug_metric: string;
}

// IndexNow API — submit batch of URLs
async function submitToIndexNow(urls: string[], engine: 'yandex' | 'bing'): Promise<boolean> {
  const endpoint = engine === 'yandex'
    ? 'https://yandex.com/indexnow'
    : 'https://www.bing.com/indexnow';

  const payload = {
    host: INDEXNOW_HOST,
    key: INDEXNOW_KEY,
    keyLocation: `https://${INDEXNOW_HOST}/${INDEXNOW_KEY}.txt`,
    urlList: urls,
  };

  try {
    const response = await fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json; charset=utf-8' },
      body: JSON.stringify(payload),
    });

    if (response.ok || response.status === 202) {
      console.log(`✓ ${engine}: submitted ${urls.length} URLs (status: ${response.status})`);
      return true;
    } else {
      const body = await response.text();
      console.error(`✗ ${engine}: HTTP ${response.status} — ${body}`);
      return false;
    }
  } catch (err) {
    console.error(`✗ ${engine}: Network error — ${err}`);
    return false;
  }
}

async function main() {
  await db.connect();

  // Get all published pages not yet submitted to IndexNow
  const result = await db.query<PageSlug>(`
    SELECT DISTINCT pd.slug_industry, pd.slug_metric
    FROM page_data pd
    LEFT JOIN indexing_log il
      ON il.url = ($1 || '/' || pd.slug_industry || '/' || pd.slug_metric || '/')
      AND il.engine = 'yandex'
    WHERE pd.is_published = TRUE
      AND il.url IS NULL
    ORDER BY pd.slug_industry, pd.slug_metric
  `, [SITE_URL]);

  const pages = result.rows;
  console.log(`Found ${pages.length} unsubmitted pages`);

  if (pages.length === 0) {
    console.log('All pages already submitted');
    await db.end();
    return;
  }

  // Build URL list
  const urls = pages.map(p => `${SITE_URL}/${p.slug_industry}/${p.slug_metric}/`);

  // Add homepage and industry index pages
  urls.push(`${SITE_URL}/`);

  // IndexNow accepts max 10,000 URLs per batch
  const BATCH_SIZE = 10000;
  const batches = [];
  for (let i = 0; i < urls.length; i += BATCH_SIZE) {
    batches.push(urls.slice(i, i + BATCH_SIZE));
  }

  console.log(`Submitting ${urls.length} URLs in ${batches.length} batch(es)`);

  for (const batch of batches) {
    // Submit to Yandex
    const yandexOk = await submitToIndexNow(batch, 'yandex');

    // Submit to Bing (same protocol)
    const bingOk = await submitToIndexNow(batch, 'bing');

    // Log to DB
    for (const url of batch) {
      await db.query(`
        INSERT INTO indexing_log (url, engine, status)
        VALUES ($1, 'yandex', $2), ($1, 'bing', $3)
        ON CONFLICT DO NOTHING
      `, [url, yandexOk ? 'submitted' : 'failed', bingOk ? 'submitted' : 'failed']);
    }

    // Rate limiting between batches
    if (batches.length > 1) {
      await new Promise(r => setTimeout(r, 1000));
    }
  }

  // Also log a build record
  const publishedCount = await db.query<{count: string}>('SELECT COUNT(*) FROM page_data WHERE is_published = TRUE');
  await db.query(`
    INSERT INTO build_log (trigger_reason, pages_count, status)
    VALUES ('indexnow_submission', $1, 'completed')
  `, [parseInt(publishedCount.rows[0].count)]);

  console.log('\nDone! IndexNow submission complete.');
  console.log('Note: Create the key file at your site root:');
  console.log(`  https://${INDEXNOW_HOST}/${INDEXNOW_KEY}.txt`);
  console.log(`  Content: ${INDEXNOW_KEY}`);

  await db.end();
}

main().catch(console.error);
