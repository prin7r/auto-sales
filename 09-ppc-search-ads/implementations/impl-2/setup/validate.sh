#!/usr/bin/env bash
# Validate all API connections for V6 Custom Python PPC Microservice
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
IMPL_DIR="$(dirname "$SCRIPT_DIR")"
PASS=0
FAIL=0
WARN=0

if [[ -f "$IMPL_DIR/.env" ]]; then
    set -a; source "$IMPL_DIR/.env"; set +a
fi

green()  { echo -e "\033[0;32m  ✓ $1\033[0m"; }
red()    { echo -e "\033[0;31m  ✗ $1\033[0m"; }
yellow() { echo -e "\033[0;33m  ⚠ $1\033[0m"; }

echo "=== V6 Custom Python PPC Microservice — API Validation ==="
echo ""

# ── Anthropic (Claude) ────────────────────────────────────────────────────────
echo "1. Anthropic Claude API..."
CLAUDE_RESULT=$(python3 -c "
import anthropic, os, sys
try:
    client = anthropic.Anthropic(api_key=os.environ['ANTHROPIC_API_KEY'])
    msg = client.messages.create(model=os.getenv('CLAUDE_MODEL','claude-sonnet-4-6'), max_tokens=10, messages=[{'role':'user','content':'Hi'}])
    print(msg.model)
except Exception as e:
    print(f'error: {e}', file=sys.stderr)
    sys.exit(1)
" 2>/dev/null)
if [[ -n "$CLAUDE_RESULT" && "$CLAUDE_RESULT" != error* ]]; then
    green "Claude connected (model: $CLAUDE_RESULT)"
    PASS=$((PASS+1))
else
    red "Claude FAILED — check ANTHROPIC_API_KEY"
    FAIL=$((FAIL+1))
fi

# ── Yandex.Direct ─────────────────────────────────────────────────────────────
echo ""
echo "2. Yandex.Direct API..."
if POSTGRES_HOST=localhost python3 "$IMPL_DIR/scripts/yandex_direct_client.py" --test 2>/dev/null; then
    green "Yandex.Direct connected"
    PASS=$((PASS+1))
else
    red "Yandex.Direct FAILED — check YANDEX_DIRECT_TOKEN + YANDEX_DIRECT_LOGIN"
    FAIL=$((FAIL+1))
fi

# ── Google Ads API ────────────────────────────────────────────────────────────
echo ""
echo "3. Google Ads API..."
if [[ -z "${GOOGLE_ADS_DEVELOPER_TOKEN:-}" ]]; then
    yellow "Google Ads developer token not configured (apply at ads.google.com)"
    WARN=$((WARN+1))
else
    GOOGLE_RESULT=$(POSTGRES_HOST=localhost python3 "$IMPL_DIR/scripts/google_ads_client.py" --test 2>/dev/null && echo "ok" || echo "fail")
    if [[ "$GOOGLE_RESULT" == "ok" ]]; then
        green "Google Ads API connected"
        PASS=$((PASS+1))
    else
        red "Google Ads API FAILED — check credentials or wait for developer token approval"
        FAIL=$((FAIL+1))
    fi
fi

# ── HubSpot ──────────────────────────────────────────────────────────────────
echo ""
echo "4. HubSpot CRM..."
if [[ -z "${HUBSPOT_API_KEY:-}" ]]; then
    yellow "HubSpot not configured"
    WARN=$((WARN+1))
else
    HUBSPOT_RESULT=$(python3 -c "
import httpx, os, sys
try:
    resp = httpx.get('https://api.hubapi.com/crm/v3/objects/deals?limit=1',
        headers={'Authorization': f\"Bearer {os.environ['HUBSPOT_API_KEY']}\"},
        timeout=10
    )
    if resp.status_code == 200:
        print('ok')
    else:
        print(f'status {resp.status_code}', file=sys.stderr)
        sys.exit(1)
except Exception as e:
    print(f'error: {e}', file=sys.stderr)
    sys.exit(1)
" 2>/dev/null)
    if [[ "$HUBSPOT_RESULT" == "ok" ]]; then
        green "HubSpot connected"
        PASS=$((PASS+1))
    else
        red "HubSpot FAILED — check HUBSPOT_API_KEY"
        FAIL=$((FAIL+1))
    fi
fi

# ── amoCRM ────────────────────────────────────────────────────────────────────
echo ""
echo "5. amoCRM..."
if [[ -z "${AMOCRM_DOMAIN:-}" ]]; then
    yellow "amoCRM not configured"
    WARN=$((WARN+1))
else
    AMOCRM_RESULT=$(python3 -c "
import httpx, os, sys
try:
    # Try token refresh first
    resp = httpx.post(
        f\"https://{os.environ['AMOCRM_DOMAIN']}/oauth2/access_token\",
        json={
            'client_id': os.environ['AMOCRM_CLIENT_ID'],
            'client_secret': os.environ['AMOCRM_CLIENT_SECRET'],
            'grant_type': 'refresh_token',
            'refresh_token': os.environ['AMOCRM_REFRESH_TOKEN'],
            'redirect_uri': os.environ.get('AMOCRM_REDIRECT_URI', 'https://localhost/callback'),
        },
        timeout=10
    )
    if resp.status_code == 200:
        print('ok')
    else:
        print(f'status {resp.status_code}', file=sys.stderr)
        sys.exit(1)
except Exception as e:
    print(f'error: {e}', file=sys.stderr)
    sys.exit(1)
" 2>/dev/null)
    if [[ "$AMOCRM_RESULT" == "ok" ]]; then
        green "amoCRM connected (OAuth token valid)"
        PASS=$((PASS+1))
    else
        red "amoCRM FAILED — check AMOCRM_DOMAIN, CLIENT_ID, CLIENT_SECRET, REFRESH_TOKEN"
        FAIL=$((FAIL+1))
    fi
fi

# ── Slack ────────────────────────────────────────────────────────────────────
echo ""
echo "6. Slack Webhook..."
if [[ -z "${SLACK_WEBHOOK_URL:-}" ]]; then
    yellow "Slack webhook not configured"
    WARN=$((WARN+1))
else
    SLACK_RESULT=$(python3 -c "
import httpx, os, sys
try:
    resp = httpx.post(os.environ['SLACK_WEBHOOK_URL'],
        json={'text': '✅ V6 PPC Microservice validation test — please ignore.'},
        timeout=10
    )
    if resp.text == 'ok':
        print('ok')
    else:
        print(f'unexpected: {resp.text}', file=sys.stderr)
        sys.exit(1)
except Exception as e:
    print(f'error: {e}', file=sys.stderr)
    sys.exit(1)
" 2>/dev/null)
    if [[ "$SLACK_RESULT" == "ok" ]]; then
        green "Slack webhook connected (test message sent)"
        PASS=$((PASS+1))
    else
        red "Slack FAILED — check SLACK_WEBHOOK_URL"
        FAIL=$((FAIL+1))
    fi
fi

# ── PostgreSQL ────────────────────────────────────────────────────────────────
echo ""
echo "7. PostgreSQL..."
if docker compose -f "$IMPL_DIR/docker-compose.yml" exec -T postgres \
    pg_isready -U "${POSTGRES_USER:-ppc}" -d "${POSTGRES_DB:-ppc_pipeline}" >/dev/null 2>&1; then
    # Check tables exist
    TABLE_COUNT=$(docker compose -f "$IMPL_DIR/docker-compose.yml" exec -T postgres \
        psql -U "${POSTGRES_USER:-ppc}" -d "${POSTGRES_DB:-ppc_pipeline}" -tAc \
        "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='public'" 2>/dev/null)
    green "PostgreSQL ready ($TABLE_COUNT tables)"
    PASS=$((PASS+1))
else
    red "PostgreSQL not ready — run: docker compose up -d"
    FAIL=$((FAIL+1))
fi

# ── Negative Keyword Classifier Test ─────────────────────────────────────────
echo ""
echo "8. Negative Keyword Classifier (Claude)..."
NK_RESULT=$(POSTGRES_HOST=localhost python3 -c "
import sys, os
sys.path.insert(0, '$(realpath "$IMPL_DIR")')
os.chdir('$(realpath "$IMPL_DIR")')
from scripts.negative_kw import classify_search_terms
test_terms = [
    {'term': 'marketing analytics software', 'platform': 'test', 'platform_campaign_id': '0', 'clicks': 5, 'impressions': 100, 'cost': 10.0, 'conversions': 0, 'date_from': '2026-01-01', 'date_to': '2026-01-07'},
    {'term': 'buy cheap shoes online', 'platform': 'test', 'platform_campaign_id': '0', 'clicks': 2, 'impressions': 50, 'cost': 4.0, 'conversions': 0, 'date_from': '2026-01-01', 'date_to': '2026-01-07'},
]
try:
    results = classify_search_terms(test_terms)
    print('ok:' + ','.join([r.get('classification','?') for r in results]))
except Exception as e:
    print(f'error: {e}', file=sys.stderr)
    sys.exit(1)
" 2>/dev/null)
if [[ "$NK_RESULT" == ok:* ]]; then
    classifications="${NK_RESULT#ok:}"
    green "Negative keyword classifier working: [$classifications]"
    PASS=$((PASS+1))
else
    red "Classifier FAILED — check ANTHROPIC_API_KEY + Python path"
    FAIL=$((FAIL+1))
fi

# ── Summary ───────────────────────────────────────────────────────────────────
echo ""
echo "=== Validation Summary ==="
echo "  Passed: $PASS"
echo "  Failed: $FAIL"
echo "  Warnings: $WARN"
echo ""

if [[ $FAIL -eq 0 ]]; then
    echo "Core validations passed."
    if [[ $WARN -gt 0 ]]; then
        echo "Some optional integrations not configured — microservice will work with partial functionality."
    fi
    echo ""
    echo "Ready to start scheduler:"
    echo "  python3 scripts/scheduler.py"
    echo "  docker compose up microservice -d"
    exit 0
else
    echo "Fix failed connections before running the microservice."
    exit 1
fi
