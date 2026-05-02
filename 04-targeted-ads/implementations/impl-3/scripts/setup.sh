#!/usr/bin/env bash
# AI Creative Factory — One-command setup
set -euo pipefail

echo "=== AI Creative Factory Setup ==="

# Check prerequisites
command -v docker >/dev/null || { echo "ERROR: docker not installed"; exit 1; }
command -v docker >/dev/null || { echo "ERROR: docker not installed"; exit 1; }
docker compose version >/dev/null 2>&1 || { echo "ERROR: docker compose plugin not found"; exit 1; }

# Validate .env exists
if [ ! -f .env ]; then
  echo "ERROR: .env file not found. Run: cp .env.example .env && fill in values"
  exit 1
fi

# Check required keys
set -a
source .env
set +a
REQUIRED_VARS=(OPENAI_API_KEY DATABASE_URL REDIS_URL)
for var in "${REQUIRED_VARS[@]}"; do
  if [ -z "${!var:-}" ]; then
    echo "ERROR: $var not set in .env"
    exit 1
  fi
done

echo "[1/4] Building Docker images..."
docker compose build --no-cache

echo "[2/4] Starting services..."
docker compose up -d db redis

echo "[3/4] Waiting for database to be ready..."
until docker compose exec -T db pg_isready -U "${POSTGRES_USER:-cosmos}" > /dev/null 2>&1; do
  echo "  Waiting for PostgreSQL..."
  sleep 2
done

echo "[4/4] Starting all services..."
docker compose up -d

echo ""
echo "=== Setup Complete ==="
echo "API:    http://localhost:8000"
echo "Flower: http://localhost:5555"
echo "Docs:   http://localhost:8000/docs"
echo ""
echo "Submit your first brief:"
echo "  curl -X POST http://localhost:8000/api/briefs \\"
echo "    -H 'Content-Type: application/json' \\"
echo "    -d '{\"icp\":\"CMO at B2B SaaS 50-200 employees\",\"offer\":\"Marketing analytics — free trial\",\"kpi\":\"demo_booked\",\"platforms\":[\"meta\",\"google\"],\"language\":\"ru\"}'"
