#!/usr/bin/env python3
"""
content_extractor.py — Content Repurposing Engine
Phase 1: Extract Intelligence from Article

Fetches article content via Firecrawl or WordPress API,
then uses Claude to extract structured intelligence:
- 3 main arguments
- 5-10 statistics with sources
- 3 practical frameworks
- 5 reader questions answered
- 1 contrarian insight

Usage:
    python content_extractor.py --url "https://yourdomain.com/article/"
    python content_extractor.py --wp-post-id 42
    python content_extractor.py --manual  # read from stdin
"""

import argparse
import base64
import json
import os
import sys
from datetime import datetime

import anthropic
import psycopg2
import requests


def fetch_via_firecrawl(url: str) -> dict:
    """Fetch article content using Firecrawl API."""
    api_key = os.environ.get("FIRECRAWL_API_KEY", "")
    if not api_key:
        print("[content_extractor][WARN] No FIRECRAWL_API_KEY — trying direct fetch", file=sys.stderr)
        return fetch_direct(url)

    resp = requests.post(
        "https://api.firecrawl.dev/v1/scrape",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={
            "url": url,
            "formats": ["markdown", "metadata"],
            "onlyMainContent": True,
            "timeout": 30000
        },
        timeout=40
    )

    if resp.status_code != 200:
        print(f"[content_extractor][WARN] Firecrawl {resp.status_code} — trying direct fetch", file=sys.stderr)
        return fetch_direct(url)

    data = resp.json().get("data", {})
    return {
        "content": data.get("markdown", ""),
        "title": data.get("metadata", {}).get("title", ""),
        "description": data.get("metadata", {}).get("description", ""),
        "word_count": len(data.get("markdown", "").split())
    }


def fetch_direct(url: str) -> dict:
    """Fallback: fetch and strip HTML directly."""
    import re
    resp = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
    resp.raise_for_status()
    # Very basic HTML to text
    text = re.sub(r'<[^>]+>', ' ', resp.text)
    text = re.sub(r'\s+', ' ', text).strip()
    return {
        "content": text[:10000],
        "title": "",
        "description": "",
        "word_count": len(text.split())
    }


def fetch_via_wordpress_api(post_id: int) -> dict:
    """Fetch article from WordPress REST API."""
    wp_url = os.environ.get("WORDPRESS_URL", "")
    wp_user = os.environ.get("WORDPRESS_USERNAME", "")
    wp_pass = os.environ.get("WORDPRESS_APP_PASSWORD", "")

    credentials = base64.b64encode(f"{wp_user}:{wp_pass}".encode()).decode()
    headers = {"Authorization": f"Basic {credentials}"}

    resp = requests.get(
        f"{wp_url}/wp-json/wp/v2/posts/{post_id}",
        headers=headers,
        timeout=15
    )
    resp.raise_for_status()
    post = resp.json()

    import re
    content_html = post.get("content", {}).get("rendered", "")
    content_text = re.sub(r'<[^>]+>', ' ', content_html)
    content_text = re.sub(r'\s+', ' ', content_text).strip()

    return {
        "content": content_text,
        "title": post.get("title", {}).get("rendered", ""),
        "description": post.get("excerpt", {}).get("rendered", ""),
        "url": post.get("link", ""),
        "word_count": len(content_text.split()),
        "published_at": post.get("date", "")
    }


def extract_intelligence(article_data: dict) -> dict:
    """Use Claude to extract structured intelligence from article."""
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    model = os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-6")

    content = article_data.get("content", "")[:8000]
    title = article_data.get("title", "Article")

    # Load system prompt
    prompts_dir = os.path.join(os.path.dirname(__file__), "..", "prompts")
    system_file = os.path.join(prompts_dir, "extractor_system.txt")
    if os.path.exists(system_file):
        with open(system_file) as f:
            system_prompt = f.read()
    else:
        system_prompt = "You are a content intelligence extractor. Output valid JSON only. No markdown."

    user_prompt = f"""Extract structured intelligence from this article for repurposing.

ARTICLE TITLE: {title}

ARTICLE CONTENT:
{content}

Return JSON with this exact structure:
{{
  "main_arguments": [
    {{"argument": "string", "supporting_data": "string", "strength": "high|medium|low"}}
  ],
  "key_statistics": [
    {{"stat": "string", "source": "string (if mentioned)", "context": "string"}}
  ],
  "frameworks": [
    {{"name": "string", "steps": ["step1", "step2", "..."], "use_case": "string"}}
  ],
  "reader_questions": [
    {{"question": "string", "answer": "string (100-150 words)"}}
  ],
  "contrarian_insight": "string (the most surprising or counter-intuitive point)",
  "core_message": "string (the article's main takeaway in 1-2 sentences)",
  "target_audience": "string",
  "content_type": "educational|case_study|opinion|how_to|data_driven"
}}

Rules:
- Extract 3 main_arguments minimum
- Extract 5-8 key_statistics (use \"not specified\" if no source)
- Extract 3 frameworks (if article has fewer structured frameworks, extract implicit ones)
- Extract exactly 5 reader_questions
- main_arguments and contrarian_insight should be in the article's language"""

    msg = client.messages.create(
        model=model,
        max_tokens=4096,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}]
    )

    raw = msg.content[0].text.strip()
    if raw.startswith("```"):
        lines = raw.split("\n")
        raw = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])

    intelligence = json.loads(raw)
    print(f"[content_extractor] Extracted: {len(intelligence.get('main_arguments', []))} args, "
          f"{len(intelligence.get('key_statistics', []))} stats, "
          f"{len(intelligence.get('frameworks', []))} frameworks", file=sys.stderr)
    return intelligence


