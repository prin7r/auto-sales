#!/usr/bin/env bash
# =============================================================================
# Champion/Job-Change Tracker — One-Command Setup
# =============================================================================
set -euo pipefail

echo "==> Champion/Job-Change Tracker Setup"

command -v docker >/dev/null 2>&1 || { echo "ERROR: Docker is required"; exit 1; }

if [ ! -f .env ]; then
    echo "ERROR: .env file not found. Run: cp .env.example .env"
    exit 1
fi

set -a && source .env && set +a

required_vars=(ANTHROPIC_API_KEY POSTGRES_PASSWORD)
for var in "${required_vars[@]}"; do
    if [ -z "${!var:-}" ]; then
        echo "ERROR: Required variable $var is not set"
        exit 1
    fi
done

echo "==> Environment validated"
echo "==> Building Docker image..."
docker compose build --no-cache

echo "==> Starting Postgres..."
docker compose up -d postgres
timeout 60 bash -c 'until docker compose exec -T postgres pg_isready -U ${POSTGRES_USER:-tracker} -q; do sleep 1; done'
echo "    Postgres ready."

echo "==> Starting application and n8n..."
docker compose up -d app n8n

echo "==> Waiting for app health..."
timeout 60 bash -c 'until curl -sf http://localhost:${APP_PORT:-8001}/health; do sleep 2; done'
echo ""
echo "    Application healthy."

echo ""
echo "==================================================================="
echo "  Champion/Job-Change Tracker is running!"
echo "==================================================================="
echo ""
echo "  App health:   http://localhost:${APP_PORT:-8001}/health"
echo "  n8n UI:       http://localhost:5678 (admin / ${N8N_PASSWORD:-changeme})"
echo ""
echo "  Next steps:"
echo "  1. Import n8n workflow:"
echo "     Open http://localhost:5678 → Workflows → Import → n8n/workflow_champion_tracker.json"
echo ""
echo "  2. Export CRM contacts:"
echo "     python scripts/crm_export.py --crm=hubspot --output=contacts.csv"
echo "     python scripts/seed_contacts.py --file=contacts.csv"
echo ""
echo "  3. Configure LeadIQ webhook:"
echo "     URL: https://YOUR_N8N_DOMAIN/webhook/leadiq-job-change"
echo ""
echo "  4. Test with synthetic signal:"
echo "     python scripts/test_signal.py --contact='Иван Иванов' --new-company='NewCorp' --seed-contact"
echo ""
echo "==================================================================="
