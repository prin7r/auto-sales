#!/usr/bin/env bash
# =============================================================================
# Content Repurposing Engine — Setup Script
# =============================================================================
set -euo pipefail

echo "=== Content Repurposing Engine Setup ==="

command -v docker >/dev/null 2>&1 || { echo "ERROR: Docker required."; exit 1; }
[ -f .env ] || { echo "ERROR: .env not found. cp .env.example .env"; exit 1; }
source .env

echo "[1/5] Starting Docker services..."
docker-compose up -d postgres
sleep 8

echo "[2/5] Database ready. Starting n8n + scripts..."
docker-compose up -d n8n scripts
sleep 5

echo "[3/5] Verifying API connections..."
python3 -c "
import os, requests
os.environ.update(open('.env').read().strip().split('\n') and
    {k.strip():v.strip() for line in open('.env') for k,v in [line.split('=',1)] if not line.startswith('#') and '=' in line})

# Test Anthropic
try:
    import anthropic
    anthropic.Anthropic(api_key=os.environ.get('ANTHROPIC_API_KEY',''))
    print('  Anthropic SDK: OK')
except: print('  Anthropic SDK: FAILED — check ANTHROPIC_API_KEY')

# Test Buffer
try:
    r = requests.get('https://api.bufferapp.com/1/user.json',
        headers={'Authorization': f\"Bearer {os.environ.get('BUFFER_ACCESS_TOKEN','')}\"},
        timeout=5)
    print(f'  Buffer API: {\"OK\" if r.status_code==200 else f\"FAILED ({r.status_code})\"}')
except Exception as e: print(f'  Buffer API: FAILED ({e})')

# Test Beehiiv
try:
    r = requests.get(f'https://api.beehiiv.com/v2/publications/{os.environ.get(\"BEEHIIV_PUBLICATION_ID\",\"\")}',
        headers={'Authorization': f\"Bearer {os.environ.get('BEEHIIV_API_KEY','')}\"},
        timeout=5)
    print(f'  Beehiiv API: {\"OK\" if r.status_code==200 else f\"FAILED ({r.status_code})\"}')
except Exception as e: print(f'  Beehiiv API: FAILED ({e})')

print('  Validation done.')
" 2>/dev/null || echo "  (Python validation requires pip install anthropic requests)"

echo "[4/5] WordPress webhook setup..."
echo "  Add to WordPress functions.php or use WP Webhooks plugin:"
echo "  POST endpoint: ${N8N_WEBHOOK_BASE_URL}/webhook/wp-article-published"
echo "  Header: X-WordPress-Secret: ${WORDPRESS_WEBHOOK_SECRET}"
echo "  Body: {\"post_url\": \"\$post_url\", \"post_title\": \"\$post_title\", \"post_id\": \$post_id}"

echo "[5/5] Setup complete!"
echo ""
echo "============================================"
echo "  n8n Dashboard: http://localhost:5679"
echo ""
echo "  Import workflows (in order):"
echo "    workflows/01-content-extraction.json"
echo "    workflows/02-format-generation.json"
echo "    workflows/03-distribution.json"
echo "    workflows/04-habr-queue.json"
echo "    workflows/05-retroactive-batch.json"
echo ""
echo "  Configure n8n credentials:"
echo "    - Claude API (Anthropic)"
echo "    - Airtable API Key"
echo "    - Telegram Bot"
echo ""
echo "  To repurpose an existing article manually:"
echo "    docker exec content-repurpose-scripts python /app/content_extractor.py --url 'https://yourdomain.com/article/'"
echo "============================================"
