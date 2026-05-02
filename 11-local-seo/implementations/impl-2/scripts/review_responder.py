"""
review_responder.py — Bilingual review monitor and auto-responder

Checks for new reviews on GBP and Yandex Business.
For 4-5★: generates Claude response in correct language and auto-posts.
For 1-3★: sends Telegram alert for human intervention.

Usage:
  python review_responder.py           # check and respond to new reviews
  python review_responder.py --report  # show review stats
"""

import os
import sys
import json
import argparse
import requests
import psycopg2
import anthropic
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential

load_dotenv()

ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")
GBP_LOCATION_ID = os.environ["GBP_LOCATION_ID"]
GBP_REFRESH_TOKEN = os.environ["GBP_REFRESH_TOKEN"]
GBP_CLIENT_ID = os.environ["GBP_CLIENT_ID"]
GBP_CLIENT_SECRET = os.environ["GBP_CLIENT_SECRET"]
YANDEX_OAUTH_TOKEN = os.environ["YANDEX_OAUTH_TOKEN"]
YANDEX_COMPANY_ID = os.environ["YANDEX_COMPANY_ID"]
TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
AUTO_RESPOND_MIN_STARS = int(os.getenv("AUTO_RESPOND_MIN_STARS", "4"))
BUSINESS_NAME = os.getenv("BUSINESS_NAME", "Company")
BUSINESS_NAME_RU = os.getenv("BUSINESS_NAME_RU", "Компания")

DB_DSN = (
    f"host=localhost port={os.getenv('POSTGRES_PORT', '5432')} "
    f"dbname={os.getenv('POSTGRES_DB', 'local_seo')} "
    f"user={os.getenv('POSTGRES_USER', 'local_seo')} "
    f"password={os.environ['POSTGRES_PASSWORD']}"
)

GBP_REVIEWS_API_BASE = "https://mybusinessreviews.googleapis.com/v1"  # reviews API at v1
GBP_POSTS_API_BASE = "https://mybusiness.googleapis.com/v4"  # localPosts still at v4
YANDEX_API_BASE = "https://api.business.yandex.ru/v1"
client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


# ---- Auth helpers ----
def get_gbp_access_token() -> str:
    resp = requests.post(
        "https://oauth2.googleapis.com/token",
        data={"client_id": GBP_CLIENT_ID, "client_secret": GBP_CLIENT_SECRET,
              "refresh_token": GBP_REFRESH_TOKEN, "grant_type": "refresh_token"},
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


# ---- GBP: fetch new reviews ----
def get_gbp_new_reviews(access_token: str) -> list[dict]:
    """Fetch reviews from GBP that haven't been responded to."""
    resp = requests.get(
        f"{GBP_REVIEWS_API_BASE}/{GBP_LOCATION_ID}/reviews",
        headers={"Authorization": f"Bearer {access_token}"},
        params={"pageSize": 50},
        timeout=15,
    )
    if resp.status_code != 200:
        print(f"[REVIEW_RESPONDER] GBP reviews API: HTTP {resp.status_code}")
        return []

    reviews = resp.json().get("reviews", [])
    new_reviews = []
    for r in reviews:
        review_id = r.get("reviewId", "")
        # Check if already in our DB
        if not is_review_in_db(review_id, "google"):
            star_map = {"ONE": 1, "TWO": 2, "THREE": 3, "FOUR": 4, "FIVE": 5}
            new_reviews.append({
                "platform": "google",
                "review_id": review_id,
                "reviewer_name": r.get("reviewer", {}).get("displayName", "Anonymous"),
                "star_rating": star_map.get(r.get("starRating", "FIVE"), 5),
                "review_text": r.get("comment", ""),
                "review_date": r.get("createTime", ""),
                "has_reply": bool(r.get("reviewReply")),
                "raw": r,
            })
    return new_reviews


# ---- Yandex: fetch new reviews ----
def get_yandex_new_reviews() -> list[dict]:
    """Fetch reviews from Yandex Business API."""
    yandex_headers = {
        "Authorization": f"OAuth {YANDEX_OAUTH_TOKEN}",
        "Content-Type": "application/json",
    }
    resp = requests.get(
        f"{YANDEX_API_BASE}/companies/{YANDEX_COMPANY_ID}/reviews",
        headers=yandex_headers,
        params={"limit": 50, "order_by": "date", "sort": "desc"},
        timeout=15,
    )
    if resp.status_code != 200:
        print(f"[REVIEW_RESPONDER] Yandex reviews API: HTTP {resp.status_code}")
        return []

    reviews = resp.json().get("reviews", resp.json().get("items", []))
    new_reviews = []
    for r in reviews:
        review_id = str(r.get("id", ""))
        if not is_review_in_db(review_id, "yandex"):
            new_reviews.append({
                "platform": "yandex",
                "review_id": review_id,
                "reviewer_name": r.get("author", {}).get("name", "Анонимный"),
                "star_rating": r.get("rating", r.get("stars", 5)),
                "review_text": r.get("text", r.get("comment", "")),
                "review_date": r.get("created_at", r.get("date", "")),
                "has_reply": bool(r.get("official_answer") or r.get("reply")),
                "raw": r,
            })
    return new_reviews


def is_review_in_db(review_id: str, platform: str) -> bool:
    conn = psycopg2.connect(DB_DSN)
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id FROM reviews WHERE review_id=%s AND platform=%s",
                (review_id, platform),
            )
            return cur.fetchone() is not None
    finally:
        conn.close()


