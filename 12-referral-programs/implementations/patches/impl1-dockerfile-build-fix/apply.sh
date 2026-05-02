#!/usr/bin/env bash
# Apply patch: copy corrected Dockerfile to impl-1/payout-service/Dockerfile
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
IMPL_DIR="$(dirname "$(dirname "$SCRIPT_DIR")")"
TARGET="$IMPL_DIR/impl-1/payout-service/Dockerfile"

echo "Applying patch: $TARGET"
# Strip the leading comment lines (lines starting with #) from corrected-Dockerfile
grep -v '^#' "$SCRIPT_DIR/corrected-Dockerfile" | sed '/^$/N;/^\n$/d' > "$TARGET"
echo "Done. Dockerfile updated."
echo ""
echo "New Dockerfile contents:"
cat "$TARGET"
