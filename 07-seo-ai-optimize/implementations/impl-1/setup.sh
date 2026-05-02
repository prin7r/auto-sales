#!/usr/bin/env bash
# ============================================================
# Dual-Market SEO Stack — Setup Script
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

echo -e "${BOLD}Dual-Market SEO Stack — Setup${NC}"
echo "================================"

# ── Prerequisites ─────────────────────────────────────────────
log "Checking prerequisites..."
command -v docker >/dev/null 2>&1 || err "Docker is required but not installed."
log "Docker: OK"

# ── .env setup ───────────────────────────────────────────────
if [ ! -f .env ]; then
  log "Creating .env from .env.example..."
  cp .env.example .env
  warn "IMPORTANT: Edit .env with your API keys before continuing!"
  warn "Required: DATAFORSEO_LOGIN/PASSWORD, KEYSSO_API_KEY, YANDEX_CLOUD_API_KEY,"
  warn "  YANDEX_GPT_FOLDER_ID, ANTHROPIC_API_KEY, SE_RANKING_API_KEY,"
  warn "  WP_EN_URL + credentials, WP_RU_URL + credentials,"
  warn "  INDEXNOW_KEY, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID"
  echo ""
  read -p "Press Enter after editing .env to continue..." _
else
  log ".env already exists"
fi

set -a
source .env
set +a

# ── Validate critical vars ────────────────────────────────────
log "Validating environment..."
required_vars=(
  DATAFORSEO_LOGIN DATAFORSEO_PASSWORD
  KEYSSO_API_KEY
  YANDEX_CLOUD_API_KEY YANDEX_GPT_FOLDER_ID
  ANTHROPIC_API_KEY
  WP_EN_URL WP_EN_USERNAME WP_EN_APP_PASSWORD
  WP_RU_URL WP_RU_USERNAME WP_RU_APP_PASSWORD
  INDEXNOW_KEY
  TELEGRAM_BOT_TOKEN TELEGRAM_CHAT_ID
  POSTGRES_PASSWORD N8N_BASIC_AUTH_PASSWORD
)
missing=0
for var in "${required_vars[@]}"; do
  if [ -z "${!var:-}" ]; then
    warn "Missing: $var"
    missing=$((missing + 1))
  fi
done
[ $missing -gt 0 ] && err "$missing required variables not set."
log "All required variables set."

# ── Generate IndexNow key file ────────────────────────────────
if [ -f wordpress/indexnow-key.txt ]; then
  sed -i.bak "s/REPLACE_WITH_YOUR_INDEXNOW_KEY_VALUE/${INDEXNOW_KEY}/" wordpress/indexnow-key.txt
  rm -f wordpress/indexnow-key.txt.bak
  log "IndexNow key file updated"
fi

# ── Start Docker stack ────────────────────────────────────────
log "Starting PostgreSQL..."
docker compose up -d postgres

log "Waiting for PostgreSQL..."
timeout=30
count=0
until docker compose exec -T postgres pg_isready -U "${POSTGRES_USER:-seo_tracker}" >/dev/null 2>&1; do
  sleep 1; count=$((count+1))
  [ $count -ge $timeout ] && err "PostgreSQL not ready after ${timeout}s"
done
log "PostgreSQL: OK"

# ── Init DB ───────────────────────────────────────────────────
log "Initializing schema..."
docker compose exec -T postgres psql \
  -U "${POSTGRES_USER:-seo_tracker}" \
  -d "${POSTGRES_DB:-seo_tracker}" \
  -c "SELECT 1 FROM keyword_queue LIMIT 1;" >/dev/null 2>&1 || {
    docker compose exec -T postgres psql \
      -U "${POSTGRES_USER:-seo_tracker}" \
      -d "${POSTGRES_DB:-seo_tracker}" \
      -f /docker-entrypoint-initdb.d/01_schema.sql
    log "Schema applied."
  }

# ── Create n8n_seo database ──────────────────────────────────
docker compose exec -T postgres psql \
  -U "${POSTGRES_USER:-seo_tracker}" \
  -c "CREATE DATABASE n8n_seo OWNER ${POSTGRES_USER:-seo_tracker};" 2>/dev/null || true