def save_review_to_db(review: dict):
    conn = psycopg2.connect(DB_DSN)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO reviews
                  (platform, review_id, reviewer_name, star_rating, review_text, review_date)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (review_id) DO NOTHING
                """,
                (review["platform"], review["review_id"], review["reviewer_name"],
                 review["star_rating"], review["review_text"], review.get("review_date")),
            )
            conn.commit()
    finally:
        conn.close()


def update_review_response(review_id: str, platform: str, response_text: str, auto: bool):
    conn = psycopg2.connect(DB_DSN)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE reviews SET
                  responded=TRUE, response_text=%s, responded_at=NOW(),
                  auto_responded=%s
                WHERE review_id=%s AND platform=%s
                """,
                (response_text, auto, review_id, platform),
            )
            conn.commit()
    finally:
        conn.close()


def mark_routed_to_human(review_id: str, platform: str):
    conn = psycopg2.connect(DB_DSN)
    try:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE reviews SET routed_to_human=TRUE WHERE review_id=%s AND platform=%s",
                (review_id, platform),
            )
            conn.commit()
    finally:
        conn.close()


# ---- Claude: generate review responses ----
def generate_review_response(review: dict) -> str:
    platform = review["platform"]
    lang = "ru" if platform == "yandex" else "en"
    template_file = f"/app/templates/review-response-{'ru' if lang == 'ru' else 'en'}.txt"

    with open(template_file) as f:
        system_prompt = f.read()

    business_name = BUSINESS_NAME_RU if lang == "ru" else BUSINESS_NAME
    stars = review["star_rating"]
    text = review.get("review_text", "")
    reviewer = review.get("reviewer_name", "")

    user_message = f"""Review from: {reviewer}
Rating: {stars} stars
Review text: {text}
Business: {business_name}

Write a professional {"Russian-language " if lang == "ru" else "English-language "}response (2-4 sentences).
Do not be sycophantic. Be genuine and specific. Sign off with the business name."""

    message = client.messages.create(
        model=CLAUDE_MODEL,
        messages=[{"role": "user", "content": user_message}],
        system=system_prompt,
    )
    return message.content[0].text.strip()


# ---- Post response to GBP ----
def post_gbp_response(review_id: str, response_text: str, access_token: str) -> bool:
    resp = requests.put(
        f"{GBP_REVIEWS_API_BASE}/{GBP_LOCATION_ID}/reviews/{review_id}/reply",
        headers={"Authorization": f"Bearer {access_token}", "Content-Type": "application/json"},
        json={"comment": response_text},
        timeout=15,
    )
    return resp.status_code in (200, 201)


# ---- Post response to Yandex ----
def post_yandex_response(review_id: str, response_text: str) -> bool:
    resp = requests.post(
        f"{YANDEX_API_BASE}/companies/{YANDEX_COMPANY_ID}/reviews/{review_id}/official_answer",
        headers={"Authorization": f"OAuth {YANDEX_OAUTH_TOKEN}", "Content-Type": "application/json"},
        json={"text": response_text},
        timeout=15,
    )
    return resp.status_code in (200, 201)


