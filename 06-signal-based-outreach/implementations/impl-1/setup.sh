#!/usr/bin/env bash
# ============================================================
# Hiring Signal Tracker — Setup Script
# Run once to initialize the stack.
# Usage: bash setup.sh
# ============================================================
set -euo pipefail

BOLD='\033[1m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

log()  { echo -e "${GREEN}[SETUP]${NC} $*"; }
warn() { echo -e "${YELLOW}[WARN]${NC}  $*"; }
err()  { echo -e "${RED}[ERROR]${NC} $*"; exit 1; }

echo -e "${BOLD}Hiring Signal Tracker — Setup${NC}"
echo "=============================="

# ── Prerequisites check ───────────────────────────────────────
log "Checking prerequisites..."
command -v docker >/dev/null 2>&1 || err "Docker is required but not installed."
command -v docker-compose >/dev/null 2>&1 || command -v docker >/dev/null 2>&1 || err "docker-compose is required."
log "Docker: OK"

# ── .env setup ───────────────────────────────────────────────
if [ ! -f .env ]; then
  log "Creating .env from .env.example..."
  cp .env.example .env
  warn "IMPORTANT: Edit .env and fill in all API keys before continuing!"
  warn "Required: APIFY_API_TOKEN, APOLLO_API_KEY, GEMINI_API_KEY, INSTANTLY_API_KEY,"
  warn "          INSTANTLY_CAMPAIGN_ID, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID"
  echo ""
  read -p "Press Enter after you have filled in .env to continue..." _
else
  log ".env already exists, skipping..."
fi

# ── Load env ─────────────────────────────────────────────────
set -a
source .env
set +a

# ── Validate critical env vars ───────────────────────────────
log "Validating environment..."
required_vars=(
  APIFY_API_TOKEN
  APOLLO_API_KEY
  GEMINI_API_KEY
  INSTANTLY_API_KEY
  INSTANTLY_CAMPAIGN_ID
  TELEGRAM_BOT_TOKEN
  TELEGRAM_CHAT_ID
  POSTGRES_PASSWORD
  N8N_BASIC_AUTH_PASSWORD
)
missing=0
for var in "${required_vars[@]}"; do
  if [ -z "${!var:-}" ]; then
    warn "Missing: $var"
    missing=$((missing + 1))
  fi
done
if [ $missing -gt 0 ]; then
  err "$missing required environment variables are not set. Please edit .env."
fi
log "All required variables set."

# ── Start Docker stack ────────────────────────────────────────
log "Starting Docker stack (postgres + n8n)..."
docker compose up -d postgres

log "Waiting for PostgreSQL to be ready..."
timeout=30
count=0
until docker compose exec -T postgres pg_isready -U "${POSTGRES_USER:-hiring_tracker}" >/dev/null 2>&1; do
  sleep 1
  count=$((count + 1))
  if [ $count -ge $timeout ]; then
    err "PostgreSQL did not become ready in ${timeout}s"
  fi
done
log "PostgreSQL is ready."

# ── Initialize database ───────────────────────────────────────
log "Initializing database schema..."
docker compose exec -T postgres psql \
  -U "${POSTGRES_USER:-hiring_tracker}" \
  -d "${POSTGRES_DB:-hiring_tracker}" \
  -c "SELECT 1 FROM job_postings LIMIT 1;" >/dev/null 2>&1 || {
    # Schema not yet applied (docker-entrypoint only runs on fresh volume)
    docker compose exec -T postgres psql \
      -U "${POSTGRES_USER:-hiring_tracker}" \
      -d "${POSTGRES_DB:-hiring_tracker}" \
      -f /docker-entrypoint-initdb.d/01_schema.sql
    log "Schema applied."
  }
log "Database: OK"

# ── Create n8n database ──────────────────────────────────────
log "Creating n8n database..."
docker compose exec -T postgres psql \
  -U "${POSTGRES_USER:-hiring_tracker}" \
  -c "CREATE DATABASE n8n OWNER ${POSTGRES_USER:-hiring_tracker};" 2>/dev/null || true
log "n8n database: OK"

# ── Start n8n ─────────────────────────────────────────────────
log "Starting n8n..."
docker compose up -d n8n
log "n8n starting (may take 30s)..."
sleep 10

# ── Test Telegram ─────────────────────────────────────────────
log "Testing Telegram connection..."
TG_TEST=$(curl -s -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
  -H "Content-Type: application/json" \
  -d "{\"chat_id\": \"${TELEGRAM_CHAT_ID}\", \"text\": \"✅ Hiring Signal Tracker is set up and ready!\"}" 2>&1)
if echo "$TG_TEST" | grep -q '"ok":true'; then
  log "Telegram: OK — test message sent!"
else
  warn "Telegram test failed. Check BOT_TOKEN and CHAT_ID. Response: $TG_TEST"
fi

# ── Test Gemini ───────────────────────────────────────────────
log "Testing Gemini API..."
GEMINI_TEST=$(curl -s -X POST \
  "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=${GEMINI_API_KEY}" \
  -H "Content-Type: application/json" \
  -d '{"contents":[{"parts":[{"text":"Hello! Reply with: OK"}]}]}' 2>&1)
if echo "$GEMINI_TEST" | grep -q 'candidates'; then
  log "Gemini API: OK"
else
  warn "Gemini API test failed. Check GEMINI_API_KEY. Response: ${GEMINI_TEST:0:200}"
fi

# ── Test HH.ru ────────────────────────────────────────────────
log "Testing HH.ru API..."
HH_TEST=$(curl -s "https://api.hh.ru/vacancies?text=Marketing+Analytics&per_page=1" \
  -H "User-Agent: ${HH_USER_AGENT:-HiringTracker/1.0}" 2>&1)
if echo "$HH_TEST" | grep -q '"items"'; then
  log "HH.ru API: OK"
else
  warn "HH.ru API test unexpected response. This is usually fine — check your User-Agent."
fi

# ── Install Python deps (optional local) ─────────────────────
if command -v python3 >/dev/null 2>&1; then
  log "Installing Python dependencies locally..."
  python3 -m pip install -r scripts/requirements.txt -q 2>&1 | tail -5 || true
  log "Python deps: OK"
fi

echo ""
echo -e "${BOLD}${GREEN}Setup complete!${NC}"
echo ""
echo "Next steps:"
echo "  1. Open n8n:       http://localhost:${N8N_PORT:-5678}"
echo "     Login:          ${N8N_BASIC_AUTH_USER:-admin} / [your password]"
echo "  2. Import workflow: Settings → Import from file → n8n/workflow.json"
echo "  3. Configure n8n credentials:"
echo "     - 'Hiring Tracker Postgres' (PostgreSQL)"
echo "     - 'Apollo API Key' (HTTP Header Auth: X-Api-Key)"
echo "     - 'Telegram Bot' (Telegram Bot API)"
echo "  4. Set Instantly.ai webhook URL in Instantly dashboard:"
echo "     http://YOUR_SERVER_IP:5678/webhook/instantly-webhook"
echo "  5. Activate the workflow in n8n"
echo "  6. Run manually once to verify: click Execute Workflow"
echo ""
echo "  Test HH.ru scraper directly:"
echo "    cd scripts && python3 hh_scraper.py --test"
echo ""
echo -e "${YELLOW}Monitor at: http://localhost:${N8N_PORT:-5678}${NC}"
