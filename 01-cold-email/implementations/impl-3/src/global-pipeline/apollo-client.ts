// ============================================================
// Apollo.io API Client — Global B2B Lead Database
// API v1: https://apolloio.github.io/apollo-api-docs/
// ============================================================

const BASE_URL = process.env.APOLLO_API_URL || "https://api.apollo.io/v1";

export interface ApolloContact {
  id: string;
  first_name: string;
  last_name: string;
  title: string;
  email: string;
  organization_name: string;
  linkedin_url?: string;
  website_url?: string;
  industry?: string;
  city?: string;
  country?: string;
  organization_employee_count?: number;
}

export interface ApolloPeopleSearchParams {
  person_titles?: string[];
  organization_num_employees_ranges?: string[];  // e.g. ["51,200", "201,500"]
  person_locations?: string[];
  contact_email_status?: string[];               // ["verified", "guessed"]
  page?: number;
  per_page?: number;
}

async function apolloRequest<T>(
  endpoint: string,
  method: string = "POST",
  body?: unknown
): Promise<T> {
  const apiKey = process.env.APOLLO_API_KEY!;
  const url = `${BASE_URL}${endpoint}`;

  const response = await fetch(url, {
    method,
    headers: {
      "Content-Type": "application/json",
      "X-Api-Key": apiKey,
    },
    body: body ? JSON.stringify(body) : undefined,
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(`Apollo API error ${response.status}: ${text}`);
  }

  return response.json() as Promise<T>;
}

export async function searchPeople(
  params: ApolloPeopleSearchParams
): Promise<{ people: ApolloContact[]; total_entries: number }> {
  return apolloRequest("/mixed_people/search", "POST", {
    person_titles: params.person_titles,
    organization_num_employees_ranges: params.organization_num_employees_ranges,
    person_locations: params.person_locations,
    contact_email_status: params.contact_email_status ?? ["verified"],
    page: params.page ?? 1,
    per_page: Math.min(params.per_page ?? 100, 100),
  });
}

export async function enrichPerson(
  email: string
): Promise<{ person: ApolloContact | null }> {
  return apolloRequest("/people/match", "POST", {
    email,
    reveal_personal_emails: false,
  });
}
