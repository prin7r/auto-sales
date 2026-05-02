#!/usr/bin/env bash
# ============================================================
# Russia CRM Stack — Setup Script
# ============================================================
set -euo pipefail

IMPL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "=== Russia CRM Stack (Kommo + Wazzup + BotHelp) Setup ==="
echo "Directory: $IMPL_DIR"
echo ""

# 1. .env
if [ ! -f "$IMPL_DIR/.env" ]; then
  echo "[1/7] Creating .env from .env.example..."
  cp "$IMPL_DIR/.env.example" "$IMPL_DIR/.env"
  echo ""
  echo "REQUIRED: Edit .env and fill in:"
  echo "  KOMMO_*         — Kommo CRM OAuth credentials"
  echo "  WAZZUP_*        — Wazzup API key + channel IDs"
  echo "  BOTHELP_*       — BotHelp token + sequence IDs"
  echo "  TELEGRAM_*      — Bot token + sales channel ID"
  echo "  CAL_*           — Cal.com API key + event type"
  echo ""
  read -p "Press ENTER after editing .env to continue..."
else
  echo "[1/7] .env found — skipping"
fi

# 2. Docker
echo "[2/7] Checking Docker..."
if ! command -v docker &>/dev/null || ! docker info &>/dev/null; then
  echo "ERROR: Docker not running. Install/start Docker first."
  exit 1
fi
echo "      Docker OK"

# 3. Build
echo "[3/7] Building Docker images..."
cd "$IMPL_DIR"
docker compose build --quiet

# 4. Start db + redis
echo "[4/7] Starting PostgreSQL + Redis..."
docker compose up -d db redis
echo "      Waiting 8 seconds for DB startup..."
sleep 8

# 5. n8n DB schema is created by PostgreSQL init.sql on first start
echo "[5/7] Database schema initialized via init.sql"

# 6. Start all services
echo "[6/7] Starting api, worker, beat, n8n..."
docker compose up -d

# 7. Configure Wazzup webhook
echo "[7/7] Next: configure Wazzup webhook"
echo ""
echo "=== Setup Complete ==="
echo ""
echo "Services:"
echo "  API:   http://localhost:8001"
echo "  Docs:  http://localhost:8001/docs"
echo "  n8n:   http://localhost:5678  (admin / change_me_n8n_password)"
echo ""
echo "IMPORTANT: Register this webhook URL in Wazzup:"
echo "  https://your-domain.com/webhooks/wazzup"
echo "  (or use ngrok for local: ngrok http 8001)"
echo ""
echo "IMPORTANT: Register this webhook URL in Kommo:"
echo "  https://your-domain.com/webhooks/kommo"
echo "  Events: leads.status"
echo ""
echo "Import existing contacts:"
echo "  python scripts/import_contacts.py your_contacts.csv"
echo ""
echo "View logs:"
echo "  docker compose logs -f api"
echo ""
echo "Stop:"
echo "  docker compose down"
