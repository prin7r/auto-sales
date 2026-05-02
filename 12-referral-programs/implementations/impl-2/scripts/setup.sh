#!/usr/bin/env bash
# ============================================================
# setup.sh — Implementation 2: FirstPromoter + Make.com + Multi-CRM
# Interactive setup wizard for configuring all integrations
# ============================================================
set -euo pipefail

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
IMPL_DIR="$(dirname "$SCRIPT_DIR")"
ENV_FILE="$IMPL_DIR/.env"
ENV_EXAMPLE="$IMPL_DIR/.env.example"

# -------------------------------------------------------
header() {
    echo -e "\n${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}  $1${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
}

ok() { echo -e "${GREEN}✓${NC} $1"; }
warn() { echo -e "${YELLOW}⚠${NC}  $1"; }
err() { echo -e "${RED}✗${NC} $1"; }
info() { echo -e "  $1"; }

check_deps() {
    header "Checking dependencies"
    local missing=0

    for cmd in curl jq base64; do
        if command -v "$cmd" &>/dev/null; then
            ok "$cmd found"
        else
            err "$cmd not found — install it first"
            missing=$((missing + 1))
        fi
    done

    if [[ $missing -gt 0 ]]; then
        echo ""
        err "Missing $missing required tool(s). Install them and retry."
        exit 1
    fi
}

init_env() {
    header "Initializing .env file"
    if [[ -f "$ENV_FILE" ]]; then
        warn ".env already exists at $ENV_FILE"
        read -rp "Overwrite? [y/N]: " overwrite
        if [[ "$overwrite" != "y" && "$overwrite" != "Y" ]]; then
            info "Keeping existing .env"
            return
        fi
    fi
    cp "$ENV_EXAMPLE" "$ENV_FILE"
    ok "Created .env from .env.example"
    info "Edit $ENV_FILE with your credentials before proceeding"
}

load_env() {
    if [[ ! -f "$ENV_FILE" ]]; then
        err ".env not found. Run: $0 init"
        exit 1
    fi
    # shellcheck disable=SC1090
    set -a; source "$ENV_FILE"; set +a
    ok "Loaded .env"
}

# -------------------------------------------------------
# PHASE 1: Validate FirstPromoter credentials
# -------------------------------------------------------
validate_firstpromoter() {
    header "Phase 1: Validating FirstPromoter API"

    if [[ -z "${FIRSTPROMOTER_API_KEY:-}" ]]; then
        err "FIRSTPROMOTER_API_KEY not set in .env"
        return 1
    fi

    echo "  Calling FirstPromoter API..."
    local response
    response=$(curl -s -w "\n%{http_code}" \
        -H "x-api-key: $FIRSTPROMOTER_API_KEY" \
        "https://firstpromoter.com/api/v1/affiliates/list?limit=1")

    local http_code
    http_code=$(echo "$response" | tail -1)
    local body
    body=$(echo "$response" | head -n -1)

    if [[ "$http_code" == "200" ]]; then
        ok "FirstPromoter API key valid"
        local count
        count=$(echo "$body" | jq 'length' 2>/dev/null || echo "?")
        info "Affiliates in system: $count"
    else
        err "FirstPromoter API returned HTTP $http_code"
        info "Response: $body"
        return 1
    fi
}

# -------------------------------------------------------
# PHASE 2: Validate Make.com connection
# -------------------------------------------------------
validate_make() {
    header "Phase 2: Validating Make.com API"

    if [[ -z "${MAKE_API_TOKEN:-}" ]]; then
        err "MAKE_API_TOKEN not set in .env"
        return 1
    fi

    local region="${MAKE_REGION:-eu1}"
    local response
    response=$(curl -s -w "\n%{http_code}" \
        -H "Authorization: Token $MAKE_API_TOKEN" \
        "https://api.make.com/api/v2/users/me")

    local http_code
    http_code=$(echo "$response" | tail -1)
    local body
    body=$(echo "$response" | head -n -1)

    if [[ "$http_code" == "200" ]]; then
        local email
        email=$(echo "$body" | jq -r '.email' 2>/dev/null || echo "?")
        ok "Make.com API valid — logged in as: $email"
    else
        err "Make.com API returned HTTP $http_code"
        info "Response: $body"
        return 1
    fi
}

# -------------------------------------------------------
# PHASE 3: Validate HubSpot connection
# -------------------------------------------------------
validate_hubspot() {
    header "Phase 3: Validating HubSpot API"

    if [[ -z "${HUBSPOT_ACCESS_TOKEN:-}" ]]; then
        err "HUBSPOT_ACCESS_TOKEN not set in .env"
        return 1
    fi

    local response
    response=$(curl -s -w "\n%{http_code}" \
        -H "Authorization: Bearer $HUBSPOT_ACCESS_TOKEN" \
        "https://api.hubapi.com/crm/v3/objects/contacts?limit=1")

    local http_code
    http_code=$(echo "$response" | tail -1)
    local body
    body=$(echo "$response" | head -n -1)

    if [[ "$http_code" == "200" ]]; then
        ok "HubSpot API valid"
        local total
        total=$(echo "$body" | jq '.total' 2>/dev/null || echo "?")
        info "Total contacts: $total"
    else
        err "HubSpot API returned HTTP $http_code"
        info "Response: $body"
        return 1
    fi
}

