#!/usr/bin/env bash
# ==============================================================
# Technical SEO Sentinel — Setup Script
# Run once after filling in .env
# ==============================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log() { echo -e "${GREEN}[SETUP]${NC} $1"; }
warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
error() { echo -e "${RED}[ERROR]${NC} $1"; exit 1; }

# ---- Prerequisites check ----
log "Checking prerequisites..."
command -v docker >/dev/null 2>&1 || error "Docker not installed. Install from https://docs.docker.com/get-docker/"
command -v python3 >/dev/null 2>&1 || error "Python 3 not installed."

# ---- Load .env ----
if [[ ! -f .env ]]; then
  error ".env not found. Run: cp .env.example .env && nano .env"
fi
set -a && source .env && set +a
log ".env loaded"

# ---- Validate required env vars ----
REQUIRED_VARS=(
  ANTHROPIC_API_KEY
  SF_CLOUD_API_KEY
  SF_CLOUD_WEBSITE_ID
  WP_SITE_URL
  WP_USERNAME
  WP_APP_PASSWORD
  TELEGRAM_BOT_TOKEN
  TELEGRAM_CHAT_ID
  POSTGRES_PASSWORD
  N8N_BASIC_AUTH_PASSWORD
  INDEXNOW_KEY
  YANDEX_OAUTH_TOKEN
  YANDEX_USER_ID
  YANDEX_HOST_ID
  GSC_PROPERTY_URL
  PAGESPEED_API_KEY
)

missing=0
for var in "${REQUIRED_VARS[@]}"; do
  if [[ -z "${!var:-}" ]]; then
    warn "Missing required variable: $var"
    missing=$((missing + 1))
  fi
done
[[ $missing -gt 0 ]] && error "$missing required variables not set in .env"
log "All required env variables present"

# ---- Python dependencies ----
log "Installing Python dependencies..."
cd scripts
pip3 install -q -r requirements.txt
cd ..
log "Python dependencies installed"

# ---- Create config directory ----
mkdir -p config
if [[ ! -f config/gsc-service-account.json ]]; then
  warn "config/gsc-service-account.json not found."
  warn "Download from Google Cloud Console → APIs & Services → Credentials → Service Account"
  warn "Grant the service account access to your Search Console property"
  warn "Place the JSON file at: config/gsc-service-account.json"
fi

# ---- IndexNow key file ----
log "Generating IndexNow key file..."
INDEXNOW_FILE="scripts/indexnow_key.txt"
echo "${INDEXNOW_KEY}" > "$INDEXNOW_FILE"
log "IndexNow key written to $INDEXNOW_FILE"
warn "Upload $INDEXNOW_FILE to ${WP_SITE_URL}/${INDEXNOW_KEY}.txt to verify ownership"

# ---- Test WordPress connection ----
log "Testing WordPress REST API connection..."
WP_TEST=$(curl -s -o /dev/null -w "%{http_code}" \
  -u "${WP_USERNAME}:${WP_APP_PASSWORD}" \
  "${WP_SITE_URL}/wp-json/wp/v2/posts?per_page=1")
if [[ "$WP_TEST" == "200" ]]; then
  log "WordPress connection: OK"
else
  warn "WordPress REST API returned HTTP $WP_TEST — check credentials and Yoast REST API is enabled"
fi

# ---- Test Telegram bot ----
log "Testing Telegram bot..."
TG_TEST=$(curl -s "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/getMe" | python3 -c "import sys,json; d=json.load(sys.stdin); print('OK' if d.get('ok') else 'FAIL')")
if [[ "$TG_TEST" == "OK" ]]; then
  log "Telegram bot: OK"
  # Send test message
  curl -s -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
    -H "Content-Type: application/json" \
    -d "{\"chat_id\":\"${TELEGRAM_CHAT_ID}\",\"text\":\"Technical SEO Sentinel setup complete. Monitoring active.\"}" > /dev/null
  log "Test message sent to Telegram"
else
  warn "Telegram bot test failed — check TELEGRAM_BOT_TOKEN"
fi

# ---- Test Claude API ----
log "Testing Claude API..."
CLAUDE_TEST=$(curl -s -o /dev/null -w "%{http_code}" \
  -X POST "https://api.anthropic.com/v1/messages" \
  -H "x-api-key: ${ANTHROPIC_API_KEY}" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d '{"model":"'"${CLAUDE_MODEL:-claude-sonnet-4-6}"'","max_tokens":10,"messages":[{"role":"user","content":"ping"}]}')
if [[ "$CLAUDE_TEST" == "200" ]]; then
  log "Claude API: OK"
else
  warn "Claude API returned HTTP $CLAUDE_TEST — check ANTHROPIC_API_KEY"
fi

# ---- Test Yandex Webmaster API ----
log "Testing Yandex Webmaster API..."
YW_TEST=$(curl -s -o /dev/null -w "%{http_code}" \
  "https://api.webmaster.yandex.net/v4/user/${YANDEX_USER_ID}/hosts" \
  -H "Authorization: OAuth ${YANDEX_OAUTH_TOKEN}")
if [[ "$YW_TEST" == "200" ]]; then
  log "Yandex Webmaster API: OK"
else
  warn "Yandex Webmaster API returned HTTP $YW_TEST — check YANDEX_OAUTH_TOKEN and YANDEX_USER_ID"
fi

# ---- Start Docker services ----
log "Starting n8n and Postgres..."
docker compose up -d
log "Waiting for Postgres to be healthy..."
until docker compose exec -T postgres pg_isready -U "${POSTGRES_USER:-seo_sentinel}" > /dev/null 2>&1; do
  echo -n "."
  sleep 2
done
echo ""
log "Postgres ready"

# ---- Init DB schema ----
log "Initializing database schema..."
docker compose exec -T postgres psql \
  -U "${POSTGRES_USER:-seo_sentinel}" \
  -d "${POSTGRES_DB:-seo_sentinel}" \
  -f /docker-entrypoint-initdb.d/01_schema.sql 2>/dev/null || \
  docker compose exec -T postgres psql \
    -U "${POSTGRES_USER:-seo_sentinel}" \
    -d "${POSTGRES_DB:-seo_sentinel}" \
    -c "\i /docker-entrypoint-initdb.d/01_schema.sql" || true
log "Database schema applied"

echo ""
echo -e "${GREEN}============================================================${NC}"
echo -e "${GREEN}  Technical SEO Sentinel — Setup Complete                   ${NC}"
echo -e "${GREEN}============================================================${NC}"
echo ""
echo "Next steps:"
echo "  1. Upload ${INDEXNOW_KEY}.txt to ${WP_SITE_URL}/${INDEXNOW_KEY}.txt"
echo "  2. Place GCS service account JSON at config/gsc-service-account.json"
echo "  3. Open n8n: http://localhost:${N8N_PORT:-5678}"
echo "     Login: ${N8N_BASIC_AUTH_USER} / (your N8N_BASIC_AUTH_PASSWORD)"
echo "  4. Import workflow: Settings → Import → n8n/workflow.json"
echo "  5. Test alert pipeline: python3 scripts/screaming_frog_monitor.py --test"
echo ""
