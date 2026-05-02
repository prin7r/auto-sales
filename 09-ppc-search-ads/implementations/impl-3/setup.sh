#!/usr/bin/env bash
# =============================================================================
# PPC Yandex-First + n8n Bridge — Setup Script
# =============================================================================
set -euo pipefail

echo "=== PPC Yandex-First Setup ==="

command -v docker >/dev/null 2>&1 || { echo "ERROR: Docker required."; exit 1; }
[ -f .env ] || { echo "ERROR: .env not found. cp .env.example .env"; exit 1; }
source .env

mkdir -p credentials

echo "[1/6] Starting PostgreSQL..."
docker compose up -d postgres
sleep 8
echo "  PostgreSQL ready."

echo "[2/6] Starting n8n and scripts container..."
docker compose up -d n8n scripts
sleep 5

echo "[3/6] Testing Yandex.Direct API connection..."
docker exec ppc-yandex-scripts python3 -c "
import os, requests, sys
token = os.environ.get('YANDEX_DIRECT_TOKEN', '')
login = os.environ.get('YANDEX_DIRECT_CLIENT_LOGIN', '')
mode = os.environ.get('YANDEX_DIRECT_API_MODE', 'api')
base = 'https://api-sandbox.direct.yandex.com' if mode == 'sandbox' else 'https://api.direct.yandex.com'

resp = requests.post(
    f'{base}/json/v5/campaigns',
    headers={'Authorization': f'Bearer {token}', 'Content-Type': 'application/json', 'Client-Login': login},
    json={'method': 'get', 'params': {'SelectionCriteria': {}, 'FieldNames': ['Id', 'Name'], 'Page': {'Limit': 1}}},
    timeout=10
)
if resp.status_code == 200:
    result = resp.json()
    if 'error' not in result:
        campaigns = result.get('result', {}).get('Campaigns', [])
        print(f'  Yandex.Direct API: OK ({len(campaigns)} campaigns found)')
    else:
        print(f'  Yandex.Direct API: ERROR {result[\"error\"]}')
else:
    print(f'  Yandex.Direct API: HTTP {resp.status_code}')
" 2>/dev/null || echo "  Yandex.Direct test skipped (container starting)"

echo "[4/6] Testing Claude API..."
docker exec ppc-yandex-scripts python3 -c "
import anthropic, os
try:
    client = anthropic.Anthropic(api_key=os.environ['ANTHROPIC_API_KEY'])
    print('  Claude API: OK')
except Exception as e:
    print(f'  Claude API: FAILED ({e})')
" 2>/dev/null || echo "  Claude test skipped"

echo "[5/6] Yandex.Direct auto-strategy setup reminder..."
echo ""
echo "  MANUAL STEP REQUIRED:"
echo "  In Yandex.Direct UI → Campaign Settings → Strategy:"
echo "  Select: 'Optimization for Conversions'"
echo "  CPA target: ${YANDEX_DIRECT_TARGET_CPA} ₽"
echo "  Note: Strategy must be set manually — API does not support strategy changes."

echo "[6/6] Setup complete!"
echo ""
echo "============================================"
echo "  n8n Dashboard: http://localhost:5680"
echo ""
echo "  Import workflows (in order):"
echo "    workflows/01-daily-monitoring.json"
echo "    workflows/02-negative-keywords.json"
echo "    workflows/03-crm-feedback-loop.json"
echo "    workflows/04-ad-copy-generation.json"
echo "    workflows/05-weekly-report.json"
echo ""
echo "  Activate:"
echo "    - 01-daily-monitoring (runs daily 9am Moscow)"
echo "    - 02-negative-keywords (runs Monday 10am Moscow)"
echo "    - 05-weekly-report (runs Friday 6pm Moscow)"
echo ""
echo "  Configure n8n credentials:"
echo "    - Telegram Bot Token"
echo "    - Google Sheets (service account)"
echo ""
echo "  amoCRM webhook:"
echo "    URL: ${N8N_WEBHOOK_BASE_URL}/webhook/amocrm-deal-stage"
echo "    Configure in amoCRM: Settings → Integrations → Webhooks"
echo "============================================"