# -------------------------------------------------------
# PHASE 4: Validate amoCRM connection
# -------------------------------------------------------
validate_amocrm() {
    header "Phase 4: Validating amoCRM API"

    if [[ -z "${AMOCRM_SUBDOMAIN:-}" || -z "${AMOCRM_ACCESS_TOKEN:-}" ]]; then
        err "AMOCRM_SUBDOMAIN or AMOCRM_ACCESS_TOKEN not set in .env"
        return 1
    fi

    local response
    response=$(curl -s -w "\n%{http_code}" \
        -H "Authorization: Bearer $AMOCRM_ACCESS_TOKEN" \
        "https://$AMOCRM_SUBDOMAIN.amocrm.ru/api/v4/account")

    local http_code
    http_code=$(echo "$response" | tail -1)
    local body
    body=$(echo "$response" | head -n -1)

    if [[ "$http_code" == "200" ]]; then
        local name
        name=$(echo "$body" | jq -r '.name' 2>/dev/null || echo "?")
        ok "amoCRM API valid — account: $name"
    elif [[ "$http_code" == "401" ]]; then
        err "amoCRM token expired — need to refresh. See .env for refresh token."
        info "Run: scripts/refresh-amocrm-token.sh"
        return 1
    else
        err "amoCRM API returned HTTP $http_code"
        info "Response: $body"
        return 1
    fi
}

# -------------------------------------------------------
# PHASE 5: Validate YooKassa credentials
# -------------------------------------------------------
validate_yookassa() {
    header "Phase 5: Validating YooKassa API"

    if [[ -z "${YOOKASSA_SHOP_ID:-}" || -z "${YOOKASSA_SECRET_KEY:-}" ]]; then
        err "YOOKASSA_SHOP_ID or YOOKASSA_SECRET_KEY not set in .env"
        return 1
    fi

    # Generate Basic auth
    local auth
    auth=$(echo -n "$YOOKASSA_SHOP_ID:$YOOKASSA_SECRET_KEY" | base64)

    local response
    response=$(curl -s -w "\n%{http_code}" \
        -H "Authorization: Basic $auth" \
        "https://api.yookassa.ru/v3/me")

    local http_code
    http_code=$(echo "$response" | tail -1)
    local body
    body=$(echo "$response" | head -n -1)

    if [[ "$http_code" == "200" ]]; then
        ok "YooKassa API valid"
        local payout_enabled
        payout_enabled=$(echo "$body" | jq -r '.payout_balance | .value' 2>/dev/null || echo "?")
        info "Payout balance: $payout_enabled RUB"

        # Check if payout API is enabled
        local can_payout
        can_payout=$(echo "$body" | jq -r '.can_do_payouts // false' 2>/dev/null || echo "false")
        if [[ "$can_payout" == "true" ]]; then
            ok "Payout API is enabled"
        else
            warn "Payout API may not be enabled — contact YooKassa support to request access"
        fi
    elif [[ "$http_code" == "401" ]]; then
        err "YooKassa: invalid credentials (shop_id or secret_key)"
        return 1
    else
        err "YooKassa API returned HTTP $http_code"
        info "Response: $body"
        return 1
    fi
}

# -------------------------------------------------------
# PHASE 6: Validate Telegram Bot
# -------------------------------------------------------
validate_telegram() {
    header "Phase 6: Validating Telegram Bot"

    if [[ -z "${TELEGRAM_BOT_TOKEN:-}" ]]; then
        err "TELEGRAM_BOT_TOKEN not set in .env"
        return 1
    fi

    local response
    response=$(curl -s -w "\n%{http_code}" \
        "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/getMe")

    local http_code
    http_code=$(echo "$response" | tail -1)
    local body
    body=$(echo "$response" | head -n -1)

    if [[ "$http_code" == "200" ]]; then
        local bot_name
        bot_name=$(echo "$body" | jq -r '.result.username' 2>/dev/null || echo "?")
        ok "Telegram Bot valid — @$bot_name"

        # Check channel access
        if [[ -n "${TELEGRAM_PARTNER_CHANNEL_ID:-}" ]]; then
            local chat_response
            chat_response=$(curl -s \
                "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/getChat?chat_id=$TELEGRAM_PARTNER_CHANNEL_ID")
            local chat_ok
            chat_ok=$(echo "$chat_response" | jq -r '.ok' 2>/dev/null || echo "false")
            if [[ "$chat_ok" == "true" ]]; then
                local chat_title
                chat_title=$(echo "$chat_response" | jq -r '.result.title' 2>/dev/null || echo "?")
                ok "Bot has access to channel: $chat_title"
            else
                warn "Bot cannot access channel $TELEGRAM_PARTNER_CHANNEL_ID — add bot as admin to the channel"
            fi
        fi
    else
        err "Telegram Bot token invalid — HTTP $http_code"
        return 1
    fi
}

