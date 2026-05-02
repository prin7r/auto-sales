#!/usr/bin/env bash
# =============================================================================
# SEO Content Factory — Setup Script
# =============================================================================
set -euo pipefail

echo "=== SEO Content Factory Setup ==="
echo ""

# Check dependencies
command -v docker >/dev/null 2>&1 || { echo "ERROR: Docker is required. Install from https://docs.docker.com/get-docker/"; exit 1; }
docker compose version >/dev/null 2>&1 || { echo "ERROR: Docker Compose plugin is required. Install Docker Desktop or 'docker compose' plugin."; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "ERROR: Python 3.11+ is required."; exit 1; }

# Check .env exists
if [ ! -f .env ]; then
    echo "ERROR: .env file not found. Run: cp .env.example .env && fill in values"
    exit 1
fi
source .env

# Create credentials directory
mkdir -p credentials scripts/venv

echo "[1/6] Installing Python dependencies..."
python3 -m venv scripts/venv
source scripts/venv/bin/activate
pip install -q -r scripts/requirements.txt
echo "  Python deps installed."

echo "[2/6] Starting Docker services..."
docker compose up -d postgres
echo "  Waiting for PostgreSQL to be ready..."
sleep 8

echo "[3/6] Initializing database schema..."
docker exec seo-factory-postgres psql \
    -U "${POSTGRES_USER:-seo_user}" \
    -d "${POSTGRES_DB:-seo_factory}" \
    -f /docker-entrypoint-initdb.d/01-init.sql 2>/dev/null || true
echo "  Database schema applied."

echo "[4/6] Starting n8n..."
docker compose up -d n8n scripts
echo "  n8n starting at http://localhost:5678"
sleep 5

echo "[5/6] Validating API connections..."
source scripts/venv/bin/activate

python3 -c "
import os, requests, sys

# Test DataForSEO
try:
    resp = requests.get(
        'https://api.dataforseo.com/v3/serp/google/organic/live/regular',
        auth=(os.environ['DATAFORSEO_LOGIN'], os.environ['DATAFORSEO_PASSWORD']),
        timeout=10
    )
    if resp.status_code in (200, 401, 403):
        print('  DataForSEO API: reachable')
    else:
        print(f'  DataForSEO API: WARNING status {resp.status_code}')
except Exception as e:
    print(f'  DataForSEO API: FAILED ({e})')

# Test Anthropic
try:
    import anthropic
    client = anthropic.Anthropic(api_key=os.environ['ANTHROPIC_API_KEY'])
    print('  Anthropic SDK: OK')
except Exception as e:
    print(f'  Anthropic SDK: FAILED ({e})')

# Test WordPress
try:
    resp = requests.get(
        f\"{os.environ['WORDPRESS_URL']}/wp-json/wp/v2/posts\",
        timeout=10
    )
    if resp.status_code == 200:
        print('  WordPress REST API: OK')
    else:
        print(f'  WordPress REST API: WARNING status {resp.status_code}')
except Exception as e:
    print(f'  WordPress REST API: FAILED ({e})')

print('  Validation complete.')
"

echo "[6/6] Setup complete!"
echo ""
echo "===================================================="
echo "  n8n Dashboard:  http://localhost:5678"
echo "  Import workflows from: ./workflows/*.json"
echo "  Import order: 01 → 02 → 03 → 04 → 05 → 06"
echo ""
echo "  Configure n8n credentials:"
echo "    - Anthropic Claude API"
echo "    - DataForSEO HTTP Basic Auth"
echo "    - WordPress REST API (Application Password)"
echo "    - Telegram Bot"
echo "    - Airtable API Key"
echo "    - Yandex OAuth Token"
echo ""
echo "  Activate workflows:"
echo "    - 01-keyword-discovery (runs Monday 9am)"
echo "    - 06-weekly-report (runs Friday 5pm)"
echo "===================================================="
