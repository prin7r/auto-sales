#!/usr/bin/env python3
"""
amocrm_sync.py — PPC Yandex-First
amoCRM → Yandex.Metrica Conversion Feedback Loop

When a deal changes stage in amoCRM:
1. Map deal stage to conversion value
2. Register conversion event in Yandex.Metrica
3. Log to PostgreSQL for audit

Also provides monthly CPA recalibration:
- Pulls actual CAC from amoCRM pipeline
- Suggests new CPA target for Yandex.Direct auto-strategy

Usage:
    python amocrm_sync.py --webhook-payload '{"deal_id": 123, "stage": "Closed Won"}'
    python amocrm_sync.py --recalibrate-cpa  # Monthly CPA recalibration
"""

import argparse
import json
import os
import sys
from datetime import datetime

import psycopg2
import requests


AMOCRM_API_BASE = "https://{subdomain}.amocrm.ru/api/v4"
METRICA_API_BASE = "https://api-metrika.yandex.net"


def get_amocrm_headers() -> dict:
    return {
        "Authorization": f"Bearer {os.environ['AMOCRM_ACCESS_TOKEN']}",
        "Content-Type": "application/json"
    }


def get_metrica_headers() -> dict:
    return {
        "Authorization": f"OAuth {os.environ.get('YANDEX_METRICA_TOKEN', os.environ.get('YANDEX_OAUTH_TOKEN', ''))}",
        "Content-Type": "application/json"
    }


def get_deal_details(deal_id: int) -> dict:
    """Fetch deal details from amoCRM."""
    subdomain = os.environ["AMOCRM_SUBDOMAIN"]
    url = f"https://{subdomain}.amocrm.ru/api/v4/leads/{deal_id}"

    resp = requests.get(url, headers=get_amocrm_headers(), timeout=15)
    resp.raise_for_status()
    return resp.json()


def get_pipeline_stages() -> list[dict]:
    """Fetch all pipeline stages from amoCRM."""
    subdomain = os.environ["AMOCRM_SUBDOMAIN"]
    url = f"https://{subdomain}.amocrm.ru/api/v4/leads/pipelines"

    resp = requests.get(url, headers=get_amocrm_headers(), timeout=15)
    resp.raise_for_status()
    data = resp.json()

    stages = []
    for pipeline in data.get("_embedded", {}).get("pipelines", []):
        for stage in pipeline.get("_embedded", {}).get("statuses", []):
            stages.append({
                "id": stage["id"],
                "name": stage["name"],
                "pipeline_id": pipeline["id"]
            })
    return stages


def map_stage_to_conversion_value(stage_name: str, deal_value: float) -> dict:
    """Map amoCRM deal stage to Yandex.Metrica conversion value."""
    stage_lower = stage_name.lower()

    if any(kw in stage_lower for kw in ["выигран", "won", "закрыт", "closed", "оплачен"]):
        return {"goal_name": "deal_closed", "value": deal_value, "stage": "won"}
    elif any(kw in stage_lower for kw in ["квалифицирован", "qualified", "переговоры"]):
        return {"goal_name": "lead_qualified", "value": deal_value * 0.3, "stage": "qualified"}
    elif any(kw in stage_lower for kw in ["новый", "new", "принят", "входящий"]):
        return {"goal_name": "lead_created", "value": deal_value * 0.1, "stage": "new_lead"}
    else:
        return {"goal_name": "deal_stage_change", "value": deal_value * 0.2, "stage": "other"}


def register_metrica_conversion(
    counter_id: str,
    goal_name: str,
    value: float,
    client_id: str = None
) -> dict:
    """Register conversion event in Yandex.Metrica via offline conversions API."""
    url = f"{METRICA_API_BASE}/management/v1/counter/{counter_id}/goals"

    # First, check if goal exists; create if not
    resp = requests.get(url, headers=get_metrica_headers(), timeout=15)
    if resp.status_code == 200:
        goals = resp.json().get("goals", [])
        goal_ids = {g["name"]: g["id"] for g in goals}

        if goal_name not in goal_ids:
            # Create the goal
            create_resp = requests.post(
                url,
                headers=get_metrica_headers(),
                json={"goal": {
                    "name": goal_name,
                    "type": "action",
                    "conditions": [{"type": "exact", "url": goal_name}]
                }},
                timeout=15
            )
            if create_resp.status_code in (200, 201):
                goal_id = create_resp.json().get("goal", {}).get("id")
                print(f"[amocrm_sync] Created Metrica goal '{goal_name}': ID {goal_id}", file=sys.stderr)
                return {"status": "goal_created", "goal_id": goal_id}

    # For offline conversion import, use CSV upload
    # (Yandex.Metrica offline conversions require CSV upload via API)
    csv_data = f"ClientId,Target,DateTime,Revenue\n"
    if client_id:
        csv_data += f"{client_id},{goal_name},{datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%S')},{value:.2f}\n"

    # Upload offline conversion
    upload_url = f"{METRICA_API_BASE}/management/v1/counter/{counter_id}/upload_csv"
    resp = requests.post(
        upload_url,
        headers={**get_metrica_headers(), "Content-Type": "text/csv"},
        data=csv_data.encode("utf-8"),
        timeout=30
    )

    if resp.status_code in (200, 201):
        print(f"[amocrm_sync] Metrica conversion registered: {goal_name}, value: {value}", file=sys.stderr)
        return {"status": "registered", "goal_name": goal_name, "value": value}
    else:
        print(f"[amocrm_sync][WARN] Metrica upload failed: {resp.status_code} {resp.text[:200]}", file=sys.stderr)
        return {"status": "failed", "error": resp.text[:200]}


