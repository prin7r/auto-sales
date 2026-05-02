"""
Trust Signal Injector
Validates Yandex quality checklist and holds pipeline at Telegram approval gate
until human injects trust signals (named clients, rekvizity, real data points).
"""

import os
import json
import logging
import time
from typing import Optional
import httpx
import psycopg2

logging.basicConfig(level=logging.INFO, format="%(asctime)s [TRUST_SIGNAL] %(message)s")
logger = logging.getLogger(__name__)

TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_APPROVAL_CHAT_ID = os.environ["TELEGRAM_APPROVAL_CHAT_ID"]
TRUST_SIGNAL_TIMEOUT = int(os.getenv("TRUST_SIGNAL_TIMEOUT_SECONDS", "3600"))
SKIP_TRUST_SIGNAL_GATE = os.getenv("SKIP_TRUST_SIGNAL_GATE", "false").lower() == "true"
MIN_ARTICLE_WORDS = int(os.getenv("MIN_ARTICLE_WORDS", "1500"))

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
POSTGRES_DB = os.getenv("POSTGRES_DB", "russian_stack")
POSTGRES_USER = os.getenv("POSTGRES_USER", "russia")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "changeme")


def get_db_conn():
    return psycopg2.connect(
        host=POSTGRES_HOST, port=POSTGRES_PORT, dbname=POSTGRES_DB,
        user=POSTGRES_USER, password=POSTGRES_PASSWORD,
    )


def _send_telegram(text: str, parse_mode: str = "Markdown") -> dict:
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_APPROVAL_CHAT_ID,
        "text": text,
        "parse_mode": parse_mode,
        "disable_web_page_preview": True,
    }
    with httpx.Client(timeout=15) as client:
        resp = client.post(url, json=payload)
    return resp.json()


def _get_telegram_updates(offset: int = 0) -> list:
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates"
    with httpx.Client(timeout=15) as client:
        resp = client.get(url, params={"offset": offset, "timeout": 5})
    data = resp.json()
    return data.get("result", [])


def run_quality_checklist(article: dict) -> dict:
    """
    Automated Yandex quality checklist.
    Returns dict with check results and pass/fail status.
    """
    body = article.get("body_ru", "")
    word_count = len(body.split())

    checks = {}

    # 1. Minimum word count
    checks["min_words"] = word_count >= MIN_ARTICLE_WORDS
    checks["word_count"] = word_count

    # 2. Problem-solution-outcome structure
    structure_markers = ["проблем", "решени", "результат", "вывод", "итог"]
    found_markers = sum(1 for m in structure_markers if m in body.lower())
    checks["structure"] = found_markers >= 3
    checks["structure_markers_found"] = found_markers

    # 3. At least 3 specific data points (numbers + %)
    import re
    data_patterns = re.findall(r'\b\d+[\.,]?\d*\s*%|\b\d{4,}\s*(?:руб|тыс|млн|млрд|\$|€)', body)
    checks["data_points"] = len(data_patterns) >= 3
    checks["data_points_count"] = len(data_patterns)

    # 4. Actionable conclusion (imperative verbs or "шаги" / "рекомендации")
    action_markers = ["шаг", "рекоменд", "следующий", "начните", "внедрите",
                      "используйте", "проверьте", "измерьте", "настройте"]
    action_found = sum(1 for m in action_markers if m in body.lower())
    checks["actionable"] = action_found >= 2
    checks["action_markers_found"] = action_found

    # 5. No generic AI phrasing detection (Russian)
    generic_phrases = [
        "в заключение хочется отметить",
        "данная статья рассматривает",
        "в современном мире",
        "как мы все знаем",
        "это очень важно",
        "нельзя не отметить",
        "следует подчеркнуть",
        "таким образом можно сказать",
    ]
    generic_found = [p for p in generic_phrases if p in body.lower()]
    checks["no_generic_ai"] = len(generic_found) == 0
    checks["generic_phrases_found"] = generic_found

    # Overall pass
    required_checks = ["min_words", "structure", "data_points", "actionable"]
    checks["passed"] = all(checks.get(c, False) for c in required_checks)
    checks["score"] = sum(1 for c in required_checks if checks.get(c, False))
    checks["max_score"] = len(required_checks)

    logger.info(f"Quality checklist: {checks['score']}/{checks['max_score']} — "
                f"{'PASS' if checks['passed'] else 'FAIL'}")

    return checks


