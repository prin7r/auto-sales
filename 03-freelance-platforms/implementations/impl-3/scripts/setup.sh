#!/usr/bin/env bash
# ============================================================
# Freelance Intelligence Platform — Full Setup Script
# ============================================================
set -euo pipefail

echo "=== Freelance Intelligence Platform Setup ==="

# Check prerequisites
command -v docker >/dev/null 2>&1 || { echo "ERROR: Docker required"; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "ERROR: Python 3 required"; exit 1; }

# Check .env
if [ ! -f .env ]; then
  cp .env.example .env
  echo "Fill in .env (especially APIFY_API_TOKEN, ANTHROPIC_API_KEY, TAVILY_API_KEY)"
  echo "Press Enter when ready..."
  read -r
fi

set -a; source .env; set +a

# Python setup
echo "Setting up Python environment..."
python3 -m venv venv 2>/dev/null || true
source venv/bin/activate
pip install -q -r requirements.txt

# Start Docker services
echo "Starting Docker services (PostgreSQL, n8n, Metabase)..."
docker compose up -d postgres n8n metabase

# Wait for PostgreSQL
echo "Waiting for PostgreSQL..."
until docker exec freelance-intel-postgres pg_isready -U postgres 2>/dev/null; do
  sleep 2
done

# Create additional databases
docker exec freelance-intel-postgres psql -U postgres -c "CREATE DATABASE n8n_freelance;" 2>/dev/null || true
docker exec freelance-intel-postgres psql -U postgres -c "CREATE DATABASE metabase_freelance;" 2>/dev/null || true

# Apply schema
echo "Applying database schema..."
docker exec -i freelance-intel-postgres psql -U postgres -d freelance_intelligence < sql/001-schema.sql
docker exec -i freelance-intel-postgres psql -U postgres -d freelance_intelligence < sql/002-views.sql

# Load company knowledge base
echo "Loading company knowledge base..."
python3 -c "from src.intelligence.load_company_kb import load_kb; count = load_kb(); print(f'  Loaded {count} KB entries')"

# Test Apify connection
echo "Testing Apify connection..."
python3 src/collectors/apify_collector.py --test

# Import n8n workflows
echo "Importing n8n workflows..."
sleep 5

for wf in n8n-workflows/*.json; do
  echo "  Importing: $(basename $wf .json)"
  curl -s -X POST \
    -H "Content-Type: application/json" \
    -H "X-N8N-API-KEY: ${N8N_API_KEY:-}" \
    -u "${N8N_USER:-admin}:${N8N_PASSWORD:-adminpassword}" \
    "http://localhost:5680/api/v1/workflows" \
    -d @"$wf" > /dev/null 2>&1 && echo "    ✓" || echo "    ✗ failed"
done

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Services:"
echo "  - n8n:      http://localhost:5680"
echo "  - Metabase: http://localhost:3003 (connect to PostgreSQL on setup)"
echo "  - API:      http://localhost:3002"
echo ""
echo "Next steps:"
echo "  1. Connect Metabase to PostgreSQL: host=postgres, db=freelance_intelligence"
echo "  2. Build dashboards from views: v_top_opportunities, v_proposal_performance, v_budget_map"
echo "  3. Enable n8n workflows (activate in n8n UI)"
echo "  4. Configure WorkSonar.ru for RU platforms"
echo "  5. Run first digest: uvicorn src.api.server:app --port 3002"
echo ""
echo "Update company-kb/ YAML files and re-run load_company_kb.py to refresh portfolio"
