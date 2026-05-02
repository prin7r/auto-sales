#!/usr/bin/env bash
# Validate all API connections for V5 Russian-First Stack
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
IMPL_DIR="$(dirname "$SCRIPT_DIR")"
PASS=0
FAIL=0

if [[ -f "$IMPL_DIR/.env" ]]; then
    set -a; source "$IMPL_DIR/.env"; set +a
fi

green() { echo -e "\033[0;32m  ✓ $1\033[0m"; }
red()   { echo -e "\033[0;31m  ✗ $1\033[0m"; }

echo "=== V5 Russian-First Stack — API Validation ==="
echo ""

# ── YandexGPT 5 ──────────────────────────────────────────────────────────────
echo "1. YandexGPT 5 API..."
if python3 "$IMPL_DIR/scripts/yandex_gpt.py" --test 2>/dev/null; then
    green "YandexGPT 5 connected"
    PASS=$((PASS+1))
else
    red "YandexGPT 5 FAILED — check YANDEX_CLOUD_API_KEY + YANDEX_CLOUD_FOLDER_ID"
    FAIL=$((FAIL+1))
fi

# ── Anthropic (Claude) ───────────────────────────────────────────────────────
echo ""
echo "2. Anthropic Claude API..."
CLAUDE_RESULT=$(python3 -c "
import anthropic, os, sys
try:
    client = anthropic.Anthropic(api_key=os.environ['ANTHROPIC_API_KEY'])
    msg = client.messages.create(model=os.getenv('CLAUDE_MODEL','claude-sonnet-4-6'), max_tokens=10, messages=[{'role':'user','content':'Hi'}])
    print('ok')
except Exception as e:
    print(f'error: {e}', file=sys.stderr)
    sys.exit(1)
" 2>/dev/null)
if [[ "$CLAUDE_RESULT" == "ok" ]]; then
    green "Anthropic Claude connected"
    PASS=$((PASS+1))
else
    red "Anthropic Claude FAILED — check ANTHROPIC_API_KEY"
    FAIL=$((FAIL+1))
fi

# ── Keys.so ──────────────────────────────────────────────────────────────────
echo ""
echo "3. Keys.so API..."
KEYS_RESULT=$(python3 -c "
import httpx, os, sys
try:
    resp = httpx.get('https://api.keys.so/api/domain/keywords', params={'key': os.environ['KEYS_SO_API_KEY'], 'domain': 'example.com', 'limit': 1}, timeout=10)
    if resp.status_code in (200, 422, 400):
        print('ok')
    else:
        print(f'status {resp.status_code}', file=sys.stderr)
        sys.exit(1)
except Exception as e:
    print(f'error: {e}', file=sys.stderr)
    sys.exit(1)
" 2>/dev/null)
if [[ "$KEYS_RESULT" == "ok" ]]; then
    green "Keys.so connected"
    PASS=$((PASS+1))
else
    red "Keys.so FAILED — check KEYS_SO_API_KEY"
    FAIL=$((FAIL+1))
fi

# ── VK API ───────────────────────────────────────────────────────────────────
echo ""
echo "4. VK API..."
VK_RESULT=$(python3 -c "
import httpx, os, sys
try:
    resp = httpx.post('https://api.vk.com/method/account.getInfo', data={
        'access_token': os.environ['VK_ACCESS_TOKEN'], 'v': '5.199'
    }, timeout=10)
    data = resp.json()
    if 'response' in data:
        print('ok')
    else:
        print(f\"error: {data.get('error',{}).get('error_msg','unknown')}\", file=sys.stderr)
        sys.exit(1)
except Exception as e:
    print(f'error: {e}', file=sys.stderr)
    sys.exit(1)
" 2>/dev/null)
if [[ "$VK_RESULT" == "ok" ]]; then
    green "VK API connected"
    PASS=$((PASS+1))
else
    red "VK API FAILED — check VK_ACCESS_TOKEN"
    FAIL=$((FAIL+1))
fi

# ── Telegram Bot ─────────────────────────────────────────────────────────────
echo ""
echo "5. Telegram Bot API..."
TG_RESULT=$(python3 -c "
import httpx, os, sys
try:
    resp = httpx.get(f\"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/getMe\", timeout=10)
    data = resp.json()
    if data.get('ok'):
        print(data['result']['username'])
    else:
        print(f\"error: {data}\", file=sys.stderr)
        sys.exit(1)
except Exception as e:
    print(f'error: {e}', file=sys.stderr)
    sys.exit(1)
" 2>/dev/null)
if [[ -n "$TG_RESULT" ]]; then
    green "Telegram Bot: @$TG_RESULT"
    PASS=$((PASS+1))
else
    red "Telegram Bot FAILED — check TELEGRAM_BOT_TOKEN"
    FAIL=$((FAIL+1))
fi

# ── Airtable ─────────────────────────────────────────────────────────────────
echo ""
echo "6. Airtable..."
AT_RESULT=$(python3 -c "
import httpx, os, sys
try:
    resp = httpx.get(
        f\"https://api.airtable.com/v0/meta/bases/{os.environ['AIRTABLE_BASE_ID']}/tables\",
        headers={'Authorization': f\"Bearer {os.environ['AIRTABLE_API_KEY']}\"},
        timeout=10
    )
    if resp.status_code == 200:
        tables = [t['name'] for t in resp.json().get('tables', [])]
        print(','.join(tables[:3]))
    else:
        print(f'status {resp.status_code}', file=sys.stderr)
        sys.exit(1)
except Exception as e:
    print(f'error: {e}', file=sys.stderr)
    sys.exit(1)
" 2>/dev/null)
if [[ -n "$AT_RESULT" ]]; then
    green "Airtable connected — tables: $AT_RESULT"
    PASS=$((PASS+1))
else
    red "Airtable FAILED — check AIRTABLE_API_KEY + AIRTABLE_BASE_ID"
    FAIL=$((FAIL+1))
fi

# ── WordPress RU ─────────────────────────────────────────────────────────────
echo ""
echo "7. WordPress RU..."
WP_RU_RESULT=$(python3 -c "
import httpx, os, sys, base64
try:
    token = base64.b64encode(f\"{os.environ['WORDPRESS_RU_USERNAME']}:{os.environ['WORDPRESS_RU_APP_PASSWORD']}\".encode()).decode()
    resp = httpx.get(
        f\"{os.environ['WORDPRESS_RU_URL'].rstrip('/')}/wp-json/wp/v2/users/me\",
        headers={'Authorization': f'Basic {token}'},
        timeout=10
    )
    if resp.status_code == 200:
        print(resp.json().get('name', 'ok'))
    else:
        print(f'status {resp.status_code}', file=sys.stderr)
        sys.exit(1)
except Exception as e:
    print(f'error: {e}', file=sys.stderr)
    sys.exit(1)
" 2>/dev/null)
if [[ -n "$WP_RU_RESULT" ]]; then
    green "WordPress RU connected (user: $WP_RU_RESULT)"
    PASS=$((PASS+1))
else
    red "WordPress RU FAILED — check WORDPRESS_RU_URL, credentials, and WP Application Password"
    FAIL=$((FAIL+1))
fi

# ── PostgreSQL ───────────────────────────────────────────────────────────────
echo ""
echo "8. PostgreSQL..."
if docker compose -f "$IMPL_DIR/docker-compose.yml" exec -T postgres \
    pg_isready -U "${POSTGRES_USER:-russia}" -d "${POSTGRES_DB:-russian_stack}" >/dev/null 2>&1; then
    green "PostgreSQL ready"
    PASS=$((PASS+1))
else
    red "PostgreSQL not ready — run: docker compose up -d"
    FAIL=$((FAIL+1))
fi

# ── Summary ──────────────────────────────────────────────────────────────────
echo ""
echo "=== Validation Summary ==="
echo "  Passed: $PASS"
echo "  Failed: $FAIL"
echo ""

if [[ $FAIL -eq 0 ]]; then
    echo "All validations passed. Ready to run pipeline."
    echo "Next: python3 scripts/pipeline.py --dry-run"
    exit 0
else
    echo "Fix failed connections before running pipeline."
    exit 1
fi
