"""
Full Pipeline Orchestrator — V5 Russian-First Multi-Platform Stack
Runs the complete article production and distribution pipeline:
1. Topic research → get next topic
2. YandexGPT 5 → Russian draft
3. Claude → expert enhancement
4. Trust signal gate (Telegram human approval)
5. WordPress RU publish (triggers Dzen via RSS)
6. VK + Telegram automated distribution
7. Habr/VC.ru manual queue (Airtable + Telegram notification)
8. Claude → English adaptation
9. WordPress EN + Medium syndication
"""

import os
import json
import logging
import sys
from typing import Optional
import psycopg2
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [PIPELINE] %(message)s",
)
logger = logging.getLogger(__name__)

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


def log_stage(article_id: Optional[int], stage: str, status: str,
              duration_ms: int = 0, error: str = None, metadata: dict = None) -> None:
    if not article_id:
        return
    try:
        with get_db_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO pipeline_runs
                       (article_id, stage, status, duration_ms, error_message, metadata, completed_at)
                       VALUES (%s, %s, %s, %s, %s, %s, NOW())""",
                    (article_id, stage, status, duration_ms, error,
                     json.dumps(metadata or {})),
                )
    except Exception as e:
        logger.warning(f"Stage log failed (non-fatal): {e}")


def create_article_record(topic: dict) -> int:
    """Create initial article record in DB, returns article_id."""
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO articles (topic_id, title_ru, status, created_at)
                   VALUES (%s, %s, 'draft', NOW())
                   RETURNING id""",
                (topic.get("id"), topic.get("title_ru", "untitled")),
            )
            article_id = cur.fetchone()[0]
    logger.info(f"Article record created: ID {article_id}")
    return article_id


def update_article_status(article_id: int, status: str) -> None:
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE articles SET status = %s WHERE id = %s",
                (status, article_id),
            )


