// ============================================================
// HubSpot CRM Client — Global Pipeline CRM Integration
// REST API v3: https://developers.hubspot.com/docs/api/crm
// ============================================================

const BASE_URL = "https://api.hubapi.com";

interface HubSpotContact {
  properties: {
    email: string;
    firstname?: string;
    lastname?: string;
    company?: string;
    jobtitle?: string;
    linkedin?: string;
    // Custom properties for cold email tracking
    cold_email_market?: string;
    cold_email_stage?: string;
    cold_email_intent?: string;
    cold_email_reply_at?: string;
  };
}

interface HubSpotDeal {
  properties: {
    dealname: string;
    pipeline: string;
    dealstage: string;
    amount?: string;
    closedate?: string;
  };
  associations?: {
    contacts: Array<{ id: string; type: string }>;
  };
}

async function hubspotRequest<T>(
  endpoint: string,
  method: string = "GET",
  body?: unknown
): Promise<T> {
  const token = process.env.HUBSPOT_ACCESS_TOKEN!;
  const url = `${BASE_URL}${endpoint}`;

  const response = await fetch(url, {
    method,
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
    },
    body: body ? JSON.stringify(body) : undefined,
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(`HubSpot API error ${response.status}: ${text}`);
  }

  if (method === "DELETE" || response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

export async function createOrUpdateContact(
  email: string,
  properties: Omit<HubSpotContact["properties"], "email">
): Promise<string> {
  // Upsert by email
  const response = await hubspotRequest<{ id: string }>(
    "/crm/v3/objects/contacts",
    "POST",
    {
      properties: { email, ...properties },
    }
  );
  return response.id;
}

export async function updateContactProperty(
  contactId: string,
  property: string,
  value: string
): Promise<void> {
  await hubspotRequest(
    `/crm/v3/objects/contacts/${contactId}`,
    "PATCH",
    { properties: { [property]: value } }
  );
}

export async function createDeal(
  deal: HubSpotDeal,
  contactId: string
): Promise<string> {
  const response = await hubspotRequest<{ id: string }>(
    "/crm/v3/objects/deals",
    "POST",
    {
      properties: deal.properties,
      associations: [
        {
          to: { id: contactId },
          types: [{ associationCategory: "HUBSPOT_DEFINED", associationTypeId: 3 }],
        },
      ],
    }
  );
  return response.id;
}

export async function markContactAsInterested(email: string): Promise<void> {
  try {
    // Find contact by email
    const search = await hubspotRequest<{
      results: Array<{ id: string }>;
    }>("/crm/v3/objects/contacts/search", "POST", {
      filterGroups: [
        {
          filters: [
            { propertyName: "email", operator: "EQ", value: email },
          ],
        },
      ],
      properties: ["email"],
      limit: 1,
    });

    const contact = search.results[0];
    if (!contact) return;

    await updateContactProperty(contact.id, "cold_email_intent", "INTERESTED");
    await updateContactProperty(
      contact.id,
      "cold_email_reply_at",
      new Date().toISOString()
    );
  } catch (err) {
    console.error(`[HUBSPOT] Failed to update contact ${email}: ${err}`);
  }
}
