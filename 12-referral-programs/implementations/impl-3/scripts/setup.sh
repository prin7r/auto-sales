#!/usr/bin/env bash
# =============================================================================
# Referral impl-3 Setup Script
# n8n + YooKassa + amoCRM + Telegram Partner Channel
# Run: bash scripts/setup.sh
# =============================================================================

set -euo pipefail

BOLD='\033[1m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

print_step() {
  echo -e "\n${BOLD}${BLUE}Step $1: $2${NC}"
  echo "────────────────────────────────────────"
}

print_ok() { echo -e "${GREEN}✓ $1${NC}"; }
print_warn() { echo -e "${YELLOW}⚠ $1${NC}"; }
print_error() { echo -e "${RED}✗ $1${NC}"; }

echo ""
echo -e "${BOLD}╔══════════════════════════════════════════╗${NC}"
echo -e "${BOLD}║  Referral impl-3 Setup                   ║${NC}"
echo -e "${BOLD}║  n8n + YooKassa + amoCRM + Telegram       ║${NC}"
echo -e "${BOLD}╚══════════════════════════════════════════╝${NC}"

# ─── Pre-flight ─────────────────────────────────────────────────────────────

print_step 0 "Pre-flight Checks"

# Check Docker
if ! command -v docker &>/dev/null; then
  print_error "Docker not found. Install: https://docs.docker.com/get-docker/"
  exit 1
fi
print_ok "Docker found: $(docker --version | cut -d' ' -f3)"

# Check docker compose
if ! docker compose version &>/dev/null 2>&1; then
  print_error "docker compose not found. Install Docker Desktop or docker-compose-plugin."
  exit 1
fi
print_ok "docker compose found"

# Setup .env
if [ ! -f ".env" ]; then
  if [ -f ".env.example" ]; then
    cp .env.example .env
    print_warn ".env created from .env.example"
    echo ""
    echo "REQUIRED: Fill in your values in .env before continuing!"
    echo "  nano .env"
    echo ""
    read -p "Press Enter when .env is configured..." </dev/tty
  else
    print_error ".env.example not found"
    exit 1
  fi
else
  print_ok ".env exists"
fi

source .env 2>/dev/null || true

# ─── Validate critical env vars ─────────────────────────────────────────────

print_step 1 "Validating Configuration"

MISSING=()

{ [ -z "${POSTGRES_PASSWORD:-}" ] || [ "${POSTGRES_PASSWORD}" = "change-this-strong-password" ]; } && MISSING+=("POSTGRES_PASSWORD")
{ [ -z "${N8N_ENCRYPTION_KEY:-}" ] || [ "${N8N_ENCRYPTION_KEY}" = "change-this-to-32-random-characters-exactly" ]; } && MISSING+=("N8N_ENCRYPTION_KEY")
[ -z "${TELEGRAM_BOT_TOKEN:-}" ] && MISSING+=("TELEGRAM_BOT_TOKEN")
[ -z "${TELEGRAM_PARTNERS_CHANNEL_ID:-}" ] && MISSING+=("TELEGRAM_PARTNERS_CHANNEL_ID")
[ -z "${AMOCRM_ACCESS_TOKEN:-}" ] && MISSING+=("AMOCRM_ACCESS_TOKEN")
[ -z "${YOOKASSA_SHOP_ID:-}" ] && MISSING+=("YOOKASSA_SHOP_ID")
[ -z "${YOOKASSA_SECRET_KEY:-}" ] && MISSING+=("YOOKASSA_SECRET_KEY")

