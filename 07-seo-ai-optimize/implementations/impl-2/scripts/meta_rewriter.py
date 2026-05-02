"""
meta_rewriter.py — Claude-powered meta title + description optimizer

Pulls URLs at positions 5-15 from Google Search Console and Yandex Webmaster,
rewrites meta title + description for CTR optimization, optionally adds an
answer-first intro paragraph for GEO citation eligibility.

Usage:
  python meta_rewriter.py                     # process all qualifying URLs
  python meta_rewriter.py --url=URL           # process a single URL
  python meta_rewriter.py --url=URL --dry-run # preview without applying
"""

import os
import sys
import json
import argparse
import base64
import requests
import psycopg2
import anthropic
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
from google.oauth2 import service_account
from googleapiclient.discovery import build
from tenacity import retry, stop_after_attempt, wait_exponential

load_dotenv()

ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")
WP_SITE_URL = os.environ["WP_SITE_URL"].rstrip("/")
WP_USERNAME = os.environ["WP_USERNAME"]
WP_APP_PASSWORD = os.environ["WP_APP_PASSWORD"]
GSC_PROPERTY_URL = os.environ["GSC_PROPERTY_URL"]
GSC_SA_FILE = os.getenv("GSC_SERVICE_ACCOUNT_JSON", "config/gsc-service-account.json")
YANDEX_OAUTH_TOKEN = os.environ["YANDEX_OAUTH_TOKEN"]
YANDEX_USER_ID = os.environ["YANDEX_USER_ID"]
YANDEX_HOST_ID = os.environ["YANDEX_HOST_ID"]

CTR_POS_MIN = int(os.getenv("CTR_LOOP_POSITION_MIN", "5"))
CTR_POS_MAX = int(os.getenv("CTR_LOOP_POSITION_MAX", "15"))
CTR_MIN_IMPRESSIONS = int(os.getenv("CTR_LOOP_MIN_IMPRESSIONS", "100"))
MIN_WORDS_FOR_GEO = int(os.getenv("MIN_WORD_COUNT_FOR_GEO_INJECTION", "500"))

DB_DSN = (
    f"host=localhost port={os.getenv('POSTGRES_PORT', '5432')} "
    f"dbname={os.getenv('POSTGRES_DB', 'seo_sentinel')} "
    f"user={os.getenv('POSTGRES_USER', 'seo_sentinel')} "
    f"password={os.environ['POSTGRES_PASSWORD']}"
)

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


# ---- GSC: fetch positions 5-15 ----
def get_gsc_opportunities() -> list[dict]:
    """Pull URLs at positions 5–15 with >100 impressions from Search Console."""
    creds = service_account.Credentials.from_service_account_file(
        GSC_SA_FILE,
        scopes=["https://www.googleapis.com/auth/webmasters.readonly"],
    )
    service = build("webmasters", "v3", credentials=creds)

    end_date = datetime.now(timezone.utc).date()
    start_date = end_date - timedelta(days=28)

    response = service.searchanalytics().query(
        siteUrl=GSC_PROPERTY_URL,
        body={
            "startDate": start_date.isoformat(),
            "endDate": end_date.isoformat(),
            "dimensions": ["page"],
            "rowLimit": 500,
        },
    ).execute()

    rows = response.get("rows", [])
    opportunities = []
    for row in rows:
        pos = row.get("position", 0)
        impressions = row.get("impressions", 0)
        if CTR_POS_MIN <= pos <= CTR_POS_MAX and impressions >= CTR_MIN_IMPRESSIONS:
            opportunities.append({
                "url": row["keys"][0],
                "position": pos,
                "clicks": row.get("clicks", 0),
                "impressions": impressions,
                "ctr": row.get("ctr", 0),
                "source": "gsc",
            })

    print(f"[META_REWRITER] Found {len(opportunities)} GSC opportunities (pos {CTR_POS_MIN}–{CTR_POS_MAX})")
    return opportunities


