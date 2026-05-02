/**
 * Refferq Payout Router Integration
 * Called from Refferq's payout API route to trigger the payout service
 */

const PAYOUT_SERVICE_URL = process.env.PAYOUT_SERVICE_URL ?? "http://localhost:3001";
const REFFERQ_WEBHOOK_SECRET = process.env.REFFERQ_WEBHOOK_SECRET ?? "";
import { createHmac } from "crypto";

interface AffiliatePayoutProfile {
  id: string;
  email: string;
  currency: string;
  country: string;
  status: "PENDING" | "ACTIVE" | "SUSPENDED" | "CHURNED";
  stripeAccountId?: string;
  yookassaCardNumber?: string;
  wiseRecipientId?: string;
}

interface PayoutRequest {
  affiliateId: string;
  amount: number;
  currency: string;
  description?: string;
  idempotencyKey: string;
}

interface PayoutResult {
  success: boolean;
  gateway: string;
  gatewayPayoutId?: string;
  gatewayStatus?: string;
  amount: number;
  currency: string;
  error?: string;
  processedAt: string;
}

function signRequest(body: string): string {
  const hmac = createHmac("sha256", REFFERQ_WEBHOOK_SECRET);
  return `sha256=${hmac.update(body).digest("hex")}`;
}

export async function triggerPayout(
  affiliate: AffiliatePayoutProfile,
  request: PayoutRequest
): Promise<PayoutResult> {
  const payload = JSON.stringify({ affiliate, request });
  const signature = signRequest(payload);

  const response = await fetch(`${PAYOUT_SERVICE_URL}/payout`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "x-refferq-signature": signature,
    },
    body: payload,
  });

  const result = await response.json() as PayoutResult;

  if (!response.ok) {
    throw new Error(`Payout service error: ${result.error ?? response.statusText}`);
  }

  return result;
}
