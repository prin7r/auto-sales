// ============================================================
// Instantly.ai API Client — Global Email Sending Platform
// 4.2M inbox warmup network for Gmail/Outlook deliverability
// ============================================================

const BASE_URL =
  process.env.INSTANTLY_API_URL || "https://api.instantly.ai/api/v1";

interface InstantlyLead {
  email: string;
  first_name?: string;
  last_name?: string;
  company_name?: string;
  personalization?: string;
  website?: string;
  phone?: string;
  custom_variables?: Record<string, string>;
}

interface InstantlyReply {
  id: string;
  lead_email: string;
  campaign_id: string;
  reply_body: string;
  from_name: string;
  timestamp: string;
}

interface InstantlyCampaignStats {
  campaign_id: string;
  campaign_name: string;
  total_leads: number;
  contacted_count: number;
  open_count: number;
  reply_count: number;
  bounce_count: number;
  unsubscribe_count: number;
}

async function instantlyRequest<T>(
  endpoint: string,
  method: string = "GET",
  body?: unknown
): Promise<T> {
  const apiKey = process.env.INSTANTLY_API_KEY!;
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
    throw new Error(`Instantly error ${response.status}: ${text}`);
  }

  return response.json() as Promise<T>;
}

export async function addLeadToCampaign(
  campaignId: string,
  lead: InstantlyLead
): Promise<{ status: string; lead_id?: string }> {
  return instantlyRequest("/lead", "POST", {
    campaign_id: campaignId,
    email: lead.email,
    first_name: lead.first_name,
    last_name: lead.last_name,
    company_name: lead.company_name,
    personalization: lead.personalization,
    website: lead.website,
    phone: lead.phone,
    custom_variables: lead.custom_variables,
  });
}

export async function bulkAddLeads(
  campaignId: string,
  leads: InstantlyLead[]
): Promise<{ total_new_leads: number; duplicate_count: number }> {
  return instantlyRequest("/lead/add/bulk", "POST", {
    campaign_id: campaignId,
    leads: leads.map((l) => ({
      email: l.email,
      first_name: l.first_name,
      last_name: l.last_name,
      company_name: l.company_name,
      personalization: l.personalization,
      custom_variables: l.custom_variables,
    })),
  });
}

export async function getCampaignStats(
  campaignId: string
): Promise<InstantlyCampaignStats> {
  return instantlyRequest(`/analytics/campaign/summary?campaign_id=${campaignId}`);
}

export async function getNewReplies(
  campaignId: string,
  limit: number = 100
): Promise<InstantlyReply[]> {
  const response = await instantlyRequest<{ items: InstantlyReply[] }>(
    `/reply/list?campaign_id=${campaignId}&limit=${limit}&reply_status=unread`
  );
  return response.items || [];
}

export async function markReplyRead(replyId: string): Promise<void> {
  await instantlyRequest("/reply/update", "POST", {
    reply_id: replyId,
    status: "read",
  });
}

export async function pauseLeadInCampaign(
  campaignId: string,
  email: string
): Promise<void> {
  await instantlyRequest("/lead/pause", "POST", {
    campaign_id: campaignId,
    email,
  });
}

export async function unsubscribeLead(email: string): Promise<void> {
  await instantlyRequest("/lead/unsubscribe", "POST", { email });
}

export async function getAllCampaigns(): Promise<
  Array<{ id: string; name: string; status: string }>
> {
  const response = await instantlyRequest<{
    campaigns: Array<{ id: string; name: string; status: string }>;
  }>("/campaign/list");
  return response.campaigns || [];
}
