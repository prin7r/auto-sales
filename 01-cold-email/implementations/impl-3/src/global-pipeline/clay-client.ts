// ============================================================
// Clay.com Webhook Receiver — Global Lead Enrichment
// Clay pushes enriched leads via webhook when table row is updated
// Configure webhook in Clay: Settings → Integrations → Webhooks
// ============================================================

export interface ClayEnrichedLead {
  email: string;
  first_name?: string;
  last_name?: string;
  company?: string;
  company_domain?: string;
  position?: string;
  linkedin_url?: string;
  // Clay Claygent AI research fields
  icebreaker?: string;          // Personalized opening line from website/LinkedIn
  company_pain?: string;        // Inferred pain point relevant to analytics
  trigger_event?: string;       // Recent event: hiring, funding, product launch
  relevant_stat?: string;       // Specific metric or achievement
  // Clay waterfall verification fields
  email_valid?: boolean;
  zerobounce_score?: number;    // 1-10, use >= 6
  hunter_confidence?: number;   // 0-100
}

/**
 * Validates that a Clay webhook payload has minimum required fields.
 * Use this in the /webhooks/clay endpoint.
 */
export function validateClayPayload(
  payload: Record<string, unknown>
): ClayEnrichedLead | null {
  if (!payload.email || typeof payload.email !== "string") {
    return null;
  }

  return {
    email: String(payload.email).trim().toLowerCase(),
    first_name: payload.first_name ? String(payload.first_name) : undefined,
    last_name: payload.last_name ? String(payload.last_name) : undefined,
    company: payload.company ? String(payload.company) : undefined,
    company_domain: payload.company_domain ? String(payload.company_domain) : undefined,
    position: payload.position ? String(payload.position) : undefined,
    linkedin_url: payload.linkedin_url ? String(payload.linkedin_url) : undefined,
    icebreaker: payload.icebreaker ? String(payload.icebreaker) : undefined,
    company_pain: payload.company_pain ? String(payload.company_pain) : undefined,
    trigger_event: payload.trigger_event ? String(payload.trigger_event) : undefined,
    relevant_stat: payload.relevant_stat ? String(payload.relevant_stat) : undefined,
    email_valid: payload.email_valid !== false,
    zerobounce_score: payload.zerobounce_score
      ? Number(payload.zerobounce_score)
      : undefined,
    hunter_confidence: payload.hunter_confidence
      ? Number(payload.hunter_confidence)
      : undefined,
  };
}

/**
 * Check if a Clay-enriched lead passes quality threshold for outreach.
 * Minimum: valid email + at least one research field present.
 */
export function isLeadQualified(lead: ClayEnrichedLead): boolean {
  if (lead.email_valid === false) return false;
  if (lead.zerobounce_score !== undefined && lead.zerobounce_score < 6) return false;

  // Must have at least one personalization field
  const hasPersonalization =
    !!lead.icebreaker || !!lead.company_pain || !!lead.trigger_event;

  return hasPersonalization;
}
