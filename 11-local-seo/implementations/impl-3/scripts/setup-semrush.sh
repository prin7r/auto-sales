#!/usr/bin/env bash
# =============================================================================
# Semrush Local Setup Guide — Interactive Configuration Helper
# Run: bash scripts/setup-semrush.sh
# =============================================================================

set -euo pipefail

BOLD='\033[1m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_step() {
  echo -e "\n${BOLD}${BLUE}Step $1: $2${NC}"
  echo "────────────────────────────────────────"
}

print_success() {
  echo -e "${GREEN}✓ $1${NC}"
}

print_warning() {
  echo -e "${YELLOW}⚠ $1${NC}"
}

echo ""
echo -e "${BOLD}╔══════════════════════════════════════╗${NC}"
echo -e "${BOLD}║   Semrush Local Setup Guide          ║${NC}"
echo -e "${BOLD}║   impl-3: Local SEO Automation       ║${NC}"
echo -e "${BOLD}╚══════════════════════════════════════╝${NC}"

print_step 1 "Prerequisites Check"

# Check .env exists
if [ ! -f ".env" ]; then
  if [ -f ".env.example" ]; then
    cp .env.example .env
    print_warning ".env created from .env.example — fill in your values before continuing"
  else
    print_warning "No .env file found — create one from .env.example"
  fi
else
  print_success ".env file exists"
fi

# Source .env
source .env 2>/dev/null || true

print_step 2 "Semrush Local Setup Instructions"

echo ""
echo "1. Log in to Semrush at: https://www.semrush.com"
echo "2. Navigate to: App Center → Semrush Local"
echo "3. Click 'Add Location'"
echo ""
echo "Enter your NAP data:"
echo "  Name:    ${BUSINESS_NAME:-Your Company Name}"
echo "  Phone:   ${BUSINESS_PHONE:-+7-495-123-45-67}"
echo "  Address: ${BUSINESS_ADDRESS:-Moscow, Russia}"
echo "  Website: ${BUSINESS_WEBSITE:-https://yourcompany.ru}"
echo ""
echo "4. Connect Google Business Profile:"
echo "   Settings → Integrations → Google Business Profile"
echo ""
echo "5. Configure AI Agent:"
echo "   Local → AI Agent → Settings:"

echo ""
echo -e "${BOLD}Recommended AI Agent Settings:${NC}"
cat << 'SETTINGS'
  Tone: Professional
  Language: Russian (primary), English (secondary)

  Business Description:
  "B2B marketing analytics platform. We help companies in Russia and globally
  measure, optimize and scale marketing ROI using data-driven methodologies."

  Posting Topics (add all 5):
  1. Marketing analytics insights and industry data
  2. ROI measurement best practices and case studies
  3. Client success stories and results
  4. Platform features and product updates
  5. Industry benchmarks and competitive data

  Posting Frequency: 2× per week (Tuesday and Friday recommended)
  Photo Upload: Enable (use company/team/office photos)
SETTINGS

print_step 3 "Verify Semrush Local is Working"

echo ""
echo "After setup (usually within 24 hours), verify:"
echo ""
echo "✓ First automated GBP post appears in Google Business Profile"
echo "✓ Business listing shown in Semrush Local dashboard"
echo "✓ Semrush Local API key is valid (test below)"

if [ -n "${SEMRUSH_API_KEY:-}" ] && [ "${SEMRUSH_API_KEY}" != "your_semrush_api_key_here" ]; then
  echo ""
  echo "Testing Semrush API key..."
  response=$(curl -s "https://api.semrush.com/?type=phrase_this&key=${SEMRUSH_API_KEY}&phrase=marketing&export_columns=Ph,Po&database=ru&display_limit=1" 2>&1)
  if echo "$response" | grep -q "ERROR"; then
    print_warning "API key test failed: $response"
  else
    print_success "Semrush API key is valid"
  fi
else
  print_warning "SEMRUSH_API_KEY not set in .env — add it before using n8n workflows"
fi

print_step 4 "Start n8n"

echo ""
echo "Run n8n with Docker Compose:"
echo ""
echo "  docker compose up -d n8n"
echo ""
echo "Access n8n at: http://localhost:5678"
echo ""
echo "Import workflows:"
echo "  1. n8n UI → Workflows → Import"
echo "  2. Import each file from n8n-workflows/"
echo ""
echo "Required n8n Credentials to create:"
echo "  ┌──────────────────────────────────────────────┐"
echo "  │ Name                    │ Type               │"
echo "  ├──────────────────────────────────────────────┤"
echo "  │ Yandex Business API     │ HTTP Header Auth   │"
echo "  │ Anthropic Claude        │ HTTP Header Auth   │"
echo "  │ Telegram Bot            │ Telegram API       │"
echo "  │ Google Sheets           │ Google OAuth2      │"
echo "  │ Yandex.Metrica          │ HTTP Header Auth   │"
echo "  └──────────────────────────────────────────────┘"

print_step 5 "Get Yandex Business OAuth Token"

echo ""
echo "Run the Yandex OAuth helper:"
echo ""
echo "  python3 scripts/yandex-oauth.py"
echo ""
echo "This opens a browser for Yandex authorization."
echo "The token is saved to .env-yandex-tokens"
echo "Copy YANDEX_OAUTH_TOKEN to your n8n credentials."

print_step 6 "Test Workflows"

echo ""
echo "After importing workflows in n8n:"
echo ""
echo "1. Test WF-1 (Yandex Review Responder):"
echo "   n8n → WF-1 → Execute manually"
echo "   Expected: No new reviews (first run) or Telegram notification"
echo ""
echo "2. Test WF-2 (Unified Report):"
echo "   n8n → WF-2 → Execute manually"
echo "   Expected: Data appears in Google Sheets + Telegram message"
echo ""
echo "3. Test WF-3 (NAP Check):"
echo "   n8n → WF-3 → Execute manually"
echo "   Expected: Consistency report in Telegram"

echo ""
echo -e "${GREEN}${BOLD}Setup guide complete!${NC}"
echo "Expected automation live: Week 1 (Semrush GBP) + Week 2-3 (Yandex n8n layer)"
echo ""
