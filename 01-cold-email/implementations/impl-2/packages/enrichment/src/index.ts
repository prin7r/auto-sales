import { prisma } from '@engine/db';
import { scheduleWrite } from '@engine/queue';

// ── Types ─────────────────────────────────────────────────────────────────────

export interface EnrichmentResult {
  linkedin?: LinkedInProfile;
  companyResearch?: string;
  websiteContent?: string;
  hunterEmail?: string;
}

interface LinkedInProfile {
  headline?: string;
  summary?: string;
  experience?: string[];
  recentPosts?: string[];
  skills?: string[];
}

// ── Hunter.io — Email finder ──────────────────────────────────────────────────

export async function hunterDomainSearch(domain: string): Promise<string | null> {
  const apiKey = process.env.HUNTER_API_KEY;
  if (!apiKey) return null;

  try {
    const url = new URL('https://api.hunter.io/v2/domain-search');
    url.searchParams.set('domain', domain);
    url.searchParams.set('api_key', apiKey);
    url.searchParams.set('limit', '5');

    const res = await fetch(url.toString());
    if (!res.ok) return null;

    const data = (await res.json()) as { data: { emails: Array<{ value: string; confidence: number }> } };
    const emails = data.data.emails ?? [];
    const best = emails.sort((a, b) => b.confidence - a.confidence)[0];
    return best?.value ?? null;
  } catch {
    return null;
  }
}

// ── Jina.ai — Website reader ──────────────────────────────────────────────────

export async function readWebsite(url: string): Promise<string | null> {
  if (!url) return null;

  try {
    const jinaUrl = `https://r.jina.ai/${encodeURIComponent(url)}`;
    const headers: Record<string, string> = { Accept: 'text/plain' };

    const apiKey = process.env.JINA_API_KEY;
    if (apiKey) headers.Authorization = `Bearer ${apiKey}`;

    const res = await fetch(jinaUrl, { headers, signal: AbortSignal.timeout(15000) });
    if (!res.ok) return null;

    const text = await res.text();
    // Truncate to 2000 chars for prompt efficiency
    return text.slice(0, 2000);
  } catch {
    return null;
  }
}

// ── Perplexity Sonar — Web research ──────────────────────────────────────────

export async function researchCompany(company: string, market: 'RU' | 'GLOBAL'): Promise<string | null> {
  const apiKey = process.env.PERPLEXITY_API_KEY;
  if (!apiKey) return null;

  const query = market === 'RU'
    ? `${company} маркетинговая аналитика проблемы рост 2025 2026`
    : `${company} marketing analytics strategy challenges growth 2025 2026`;

  try {
    const res = await fetch('https://api.perplexity.ai/chat/completions', {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${apiKey}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        model: 'sonar',
        messages: [
          {
            role: 'system',
            content: 'You are a B2B research assistant. Provide 3-5 concrete, specific facts about the company relevant to marketing analytics needs. Be concise.',
          },
          { role: 'user', content: query },
        ],
      }),
      signal: AbortSignal.timeout(20000),
    });

    if (!res.ok) return null;

    const data = (await res.json()) as { choices: Array<{ message: { content: string } }> };
    return data.choices[0]?.message.content ?? null;
  } catch {
    return null;
  }
}

// ── ZeroBounce — Email verification ──────────────────────────────────────────

export async function verifyEmail(email: string): Promise<{
  valid: boolean;
  status: string;
  subStatus: string;
}> {
  const apiKey = process.env.ZEROBOUNCE_API_KEY;
  if (!apiKey) return { valid: true, status: 'unknown', subStatus: '' };

  try {
    const url = new URL('https://api.zerobounce.net/v2/validate');
    url.searchParams.set('api_key', apiKey);
    url.searchParams.set('email', email);

    const res = await fetch(url.toString(), { signal: AbortSignal.timeout(10000) });
    if (!res.ok) return { valid: true, status: 'error', subStatus: '' };

    const data = (await res.json()) as { status: string; sub_status: string };
    const valid = !['invalid', 'abuse', 'do_not_mail', 'spamtrap'].includes(data.status);

    return { valid, status: data.status, subStatus: data.sub_status };
  } catch {
    return { valid: true, status: 'error', subStatus: '' };
  }
}

// ── Main Enrichment Worker ────────────────────────────────────────────────────

export async function enrichLead(leadId: string, market: 'RU' | 'GLOBAL'): Promise<void> {
  const lead = await prisma.lead.findUniqueOrThrow({ where: { id: leadId } });

  await prisma.lead.update({
    where: { id: leadId },
    data: { status: 'ENRICHING' },
  });

  // Run enrichment steps in parallel — never let one failure block others
  const [emailVerification, websiteContent, companyResearch] = await Promise.allSettled([
    verifyEmail(lead.email),
    lead.website ? readWebsite(lead.website) : Promise.resolve(null),
    researchCompany(lead.company, market),
  ]);

  // Email verification result
  const verification = emailVerification.status === 'fulfilled' ? emailVerification.value : { valid: true, status: 'error', subStatus: '' };

  if (!verification.valid) {
    await prisma.lead.update({
      where: { id: leadId },
      data: { status: 'INVALID' },
    });
    return;
  }

  const enrichmentData = {
    verifiedAt: new Date().toISOString(),
    emailStatus: verification.status,
    emailSubStatus: verification.subStatus,
    websiteContent: websiteContent.status === 'fulfilled' ? websiteContent.value : null,
    companyResearch: companyResearch.status === 'fulfilled' ? companyResearch.value : null,
  };

  // Build research context for AI prompt
  const parts: string[] = [];
  if (lead.firstName) parts.push(`Lead: ${lead.firstName} ${lead.lastName ?? ''}, ${lead.position ?? ''} at ${lead.company}`);
  if (companyResearch.status === 'fulfilled' && companyResearch.value) {
    parts.push(`Company Research:\n${companyResearch.value}`);
  }
  if (websiteContent.status === 'fulfilled' && websiteContent.value) {
    parts.push(`Website Content:\n${websiteContent.value}`);
  }

  const researchContext = parts.join('\n\n');

  await prisma.lead.update({
    where: { id: leadId },
    data: {
      status: 'READY',
      enrichment: enrichmentData,
      researchContext,
    },
  });

  // Trigger AI writing next
  await scheduleWrite(leadId, market);
}
