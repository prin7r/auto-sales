#!/usr/bin/env bash
# =============================================================================
# Meta + Google Dual System — One-Command Setup
# =============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log() { echo -e "${BLUE}[SETUP]${NC} $1"; }
success() { echo -e "${GREEN}[OK]${NC} $1"; }
warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
error() { echo -e "${RED}[ERROR]${NC} $1"; exit 1; }

echo ""
echo "=============================================="
echo "  Meta + Google Dual System (n8n)"
echo "  Setup Script"
echo "=============================================="
echo ""

# --- Prerequisites ---
log "Checking prerequisites..."
command -v docker &>/dev/null || error "Docker not installed"
command -v docker compose &>/dev/null || error "Docker Compose not installed"
command -v python3 &>/dev/null || warn "Python3 not found (optional for verify-connections.py)"
success "Prerequisites OK"

# --- .env setup ---
if [ ! -f "$PROJECT_DIR/.env" ]; then
  cp "$PROJECT_DIR/.env.example" "$PROJECT_DIR/.env"
  warn ".env created from .env.example"
  warn "Edit $PROJECT_DIR/.env with your API credentials before continuing"
  echo ""
  echo "REQUIRED CREDENTIALS:"
  echo "  Google Ads:"
  echo "    GOOGLE_ADS_DEVELOPER_TOKEN"
  echo "    GOOGLE_ADS_CLIENT_ID + CLIENT_SECRET + REFRESH_TOKEN"
  echo "    GOOGLE_ADS_CUSTOMER_ID"
  echo ""
  echo "  Meta Ads:"
  echo "    META_APP_ID + APP_SECRET + ACCESS_TOKEN"
  echo "    META_AD_ACCOUNT_ID (format: act_XXXXXXXXXX)"
  echo "    META_PIXEL_ID"
  echo "    META_CAPI_ACCESS_TOKEN"
  echo ""
  echo "  Other:"
  echo "    HUBSPOT_API_KEY"
  echo "    TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT_ID"
  echo "    GOOGLE_AI_API_KEY (for Gemini)"
  echo "    GOOGLE_SHEETS_DOC_ID"
  echo ""
  read -p "Press Enter after editing .env..."
fi

set -a
source "$PROJECT_DIR/.env"
set +a

# --- Validate critical vars ---
log "Validating required environment variables..."
MISSING=()
REQUIRED_VARS=(
  TELEGRAM_BOT_TOKEN TELEGRAM_CHAT_ID
  N8N_BASIC_AUTH_PASSWORD POSTGRES_PASSWORD
  GOOGLE_ADS_DEVELOPER_TOKEN GOOGLE_ADS_CUSTOMER_ID
  META_AD_ACCOUNT_ID META_PIXEL_ID
  HUBSPOT_API_KEY
)

for var in "${REQUIRED_VARS[@]}"; do
  if [ -z "${!var:-}" ]; then
    MISSING+=("$var")
  fi
done

if [ ${#MISSING[@]} -gt 0 ]; then
  warn "Missing variables: ${MISSING[*]}"
  warn "Some features will be unavailable until configured"
fi
success "Environment check complete"

# --- Start Docker services ---
log "Starting Docker services..."
cd "$PROJECT_DIR"
docker compose pull --quiet
docker compose up -d --wait

# Wait for n8n
log "Waiting for n8n to be ready..."
for i in {1..30}; do
  HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "http://localhost:${N8N_PORT:-5678}/healthz" 2>/dev/null || echo "000")
  if [ "$HTTP_CODE" = "200" ]; then
    success "n8n is ready at http://localhost:${N8N_PORT:-5678}"
    break
  fi
  echo -n "."
  sleep 2
  if [ $i -eq 30 ]; then
    error "n8n failed to start. Check: docker compose logs n8n"
  fi
done

# Wait for Python API
log "Waiting for Python API to be ready..."
for i in {1..30}; do
  HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "http://localhost:8000/health" 2>/dev/null || echo "000")
  if [ "$HTTP_CODE" = "200" ]; then
    success "Python API ready at http://localhost:8000"
    break
  fi
  echo -n "."
  sleep 2
  if [ $i -eq 30 ]; then
    warn "Python API not ready — check: docker compose logs python-api"
    break
  fi
done

# --- Import n8n workflows ---
log "Importing n8n workflows..."
N8N_URL="http://localhost:${N8N_PORT:-5678}"
N8N_AUTH="${N8N_BASIC_AUTH_USER:-admin}:${N8N_BASIC_AUTH_PASSWORD}"

for workflow_file in "$PROJECT_DIR/n8n/workflows"/*.json; do
  name=$(basename "$workflow_file")
  http_code=$(curl -s -w "%{http_code}" -o /dev/null -X POST \
    "${N8N_URL}/api/v1/workflows" \
    -H "Content-Type: application/json" \
    -u "${N8N_AUTH}" \
    -d @"$workflow_file" 2>/dev/null || echo "000")

  if [[ "$http_code" =~ ^20[01]$ ]]; then
    success "  Imported: $name"
  else
    warn "  Import failed for $name (HTTP $http_code) — import manually in n8n UI"
  fi
done

# --- Verify API connections ---
if command -v python3 &>/dev/null && [ -f "$SCRIPT_DIR/verify-connections.py" ]; then
  log "Verifying API connections..."
  python3 "$SCRIPT_DIR/verify-connections.py" || warn "Some connections not verified — check credentials"
fi

# --- Test Telegram ---
log "Sending Telegram test message..."
curl -s "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
  -d "chat_id=${TELEGRAM_CHAT_ID}" \
  -d "text=🚀 Meta + Google Dual System is LIVE!%0A%0AServices running:%0A• n8n: http://localhost:5678%0A• Python API: http://localhost:8000%0A• 5 workflows imported%0A%0ANext: Configure Google Ads + Meta campaign IDs in .env" \
  > /dev/null && success "Telegram test message sent" || warn "Telegram test failed"

# --- Final summary ---
echo ""
echo "=============================================="
echo "  Setup Complete!"
echo "=============================================="
echo ""
echo "Services:"
echo "  n8n:         http://localhost:${N8N_PORT:-5678}"
echo "  Python API:  http://localhost:8000"
echo "  API Docs:    http://localhost:8000/docs"
echo ""
echo "Next Steps:"
echo "  1. Verify workflows in n8n UI are active"
echo "  2. Configure Google Ads campaign IDs:"
echo "     GOOGLE_ADS_PMAX_CAMPAIGN_ID=xxx"
echo "     GOOGLE_ADS_SEARCH_CAMPAIGN_ID=xxx"
echo "  3. Configure Meta campaign ID:"
echo "     META_ADVANTAGE_CAMPAIGN_ID=xxx"
echo "  4. Set up GA4 service account key at config/ga4-service-account.json"
echo "  5. Create Google Sheets with tabs: metrics_raw, budget_changes"
echo "  6. Set GOOGLE_SHEETS_DOC_ID in .env"
echo ""
echo "See docs/ for detailed setup guides for each platform"
echo ""
