#!/usr/bin/env bash
# Import all n8n workflows via n8n REST API
set -euo pipefail

N8N_URL="${N8N_HOST:-http://localhost:5680}"
N8N_USER="${N8N_USER:-admin}"
N8N_PASS="${N8N_PASSWORD:-adminpassword}"

WORKFLOW_DIR="$(dirname "$0")/../n8n-workflows"

echo "Importing n8n workflows from ${WORKFLOW_DIR}..."

for wf in "$WORKFLOW_DIR"/*.json; do
  name=$(basename "$wf" .json)
  echo "  Importing: $name"
  http_code=$(curl -s -o /dev/null -w "%{http_code}" \
    -X POST "${N8N_URL}/api/v1/workflows" \
    -H "Content-Type: application/json" \
    -u "${N8N_USER}:${N8N_PASS}" \
    -d @"$wf")
  if [[ "$http_code" == "200" || "$http_code" == "201" ]]; then
    echo "    OK (HTTP $http_code)"
  else
    echo "    WARN: HTTP $http_code for $name — import manually in n8n UI"
  fi
done

echo "Done. Open n8n at ${N8N_URL} to activate workflows."
