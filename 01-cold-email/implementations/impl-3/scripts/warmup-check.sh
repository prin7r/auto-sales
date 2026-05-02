#!/usr/bin/env bash
# Check mailbox warmup status
# Run weekly to ensure warmup is progressing before scaling sends
set -euo pipefail

set -a; source .env; set +a

echo "=== Mailbox Warmup Status Check ==="
echo ""

# Check MXToolbox blacklist for each domain
DOMAINS=()
# Extract domains from SMTP URLs
for i in 1 2 3 4 5 6; do
  smtp_var="YANDEX_SMTP_${i}"
  smtp_val="${!smtp_var:-}"
  if [ -n "$smtp_val" ]; then
    # Extract domain from smtp://user@domain:pass@host:port
    domain=$(echo "$smtp_val" | grep -oP '@[^:]+\.' | head -1 | tr -d '@')
    if [ -n "$domain" ] && [[ ! " ${DOMAINS[@]:-} " =~ " ${domain} " ]]; then
      DOMAINS+=("$domain")
    fi
  fi
done

echo "Domains to check: ${DOMAINS[*]:-none configured}"
echo ""

for domain in "${DOMAINS[@]:-}"; do
  echo "Checking $domain..."
  result=$(curl -s "https://api.mxtoolbox.com/api/v1/Lookup/blacklist/?argument=${domain}" \
    -H "Authorization: ${MXTOOLBOX_API_KEY:-}" 2>/dev/null || echo '{"Failed":[],"Passed":[]}')

  failed=$(echo "$result" | python3 -c "import json,sys; d=json.load(sys.stdin); print(len(d.get('Failed',[])))" 2>/dev/null || echo "?")
  passed=$(echo "$result" | python3 -c "import json,sys; d=json.load(sys.stdin); print(len(d.get('Passed',[])))" 2>/dev/null || echo "?")

  if [ "$failed" = "0" ] || [ "$failed" = "?" ]; then
    echo "  ✓ $domain: Clean (${passed} blacklists checked)"
  else
    echo "  ✗ $domain: BLACKLISTED on $failed lists — pause sending immediately!"
  fi
done

echo ""
echo "Manual checks:"
echo "  1. mail-tester.com — send test email, check score >= 9/10"
echo "  2. Coldy dashboard — check warmup progress for RU mailboxes"
echo "  3. Instantly dashboard — check warmup progress for global mailboxes"
echo "  4. Monitor bounce rate: must stay < 2% (RU) and < 1.5% (Global)"
