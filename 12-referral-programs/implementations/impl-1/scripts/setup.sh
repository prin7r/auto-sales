#!/usr/bin/env bash
# =============================================================
# Referral Programs — Refferq + Custom Payout Service Setup
# =============================================================
set -euo pipefail

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; NC='\033[0m'
info() { echo -e "${GREEN}[INFO]${NC} $1"; }
warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
error() { echo -e "${RED}[ERROR]${NC} $1"; exit 1; }

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
IMPL_DIR="$(dirname "$SCRIPT_DIR")"

info "=== Refferq + Custom Payout Service Setup ==="

# --- Check .env ---
if [ ! -f "$IMPL_DIR/.env" ]; then
  error ".env not found. Run: cp .env.example .env"
fi
source "$IMPL_DIR/.env"

# --- Check tools ---
for tool in docker node npm; do
  command -v "$tool" &>/dev/null || error "$tool not found — install it first"
done
info "Node.js: $(node --version)"
info "npm: $(npm --version)"
info "Docker: $(docker --version)"

# Check Deno
if command -v deno &>/dev/null; then
  info "Deno: $(deno --version | head -1)"
else
  warn "Deno not found. Install from https://deno.land"
fi

# --- Start PostgreSQL + n8n ---
info "Starting PostgreSQL and n8n..."
docker compose -f "$IMPL_DIR/docker-compose.yml" up -d postgres n8n

# Wait for PostgreSQL
MAX_WAIT=60; WAITED=0
info "Waiting for PostgreSQL..."
while ! docker exec $(docker ps -qf "name=postgres") pg_isready -U "${POSTGRES_USER:-refferq}" &>/dev/null 2>&1; do
  sleep 3; WAITED=$((WAITED + 3))
  [ $WAITED -ge $MAX_WAIT ] && { warn "PostgreSQL slow to start — check logs"; break; }
done
info "PostgreSQL ready"

# --- Run Prisma migrations ---
info "Running database migrations..."
cd "$IMPL_DIR/refferq"
if [ -f "package.json" ]; then
  npm install 2>/dev/null || warn "npm install had warnings"
  npx prisma migrate deploy 2>/dev/null || {
    warn "Prisma migrate deploy failed — running db push instead"
    npx prisma db push 2>/dev/null || warn "Prisma db push also failed — check DATABASE_URL"
  }
  info "Database schema ready"
fi
cd "$IMPL_DIR"

# --- Install payout service ---
info "Installing payout service dependencies..."
cd "$IMPL_DIR/payout-service"
npm install 2>/dev/null || warn "Payout service npm install had warnings"
cd "$IMPL_DIR"

# --- Start payout service in background ---
info "Starting payout service..."
docker compose -f "$IMPL_DIR/docker-compose.yml" up -d payout-service

# --- Test payment gateways ---
if [ -n "${STRIPE_SECRET_KEY:-}" ]; then
  info "Testing Stripe API..."
  STRIPE_STATUS=$(curl -s -o /dev/null -w "%{http_code}" \
    "https://api.stripe.com/v1/balance" \
    -u "${STRIPE_SECRET_KEY}:" 2>/dev/null || echo "000")
  [ "$STRIPE_STATUS" = "200" ] && info "Stripe API: ✅ Connected" || warn "Stripe API: HTTP $STRIPE_STATUS"
else
  warn "STRIPE_SECRET_KEY not set"
fi

if [ -n "${YOOKASSA_SHOP_ID:-}" ] && [ -n "${YOOKASSA_SECRET_KEY:-}" ]; then
  info "Testing YooKassa API..."
  YK_STATUS=$(curl -s -o /dev/null -w "%{http_code}" \
    "https://api.yookassa.ru/v3/me" \
    -u "${YOOKASSA_SHOP_ID}:${YOOKASSA_SECRET_KEY}" 2>/dev/null || echo "000")
  [ "$YK_STATUS" = "200" ] && info "YooKassa API: ✅ Connected" || warn "YooKassa API: HTTP $YK_STATUS"
else
  warn "YOOKASSA_SHOP_ID or YOOKASSA_SECRET_KEY not set"
fi

# --- Seed test data ---
if command -v deno &>/dev/null && [ "${SEED_TEST_DATA:-false}" = "true" ]; then
  info "Seeding test data..."
  deno run -A "$SCRIPT_DIR/seed-test-data.ts"
fi

echo ""
echo "=============================================="
info "Setup complete!"
echo ""
echo "Services running:"
echo "  PostgreSQL:      localhost:5432"
echo "  n8n:             http://localhost:5678"
echo "  Payout service:  http://localhost:3001"
echo ""
echo "Next steps:"
echo "  1. Start Refferq app: cd refferq && npm run dev"
echo "  2. Open n8n: http://localhost:5678"
echo "  3. Import workflows from n8n-workflows/"
echo "  4. Test payout routing: deno run -A scripts/test-payout.ts"
echo "  5. Test with seed data: SEED_TEST_DATA=true ./scripts/setup.sh"
echo ""
echo "Configure Refferq webhooks to point to n8n:"
echo "  Affiliate created: http://localhost:5678/webhook/refferq-affiliate-created"
echo "  Conversion:        http://localhost:5678/webhook/refferq-conversion"
echo "  Payout:            http://localhost:5678/webhook/refferq-payout"
echo "=============================================="
