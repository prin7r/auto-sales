#!/usr/bin/env bash
# Start linkedin-mcp-server with safety configuration
set -euo pipefail

set -a; source .env; set +a

if [ -z "${LINKEDIN_COOKIE:-}" ]; then
  echo "ERROR: LINKEDIN_COOKIE not set in .env"
  exit 1
fi

if [ -z "${PROXY_URL:-}" ]; then
  echo "WARNING: PROXY_URL not set — running without proxy (higher ban risk)"
fi

echo "Starting linkedin-mcp-server..."
echo "  Port: 8080"
echo "  Proxy: ${PROXY_URL:-none}"
echo "  Cookie: ${LINKEDIN_COOKIE:0:20}..."

# Check if mcp server is installed
if ! python3 -c "import linkedin_mcp_server" 2>/dev/null; then
  echo "Installing linkedin-mcp-server..."
  pip install linkedin-mcp-server
fi

python3 -m linkedin_mcp_server \
  --port 8080 \
  ${PROXY_URL:+--proxy "$PROXY_URL"}