# ---- Yandex Webmaster: fetch positions 5-15 ----
def get_yandex_opportunities() -> list[dict]:
    """Pull URLs at positions 5–15 from Yandex Webmaster API."""
    end_date = datetime.now(timezone.utc).date()
    start_date = end_date - timedelta(days=28)

    url = (
        f"https://api.webmaster.yandex.net/v4/user/{YANDEX_USER_ID}"
        f"/hosts/{YANDEX_HOST_ID}/search-queries/all/history"
    )
    headers = {"Authorization": f"OAuth {YANDEX_OAUTH_TOKEN}"}
    params = {
        "date_from": start_date.isoformat(),
        "date_to": end_date.isoformat(),
        "limit": 500,
        "query_indicator": "TOTAL_SHOWS,TOTAL_CLICKS,AVG_SHOW_POSITION",
    }

    try:
        resp = requests.get(url, headers=headers, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        print(f"[META_REWRITER] Yandex Webmaster API error: {e}")
        return []

    opportunities = []
    for item in data.get("indicators", []):
        pos = item.get("AVG_SHOW_POSITION", {}).get("value", 0)
        impressions = item.get("TOTAL_SHOWS", {}).get("value", 0)
        if CTR_POS_MIN <= pos <= CTR_POS_MAX and impressions >= CTR_MIN_IMPRESSIONS:
            opportunities.append({
                "url": item.get("url", ""),
                "position": pos,
                "clicks": item.get("TOTAL_CLICKS", {}).get("value", 0),
                "impressions": impressions,
                "ctr": 0,
                "source": "yandex",
            })

    print(f"[META_REWRITER] Found {len(opportunities)} Yandex opportunities")
    return opportunities


# ---- WordPress: get current meta for URL ----
def get_wp_post_by_url(page_url: str) -> dict | None:
    """Fetch WordPress post by its URL slug."""
    slug = page_url.rstrip("/").split("/")[-1]
    auth = (WP_USERNAME, WP_APP_PASSWORD)

    resp = requests.get(
        f"{WP_SITE_URL}/wp-json/wp/v2/posts",
        params={"slug": slug, "_fields": "id,title,content,yoast_head_json,excerpt"},
        auth=auth,
        timeout=15,
    )
    if resp.status_code != 200 or not resp.json():
        # Try pages endpoint
        resp = requests.get(
            f"{WP_SITE_URL}/wp-json/wp/v2/pages",
            params={"slug": slug, "_fields": "id,title,content,yoast_head_json,excerpt"},
            auth=auth,
            timeout=15,
        )
    if resp.status_code == 200 and resp.json():
        return resp.json()[0]
    return None


# ---- Claude: rewrite meta ----
def rewrite_meta_with_claude(
    url: str,
    current_title: str,
    current_description: str,
    content_excerpt: str,
    position: float,
) -> dict:
    """
    Use Claude to generate an optimized meta title and description
    targeting CTR improvement for a URL at the given position.
    """
    with open("prompts/meta_optimizer.txt") as f:
        system_prompt = f.read()

    user_message = f"""URL: {url}
Current title: {current_title}
Current description: {current_description}
Current average position: {position:.1f}
Content excerpt: {content_excerpt[:500]}

Generate an optimized meta title (50–60 chars) and meta description (120–155 chars).
Return JSON: {{"title": "...", "description": "..."}}"""

    message = client.messages.create(
        model=CLAUDE_MODEL,
        messages=[{"role": "user", "content": user_message}],
        system=system_prompt,
    )

    text = message.content[0].text
    try:
        # Extract JSON block if wrapped in markdown
        if "```" in text:
            text = text.split("```")[1].lstrip("json").strip()
        return json.loads(text)
    except json.JSONDecodeError:
        print(f"[META_REWRITER] Failed to parse Claude JSON for {url}: {text[:100]}")
        return {}


# ---- Claude: generate answer-first intro ----
def generate_answer_first_intro(url: str, title: str, content_excerpt: str) -> str:
    """Generate a 40-60 word answer-first intro paragraph for GEO citation eligibility."""
    with open("prompts/answer_first_intro.txt") as f:
        system_prompt = f.read()

    user_message = f"""Page title: {title}
URL: {url}
Content excerpt: {content_excerpt[:800]}

Write a 40-60 word answer-first intro paragraph. Must directly answer the implied search question.
Start with the answer, not "In this article..." or "This post covers..."."""

    message = client.messages.create(
        model=CLAUDE_MODEL,
        messages=[{"role": "user", "content": user_message}],
        system=system_prompt,
    )
    return message.content[0].text.strip()


# ---- WordPress: update meta via Yoast SEO ----
def update_wp_meta(post_id: int, new_title: str, new_description: str) -> bool:
    """Update Yoast SEO meta title and description for a post."""
    auth = (WP_USERNAME, WP_APP_PASSWORD)
    resp = requests.post(
        f"{WP_SITE_URL}/wp-json/wp/v2/posts/{post_id}",
        auth=auth,
        json={
            "meta": {
                "_yoast_wpseo_title": new_title,
                "_yoast_wpseo_metadesc": new_description,
            }
        },
        timeout=15,
    )
    return resp.status_code in (200, 201)


# ---- WordPress: prepend answer-first intro ----
def prepend_answer_intro(post_id: int, intro_paragraph: str, current_content: str) -> bool:
    """Prepend answer-first intro paragraph to post content."""
    auth = (WP_USERNAME, WP_APP_PASSWORD)
    new_content = f"<p class=\"answer-first geo-snippet\">{intro_paragraph}</p>\n\n{current_content}"
    resp = requests.post(
        f"{WP_SITE_URL}/wp-json/wp/v2/posts/{post_id}",
        auth=auth,
        json={"content": new_content},
        timeout=15,
    )
    return resp.status_code in (200, 201)


# ---- DB: record rewrite ----
def record_rewrite(url: str, post_id: int, old_title: str, new_title: str,
                   old_desc: str, new_desc: str, position: float, ctr: float,
                   answer_first: bool):
    conn = psycopg2.connect(DB_DSN)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO meta_rewrites
                  (url, wp_post_id, old_title, new_title, old_description, new_description,
                   gsc_position_before, gsc_ctr_before, answer_first_added)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (url, post_id, old_title, new_title, old_desc, new_desc,
                 position, ctr, answer_first),
            )
            conn.commit()
    finally:
        conn.close()


