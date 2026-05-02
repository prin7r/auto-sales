#!/usr/bin/env bash
# ============================================================
# seed-test-affiliates.sh — Create test affiliates in FirstPromoter
# Creates 2 test affiliates: 1 Russian (RUB), 1 global (USD)
# Verifies they appear in the correct CRM after Make.com processing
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

create_affiliate() {
    local email="$1"
    local first_name="$2"
    local last_name="$3"
    local country="$4"
    local currency="$5"

    echo ""
    info "Creating affiliate: $first_name $last_name ($email) — $country/$currency"

    local response
    response=$(curl -s -w "\n%{http_code}" \
        -X POST "https://firstpromoter.com/api/v1/affiliates/create" \
        -H "x-api-key: $FIRSTPROMOTER_API_KEY" \
        -H "Content-Type: application/json" \
        -d "{
            \"email\": \"$email\",
            \"first_name\": \"$first_name\",
            \"last_name\": \"$last_name\",
            \"profile\": {
                \"country\": \"$country\",
                \"payout_currency\": \"$currency\",
                \"company_name\": \"Test Company $country\"
            },
            \"campaign_id\": \"${FIRSTPROMOTER_CAMPAIGN_ID:-}\"
        }")

    local http_code
    http_code=$(echo "$response" | tail -1)
    local body
    body=$(echo "$response" | head -n -1)

    if [[ "$http_code" == "200" || "$http_code" == "201" ]]; then
        local affiliate_id
        affiliate_id=$(echo "$body" | jq -r '.id' 2>/dev/null || echo "?")
        local ref_id
        ref_id=$(echo "$body" | jq -r '.default_ref_id' 2>/dev/null || echo "?")

        ok "Affiliate created:"
        info "  ID: $affiliate_id"
        info "  Ref code: $ref_id"
        info "  Referral URL: https://yourproduct.com?fpr=$ref_id"
        echo "$affiliate_id"
    elif [[ "$http_code" == "422" ]]; then
        local error_msg
        error_msg=$(echo "$body" | jq -r '.errors // .message // "Unknown error"' 2>/dev/null)
        warn "Affiliate may already exist or validation failed: $error_msg"
        echo ""
    else
        err "Failed to create affiliate: HTTP $http_code"
        info "Response: $body"
        echo ""
    fi
}

verify_crm() {
    local crm="$1"
    local email="$2"
    local wait_seconds="${3:-15}"

    echo ""
    info "Waiting ${wait_seconds}s for Make.com to process webhook and create CRM contact..."
    sleep "$wait_seconds"

    case "$crm" in
        hubspot)
            info "Checking HubSpot for: $email"
            local response
            response=$(curl -s \
                -H "Authorization: Bearer $HUBSPOT_ACCESS_TOKEN" \
                "https://api.hubapi.com/crm/v3/objects/contacts/search" \
                -X POST \
                -H "Content-Type: application/json" \
                -d "{\"filterGroups\":[{\"filters\":[{\"propertyName\":\"email\",\"operator\":\"EQ\",\"value\":\"$email\"}]}]}")

            local count
            count=$(echo "$response" | jq '.total' 2>/dev/null || echo "0")
            if [[ "$count" -gt 0 ]]; then
                ok "HubSpot: contact found for $email"
                local contact_id
                contact_id=$(echo "$response" | jq -r '.results[0].id' 2>/dev/null)
                info "  HubSpot contact ID: $contact_id"
                info "  View: https://app.hubspot.com/contacts/${HUBSPOT_PORTAL_ID}/contact/$contact_id"
            else
                warn "HubSpot: no contact found for $email yet"
                info "  Check Make.com scenario execution history"
            fi
            ;;
        amocrm)
            info "Checking amoCRM for: $email"
            local response
            response=$(curl -s \
                -H "Authorization: Bearer $AMOCRM_ACCESS_TOKEN" \
                "https://$AMOCRM_SUBDOMAIN.amocrm.ru/api/v4/contacts?query=$email")

            local count
            count=$(echo "$response" | jq '._embedded.contacts | length' 2>/dev/null || echo "0")
            if [[ "$count" -gt 0 ]]; then
                ok "amoCRM: contact found for $email"
                local contact_id
                contact_id=$(echo "$response" | jq -r '._embedded.contacts[0].id' 2>/dev/null)
                info "  amoCRM contact ID: $contact_id"
                info "  View: https://$AMOCRM_SUBDOMAIN.amocrm.ru/contacts/detail/$contact_id"
            else
                warn "amoCRM: no contact found for $email yet"
                info "  Check Make.com scenario execution history"
            fi
            ;;
    esac
}

# -------------------------------------------------------
# Main
# -------------------------------------------------------
header "Creating Test Affiliates — FirstPromoter + Make.com"

echo ""
echo "This script creates 2 test affiliates:"
echo "  1. Russian affiliate (RU/RUB) → should appear in amoCRM + Telegram"
echo "  2. Global affiliate (US/USD)  → should appear in HubSpot + Email"
echo ""
read -rp "Proceed? [y/N]: " confirm
if [[ "$confirm" != "y" && "$confirm" != "Y" ]]; then
    echo "Aborted."
    exit 0
fi

# Create RU test affiliate
header "Creating Russian Test Affiliate"
RU_EMAIL="${TEST_AFFILIATE_EMAIL_RU:-test.partner.ru@example.com}"
create_affiliate \
    "$RU_EMAIL" \
    "Иван" \
    "Тестовый" \
    "RU" \
    "RUB"

# Create global test affiliate
header "Creating Global Test Affiliate"
GLOBAL_EMAIL="${TEST_AFFILIATE_EMAIL_GLOBAL:-test.partner.global@example.com}"
create_affiliate \
    "$GLOBAL_EMAIL" \
    "John" \
    "TestPartner" \
    "US" \
    "USD"

# Verify CRM entries
header "Verifying CRM Integration (15s delay for Make.com)"
verify_crm "amocrm" "$RU_EMAIL" 15
verify_crm "hubspot" "$GLOBAL_EMAIL" 5

echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo "Test affiliate creation complete."
echo ""
echo "To clean up test affiliates:"
echo "  1. FirstPromoter → Affiliates → search '$RU_EMAIL' → delete"
echo "  2. FirstPromoter → Affiliates → search '$GLOBAL_EMAIL' → delete"
echo "  3. amoCRM → Contacts → delete Иван Тестовый"
echo "  4. HubSpot → Contacts → delete John TestPartner"
echo ""
echo "Full flow test (optional next step):"
echo "  1. Copy referral link from FirstPromoter for each test affiliate"
echo "  2. Visit: https://yourproduct.com?fpr=[ref_code]"
echo "  3. Complete signup form (use a different email)"
echo "  4. Verify Scenario 2 fires: check HubSpot/amoCRM for new lead"
echo "  5. Check Slack #affiliates for conversion alert"
