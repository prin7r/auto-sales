#!/usr/bin/env bash
# ============================================================
# PPC Search Ads V10 — Hybrid Multi-Platform Orchestrator Setup
# ============================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"

echo ""
echo "═══════════════════════════════════════════════════════"
echo "  PPC Search Ads V10 — Hybrid Orchestrator Setup"
echo "═══════════════════════════════════════════════════════"
echo ""

# --- Check .env ---
if [ ! -f "$ROOT_DIR/.env" ]; then
  echo "ERROR: .env not found. Copy .env.example to .env and fill all values."
  exit 1
fi

source "$ROOT_DIR/.env"

# --- Check required vars ---
REQUIRED_VARS=(
  ANTHROPIC_API_KEY
  YANDEX_DIRECT_TOKEN
  YANDEX_DIRECT_LOGIN
  TELEGRAM_BOT_TOKEN
  TELEGRAM_ALERT_CHAT_ID
  POSTGRES_PASSWORD
)

missing=0
for var in "${REQUIRED_VARS[@]}"; do
  if [ -z "${!var:-}" ]; then
    echo "MISSING: $var"
    missing=$((missing + 1))
  fi
done

# Warn about Google Ads (may take weeks to get approved)
if [ -z "${GOOGLE_ADS_DEVELOPER_TOKEN:-}" ]; then
  echo ""
  echo "WARNING: GOOGLE_ADS_DEVELOPER_TOKEN not set."
  echo "  → Apply TODAY at: https://developers.google.com/google-ads/api/docs/access-levels"
  echo "  → Takes 2-4 weeks to approve. Yandex.Direct pipeline works without it."
  echo ""
fi

if [ $missing -gt 0 ]; then
  echo ""
  echo "ERROR: $missing required environment variables missing. Edit .env and retry."
  exit 1
fi

echo "✓ Environment variables check passed"

# --- Start Docker services ---
echo ""
echo "Starting Docker services (PostgreSQL + n8n)..."
docker compose -f "$ROOT_DIR/docker-compose.yml" up -d

echo "Waiting for PostgreSQL..."
until docker compose -f "$ROOT_DIR/docker-compose.yml" exec -T postgres pg_isready -U "${POSTGRES_USER:-ppc}" > /dev/null 2>&1; do
  printf "."
  sleep 2
done
echo " ready!"

# --- Init DB ---
echo ""
echo "Initializing PPC pipeline database schema..."
docker compose -f "$ROOT_DIR/docker-compose.yml" exec -T postgres \
  psql -U "${POSTGRES_USER:-ppc}" -d "${POSTGRES_DB:-ppc_pipeline}" \
  -f /docker-entrypoint-initdb.d/01-schema.sql 2>&1 | grep -v "^$" || true

echo "✓ Database schema applied"

# --- Wait for n8n ---
echo ""
echo "Waiting for n8n..."
N8N_URL="http://localhost:${N8N_PORT:-5679}"
for i in $(seq 1 30); do
  if curl -sf "$N8N_URL/healthz" > /dev/null 2>&1; then
    break
  fi
  printf "."
  sleep 3
done
echo " n8n ready!"

# --- Import n8n workflows ---
echo ""
echo "Importing PPC n8n workflows..."
N8N_AUTH="${N8N_BASIC_AUTH_USER:-admin}:${N8N_BASIC_AUTH_PASSWORD:-changeme}"

for workflow_file in "$ROOT_DIR"/n8n-workflows/*.json; do
  workflow_name=$(basename "$workflow_file" .json)
  echo "  Importing: $workflow_name"
  curl -sf -X POST "$N8N_URL/api/v1/workflows" \
    -u "$N8N_AUTH" \
    -H "Content-Type: application/json" \
    -d @"$workflow_file" > /dev/null 2>&1 && echo "  ✓ $workflow_name" || echo "  ⚠ $workflow_name (may already exist)"
done

# --- Install Python deps ---
echo ""
echo "Installing Python dependencies..."
pip install -r "$ROOT_DIR/requirements.txt" --quiet

echo ""
echo "═══════════════════════════════════════════════════════"
echo "  Setup Complete!"
echo ""
echo "  n8n dashboard: $N8N_URL"
echo "  n8n login:     ${N8N_BASIC_AUTH_USER:-admin} / [your password]"
echo ""
echo "  IMMEDIATE NEXT STEPS:"
echo "  1. Run ./setup/validate.sh to test API connections"
echo "  2. Test Yandex.Direct connection:"
echo "     python3 scripts/yandex_direct_client.py --test"
echo "  3. Test Google Ads (if token approved):"
echo "     python3 scripts/google_ads_client.py --test"
echo "  4. Run first daily health check manually:"
echo "     python3 scripts/campaign_monitor.py"
echo "  5. Configure CRM webhooks:"
echo "     HubSpot: ${N8N_URL}/webhook/hubspot-closed-won"
echo "     amoCRM: ${N8N_URL}/webhook/amocrm-closed-won"
echo "  6. Set up Metrica offline goal (run once):"
echo "     python3 scripts/amocrm_sync.py --setup-goal"
echo "═══════════════════════════════════════════════════════"
