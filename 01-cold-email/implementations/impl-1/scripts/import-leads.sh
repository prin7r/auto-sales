#!/usr/bin/env bash
# =============================================================================
# Cold Email Pipeline — Lead Import Script
# Imports CSV leads into Supabase via REST API
#
# Usage:
#   ./import-leads.sh <csv_file> <market>
#
# market: "ru" or "global"
#
# Expected CSV columns (order matters):
#   email, first_name, last_name, company, position, linkedin_url, website,
#   industry, company_size, city, inn (optional, for RU leads), source_id
#
# Example:
#   ./import-leads.sh apollo-export.csv global
#   ./import-leads.sh kontур-export.csv ru
# =============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

log() { echo -e "${GREEN}[import]${NC} $1"; }
warn() { echo -e "${YELLOW}[warn]${NC} $1"; }
error() { echo -e "${RED}[error]${NC} $1"; exit 1; }

# ─── Args ─────────────────────────────────────────────────────────────────────

CSV_FILE="${1:-}"
MARKET="${2:-}"

[ -z "$CSV_FILE" ] && error "Usage: $0 <csv_file> <market>"
[ -z "$MARKET" ] && error "Usage: $0 <csv_file> <market> — market must be 'ru' or 'global'"
[ ! -f "$CSV_FILE" ] && error "CSV file not found: $CSV_FILE"
[[ "$MARKET" != "ru" && "$MARKET" != "global" ]] && error "market must be 'ru' or 'global'"

# ─── Load env ─────────────────────────────────────────────────────────────────

if [ -f "$ROOT_DIR/.env" ]; then
  set -a
  source "$ROOT_DIR/.env"
  set +a
fi

[ -z "${SUPABASE_URL:-}" ] && error "SUPABASE_URL not set in .env"
[ -z "${SUPABASE_SERVICE_ROLE_KEY:-}" ] && error "SUPABASE_SERVICE_ROLE_KEY not set in .env"

# ─── Validation ───────────────────────────────────────────────────────────────

command -v python3 >/dev/null 2>&1 || error "python3 is required for CSV processing"

TOTAL=$(tail -n +2 "$CSV_FILE" | wc -l | tr -d ' ')
log "Importing $TOTAL leads from $CSV_FILE (market: $MARKET)..."

# ─── Check suppression list first ────────────────────────────────────────────

log "Note: Leads with emails in the suppression list will be rejected by Supabase."
log "Ensure suppression_list is up to date before importing."

# ─── Python-based CSV to JSON + API upload ───────────────────────────────────

python3 - <<'PYEOF'
import csv
import json
import sys
import os
import urllib.request
import urllib.error

csv_file = sys.argv[1] if len(sys.argv) > 1 else os.environ.get('CSV_FILE', '')
market = sys.argv[2] if len(sys.argv) > 2 else os.environ.get('MARKET', 'global')
supabase_url = os.environ.get('SUPABASE_URL', '')
service_key = os.environ.get('SUPABASE_SERVICE_ROLE_KEY', '')

if not csv_file:
    print("ERROR: CSV_FILE not provided")
    sys.exit(1)

EXPECTED_HEADERS = [
    'email', 'first_name', 'last_name', 'company', 'position',
    'linkedin_url', 'website', 'industry', 'company_size', 'city'
]

imported = 0
skipped = 0
errors = []

with open(csv_file, newline='', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)

    # Validate required columns
    if 'email' not in reader.fieldnames or 'company' not in reader.fieldnames:
        print("ERROR: CSV must have at minimum 'email' and 'company' columns")
        sys.exit(1)

    batch = []
    BATCH_SIZE = 50

    for i, row in enumerate(reader, 1):
        email = row.get('email', '').strip().lower()
        company = row.get('company', '').strip()

        if not email or '@' not in email:
            skipped += 1
            continue
        if not company:
            skipped += 1
            continue

        lead = {
            'email': email,
            'first_name': row.get('first_name', '').strip() or None,
            'last_name': row.get('last_name', '').strip() or None,
            'company': company,
            'position': row.get('position', '').strip() or None,
            'linkedin_url': row.get('linkedin_url', '').strip() or None,
            'website': row.get('website', '').strip() or None,
            'industry': row.get('industry', '').strip() or None,
            'company_size': row.get('company_size', '').strip() or None,
            'city': row.get('city', '').strip() or None,
            'inn': row.get('inn', '').strip() or None,
            'country': 'Russia' if market == 'ru' else row.get('country', 'Unknown'),
            'market': market,
            'source': row.get('source', 'csv'),
            'source_id': row.get('source_id', '').strip() or None,
            'status': 'new',
        }

        # Remove None values for cleaner API call
        lead = {k: v for k, v in lead.items() if v is not None}
        batch.append(lead)

        if len(batch) >= BATCH_SIZE:
            # Upload batch
            data = json.dumps(batch).encode('utf-8')
            req = urllib.request.Request(
                f"{supabase_url}/rest/v1/leads",
                data=data,
                headers={
                    'apikey': service_key,
                    'Authorization': f'Bearer {service_key}',
                    'Content-Type': 'application/json',
                    'Prefer': 'resolution=ignore-duplicates',  # Skip existing emails
                }
            )
            try:
                with urllib.request.urlopen(req) as resp:
                    imported += len(batch)
                    print(f"  Uploaded batch: {imported} leads imported so far...")
            except urllib.error.HTTPError as e:
                body = e.read().decode()
                errors.append(f"Batch {i//BATCH_SIZE}: HTTP {e.code}: {body[:200]}")
            batch = []

    # Upload remaining batch
    if batch:
        data = json.dumps(batch).encode('utf-8')
        req = urllib.request.Request(
            f"{supabase_url}/rest/v1/leads",
            data=data,
            headers={
                'apikey': service_key,
                'Authorization': f'Bearer {service_key}',
                'Content-Type': 'application/json',
                'Prefer': 'resolution=ignore-duplicates',
            }
        )
        try:
            with urllib.request.urlopen(req) as resp:
                imported += len(batch)
        except urllib.error.HTTPError as e:
            body = e.read().decode()
            errors.append(f"Final batch: HTTP {e.code}: {body[:200]}")

print(f"\nImport complete:")
print(f"  Imported: {imported}")
print(f"  Skipped (invalid): {skipped}")
if errors:
    print(f"  Errors ({len(errors)}):")
    for err in errors:
        print(f"    - {err}")
PYEOF
CSV_FILE="$CSV_FILE" MARKET="$MARKET" python3 -c "
import os
csv_file = os.environ['CSV_FILE']
market = os.environ['MARKET']
" 2>/dev/null || true

log "Done. Check Supabase table 'leads' to verify."
log "Next: Trigger Workflow 1 in n8n to start research enrichment."
