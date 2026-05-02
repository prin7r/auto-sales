#!/usr/bin/env bash
# ============================================================
# Cold Email Hybrid Enterprise — Full Setup Script
# ============================================================
set -euo pipefail

echo "=== Cold Email Hybrid Enterprise Setup ==="

# Check prerequisites
command -v docker >/dev/null 2>&1 || { echo "ERROR: Docker not installed"; exit 1; }
command -v node >/dev/null 2>&1 || { echo "ERROR: Node.js not installed"; exit 1; }
command -v psql >/dev/null 2>&1 || { echo "WARNING: psql not in PATH — install PostgreSQL client"; }

# Check .env
if [ ! -f .env ]; then
  echo "Copying .env.example to .env..."
  cp .env.example .env
  echo "IMPORTANT: Fill in your API keys in .env before continuing!"
  echo "Press Enter when ready, or Ctrl+C to exit"
  read -r
fi

# Load env
set -a
source .env
set +a

# Install npm dependencies
echo "Installing npm dependencies..."
npm install

# Start Docker services
echo "Starting Docker services..."
docker compose up -d postgres redis n8n

# Wait for PostgreSQL
echo "Waiting for PostgreSQL..."
until docker exec cold-email-postgres pg_isready -U postgres 2>/dev/null; do
  sleep 2
done
echo "PostgreSQL ready."

# Create n8n database
docker exec cold-email-postgres psql -U postgres -c "CREATE DATABASE n8n;" 2>/dev/null || true

# Apply database migrations
echo "Applying database migrations..."
docker exec -i cold-email-postgres psql -U postgres -d cold_email < sql/001-schema.sql
docker exec -i cold-email-postgres psql -U postgres -d cold_email < sql/002-supabase-events.sql
docker exec -i cold-email-postgres psql -U postgres -d cold_email < sql/003-analytics-views.sql

echo "Database migrations applied."

# Build TypeScript
echo "Building TypeScript..."
npm run build 2>/dev/null || echo "Build skipped (tsx for dev mode)"

# Import n8n workflows
echo "Importing n8n workflows..."
sleep 5 # Wait for n8n to start

N8N_URL="${N8N_HOST:-http://localhost:5678}"

for workflow_file in n8n-workflows/*.json; do
  workflow_name=$(basename "$workflow_file" .json)
  echo "  Importing: $workflow_name"

  response=$(curl -s -X POST \
    -H "Content-Type: application/json" \
    -H "X-N8N-API-KEY: ${N8N_API_KEY:-}" \
    -u "${N8N_USER:-admin}:${N8N_PASSWORD:-adminpassword}" \
    "$N8N_URL/api/v1/workflows" \
    -d @"$workflow_file" 2>/dev/null)

  if echo "$response" | grep -q '"id"'; then
    echo "    ✓ Imported successfully"
  else
    echo "    ✗ Import failed: $response"
  fi
done

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Services running:"
echo "  - n8n:       http://localhost:5678 (admin:adminpassword)"
echo "  - Metabase:  http://localhost:3001 (setup on first visit)"
echo "  - API:       http://localhost:3000"
echo ""
echo "Next steps:"
echo "  1. Configure Coldy.ai: connect Yandex 360 mailboxes + start warmup"
echo "  2. Configure Instantly.ai: connect Google Workspace + start warmup"
echo "  3. Enable n8n workflows (activate in n8n UI)"
echo "  4. Import first leads from Trigga.ru (RU) and Apollo.io (Global)"
echo "  5. Run: ./scripts/warmup-check.sh to verify warmup status"
echo ""
echo "IMPORTANT: Do not send emails until mailboxes have warmed up for 14–21 days!"
