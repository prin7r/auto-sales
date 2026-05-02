/**
 * Wise Platform API Provider
 * Handles international affiliate payouts (non-USD/EUR, non-RUB)
 *
 * API docs: https://docs.wise.com/api-docs/features/payouts
 */

import type { AffiliatePayoutProfile, PayoutRequest, PayoutResult } from "../types.js";

const WISE_API_TOKEN = process.env.WISE_API_TOKEN ?? "";
const WISE_PROFILE_ID = process.env.WISE_PROFILE_ID ?? "";
const WISE_API_URL = process.env.WISE_API_URL ?? "https://api.transferwise.com";

interface WiseQuote {
  id: string;
  sourceCurrency: string;
  targetCurrency: string;
  sourceAmount: number;
  targetAmount: number;
  rate: number;
  expirationTime: string;
}

interface WiseTransfer {
  id: number;
  status: string;
  reference: string;
}

async function wiseRequest<T>(method: string, path: string, body?: unknown): Promise<T> {
  const response = await fetch(`${WISE_API_URL}${path}`, {
    method,
    headers: {
      "Authorization": `Bearer ${WISE_API_TOKEN}`,
      "Content-Type": "application/json",
    },
    ...(body && { body: JSON.stringify(body) }),
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(`Wise API error ${response.status}: ${errorText}`);
  }

  return response.json() as Promise<T>;
}

async function createQuote(
  sourceCurrency: string,
  targetCurrency: string,
  targetAmount: number
): Promise<WiseQuote> {
  return wiseRequest<WiseQuote>("POST", `/v3/profiles/${WISE_PROFILE_ID}/quotes`, {
    sourceCurrency,
    targetCurrency,
    targetAmount,
    targetAccount: null, // will be set on transfer
    payOut: "BALANCE",
  });
}

async function createTransfer(
  quoteId: string,
  targetAccountId: number,
  reference: string,
  idempotencyKey: string
): Promise<WiseTransfer> {
  return wiseRequest<WiseTransfer>("POST", "/v1/transfers", {
    targetAccount: targetAccountId,
    quoteUuid: quoteId,
    customerTransactionId: idempotencyKey,
    details: {
      reference,
      transferPurpose: "BUSINESS_PAYMENT",
    },
  });
}

async function fundTransfer(transferId: number): Promise<{ status: string }> {
  return wiseRequest<{ status: string }>(
    "POST",
    `/v3/profiles/${WISE_PROFILE_ID}/transfers/${transferId}/payments`,
    { type: "BALANCE" }
  );
}

export async function wisePayout(
  affiliate: AffiliatePayoutProfile,
  request: PayoutRequest
): Promise<PayoutResult> {
  const processedAt = new Date().toISOString();

  if (!affiliate.wiseRecipientId) {
    return {
      success: false,
      gateway: "wise",
      amount: request.amount,
      currency: request.currency,
      error: "No Wise recipient ID for affiliate",
      processedAt,
    };
  }

  // Step 1: Create quote (USD → target currency)
  const quote = await createQuote("USD", request.currency, request.amount);

  // Step 2: Create transfer
  const reference = `Referral commission ${affiliate.id}`;
  const transfer = await createTransfer(
    quote.id,
    parseInt(affiliate.wiseRecipientId),
    reference,
    request.idempotencyKey
  );

  // Step 3: Fund transfer from Wise balance
  const funding = await fundTransfer(transfer.id);

  const success = funding.status === "COMPLETED" || funding.status === "PROCESSING";

  return {
    success,
    gateway: "wise",
    gatewayPayoutId: String(transfer.id),
    gatewayStatus: funding.status,
    amount: request.amount,
    currency: request.currency,
    processedAt,
  };
}

// Create Wise recipient account for new affiliate
export async function createWiseRecipient(
  affiliate: AffiliatePayoutProfile,
  bankDetails: Record<string, unknown>
): Promise<number> {
  const response = await wiseRequest<{ id: number }>("POST", `/v1/accounts`, {
    currency: affiliate.currency,
    type: "sort_code", // or iban, routing_number, etc.
    profile: parseInt(WISE_PROFILE_ID),
    accountHolderName: `${affiliate.email}`,
    details: bankDetails,
  });
  return response.id;
}
