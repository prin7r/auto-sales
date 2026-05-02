#!/usr/bin/env bash
# =============================================================================
# Telegram Bot Setup Guide + Verification
# SaaS Hybrid RU+Global
# =============================================================================

echo ""
echo "=== Telegram Bot Setup Guide ==="
echo ""
echo "STEP 1: Create a Telegram Bot"
echo "  1. Open Telegram and search for @BotFather"
echo "  2. Send /newbot"
echo "  3. Follow instructions: set name and username"
echo "  4. BotFather will give you a token like: 1234567890:ABCdefGHIjklMNOpqrSTUVwxyz"
echo "  5. Save this as TELEGRAM_BOT_TOKEN in .env"
echo ""
echo "STEP 2: Get Your Chat ID"
echo "  1. Search for @userinfobot in Telegram"
echo "  2. Send /start"
echo "  3. It will show your user ID (e.g., 123456789)"
echo "  4. Save this as TELEGRAM_CHAT_ID in .env"
echo ""
echo "STEP 3: Start the bot"
echo "  Send /start to your new bot in Telegram"
echo ""

# --- Verify if .env is set ---
if [ -f "$(dirname "$0")/../.env" ]; then
  source "$(dirname "$0")/../.env"
fi

if [ -n "${TELEGRAM_BOT_TOKEN:-}" ] && [ -n "${TELEGRAM_CHAT_ID:-}" ]; then
  echo "=== Verifying Telegram Bot ==="
  echo ""

  # Get bot info
  echo "[1] Getting bot info..."
  BOT_INFO=$(curl -s "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/getMe")
  BOT_USERNAME=$(echo "$BOT_INFO" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['result']['username'])" 2>/dev/null || echo "unknown")
  echo "  Bot username: @${BOT_USERNAME}"

  # Send test message
  echo "[2] Sending test message..."
  RESPONSE=$(curl -s "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
    -d "chat_id=${TELEGRAM_CHAT_ID}" \
    -d "text=✅ Bot verification successful! Your freelance lead bot is connected." \
    -d "parse_mode=Markdown")

  OK=$(echo "$RESPONSE" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('ok', False))" 2>/dev/null || echo "false")

  if [ "$OK" = "True" ] || [ "$OK" = "true" ]; then
    echo "  Test message sent successfully!"
    echo ""
    echo "=== Setup Complete ==="
    echo "  Bot: @${BOT_USERNAME}"
    echo "  Chat ID: ${TELEGRAM_CHAT_ID}"
  else
    echo "  Test message FAILED"
    echo "  Response: $RESPONSE"
    echo ""
    echo "Troubleshooting:"
    echo "  - Make sure you've started the bot (/start)"
    echo "  - Verify TELEGRAM_CHAT_ID is your personal user ID, not channel ID"
    echo "  - For channels, use format: -100xxxxxxxxxx"
  fi
else
  echo "=== Manual Verification ==="
  echo "After setting TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in .env,"
  echo "run this script again to verify the connection."
fi

echo ""
echo "=== WorkSonar Integration ==="
echo ""
echo "To receive WorkSonar alerts in your bot:"
echo "  1. In WorkSonar → Settings → Notifications → Telegram"
echo "  2. Enter your bot token: \${TELEGRAM_BOT_TOKEN}"
echo "  3. Enter your chat ID: \${TELEGRAM_CHAT_ID}"
echo "  4. Test with WorkSonar's built-in test button"
echo ""
echo "WorkSonar will now send job alerts to your Telegram chat."
echo "The n8n workflow 02-worksonar-hubspot-sync.json listens for these"
echo "messages via the Telegram Bot Trigger node."
echo ""
echo "IMPORTANT: The n8n Telegram trigger bot and WorkSonar must use the"
echo "SAME bot token so n8n can process the WorkSonar alerts."
