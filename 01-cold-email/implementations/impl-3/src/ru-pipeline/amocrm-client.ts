// ============================================================
// AmoCRM API Client — Russian CRM Integration
// REST API v4: https://www.amocrm.ru/developers/content/crm_platform/api-reference
// ============================================================

const BASE_URL = `https://${process.env.AMOCRM_DOMAIN}/api/v4`;

interface AmoCRMLead {
  id?: number;
  name: string;
  status_id?: number;
  responsible_user_id?: number;
  custom_fields_values?: Array<{
    field_id: number;
    values: Array<{ value: string | number }>;
  }>;
  _embedded?: {
    contacts?: AmoCRMContact[];
  };
}

interface AmoCRMContact {
  id?: number;
  name: string;
  first_name?: string;
  last_name?: string;
  custom_fields_values?: Array<{
    field_id: number;
    field_code?: string;
    values: Array<{ value: string; enum_code?: string }>;
  }>;
}

let accessToken = process.env.AMOCRM_ACCESS_TOKEN || "";
let refreshToken = process.env.AMOCRM_REFRESH_TOKEN || "";

async function amocrmRequest<T>(
  endpoint: string,
  method: string = "GET",
  body?: unknown
): Promise<T> {
  const url = `${BASE_URL}${endpoint}`;

  const response = await fetch(url, {
    method,
    headers: {
      Authorization: `Bearer ${accessToken}`,
      "Content-Type": "application/json",
    },
    body: body ? JSON.stringify(body) : undefined,
  });

  // Handle token expiry
  if (response.status === 401) {
    await refreshAccessToken();
    return amocrmRequest<T>(endpoint, method, body);
  }

  if (!response.ok) {
    const text = await response.text();
    throw new Error(`AmoCRM API error ${response.status}: ${text}`);
  }

  return response.json() as Promise<T>;
}

async function refreshAccessToken(): Promise<void> {
  const domain = process.env.AMOCRM_DOMAIN!;
  const response = await fetch(`https://${domain}/oauth2/access_token`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      client_id: process.env.AMOCRM_CLIENT_ID,
      client_secret: process.env.AMOCRM_CLIENT_SECRET,
      grant_type: "refresh_token",
      refresh_token: refreshToken,
      redirect_uri: process.env.AMOCRM_REDIRECT_URI,
    }),
  });

  if (!response.ok) {
    throw new Error(`AmoCRM token refresh failed: ${await response.text()}`);
  }

  const data = (await response.json()) as {
    access_token: string;
    refresh_token: string;
  };
  accessToken = data.access_token;
  refreshToken = data.refresh_token;
}

export async function createContact(contact: AmoCRMContact): Promise<number> {
  const response = await amocrmRequest<{ _embedded: { contacts: Array<{ id: number }> } }>(
    "/contacts",
    "POST",
    { _embedded: { contacts: [contact] } }
  );
  const created = response._embedded.contacts[0];
  if (!created?.id) throw new Error("AmoCRM contact creation failed");
  return created.id;
}

export async function createDeal(deal: AmoCRMLead): Promise<number> {
  const response = await amocrmRequest<{ _embedded: { leads: Array<{ id: number }> } }>(
    "/leads",
    "POST",
    { _embedded: { leads: [deal] } }
  );
  const created = response._embedded.leads[0];
  if (!created?.id) throw new Error("AmoCRM deal creation failed");
  return created.id;
}

export async function updateDealStatus(
  dealId: number,
  statusId: number
): Promise<void> {
  await amocrmRequest(`/leads/${dealId}`, "PATCH", { status_id: statusId });
}

export async function addNote(
  entityType: "leads" | "contacts",
  entityId: number,
  text: string
): Promise<void> {
  await amocrmRequest(`/${entityType}/notes`, "POST", {
    _embedded: {
      notes: [
        {
          entity_id: entityId,
          note_type: "common",
          params: { text },
        },
      ],
    },
  });
}
