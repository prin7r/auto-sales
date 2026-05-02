/**
 * Stripe Connect Payout Provider
 * Handles global USD/EUR affiliate payouts via Stripe Connect
 */

import Stripe from "stripe";
import type { AffiliatePayoutProfile, PayoutRequest, PayoutResult, StripePayoutPayload } from "../types.js";

const stripe = new Stripe(process.env.STRIPE_SECRET_KEY ?? "", {
  apiVersion: "2025-03-31.basil",
});

const MIN_AMOUNT_USD = parseFloat(process.env.MIN_PAYOUT_AMOUNT_USD ?? "50");

export async function stripeConnectPayout(
  affiliate: AffiliatePayoutProfile,
  request: PayoutRequest
): Promise<PayoutResult> {
  const processedAt = new Date().toISOString();

  if (!affiliate.stripeAccountId) {
    return {
      success: false,
      gateway: "stripe_connect",
      amount: request.amount,
      currency: request.currency,
      error: "No Stripe Connect account ID for affiliate",
      processedAt,
    };
  }

  // Check minimum payout threshold
  if (request.currency === "USD" && request.amount < MIN_AMOUNT_USD) {
    return {
      success: false,
      gateway: "stripe_connect",
      amount: request.amount,
      currency: request.currency,
      error: `Amount $${request.amount} below minimum $${MIN_AMOUNT_USD}`,
      processedAt,
    };
  }

  const payload: StripePayoutPayload = {
    amount: Math.round(request.amount * 100), // Convert to cents
    currency: request.currency.toLowerCase(),
    destination: affiliate.stripeAccountId,
    description: request.description ?? `Referral commission - ${affiliate.email}`,
  };

  const transfer = await stripe.transfers.create({
    amount: payload.amount,
    currency: payload.currency,
    destination: payload.destination,
    description: payload.description,
    metadata: {
      affiliate_id: affiliate.id,
      idempotency_key: request.idempotencyKey,
    },
  }, {
    idempotencyKey: request.idempotencyKey,
  });

  return {
    success: transfer.id !== null,
    gateway: "stripe_connect",
    gatewayPayoutId: transfer.id,
    gatewayStatus: "succeeded", // Stripe transfers are immediate
    amount: request.amount,
    currency: request.currency,
    processedAt,
  };
}

// Create Stripe Connect onboarding link for new affiliates
export async function createConnectOnboardingLink(
  affiliateId: string,
  email: string,
  returnUrl: string,
  refreshUrl: string
): Promise<{ accountId: string; onboardingUrl: string }> {
  // Create Stripe Connect Express account
  const account = await stripe.accounts.create({
    type: "express",
    email,
    capabilities: {
      transfers: { requested: true },
    },
    metadata: { affiliate_id: affiliateId },
  });

  // Generate onboarding link
  const link = await stripe.accountLinks.create({
    account: account.id,
    refresh_url: refreshUrl,
    return_url: returnUrl,
    type: "account_onboarding",
  });

  return {
    accountId: account.id,
    onboardingUrl: link.url,
  };
}

// Check affiliate's Stripe Connect account status
export async function checkConnectAccountStatus(
  stripeAccountId: string
): Promise<{ ready: boolean; detailsSubmitted: boolean; chargesEnabled: boolean }> {
  const account = await stripe.accounts.retrieve(stripeAccountId);
  return {
    ready: account.details_submitted && account.charges_enabled,
    detailsSubmitted: account.details_submitted,
    chargesEnabled: account.charges_enabled,
  };
}
