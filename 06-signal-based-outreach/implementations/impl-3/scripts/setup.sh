#!/usr/bin/env bash
# AI Signal-to-Sequence Engine — One-command setup
set -euo pipefail

echo "=== AI Signal-to-Sequence Engine Setup ==="

command -v docker >/dev/null || { echo "ERROR: docker not installed"; exit 1; }

if [ ! -f .env ]; then
  echo "ERROR: .env not found. Run: cp .env.example .env && fill in values"
  exit 1
fi

source .env

REQUIRED_VARS=(ANTHROPIC_API_KEY INSTANTLY_API_KEY APOLLO_API_KEY DATABASE_URL REDIS_URL)
for var in "${REQUIRED_VARS[@]}"; do
  if [ -z "${!var:-}" ]; then
    echo "ERROR: $var not set in .env"
    exit 1
  fi
done

echo "[1/4] Building Docker images..."
docker compose build

echo "[2/4] Starting infrastructure..."
docker compose up -d db redis

echo "[3/4] Waiting for PostgreSQL..."
until docker compose exec -T db pg_isready -U "${POSTGRES_USER:-cosmos}" > /dev/null 2>&1; do
  sleep 2
done

echo "[4/4] Starting all services..."
docker compose up -d

echo ""
echo "=== Setup Complete ==="
echo "API:   http://localhost:8000"
echo "n8n:   http://localhost:5678"
echo "Docs:  http://localhost:8000/docs"
echo ""
echo "Test with a hiring signal:"
echo "  curl -X POST http://localhost:8000/api/signals \\"
echo "    -H 'Content-Type: application/json' \\"
echo "    -d '{\"signal_type\":\"hiring\",\"company_name\":\"Acme Corp\",\"company_domain\":\"acme.com\",\"signal_detail\":\"Hiring Marketing Analytics Manager\",\"contact_email\":\"marketing@acme.com\",\"language\":\"en\"}'"
