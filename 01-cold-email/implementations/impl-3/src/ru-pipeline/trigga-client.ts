// ============================================================
// Trigga.ru API Client — Russian B2B Lead Database
// Provides INN-based company data + decision-maker contacts
// API docs: https://api.trigga.ru/docs
// ============================================================

const BASE_URL = process.env.TRIGGA_API_URL || "https://api.trigga.ru/v1";

interface TriggaContact {
  inn: string;
  company: string;
  okved: string;
  revenue_rub?: number;
  contact_name: string;
  contact_position: string;
  contact_email: string;
  contact_phone?: string;
  city?: string;
  employees_count?: number;
}

interface TriggaSearchParams {
  okved_codes?: string[];    // e.g. ["73.11", "73.20", "63.11"]
  city?: string[];
  min_revenue_rub?: number;
  min_company_age_years?: number;
  limit?: number;
  page?: number;
}

async function triggaRequest<T>(
  endpoint: string,
  method: string = "GET",
  body?: unknown
): Promise<T> {
  const apiKey = process.env.TRIGGA_API_KEY!;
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
    throw new Error(`Trigga API error ${response.status}: ${text}`);
  }

  return response.json() as Promise<T>;
}

export async function searchContacts(
  params: TriggaSearchParams
): Promise<TriggaContact[]> {
  const response = await triggaRequest<{ contacts: TriggaContact[]; total: number }>(
    "/contacts/search",
    "POST",
    {
      okved: params.okved_codes,
      city: params.city,
      revenue_from: params.min_revenue_rub,
      company_age_from: params.min_company_age_years,
      limit: params.limit ?? 100,
      page: params.page ?? 1,
    }
  );
  return response.contacts;
}

export async function getContactByInn(inn: string): Promise<TriggaContact | null> {
  try {
    return await triggaRequest<TriggaContact>(`/contacts/inn/${inn}`);
  } catch {
    return null;
  }
}

export async function verifyEmail(
  email: string
): Promise<{ valid: boolean; score: number }> {
  return triggaRequest(`/email/verify?email=${encodeURIComponent(email)}`);
}
