import fs from 'node:fs';
import crypto from 'node:crypto';
import Papa from 'papaparse';
import isEmail from 'validator/lib/isEmail.js';
import { prisma, Market } from '@engine/db';
import { scheduleEnrich } from '@engine/queue';

// ── Types ─────────────────────────────────────────────────────────────────────

export interface RawLeadRow {
  email: string;
  first_name?: string;
  last_name?: string;
  company: string;
  position?: string;
  linkedin_url?: string;
  website?: string;
  industry?: string;
  market?: string;  // 'ru' or 'global'
  inn?: string;     // Russian INN
  okved?: string;   // Russian OKVED
}

export interface IngestionResult {
  total: number;
  imported: number;
  duplicates: number;
  invalid: number;
  errors: string[];
}

// ── Email validation ──────────────────────────────────────────────────────────

export function validateEmail(email: string): boolean {
  if (!email || typeof email !== 'string') return false;
  const trimmed = email.trim().toLowerCase();
  if (!isEmail(trimmed)) return false;
  // Block common free providers for B2B outreach quality
  const blocked = ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com', 'mail.ru', 'yandex.ru'];
  const domain = trimmed.split('@')[1];
  return !blocked.includes(domain ?? '');
}

export function normalizeEmail(email: string): string {
  return email.trim().toLowerCase();
}

// ── INN Validator (152-ФЗ) ────────────────────────────────────────────────────

export function validateInn(inn: string): boolean {
  if (!inn || !/^\d{10}(\d{2})?$/.test(inn)) return false;
  const digits = inn.split('').map(Number);

  if (digits.length === 10) {
    const weights = [2, 4, 10, 3, 5, 9, 4, 6, 8];
    const checksum = weights.reduce((sum, w, i) => sum + w * (digits[i] ?? 0), 0) % 11 % 10;
    return checksum === digits[9];
  }

  if (digits.length === 12) {
    const w1 = [7, 2, 4, 10, 3, 5, 9, 4, 6, 8];
    const w2 = [3, 7, 2, 4, 10, 3, 5, 9, 4, 6, 8];
    const c1 = w1.reduce((s, w, i) => s + w * (digits[i] ?? 0), 0) % 11 % 10;
    const c2 = w2.reduce((s, w, i) => s + w * (digits[i] ?? 0), 0) % 11 % 10;
    return c1 === digits[10] && c2 === digits[11];
  }

  return false;
}

// ── CSV Import ────────────────────────────────────────────────────────────────

export async function importFromCsv(
  filePath: string,
  defaultMarket: 'RU' | 'GLOBAL' = 'GLOBAL',
  scheduleEnrichment = true,
): Promise<IngestionResult> {
  const result: IngestionResult = { total: 0, imported: 0, duplicates: 0, invalid: 0, errors: [] };

  const content = fs.readFileSync(filePath, 'utf-8');
  const { data, errors } = Papa.parse<RawLeadRow>(content, {
    header: true,
    skipEmptyLines: true,
    transformHeader: (h) => h.trim().toLowerCase().replace(/\s+/g, '_'),
  });

  if (errors.length > 0) {
    result.errors.push(...errors.map((e) => `Parse error row ${e.row}: ${e.message}`));
  }

  result.total = data.length;

  for (const row of data) {
    if (!row.email) {
      result.invalid++;
      continue;
    }

    const email = normalizeEmail(row.email);

    if (!validateEmail(email)) {
      result.invalid++;
      continue;
    }

    const market = (row.market?.toUpperCase() === 'RU' ? 'RU' : defaultMarket) as Market;

    try {
      // Check for existing record
      const existing = await prisma.lead.findUnique({ where: { email } });
      if (existing) {
        result.duplicates++;
        continue;
      }

      // Check suppression list
      const suppressed = await prisma.suppressionList.findUnique({ where: { email } });
      if (suppressed) {
        result.duplicates++;
        continue;
      }

      const lead = await prisma.lead.create({
        data: {
          email,
          firstName: row.first_name?.trim() ?? null,
          lastName: row.last_name?.trim() ?? null,
          company: row.company?.trim() ?? 'Unknown',
          position: row.position?.trim() ?? null,
          linkedinUrl: row.linkedin_url?.trim() ?? null,
          website: row.website?.trim() ?? null,
          industry: row.industry?.trim() ?? null,
          market,
          inn: row.inn?.trim() ?? null,
          okved: row.okved?.trim() ?? null,
        },
      });

      // 152-ФЗ audit log for RU leads
      if (market === 'RU') {
        await prisma.auditLog.create({
          data: {
            actor: 'system',
            action: 'CONTACT',
            targetEmail: email,
            targetInn: row.inn ?? null,
            details: { source: 'csv_import', filePath },
          },
        });
      }

      if (scheduleEnrichment) {
        await scheduleEnrich(lead.id, market);
      }

      result.imported++;
    } catch (err) {
      result.errors.push(`Failed to import ${email}: ${String(err)}`);
      result.invalid++;
    }
  }

  return result;
}

// ── Apollo.io Import ──────────────────────────────────────────────────────────

interface ApolloContact {
  id: string;
  first_name: string;
  last_name: string;
  title: string;
  email: string;
  organization_name: string;
  linkedin_url: string;
  website_url: string;
  industry: string;
}

export async function importFromApollo(
  apiKey: string,
  filters: Record<string, unknown>,
  limit = 100,
): Promise<IngestionResult> {
  const result: IngestionResult = { total: 0, imported: 0, duplicates: 0, invalid: 0, errors: [] };

  const response = await fetch('https://api.apollo.io/v1/mixed_people/search', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-Api-Key': apiKey,
    },
    body: JSON.stringify({
      ...filters,
      per_page: Math.min(limit, 100),
      page: 1,
    }),
  });

  if (!response.ok) {
    throw new Error(`Apollo API error: ${response.status} ${await response.text()}`);
  }

  const data = (await response.json()) as { people: ApolloContact[] };
  result.total = data.people.length;

  for (const person of data.people) {
    if (!person.email) { result.invalid++; continue; }

    const email = normalizeEmail(person.email);
    if (!validateEmail(email)) { result.invalid++; continue; }

    try {
      const existing = await prisma.lead.findUnique({ where: { email } });
      if (existing) { result.duplicates++; continue; }

      const lead = await prisma.lead.create({
        data: {
          email,
          firstName: person.first_name,
          lastName: person.last_name,
          company: person.organization_name ?? 'Unknown',
          position: person.title,
          linkedinUrl: person.linkedin_url,
          website: person.website_url,
          industry: person.industry,
          market: 'GLOBAL',
        },
      });

      await scheduleEnrich(lead.id, 'GLOBAL');
      result.imported++;
    } catch (err) {
      result.errors.push(`Failed ${person.email}: ${String(err)}`);
    }
  }

  return result;
}
