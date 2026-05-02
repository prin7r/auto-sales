#!/usr/bin/env bash
# V6 Custom Python Microservice — One-command setup
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
IMPL_DIR="$(dirname "$SCRIPT_DIR")"

echo "=== V6 Custom Python PPC Microservice Setup ==="
echo ""

# ── 1. Prerequisites ──────────────────────────────────────────────────────────
echo "Checking prerequisites..."
command -v docker >/dev/null 2>&1 || { echo "ERROR: docker not found"; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "ERROR: python3 not found"; exit 1; }

PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo "  Python: $PYTHON_VERSION"

# Python >= 3.12 check
PYTHON_MAJOR=$(python3 -c "import sys; print(sys.version_info.major)")
PYTHON_MINOR=$(python3 -c "import sys; print(sys.version_info.minor)")
if [[ $PYTHON_MAJOR -lt 3 || ($PYTHON_MAJOR -eq 3 && $PYTHON_MINOR -lt 12) ]]; then
    echo "WARNING: Python 3.12+ recommended. Current: $PYTHON_VERSION"
fi

# ── 2. Check .env ─────────────────────────────────────────────────────────────
if [[ ! -f "$IMPL_DIR/.env" ]]; then
    echo ""
    echo "ERROR: .env not found. Run:"
    echo "  cp $IMPL_DIR/.env.example $IMPL_DIR/.env"
    exit 1
fi

set -a
source "$IMPL_DIR/.env"
set +a

# ── 3. Required env vars ──────────────────────────────────────────────────────
REQUIRED=(
    "ANTHROPIC_API_KEY"
    "YANDEX_DIRECT_TOKEN"
    "YANDEX_DIRECT_LOGIN"
    "SLACK_WEBHOOK_URL"
)

echo ""
echo "Checking required environment variables..."
MISSING=0
for VAR in "${REQUIRED[@]}"; do
    if [[ -z "${!VAR:-}" ]]; then
        echo "  MISSING: $VAR"
        MISSING=1
    else
        echo "  OK: $VAR"
    fi
done

# Google Ads API (may not be ready yet)
if [[ -z "${GOOGLE_ADS_DEVELOPER_TOKEN:-}" ]]; then
    echo "  WARNING: GOOGLE_ADS_DEVELOPER_TOKEN not set"
    echo "  Apply at: https://ads.google.com/intl/en_us/home/tools/manager-accounts/"
    echo "  Pipeline will work for Yandex.Direct while waiting for approval."
fi

if [[ $MISSING -eq 1 ]]; then
    echo ""
    echo "ERROR: Missing required variables. Fix .env and retry."
    exit 1
fi

# ── 4. Python dependencies ────────────────────────────────────────────────────
echo ""
echo "Installing Python dependencies..."
pip3 install -q -r "$IMPL_DIR/requirements.txt"
echo "  Installed: $(pip3 freeze | wc -l) packages"

# ── 5. Docker stack ───────────────────────────────────────────────────────────
echo ""
echo "Starting Docker stack (PostgreSQL)..."
cd "$IMPL_DIR"
docker compose up -d postgres --wait

echo "  Waiting for PostgreSQL..."
for i in {1..30}; do
    if docker compose exec -T postgres pg_isready -U "${POSTGRES_USER:-ppc}" -d "${POSTGRES_DB:-ppc_pipeline}" >/dev/null 2>&1; then
        echo "  PostgreSQL: ready"
        break
    fi
    sleep 2
done

# ── 6. Database schema ────────────────────────────────────────────────────────
echo ""
echo "Initializing database schema..."
docker compose exec -T postgres psql \
    -U "${POSTGRES_USER:-ppc}" \
    -d "${POSTGRES_DB:-ppc_pipeline}" \
    -f /schemas/ppc_pipeline.sql \
    -q
echo "  Schema initialized."

# ── 7. Test Yandex.Direct connection ──────────────────────────────────────────
echo ""
echo "Testing Yandex.Direct API..."
if POSTGRES_HOST=localhost python3 "$IMPL_DIR/scripts/yandex_direct_client.py" --test 2>/dev/null; then
    echo "  Yandex.Direct: OK"
else
    echo "  WARNING: Yandex.Direct connection failed"
    echo "  Check YANDEX_DIRECT_TOKEN and YANDEX_DIRECT_LOGIN"
fi

# ── 8. Test Claude API ────────────────────────────────────────────────────────
echo ""
echo "Testing Claude API..."
CLAUDE_TEST=$(python3 -c "
import anthropic, os, sys
try:
    client = anthropic.Anthropic(api_key=os.environ['ANTHROPIC_API_KEY'])
    msg = client.messages.create(model='claude-sonnet-4-6', max_tokens=5, messages=[{'role':'user','content':'Hi'}])
    print('ok')
except Exception as e:
    print(f'error: {e}', file=sys.stderr)
    sys.exit(1)
" 2>/dev/null)
if [[ "$CLAUDE_TEST" == "ok" ]]; then
    echo "  Claude API: OK"
else
    echo "  WARNING: Claude API failed — check ANTHROPIC_API_KEY"
fi

# ── 9. Start microservice ─────────────────────────────────────────────────────
echo ""
echo "=== Setup Complete ==="
echo ""
echo "To start microservice scheduler:"
echo "  docker compose up microservice -d"
echo ""
echo "Or run directly:"
echo "  python3 scripts/scheduler.py"
echo ""
echo "To run specific jobs immediately:"
echo "  python3 scripts/scheduler.py --run-now daily_negatives"
echo "  python3 scripts/scheduler.py --run-now daily_crm_sync"
echo "  python3 scripts/scheduler.py --run-now weekly_copy_generation"
echo ""
echo "Next steps:"
echo "1. Run ./setup/validate.sh to verify all connections"
echo "2. Apply for Google Ads API developer token (Day 1 — takes 2-4 weeks)"
echo "3. Test negative keyword classifier:"
echo "   python3 scripts/negative_kw.py --terms 'marketing analytics,buy shoes,seo agency' --context 'B2B analytics'"
echo "4. Test RSA copy generation:"
echo "   python3 scripts/copy_generator.py --platform google --language en"
