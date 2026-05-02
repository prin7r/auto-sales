"""
content_generator.py — Claude pSEO page content generator

Generates 700–1,500 word pages for each pending keyword.
Each page has: answer-first intro, 2-3 H2 sections, stats, internal links,
Article + FAQPage JSON-LD, and Rank Math-compatible meta.

Usage:
  python content_generator.py                 # process next batch from queue
  python content_generator.py --keyword=KEYWORD  # generate for specific keyword
  python content_generator.py --keyword=KEYWORD --dry-run
"""

import os
import sys
import json
import argparse
import re
import requests
import psycopg2
import anthropic
from datetime import datetime, timezone
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential

load_dotenv()

ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")
WP_SITE_URL = os.environ["WP_SITE_URL"].rstrip("/")
WP_USERNAME = os.environ["WP_USERNAME"]
WP_APP_PASSWORD = os.environ["WP_APP_PASSWORD"]
WP_PSEO_POST_TYPE = os.getenv("WP_PSEO_POST_TYPE", "post")
COMPANY_NAME = os.getenv("COMPANY_NAME", "Marketing Analytics Company")
COMPANY_DESC = os.getenv("COMPANY_DESCRIPTION", "B2B marketing analytics platform")
MIN_WORD_COUNT = int(os.getenv("MIN_WORD_COUNT", "700"))
DAILY_BATCH = int(os.getenv("DAILY_PUBLISH_BATCH_SIZE", "10"))
INDEXNOW_KEY = os.getenv("INDEXNOW_KEY", "")
INDEXNOW_KEY_LOCATION = os.getenv("INDEXNOW_KEY_LOCATION", "")

DB_DSN = (
    f"host=localhost port={os.getenv('POSTGRES_PORT', '5432')} "
    f"dbname={os.getenv('POSTGRES_DB', 'pseo_stack')} "
    f"user={os.getenv('POSTGRES_USER', 'pseo_stack')} "
    f"password={os.environ['POSTGRES_PASSWORD']}"
)

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
WP_AUTH = (WP_USERNAME, WP_APP_PASSWORD)


def get_pending_keywords(limit: int = DAILY_BATCH) -> list[dict]:
    """Fetch pending keywords from the queue."""
    conn = psycopg2.connect(DB_DSN)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, keyword, volume_google, volume_yandex, intent, page_type
                FROM keyword_queue
                WHERE status = 'pending'
                ORDER BY volume_google DESC
                LIMIT %s
                """,
                (limit,),
            )
            rows = cur.fetchall()
    finally:
        conn.close()

    return [
        {"id": r[0], "keyword": r[1], "volume_google": r[2], "volume_yandex": r[3],
         "intent": r[4], "page_type": r[5]}
        for r in rows
    ]


def get_internal_links(limit: int = 5) -> list[dict]:
    """Get recently published pages for internal linking."""
    conn = psycopg2.connect(DB_DSN)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT keyword, url
                FROM published_pages
                ORDER BY published_at DESC
                LIMIT %s
                """,
                (limit,),
            )
            rows = cur.fetchall()
    finally:
        conn.close()
    return [{"keyword": r[0], "url": r[1]} for r in rows]


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=8))
def generate_content(keyword: str, page_type: str, intent: str, internal_links: list[dict]) -> dict:
    """
    Generate pSEO page content using Claude.
    Returns dict with: title, meta_description, html_content, faq_pairs, slug
    """
    link_context = "\n".join([f"- [{lnk['keyword']}]({lnk['url']})" for lnk in internal_links]) or "None available yet"

    page_type_instructions = {
        "benchmark": f"Write a benchmark page for '{keyword}'. Include: industry averages, percentile ranges (25th/50th/75th), methodology notes, comparison table.",
        "comparison": f"Write a comparison page for '{keyword}'. Include: side-by-side comparison table, pros/cons, recommendation based on use case.",
        "definition": f"Write a definition/explainer page for '{keyword}'. Include: precise definition, key components, real-world examples, common misconceptions.",
        "guide": f"Write a how-to guide for '{keyword}'. Include: step-by-step process with numbered steps, prerequisites, common mistakes to avoid.",
        "informational": f"Write an informational page for '{keyword}'. Include: key concepts, practical applications, data points, actionable insights.",
    }

    system_prompt = f"""You are a B2B content writer specializing in marketing analytics.
You write for {COMPANY_NAME}: {COMPANY_DESC}.
Target audience: Marketing directors, analytics managers, CMOs at mid-market and enterprise companies.
Tone: Professional, data-driven, credible. No fluff, no hype.
Writing style: Direct, specific, evidence-based. Use numbers and percentages where helpful.
Always include: specific statistics or benchmarks (can be estimated industry ranges), practical examples."""

    user_message = f"""{page_type_instructions.get(page_type, page_type_instructions["informational"])}

Target keyword: "{keyword}"
Search intent: {intent}
Minimum word count: {MIN_WORD_COUNT} words

Required format (return valid JSON):
{{
  "title": "Page title (50-60 chars, includes keyword)",
  "meta_description": "Meta description (120-155 chars)",
  "slug": "url-slug-from-keyword",
  "intro_paragraph": "40-60 word answer-first intro (self-contained, GEO-optimized)",
  "html_content": "Full HTML content body (H2/H3 structure, paragraphs, <ul>/<table> where appropriate)",
  "faq_pairs": [
    {{"question": "...", "answer": "1-3 sentence answer"}},
    {{"question": "...", "answer": "..."}}
  ]
}}

Internal links to include (insert 2-3 naturally in the HTML content):
{link_context}

IMPORTANT:
- Do NOT include placeholder text like [INSERT DATA] or EXAMPLE
- Use realistic industry benchmark ranges (e.g., "3:1 to 8:1 ROI") not fake specific numbers
- Include at least 3 unique data points or statistics
- Minimum {MIN_WORD_COUNT} words in html_content
- Return ONLY valid JSON, no markdown fences"""

    message = client.messages.create(
        model=CLAUDE_MODEL,
        messages=[{"role": "user", "content": user_message}],
        system=system_prompt,
    )

    text = message.content[0].text.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
        text = text.rsplit("```", 1)[0]

    return json.loads(text)


