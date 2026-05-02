#!/usr/bin/env bash
# =============================================================================
# Cold Email Pipeline — Full Setup Script
# =============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

log() { echo -e "${GREEN}[setup]${NC} $1"; }
warn() { echo -e "${YELLOW}[warn]${NC} $1"; }
error() { echo -e "${RED}[error]${NC} $1"; exit 1; }

# ─── Preflight checks ─────────────────────────────────────────────────────────

log "Checking prerequisites..."

command -v docker >/dev/null 2>&1 || error "Docker not installed. Install from https://docs.docker.com/get-docker/"
command -v docker-compose >/dev/null 2>&1 || error "docker-compose not installed."

DOCKER_VERSION=$(docker --version | grep -oP '\d+\.\d+' | head -1)
log "Docker version: $DOCKER_VERSION"

# ─── Environment file ─────────────────────────────────────────────────────────

if [ ! -f "$ROOT_DIR/.env" ]; then
  warn ".env not found. Creating from .env.example..."
  cp "$ROOT_DIR/.env.example" "$ROOT_DIR/.env"
  echo ""
  echo -e "${YELLOW}⚠ IMPORTANT: Edit $ROOT_DIR/.env with your real API keys before continuing!${NC}"
  echo ""
  read -rp "Have you filled in .env? (y/N): " confirm
  if [[ "$confirm" != "y" && "$confirm" != "Y" ]]; then
    echo "Fill in .env and re-run setup.sh"
    exit 0
  fi
fi

# Source .env for validation
set -a
# shellcheck source=../.env.example
source "$ROOT_DIR/.env"
set +a

# ─── Validate critical env vars ───────────────────────────────────────────────

log "Validating environment variables..."

REQUIRED_VARS=(
  "ANTHROPIC_API_KEY"
  "SUPABASE_URL"
  "SUPABASE_SERVICE_ROLE_KEY"
  "N8N_BASIC_AUTH_PASSWORD"
  "N8N_ENCRYPTION_KEY"
  "TELEGRAM_BOT_TOKEN"
  "TELEGRAM_CHAT_ID"
)

MISSING=()
for var in "${REQUIRED_VARS[@]}"; do
  if [ -z "${!var:-}" ] || [[ "${!var}" == *"REPLACE_ME"* ]]; then
    MISSING+=("$var")
  fi
done

if [ ${#MISSING[@]} -gt 0 ]; then
  error "Missing or placeholder values in .env:\n$(printf '  - %s\n' "${MISSING[@]}")\nEdit $ROOT_DIR/.env and re-run."
fi

log "Environment variables OK"

# ─── Generate secure encryption key if placeholder ───────────────────────────

if grep -q "REPLACE_ME_32CHAR" "$ROOT_DIR/.env" 2>/dev/null; then
  NEW_KEY=$(openssl rand -hex 16)
  sed -i.bak "s/REPLACE_ME_32CHAR_RANDOM_STRING/$NEW_KEY/g" "$ROOT_DIR/.env"
  log "Generated N8N_ENCRYPTION_KEY: $NEW_KEY"
fi

# ─── Start Docker services ────────────────────────────────────────────────────

log "Starting Docker services (n8n + PostgreSQL)..."
cd "$ROOT_DIR"

docker-compose pull
docker-compose up -d

# Wait for n8n to be ready
log "Waiting for n8n to start..."
MAX_WAIT=60
WAIT=0
until curl -sf -o /dev/null "http://localhost:5678/healthz" 2>/dev/null; do
  if [ $WAIT -ge $MAX_WAIT ]; then
    error "n8n did not start within ${MAX_WAIT}s. Check: docker-compose logs n8n"
  fi
  sleep 2
  WAIT=$((WAIT + 2))
  echo -n "."
done
echo ""
log "n8n is running"

# Wait for PostgreSQL
log "Waiting for PostgreSQL to be ready..."
WAIT=0
until docker exec cold-email-postgres pg_isready -U postgres >/dev/null 2>&1; do
  if [ $WAIT -ge 30 ]; then
    error "PostgreSQL did not start within 30s. Check: docker-compose logs postgres"
  fi
  sleep 2
  WAIT=$((WAIT + 2))
  echo -n "."
done
echo ""
log "PostgreSQL is ready"

# ─── Initialize database ──────────────────────────────────────────────────────

log "Initializing database schema..."

docker exec -i cold-email-postgres psql -U postgres -d cosdb < "$ROOT_DIR/sql/001-schema.sql" \
  && log "Schema applied" \
  || warn "Schema may already exist (ignore if re-running)"

docker exec -i cold-email-postgres psql -U postgres -d cosdb < "$ROOT_DIR/sql/002-views.sql" \
  && log "Views applied" \
  || warn "Views may already exist"

read -rp "Load sample test leads? (y/N): " load_seed
if [[ "$load_seed" == "y" || "$load_seed" == "Y" ]]; then
  docker exec -i cold-email-postgres psql -U postgres -d cosdb < "$ROOT_DIR/sql/003-seed.sql"
  log "Test leads loaded"
fi

# ─── Summary ──────────────────────────────────────────────────────────────────

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${GREEN}Setup complete!${NC}"
echo ""
echo "  n8n UI:          http://localhost:5678"
echo "  pgAdmin UI:      http://localhost:5050 (run: docker-compose --profile tools up -d)"
echo ""
echo "Next steps:"
echo "  1. Open n8n: http://localhost:5678"
echo "  2. Import workflows from n8n-workflows/"
echo "  3. Configure credentials in n8n Settings → Credentials"
echo "  4. Run: ./scripts/dns-checklist.sh <your-domain>"
echo "  5. Import leads: ./scripts/import-leads.sh leads.csv global"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
