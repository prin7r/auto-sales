#!/usr/bin/env bash
# ============================================================
# LinkedIn AI-SDR Agent — Full Setup Script
# ============================================================
set -euo pipefail

echo "=== LinkedIn AI-SDR Agent Setup ==="

# Check prerequisites
command -v docker >/dev/null 2>&1 || { echo "ERROR: Docker required"; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "ERROR: Python 3 required"; exit 1; }
command -v pip >/dev/null 2>&1 || { echo "ERROR: pip required"; exit 1; }

# Check .env
if [ ! -f .env ]; then
  cp .env.example .env
  echo "Fill in .env with your API keys, then press Enter..."
  read -r
fi

set -a; source .env; set +a

# Python setup
echo "Setting up Python environment..."
python3 -m venv venv 2>/dev/null || true
source venv/bin/activate
pip install -q -r requirements.txt
echo "Python dependencies installed."

# Start Docker services
echo "Starting Docker services..."
docker compose up -d postgres n8n

# Wait for PostgreSQL
echo "Waiting for PostgreSQL..."
until docker exec linkedin-sdr-postgres pg_isready -U postgres 2>/dev/null; do
  sleep 2
done

# Apply schema
echo "Applying database schema..."
docker exec -i linkedin-sdr-postgres psql -U postgres -d linkedin_sdr < sql/001-agent-schema.sql
echo "Schema applied."

# Test tool connections
echo "Testing tool connections..."
python3 src/agent/sdr_agent.py --test-mode

echo ""
echo "=== Setup Complete ==="
echo ""
echo "IMPORTANT: Ensure these are running before production:"
echo "  1. linkedin-mcp-server: ./scripts/start-linkedin-mcp.sh"
echo "  2. webhook server: uvicorn src.api.webhook_server:app --port 3001"
echo "  3. n8n workflows imported and activated"
echo ""
echo "Safety reminder:"
echo "  - Max 10 LinkedIn reads/day (enforced in code)"
echo "  - Max 15–20 invitations/day (set in HeyReach settings)"
echo "  - Only runs 9 AM – 7 PM by default"
echo "  - Monitor SSI score weekly (linkedin.com/sales/ssi)"