def run_pipeline(
    topic: dict,
    dry_run: bool = False,
    skip_english: bool = False,
    platforms: list = None,
) -> dict:
    """
    Run full V5 pipeline for a given topic.
    Returns summary dict with results from all stages.
    """
    import time

    if platforms is None:
        platforms = ["habr", "vcru"]

    logger.info(f"=== V5 Russian-First Pipeline START ===")
    logger.info(f"Topic: {topic.get('title_ru', 'untitled')!r}")
    logger.info(f"Dry run: {dry_run}")

    summary = {
        "topic": topic.get("title_ru"),
        "dry_run": dry_run,
        "stages": {},
        "started_at": datetime.utcnow().isoformat(),
    }

    article_id = None if dry_run else create_article_record(topic)
    summary["article_id"] = article_id

    # ── STAGE 1: YandexGPT 5 Draft ──────────────────────────────────────────
    logger.info("Stage 1: YandexGPT 5 — generating Russian draft")
    t0 = time.time()
    try:
        from scripts.yandex_gpt import generate_article_draft
        draft = generate_article_draft(
            topic=topic["title_ru"],
            keywords=topic.get("keywords_ru", []),
            target_words=2000,
        )
        duration_ms = int((time.time() - t0) * 1000)
        summary["stages"]["yandex_gpt"] = {
            "status": "success",
            "word_count": draft.get("word_count_ru"),
            "tokens": draft.get("yandex_gpt_tokens"),
        }
        log_stage(article_id, "yandex_gpt", "success", duration_ms, metadata={"word_count": draft.get("word_count_ru")})
        logger.info(f"Stage 1 complete: {draft['word_count_ru']} words in {duration_ms}ms")
    except Exception as e:
        logger.error(f"Stage 1 failed: {e}")
        summary["stages"]["yandex_gpt"] = {"status": "failed", "error": str(e)}
        log_stage(article_id, "yandex_gpt", "failed", error=str(e))
        if article_id:
            update_article_status(article_id, "archived")
        return summary

    # ── STAGE 2: Claude Expert Enhancement ──────────────────────────────────
    logger.info("Stage 2: Claude — expert analysis enhancement")
    t0 = time.time()
    try:
        from scripts.content_enhancer import enhance_russian_draft
        enhanced = enhance_russian_draft(draft, article_id=article_id)
        duration_ms = int((time.time() - t0) * 1000)
        summary["stages"]["claude_enhance"] = {
            "status": "success",
            "word_count": enhanced.get("word_count_ru"),
            "expert_additions": len(enhanced.get("expert_additions", [])),
        }
        log_stage(article_id, "claude_enhance", "success", duration_ms)
        logger.info(f"Stage 2 complete: {enhanced['word_count_ru']} words enhanced")
    except Exception as e:
        logger.error(f"Stage 2 failed: {e}")
        enhanced = draft  # Use unenhanced draft
        summary["stages"]["claude_enhance"] = {"status": "failed", "error": str(e), "fallback": "using raw draft"}

    # ── STAGE 3: Trust Signal Gate ───────────────────────────────────────────
    logger.info("Stage 3: Trust signal gate — human review")
    t0 = time.time()
    try:
        from scripts.trust_signal_injector import run_trust_gate
        if dry_run:
            decision = "approved"
            logger.info("Dry run — trust gate auto-approved")
        else:
            decision = run_trust_gate(enhanced, article_id=article_id)

        summary["stages"]["trust_gate"] = {"status": "success", "decision": decision}
        log_stage(article_id, "trust_gate", "success", metadata={"decision": decision})

        if decision != "approved":
            logger.warning(f"Trust gate decision: {decision} — pipeline halted")
            if article_id:
                update_article_status(article_id, "draft" if decision == "revise" else "archived")
            return summary

    except Exception as e:
        logger.error(f"Stage 3 failed: {e}")
        summary["stages"]["trust_gate"] = {"status": "failed", "error": str(e)}
        return summary

    # ── STAGE 4: WordPress RU Publish (→ Dzen via RSS) ──────────────────────
    logger.info("Stage 4: WordPress RU publish (Dzen auto-syncs via RSS)")
    t0 = time.time()
    try:
        from scripts.wordpress_publisher import publish_to_wordpress
        if dry_run:
            wp_ru_result = {"success": True, "url": "https://ru.example.com/dry-run", "dry_run": True}
        else:
            wp_ru_result = publish_to_wordpress(
                site="ru",
                title=enhanced["title_ru"],
                body_md=enhanced["body_ru"],
                tags=enhanced.get("suggested_tags", []),
                meta_description=enhanced.get("meta_description_ru"),
            )

        enhanced["wordpress_ru_url"] = wp_ru_result.get("url", "")
        summary["stages"]["wordpress_ru"] = {"status": "success", "url": wp_ru_result.get("url")}

        if not dry_run and article_id and wp_ru_result.get("success"):
            with get_db_conn() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        "UPDATE articles SET status = 'published' WHERE id = %s",
                        (article_id,),
                    )

        logger.info(f"Stage 4 complete: {wp_ru_result.get('url')}")
        logger.info("Dzen will sync automatically via RSS within 24-48h — no action needed")

    except Exception as e:
        logger.error(f"Stage 4 failed: {e}")
        summary["stages"]["wordpress_ru"] = {"status": "failed", "error": str(e)}

    # ── STAGE 5: VK + Telegram Distribution ─────────────────────────────────
    logger.info("Stage 5: VK + Telegram automated distribution")
    t0 = time.time()
    try:
        from scripts.vk_publisher import post_to_vk
        from scripts.telegram_channel import post_to_channel

        if dry_run:
            vk_result = {"success": True, "dry_run": True}
            tg_result = {"success": True, "dry_run": True}
        else:
            vk_result = post_to_vk(enhanced, article_id=article_id)
            tg_result = post_to_channel(enhanced, article_id=article_id)

        summary["stages"]["social_ru"] = {
            "status": "success",
            "vk": vk_result.get("success"),
            "telegram": tg_result.get("success"),
        }
        logger.info(f"Stage 5 complete: VK={vk_result.get('success')}, TG={tg_result.get('success')}")

    except Exception as e:
        logger.error(f"Stage 5 failed: {e}")
        summary["stages"]["social_ru"] = {"status": "failed", "error": str(e)}

    # ── STAGE 6: Habr/VC.ru Manual Queue ────────────────────────────────────
    logger.info("Stage 6: Creating Habr/VC.ru manual queue entries")
    try:
        from scripts.manual_queue import queue_article_for_manual_posting
        if not dry_run:
            queue_results = queue_article_for_manual_posting(enhanced, platforms, article_id)
        else:
            queue_results = {"dry_run": True}
        summary["stages"]["manual_queue"] = {"status": "success", "results": queue_results}
        logger.info(f"Stage 6 complete: manual queue created for {platforms}")

    except Exception as e:
        logger.error(f"Stage 6 failed: {e}")
        summary["stages"]["manual_queue"] = {"status": "failed", "error": str(e)}

    # ── STAGE 7: English Adaptation ──────────────────────────────────────────
    if not skip_english:
        logger.info("Stage 7: Claude — English adaptation for global audience")
        try:
            from scripts.content_enhancer import generate_english_adaptation
            article_with_en = generate_english_adaptation(enhanced, article_id=article_id)
            summary["stages"]["claude_en"] = {
                "status": "success",
                "word_count_en": article_with_en.get("word_count_en"),
            }
            logger.info(f"Stage 7 complete: {article_with_en.get('word_count_en')} EN words")
        except Exception as e:
            logger.error(f"Stage 7 failed: {e}")
            article_with_en = enhanced
            summary["stages"]["claude_en"] = {"status": "failed", "error": str(e)}

        # ── STAGE 8: WordPress EN + Medium ──────────────────────────────────
        logger.info("Stage 8: WordPress EN + Medium syndication")
        try:
            from scripts.wordpress_publisher import publish_to_wordpress
            from scripts.medium_syndicator import publish_to_medium

            if dry_run:
                wp_en_result = {"success": True, "url": "https://example.com/dry-run"}
                medium_result = {"success": True, "dry_run": True}
            else:
                wp_en_result = publish_to_wordpress(
                    site="en",
                    title=article_with_en.get("title_en", enhanced.get("title_ru")),
                    body_md=article_with_en.get("body_en", ""),
                    tags=article_with_en.get("tags_en", []),
                    meta_description=article_with_en.get("meta_description_en"),
                )
                article_with_en["wordpress_en_url"] = wp_en_result.get("url", "")
                medium_result = publish_to_medium(
                    article_with_en,
                    canonical_url=wp_en_result.get("url"),
                    article_id=article_id,
                )

            summary["stages"]["wordpress_en_medium"] = {
                "status": "success",
                "wordpress_en": wp_en_result.get("url"),
                "medium": medium_result.get("url"),
            }
            logger.info(f"Stage 8 complete: WP EN={wp_en_result.get('url')}, Medium={medium_result.get('url')}")

        except Exception as e:
            logger.error(f"Stage 8 failed: {e}")
            summary["stages"]["wordpress_en_medium"] = {"status": "failed", "error": str(e)}

    summary["completed_at"] = datetime.utcnow().isoformat()
    successful_stages = sum(1 for s in summary["stages"].values() if s.get("status") == "success")
    total_stages = len(summary["stages"])
    summary["success_rate"] = f"{successful_stages}/{total_stages}"

    logger.info(f"=== V5 Pipeline COMPLETE: {successful_stages}/{total_stages} stages successful ===")
    return summary


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="V5 Russian-First Pipeline Orchestrator")
    parser.add_argument("--topic-id", type=int, help="Topic ID from DB queue")
    parser.add_argument("--topic-title", help="Manual topic title (alternative to --topic-id)")
    parser.add_argument("--topic-keywords", help="Comma-separated keywords")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--skip-english", action="store_true")
    parser.add_argument("--platforms", default="habr,vcru")
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    platforms = [p.strip() for p in args.platforms.split(",")]

    if args.topic_id:
        from scripts.topic_research import get_next_topic
        with get_db_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, title_ru, keywords_ru, search_volume FROM topics WHERE id = %s",
                    (args.topic_id,),
                )
                row = cur.fetchone()
        if not row:
            logger.error(f"Topic ID {args.topic_id} not found")
            sys.exit(1)
        topic = {"id": row[0], "title_ru": row[1], "keywords_ru": row[2] or [], "search_volume": row[3]}
    elif args.topic_title:
        keywords = [k.strip() for k in (args.topic_keywords or "").split(",") if k.strip()]
        topic = {"id": None, "title_ru": args.topic_title, "keywords_ru": keywords}
    else:
        logger.info("No topic specified — picking next from queue")
        from scripts.topic_research import get_next_topic
        topic = get_next_topic()
        if not topic:
            logger.error("No topics in queue. Run: python scripts/topic_research.py --populate-queue")
            sys.exit(1)

    summary = run_pipeline(topic, dry_run=args.dry_run, skip_english=args.skip_english, platforms=platforms)

    output = json.dumps(summary, ensure_ascii=False, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