def save_to_db(article_data: dict, intelligence: dict) -> int:
    """Save source article and extracted intelligence to PostgreSQL."""
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "repurpose_engine"),
        user=os.environ.get("POSTGRES_USER", "repurpose_user"),
        password=os.environ.get("POSTGRES_PASSWORD", "")
    )
    cur = conn.cursor()

    published_at = article_data.get("published_at") or datetime.utcnow().isoformat()
    try:
        from dateutil import parser as dateparser
        published_at = dateparser.parse(published_at)
    except Exception:
        published_at = datetime.utcnow()

    cur.execute("""
        INSERT INTO source_articles
            (title, url, language, word_count, published_at,
             main_arguments, key_statistics, frameworks, reader_questions,
             contrarian_insight, extraction_status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'extracted')
        ON CONFLICT (url) DO UPDATE SET
            main_arguments = EXCLUDED.main_arguments,
            key_statistics = EXCLUDED.key_statistics,
            frameworks = EXCLUDED.frameworks,
            reader_questions = EXCLUDED.reader_questions,
            contrarian_insight = EXCLUDED.contrarian_insight,
            extraction_status = 'extracted',
            updated_at = NOW()
        RETURNING id
    """, (
        article_data.get("title", ""),
        article_data.get("url", ""),
        article_data.get("language", "ru"),
        article_data.get("word_count", 0),
        published_at,
        json.dumps(intelligence.get("main_arguments", []), ensure_ascii=False),
        json.dumps(intelligence.get("key_statistics", []), ensure_ascii=False),
        json.dumps(intelligence.get("frameworks", []), ensure_ascii=False),
        json.dumps(intelligence.get("reader_questions", []), ensure_ascii=False),
        intelligence.get("contrarian_insight", "")
    ))
    article_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    print(f"[content_extractor] Saved source article ID: {article_id}", file=sys.stderr)
    return article_id


def main():
    parser = argparse.ArgumentParser(description="Content Intelligence Extractor")
    parser.add_argument("--url", help="Article URL to extract from")
    parser.add_argument("--wp-post-id", type=int, help="WordPress post ID")
    parser.add_argument("--manual", action="store_true", help="Read article text from stdin")
    parser.add_argument("--lang", default="ru", choices=["ru", "en"])
    parser.add_argument("--skip-db", action="store_true")
    args = parser.parse_args()

    if args.url:
        print(f"[content_extractor] Fetching: {args.url}", file=sys.stderr)
        article_data = fetch_via_firecrawl(args.url)
        article_data["url"] = args.url
        article_data["language"] = args.lang

    elif args.wp_post_id:
        print(f"[content_extractor] Fetching WP post {args.wp_post_id}", file=sys.stderr)
        article_data = fetch_via_wordpress_api(args.wp_post_id)
        article_data["language"] = args.lang

    elif args.manual:
        print("[content_extractor] Reading from stdin...", file=sys.stderr)
        content = sys.stdin.read()
        article_data = {
            "content": content,
            "title": "Manual Article",
            "url": f"manual-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
            "language": args.lang,
            "word_count": len(content.split())
        }
    else:
        print("[ERROR] Provide --url, --wp-post-id, or --manual", file=sys.stderr)
        sys.exit(1)

    # Extract intelligence
    intelligence = extract_intelligence(article_data)

    # Save to DB
    article_id = None
    if not args.skip_db:
        article_id = save_to_db(article_data, intelligence)

    # Output for n8n
    print(json.dumps({
        "article_id": article_id,
        "title": article_data.get("title", ""),
        "url": article_data.get("url", ""),
        "language": article_data.get("language", "ru"),
        "word_count": article_data.get("word_count", 0),
        "core_message": intelligence.get("core_message", ""),
        "content_type": intelligence.get("content_type", "educational"),
        "arguments_count": len(intelligence.get("main_arguments", [])),
        "statistics_count": len(intelligence.get("key_statistics", [])),
        "status": "extracted"
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
