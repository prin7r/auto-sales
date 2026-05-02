# Operations Runbook — Implementation 2: FirstPromoter + Make.com

## Daily Operations

### Morning Check (5 minutes)
1. Make.com → Scenarios — all 3 scenarios show green (active)
2. FirstPromoter → Dashboard — check for new affiliate signups overnight
3. Slack #affiliates — review any overnight conversion alerts
4. Make.com → History — verify last 24h executions have no errors

### Weekly (15 minutes)
1. FirstPromoter → Analytics → review affiliate performance by referrals
2. HubSpot → Reports → referral pipeline conversion rate
3. amoCRM → Analytics → партнерские лиды pipeline stage distribution
4. Check Make.com operation count (Pro plan = 10K/month limit)

---

## Common Operations

### Add a new affiliate manually

```bash
curl -X POST "https://firstpromoter.com/api/v1/affiliates/create" \
  -H "x-api-key: $FIRSTPROMOTER_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "partner@example.com",
    "first_name": "Name",
    "last_name": "Surname",
    "profile": {
      "country": "RU",
      "payout_currency": "RUB"
    }
  }'
```

Make.com Scenario 1 fires automatically on creation.

### Approve a payout manually (global affiliate)

In FirstPromoter → Payouts → Pending → click Approve. FirstPromoter sends to PayPal natively.

### Approve a RU payout manually (if Make.com failed)

```bash
# 1. Get payout details from FirstPromoter
curl "https://firstpromoter.com/api/v1/payouts/list?state=approved" \
  -H "x-api-key: $FIRSTPROMOTER_API_KEY"

# 2. Manually trigger YooKassa payout
AFFILIATE_CARD="4111111111111111"  # Get from amoCRM contact field
AMOUNT="5000.00"
SHOP_ID="$YOOKASSA_SHOP_ID"
SECRET="$YOOKASSA_SECRET_KEY"
AUTH=$(echo -n "$SHOP_ID:$SECRET" | base64)

curl -X POST "https://api.yookassa.ru/v3/payouts" \
  -H "Authorization: Basic $AUTH" \
  -H "Content-Type: application/json" \
  -H "Idempotence-Key: manual-$(date +%s)" \
  -d "{
    \"amount\": {\"value\": \"$AMOUNT\", \"currency\": \"RUB\"},
    \"payout_destination_data\": {
      \"type\": \"bank_card\",
      \"card\": {\"number\": \"$AFFILIATE_CARD\"}
    },
    \"description\": \"Manual payout - partner commission\"
  }"
```

### Upgrade affiliate to Silver tier

1. FirstPromoter → Affiliates → find affiliate → Edit
2. Change commission to 25%
3. Change cookie duration to 120 days
4. Save
5. Slack/Telegram: notify affiliate of upgrade

### Refresh amoCRM access token (expires every 24h)

```bash
curl -X POST "https://app.amocrm.ru/oauth2/access_token" \
  -H "Content-Type: application/json" \
  -d "{
    \"client_id\": \"$AMOCRM_CLIENT_ID\",
    \"client_secret\": \"$AMOCRM_CLIENT_SECRET\",
    \"grant_type\": \"refresh_token\",
    \"refresh_token\": \"$AMOCRM_REFRESH_TOKEN\",
    \"redirect_uri\": \"https://yourcompany.com\"
  }"
```

Save new `access_token` and `refresh_token` to .env and update Make.com amoCRM connection.

---

## Troubleshooting

### Make.com scenario not processing new affiliates

1. Go to Make.com → Scenarios → Scenario 1 → click History
2. Check if webhook events are arriving (should show in history even if filtered out)
3. If no events: check FirstPromoter → Settings → Webhooks — URL must match Scenario 1 webhook URL exactly
4. If events arriving but filtered: check filter condition in module 2 (event == "affiliate.created")
5. If CRM module failing: re-authorize CRM connection (HubSpot/amoCRM OAuth expires)

**Common fix:** Click the connection name in Make.com module → Re-authorize → Save

### amoCRM contact not created for RU affiliate

1. Make.com Scenario 1 → History → find the execution → expand
2. Look for module 10 (amoCRM create contact) — check error
3. Common errors:
   - `401 Unauthorized`: amoCRM token expired → refresh token and update connection
   - `422 Validation`: field ID wrong → check AMOCRM_FIELD_* values in .env match actual field IDs
   - Filter not matching: affiliate.country might be lowercase "ru" — check FirstPromoter profile

### HubSpot contact not created for global affiliate

1. Make.com Scenario 1 → History → find execution → look at module 20 (HubSpot)
2. Common errors:
   - `409 Conflict`: contact already exists → add "create or update" logic (update Make.com to use ActionCreateOrUpdateContact)
   - Property name mismatch: check `firstpromoter_affiliate_id` property exists in HubSpot

### YooKassa payout failing in Scenario 3

1. Check Make.com Scenario 3 → History → HTTP module response
2. Common rejection reasons from YooKassa:
   - `invalid_card`: card number wrong or not associated with a bank
   - `insufficient_recipient_funds`: recipient card limit reached
   - `rejected_by_payee`: bank declined
   - `internal_server_error`: retry with new idempotency key
3. If `forbidden`: Payout API not enabled for your account — contact YooKassa support

### Make.com hitting operation limit

Pro plan = 10,000 operations/month. Each scenario execution uses ~5-8 operations.
- At 200 affiliates with 5 conversions/month each = 1,000 conversions = 5,000-8,000 operations ✓
- If exceeding: upgrade to Teams plan ($159/month) for 50K operations

Monitor: Make.com → Organization → Usage

---

## KPIs to Track

| Metric | Source | Target |
|--------|--------|--------|
| Affiliate signup rate | FirstPromoter → Analytics | ≥ 5 new/month |
| Referral click rate | FirstPromoter → Clicks | ≥ 50 clicks/month |
| Conversion rate (click→signup) | FirstPromoter → Conversions | ≥ 5% |
| Paid conversion rate (signup→paid) | FirstPromoter → Revenue | ≥ 15% |
| Make.com errors/month | Make.com → History | < 1% of executions |
| Avg affiliate commission | FirstPromoter → Payouts | ≥ $50/affiliate/month |

---

## Emergency Contacts

| Issue | Contact |
|-------|---------|
| FirstPromoter bug | support@firstpromoter.com or in-app chat |
| Make.com outage | status.make.com + support@make.com |
| YooKassa payout block | +7 800 250-66-00 or yookassa.ru/my/support |
| HubSpot API issue | developers.hubspot.com/support |
| amoCRM access problem | amocrm.ru/support |
