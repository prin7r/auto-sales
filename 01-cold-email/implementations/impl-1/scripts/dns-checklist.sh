#!/usr/bin/env bash
# =============================================================================
# Cold Email Pipeline — DNS Configuration Checker
#
# Verifies SPF, DKIM, and DMARC for email domains
#
# Usage:
#   ./dns-checklist.sh yourdomain.ru yourcompany-growth.com
# =============================================================================
set -euo pipefail

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

ok() { echo -e "  ${GREEN}✓${NC} $1"; }
warn() { echo -e "  ${YELLOW}⚠${NC} $1"; }
fail() { echo -e "  ${RED}✗${NC} $1"; }
section() { echo -e "\n${BLUE}━━━ $1 ━━━${NC}"; }

command -v dig >/dev/null 2>&1 || { echo "Install dig (bind-utils or dnsutils)"; exit 1; }

check_domain() {
  local domain="$1"

  section "Domain: $domain"

  # ─── SPF ──────────────────────────────────────────────────────────────────

  echo "SPF record:"
  SPF=$(dig +short TXT "$domain" 2>/dev/null | grep -i "v=spf1" || echo "")
  if [ -z "$SPF" ]; then
    fail "No SPF record found"
    echo "    Required: v=spf1 include:_spf.yandex.net include:_spf.google.com ~all"
  else
    ok "SPF found: $SPF"
    if echo "$SPF" | grep -q "v=spf1"; then
      ok "SPF syntax valid"
    else
      fail "SPF syntax invalid"
    fi
    if echo "$SPF" | grep -q "~all\|?all\|-all"; then
      ok "SPF has 'all' mechanism"
    else
      warn "SPF missing 'all' mechanism"
    fi
  fi

  # ─── DMARC ────────────────────────────────────────────────────────────────

  echo ""
  echo "DMARC record:"
  DMARC=$(dig +short TXT "_dmarc.$domain" 2>/dev/null | grep -i "v=DMARC1" || echo "")
  if [ -z "$DMARC" ]; then
    fail "No DMARC record found at _dmarc.$domain"
    echo "    Required: v=DMARC1; p=quarantine; rua=mailto:dmarc@$domain"
  else
    ok "DMARC found: $DMARC"
    if echo "$DMARC" | grep -q "p=reject\|p=quarantine"; then
      ok "DMARC policy: reject or quarantine (good)"
    elif echo "$DMARC" | grep -q "p=none"; then
      warn "DMARC policy=none (monitoring only — upgrade to quarantine after 2 weeks)"
    fi
    if echo "$DMARC" | grep -q "rua="; then
      ok "DMARC has RUA reporting address"
    else
      warn "DMARC missing rua= (aggregate reporting) — add for visibility"
    fi
  fi

  # ─── DKIM ─────────────────────────────────────────────────────────────────

  echo ""
  echo "DKIM records (common selectors):"

  # Check common Yandex selector
  YANDEX_DKIM=$(dig +short TXT "mail._domainkey.$domain" 2>/dev/null || echo "")
  if [ -n "$YANDEX_DKIM" ]; then
    ok "DKIM (selector: mail): $YANDEX_DKIM"
  else
    warn "DKIM not found for selector 'mail' — check Yandex 360 admin panel for your selector name"
  fi

  # Check Google selector
  GOOGLE_DKIM=$(dig +short TXT "google._domainkey.$domain" 2>/dev/null || echo "")
  if [ -n "$GOOGLE_DKIM" ]; then
    ok "DKIM (selector: google): $GOOGLE_DKIM"
  else
    warn "DKIM not found for selector 'google'"
  fi

  # ─── MX Records ───────────────────────────────────────────────────────────

  echo ""
  echo "MX records:"
  MX=$(dig +short MX "$domain" 2>/dev/null || echo "")
  if [ -z "$MX" ]; then
    fail "No MX records found"
  else
    ok "MX records: $MX"
  fi

  # ─── Blacklist Check ──────────────────────────────────────────────────────

  echo ""
  echo "Blacklist check (MXToolbox):"
  warn "Manual check required: https://mxtoolbox.com/blacklists.aspx?domain=$domain"
  warn "Check this twice per week during warmup period"

  # ─── mail-tester.com reminder ─────────────────────────────────────────────

  echo ""
  echo "Deliverability test:"
  warn "Send test email to: https://mail-tester.com (target score: 9+/10)"
}

# ─── Main ─────────────────────────────────────────────────────────────────────

if [ $# -eq 0 ]; then
  echo "Usage: $0 <domain1> [domain2] [domain3]"
  echo "Example: $0 yourdomain.ru yourcompany-growth.com"
  exit 1
fi

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Cold Email DNS Checker"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

for domain in "$@"; do
  check_domain "$domain"
done

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Required DNS records reference:"
echo ""
echo "SPF (for Yandex 360 + Google Workspace on same domain):"
echo '  TXT @ "v=spf1 include:_spf.yandex.net include:_spf.google.com ~all"'
echo ""
echo "DMARC:"
echo '  TXT _dmarc "v=DMARC1; p=quarantine; rua=mailto:dmarc@yourdomain.ru; pct=100"'
echo ""
echo "DKIM: Get from Yandex 360 admin panel → Domains → DKIM"
echo "DKIM: Get from Google Workspace admin → Apps → Gmail → Authenticate email"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
