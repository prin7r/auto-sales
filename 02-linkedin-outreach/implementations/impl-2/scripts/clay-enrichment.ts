#!/usr/bin/env ts-node
/**
 * Clay Enrichment Helper
 *
 * Manages the monthly 100-credit Clay budget.
 * Prioritizes top leads for enrichment based on signal strength.
 *
 * Usage:
 *   ts-node scripts/clay-enrichment.ts --help
 *   ts-node scripts/clay-enrichment.ts export-to-clay --limit 100
 *   ts-node scripts/clay-enrichment.ts import-from-clay --file clay-export.csv
 */

import fs from 'node:fs';
import path from 'node:path';
import { parse } from 'csv-parse/sync';
import { stringify } from 'csv-stringify/sync';

// ── Types ─────────────────────────────────────────────────────────────────────

interface Lead {
  linkedin_url: string;
  first_name: string;
  last_name: string;
  company: string;
  title: string;
  signal_type?: string;
  signal_date?: string;
}

interface ClayEnrichedLead extends Lead {
  clay_tech_stack?: string;
  clay_recent_funding?: string;
  clay_company_pain?: string;
  clay_insight?: string;
  clay_enriched_at?: string;
}

// ── Priority scoring for credit allocation ────────────────────────────────────

const SIGNAL_PRIORITY: Record<string, number> = {
  job_change: 10,      // Highest — new leader = active buying window
  post_engagement: 7,  // Showed interest in the topic
  hiring_intent: 5,    // Company has budget signals
  cold_icp: 3,         // Standard outreach
};

function priorityScore(lead: Lead): number {
  const signalScore = SIGNAL_PRIORITY[lead.signal_type ?? 'cold_icp'] ?? 3;
  const daysSinceSignal = lead.signal_date
    ? Math.max(0, (Date.now() - new Date(lead.signal_date).getTime()) / (1000 * 60 * 60 * 24))
    : 30;
  // Recency boost: signals < 7 days old get bonus points
  const recencyBonus = daysSinceSignal < 7 ? 5 : daysSinceSignal < 14 ? 2 : 0;
  return signalScore + recencyBonus;
}

// ── Export leads for Clay enrichment ─────────────────────────────────────────

function exportForClay(inputFile: string, limit: number, outputFile?: string): void {
  console.log(`Reading leads from ${inputFile}...`);
  const content = fs.readFileSync(inputFile, 'utf-8');
  const leads = parse(content, { columns: true, skip_empty_lines: true }) as Lead[];

  // Sort by priority and take top N
  const prioritized = leads
    .filter((l) => l.linkedin_url)
    .sort((a, b) => priorityScore(b) - priorityScore(a))
    .slice(0, limit);

  const output = stringify(prioritized, { header: true });
  const outPath = outputFile ?? `clay-batch-${new Date().toISOString().slice(0, 10)}.csv`;
  fs.writeFileSync(outPath, output);

  console.log(`Exported ${prioritized.length} leads to ${outPath}`);
  console.log('');
  console.log('Next steps:');
  console.log('  1. Import CSV into Clay: clay.com → New Table → Import CSV');
  console.log('  2. Run enrichment waterfall in Clay (Hunter → Apollo → ZeroBounce)');
  console.log('  3. Add Claygent columns: tech_stack, recent_funding, company_pain');
  console.log('  4. Export enriched CSV from Clay');
  console.log('  5. Run: ts-node scripts/clay-enrichment.ts import-from-clay --file <exported.csv>');
}

// ── Import enriched data from Clay ───────────────────────────────────────────

