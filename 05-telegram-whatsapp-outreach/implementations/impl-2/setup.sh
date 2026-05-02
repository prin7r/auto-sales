#!/usr/bin/env bash
# =============================================================================
# AI Sales Agent — One-Command Setup
# =============================================================================
set -euo pipefail

echo "==> AI Sales Agent Setup"

# Check prerequisites
command -v docker >/dev/null 2>&1 || { echo "ERROR: Docker is required"; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "ERROR: Python 3 is required"; exit 1; }

# Check .env exists
if [ ! -f .env ]; then
    echo "ERROR: .env file not found. Run: cp .env.example .env and fill in your keys."
    exit 1
fi

# Load env to validate critical keys
set -a && source .env && set +a

required_vars=(
    ANTHROPIC_API_KEY
    TELEGRAM_BOT_TOKEN
    POSTGRES_PASSWORD
    REDIS_URL
)

for var in "${required_vars[@]}"; do
    if [ -z "${!var:-}" ]; then
        echo "ERROR: Required variable $var is not set in .env"
        exit 1
    fi
done

echo "==> Environment validated"

# Build Docker image
echo "==> Building Docker image..."
docker compose build --no-cache

# Start dependencies first
echo "==> Starting dependencies (Postgres + Redis)..."
docker compose up -d postgres redis

# Wait for Postgres to be ready
echo "==> Waiting for Postgres..."
timeout 60 bash -c 'until docker compose exec -T postgres pg_isready -U ${POSTGRES_USER:-agent} -q; do sleep 1; done'
echo "    Postgres ready."

# Wait for Redis
echo "==> Waiting for Redis..."
timeout 30 bash -c 'until docker compose exec -T redis redis-cli ping | grep -q PONG; do sleep 1; done'
echo "    Redis ready."

# Start application
echo "==> Starting application..."
docker compose up -d app

# Wait for app health
echo "==> Waiting for application health check..."
timeout 60 bash -c 'until curl -sf http://localhost:${APP_PORT:-8000}/health; do sleep 2; done'
echo ""
echo "    Application healthy."

# Seed knowledge base
echo "==> Seeding knowledge base..."
docker compose exec app python scripts/seed_knowledge_base.py

echo ""
echo "==================================================================="
echo "  AI Sales Agent is running!"
echo "==================================================================="
echo ""
echo "  Health check:   http://localhost:${APP_PORT:-8000}/health"
echo "  Webhook URL:    ${WEBHOOK_BASE_URL:-https://your-domain.com}"
echo ""
echo "  Next steps:"
echo "  1. Set Telegram webhook:"
echo "     curl -X POST 'https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/setWebhook'"
echo "          -d 'url=${WEBHOOK_BASE_URL:-https://your-domain.com}/webhook/telegram'"
echo ""
echo "  2. Configure WhatsApp webhook in Meta Developer Console:"
echo "     URL: ${WEBHOOK_BASE_URL:-https://your-domain.com}/webhook/whatsapp"
echo "     Verify token: (from WA_WEBHOOK_VERIFY_TOKEN in .env)"
echo ""
echo "  3. Run synthetic test conversations:"
echo "     docker compose exec app python scripts/test_conversations.py"
echo ""
echo "==================================================================="
