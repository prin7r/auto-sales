#!/usr/bin/env npx tsx
// =============================================================================
// Generate AI commentary for benchmark pages using Claude API
// Run: npx tsx scripts/generate-commentary.ts
// =============================================================================
// For each row in page_data where ai_commentary IS NULL,
// calls Claude API to generate a 300-word analysis commentary.
// Updates the row in PostgreSQL.
// =============================================================================

import { Client } from 'pg';
import Anthropic from '@anthropic-ai/sdk';

const DATABASE_URL = process.env.DATABASE_URL!;
const ANTHROPIC_API_KEY = process.env.ANTHROPIC_API_KEY!;

if (!DATABASE_URL || !ANTHROPIC_API_KEY) {
  console.error('Required: DATABASE_URL, ANTHROPIC_API_KEY');
  process.exit(1);
}

const anthropic = new Anthropic({ apiKey: ANTHROPIC_API_KEY });
const db = new Client({ connectionString: DATABASE_URL });

interface PageRow {
  id: number;
  industry_label: string;
  metric_label: string;
  metric_unit: string;
  avg_value: number;
  percentile_25: number;
  percentile_75: number;
  percentile_90: number;
  sample_size: number;
  data_sources: string[];
}

async function generateCommentary(row: PageRow): Promise<string> {
  function fmtVal(v: number): string {
    if (row.metric_unit === 'USD') return `$${Math.round(v).toLocaleString()}`;
    if (row.metric_unit === '%') return `${v.toFixed(1)}%`;
    if (row.metric_unit === 'ratio') return `${v.toFixed(1)}:1`;
    if (row.metric_unit === 'days') return `${Math.round(v)} days`;
    return v.toString();
  }

  const prompt = `You are a B2B marketing analytics expert writing a benchmark analysis for a marketing analytics platform.

Write a 280-320 word analysis for the following benchmark data. The analysis should:
1. Explain what this metric means and why it matters for ${row.industry_label} companies
2. Interpret what the benchmark values reveal about the industry
3. Explain what separates top-quartile performers from median performers
4. Give 2-3 specific, actionable recommendations for improving this metric
5. Mention common mistakes companies make with this metric

Do NOT use bullet points or numbered lists. Write in flowing paragraphs only.
Do NOT mention specific company names. Keep it factual and data-driven.
Write at the level of a senior VP of Marketing reading this benchmark.

BENCHMARK DATA:
Industry: ${row.industry_label}
Metric: ${row.metric_label}
Average: ${fmtVal(row.avg_value)}
Bottom 25% (P25): ${fmtVal(row.percentile_25)}
Top 25% (P75): ${fmtVal(row.percentile_75)}
Top 10% (P90): ${row.percentile_90 ? fmtVal(row.percentile_90) : 'N/A'}
Sample size: ${row.sample_size?.toLocaleString()} companies
Data sources: ${row.data_sources?.join(', ')}`;

  const response = await anthropic.messages.create({
    model: 'claude-sonnet-4-6',
    messages: [{ role: 'user', content: prompt }],
  });

  const text = response.content[0];
  if (text.type !== 'text') throw new Error('Unexpected response type');
  return text.text.trim();
}

async function main() {
  await db.connect();

  // Fetch rows without commentary
  const result = await db.query<PageRow>(`
    SELECT id, industry_label, metric_label, metric_unit,
           avg_value::float, percentile_25::float, percentile_75::float, percentile_90::float,
           sample_size, data_sources
    FROM page_data
    WHERE is_published = TRUE
      AND (ai_commentary IS NULL OR ai_commentary = '')
    ORDER BY industry, metric
  `);

  const rows = result.rows;
  console.log(`Found ${rows.length} rows without commentary`);

  let success = 0;
  let failed = 0;

  for (let i = 0; i < rows.length; i++) {
    const row = rows[i];
    console.log(`[${i + 1}/${rows.length}] Generating: ${row.industry_label} × ${row.metric_label}`);

    try {
      const commentary = await generateCommentary(row);

      // Count words for validation
      const wordCount = commentary.split(/\s+/).length;
      if (wordCount < 250) {
        console.warn(`  ⚠️  Too short (${wordCount} words), skipping`);
        failed++;
        continue;
      }

      await db.query(
        'UPDATE page_data SET ai_commentary = $1, updated_at = NOW() WHERE id = $2',
        [commentary, row.id]
      );

      console.log(`  ✓ Generated ${wordCount} words`);
      success++;

      // Rate limiting: pause between calls
      // Claude claude-sonnet-4-6: 4000 tokens/min on standard tier
      await new Promise(resolve => setTimeout(resolve, 2000));

    } catch (err) {
      console.error(`  ✗ Failed: ${err}`);
      failed++;
      await new Promise(resolve => setTimeout(resolve, 5000)); // longer wait on error
    }
  }

  console.log(`\nDone: ${success} success, ${failed} failed`);
  await db.end();
}

main().catch(console.error);
