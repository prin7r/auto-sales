#!/usr/bin/env bash
# WhatsApp Global Outreach — One-command setup
set -euo pipefail

echo "=== WhatsApp Global Outreach Setup ==="

command -v docker >/dev/null || { echo "ERROR: docker not installed"; exit 1; }

if [ ! -f .env ]; then
  echo "ERROR: .env not found. Run: cp .env.example .env && fill in values"
  exit 1
fi

source .env

REQUIRED_VARS=(META_WHATSAPP_PHONE_NUMBER_ID META_WHATSAPP_ACCESS_TOKEN META_WEBHOOK_VERIFY_TOKEN ANTHROPIC_API_KEY DATABASE_URL)
for var in "${REQUIRED_VARS[@]}"; do
  if [ -z "${!var:-}" ]; then
    echo "ERROR: $var not set in .env"
    exit 1
  fi
done

echo "[1/5] Building Docker images..."
docker-compose build

echo "[2/5] Starting database and redis..."
docker-compose up -d db redis

echo "[3/5] Waiting for PostgreSQL..."
until docker-compose exec -T db pg_isready -U "${POSTGRES_USER:-cosmos}" > /dev/null 2>&1; do
  sleep 2
done

echo "[4/5] Starting all services..."
docker-compose up -d

echo "[5/5] Submitting WhatsApp templates..."
sleep 5
docker-compose exec api python scripts/submit_templates.py || echo "WARNING: Template submission failed — submit manually"

echo ""
echo "=== Setup Complete ==="
echo "API:       http://localhost:8000"
echo "n8n:       http://localhost:5678"
echo "Docs:      http://localhost:8000/docs"
echo ""
echo "Next steps:"
echo "1. Point your Meta webhook to: https://YOUR_DOMAIN/webhook/whatsapp"
echo "2. Verify token: ${META_WEBHOOK_VERIFY_TOKEN}"
echo "3. Set up CTWA Google Ads campaign pointing to your WhatsApp number"
echo "4. Import n8n workflows: http://localhost:5678 → Import from file"
