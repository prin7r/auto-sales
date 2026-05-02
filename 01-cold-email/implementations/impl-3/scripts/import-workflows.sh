#!/usr/bin/env bash
# Import all n8n workflows via API
set -euo pipefail

set -a; source .env 2>/dev/null || true; set +a

N8N_URL="${N8N_HOST:-http://localhost:5678}"
N8N_USER="${N8N_USER:-admin}"
N8N_PASS="${N8N_PASSWORD:-adminpassword}"

echo "Importing n8n workflows from n8n-workflows/..."

for wf in n8n-workflows/*.json; do
  name=$(basename "$wf" .json)
  echo -n "  Importing $name... "

  response=$(curl -s -X POST \
    "${N8N_URL}/api/v1/workflows" \
    -H "Content-Type: application/json" \
    -H "X-N8N-API-KEY: ${N8N_API_KEY:-}" \
    -u "${N8N_USER}:${N8N_PASS}" \
    -d @"$wf" 2>/dev/null)

  if echo "$response" | python3 -c "import json,sys; d=json.load(sys.stdin); print('OK' if d.get('id') else 'FAIL: ' + str(d))" 2>/dev/null; then
    true
  else
    echo "Failed (check n8n is running at $N8N_URL)"
  fi
done

echo ""
echo "Done. Activate workflows in n8n UI: $N8N_URL"
