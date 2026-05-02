"""
FastAPI Webhook Server
Receives HeyReach events and triggers Claude agent reply handling
"""

import os
import json
import logging
import hmac
import hashlib
from datetime import datetime

from fastapi import FastAPI, Request, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="LinkedIn SDR Webhook Server", version="1.0.0")


def verify_heyreach_signature(payload: bytes, signature: str) -> bool:
    """Verify HeyReach webhook HMAC signature."""
    secret = os.getenv("HEYREACH_WEBHOOK_SECRET", "")
    if not secret:
        return True  # Skip verification if no secret configured

    expected = hmac.new(
        secret.encode(), payload, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(f"sha256={expected}", signature)


async def handle_reply_async(reply_data: dict) -> None:
    """Background task: process reply with Claude agent."""
    try:
        from src.agent.sdr_agent import SDRAgent
        agent = SDRAgent()
        result = agent.handle_reply(reply_data)
        logger.info(f"[WEBHOOK] Reply handled: {result[:100]}")
    except Exception as e:
        logger.error(f"[WEBHOOK] Failed to handle reply: {e}")


@app.get("/health")
async def health():
    return {"status": "ok", "service": "linkedin-sdr-webhooks", "time": datetime.utcnow().isoformat()}


@app.post("/webhooks/heyreach")
async def heyreach_webhook(request: Request, background_tasks: BackgroundTasks):
    """HeyReach event webhook — new reply, connection accepted, etc."""
    body = await request.body()
    signature = request.headers.get("X-HeyReach-Signature", "")

    if not verify_heyreach_signature(body, signature):
        raise HTTPException(status_code=401, detail="Invalid signature")

    try:
        payload = json.loads(body)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON")

    event_type = payload.get("eventType", "unknown")
    logger.info(f"[HEYREACH_WEBHOOK] Event: {event_type}")

    if event_type == "NEW_MESSAGE":
        # New reply from prospect — trigger Claude agent
        reply_data = {
            "lead_id": payload.get("leadId"),
            "lead_name": payload.get("leadName"),
            "company": payload.get("company"),
            "linkedin_url": payload.get("linkedinProfileUrl"),
            "message": payload.get("messageText"),
            "timestamp": payload.get("timestamp"),
            "campaign_id": payload.get("campaignId"),
        }
        background_tasks.add_task(handle_reply_async, reply_data)
        return JSONResponse({"ok": True, "queued": "reply_handling"})

    elif event_type == "CONNECTION_ACCEPTED":
        logger.info(
            f"[HEYREACH_WEBHOOK] Connection accepted: {payload.get('linkedinProfileUrl')}"
        )
        # Update PostgreSQL via direct query
        from src.tools.postgres_tools import PostgresTools
        db = PostgresTools()
        linkedin_url = payload.get("linkedinProfileUrl")
        if linkedin_url:
            db.update_prospect_status(linkedin_url, "connected")
        return JSONResponse({"ok": True})

    elif event_type == "CAMPAIGN_FINISHED":
        logger.info(f"[HEYREACH_WEBHOOK] Campaign finished: {payload.get('campaignId')}")
        return JSONResponse({"ok": True})

    return JSONResponse({"ok": True, "event_type": event_type})


@app.post("/webhooks/n8n/morning-session")
async def n8n_morning_session(request: Request, background_tasks: BackgroundTasks):
    """Triggered by n8n cron at 9 AM — start daily morning session."""
    secret = request.headers.get("X-N8N-Secret", "")
    if secret != os.getenv("N8N_WEBHOOK_SECRET", ""):
        raise HTTPException(status_code=401, detail="Unauthorized")

    body = await request.json()
    prospects = body.get("prospects", [])

    async def run_morning():
        from src.agent.sdr_agent import SDRAgent
        agent = SDRAgent()
        result = agent.morning_session(prospects)
        logger.info(f"[N8N_WEBHOOK] Morning session complete: {result[:100]}")

    background_tasks.add_task(run_morning)
    return JSONResponse({"ok": True, "prospects_count": len(prospects)})


@app.post("/webhooks/n8n/weekly-learning")
async def n8n_weekly_learning(request: Request, background_tasks: BackgroundTasks):
    """Triggered by n8n cron Sunday 8 PM — weekly learning session."""
    secret = request.headers.get("X-N8N-Secret", "")
    if secret != os.getenv("N8N_WEBHOOK_SECRET", ""):
        raise HTTPException(status_code=401, detail="Unauthorized")

    async def run_learning():
        from src.agent.sdr_agent import SDRAgent
        agent = SDRAgent()
        result = agent.weekly_learning_session()
        logger.info(f"[N8N_WEBHOOK] Weekly learning complete: {result[:100]}")

    background_tasks.add_task(run_learning)
    return JSONResponse({"ok": True})


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "3001"))
    uvicorn.run(app, host="0.0.0.0", port=port)
