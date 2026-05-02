/**
 * Payout Service — Type Definitions
 */

export type PayoutCurrency = "RUB" | "USD" | "EUR" | string;
export type PayoutGateway = "stripe_connect" | "yookassa" | "wise" | "manual";

export interface AffiliatePayoutProfile {
  id: string;
  email: string;
  currency: PayoutCurrency;
  country: string;
  status: "PENDING" | "ACTIVE" | "SUSPENDED" | "CHURNED";
  stripeAccountId?: string;
  yookassaCardNumber?: string;
  wiseRecipientId?: string;
  paymentMethod?: PayoutGateway;
}

export interface PayoutRequest {
  affiliateId: string;
  amount: number;             // in affiliate's currency
  currency: PayoutCurrency;
  description?: string;
  idempotencyKey: string;     // prevent duplicate payouts
}

export interface PayoutResult {
  success: boolean;
  gateway: PayoutGateway;
  gatewayPayoutId?: string;
  gatewayStatus?: string;
  amount: number;
  currency: PayoutCurrency;
  error?: string;
  processedAt: string;
}

export interface StripePayoutPayload {
  amount: number;             // cents
  currency: string;           // lowercase
  destination: string;        // Stripe Connect account ID
  description?: string;
}

export interface YooKassaPayoutPayload {
  amount: {
    value: string;            // "1000.00"
    currency: "RUB";
  };
  payout_destination_data: {
    type: "bank_card";
    card: {
      number: string;
    };
  };
  description?: string;
  metadata?: Record<string, string>;
}

export interface WiseTransferPayload {
  targetAccount: number;      // Wise recipient account ID
  quoteUuid: string;          // pre-created quote
  customerTransactionId: string;
  details?: {
    reference?: string;
    transferPurpose?: string;
  };
}