log "n8n_seo database: OK"

# ── Start n8n ─────────────────────────────────────────────────
log "Starting n8n..."
docker compose up -d n8n
sleep 15

# ── Install Python deps ───────────────────────────────────────
if command -v python3 >/dev/null 2>&1; then
  log "Installing Python dependencies..."
  python3 -m pip install -r scripts/requirements.txt -q 2>&1 | tail -3 || true
fi

# ── Test API connections ──────────────────────────────────────
log "Testing DataForSEO..."
DFS_TEST=$(curl -s -u "${DATAFORSEO_LOGIN}:${DATAFORSEO_PASSWORD}" \
  "https://api.dataforseo.com/v3/appendix/user_data" 2>&1)
if echo "$DFS_TEST" | grep -q '"status_code":20000'; then
  log "DataForSEO: OK"
else
  warn "DataForSEO test failed: ${DFS_TEST:0:200}"
fi

log "Testing Anthropic..."
ANT_TEST=$(curl -s -X POST "https://api.anthropic.com/v1/messages" \
  -H "x-api-key: ${ANTHROPIC_API_KEY}" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d '{"model":"claude-haiku-4-6","max_tokens":10,"messages":[{"role":"user","content":"Hi"}]}' 2>&1)
if echo "$ANT_TEST" | grep -q '"type":"message"'; then
  log "Anthropic API: OK"
else
  warn "Anthropic API test failed: ${ANT_TEST:0:200}"
fi

log "Testing Telegram..."
TG_TEST=$(curl -s -X POST \
  "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
  -H "Content-Type: application/json" \
  -d "{\"chat_id\":\"${TELEGRAM_CHAT_ID}\",\"text\":\"✅ SEO Stack setup complete!\"}" 2>&1)
if echo "$TG_TEST" | grep -q '"ok":true'; then
  log "Telegram: OK"
else
  warn "Telegram test failed: ${TG_TEST:0:200}"
fi

# ── Test WordPress ────────────────────────────────────────────
log "Testing WordPress EN..."
WP_EN_TEST=$(curl -s "${WP_EN_URL}/wp-json/wp/v2/" 2>&1)
if echo "$WP_EN_TEST" | grep -q '"name"'; then
  log "WordPress EN: OK"
else
  warn "WordPress EN not responding: ${WP_EN_TEST:0:200}"
fi

log "Testing WordPress RU..."
WP_RU_TEST=$(curl -s "${WP_RU_URL}/wp-json/wp/v2/" 2>&1)
if echo "$WP_RU_TEST" | grep -q '"name"'; then
  log "WordPress RU: OK"
else
  warn "WordPress RU not responding: ${WP_RU_TEST:0:200}"
fi

echo ""
echo -e "${BOLD}${GREEN}Setup complete!${NC}"
echo ""
echo "Next steps:"
echo "  1. Open n8n: http://localhost:${N8N_PORT:-5678}"
echo "     Login: ${N8N_BASIC_AUTH_USER:-admin} / [your password]"
echo "  2. Import workflow: Settings → Import from file → n8n/workflow.json"
echo "  3. Configure credentials in n8n:"
echo "     - 'SEO Tracker Postgres' (PostgreSQL, port 5433)"
echo "     - 'DataForSEO Credentials' (HTTP Basic Auth)"
echo "     - 'Telegram Bot' (Telegram Bot API)"
echo "  4. Upload IndexNow key:"
echo "     - Copy wordpress/indexnow-key.txt to WordPress root of BOTH sites"
echo "     - Verify: ${WP_EN_URL}/indexnow-key.txt → should show your key"
echo "  5. Set up Telegram webhook for article review:"
echo "     - In Telegram: send /approve_1 or /reject_1 format"
echo "     - n8n webhook URL: http://YOUR_IP:5678/webhook/article-review"
echo "  6. Add SE Ranking project IDs to .env"
echo "  7. Activate workflow in n8n"
echo ""
echo "  Test keyword research manually:"
echo "    cd scripts && python3 keyword_research.py --test"
echo ""
echo -e "${YELLOW}n8n dashboard: http://localhost:${N8N_PORT:-5678}${NC}"
