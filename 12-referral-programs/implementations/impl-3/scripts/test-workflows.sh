#!/usr/bin/env bash
# =============================================================================
# End-to-End Test Script for Referral impl-3
# Tests all workflows with mock data
# Run: bash scripts/test-workflows.sh
# =============================================================================

set -euo pipefail

source .env 2>/dev/null || true

N8N_BASE="${N8N_WEBHOOK_BASE_URL:-http://localhost:5678}"
DB_URL="${DATABASE_URL:-postgresql://postgres:postgres@localhost:5432/referral}"

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

pass() { echo -e "${GREEN}✓ PASS: $1${NC}"; }
fail() { echo -e "${RED}✗ FAIL: $1${NC}"; }
info() { echo -e "${YELLOW}→ $1${NC}"; }

echo "============================================"
echo " Referral impl-3 — End-to-End Tests"
echo "============================================"
echo ""

ERRORS=0

# Test 1: Partner Signup (WF-1)
info "Test 1: Partner Signup (WF-1)"

SIGNUP_RESPONSE=$(curl -s -X POST "${N8N_BASE}/webhook/partner-signup" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Тест Петров",
    "email": "e2e-test@example.com",
    "company": "E2E Test ООО",
    "city": "Москва",
    "telegram": "@e2etest",
    "phone": "+7-999-000-00-00"
  }' 2>/dev/null)

if echo "$SIGNUP_RESPONSE" | grep -q '"success":true'; then
  REF_CODE=$(echo "$SIGNUP_RESPONSE" | grep -o '"ref_code":"[^"]*"' | cut -d'"' -f4)
  pass "Partner signup returned success (ref_code: $REF_CODE)"
else
  fail "Partner signup failed: $SIGNUP_RESPONSE"
  ERRORS=$((ERRORS + 1))
  REF_CODE="RU-MSK-999" # fallback for next tests
fi

sleep 1

# Test 2: Referral Conversion (WF-2) — valid ref code
info "Test 2: Referral Conversion — valid ref code (WF-2)"

CONV_RESPONSE=$(curl -s -X POST "${N8N_BASE}/webhook/referral-conversion" \
  -H "Content-Type: application/json" \
  -d "{
    \"ref_code\": \"${REF_CODE}\",
    \"email\": \"lead@testcompany.ru\",
    \"name\": \"Тест Лид\",
    \"company\": \"Клиент ООО\",
    \"phone\": \"+7-888-000-00-00\",
    \"source\": \"link\"
  }" 2>/dev/null)

if echo "$CONV_RESPONSE" | grep -q '"success":true'; then
  pass "Referral conversion tracked successfully"
else
  fail "Referral conversion failed: $CONV_RESPONSE"
  ERRORS=$((ERRORS + 1))
fi

sleep 1

# Test 3: Invalid ref code (WF-2)
info "Test 3: Invalid ref code — should not crash (WF-2)"

INVALID_RESPONSE=$(curl -s -X POST "${N8N_BASE}/webhook/referral-conversion" \
  -H "Content-Type: application/json" \
  -d '{
    "ref_code": "INVALID-CODE-XYZ",
    "email": "notareferral@test.com",
    "name": "No Ref"
  }' 2>/dev/null)

if echo "$INVALID_RESPONSE" | grep -q '"success"'; then
  pass "Invalid ref code handled gracefully"
else
  fail "Invalid ref code caused error: $INVALID_RESPONSE"
  ERRORS=$((ERRORS + 1))
fi

sleep 1

# Test 4: Missing ref code (WF-2)
info "Test 4: No ref code — should skip silently (WF-2)"

NO_REF_RESPONSE=$(curl -s -X POST "${N8N_BASE}/webhook/referral-conversion" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "noreferral@test.com",
    "name": "Direct Lead"
  }' 2>/dev/null)

if echo "$NO_REF_RESPONSE" | grep -q '"success"'; then
  pass "No ref code handled silently"
else
  fail "No ref code caused error: $NO_REF_RESPONSE"
  ERRORS=$((ERRORS + 1))
fi

sleep 1

# Test 5: Database check
info "Test 5: Verify partner in PostgreSQL"

if command -v psql &>/dev/null; then
  DB_COUNT=$(psql "$DB_URL" -t -c "SELECT COUNT(*) FROM partners WHERE email = 'e2e-test@example.com';" 2>/dev/null | tr -d ' \n' || echo "0")
  if [ "$DB_COUNT" = "1" ]; then
    pass "Partner record found in PostgreSQL"
  else
    fail "Partner not found in DB (count: $DB_COUNT)"
    ERRORS=$((ERRORS + 1))
  fi
else
  info "psql not available locally — check DB via Docker:"
  echo "  docker exec referral_postgres psql -U postgres -d referral -c \"SELECT * FROM partners WHERE email = 'e2e-test@example.com';\""
fi

# Test 6: WF-4 Leaderboard (manual trigger test)
info "Test 6: Monthly Leaderboard — note: scheduled, not webhook"
echo "  To test manually: n8n → WF-4 → Execute Workflow"
echo "  Expected: Telegram message posted to partner channel"

# Cleanup test data
info "Cleanup: Remove test partner from DB"

if command -v psql &>/dev/null; then
  psql "$DB_URL" -c "DELETE FROM referrals WHERE lead_email = 'lead@testcompany.ru';" &>/dev/null || true
  psql "$DB_URL" -c "DELETE FROM partners WHERE email = 'e2e-test@example.com';" &>/dev/null || true
  pass "Test data cleaned up"
else
  echo "  Manual cleanup:"
  echo "  docker exec referral_postgres psql -U postgres -d referral -c \"DELETE FROM partners WHERE email='e2e-test@example.com';\""
fi

echo ""
echo "============================================"
if [ $ERRORS -eq 0 ]; then
  echo -e "${GREEN}All tests passed! ($ERRORS errors)${NC}"
else
  echo -e "${RED}$ERRORS test(s) failed — check n8n logs${NC}"
  echo ""
  echo "Troubleshooting:"
  echo "  docker logs referral_n8n --tail=50"
  echo "  http://localhost:5678 → Executions (see error details)"
fi
echo "============================================"

exit $ERRORS
