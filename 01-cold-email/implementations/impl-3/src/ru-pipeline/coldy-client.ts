// ============================================================
// Coldy.ai API Client — Russian Email Sending Platform
// Native Yandex/Mail.ru warmup pool
// ============================================================

const BASE_URL = process.env.COLDY_API_URL || "https://api.coldy.ai/v1";

interface ColdyLead {
  email: string;
  first_name?: string;
  last_name?: string;
  company?: string;
  position?: string;
  custom_fields?: Record<string, string>;
}

interface ColdyCampaignStats {
  campaign_id: string;
  total_sent: number;
  total_opened: number;
  total_replied: number;
  total_bounced: number;
  open_rate: number;
  reply_rate: number;
  bounce_rate: number;
}

interface ColdyReply {
  id: string;
  lead_email: string;
  campaign_id: string;
  reply_text: string;
  received_at: string;
  thread_id: string;
}

async function coldyRequest<T>(
  endpoint: string,
  method: string = "GET",
  body?: unknown
): Promise<T> {
  const apiKey = process.env.COLDY_API_KEY!;
  const url = `${BASE_URL}${endpoint}`;

  const response = await fetch(url, {
    method,
    headers: {
      Authorization: `Bearer ${apiKey}`,
      "Content-Type": "application/json",
    },
    body: body ? JSON.stringify(body) : undefined,
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(`Coldy API error ${response.status}: ${text}`);
  }

  return response.json() as Promise<T>;
}

export async function addLeadToCampaign(
  campaignId: string,
  lead: ColdyLead,
  emailSubject: string,
  emailBody: string
): Promise<{ lead_id: string; status: string }> {
  return coldyRequest("/leads", "POST", {
    campaign_id: campaignId,
    email: lead.email,
    first_name: lead.first_name,
    last_name: lead.last_name,
    company: lead.company,
    position: lead.position,
    custom_variables: {
      ...lead.custom_fields,
      email_subject: emailSubject,
      email_body: emailBody,
    },
  });
}

export async function getCampaignStats(
  campaignId: string
): Promise<ColdyCampaignStats> {
  return coldyRequest(`/campaigns/${campaignId}/stats`);
}

export async function getNewReplies(
  campaignId: string,
  since?: Date
): Promise<ColdyReply[]> {
  const params = since
    ? `?since=${since.toISOString()}`
    : "";
  return coldyRequest(`/campaigns/${campaignId}/replies${params}`);
}

export async function pauseLead(
  campaignId: string,
  email: string
): Promise<void> {
  await coldyRequest("/leads/pause", "POST", {
    campaign_id: campaignId,
    email,
  });
}

export async function unsubscribeLead(
  campaignId: string,
  email: string
): Promise<void> {
  await coldyRequest("/leads/unsubscribe", "POST", {
    campaign_id: campaignId,
    email,
  });
}

export async function bulkAddLeads(
  campaignId: string,
  leads: Array<ColdyLead & { subject: string; body: string }>
): Promise<{ imported: number; failed: number; errors: string[] }> {
  return coldyRequest("/leads/bulk", "POST", {
    campaign_id: campaignId,
    leads: leads.map((l) => ({
      email: l.email,
      first_name: l.first_name,
      last_name: l.last_name,
      company: l.company,
      position: l.position,
      custom_variables: {
        email_subject: l.subject,
        email_body: l.body,
      },
    })),
  });
}
