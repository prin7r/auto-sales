#!/usr/bin/env bash
# Test Apify actor connections
set -euo pipefail

if [ ! -f .env ]; then
  echo "ERROR: .env not found. Run setup.sh first."
  exit 1
fi

set -a; source .env; set +a

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "=== Testing Apify actor connections ==="
cd "$PROJECT_DIR"
python3 src/collectors/apify_collector.py --test

echo ""
echo "=== Testing API server connectivity ==="
if curl -s -o /dev/null -w "%{http_code}" "http://localhost:3002/health" | grep -q "200"; then
  echo "  API server: OK (http://localhost:3002)"
else
  echo "  API server: NOT running — start with: uvicorn src.api.server:app --port 3002"
fi
