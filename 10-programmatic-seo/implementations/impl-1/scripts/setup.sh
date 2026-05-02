#!/usr/bin/env bash
# =============================================================
# pSEO Hugo + Yandex-First Pipeline — Full Setup Script
# =============================================================
set -euo pipefail

# Colors
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; NC='\033[0m'
info() { echo -e "${GREEN}[INFO]${NC} $1"; }
warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
error() { echo -e "${RED}[ERROR]${NC} $1"; exit 1; }

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
IMPL_DIR="$(dirname "$SCRIPT_DIR")"

info "=== pSEO Hugo + Yandex-First Pipeline Setup ==="

# --- Check .env ---
if [ ! -f "$IMPL_DIR/.env" ]; then
  error ".env file not found. Run: cp .env.example .env && fill in your API keys"
fi
source "$IMPL_DIR/.env"

# --- Check required vars ---
REQUIRED_VARS=(GIGACHAT_CLIENT_ID GIGACHAT_CLIENT_SECRET YANDEX_INDEXNOW_API_KEY NETLIFY_AUTH_TOKEN GITHUB_TOKEN SITE_DOMAIN)
for var in "${REQUIRED_VARS[@]}"; do
  if [ -z "${!var:-}" ]; then
    error "Required env var $var is not set in .env"
  fi
done
info "All required env vars present"

# --- Check Hugo ---
if ! command -v hugo &>/dev/null; then
  warn "Hugo not found. Installing via brew..."
  if command -v brew &>/dev/null; then
    brew install hugo
  else
    error "Hugo not installed and brew not available. Install Hugo from https://gohugo.io/installation/"
  fi
fi
HUGO_VERSION=$(hugo version | head -1)
info "Hugo: $HUGO_VERSION"

# --- Check Docker ---
if ! command -v docker &>/dev/null; then
  error "Docker not found. Install from https://docs.docker.com/get-docker/"
fi
info "Docker: $(docker --version)"

# --- Check Deno (for scripts) ---
if ! command -v deno &>/dev/null; then
  warn "Deno not found. Installing..."
  curl -fsSL https://deno.land/install.sh | sh
  export DENO_INSTALL="$HOME/.deno"
  export PATH="$DENO_INSTALL/bin:$PATH"
fi
info "Deno: $(deno --version | head -1)"

# --- Create IndexNow key file for Yandex ---
info "Creating IndexNow key file..."
echo "$YANDEX_INDEXNOW_API_KEY" > "$IMPL_DIR/hugo-site/static/${YANDEX_INDEXNOW_API_KEY}.txt"
info "IndexNow key file: hugo-site/static/${YANDEX_INDEXNOW_API_KEY}.txt"

# --- Test GigaChat API access ---
info "Testing GigaChat API access..."
GIGACHAT_TOKEN=$(curl -s -X POST \
  "https://ngw.devices.sberbank.ru:9443/api/v2/oauth" \
  -H "Authorization: Basic $(echo -n "${GIGACHAT_CLIENT_ID}:${GIGACHAT_CLIENT_SECRET}" | base64)" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -H "RqUID: $(uuidgen | tr '[:upper:]' '[:lower:]')" \
  -d "scope=GIGACHAT_API_PERS" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('access_token',''))" 2>/dev/null || echo "")

if [ -z "$GIGACHAT_TOKEN" ]; then
  warn "GigaChat API auth failed. Check GIGACHAT_CLIENT_ID and GIGACHAT_CLIENT_SECRET."
  warn "Get credentials at: https://developers.sber.ru/portal/products/gigachat"
else
  info "GigaChat API: access token obtained successfully"
fi

# --- Test Hugo build ---
info "Testing Hugo build with sample data..."
cd "$IMPL_DIR/hugo-site"
hugo --minify --quiet 2>/dev/null || {
  warn "Hugo build has warnings (may be OK — no content yet)"
}
cd "$IMPL_DIR"
info "Hugo build test complete"

# --- Start Docker services ---
info "Starting n8n via Docker Compose..."
docker compose -f "$IMPL_DIR/docker-compose.yml" up -d

# Wait for n8n to be ready
MAX_WAIT=60
WAITED=0
info "Waiting for n8n to start (max ${MAX_WAIT}s)..."
while ! curl -sf "http://localhost:5678/healthz" &>/dev/null; do
  sleep 2
  WAITED=$((WAITED + 2))
  if [ $WAITED -ge $MAX_WAIT ]; then
    warn "n8n did not start in ${MAX_WAIT}s. Check: docker compose logs n8n"
    break
  fi
done

if curl -sf "http://localhost:5678/healthz" &>/dev/null; then
  info "n8n is running at http://localhost:5678"
fi

# --- Generate initial YAML data ---
info "Generating initial page data..."
deno run -A "$SCRIPT_DIR/generate-data.ts"

echo ""
echo "=============================================="
info "Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Open n8n: http://localhost:5678"
echo "  2. Import workflows from: n8n-workflows/"
echo "  3. Configure n8n credentials (GigaChat OAuth, GitHub API)"
echo "  4. Preview Hugo site: cd hugo-site && hugo server"
echo "  5. Deploy to Netlify: push hugo-site/ to GitHub"
echo ""
echo "Register in Yandex Webmaster:"
echo "  https://webmaster.yandex.ru"
echo "=============================================="
