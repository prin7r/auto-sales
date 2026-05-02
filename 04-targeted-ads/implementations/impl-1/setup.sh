#!/usr/bin/env bash
# ============================================================
# Full Russian Stack — Setup Script
# ============================================================
set -euo pipefail

IMPL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "=== Full Russian Stack Setup ==="
echo "Directory: $IMPL_DIR"
echo ""

# 1. Check .env
if [ ! -f "$IMPL_DIR/.env" ]; then
  echo "[1/6] Creating .env from .env.example..."
  cp "$IMPL_DIR/.env.example" "$IMPL_DIR/.env"
  echo "      IMPORTANT: Edit .env and fill in your API keys before continuing."
  echo "      Required: AMOCRM_*, ROISTAT_*, YANDEX_*, VK_ADS_*, TELEGRAM_*, ELAMA_*"
  echo ""
  read -p "Press ENTER after you have filled in .env to continue..."
else
  echo "[1/6] .env found — skipping copy"
fi

# 2. Check Docker
echo "[2/6] Checking Docker..."
if ! command -v docker &>/dev/null; then
  echo "ERROR: Docker is not installed. Install from https://docs.docker.com/get-docker/"
  exit 1
fi
if ! docker info &>/dev/null; then
  echo "ERROR: Docker daemon is not running. Start Docker Desktop or 'sudo systemctl start docker'"
  exit 1
fi
echo "      Docker OK"

# 3. Build images
echo "[3/6] Building Docker images..."
cd "$IMPL_DIR"
docker compose build --quiet

# 4. Start services
echo "[4/6] Starting services (db, redis, api, worker, beat)..."
docker compose up -d db redis
echo "      Waiting for DB to be ready..."
sleep 5

# 5. Run DB migrations
echo "[5/6] Running database migrations..."
docker compose run --rm api alembic upgrade head
echo "      Migrations applied."

# 6. Start remaining services
echo "[6/6] Starting api, worker, beat, flower..."
docker compose up -d api worker beat flower

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Services running:"
echo "  API:         http://localhost:8000"
echo "  API Docs:    http://localhost:8000/docs"
echo "  Flower:      http://localhost:5555"
echo ""
echo "Quick tests:"
echo "  curl http://localhost:8000/health"
echo "  curl -X POST http://localhost:8000/api/report"
echo "  curl -X POST http://localhost:8000/api/budget-rebalance"
echo ""
echo "View logs:"
echo "  docker compose logs -f api"
echo "  docker compose logs -f worker"
echo ""
echo "Stop:"
echo "  docker compose down"
