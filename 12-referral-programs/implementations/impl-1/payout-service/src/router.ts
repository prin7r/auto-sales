/**
 * Payout Router — Routes affiliate payouts to correct payment gateway
 * by affiliate currency and payment method
 *
 * Currency routing:
 *   RUB  → YooKassa (Russian bank card/account)
 *   USD  → Stripe Connect
 *   EUR  → Stripe Connect
 *   other → Wise Platform API
 */

import { stripeConnectPayout } from "./providers/stripe.js";
import { yookassaPayout } from "./providers/yookassa.js";
import { wisePayout } from "./providers/wise.js";
import type { AffiliatePayoutProfile, PayoutRequest, PayoutResult } from "./types.js";

export async function routePayout(
  affiliate: AffiliatePayoutProfile,
  request: PayoutRequest
): Promise<PayoutResult> {
  const { currency } = request;

  console.log(`[payout-router] Routing payout for affiliate ${affiliate.id}: ` +
    `${currency} ${request.amount} via ${detectGateway(affiliate, currency)}`);

  switch (currency) {
    case "RUB":
      // Russian affiliates → YooKassa
      return yookassaPayout(affiliate, request);

    case "USD":
    case "EUR":
      // Global affiliates → Stripe Connect
      return stripeConnectPayout(affiliate, request);

    default:
      // Other currencies → Wise
      return wisePayout(affiliate, request);
  }
}

function detectGateway(affiliate: AffiliatePayoutProfile, currency: string): string {
  if (currency === "RUB") return "yookassa";
  if (currency === "USD" || currency === "EUR") return "stripe_connect";
  return "wise";
}

// Validate payout before routing
export function validatePayoutRequest(
  affiliate: AffiliatePayoutProfile,
  request: PayoutRequest
): { valid: boolean; error?: string } {
  if (request.amount <= 0) {
    return { valid: false, error: "Amount must be positive" };
  }

  if (!request.idempotencyKey) {
    return { valid: false, error: "idempotencyKey is required to prevent duplicate payouts" };
  }

  if (affiliate.status !== "ACTIVE") {
    return { valid: false, error: `Affiliate status is ${affiliate.status} — only ACTIVE affiliates can receive payouts` };
  }

  // Currency-specific validation
  if (request.currency === "RUB" && !affiliate.yookassaCardNumber) {
    return { valid: false, error: "Russian affiliate missing YooKassa card number" };
  }

  if ((request.currency === "USD" || request.currency === "EUR") && !affiliate.stripeAccountId) {
    return { valid: false, error: "Global affiliate missing Stripe Connect account" };
  }

  if (!["RUB", "USD", "EUR"].includes(request.currency) && !affiliate.wiseRecipientId) {
    return { valid: false, error: `Affiliate missing Wise recipient ID for currency ${request.currency}` };
  }

  return { valid: true };
}
