#!/usr/bin/env bash
# Test all tool connections for the LinkedIn AI-SDR Agent
set -euo pipefail

echo "=== Tool Connection Tests ==="

# Load environment
set -a; source .env; set +a

# Activate venv if present
if [ -d "venv" ]; then
  source venv/bin/activate
fi

# PostgreSQL
echo ""
echo "1. PostgreSQL..."
python3 - <<'EOF'
import os, psycopg2
try:
    conn = psycopg2.connect(os.environ["DATABASE_URL"])
    cur = conn.cursor()
    cur.execute("SELECT 1")
    print("   OK: PostgreSQL connected")
    conn.close()
except Exception as e:
    print(f"   FAIL: {e}")
EOF

# HeyReach API
echo ""
echo "2. HeyReach API..."
python3 - <<'EOF'
import os, requests
try:
    res = requests.get(
        f"{os.getenv('HEYREACH_API_URL', 'https://api.heyreach.io/api/public')}/campaign/GetAll",
        headers={"X-API-KEY": os.environ["HEYREACH_API_KEY"]},
        timeout=10,
    )
    if res.ok:
        print(f"   OK: HeyReach connected ({len(res.json())} campaigns)")
    else:
        print(f"   FAIL: HTTP {res.status_code}: {res.text[:100]}")
except Exception as e:
    print(f"   FAIL: {e}")
EOF

# Tavily API
echo ""
echo "3. Tavily Search API..."
python3 - <<'EOF'
import os, requests
try:
    res = requests.post(
        "https://api.tavily.com/search",
        json={"api_key": os.environ["TAVILY_API_KEY"], "query": "B2B marketing analytics 2026", "max_results": 1},
        timeout=15,
    )
    if res.ok:
        print(f"   OK: Tavily connected")
    else:
        print(f"   FAIL: HTTP {res.status_code}: {res.text[:100]}")
except Exception as e:
    print(f"   FAIL: {e}")
EOF

# LinkedIn MCP Server
echo ""
echo "4. LinkedIn MCP Server..."
python3 - <<'EOF'
import os, requests
try:
    res = requests.get(
        f"{os.getenv('LINKEDIN_MCP_URL', 'http://localhost:8080')}/health",
        timeout=5,
    )
    print(f"   OK: linkedin-mcp-server reachable (HTTP {res.status_code})")
except requests.exceptions.ConnectionError:
    print("   SKIP: linkedin-mcp-server not running (start with ./scripts/start-linkedin-mcp.sh)")
except Exception as e:
    print(f"   FAIL: {e}")
EOF

# Anthropic API
echo ""
echo "5. Anthropic API..."
python3 - <<'EOF'
import os, anthropic
try:
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    resp = client.messages.create(
        model=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6"),
        max_tokens=10,
        messages=[{"role": "user", "content": "Reply: OK"}],
    )
    print(f"   OK: Anthropic API connected (model: {resp.model})")
except Exception as e:
    print(f"   FAIL: {e}")
EOF

# Telegram
echo ""
echo "6. Telegram Bot..."
python3 - <<'EOF'
import os, requests
try:
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    res = requests.get(f"https://api.telegram.org/bot{token}/getMe", timeout=10)
    if res.ok:
        name = res.json().get("result", {}).get("username", "?")
        print(f"   OK: Telegram bot @{name} connected")
    else:
        print(f"   FAIL: HTTP {res.status_code}")
except Exception as e:
    print(f"   FAIL: {e}")
EOF

echo ""
echo "=== Tests Complete ==="