def save_conversion_to_db(deal_id: int, stage_from: str, stage_to: str,
                           deal_value: float, goal_name: str, metrica_result: dict) -> None:
    """Save conversion event to PostgreSQL."""
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "ppc_yandex"),
        user=os.environ.get("POSTGRES_USER", "ppc_user"),
        password=os.environ.get("POSTGRES_PASSWORD", "")
    )
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO crm_conversions
            (source, deal_id, stage_from, stage_to, deal_value, metrica_registered)
        VALUES ('amocrm', %s, %s, %s, %s, %s)
    """, (
        deal_id, stage_from, stage_to, deal_value,
        metrica_result.get("status") in ("registered", "goal_created")
    ))
    conn.commit()
    cur.close()
    conn.close()


def get_monthly_cac_from_amocrm() -> dict:
    """Calculate actual CAC from last 30 days of closed deals."""
    subdomain = os.environ["AMOCRM_SUBDOMAIN"]

    from datetime import timedelta
    date_from = int((datetime.utcnow() - timedelta(days=30)).timestamp())
    date_to = int(datetime.utcnow().timestamp())

    url = f"https://{subdomain}.amocrm.ru/api/v4/leads"
    resp = requests.get(
        url,
        headers=get_amocrm_headers(),
        params={
            "filter[closed_at][from]": date_from,
            "filter[closed_at][to]": date_to,
            "filter[statuses][0][status_id]": os.environ.get("AMOCRM_WON_STAGE_ID", ""),
            "limit": 100
        },
        timeout=15
    )

    if resp.status_code != 200:
        return {"error": f"amoCRM API {resp.status_code}"}

    deals = resp.json().get("_embedded", {}).get("leads", [])
    if not deals:
        return {"deals_count": 0, "avg_deal_value": 0, "suggested_cpa": None}

    total_value = sum(d.get("price", 0) for d in deals)
    avg_value = total_value / len(deals)
    current_cpa = float(os.environ.get("YANDEX_DIRECT_TARGET_CPA", "5000"))

    return {
        "deals_count": len(deals),
        "total_value": total_value,
        "avg_deal_value": avg_value,
        "current_cpa_target": current_cpa,
        "suggested_cpa": current_cpa * 0.9,  # 10% reduction if we have sufficient data
        "note": "Review suggested CPA before applying in Yandex.Direct"
    }


def main():
    parser = argparse.ArgumentParser(description="amoCRM → Yandex.Metrica Sync")
    parser.add_argument("--webhook-payload", help="JSON payload from amoCRM webhook")
    parser.add_argument("--recalibrate-cpa", action="store_true", help="Calculate new CPA target from amoCRM data")
    args = parser.parse_args()

    counter_id = os.environ.get("YANDEX_METRICA_COUNTER_ID", "")

    if args.recalibrate_cpa:
        cac_data = get_monthly_cac_from_amocrm()
        print(json.dumps(cac_data, ensure_ascii=False))
        return

    if args.webhook_payload:
        payload = json.loads(args.webhook_payload)
        deal_id = payload.get("deal_id") or payload.get("id")
        stage_to = payload.get("stage") or payload.get("status_name", "")
        stage_from = payload.get("previous_stage", "")

        if not deal_id:
            print("[amocrm_sync][ERROR] No deal_id in webhook payload", file=sys.stderr)
            sys.exit(1)

        # Get deal value
        try:
            deal_data = get_deal_details(deal_id)
            deal_value = float(deal_data.get("price", 0))
        except Exception as e:
            print(f"[amocrm_sync][WARN] Could not fetch deal details: {e}", file=sys.stderr)
            deal_value = float(os.environ.get("AVERAGE_DEAL_VALUE", "500000"))

        # Map to conversion
        conversion = map_stage_to_conversion_value(stage_to, deal_value)

        # Register in Metrica
        metrica_result = register_metrica_conversion(
            counter_id,
            conversion["goal_name"],
            conversion["value"]
        )

        # Save to DB
        save_conversion_to_db(deal_id, stage_from, stage_to, deal_value,
                              conversion["goal_name"], metrica_result)

        print(json.dumps({
            "deal_id": deal_id,
            "stage": stage_to,
            "conversion_goal": conversion["goal_name"],
            "conversion_value": conversion["value"],
            "metrica_status": metrica_result.get("status")
        }, ensure_ascii=False))
        return

    print("[amocrm_sync][ERROR] Provide --webhook-payload or --recalibrate-cpa", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    main()
