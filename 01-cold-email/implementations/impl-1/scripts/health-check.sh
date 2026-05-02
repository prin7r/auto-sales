#!/usr/bin/env bash
# =============================================================================
# Cold Email Pipeline — System Health Check
# Run this daily or after any config changes
# =============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

ok() { echo -e "  ${GREEN}✓${NC} $1"; }
warn() { echo -e "  ${YELLOW}⚠${NC} $1"; }
fail() { echo -e "  ${RED}✗${NC} $1"; }

# Load env
if [ -f "$ROOT_DIR/.env" ]; then
  set -a
  source "$ROOT_DIR/.env"
  set +a
fi

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Cold Email Pipeline — Health Check"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# ─── Docker services ──────────────────────────────────────────────────────────

echo ""
echo "Docker services:"
if docker ps --filter "name=cold-email-n8n" --format "{{.Status}}" 2>/dev/null | grep -q "Up"; then
  ok "n8n container running"
else
  fail "n8n container NOT running — run: docker-compose up -d"
fi

if docker ps --filter "name=cold-email-postgres" --format "{{.Status}}" 2>/dev/null | grep -q "Up"; then
  ok "PostgreSQL container running"
else
  warn "PostgreSQL container not running (OK if using Supabase.com)"
fi

# ─── n8n API ──────────────────────────────────────────────────────────────────

echo ""
echo "n8n API:"
N8N_STATUS=$(curl -sf -o /dev/null -w "%{http_code}" "http://localhost:5678/healthz" 2>/dev/null || echo "000")
if [ "$N8N_STATUS" = "200" ]; then
  ok "n8n API responding (HTTP 200)"
else
  fail "n8n API not responding (HTTP $N8N_STATUS)"
fi

# ─── Supabase connection ──────────────────────────────────────────────────────

echo ""
echo "Supabase:"
if [ -n "${SUPABASE_URL:-}" ] && [ -n "${SUPABASE_SERVICE_ROLE_KEY:-}" ]; then
  SB_STATUS=$(curl -sf -o /dev/null -w "%{http_code}" \
    -H "apikey: $SUPABASE_SERVICE_ROLE_KEY" \
    -H "Authorization: Bearer $SUPABASE_SERVICE_ROLE_KEY" \
    "$SUPABASE_URL/rest/v1/leads?limit=1" 2>/dev/null || echo "000")
  if [ "$SB_STATUS" = "200" ]; then
    ok "Supabase connection OK"

    # Lead counts
    LEADS_JSON=$(curl -sf \
      -H "apikey: $SUPABASE_SERVICE_ROLE_KEY" \
      -H "Authorization: Bearer $SUPABASE_SERVICE_ROLE_KEY" \
      "$SUPABASE_URL/rest/v1/leads?select=status&status=neq.deleted" 2>/dev/null || echo "[]")
    LEAD_COUNT=$(echo "$LEADS_JSON" | python3 -c "import sys,json; data=json.load(sys.stdin); print(len(data))" 2>/dev/null || echo "?")
    ok "Total leads in database: $LEAD_COUNT"
  else
    fail "Supabase connection failed (HTTP $SB_STATUS)"
  fi
else
  warn "SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY not configured"
fi

# ─── API Key validation (quick format check only) ─────────────────────────────

echo ""
echo "API Keys (format check):"

if [[ "${ANTHROPIC_API_KEY:-}" == sk-ant-api03-* ]]; then
  ok "ANTHROPIC_API_KEY format valid"
elif [ -n "${ANTHROPIC_API_KEY:-}" ]; then
  warn "ANTHROPIC_API_KEY format unexpected (should start with sk-ant-api03-)"
else
  fail "ANTHROPIC_API_KEY not set"
fi

if [[ "${APIFY_API_TOKEN:-}" == apify_api_* ]]; then
  ok "APIFY_API_TOKEN format valid"
elif [ -n "${APIFY_API_TOKEN:-}" ]; then
  warn "APIFY_API_TOKEN format unexpected (should start with apify_api_)"
else
  fail "APIFY_API_TOKEN not set"
fi

if [ -n "${PERPLEXITY_API_KEY:-}" ] && [[ "${PERPLEXITY_API_KEY:-}" != *"REPLACE_ME"* ]]; then
  ok "PERPLEXITY_API_KEY set"
else
  fail "PERPLEXITY_API_KEY not set"
fi

if [ -n "${ZEROBOUNCE_API_KEY:-}" ] && [[ "${ZEROBOUNCE_API_KEY:-}" != *"REPLACE_ME"* ]]; then
  ok "ZEROBOUNCE_API_KEY set"
else
  fail "ZEROBOUNCE_API_KEY not set"
fi

if [ -n "${TELEGRAM_BOT_TOKEN:-}" ] && [[ "${TELEGRAM_BOT_TOKEN:-}" != *"REPLACE_ME"* ]]; then
  ok "TELEGRAM_BOT_TOKEN set"
else
  warn "TELEGRAM_BOT_TOKEN not set — Telegram alerts disabled"
fi

# ─── SMTP Config ──────────────────────────────────────────────────────────────

echo ""
echo "SMTP configuration:"

if [ -n "${YANDEX_MAILBOX_1_USER:-}" ] && [[ "${YANDEX_MAILBOX_1_USER:-}" != *"yourdomain"* ]]; then
  ok "Yandex mailbox 1 configured: ${YANDEX_MAILBOX_1_USER}"
else
  warn "Yandex mailbox 1 not configured"
fi

if [ -n "${GOOGLE_MAILBOX_1_USER:-}" ] && [[ "${GOOGLE_MAILBOX_1_USER:-}" != *"yourcompany"* ]]; then
  ok "Google mailbox 1 configured: ${GOOGLE_MAILBOX_1_USER}"
else
  warn "Google mailbox 1 not configured"
fi

# ─── Summary ──────────────────────────────────────────────────────────────────

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Useful links:"
echo "  n8n UI:       http://localhost:5678"
echo "  MXToolbox:    https://mxtoolbox.com"
echo "  mail-tester:  https://mail-tester.com"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