# ---- Telegram: alert for low-star reviews ----
def send_telegram_alert(review: dict):
    stars_emoji = "⭐" * review["star_rating"]
    text = (
        f"🚨 *{'Google' if review['platform'] == 'google' else 'Яндекс'} Review Alert*\n\n"
        f"Rating: {stars_emoji} ({review['star_rating']} stars)\n"
        f"Reviewer: {review.get('reviewer_name', 'Unknown')}\n\n"
        f"Review: {review.get('review_text', 'No text')[:300]}\n\n"
        f"*Action required — respond personally.*"
    )
    try:
        requests.post(
            f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
            json={"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode": "Markdown"},
            timeout=10,
        )
    except Exception as e:
        print(f"[REVIEW_RESPONDER] Telegram alert failed: {e}")


def process_review(review: dict, gbp_token: str | None = None) -> str:
    """Process a single review. Returns 'responded', 'routed', or 'error'."""
    save_review_to_db(review)

    stars = review["star_rating"]
    platform = review["platform"]
    review_id = review["review_id"]

    if stars < AUTO_RESPOND_MIN_STARS:
        # Low rating → human alert
        send_telegram_alert(review)
        mark_routed_to_human(review_id, platform)
        print(f"[REVIEW_RESPONDER] {platform} {stars}★ routed to human: {review_id}")
        return "routed"

    # High rating → auto-respond
    try:
        response_text = generate_review_response(review)
    except Exception as e:
        print(f"[REVIEW_RESPONDER] Claude error for {review_id}: {e}")
        return "error"

    # Post response
    ok = False
    if platform == "google" and gbp_token:
        ok = post_gbp_response(review_id, response_text, gbp_token)
    elif platform == "yandex":
        ok = post_yandex_response(review_id, response_text)

    if ok:
        update_review_response(review_id, platform, response_text, auto=True)
        print(f"[REVIEW_RESPONDER] {platform} {stars}★ responded: {review_id}")
        return "responded"
    else:
        print(f"[REVIEW_RESPONDER] {platform} {stars}★ response failed: {review_id}")
        return "error"


def show_report():
    conn = psycopg2.connect(DB_DSN)
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT platform, COUNT(*) as total,
                  AVG(star_rating)::numeric(3,1) as avg_rating,
                  SUM(CASE WHEN responded THEN 1 ELSE 0 END) as responded,
                  SUM(CASE WHEN routed_to_human THEN 1 ELSE 0 END) as human_routed
                FROM reviews
                GROUP BY platform
            """)
            rows = cur.fetchall()
    finally:
        conn.close()

    print("\n=== Review Report ===")
    for row in rows:
        print(f"{row[0]:10} | Total: {row[1]} | Avg: {row[2]}★ | Auto-responded: {row[3]} | Human: {row[4]}")


def main():
    parser = argparse.ArgumentParser(description="Review Monitor + Auto-Responder")
    parser.add_argument("--report", action="store_true", help="Show review statistics")
    args = parser.parse_args()

    if args.report:
        show_report()
        return

    print(f"[REVIEW_RESPONDER] Checking for new reviews at {datetime.now(timezone.utc).isoformat()}")

    # GBP reviews
    gbp_token = None
    try:
        gbp_token = get_gbp_access_token()
        gbp_reviews = get_gbp_new_reviews(gbp_token)
        print(f"[REVIEW_RESPONDER] Found {len(gbp_reviews)} new GBP reviews")
    except Exception as e:
        print(f"[REVIEW_RESPONDER] GBP fetch error: {e}")
        gbp_reviews = []

    # Yandex reviews
    try:
        yandex_reviews = get_yandex_new_reviews()
        print(f"[REVIEW_RESPONDER] Found {len(yandex_reviews)} new Yandex reviews")
    except Exception as e:
        print(f"[REVIEW_RESPONDER] Yandex fetch error: {e}")
        yandex_reviews = []

    all_reviews = gbp_reviews + yandex_reviews
    stats = {"responded": 0, "routed": 0, "error": 0}

    for review in all_reviews:
        result = process_review(review, gbp_token)
        stats[result] = stats.get(result, 0) + 1

    print(f"[REVIEW_RESPONDER] Done. Responded: {stats['responded']}, Routed to human: {stats['routed']}, Errors: {stats['error']}")

    # Output for n8n
    print(json.dumps({
        "new_reviews": len(all_reviews),
        **stats,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }))


if __name__ == "__main__":
    main()
