// ============================================================
// ZeroBounce API Client — Email Verification
// ============================================================

const BASE_URL = "https://api.zerobounce.net/v2";

export type ZeroBounceStatus =
  | "valid"
  | "invalid"
  | "catch-all"
  | "unknown"
  | "spamtrap"
  | "abuse"
  | "do_not_mail";

export interface ZeroBounceResult {
  email: string;
  status: ZeroBounceStatus;
  sub_status: string;
  free_email: boolean;
  did_you_mean: string | null;
  account: string | null;
  domain: string | null;
  domain_age_days: string | null;
  smtp_provider: string | null;
  mx_found: string;
  mx_record: string | null;
  firstname: string | null;
  lastname: string | null;
}

export async function verifyEmail(email: string): Promise<ZeroBounceResult> {
  const apiKey = process.env.ZEROBOUNCE_API_KEY!;
  const url = new URL(`${BASE_URL}/validate`);
  url.searchParams.set("api_key", apiKey);
  url.searchParams.set("email", email);
  url.searchParams.set("ip_address", "");

  const response = await fetch(url.toString());
  if (!response.ok) {
    throw new Error(`ZeroBounce error: ${response.status} ${response.statusText}`);
  }

  return response.json() as Promise<ZeroBounceResult>;
}

export async function verifyBatch(
  emails: string[]
): Promise<ZeroBounceResult[]> {
  // ZeroBounce batch: up to 100 emails per call
  const chunks = chunkArray(emails, 100);
  const results: ZeroBounceResult[] = [];

  for (const chunk of chunks) {
    const apiKey = process.env.ZEROBOUNCE_API_KEY!;
    const body = {
      api_key: apiKey,
      email_batch: chunk.map((email) => ({ email_address: email })),
    };

    const response = await fetch(`${BASE_URL}/validatebatch`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });

    if (!response.ok) {
      throw new Error(
        `ZeroBounce batch error: ${response.status} ${response.statusText}`
      );
    }

    const data = await response.json() as { email_batch: ZeroBounceResult[] };
    results.push(...data.email_batch);
  }

  return results;
}

export function isDeliverable(result: ZeroBounceResult): boolean {
  return result.status === "valid" || result.status === "catch-all";
}

function chunkArray<T>(array: T[], size: number): T[][] {
  const chunks: T[][] = [];
  for (let i = 0; i < array.length; i += size) {
    chunks.push(array.slice(i, i + size));
  }
  return chunks;
}