def build_schema_jsonld(title: str, url: str, meta_desc: str, faq_pairs: list[dict]) -> str:
    """Build Article + FAQPage JSON-LD schema."""
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "headline": title,
                "description": meta_desc,
                "url": url,
                "publisher": {
                    "@type": "Organization",
                    "name": COMPANY_NAME,
                },
            }
        ]
    }

    if faq_pairs:
        schema["@graph"].append({
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": pair["question"],
                    "acceptedAnswer": {"@type": "Answer", "text": pair["answer"]},
                }
                for pair in faq_pairs[:8]
            ]
        })

    return json.dumps(schema, ensure_ascii=False, indent=2)


def run_quality_gate(content_data: dict) -> dict:
    """Run quality gate checks. Returns {pass: bool, score: float, failures: list}."""
    html = content_data.get("html_content", "")
    content_text = re.sub(r"<[^>]+>", " ", html)
    meta = content_data.get("meta_description", "")

    checks = {
        "word_count": len(content_text.split()) >= MIN_WORD_COUNT,
        "unique_data_points": len(re.findall(r'\d+(?:\.\d+)?[%:×x]|\$\d+|\d+:\d+', content_text)) >= 3,
        "title_present": bool(content_data.get("title")),
        "meta_desc_length": 120 <= len(meta) <= 155,
        "no_placeholder_text": "INSERT_" not in html and "[INSERT" not in html,
        "has_headers": len(re.findall(r"<h[23]", html)) >= 2,
    }

    failures = [k for k, v in checks.items() if not v]
    score = sum(checks.values()) / len(checks)

    return {
        "pass": len(failures) == 0,
        "score": score,
        "failures": failures,
        "checks": checks,
    }


def publish_to_wordpress(content_data: dict, faq_pairs: list[dict]) -> tuple[int | None, str | None]:
    """Publish page to WordPress. Returns (post_id, url) or (None, None)."""
    slug = content_data.get("slug", "").replace(" ", "-").lower()
    title = content_data.get("title", "")
    meta = content_data.get("meta_description", "")
    html = content_data.get("html_content", "")
    intro = content_data.get("intro_paragraph", "")

    # Combine intro + content
    full_content = f'<p class="answer-first geo-snippet">{intro}</p>\n\n{html}'

    # Add FAQ section as HTML if not already present
    if faq_pairs and "<h2" not in html.lower()[-500:]:
        faq_html = "<h2>Frequently Asked Questions</h2>\n"
        for pair in faq_pairs[:5]:
            faq_html += f"<h3>{pair['question']}</h3>\n<p>{pair['answer']}</p>\n"
        full_content += f"\n\n{faq_html}"

    # Build schema
    placeholder_url = f"{WP_SITE_URL}/{slug}/"
    schema_json = build_schema_jsonld(title, placeholder_url, meta, faq_pairs)

    post_data = {
        "title": title,
        "content": full_content,
        "slug": slug,
        "status": "publish",
        "meta": {
            "_yoast_wpseo_title": title,
            "_yoast_wpseo_metadesc": meta,
            "_schema_json_ld": schema_json,
        },
    }

    resp = requests.post(
        f"{WP_SITE_URL}/wp-json/wp/v2/{WP_PSEO_POST_TYPE}",
        auth=WP_AUTH,
        json=post_data,
        timeout=30,
    )

    if resp.status_code in (200, 201):
        data = resp.json()
        return data["id"], data.get("link", placeholder_url)
    else:
        print(f"[CONTENT_GEN] WP publish failed: HTTP {resp.status_code}: {resp.text[:200]}")
        return None, None


