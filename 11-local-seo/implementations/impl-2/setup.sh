#!/usr/bin/env bash
# ==============================================================
# SE Ranking + n8n Local SEO Suite — Setup Script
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
  ANTHROPIC_API_KEY
  SE_RANKING_API_KEY SE_RANKING_PROJECT_ID
  GBP_CLIENT_ID GBP_CLIENT_SECRET GBP_REFRESH_TOKEN GBP_LOCATION_ID
  YANDEX_OAUTH_TOKEN YANDEX_COMPANY_ID
  TELEGRAM_BOT_TOKEN TELEGRAM_CHAT_ID
  POSTGRES_PASSWORD N8N_BASIC_AUTH_PASSWORD
)

missing=0
for var in "${REQUIRED_VARS[@]}"; do
  if [[ -z "${!var:-}" ]]; then
    warn "Missing: $var"
    missing=$((missing + 1))
  fi
done
[[ $missing -gt 0 ]] && error "$missing required variables missing"
log "All required variables present"

log "Installing Python dependencies..."
cd scripts && pip3 install -q -r requirements.txt && cd ..
log "Python dependencies installed"

mkdir -p config
[[ -f config/sheets-service-account.json ]] || warn "Missing: config/sheets-service-account.json (required for Google Sheets)"

log "Testing SE Ranking API..."
SE_TEST=$(curl -s -o /dev/null -w "%{http_code}" \
  -H "Authorization: Token ${SE_RANKING_API_KEY}" \
  "https://api.seranking.com/v2/site/${SE_RANKING_PROJECT_ID}/")
[[ "$SE_TEST" == "200" ]] && log "SE Ranking API: OK" || warn "SE Ranking returned HTTP $SE_TEST — check API key and project ID"

log "Testing GBP API (token refresh)..."
GBP_TEST=$(curl -s -o /dev/null -w "%{http_code}" \
  -X POST "https://oauth2.googleapis.com/token" \
  -d "client_id=${GBP_CLIENT_ID}&client_secret=${GBP_CLIENT_SECRET}&refresh_token=${GBP_REFRESH_TOKEN}&grant_type=refresh_token")
[[ "$GBP_TEST" == "200" ]] && log "GBP OAuth: OK" || warn "GBP OAuth returned HTTP $GBP_TEST — check GBP credentials"

log "Testing Yandex Business API..."
YB_TEST=$(curl -s -o /dev/null -w "%{http_code}" \
  -H "Authorization: OAuth ${YANDEX_OAUTH_TOKEN}" \
  "https://api.business.yandex.ru/v1/companies/${YANDEX_COMPANY_ID}")
[[ "$YB_TEST" == "200" ]] && log "Yandex Business API: OK" || warn "Yandex Business API returned HTTP $YB_TEST"

log "Testing Claude API..."
CLAUDE_TEST=$(curl -s -o /dev/null -w "%{http_code}" \
  -X POST "https://api.anthropic.com/v1/messages" \
  -H "x-api-key: ${ANTHROPIC_API_KEY}" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d '{"model":"'"${CLAUDE_MODEL:-claude-sonnet-4-6}"'","max_tokens":10,"messages":[{"role":"user","content":"ping"}]}')
[[ "$CLAUDE_TEST" == "200" ]] && log "Claude API: OK" || warn "Claude API returned HTTP $CLAUDE_TEST"

log "Testing Telegram bot..."
TG_TEST=$(curl -s "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/getMe" | python3 -c "import sys,json; d=json.load(sys.stdin); print('OK' if d.get('ok') else 'FAIL')")
if [[ "$TG_TEST" == "OK" ]]; then
  log "Telegram bot: OK"
  curl -s -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
    -H "Content-Type: application/json" \
    -d "{\"chat_id\":\"${TELEGRAM_CHAT_ID}\",\"text\":\"SE Ranking + n8n Local SEO setup complete.\"}" > /dev/null
else
  warn "Telegram bot test failed"
fi

log "Starting Docker services..."
docker compose up -d

log "Waiting for Postgres..."
until docker compose exec -T postgres pg_isready -U "${POSTGRES_USER:-local_seo}" > /dev/null 2>&1; do
  echo -n "."; sleep 2
done
echo ""

log "Applying database schema..."
docker compose exec -T postgres psql \
  -U "${POSTGRES_USER:-local_seo}" \
  -d "${POSTGRES_DB:-local_seo}" \
  -f /docker-entrypoint-initdb.d/01_schema.sql 2>/dev/null || true
log "Database schema applied"

echo ""
echo -e "${GREEN}============================================================${NC}"
echo -e "${GREEN}  SE Ranking + n8n Local SEO — Setup Complete              ${NC}"
echo -e "${GREEN}============================================================${NC}"
echo ""
echo "Next steps:"
echo "  1. If Yandex OAuth token needs refresh:"
echo "     cd scripts && python yandex_oauth.py"
echo "  2. Open n8n: http://localhost:${N8N_PORT:-5678}"
echo "  3. Import all 4 workflows from n8n-workflows/"
echo "  4. Test GBP posting: python3 scripts/gbp_poster.py --dry-run"
echo "  5. Test Yandex posting: python3 scripts/yandex_poster.py --dry-run"
echo "  6. Test review monitor: python3 scripts/review_responder.py --report"
echo "  7. Preview rank report: python3 scripts/se_ranking_reporter.py --preview"
echo ""
