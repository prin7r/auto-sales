#!/usr/bin/env python3
"""
Daily Digest Generator
Scores top jobs, researches clients, generates proposals, sends Telegram digest
Runs every morning at 8 AM via n8n or cron
"""

import os
import json
import logging
from datetime import datetime

from dotenv import load_dotenv
from .scorer import get_top_opportunities, update_intelligence_scores, mark_jobs_seen, get_blue_ocean_count
from .researcher import research_client
from ..proposals.generator import generate_proposal, save_proposal

load_dotenv()
logger = logging.getLogger(__name__)

MAX_DAILY = int(os.getenv("MAX_DAILY_RESEARCH", "10"))
TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_DIGEST_CHAT_ID"]


def send_telegram_message(text: str) -> None:
    """Send message to Telegram."""
    import urllib.request

    payload = json.dumps({
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text[:4096],
        "parse_mode": "HTML",
    }).encode()

    req = urllib.request.Request(
        f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())


def format_job_for_telegram(job: dict, proposal: dict | None, rank: int) -> str:
    """Format a single job+proposal for Telegram message."""
    platform_emoji = {
        "upwork": "🟢",
        "pph": "🔵",
        "freelancer": "🟡",
        "fl_ru": "🇷🇺",
        "kwork": "🇷🇺",
    }.get(job.get("platform", ""), "⚪")

    blue_ocean = "🎯 Blue Ocean! " if job.get("is_blue_ocean") else ""

    budget_str = ""
    if job.get("budget_hourly"):
        budget_str = f"${job['budget_hourly']}/hr"
    elif job.get("budget_fixed_min"):
        budget_str = f"${int(job.get('budget_fixed_min', 0)):,} fixed"

    bids = job.get("bid_count", "?")
    score = job.get("intelligence_score", 0)
    platform = job.get("platform", "").upper()
    title = job.get("title", "Untitled")[:60]
    url = job.get("job_url", "")
    hours_ago = job.get("hours_since_posted", 0)

    text = (
        f"{rank}. {platform_emoji} <b>{title}</b>\n"
        f"   {blue_ocean}Score: {score:.2f} | Budget: {budget_str or 'N/A'} | "
        f"Bids: {bids} | Posted: {hours_ago:.0f}h ago [{platform}]\n"
    )

    if proposal:
        words = proposal.get("word_count", 0)
        rate = proposal.get("recommended_rate", "TBD")
        q1 = proposal.get("clarifying_questions", [""])[0][:80] if proposal.get("clarifying_questions") else ""
        text += (
            f"   📝 Draft ready ({words}w, rate: {rate})\n"
            f"   Q: <i>{q1}...</i>\n"
        )
        text += f"   💬 Cover letter preview:\n<i>{proposal['cover_letter'][:200]}...</i>\n"

    if url:
        text += f"   🔗 <a href='{url}'>Open job</a>\n"

    return text


def run_daily_digest() -> None:
    """Main daily digest pipeline."""
    logger.info("=== Daily Digest Starting ===")
    today = datetime.now().strftime("%d %b %Y")

    # 1. Update intelligence scores
    updated_count = update_intelligence_scores()
    logger.info(f"Updated scores for {updated_count} jobs")

    # 2. Get top opportunities
    top_jobs = get_top_opportunities(limit=MAX_DAILY)
    logger.info(f"Found {len(top_jobs)} top opportunities")

    if not top_jobs:
        send_telegram_message(
            f"📊 <b>Daily Digest {today}</b>\n\n"
            "No new opportunities above threshold. Pipeline is empty or all jobs scored below minimum.\n"
            f"Updated scores for {updated_count} total jobs."
        )
        return

    blue_ocean_count = get_blue_ocean_count()

    # 3. Research and generate proposals for each top job
    digest_items = []
    proposal_ids = []

    for job in top_jobs[:MAX_DAILY]:
        try:
            # Research client
            client_research = research_client(job)

            # Generate proposal
            lang = "ru" if job.get("platform") in ("fl_ru", "kwork", "freelance_ru") else "en"
            proposal = generate_proposal(job, client_research, language=lang)

            # Save to DB
            if job.get("id"):
                proposal_id = save_proposal(str(job["id"]), proposal, client_research)
                proposal_ids.append(proposal_id)

            digest_items.append((job, proposal))
            logger.info(f"Generated proposal for: {job.get('title', '')[:40]}")

        except Exception as e:
            logger.error(f"Failed for job {job.get('title', '')[:40]}: {e}")
            digest_items.append((job, None))

    # 4. Mark jobs as seen
    seen_ids = [str(j.get("id")) for j, _ in digest_items if j.get("id")]
    mark_jobs_seen(seen_ids)

    # 5. Build Telegram digest
    header = (
        f"📊 <b>Daily Intelligence Digest — {today}</b>\n"
        f"🎯 Blue Ocean jobs today: {blue_ocean_count}\n"
        f"📝 Proposals drafted: {len([p for _, p in digest_items if p])}/{len(digest_items)}\n"
        f"⏱ Action required: review + submit within 2–3 hours of freshest jobs\n\n"
        f"<b>TOP {len(digest_items)} OPPORTUNITIES:</b>\n\n"
    )

    messages = []
    current_message = header

    for i, (job, proposal) in enumerate(digest_items, 1):
        job_text = format_job_for_telegram(job, proposal, i)

        if len(current_message) + len(job_text) > 3800:
            messages.append(current_message)
            current_message = job_text
        else:
            current_message += job_text + "\n"

    if current_message:
        messages.append(current_message)

    # Send all messages
    for msg in messages:
        if msg.strip():
            send_telegram_message(msg)

    logger.info(f"Digest sent: {len(digest_items)} opportunities, {len(messages)} Telegram messages")


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [DAILY_DIGEST] %(levelname)s %(message)s",
    )
    run_daily_digest()
