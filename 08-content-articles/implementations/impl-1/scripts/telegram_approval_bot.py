"""
Telegram Approval Gate Bot
Sends Tier 2 articles to the approval chat for 15-min human review.
Handles approve/reject/revision_requested decisions.
Updates PostgreSQL approval_gates table.
"""

import os
import json
import logging
import asyncio
import psycopg2
from datetime import datetime, timezone
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CallbackQueryHandler, CommandHandler, ContextTypes
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [TELEGRAM_APPROVAL] %(message)s")
logger = logging.getLogger(__name__)

TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_APPROVAL_CHAT_ID = int(os.environ["TELEGRAM_APPROVAL_CHAT_ID"])

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
POSTGRES_DB = os.getenv("POSTGRES_DB", "content_pipeline")
POSTGRES_USER = os.getenv("POSTGRES_USER", "cosmos")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "changeme")


def get_db_conn():
    return psycopg2.connect(
        host=POSTGRES_HOST, port=POSTGRES_PORT, dbname=POSTGRES_DB,
        user=POSTGRES_USER, password=POSTGRES_PASSWORD,
    )


def update_approval_decision(article_id: str, telegram_msg_id: int,
                              reviewer_id: int, decision: str,
                              revision_notes: str = ""):
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """UPDATE approval_gates
                   SET decision = %s, revision_notes = %s, reviewer_id = %s, decided_at = NOW()
                   WHERE article_id = %s AND telegram_msg_id = %s""",
                (decision, revision_notes, reviewer_id, article_id, telegram_msg_id),
            )
            cur.execute(
                """UPDATE articles SET status = %s WHERE id = %s""",
                ("approved" if decision == "approved" else "rejected", article_id),
            )


async def send_approval_request(
    bot,
    article_id: str,
    title: str,
    body_preview: str,
    linkedin_post: str,
    tier: int = 2,
) -> int:
    """Send article for approval and return Telegram message ID."""
    preview = body_preview[:1500] if len(body_preview) > 1500 else body_preview

    message_text = (
        f"📝 *TIER {tier} ARTICLE REVIEW*\n\n"
        f"*Title:* {title}\n\n"
        f"*Article Preview (first 1,500 chars):*\n```\n{preview}\n```\n\n"
        f"*LinkedIn post draft:*\n{linkedin_post[:500]}\n\n"
        f"⏱ Review takes ~15 minutes. Approve to publish, or request revision."
    )

    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ Approve", callback_data=f"approve:{article_id}"),
            InlineKeyboardButton("❌ Reject", callback_data=f"reject:{article_id}"),
        ],
        [
            InlineKeyboardButton("✏️ Request Revision", callback_data=f"revision:{article_id}"),
        ],
    ])

    msg = await bot.send_message(
        chat_id=TELEGRAM_APPROVAL_CHAT_ID,
        text=message_text,
        reply_markup=keyboard,
        parse_mode="Markdown",
    )
    logger.info(f"Approval request sent for article {article_id}, msg_id={msg.message_id}")

    # Log to DB
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO approval_gates (article_id, telegram_msg_id, requested_at)
                   VALUES (%s, %s, NOW())""",
                (article_id, msg.message_id),
            )
            cur.execute(
                "UPDATE articles SET status = 'pending_approval' WHERE id = %s",
                (article_id,),
            )

    return msg.message_id


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle approve/reject/revision callback buttons."""
    query = update.callback_query
    await query.answer()

    data = query.data
    reviewer_id = query.from_user.id
    reviewer_name = query.from_user.full_name
    msg_id = query.message.message_id

    if ":" not in data:
        return

    action, article_id = data.split(":", 1)

    if action == "approve":
        update_approval_decision(article_id, msg_id, reviewer_id, "approved")
        await query.edit_message_reply_markup(reply_markup=None)
        await query.message.reply_text(
            f"✅ Approved by {reviewer_name}. Article {article_id[:8]}... queued for publishing."
        )
        logger.info(f"Article {article_id} APPROVED by {reviewer_name} ({reviewer_id})")

    elif action == "reject":
        update_approval_decision(article_id, msg_id, reviewer_id, "rejected")
        await query.edit_message_reply_markup(reply_markup=None)
        await query.message.reply_text(
            f"❌ Rejected by {reviewer_name}. Article {article_id[:8]}... archived."
        )
        logger.info(f"Article {article_id} REJECTED by {reviewer_name} ({reviewer_id})")

    elif action == "revision":
        # Ask for revision notes
        context.user_data["pending_revision"] = article_id
        context.user_data["pending_revision_msg"] = msg_id
        await query.message.reply_text(
            f"✏️ Send revision notes for article {article_id[:8]}... "
            f"(reply in next message):"
        )
        logger.info(f"Revision requested for article {article_id} by {reviewer_name}")


async def handle_revision_notes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Capture revision notes text after revision request."""
    if "pending_revision" not in context.user_data:
        return

    article_id = context.user_data.pop("pending_revision")
    msg_id = context.user_data.pop("pending_revision_msg", 0)
    notes = update.message.text
    reviewer_id = update.message.from_user.id

    update_approval_decision(article_id, msg_id, reviewer_id, "revision_requested", notes)
    await update.message.reply_text(
        f"📝 Revision notes saved for {article_id[:8]}... Article returned to writing queue."
    )
    logger.info(f"Revision notes saved for article {article_id}: {notes[:100]!r}")


async def handle_status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show pending approvals."""
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT a.id, a.title_en, ag.requested_at
                   FROM approval_gates ag
                   JOIN articles a ON a.id = ag.article_id
                   WHERE ag.decision IS NULL
                   ORDER BY ag.requested_at DESC LIMIT 10"""
            )
            pending = cur.fetchall()

    if not pending:
        await update.message.reply_text("No pending approvals.")
        return

    lines = ["*Pending approvals:*"]
    for row in pending:
        article_id, title, requested_at = row
        age_min = int((datetime.now(timezone.utc) - requested_at.replace(tzinfo=timezone.utc)).total_seconds() / 60)
        lines.append(f"• {title or 'Untitled'} — {age_min}min ago")

    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


def run_bot():
    """Start the approval bot."""
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("status", handle_status_command))
    app.add_handler(CallbackQueryHandler(handle_callback))

    # Message handler for revision notes (only when pending_revision in user_data)
    from telegram.ext import MessageHandler, filters
    app.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        handle_revision_notes,
    ))

    logger.info("Approval bot started, polling...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    run_bot()
