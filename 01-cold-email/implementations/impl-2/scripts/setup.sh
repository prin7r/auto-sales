#!/usr/bin/env bash
# Cold Email Engine — Setup Script
# Usage: ./scripts/setup.sh
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

echo "=== Cold Email Engine Setup ==="
echo "Root: $ROOT_DIR"
echo ""

# ── Prereqs check ─────────────────────────────────────────────────────────────

check_cmd() {
  if ! command -v "$1" &>/dev/null; then
    echo "ERROR: '$1' not found. Please install it first."
    exit 1
  fi
}

check_cmd node
check_cmd pnpm
check_cmd docker
check_cmd docker-compose

NODE_VERSION=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
if [ "$NODE_VERSION" -lt 22 ]; then
  echo "ERROR: Node.js 22+ required (found $NODE_VERSION)"
  exit 1
fi

echo "[1/7] Prerequisites OK"

# ── Environment ───────────────────────────────────────────────────────────────

if [ ! -f "$ROOT_DIR/.env" ]; then
  cp "$ROOT_DIR/.env.example" "$ROOT_DIR/.env"
  echo "[2/7] Created .env from .env.example — EDIT IT NOW before continuing"
  echo ""
  echo "  Required keys to set:"
  echo "    ANTHROPIC_API_KEY"
  echo "    YANDEX_MAILBOXES"
  echo "    GOOGLE_MAILBOXES"
  echo "    TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT_ID"
  echo "    ZEROBOUNCE_API_KEY"
  echo ""
  read -p "Press Enter after editing .env to continue..."
else
  echo "[2/7] .env already exists"
fi

# ── Install dependencies ──────────────────────────────────────────────────────

echo "[3/7] Installing dependencies..."
cd "$ROOT_DIR"
pnpm install --frozen-lockfile 2>/dev/null || pnpm install

echo "[4/7] Building packages..."
pnpm build

# ── Start infrastructure ──────────────────────────────────────────────────────

echo "[5/7] Starting Docker services (PostgreSQL + Redis)..."
cd "$ROOT_DIR/infra"
docker-compose up -d postgres redis

# Wait for PostgreSQL
echo "  Waiting for PostgreSQL to be ready..."
for i in {1..30}; do
  if docker-compose exec -T postgres pg_isready -U postgres &>/dev/null; then
    echo "  PostgreSQL ready!"
    break
  fi
  if [ $i -eq 30 ]; then
    echo "ERROR: PostgreSQL failed to start"
    exit 1
  fi
  sleep 2
done

# ── Database migrations ───────────────────────────────────────────────────────

echo "[6/7] Running database migrations..."
cd "$ROOT_DIR"

# Source .env for DATABASE_URL
set -o allexport
source "$ROOT_DIR/.env"
set +o allexport

# Run Prisma migrations
pnpm db:generate
pnpm db:migrate

echo "[7/7] Setup complete!"
echo ""
echo "=== Start the engine ==="
echo ""
echo "  Development:"
echo "    Terminal 1: pnpm --filter @engine/api dev"
echo "    Terminal 2: pnpm --filter @engine/queue run worker"
echo ""
echo "  Production (Docker):"
echo "    cd infra && docker-compose up -d"
echo ""
echo "  Import leads from CSV:"
echo "    node -e \"import('@engine/lead-ingestion').then(m => m.importFromCsv('./data/leads.csv', 'GLOBAL').then(console.log))\""
echo ""
echo "  API:"
echo "    http://localhost:3001/health"
echo "    http://localhost:3001/api/analytics/campaigns  (Bearer: \$API_SECRET)"
echo ""
echo "  Grafana dashboard: http://localhost:3000 (admin/admin)"