if [ ${#MISSING[@]} -gt 0 ]; then
  print_error "Missing required env vars:"
  for var in "${MISSING[@]}"; do
    echo "  - $var"
  done
  echo ""
  echo "Edit .env and fill in all required values."
  exit 1
fi

print_ok "All required env vars present"

# Check YooKassa is in test mode for safety
if [ "${YOOKASSA_TEST_MODE:-1}" = "1" ]; then
  print_warn "YooKassa is in TEST MODE (YOOKASSA_TEST_MODE=1). Payouts won't be real."
  print_warn "Set YOOKASSA_TEST_MODE=0 only after testing end-to-end."
else
  echo -e "${RED}⚠ PRODUCTION MODE: Real YooKassa payouts enabled!${NC}"
fi

# ─── Start Services ──────────────────────────────────────────────────────────

print_step 2 "Starting Docker Services"

echo "Starting PostgreSQL and n8n..."
docker compose up -d postgres n8n landing

# Wait for postgres
echo "Waiting for PostgreSQL..."
RETRIES=30
while ! docker exec referral_postgres pg_isready -U "${POSTGRES_USER:-postgres}" -d "${POSTGRES_DB:-referral}" &>/dev/null; do
  RETRIES=$((RETRIES - 1))
  if [ $RETRIES -eq 0 ]; then
    print_error "PostgreSQL failed to start"
    docker compose logs postgres
    exit 1
  fi
  sleep 1
done
print_ok "PostgreSQL is ready"

# ─── Apply Schema ────────────────────────────────────────────────────────────

print_step 3 "Applying Database Schema"

if docker exec -i referral_postgres psql -U "${POSTGRES_USER:-postgres}" -d "${POSTGRES_DB:-referral}" < schemas/database.sql 2>&1 | grep -q "ERROR"; then
  print_warn "Schema may have partial errors (OK if re-running setup)"
else
  print_ok "Schema applied"
fi

# Verify tables
TABLE_COUNT=$(docker exec referral_postgres psql -U "${POSTGRES_USER:-postgres}" -d "${POSTGRES_DB:-referral}" -t -c "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public' AND table_type = 'BASE TABLE';" | tr -d ' \n')
print_ok "Database has ${TABLE_COUNT} tables"

# ─── n8n Status ──────────────────────────────────────────────────────────────

print_step 4 "n8n Workflow Import Instructions"

echo ""
echo "n8n is running at: http://localhost:5678"
echo ""
echo "Import workflows in this order:"
echo "  1. n8n UI → Workflows → Import from File"
echo ""
echo "  Order to import:"
echo "  ┌──────────────────────────────────────────────────────────────┐"
echo "  │ File                                  │ Webhook Path         │"
echo "  ├──────────────────────────────────────────────────────────────┤"
echo "  │ n8n-workflows/wf-1-partner-onboarding │ /partner-signup      │"
echo "  │ n8n-workflows/wf-2-referral-tracking   │ /referral-conversion │"
echo "  │ n8n-workflows/wf-3-reward-fulfillment  │ /amocrm-deal-closed  │"
echo "  │ n8n-workflows/wf-4-monthly-leaderboard │ (scheduled)          │"
echo "  └──────────────────────────────────────────────────────────────┘"
echo ""
echo "Create n8n credentials (Settings → Credentials → New):"
echo "  • PostgreSQL Referral: host=postgres, db=referral, user/pass from .env"
echo "  • Telegram Bot: paste TELEGRAM_BOT_TOKEN"
echo "  • HTTP Header Auth (amoCRM): Bearer \$AMOCRM_ACCESS_TOKEN"
echo "  • HTTP Basic Auth (YooKassa): \$YOOKASSA_SHOP_ID / \$YOOKASSA_SECRET_KEY"

# ─── amoCRM Webhook Setup ────────────────────────────────────────────────────

print_step 5 "amoCRM Webhook Configuration"

N8N_BASE="${N8N_WEBHOOK_BASE_URL:-http://localhost:5678}"

echo ""
echo "Configure amoCRM webhook for WF-3 (deal closed):"
echo ""
echo "  amoCRM → Settings → Integrations → Webhooks → Add webhook:"
echo "  URL: ${N8N_BASE}/webhook/amocrm-deal-closed"
echo "  Events: ☑ Deals: Status Changed"
echo ""
echo "  When a deal moves to 'Closed Won' status, n8n will automatically:"
echo "  1. Look up the referral partner"
echo "  2. Calculate commission"
echo "  3. Trigger YooKassa payout"
echo "  4. Send Telegram notification to partner"

# ─── Landing Page ────────────────────────────────────────────────────────────

print_step 6 "Landing Page"

echo ""
echo "Landing page is running at: http://localhost:8080"
echo ""
echo "IMPORTANT: Update the webhook URL in landing-page/submit.js:"
echo "  const WEBHOOK_URL = '${N8N_BASE}/webhook/partner-signup';"
echo ""
echo "For production: deploy landing-page/ to your domain"
echo "  DNS: partner.yourcompany.ru → this server"

# ─── Website Integration ─────────────────────────────────────────────────────

print_step 7 "Website Tracking Integration"

echo ""
echo "Add this JavaScript to your main website (all pages):"
echo ""
cat << 'SCRIPT'
<!-- Referral tracking: add to <head> of all pages -->
<script>
(function() {
  var ref = new URLSearchParams(location.search).get('ref');
  if (ref && /^RU-[A-Z]{2,4}-\d{3}$/.test(ref)) {
    localStorage.setItem('ref_code', ref);
    localStorage.setItem('ref_ts', Date.now().toString());
  }
})();
</script>
SCRIPT

echo ""
echo "Add this to your lead/contact form:"
echo ""
cat << 'FORM'
<!-- Add hidden field to capture referral code -->
<input type="hidden" name="ref_code" id="ref_code">
<script>
  document.getElementById('ref_code').value =
    localStorage.getItem('ref_code') || '';
</script>
FORM

echo ""
echo "Your form POST must include 'ref_code' and submit to:"
echo "  ${N8N_BASE}/webhook/referral-conversion"

# ─── Test ─────────────────────────────────────────────────────────────────────

print_step 8 "Quick Test"

echo ""
echo "Test WF-1 (partner signup) with curl:"
echo ""
cat << CURLTEST
curl -X POST "${N8N_BASE}/webhook/partner-signup" \\
  -H "Content-Type: application/json" \\
  -d '{
    "name": "Тест Тестов",
    "email": "test@test.ru",
    "company": "Тест ООО",
    "city": "Москва",
    "telegram": "@testuser",
    "phone": "+7-999-123-45-67"
  }'
CURLTEST

echo ""
echo "Expected response:"
echo '  {"success":true,"ref_code":"RU-MSK-XXX","referral_link":"...","message":"..."}'

# ─── Summary ──────────────────────────────────────────────────────────────────

echo ""
echo -e "${GREEN}${BOLD}╔══════════════════════════════════════════╗${NC}"
echo -e "${GREEN}${BOLD}║  Setup Complete!                          ║${NC}"
echo -e "${GREEN}${BOLD}╚══════════════════════════════════════════╝${NC}"
echo ""
echo "Services:"
echo "  n8n:          http://localhost:5678"
echo "  Landing page: http://localhost:8080"
echo "  PostgreSQL:   localhost:5432 (only accessible locally)"
echo ""
echo "Next steps:"
echo "  1. Import n8n workflows (Step 4 instructions above)"
echo "  2. Configure n8n credentials"
echo "  3. Set up amoCRM webhook (Step 5)"
echo "  4. Update submit.js webhook URL (Step 6)"
echo "  5. Add tracking JS to your website (Step 7)"
echo "  6. Run test curl command (Step 8)"
echo "  7. Add first 10 pilot partners manually"
echo ""
echo "YooKassa test mode: ${YOOKASSA_TEST_MODE:-1} (1=test, 0=production)"
echo ""