def submit_indexnow(url: str):
    if not INDEXNOW_KEY:
        return
    host = WP_SITE_URL.replace("https://", "").replace("http://", "")
    for endpoint in ["https://api.indexnow.org/indexnow", "https://www.bing.com/indexnow"]:
        try:
            requests.post(endpoint, json={
                "host": host, "key": INDEXNOW_KEY,
                "keyLocation": INDEXNOW_KEY_LOCATION, "urlList": [url]
            }, timeout=10)
        except Exception:
            pass


def update_db_status(kw_id: int, status: str, url: str = None, wp_post_id: int = None,
                     word_count: int = None, quality_score: float = None):
    conn = psycopg2.connect(DB_DSN)
    try:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE keyword_queue SET status=%s, processed_at=NOW(), published_url=%s, wp_post_id=%s WHERE id=%s",
                (status, url, wp_post_id, kw_id),
            )
            if status == "published" and url:
                cur.execute(
                    """
                    INSERT INTO published_pages
                      (keyword_id, keyword, url, wp_post_id, word_count, quality_score, indexnow_sent)
                    SELECT id, keyword, %s, %s, %s, %s, TRUE
                    FROM keyword_queue WHERE id=%s
                    ON CONFLICT (url) DO NOTHING
                    """,
                    (url, wp_post_id, word_count, quality_score, kw_id),
                )
            conn.commit()
    finally:
        conn.close()


def process_keyword(kw_data: dict, dry_run: bool = False) -> bool:
    """Process a single keyword end-to-end."""
    keyword = kw_data["keyword"]
    kw_id = kw_data["id"]
    page_type = kw_data.get("page_type", "informational")
    intent = kw_data.get("intent", "informational")

    print(f"[CONTENT_GEN] Processing: {keyword!r} (type={page_type}, intent={intent})")

    # Get internal links for insertion
    internal_links = get_internal_links()

    # Generate content
    try:
        content_data = generate_content(keyword, page_type, intent, internal_links)
    except Exception as e:
        print(f"[CONTENT_GEN] Claude generation failed for {keyword!r}: {e}")
        update_db_status(kw_id, "review")
        return False

    # Quality gate
    qg = run_quality_gate(content_data)
    word_count = len(re.sub(r"<[^>]+>", " ", content_data.get("html_content", "")).split())

    print(f"  Quality gate: {'PASS' if qg['pass'] else 'FAIL'} (score={qg['score']:.2f})")
    if qg["failures"]:
        print(f"  Failures: {qg['failures']}")

    if not qg["pass"]:
        update_db_status(kw_id, "review")
        return False

    if dry_run:
        print(f"  Title: {content_data.get('title')}")
        print(f"  Meta: {content_data.get('meta_description')}")
        print(f"  Words: {word_count}")
        print("  [DRY RUN] Not published")
        return True

    # Publish
    update_db_status(kw_id, "generating")
    post_id, url = publish_to_wordpress(content_data, content_data.get("faq_pairs", []))

    if post_id and url:
        update_db_status(kw_id, "published", url=url, wp_post_id=post_id,
                         word_count=word_count, quality_score=qg["score"])
        submit_indexnow(url)
        print(f"  Published: {url}")
        return True
    else:
        update_db_status(kw_id, "review")
        return False


def main():
    parser = argparse.ArgumentParser(description="pSEO Content Generator")
    parser.add_argument("--keyword", help="Generate for a specific keyword")
    parser.add_argument("--limit", type=int, default=DAILY_BATCH)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if args.keyword:
        # Single keyword mode
        conn = psycopg2.connect(DB_DSN)
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO keyword_queue (keyword, status)
                    VALUES (%s, 'pending')
                    ON CONFLICT (keyword) DO NOTHING
                    RETURNING id, keyword, 0, 0, 'informational', 'informational'
                    """,
                    (args.keyword,),
                )
                row = cur.fetchone()
                if not row:
                    cur.execute(
                        "SELECT id, keyword, volume_google, volume_yandex, intent, page_type FROM keyword_queue WHERE keyword=%s",
                        (args.keyword,)
                    )
                    row = cur.fetchone()
                conn.commit()
        finally:
            conn.close()

        if row:
            kw_data = {"id": row[0], "keyword": row[1], "volume_google": row[2],
                       "volume_yandex": row[3], "intent": row[4], "page_type": row[5]}
            process_keyword(kw_data, dry_run=args.dry_run)
        return

    # Batch mode
    pending = get_pending_keywords(args.limit)
    print(f"[CONTENT_GEN] Processing batch of {len(pending)} keywords")

    success = 0
    for kw in pending:
        try:
            ok = process_keyword(kw, dry_run=args.dry_run)
            if ok:
                success += 1
        except Exception as e:
            print(f"[CONTENT_GEN] Unhandled error for {kw['keyword']!r}: {e}")

    print(f"[CONTENT_GEN] Done: {success}/{len(pending)} published")


if __name__ == "__main__":
    main()
