#!/usr/bin/env bash
# =============================================================================
# SaaS Hybrid RU+Global — One-Command Setup Script
# =============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

log() { echo -e "${BLUE}[SETUP]${NC} $1"; }
success() { echo -e "${GREEN}[OK]${NC} $1"; }
warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
error() { echo -e "${RED}[ERROR]${NC} $1"; exit 1; }

echo ""
echo "=============================================="
echo "  SaaS Hybrid RU+Global — Freelance Lead Gen"
echo "  Setup Script"
echo "=============================================="
echo ""

# --- Step 1: Check prerequisites ---
log "Checking prerequisites..."

command -v docker &>/dev/null || error "Docker not found. Install: https://docs.docker.com/get-docker/"
command -v docker compose &>/dev/null || error "Docker Compose not found."
command -v python3 &>/dev/null || warn "Python3 not found (optional, needed for HubSpot setup script)"
success "Prerequisites OK"

# --- Step 2: .env file ---
log "Setting up environment..."
if [ ! -f "$PROJECT_DIR/.env" ]; then
  cp "$PROJECT_DIR/.env.example" "$PROJECT_DIR/.env"
  warn ".env file created from .env.example"
  warn "Please edit $PROJECT_DIR/.env with your credentials before continuing"
  echo ""
  echo "Required variables:"
  echo "  TELEGRAM_BOT_TOKEN       - from @BotFather"
  echo "  TELEGRAM_CHAT_ID         - your chat ID (from @userinfobot)"
  echo "  OPENROUTER_API_KEY       - from openrouter.ai"
  echo "  HUBSPOT_API_KEY          - HubSpot Private App token"
  echo "  N8N_BASIC_AUTH_PASSWORD  - set a secure password"
  echo "  POSTGRES_PASSWORD        - set a secure DB password"
  echo "  VOLLNA_WEBHOOK_SECRET    - any random string for webhook auth"
  echo ""
  read -p "Press Enter after editing .env, or Ctrl+C to exit..."
else
  success ".env file exists"
fi

# Load .env
set -a
source "$PROJECT_DIR/.env"
set +a

# --- Step 3: Validate critical env vars ---
log "Validating environment variables..."
MISSING=()
for var in TELEGRAM_BOT_TOKEN TELEGRAM_CHAT_ID OPENROUTER_API_KEY HUBSPOT_API_KEY N8N_BASIC_AUTH_PASSWORD POSTGRES_PASSWORD; do
  if [ -z "${!var:-}" ]; then
    MISSING+=("$var")
  fi
done

if [ ${#MISSING[@]} -gt 0 ]; then
  error "Missing required environment variables: ${MISSING[*]}\nPlease edit .env and run setup again."
fi
success "Environment variables OK"

# --- Step 4: Start Docker services ---
log "Starting Docker services..."
cd "$PROJECT_DIR"
docker compose pull
docker compose up -d --wait

# Wait for n8n to be ready
log "Waiting for n8n to start..."
for i in {1..30}; do
  if curl -s -o /dev/null -w "%{http_code}" "http://localhost:${N8N_PORT:-5678}/healthz" | grep -q "200"; then
    success "n8n is ready"
    break
  fi
  echo -n "."
  sleep 2
  if [ $i -eq 30 ]; then
    error "n8n failed to start after 60 seconds. Check: docker compose logs n8n"
  fi
done

# --- Step 5: Import n8n workflows ---
log "Importing n8n workflows..."
N8N_URL="http://localhost:${N8N_PORT:-5678}"
N8N_AUTH="${N8N_BASIC_AUTH_USER:-admin}:${N8N_BASIC_AUTH_PASSWORD}"

WORKFLOW_DIR="$PROJECT_DIR/n8n/workflows"
for workflow_file in "$WORKFLOW_DIR"/*.json; do
  workflow_name=$(basename "$workflow_file")
  log "  Importing: $workflow_name"

  response=$(curl -s -w "\n%{http_code}" -X POST \
    "${N8N_URL}/api/v1/workflows" \
    -H "Content-Type: application/json" \
    -u "${N8N_AUTH}" \
    -d @"$workflow_file")

  http_code=$(echo "$response" | tail -n1)
  if [[ "$http_code" == "200" ]] || [[ "$http_code" == "201" ]]; then
    success "  Imported: $workflow_name"
  else
    warn "  Failed to import $workflow_name (HTTP $http_code) — import manually in UI"
  fi
done

# --- Step 6: Configure Telegram webhook ---
log "Configuring Telegram Bot webhook..."
WEBHOOK_URL="${N8N_WEBHOOK_URL:-http://localhost:5678}"
BOT_TOKEN="${TELEGRAM_BOT_TOKEN}"

# Set webhook for n8n Telegram trigger
curl -s "https://api.telegram.org/bot${BOT_TOKEN}/setWebhook" \
  -d "url=${WEBHOOK_URL}/webhook/telegram-trigger" > /dev/null && \
  success "Telegram webhook configured" || \
  warn "Telegram webhook setup failed — configure manually"

# --- Step 7: Test Telegram connectivity ---
log "Sending test message to Telegram..."
TEST_MSG="🚀 SaaS Hybrid RU+Global setup complete!\n\nYour freelance lead generation system is now running:\n• Vollna (Upwork) monitoring: waiting for webhook configuration\n• WorkSonar (RU platforms): forward alerts to this bot\n• n8n running at: ${N8N_WEBHOOK_URL:-http://localhost:5678}\n\nNext steps:\n1. Configure Vollna webhook URL\n2. Set up WorkSonar Telegram notifications\n3. Run HubSpot pipeline setup\n4. Configure Google Sheets doc ID in .env"

curl -s "https://api.telegram.org/bot${BOT_TOKEN}/sendMessage" \
  -d "chat_id=${TELEGRAM_CHAT_ID}" \
  -d "text=${TEST_MSG}" \
  -d "parse_mode=Markdown" > /dev/null && \
  success "Test message sent to Telegram" || \
  warn "Telegram test message failed — check TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID"

# --- Step 8: HubSpot Setup ---
if command -v python3 &>/dev/null; then
  log "Setting up HubSpot pipeline..."
  if [ -f "$SCRIPT_DIR/hubspot-pipeline-setup.py" ]; then
    python3 "$SCRIPT_DIR/hubspot-pipeline-setup.py" && success "HubSpot pipeline configured" || \
      warn "HubSpot setup failed — run manually: python3 scripts/hubspot-pipeline-setup.py"
  fi
fi

# --- Final Summary ---
echo ""
echo "=============================================="
echo "  Setup Complete!"
echo "=============================================="
echo ""
echo "n8n Dashboard:  http://localhost:${N8N_PORT:-5678}"
echo "  Username:     ${N8N_BASIC_AUTH_USER:-admin}"
echo "  Password:     (set in .env)"
echo ""
echo "Next Steps:"
echo "  1. Open n8n and verify all 4 workflows are imported"
echo "  2. Set VOLLNA WEBHOOK URL to:"
echo "     ${N8N_WEBHOOK_URL:-http://localhost:5678}/webhook/vollna-webhook"
echo "  3. In WorkSonar, add your Telegram bot and send test alert"
echo "  4. Create Google Sheets with tabs: jobs_seen, jobs_log, daily_metrics"
echo "     Add Sheet ID to .env as GOOGLE_SHEETS_DOC_ID"
echo "  5. Connect Google Sheets credentials in n8n"
echo ""
echo "See docs/ for detailed setup guides"
echo ""
