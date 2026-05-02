/**
 * YooKassa Payout Provider
 * Handles Russian RUB affiliate payouts via YooKassa Payout API
 *
 * Requirements:
 * - Russian legal entity (ИП or ООО) required
 * - YooKassa merchant account with payout capability
 * - Affiliate card number collected during onboarding
 *
 * API docs: https://yookassa.ru/developers/payouts/making-payouts
 */

import { createHmac, randomUUID } from "crypto";
import type { AffiliatePayoutProfile, PayoutRequest, PayoutResult, YooKassaPayoutPayload } from "../types.js";

const YOOKASSA_SHOP_ID = process.env.YOOKASSA_SHOP_ID ?? "";
const YOOKASSA_SECRET_KEY = process.env.YOOKASSA_SECRET_KEY ?? "";
const YOOKASSA_PAYOUT_API_URL = process.env.YOOKASSA_PAYOUT_API_URL ?? "https://api.yookassa.ru/v3/payouts";
const MIN_AMOUNT_RUB = parseFloat(process.env.MIN_PAYOUT_AMOUNT_RUB ?? "3000");

function buildAuthHeader(): string {
  const credentials = Buffer.from(`${YOOKASSA_SHOP_ID}:${YOOKASSA_SECRET_KEY}`).toString("base64");
  return `Basic ${credentials}`;
}

export async function yookassaPayout(
  affiliate: AffiliatePayoutProfile,
  request: PayoutRequest
): Promise<PayoutResult> {
  const processedAt = new Date().toISOString();

  if (!affiliate.yookassaCardNumber) {
    return {
      success: false,
      gateway: "yookassa",
      amount: request.amount,
      currency: "RUB",
      error: "No YooKassa card/account number for affiliate",
      processedAt,
    };
  }

  if (request.amount < MIN_AMOUNT_RUB) {
    return {
      success: false,
      gateway: "yookassa",
      amount: request.amount,
      currency: "RUB",
      error: `Amount ₽${request.amount} below minimum ₽${MIN_AMOUNT_RUB}`,
      processedAt,
    };
  }

  const idempotencyKey = request.idempotencyKey || randomUUID();

  const payload: YooKassaPayoutPayload = {
    amount: {
      value: request.amount.toFixed(2),
      currency: "RUB",
    },
    payout_destination_data: {
      type: "bank_card",
      card: {
        number: affiliate.yookassaCardNumber,
      },
    },
    description: request.description ?? `Реферальная комиссия — ${affiliate.email}`,
    metadata: {
      affiliate_id: affiliate.id,
      idempotency_key: idempotencyKey,
    },
  };

  const response = await fetch(YOOKASSA_PAYOUT_API_URL, {
    method: "POST",
    headers: {
      "Authorization": buildAuthHeader(),
      "Content-Type": "application/json",
      "Idempotence-Key": idempotencyKey,
    },
    body: JSON.stringify(payload),
  });

  const responseData = await response.json() as Record<string, unknown>;

  if (!response.ok) {
    const errorCode = responseData.code as string ?? "unknown";
    const errorMessage = responseData.description as string ?? response.statusText;
    return {
      success: false,
      gateway: "yookassa",
      amount: request.amount,
      currency: "RUB",
      error: `YooKassa error ${errorCode}: ${errorMessage}`,
      processedAt,
    };
  }

  const payoutId = responseData.id as string;
  const status = responseData.status as string;

  return {
    success: true,
    gateway: "yookassa",
    gatewayPayoutId: payoutId,
    gatewayStatus: status, // succeeded | pending | canceled
    amount: request.amount,
    currency: "RUB",
    processedAt,
  };
}

// Verify YooKassa webhook signature (HMAC-SHA256)
export function verifyYookassaWebhook(
  rawBody: string,
  signature: string,
  secretKey: string = YOOKASSA_SECRET_KEY
): boolean {
  const computed = createHmac("sha256", secretKey)
    .update(rawBody, "utf-8")
    .digest("hex");
  return computed === signature;
}

// Get payout status from YooKassa
export async function getPayoutStatus(payoutId: string): Promise<{ status: string; paid: boolean }> {
  const response = await fetch(`${YOOKASSA_PAYOUT_API_URL}/${payoutId}`, {
    headers: {
      "Authorization": buildAuthHeader(),
    },
  });

  if (!response.ok) {
    throw new Error(`YooKassa get payout failed: HTTP ${response.status}`);
  }

  const data = await response.json() as Record<string, unknown>;
  return {
    status: data.status as string,
    paid: data.paid as boolean,
  };
}
