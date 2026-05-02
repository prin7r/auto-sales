#!/usr/bin/env bash
# Validate all PPC API connections
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"

source "$ROOT_DIR/.env" 2>/dev/null || true

echo ""
echo "═══════════════════════════════════════════════════════"
echo "  PPC Search Ads V10 — API Connection Validation"
echo "═══════════════════════════════════════════════════════"

PASS=0
FAIL=0

check() {
  local name="$1"
  local cmd="$2"
  if eval "$cmd" > /dev/null 2>&1; then
    echo "  ✓ $name"
    PASS=$((PASS + 1))
  else
    echo "  ✗ $name — FAILED"
    FAIL=$((FAIL + 1))
  fi
}

warn() {
  echo "  - $1 (optional — skipping)"
}

echo ""
echo "Infrastructure:"
check "PostgreSQL" "docker compose -f $ROOT_DIR/docker-compose.yml exec -T postgres pg_isready -U ${POSTGRES_USER:-ppc}"
check "n8n" "curl -sf http://localhost:${N8N_PORT:-5679}/healthz"

echo ""
echo "AI Services:"
check "Claude API" "curl -sf -o /dev/null -w '%{http_code}' https://api.anthropic.com/v1/models \
  -H 'x-api-key: ${ANTHROPIC_API_KEY:-missing}' \
  -H 'anthropic-version: 2023-06-01' | grep -q '200'"

echo ""
echo "Yandex Services:"
check "Yandex.Direct OAuth Token" "curl -sf 'https://api.direct.yandex.com/json/v5/campaigns' \
  -H 'Authorization: Bearer ${YANDEX_DIRECT_TOKEN:-missing}' \
  -H 'Client-Login: ${YANDEX_DIRECT_LOGIN:-missing}' \
  -H 'Content-Type: application/json' \
  -d '{\"method\":\"get\",\"params\":{\"SelectionCriteria\":{},\"FieldNames\":[\"Id\"],\"Page\":{\"Limit\":1}}}' \
  -o /dev/null -w '%{http_code}' | grep -qE '200|400'"

if [ -n "${YANDEX_METRICA_TOKEN:-}" ] && [ -n "${YANDEX_METRICA_COUNTER_ID:-}" ]; then
  check "Yandex.Metrica API" "curl -sf -o /dev/null -w '%{http_code}' \
    -H 'Authorization: OAuth ${YANDEX_METRICA_TOKEN}' \
    'https://api-metrika.yandex.net/management/v1/counter/${YANDEX_METRICA_COUNTER_ID}' | grep -q '200'"
else
  warn "Yandex.Metrica (YANDEX_METRICA_TOKEN or COUNTER_ID not set)"
fi

echo ""
echo "Google Ads:"
if [ -n "${GOOGLE_ADS_DEVELOPER_TOKEN:-}" ]; then
  check "Google Ads API Token (format check)" "echo '${GOOGLE_ADS_DEVELOPER_TOKEN}' | grep -qE '^[A-Za-z0-9_-]{22}$'"
  if [ -n "${GOOGLE_ADS_REFRESH_TOKEN:-}" ]; then
    check "Google Ads Python Test" "python3 $ROOT_DIR/scripts/google_ads_client.py --test 2>&1 | grep -q 'connection OK'"
  else
    warn "Google Ads Refresh Token (GOOGLE_ADS_REFRESH_TOKEN not set)"
  fi
else
  echo "  - Google Ads API: NOT CONFIGURED (apply at developers.google.com/google-ads)"
  echo "    Takes 2-4 weeks. Yandex pipeline works without it."
fi

echo ""
echo "CRM:"
if [ -n "${HUBSPOT_ACCESS_TOKEN:-}" ]; then
  check "HubSpot API" "curl -sf -o /dev/null -w '%{http_code}' \
    -H 'Authorization: Bearer ${HUBSPOT_ACCESS_TOKEN}' \
    'https://api.hubapi.com/crm/v3/objects/contacts?limit=1' | grep -q '200'"
else
  warn "HubSpot (not configured)"
fi

if [ -n "${AMOCRM_ACCESS_TOKEN:-}" ] && [ -n "${AMOCRM_DOMAIN:-}" ]; then
  check "amoCRM API" "curl -sf -o /dev/null -w '%{http_code}' \
    -H 'Authorization: Bearer ${AMOCRM_ACCESS_TOKEN}' \
    'https://${AMOCRM_DOMAIN}/api/v4/account' | grep -q '200'"
else
  warn "amoCRM (not configured)"
fi

echo ""
echo "Notifications:"
if [ -n "${ADALYSIS_API_KEY:-}" ]; then
  echo "  - Adalysis: configured (can't test without account access)"
else
  warn "Adalysis (ADALYSIS_API_KEY not set)"
fi

check "Telegram Bot" "curl -sf 'https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN:-missing}/getMe' | python3 -c 'import sys,json; d=json.load(sys.stdin); exit(0 if d.get(\"ok\") else 1)'"

if [ -n "${SLACK_WEBHOOK_URL:-}" ]; then
  check "Slack Webhook" "curl -sf -o /dev/null '${SLACK_WEBHOOK_URL}' -d '{\"text\":\"PPC validation test\"}' | grep -q ''"
else
  warn "Slack webhook (SLACK_WEBHOOK_URL not set)"
fi

echo ""
echo "═══════════════════════════════════════════════════════"
echo "  Results: ✓ $PASS passed | ✗ $FAIL failed"
echo "═══════════════════════════════════════════════════════"
echo ""

if [ $FAIL -gt 0 ]; then
  echo "Fix failed connections. Yandex pipeline can run without Google Ads."
  exit 1
fi