async function importFromClay(enrichedFile: string): Promise<void> {
  console.log(`Reading enriched leads from ${enrichedFile}...`);
  const content = fs.readFileSync(enrichedFile, 'utf-8');
  const enrichedLeads = parse(content, {
    columns: true,
    skip_empty_lines: true,
  }) as ClayEnrichedLead[];

  let updated = 0;

  for (const lead of enrichedLeads) {
    if (!lead.linkedin_url) continue;

    const insight = [
      lead.clay_tech_stack && `Tech stack: ${lead.clay_tech_stack}`,
      lead.clay_recent_funding && `Recent funding: ${lead.clay_recent_funding}`,
      lead.clay_company_pain && `Company pain: ${lead.clay_company_pain}`,
    ]
      .filter(Boolean)
      .join(' | ');

    // Update Expandi custom field with Clay insight
    if (process.env.EXPANDI_API_KEY && insight) {
      try {
        await fetch('https://api.expandi.io/api/v1/prospects/custom-fields', {
          method: 'PATCH',
          headers: {
            Authorization: `Bearer ${process.env.EXPANDI_API_KEY}`,
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            linkedin_url: lead.linkedin_url,
            custom_fields: { clay_insight: insight },
          }),
        });
        updated++;
      } catch (err) {
        console.error(`Failed to update ${lead.linkedin_url}: ${String(err)}`);
      }
    }

    // Update HubSpot if token available
    if (process.env.HUBSPOT_ACCESS_TOKEN) {
      try {
        // Search for contact by LinkedIn URL
        const searchRes = await fetch(
          `https://api.hubapi.com/crm/v3/objects/contacts/search`,
          {
            method: 'POST',
            headers: {
              Authorization: `Bearer ${process.env.HUBSPOT_ACCESS_TOKEN}`,
              'Content-Type': 'application/json',
            },
            body: JSON.stringify({
              filterGroups: [{
                filters: [{
                  propertyName: 'linkedin_url',
                  operator: 'EQ',
                  value: lead.linkedin_url,
                }],
              }],
              properties: ['id'],
            }),
          },
        );

        if (searchRes.ok) {
          const searchData = (await searchRes.json()) as { results: Array<{ id: string }> };
          const contactId = searchData.results[0]?.id;

          if (contactId && insight) {
            await fetch(`https://api.hubapi.com/crm/v3/objects/contacts/${contactId}`, {
              method: 'PATCH',
              headers: {
                Authorization: `Bearer ${process.env.HUBSPOT_ACCESS_TOKEN}`,
                'Content-Type': 'application/json',
              },
              body: JSON.stringify({
                properties: {
                  clay_insight: insight,
                  clay_enriched: true,
                },
              }),
            });
          }
        }
      } catch {
        // Non-fatal
      }
    }
  }

  console.log(`Updated ${updated} leads with Clay enrichment data`);
}

// ── Credits tracker ───────────────────────────────────────────────────────────

function checkCreditBudget(usedThisMonth: number): void {
  const budget = parseInt(process.env.CLAY_MONTHLY_CREDIT_BUDGET ?? '100', 10);
  const remaining = budget - usedThisMonth;

  console.log(`Clay Credits: ${usedThisMonth}/${budget} used (${remaining} remaining)`);

  if (remaining <= 20) {
    console.warn('WARNING: Less than 20 credits remaining this month.');
    console.warn('Consider upgrading to Clay Starter ($149/mo) for 1,200 credits.');
  }
}

// ── CLI ───────────────────────────────────────────────────────────────────────

const args = process.argv.slice(2);
const command = args[0];

switch (command) {
  case 'export-to-clay': {
    const limitIdx = args.indexOf('--limit');
    const limit = limitIdx >= 0 ? parseInt(args[limitIdx + 1] ?? '100', 10) : 100;
    const fileIdx = args.indexOf('--file');
    const inputFile = fileIdx >= 0 ? args[fileIdx + 1] : 'leads-export.csv';
    const outIdx = args.indexOf('--output');
    const outputFile = outIdx >= 0 ? args[outIdx + 1] : undefined;
    exportForClay(inputFile ?? 'leads-export.csv', limit, outputFile);
    break;
  }

  case 'import-from-clay': {
    const fileIdx = args.indexOf('--file');
    const enrichedFile = fileIdx >= 0 ? args[fileIdx + 1] : undefined;
    if (!enrichedFile) {
      console.error('--file is required for import-from-clay');
      process.exit(1);
    }
    importFromClay(enrichedFile).catch(console.error);
    break;
  }

  case 'credits': {
    const usedIdx = args.indexOf('--used');
    const used = usedIdx >= 0 ? parseInt(args[usedIdx + 1] ?? '0', 10) : 0;
    checkCreditBudget(used);
    break;
  }

  default:
    console.log(`
Clay Enrichment Helper

Commands:
  export-to-clay --file leads.csv [--limit 100] [--output clay-batch.csv]
    Export top N prioritized leads for Clay enrichment

  import-from-clay --file clay-enriched.csv
    Import Clay enrichment data back into Expandi + HubSpot

  credits --used <n>
    Check monthly credit budget status
`);
}
