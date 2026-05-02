"""
FastAPI API Server — Intelligence Platform
Analytics endpoints + webhook receivers
"""

import os
import json
import logging
from datetime import datetime

import psycopg2
import psycopg2.extras
from fastapi import FastAPI, Request, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)
app = FastAPI(title="Freelance Intelligence Platform", version="1.0.0")

DATABASE_URL = os.environ["DATABASE_URL"]


def get_conn():
    return psycopg2.connect(DATABASE_URL)


def query_view(view_name: str) -> list[dict]:
    conn = get_conn()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(f"SELECT * FROM {view_name}")
            return [dict(row) for row in cur.fetchall()]
    finally:
        conn.close()


@app.get("/health")
def health():
    return {"status": "ok", "service": "freelance-intelligence", "time": datetime.utcnow().isoformat()}


@app.get("/analytics/top-opportunities")
def top_opportunities(limit: int = 10, min_score: float = 1.5):
    """Get top scoring unseen opportunities."""
    from src.intelligence.scorer import get_top_opportunities
    jobs = get_top_opportunities(limit=limit, min_score=min_score)
    return {"count": len(jobs), "jobs": jobs}


@app.get("/analytics/performance")
def proposal_performance():
    """Proposal performance by week and platform."""
    return query_view("v_proposal_performance")


@app.get("/analytics/budget-map")
def budget_map():
    """Budget distribution by platform and category."""
    return query_view("v_budget_map")


@app.get("/analytics/platform-coverage")
def platform_coverage():
    """Job collection stats per platform."""
    return query_view("v_platform_coverage")


@app.get("/analytics/blue-ocean")
def blue_ocean():
    """Blue ocean opportunities today."""
    return query_view("v_blue_ocean_today")


@app.get("/analytics/trending-skills")
def trending_skills():
    """Trending skill demands in the market."""
    return query_view("v_trending_skills")


@app.post("/webhooks/n8n/run-digest")
async def run_digest(request: Request, background_tasks: BackgroundTasks):
    """Trigger daily digest (called by n8n at 8 AM)."""
    secret = request.headers.get("X-N8N-Secret", "")
    if secret != os.getenv("N8N_WEBHOOK_SECRET", ""):
        raise HTTPException(status_code=401, detail="Unauthorized")

    async def _run():
        from src.intelligence.daily_digest import run_daily_digest
        run_daily_digest()

    background_tasks.add_task(_run)
    return JSONResponse({"ok": True, "queued": "daily_digest"})


@app.post("/webhooks/n8n/collect-jobs")
async def collect_jobs(request: Request, background_tasks: BackgroundTasks):
    """Trigger Apify collection (called by n8n every 30 min)."""
    secret = request.headers.get("X-N8N-Secret", "")
    if secret != os.getenv("N8N_WEBHOOK_SECRET", ""):
        raise HTTPException(status_code=401, detail="Unauthorized")

    body = await request.json()
    platforms = body.get("platforms", ["upwork", "pph", "freelancer"])

    async def _collect():
        from src.collectors.apify_collector import ApifyCollector
        collector = ApifyCollector()
        for platform in platforms:
            try:
                method = getattr(collector, f"collect_{platform}")
                count = method()
                logger.info(f"Collected {count} jobs from {platform}")
            except Exception as e:
                logger.error(f"Collection failed for {platform}: {e}")

    background_tasks.add_task(_collect)
    return JSONResponse({"ok": True, "platforms": platforms})


@app.put("/proposals/{proposal_id}/status")
async def update_proposal_status(proposal_id: str, request: Request):
    """Update proposal status (submitted, won, lost, replied)."""
    body = await request.json()
    status = body.get("status")
    allowed = {"submitted", "replied", "won", "lost", "draft"}
    if status not in allowed:
        raise HTTPException(status_code=400, detail=f"Status must be one of: {allowed}")

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            extra_cols = ""
            extra_vals = []
            if status == "submitted":
                extra_cols = ", submitted_at = NOW()"
            elif status == "replied":
                extra_cols = ", replied_at = NOW()"
                if body.get("outcome"):
                    extra_cols += ", outcome = %s"
                    extra_vals.append(body["outcome"])

            cur.execute(
                f"UPDATE proposals SET status = %s{extra_cols} WHERE id = %s",
                [status] + extra_vals + [proposal_id],
            )
            conn.commit()
    finally:
        conn.close()

    return JSONResponse({"ok": True, "proposal_id": proposal_id, "status": status})


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "3002"))
    uvicorn.run(app, host="0.0.0.0", port=port, reload=False)
