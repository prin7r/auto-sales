#!/usr/bin/env bash
# Validate all API connections before going live
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"

source "$ROOT_DIR/.env" 2>/dev/null || true

echo ""
echo "═══════════════════════════════════════════════════════"
echo "  Content Articles V10 — API Connection Validation"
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

echo ""
echo "Infrastructure:"
check "PostgreSQL" "docker compose -f $ROOT_DIR/docker-compose.yml exec -T postgres pg_isready -U ${POSTGRES_USER:-cosmos}"
check "Redis" "docker compose -f $ROOT_DIR/docker-compose.yml exec -T redis redis-cli ping"
check "n8n" "curl -sf http://localhost:${N8N_PORT:-5678}/healthz"

echo ""
echo "AI Services:"
check "Claude API (Anthropic)" "curl -sf -o /dev/null -w '%{http_code}' https://api.anthropic.com/v1/models \
  -H 'x-api-key: ${ANTHROPIC_API_KEY}' \
  -H 'anthropic-version: 2023-06-01' | grep -q '200'"

if [ -n "${YANDEX_GPT_API_KEY:-}" ]; then
  check "YandexGPT API" "curl -sf -o /dev/null \
    -H 'Authorization: Api-Key ${YANDEX_GPT_API_KEY}' \
    'https://llm.api.cloud.yandex.net/foundationModels/v1/textGenerationAsync'"
else
  echo "  - YandexGPT: not configured (optional)"
fi

check "Perplexity API" "curl -sf -o /dev/null -w '%{http_code}' \
  -H 'Authorization: Bearer ${PERPLEXITY_API_KEY:-missing}' \
  'https://api.perplexity.ai/chat/completions' \
  -d '{\"model\":\"sonar\",\"messages\":[{\"role\":\"user\",\"content\":\"ping\"}]}' \
  -H 'Content-Type: application/json' | grep -qE '200|400'"

echo ""
echo "Publishing Channels:"
if [ -n "${WP_EN_URL:-}" ] && [ -n "${WP_EN_USER:-}" ]; then
  check "WordPress EN" "curl -sf -o /dev/null \
    -u '${WP_EN_USER}:${WP_EN_APP_PASSWORD:-}' \
    '${WP_EN_URL}/wp-json/wp/v2/users/me'"
else
  echo "  - WordPress EN: not configured"
fi

if [ -n "${BUFFER_ACCESS_TOKEN:-}" ]; then
  check "Buffer API" "curl -sf -o /dev/null -w '%{http_code}' \
    -H 'Authorization: Bearer ${BUFFER_ACCESS_TOKEN}' \
    'https://api.bufferapp.com/1/user.json' | grep -qE '200|401'"
else
  echo "  - Buffer: not configured"
fi

if [ -n "${BEEHIIV_API_KEY:-}" ] && [ -n "${BEEHIIV_PUBLICATION_ID:-}" ]; then
  check "Beehiiv API" "curl -sf -o /dev/null -w '%{http_code}' \
    -H 'Authorization: Bearer ${BEEHIIV_API_KEY}' \
    'https://api.beehiiv.com/v2/publications/${BEEHIIV_PUBLICATION_ID}' | grep -q '200'"
else
  echo "  - Beehiiv: not configured"
fi

if [ -n "${HUBSPOT_ACCESS_TOKEN:-}" ]; then
  check "HubSpot CRM" "curl -sf -o /dev/null -w '%{http_code}' \
    -H 'Authorization: Bearer ${HUBSPOT_ACCESS_TOKEN}' \
    'https://api.hubapi.com/crm/v3/objects/contacts?limit=1' | grep -q '200'"
else
  echo "  - HubSpot: not configured (optional)"
fi

check "Telegram Bot" "curl -sf 'https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN:-missing}/getMe' | python3 -c 'import sys,json; d=json.load(sys.stdin); exit(0 if d.get(\"ok\") else 1)'"

echo ""
echo "═══════════════════════════════════════════════════════"
echo "  Results: ✓ $PASS passed | ✗ $FAIL failed"
echo "═══════════════════════════════════════════════════════"
echo ""

if [ $FAIL -gt 0 ]; then
  echo "Fix failed connections before running the pipeline."
  exit 1
fi