# ---- IndexNow: trigger re-crawl ----
def submit_to_indexnow(url: str):
    key = os.getenv("INDEXNOW_KEY", "")
    key_location = os.getenv("INDEXNOW_KEY_LOCATION", "")
    if not key:
        return

    # Submit to both Bing (which relays to Yandex) and Google
    for endpoint in [
        "https://api.indexnow.org/indexnow",
        "https://www.bing.com/indexnow",
    ]:
        try:
            requests.post(
                endpoint,
                json={"host": WP_SITE_URL.replace("https://", "").replace("http://", ""),
                      "key": key, "keyLocation": key_location, "urlList": [url]},
                timeout=10,
            )
        except Exception:
            pass


def process_url(url: str, position: float, ctr: float, dry_run: bool = False) -> bool:
    """Process a single URL: fetch, rewrite meta, optionally add GEO intro."""
    print(f"[META_REWRITER] Processing: {url} (pos={position:.1f}, ctr={ctr:.2%})")

    post = get_wp_post_by_url(url)
    if not post:
        print(f"[META_REWRITER] Could not find WP post for {url}")
        return False

    post_id = post["id"]
    yoast = post.get("yoast_head_json", {})
    current_title = yoast.get("og_title", post.get("title", {}).get("rendered", ""))
    current_desc = yoast.get("og_description", "")
    raw_content = post.get("content", {}).get("rendered", "")
    # Strip HTML tags for excerpt
    import re
    content_text = re.sub(r"<[^>]+>", " ", raw_content).strip()
    word_count = len(content_text.split())

    # Rewrite meta
    new_meta = rewrite_meta_with_claude(url, current_title, current_desc, content_text, position)
    if not new_meta:
        print(f"[META_REWRITER] Skipping {url} — Claude returned empty response")
        return False

    new_title = new_meta.get("title", current_title)
    new_desc = new_meta.get("description", current_desc)

    print(f"  Title: {current_title!r} → {new_title!r}")
    print(f"  Desc:  {current_desc[:60]!r} → {new_desc[:60]!r}")

    # Determine if GEO intro should be added
    answer_intro = ""
    add_geo = word_count >= MIN_WORDS_FOR_GEO and not raw_content.startswith('<p class="answer-first')
    if add_geo:
        answer_intro = generate_answer_first_intro(url, current_title, content_text)
        print(f"  GEO intro: {answer_intro[:80]}...")

    if dry_run:
        print("  [DRY RUN] No changes applied")
        return True

    # Apply changes
    meta_ok = update_wp_meta(post_id, new_title, new_desc)
    geo_ok = True
    if add_geo and answer_intro:
        geo_ok = prepend_answer_intro(post_id, answer_intro, raw_content)

    if meta_ok:
        record_rewrite(url, post_id, current_title, new_title, current_desc, new_desc,
                       position, ctr, add_geo and geo_ok)
        submit_to_indexnow(url)
        print(f"  Applied + IndexNow triggered")
        return True
    else:
        print(f"  WordPress update FAILED for {url}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Meta Rewriter — CTR Optimization Loop")
    parser.add_argument("--url", help="Process a specific URL only")
    parser.add_argument("--dry-run", action="store_true", help="Preview without applying")
    args = parser.parse_args()

    if args.url:
        process_url(args.url, position=10.0, ctr=0.0, dry_run=args.dry_run)
        return

    # Fetch opportunities from both GSC and Yandex
    opportunities = get_gsc_opportunities() + get_yandex_opportunities()

    # Deduplicate by URL
    seen = set()
    unique_opps = []
    for opp in opportunities:
        if opp["url"] not in seen:
            seen.add(opp["url"])
            unique_opps.append(opp)

    print(f"[META_REWRITER] Processing {len(unique_opps)} unique URLs")

    success = 0
    for opp in unique_opps:
        try:
            ok = process_url(opp["url"], opp["position"], opp["ctr"], args.dry_run)
            if ok:
                success += 1
        except Exception as e:
            print(f"[META_REWRITER] Error processing {opp['url']}: {e}")

    print(f"[META_REWRITER] Done. Processed {success}/{len(unique_opps)} URLs successfully")


if __name__ == "__main__":
    main()