def format_checklist_message(article: dict, checks: dict, article_id: Optional[int] = None) -> str:
    """Format Telegram notification for human reviewer."""
    status = "PASSED" if checks["passed"] else "NEEDS REVIEW"
    icon = "✅" if checks["passed"] else "⚠️"

    lines = [
        f"{icon} *Trust Signal Review* — {status}",
        f"",
        f"*Article:* {article.get('title_ru', 'untitled')[:80]}",
    ]
    if article_id:
        lines.append(f"*DB ID:* {article_id}")

    lines += [
        f"",
        f"*Automated Quality Checks:*",
        f"{'✅' if checks['min_words'] else '❌'} Min words: {checks['word_count']}/{MIN_ARTICLE_WORDS}",
        f"{'✅' if checks['structure'] else '❌'} Structure markers: {checks['structure_markers_found']}/3",
        f"{'✅' if checks['data_points'] else '❌'} Data points: {checks['data_points_count']}/3",
        f"{'✅' if checks['actionable'] else '❌'} Actionable conclusion: {checks['action_markers_found']}/2",
        f"{'✅' if checks['no_generic_ai'] else '❌'} No generic AI phrases",
        f"",
        f"*Manual Trust Signal Injection Required:*",
        f"☐ Named Russian client reference (anonymized OK)",
        f"☐ Specific case study data point (%, RUB, timeframe)",
        f"☐ Industry-specific rekvizity context (ОКВЭД, sector)",
        f"☐ Validate all statistics have source + year",
        f"",
        f"*Reply with:*",
        f"`APPROVE {article_id or 'ID'}` — publish to all channels",
        f"`REVISE {article_id or 'ID'}` — send back for revision",
        f"`SKIP {article_id or 'ID'}` — skip this article",
    ]

    if checks.get("generic_phrases_found"):
        lines.append(f"\n⚠️ *Generic phrases detected:* {', '.join(checks['generic_phrases_found'][:2])}")

    return "\n".join(lines)


def wait_for_approval(article_id: int, message_id: Optional[int] = None) -> str:
    """
    Poll Telegram for human approval response.
    Returns 'approved', 'revise', or 'skip'.
    """
    if SKIP_TRUST_SIGNAL_GATE:
        logger.warning("SKIP_TRUST_SIGNAL_GATE=true — auto-approving without human review")
        return "approved"

    logger.info(f"Waiting for trust signal approval for article {article_id} "
                f"(timeout: {TRUST_SIGNAL_TIMEOUT}s)")

    start_time = time.time()
    last_update_id = 0

    while time.time() - start_time < TRUST_SIGNAL_TIMEOUT:
        updates = _get_telegram_updates(offset=last_update_id + 1)

        for update in updates:
            last_update_id = update.get("update_id", last_update_id)
            msg = update.get("message", {})
            text = (msg.get("text") or "").strip().upper()

            if f"APPROVE {article_id}" in text:
                logger.info(f"Article {article_id} APPROVED via Telegram")
                _mark_approval_db(article_id, "approved")
                return "approved"
            elif f"REVISE {article_id}" in text:
                logger.info(f"Article {article_id} sent for REVISION via Telegram")
                _mark_approval_db(article_id, "revise")
                return "revise"
            elif f"SKIP {article_id}" in text:
                logger.info(f"Article {article_id} SKIPPED via Telegram")
                _mark_approval_db(article_id, "skip")
                return "skip"

        time.sleep(15)

    logger.warning(f"Trust signal timeout reached for article {article_id}")
    _send_telegram(f"⏰ Trust signal gate TIMEOUT for article {article_id}. Pipeline paused.")
    return "timeout"


def _mark_approval_db(article_id: int, decision: str) -> None:
    try:
        with get_db_conn() as conn:
            with conn.cursor() as cur:
                if decision == "approved":
                    cur.execute(
                        """UPDATE articles
                           SET trust_signal_injected = TRUE, trust_signal_approved = TRUE,
                               status = 'trust_approved'
                           WHERE id = %s""",
                        (article_id,),
                    )
                elif decision == "revise":
                    cur.execute(
                        "UPDATE articles SET status = 'draft' WHERE id = %s",
                        (article_id,),
                    )
                else:
                    cur.execute(
                        "UPDATE articles SET status = 'archived' WHERE id = %s",
                        (article_id,),
                    )
    except Exception as e:
        logger.warning(f"DB approval update failed (non-fatal): {e}")


def run_trust_gate(article: dict, article_id: Optional[int] = None) -> str:
    """
    Full trust signal gate:
    1. Run automated checklist
    2. Send Telegram notification with results
    3. Wait for human approval
    Returns decision: 'approved' | 'revise' | 'skip' | 'timeout'
    """
    checks = run_quality_checklist(article)

    notification = format_checklist_message(article, checks, article_id)
    tg_result = _send_telegram(notification)
    message_id = tg_result.get("result", {}).get("message_id")

    logger.info(f"Trust gate notification sent (message_id={message_id})")

    if article_id:
        return wait_for_approval(article_id, message_id)

    # No article_id = just return checklist result
    return "approved" if checks["passed"] else "revise"


if __name__ == "__main__":
    import argparse, sys

    parser = argparse.ArgumentParser(description="Trust Signal Injector — quality gate")
    parser.add_argument("--article-file", required=True)
    parser.add_argument("--article-id", type=int)
    parser.add_argument("--check-only", action="store_true", help="Only run checklist, no Telegram gate")
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    with open(args.article_file, encoding="utf-8") as f:
        article = json.load(f)

    if args.check_only:
        checks = run_quality_checklist(article)
        output = json.dumps(checks, ensure_ascii=False, indent=2)
        if args.output == "-":
            print(output)
        else:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(output)
        sys.exit(0 if checks["passed"] else 1)

    decision = run_trust_gate(article, args.article_id)
    print(f"Trust gate decision: {decision}")
    sys.exit(0 if decision == "approved" else 1)
