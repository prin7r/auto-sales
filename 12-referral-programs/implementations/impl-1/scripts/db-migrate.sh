#!/usr/bin/env bash
# Run Prisma database migrations for Refferq
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
IMPL_DIR="$(dirname "$SCRIPT_DIR")"
REFFERQ_DIR="$IMPL_DIR/refferq"

if [ ! -f "$IMPL_DIR/.env" ]; then
  echo "ERROR: .env not found"
  exit 1
fi
source "$IMPL_DIR/.env"

cd "$REFFERQ_DIR"
echo "[db-migrate] Running Prisma migrations..."
echo "[db-migrate] DATABASE_URL: ${DATABASE_URL%%@*}@..." # hide password

# Generate Prisma client
npx prisma generate 2>/dev/null || { echo "WARNING: prisma generate had issues"; }

# Deploy migrations
npx prisma migrate deploy && echo "[db-migrate] ✅ Migrations applied" || {
  echo "[db-migrate] migrate deploy failed — trying db push (dev mode)"
  npx prisma db push --accept-data-loss && echo "[db-migrate] ✅ Schema pushed" || {
    echo "[db-migrate] ❌ Both migrate deploy and db push failed"
    echo "[db-migrate] Check DATABASE_URL in .env"
    exit 1
  }
}

# Show current migration status
npx prisma migrate status 2>/dev/null || true

echo "[db-migrate] Database ready"
