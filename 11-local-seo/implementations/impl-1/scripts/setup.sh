#!/usr/bin/env bash
# =============================================================
# Local SEO — Full-Stack Hybrid Setup Script
# Search Atlas OTTO + n8n Yandex + RocketData
# =============================================================
set -euo pipefail

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; NC='\033[0m'
info() { echo -e "${GREEN}[INFO]${NC} $1"; }
warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
error() { echo -e "${RED}[ERROR]${NC} $1"; exit 1; }

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
IMPL_DIR="$(dirname "$SCRIPT_DIR")"

info "=== Local SEO Full-Stack Hybrid Setup ==="

# --- Check .env ---
if [ ! -f "$IMPL_DIR/.env" ]; then
  error ".env not found. Run: cp .env.example .env"
fi
source "$IMPL_DIR/.env"

# --- Check required vars ---
REQUIRED_VARS=(ANTHROPIC_API_KEY YANDEX_BUSINESS_OAUTH_TOKEN YANDEX_BUSINESS_COMPANY_ID SMSC_LOGIN SMSC_PASSWORD TELEGRAM_BOT_TOKEN)
for var in "${REQUIRED_VARS[@]}"; do
  if [ -z "${!var:-}" ]; then
    warn "Env var $var is not set — some features will not work"
  fi
done

# --- Check Docker ---
if ! command -v docker &>/dev/null; then
  error "Docker not found. Install from https://docs.docker.com/get-docker/"
fi
info "Docker: $(docker --version)"

# --- Check Deno ---
if ! command -v deno &>/dev/null; then
  warn "Deno not found. Installing..."
  curl -fsSL https://deno.land/install.sh | sh
  export PATH="$HOME/.deno/bin:$PATH"
fi

# --- Start n8n ---
info "Starting n8n..."
docker compose -f "$IMPL_DIR/docker-compose.yml" up -d

# Wait for n8n
MAX_WAIT=60; WAITED=0
info "Waiting for n8n (max ${MAX_WAIT}s)..."
while ! curl -sf "http://localhost:5678/healthz" &>/dev/null; do
  sleep 3; WAITED=$((WAITED + 3))
  [ $WAITED -ge $MAX_WAIT ] && { warn "n8n slow to start — continuing anyway"; break; }
done

info "n8n available at http://localhost:5678"

# --- Test Yandex Business API ---
info "Testing Yandex Business API..."
YB_STATUS=$(curl -s -o /dev/null -w "%{http_code}" \
  "${YANDEX_BUSINESS_API_BASE}/companies/${YANDEX_BUSINESS_COMPANY_ID}" \
  -H "Authorization: OAuth ${YANDEX_BUSINESS_OAUTH_TOKEN}" 2>/dev/null || echo "000")

if [ "$YB_STATUS" = "200" ]; then
  info "Yandex Business API: ✅ Connected"
elif [ "$YB_STATUS" = "401" ]; then
  warn "Yandex Business API: ❌ Auth failed — check YANDEX_BUSINESS_OAUTH_TOKEN"
  warn "Obtain token at: https://oauth.yandex.ru/ (app: Яндекс.Бизнес)"
else
  warn "Yandex Business API: HTTP $YB_STATUS — check API access"
fi

# --- Test SMSC.ru SMS gateway ---
info "Testing SMSC.ru SMS gateway..."
SMSC_BALANCE=$(curl -s "https://smsc.ru/sys/balance.php?login=${SMSC_LOGIN}&psw=${SMSC_PASSWORD}&fmt=3" 2>/dev/null | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('balance', 'error'))" 2>/dev/null || echo "error")
if [ "$SMSC_BALANCE" != "error" ]; then
  info "SMSC.ru: ✅ Balance: ₽${SMSC_BALANCE}"
else
  warn "SMSC.ru: Could not connect — check SMSC_LOGIN and SMSC_PASSWORD at https://smsc.ru"
fi

# --- Test Claude API ---
info "Testing Claude API..."
CLAUDE_STATUS=$(curl -s -o /dev/null -w "%{http_code}" \
  -X POST "https://api.anthropic.com/v1/messages" \
  -H "x-api-key: ${ANTHROPIC_API_KEY}" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d '{"model":"claude-haiku-4-5","max_tokens":10,"messages":[{"role":"user","content":"ping"}]}' 2>/dev/null || echo "000")

[ "$CLAUDE_STATUS" = "200" ] && info "Claude API: ✅ Connected" || warn "Claude API: HTTP $CLAUDE_STATUS"

# --- Sync NAP data to RocketData ---
if [ -n "${ROCKETDATA_API_KEY:-}" ]; then
  info "Syncing NAP data to RocketData..."
  deno run -A "$SCRIPT_DIR/rocketdata-sync.ts"
else
  warn "ROCKETDATA_API_KEY not set — skipping RocketData sync"
  warn "Sign up at https://rocketdata.io and set the key in .env"
fi

echo ""
echo "=============================================="
info "Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Open n8n: http://localhost:5678"
echo "  2. Import workflows from n8n-workflows/"
echo "  3. Set up amoCRM webhook:"
echo "     Webhook URL: http://your-n8n-host:5678/webhook/amocrm-deal-close"
echo "  4. Configure Search Atlas OTTO:"
echo "     https://app.searchatlas.com → My OTTO"
echo "  5. Verify Yandex Business OAuth:"
echo "     deno run -A scripts/yandex-oauth.ts"
echo ""
echo "Test SMS gateway:"
echo "  deno run -A scripts/test-sms.ts +7XXXXXXXXXX"
echo "=============================================="
