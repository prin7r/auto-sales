"""
FastAPI Application — Ads Analytics API
n8n calls this service for Google Ads and Meta API operations.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Any

from .routes import metrics, budget, audiences, conversions

app = FastAPI(
    title="Meta + Google Dual System API",
    description="Internal API for n8n to interact with Google Ads and Meta APIs",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5678", "http://n8n:5678"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(metrics.router, prefix="/metrics", tags=["metrics"])
app.include_router(budget.router, prefix="/budget", tags=["budget"])
app.include_router(audiences.router, prefix="/audiences", tags=["audiences"])
app.include_router(conversions.router, prefix="/conversions", tags=["conversions"])


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "ads-analytics-api"}


@app.get("/")
async def root() -> dict[str, Any]:
    return {
        "service": "Meta + Google Dual System API",
        "version": "1.0.0",
        "endpoints": {
            "GET /metrics/summary": "Combined platform metrics summary",
            "GET /metrics/google": "Google Ads metrics",
            "GET /metrics/meta": "Meta Ads metrics",
            "POST /budget/rebalance": "ROAS-based budget rebalancing",
            "POST /audiences/sync": "HubSpot → Customer Match/Custom Audience sync",
            "POST /conversions/google": "Upload conversions to Google",
            "POST /conversions/meta": "Send events via Meta CAPI",
        },
    }
