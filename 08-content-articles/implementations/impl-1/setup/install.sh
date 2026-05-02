#!/usr/bin/env bash
# ============================================================
# Content Articles V10 — One-command setup
# ============================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"

echo ""
echo "═══════════════════════════════════════════════════════"
echo "  Content Articles V10 — Hybrid Editorial OS Setup"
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
  TELEGRAM_BOT_TOKEN
  TELEGRAM_APPROVAL_CHAT_ID
  POSTGRES_PASSWORD
)

missing=0
for var in "${REQUIRED_VARS[@]}"; do
  if [ -z "${!var:-}" ]; then
    echo "MISSING: $var"
    missing=$((missing + 1))
  fi
done

if [ $missing -gt 0 ]; then
  echo ""
  echo "ERROR: $missing required environment variables are missing. Edit .env and retry."
  exit 1
fi

echo "✓ Environment variables check passed"

# --- Start Docker services ---
echo ""
echo "Starting Docker services (PostgreSQL + Redis + n8n + worker)..."
docker compose -f "$ROOT_DIR/docker-compose.yml" up -d

echo "Waiting for PostgreSQL to be healthy..."
until docker compose -f "$ROOT_DIR/docker-compose.yml" exec -T postgres pg_isready -U "${POSTGRES_USER:-cosmos}" > /dev/null 2>&1; do
  printf "."
  sleep 2
done
echo " ready!"

# --- Init DB schema ---
echo ""
echo "Initializing database schema..."
docker compose -f "$ROOT_DIR/docker-compose.yml" exec -T postgres \
  psql -U "${POSTGRES_USER:-cosmos}" -d "${POSTGRES_DB:-content_pipeline}" \
  -f /docker-entrypoint-initdb.d/01-schema.sql 2>&1 | grep -v "^$" || true

echo "✓ Database schema applied"

# --- Wait for n8n ---
echo ""
echo "Waiting for n8n to start..."
N8N_URL="http://localhost:${N8N_PORT:-5678}"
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
echo "Importing n8n workflows..."
N8N_AUTH="${N8N_BASIC_AUTH_USER:-admin}:${N8N_BASIC_AUTH_PASSWORD:-changeme}"

for workflow_file in "$ROOT_DIR"/n8n-workflows/*.json; do
  workflow_name=$(basename "$workflow_file" .json)
  echo "  Importing: $workflow_name"
  curl -sf -X POST "$N8N_URL/api/v1/workflows" \
    -u "$N8N_AUTH" \
    -H "Content-Type: application/json" \
    -d @"$workflow_file" > /dev/null 2>&1 && echo "  ✓ $workflow_name" || echo "  ⚠ $workflow_name (may already exist)"
done

echo ""
echo "═══════════════════════════════════════════════════════"
echo "  Setup Complete!"
echo ""
echo "  n8n dashboard: http://localhost:${N8N_PORT:-5678}"
echo "  n8n login:     ${N8N_BASIC_AUTH_USER:-admin} / [your password]"
echo ""
echo "  Next steps:"
echo "  1. Run ./setup/validate.sh to test all API connections"
echo "  2. Send first article through Tier 2 pipeline:"
echo "     curl -X POST http://localhost:${N8N_PORT:-5678}/webhook/tier2-trigger \\"
echo "       -H 'Content-Type: application/json' \\"
echo "       -d '{\"topic\": \"Marketing analytics ROI in B2B SaaS\", \"language\": \"en\", \"tier\": 2}'"
echo "  3. Start approval bot: python3 scripts/telegram_approval_bot.py"
echo "═══════════════════════════════════════════════════════"
