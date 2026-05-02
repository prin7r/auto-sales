#!/usr/bin/env bash
# V5 Russian-First Multi-Platform Stack — One-command setup
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
IMPL_DIR="$(dirname "$SCRIPT_DIR")"

echo "=== V5 Russian-First Stack Setup ==="
echo ""

# ── 1. Check prerequisites ──────────────────────────────────────────────────
echo "Checking prerequisites..."
command -v docker >/dev/null 2>&1 || { echo "ERROR: docker not found"; exit 1; }
command -v docker compose >/dev/null 2>&1 || { echo "ERROR: docker compose not found"; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "ERROR: python3 not found"; exit 1; }

PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo "  Python: $PYTHON_VERSION"
echo "  Docker: $(docker --version | head -1)"

# ── 2. Check .env file ──────────────────────────────────────────────────────
if [[ ! -f "$IMPL_DIR/.env" ]]; then
    echo ""
    echo "ERROR: .env file not found."
    echo "Run: cp $IMPL_DIR/.env.example $IMPL_DIR/.env"
    echo "Then fill in all required API keys."
    exit 1
fi

echo "  .env: found"

# ── 3. Load .env ────────────────────────────────────────────────────────────
set -a
source "$IMPL_DIR/.env"
set +a

# ── 4. Check required env vars ──────────────────────────────────────────────
REQUIRED_VARS=(
    "YANDEX_CLOUD_API_KEY"
    "YANDEX_CLOUD_FOLDER_ID"
    "ANTHROPIC_API_KEY"
    "KEYS_SO_API_KEY"
    "TELEGRAM_BOT_TOKEN"
    "VK_ACCESS_TOKEN"
    "VK_GROUP_ID"
    "AIRTABLE_API_KEY"
    "AIRTABLE_BASE_ID"
    "WORDPRESS_RU_URL"
    "WORDPRESS_RU_USERNAME"
    "WORDPRESS_RU_APP_PASSWORD"
)

echo ""
echo "Checking required environment variables..."
MISSING=0
for VAR in "${REQUIRED_VARS[@]}"; do
    if [[ -z "${!VAR:-}" ]]; then
        echo "  MISSING: $VAR"
        MISSING=1
    else
        echo "  OK: $VAR"
    fi
done

if [[ $MISSING -eq 1 ]]; then
    echo ""
    echo "ERROR: Missing required environment variables. Fill in .env and retry."
    exit 1
fi

# ── 5. Install Python dependencies ──────────────────────────────────────────
echo ""
echo "Installing Python dependencies..."
pip3 install -q -r "$IMPL_DIR/requirements.txt"
echo "  Dependencies installed."

# ── 6. Start Docker stack ───────────────────────────────────────────────────
echo ""
echo "Starting Docker stack (n8n + PostgreSQL)..."
cd "$IMPL_DIR"
docker compose up -d --wait

echo "  Waiting for PostgreSQL to be ready..."
for i in {1..30}; do
    if docker compose exec -T postgres pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB" >/dev/null 2>&1; then
        echo "  PostgreSQL: ready"
        break
    fi
    sleep 2
done

# ── 7. Initialize database schema ───────────────────────────────────────────
echo ""
echo "Initializing database schema..."
docker compose exec -T postgres psql \
    -U "$POSTGRES_USER" \
    -d "$POSTGRES_DB" \
    -f /schemas/russian_stack.sql \
    -q

echo "  Schema initialized."

# ── 8. Import n8n workflows ──────────────────────────────────────────────────
echo ""
echo "n8n is available at http://localhost:5678"
echo "Username: $N8N_BASIC_AUTH_USER"
echo "Password: (from .env)"
echo ""
echo "Import workflows manually:"
echo "  n8n UI → Settings → Import workflow → select JSON files from:"
echo "  $IMPL_DIR/n8n-workflows/"
echo ""
echo "Workflows to import:"
for f in "$IMPL_DIR/n8n-workflows"/*.json; do
    echo "  - $(basename "$f")"
done

# ── 9. Test YandexGPT connection ─────────────────────────────────────────────
echo ""
echo "Testing YandexGPT 5 connection..."
if python3 "$IMPL_DIR/scripts/yandex_gpt.py" --test 2>/dev/null; then
    echo "  YandexGPT 5: OK"
else
    echo "  WARNING: YandexGPT 5 connection failed — check YANDEX_CLOUD_API_KEY and YANDEX_CLOUD_FOLDER_ID"
fi

# ── 10. WordPress RSS → Dzen setup reminder ──────────────────────────────────
echo ""
echo "=== Dzen RSS Setup (Manual) ==="
echo "To activate Dzen distribution:"
echo "1. Log into dzen.ru → Settings → RSS"
echo "2. Add RSS URL: ${WORDPRESS_RU_RSS_URL:-https://ru.yourdomain.com/feed/}"
echo "3. Dzen will auto-sync new WordPress RU posts within 24-48h"
echo ""

# ── 11. WordPress webhook reminder ──────────────────────────────────────────
echo "=== WordPress Publish Webhook (Manual) ==="
echo "To activate automated VK + Telegram on publish:"
echo "1. Install 'WP Webhooks' plugin on WordPress RU"
echo "2. Add webhook URL: http://your-server:5678/webhook/v5/wordpress-published"
echo "3. Trigger: Post Published"
echo ""

echo "=== Setup Complete ==="
echo ""
echo "Next steps:"
echo "1. Run validate.sh to verify all API connections"
echo "2. Populate topic queue: python3 scripts/topic_research.py --populate-queue"
echo "3. Generate first article: python3 scripts/pipeline.py --dry-run"
echo "4. Full production run: python3 scripts/pipeline.py"