# -------------------------------------------------------
# PHASE 7: Validate Slack webhook
# -------------------------------------------------------
validate_slack() {
    header "Phase 7: Validating Slack Webhook"

    if [[ -z "${SLACK_WEBHOOK_URL:-}" ]]; then
        err "SLACK_WEBHOOK_URL not set in .env"
        return 1
    fi

    local response
    response=$(curl -s -o /dev/null -w "%{http_code}" \
        -X POST "$SLACK_WEBHOOK_URL" \
        -H "Content-Type: application/json" \
        -d '{"text": "✅ Setup validation: Slack webhook is working (Implementation 2: FirstPromoter + Make.com)"}')

    if [[ "$response" == "200" ]]; then
        ok "Slack webhook valid — test message sent to $SLACK_AFFILIATES_CHANNEL"
    else
        err "Slack webhook returned HTTP $response"
        return 1
    fi
}

# -------------------------------------------------------
# Print webhook setup instructions
# -------------------------------------------------------
print_webhook_instructions() {
    header "Webhook Configuration Required"

    echo ""
    info "After importing Make.com scenarios, set these webhook URLs in FirstPromoter:"
    echo ""
    info "1. FirstPromoter → Settings → Webhooks → Add Webhook"
    echo ""
    info "   Event: affiliate.created"
    info "   URL:   ${MAKE_WEBHOOK_AFFILIATE_CREATED:-[Get from Make.com Scenario 1 after import]}"
    echo ""
    info "   Event: conversion.created"
    info "   URL:   ${MAKE_WEBHOOK_CONVERSION_CREATED:-[Get from Make.com Scenario 2 after import]}"
    echo ""
    info "   Event: payout.approved"
    info "   URL:   ${MAKE_WEBHOOK_PAYOUT_APPROVED:-[Get from Make.com Scenario 3 after import]}"
    echo ""
    warn "Make.com scenarios must be imported and ACTIVE before setting webhook URLs."
}

# -------------------------------------------------------
# Summary
# -------------------------------------------------------
print_summary() {
    header "Setup Complete"
    echo ""
    ok "All integrations validated. Next steps:"
    echo ""
    info "1. Import Make.com scenarios:"
    info "   make-scenarios/scenario-1-affiliate-routing.json"
    info "   make-scenarios/scenario-2-conversion-lead.json"
    info "   make-scenarios/scenario-3-ru-payout.json"
    echo ""
    info "2. Set webhook URLs in FirstPromoter (see above)"
    echo ""
    info "3. Create HubSpot custom properties:"
    info "   Import: crm-schemas/hubspot-properties.json"
    echo ""
    info "4. Create amoCRM custom fields:"
    info "   Reference: crm-schemas/amocrm-schema.json"
    echo ""
    info "5. Run test affiliate creation:"
    info "   bash scripts/seed-test-affiliates.sh"
    echo ""
    info "6. Run YooKassa payout test:"
    info "   bash scripts/test-yookassa-payout.sh"
    echo ""
}

# -------------------------------------------------------
# Main
# -------------------------------------------------------
case "${1:-validate}" in
    init)
        check_deps
        init_env
        ;;
    validate)
        check_deps
        load_env
        local_errors=0

        validate_firstpromoter || local_errors=$((local_errors + 1))
        validate_make || local_errors=$((local_errors + 1))
        validate_hubspot || local_errors=$((local_errors + 1))
        validate_amocrm || local_errors=$((local_errors + 1))
        validate_yookassa || local_errors=$((local_errors + 1))
        validate_telegram || local_errors=$((local_errors + 1))
        validate_slack || local_errors=$((local_errors + 1))

        echo ""
        if [[ $local_errors -eq 0 ]]; then
            ok "All ${GREEN}7 integrations${NC} validated successfully"
            print_webhook_instructions
            print_summary
        else
            err "$local_errors integration(s) failed. Fix errors above and retry."
            exit 1
        fi
        ;;
    webhooks)
        load_env
        print_webhook_instructions
        ;;
    help|--help|-h)
        echo "Usage: $0 [command]"
        echo ""
        echo "Commands:"
        echo "  init      Create .env from .env.example"
        echo "  validate  Validate all integrations (default)"
        echo "  webhooks  Print webhook configuration instructions"
        echo "  help      Show this help"
        ;;
    *)
        err "Unknown command: $1"
        echo "Run: $0 help"
        exit 1
        ;;
esac
