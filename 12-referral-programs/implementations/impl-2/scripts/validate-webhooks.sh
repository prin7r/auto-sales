#!/usr/bin/env bash
# ============================================================
# validate-webhooks.sh — Verify all Make.com webhook endpoints are reachable
# Tests each scenario webhook URL responds correctly to a probe request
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

# shellcheck disable=SC1090
set -a; source "$ENV_FILE"; set +a

ok() { echo -e "${GREEN}✓${NC} $1"; }
warn() { echo -e "${YELLOW}⚠${NC}  $1"; }
err() { echo -e "${RED}✗${NC} $1"; }

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}  Validating Make.com Webhook Endpoints${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

test_webhook() {
    local name="$1"
    local url="$2"
    local payload="$3"

    if [[ -z "$url" || "$url" == *"REPLACE"* || "$url" == *"make.com}"* ]]; then
        warn "$name: URL not configured in .env"
        return
    fi

    echo ""
    echo "Testing: $name"
    echo "  URL: $url"

    local response
    response=$(curl -s -o /dev/null -w "%{http_code}" \
        -X POST "$url" \
        -H "Content-Type: application/json" \
        -d "$payload" \
        --max-time 10)

    case "$response" in
        200|202|204)
            ok "$name responded with HTTP $response"
            ;;
        404)
            err "$name: 404 Not Found — scenario may be inactive or URL wrong"
            ;;
        429)
            warn "$name: 429 Rate Limited — scenario is alive but throttled"
            ;;
        *)
            warn "$name: HTTP $response — check Make.com scenario status"
            ;;
    esac
}

# Test Scenario 1: New Affiliate
test_webhook \
    "Scenario 1 (New Affiliate → Dual CRM)" \
    "${MAKE_WEBHOOK_AFFILIATE_CREATED:-}" \
    '{"event":"affiliate.created","data":{"id":"test-probe-001","email":"probe@test.com"}}'

# Test Scenario 2: Conversion
test_webhook \
    "Scenario 2 (Conversion → Lead)" \
    "${MAKE_WEBHOOK_CONVERSION_CREATED:-}" \
    '{"event":"conversion.created","data":{"id":"test-probe-002","affiliate_id":"test-aff-001"}}'

# Test Scenario 3: Payout
test_webhook \
    "Scenario 3 (RU Payout → YooKassa)" \
    "${MAKE_WEBHOOK_PAYOUT_APPROVED:-}" \
    '{"event":"payout.approved","data":{"id":"test-probe-003","affiliate_id":"test-aff-001","amount":5000}}'

echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo "Notes:"
echo "  • Make.com scenarios must be ACTIVE (green toggle) to receive webhooks"
echo "  • If scenarios are inactive, HTTP 404 is returned"
echo "  • Probe payloads are rejected by Make.com filter modules — no CRM entries created"
echo "  • FirstPromoter webhook URL must match exactly (including https://)"
echo ""
echo "To check execution history: Make.com → Scenarios → [name] → History"
