#!/usr/bin/env bash
# ============================================================
# test-yookassa-payout.sh — End-to-end YooKassa payout test
# Tests the YooKassa Payout API directly (bypasses Make.com)
# Use YooKassa test cards: https://yookassa.ru/developers/payment-acceptance/testing-and-going-live/testing
# ============================================================
set -euo pipefail

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="$(dirname "$SCRIPT_DIR")/.env"

if [[ ! -f "$ENV_FILE" ]]; then
    echo -e "${RED}✗${NC} .env not found. Run setup.sh init first."
    exit 1
fi

set -a; source "$ENV_FILE"; set +a

ok() { echo -e "${GREEN}✓${NC} $1"; }
warn() { echo -e "${YELLOW}⚠${NC}  $1"; }
err() { echo -e "${RED}✗${NC} $1"; }
info() { echo "  $1"; }

header() {
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}  $1${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
}

# -------------------------------------------------------
header "YooKassa Payout API Test"
# -------------------------------------------------------

# Validate credentials
if [[ -z "${YOOKASSA_SHOP_ID:-}" || -z "${YOOKASSA_SECRET_KEY:-}" ]]; then
    err "YOOKASSA_SHOP_ID or YOOKASSA_SECRET_KEY not set in .env"
    exit 1
fi

# Generate auth
AUTH=$(echo -n "$YOOKASSA_SHOP_ID:$YOOKASSA_SECRET_KEY" | base64)

# Test parameters
TEST_AMOUNT="${1:-100.00}"  # Default: 100 RUB (safe test amount)
TEST_CARD="${TEST_YOOKASSA_CARD:-5536913995509034}"  # YooKassa test card
IDEMPOTENCY_KEY="test-payout-$(date +%s)"

echo ""
echo "Test parameters:"
info "Shop ID:          $YOOKASSA_SHOP_ID"
info "Amount:           ₽$TEST_AMOUNT"
info "Test card:        $TEST_CARD"
info "Idempotency key:  $IDEMPOTENCY_KEY"
echo ""

# YooKassa test mode: use shop ID prefix 000 or check if it's a test account
if [[ "$YOOKASSA_SHOP_ID" == "000"* ]]; then
    warn "Using YooKassa TEST account — no real money will be transferred"
else
    warn "This appears to be a LIVE YooKassa account"
    echo ""
    read -rp "Send real payout of ₽$TEST_AMOUNT? Type 'YES' to confirm: " confirm
    if [[ "$confirm" != "YES" ]]; then
        echo "Aborted. Use a YooKassa test account for safe testing."
        echo "Test account setup: https://yookassa.ru/developers/payment-acceptance/testing-and-going-live/testing"
        exit 0
    fi
fi

echo ""
echo "Sending payout request to YooKassa..."

RESPONSE=$(curl -s -w "\n%{http_code}" \
    -X POST "https://api.yookassa.ru/v3/payouts" \
    -H "Authorization: Basic $AUTH" \
    -H "Content-Type: application/json" \
    -H "Idempotence-Key: $IDEMPOTENCY_KEY" \
    -d "{
        \"amount\": {
            \"value\": \"$TEST_AMOUNT\",
            \"currency\": \"RUB\"
        },
        \"payout_destination_data\": {
            \"type\": \"bank_card\",
            \"card\": {
                \"number\": \"$TEST_CARD\"
            }
        },
        \"description\": \"Test payout — Implementation 2 validation $(date '+%Y-%m-%d %H:%M')\",
        \"metadata\": {
            \"test\": true,
            \"idempotency_key\": \"$IDEMPOTENCY_KEY\"
        }
    }")

HTTP_CODE=$(echo "$RESPONSE" | tail -1)
BODY=$(echo "$RESPONSE" | head -n -1)

echo ""
echo "HTTP Status: $HTTP_CODE"

case "$HTTP_CODE" in
    200|201)
        STATUS=$(echo "$BODY" | jq -r '.status' 2>/dev/null || echo "?")
        PAYOUT_ID=$(echo "$BODY" | jq -r '.id' 2>/dev/null || echo "?")
        DESCRIPTION=$(echo "$BODY" | jq -r '.description' 2>/dev/null || echo "?")

        ok "YooKassa payout created successfully!"
        info ""
        info "Payout ID: $PAYOUT_ID"
        info "Status:    $STATUS"
        info "Amount:    ₽$TEST_AMOUNT"
        info "Card:      ****$(echo "$TEST_CARD" | tail -c 5)"

        case "$STATUS" in
            succeeded)
                ok "Payout status: SUCCEEDED — funds transferred"
                ;;
            pending)
                ok "Payout status: PENDING — in processing (check dashboard in 5-10 minutes)"
                ;;
            canceled)
                REASON=$(echo "$BODY" | jq -r '.cancellation_details.reason' 2>/dev/null || echo "?")
                err "Payout status: CANCELED — reason: $REASON"
                ;;
        esac

        echo ""
        info "Full response:"
        echo "$BODY" | jq '.' 2>/dev/null || echo "$BODY"
        ;;
    401)
        err "Authentication failed — check YOOKASSA_SHOP_ID and YOOKASSA_SECRET_KEY"
        echo "$BODY" | jq '.' 2>/dev/null || echo "$BODY"
        ;;
    403)
        err "Payout API not enabled — contact YooKassa support to enable payouts for your account"
        info "Submit request: https://yookassa.ru/my/settings/payments"
        echo "$BODY" | jq '.' 2>/dev/null || echo "$BODY"
        ;;
    422)
        err "Invalid request parameters:"
        echo "$BODY" | jq '.' 2>/dev/null || echo "$BODY"
        ;;
    429)
        err "Rate limited — wait a few seconds and retry"
        ;;
    *)
        err "Unexpected HTTP $HTTP_CODE:"
        echo "$BODY" | jq '.' 2>/dev/null || echo "$BODY"
        ;;
esac

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "YooKassa Test Cards:"
echo "  5536913995509034 — Visa, always succeeds"
echo "  4111111111111111 — Mastercard, always succeeds"
echo "  5555555555554444 — Mastercard, always declined"
echo ""
echo "Usage: $0 [amount_in_rub]"
echo "  Example: $0 500.00"
echo ""
echo "YooKassa payout docs:"
echo "  https://yookassa.ru/developers/payouts/making-payouts"
echo ""
echo "Check dashboard:"
echo "  https://yookassa.ru/my/payouts"
