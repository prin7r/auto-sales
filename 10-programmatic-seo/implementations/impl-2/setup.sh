#!/usr/bin/env bash
# ==============================================================
# Hybrid Budget pSEO Stack — Setup Script
# ==============================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; NC='\033[0m'
log() { echo -e "${GREEN}[SETUP]${NC} $1"; }
warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
error() { echo -e "${RED}[ERROR]${NC} $1"; exit 1; }

log "Checking prerequisites..."
command -v docker >/dev/null 2>&1 || error "Docker not installed"
command -v python3 >/dev/null 2>&1 || error "Python 3 not installed"

[[ -f .env ]] || error ".env not found. Run: cp .env.example .env && nano .env"
set -a && source .env && set +a
log ".env loaded"

REQUIRED_VARS=(
  ANTHROPIC_API_KEY DATAFORSEO_LOGIN DATAFORSEO_PASSWORD
  WP_SITE_URL WP_USERNAME WP_APP_PASSWORD
  YANDEX_OAUTH_TOKEN YANDEX_USER_ID YANDEX_HOST_ID
  POSTGRES_PASSWORD N8N_BASIC_AUTH_PASSWORD
  SLACK_WEBHOOK_URL GSC_PROPERTY_URL INDEXNOW_KEY
)

missing=0
for var in "${REQUIRED_VARS[@]}"; do
  if [[ -z "${!var:-}" ]]; then
    warn "Missing: $var"
    missing=$((missing + 1))
  fi
done
[[ $missing -gt 0 ]] && error "$missing required variables missing in .env"
log "All required variables present"

log "Installing Python dependencies..."
cd scripts && pip3 install -q -r requirements.txt && cd ..
log "Python dependencies installed"

mkdir -p config
[[ -f config/gsc-service-account.json ]] || warn "Missing: config/gsc-service-account.json (required for GSC API)"
[[ -f config/sheets-service-account.json ]] || warn "Missing: config/sheets-service-account.json (required for Google Sheets sync)"

log "Testing DataForSEO API..."
DFS_TEST=$(curl -s -o /dev/null -w "%{http_code}" \
  --user "${DATAFORSEO_LOGIN}:${DATAFORSEO_PASSWORD}" \
  "https://api.dataforseo.com/v3/appendix/user_data")
[[ "$DFS_TEST" == "200" ]] && log "DataForSEO API: OK" || warn "DataForSEO returned HTTP $DFS_TEST"

log "Testing WordPress REST API..."
WP_TEST=$(curl -s -o /dev/null -w "%{http_code}" \
  -u "${WP_USERNAME}:${WP_APP_PASSWORD}" \
  "${WP_SITE_URL}/wp-json/wp/v2/posts?per_page=1")
[[ "$WP_TEST" == "200" ]] && log "WordPress API: OK" || warn "WordPress returned HTTP $WP_TEST"

log "Testing Claude API..."
CLAUDE_TEST=$(curl -s -o /dev/null -w "%{http_code}" \
  -X POST "https://api.anthropic.com/v1/messages" \
  -H "x-api-key: ${ANTHROPIC_API_KEY}" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d '{"model":"'"${CLAUDE_MODEL:-claude-sonnet-4-6}"'","max_tokens":10,"messages":[{"role":"user","content":"ping"}]}')
[[ "$CLAUDE_TEST" == "200" ]] && log "Claude API: OK" || warn "Claude returned HTTP $CLAUDE_TEST"

log "Testing Slack webhook..."
curl -s -X POST "$SLACK_WEBHOOK_URL" \
  -H "Content-Type: application/json" \
  -d '{"text":"pSEO Hybrid Stack setup complete. Pipeline ready."}' > /dev/null && log "Slack: OK"

log "Generating IndexNow key file..."
echo "${INDEXNOW_KEY}" > scripts/indexnow_key.txt
warn "Upload indexnow_key.txt to ${WP_SITE_URL}/${INDEXNOW_KEY}.txt"

log "Starting Docker services..."
docker compose up -d

log "Waiting for Postgres..."
until docker compose exec -T postgres pg_isready -U "${POSTGRES_USER:-pseo_stack}" > /dev/null 2>&1; do
  echo -n "."; sleep 2
done
echo ""

log "Applying database schema..."
docker compose exec -T postgres psql \
  -U "${POSTGRES_USER:-pseo_stack}" \
  -d "${POSTGRES_DB:-pseo_stack}" \
  -f /docker-entrypoint-initdb.d/01_schema.sql 2>/dev/null || true

echo ""
echo -e "${GREEN}============================================================${NC}"
echo -e "${GREEN}  pSEO Hybrid Stack — Setup Complete                        ${NC}"
echo -e "${GREEN}============================================================${NC}"
echo ""
echo "Next steps:"
echo "  1. Open n8n: http://localhost:${N8N_PORT:-5678}"
echo "  2. Import all 4 workflows from n8n-workflows/"
echo "  3. Upload ${INDEXNOW_KEY}.txt to ${WP_SITE_URL}/${INDEXNOW_KEY}.txt"
echo "  4. Install WordPress custom post type: wordpress/custom-post-type.php"
echo "  5. Run first keyword discovery:"
echo "     cd scripts && python keyword_discovery.py --limit=50"
echo "  6. Run first content generation:"
echo "     python content_generator.py --limit=3 --dry-run"
echo ""
