"""
Kommo Salesbot qualification flow implementation.

The Salesbot runs 3 qualification questions via Telegram.
Answers are scored, and leads are routed to:
  - Senior rep (score >= 2/3)
  - Nurture queue via BotHelp (score 1/3)
  - Disqualified + archived (score 0/3)

Flow:
  New lead → Q1 (pain point) → Q2 (budget) → Q3 (decision-maker) → route
"""
from dataclasses import dataclass, field
from typing import Any
import structlog
from app.core.config import get_settings
from app.services.kommo import KommoClient
from app.services.bothelp import BotHelpClient

logger = structlog.get_logger(__name__)
settings = get_settings()


@dataclass
class QualificationSession:
    """In-memory session for a lead going through qualification."""
    lead_id: int
    chat_id: str
    platform: str
    answers: dict[str, Any] = field(default_factory=dict)
    score: int = 0
    current_step: int = 0


# Question definitions
QUALIFICATION_QUESTIONS = [
    {
        "key": "pain_point",
        "text": (
            "Добрый день! Расскажите, какая у вас основная маркетинговая задача?\n\n"
            "1️⃣ Хочу понять, куда уходит рекламный бюджет\n"
            "2️⃣ Нужно больше лидов из рекламы\n"
            "3️⃣ Хочу сравнить эффективность разных каналов\n"
            "4️⃣ Просто изучаю рынок"
        ),
        "options": {
            "1": {"label": "Атрибуция бюджета", "score": 1},
            "2": {"label": "Больше лидов", "score": 1},
            "3": {"label": "Сравнение каналов", "score": 1},
            "4": {"label": "Изучение рынка", "score": 0},
        },
    },
    {
        "key": "ad_budget",
        "text": (
            "Какой у вас ежемесячный бюджет на рекламу?\n\n"
            "1️⃣ Менее 100 000 ₽\n"
            "2️⃣ 100 000 – 500 000 ₽\n"
            "3️⃣ Более 500 000 ₽\n"
            "4️⃣ Пока не запускали рекламу"
        ),
        "options": {
            "1": {"label": "<100K RUB", "score": 0},
            "2": {"label": "100K-500K RUB", "score": 1},
            "3": {"label": ">500K RUB", "score": 1},
            "4": {"label": "No budget yet", "score": 0},
        },
    },
    {
        "key": "is_decision_maker",
        "text": (
            "Вы принимаете решения о покупке маркетинговых инструментов?\n\n"
            "1️⃣ Да, я принимаю решения\n"
            "2️⃣ Нет, мне нужно согласовывать\n"
            "3️⃣ Я готовлю рекомендацию для руководства"
        ),
        "options": {
            "1": {"label": "Decision maker", "score": 1},
            "2": {"label": "Not DM", "score": 0},
            "3": {"label": "Influencer", "score": 1},
        },
    },
]


class SalesbotQualifier:
    """
    Runs the 3-question qualification flow.
    Integrates with Kommo CRM and BotHelp drip sequences.
    """

    # In-memory session store — replace with Redis for multi-instance
    _sessions: dict[str, QualificationSession] = {}

    def __init__(self):
        self.kommo = KommoClient()
        self.bothelp = BotHelpClient()

    def start_session(self, lead_id: int, chat_id: str, platform: str) -> QualificationSession:
        """Initialize qualification session for a lead."""
        session = QualificationSession(lead_id=lead_id, chat_id=chat_id, platform=platform)
        self._sessions[chat_id] = session
        logger.info("salesbot.session.started", lead_id=lead_id, chat_id=chat_id)
        return session

    def get_session(self, chat_id: str) -> QualificationSession | None:
        return self._sessions.get(chat_id)

    def get_next_question(self, session: QualificationSession) -> dict | None:
        """Return the next question, or None if qualification is complete."""
        if session.current_step >= len(QUALIFICATION_QUESTIONS):
            return None
        return QUALIFICATION_QUESTIONS[session.current_step]

    def record_answer(self, session: QualificationSession, answer: str) -> bool:
        """
        Record an answer to the current question.
        Returns True if qualification is complete.
        """
        if session.current_step >= len(QUALIFICATION_QUESTIONS):
            return True

        question = QUALIFICATION_QUESTIONS[session.current_step]
        option = question["options"].get(answer.strip())
        if not option:
            return False  # Invalid answer, ask again

        session.answers[question["key"]] = option["label"]
        session.score += option["score"]
        session.current_step += 1

        if session.current_step >= len(QUALIFICATION_QUESTIONS):
            return True  # Complete
        return False

    async def finalize(self, session: QualificationSession) -> str:
        """
        Qualification complete. Route lead based on score.
        Returns routing decision: "senior_rep" | "nurture" | "disqualified"
        """
        score = session.score
        logger.info("salesbot.qualification.complete",
                    lead_id=session.lead_id, score=score, answers=session.answers)

        if score >= settings.qualification_min_score_senior:
            # High-value lead → move to Bot Qualified + assign senior rep
            await self.kommo.move_deal_stage(session.lead_id, settings.kommo_stage_bot_qualified)
            # Send alert to sales channel
            await self._alert_sales_team(session)
            routing = "senior_rep"

        elif score >= settings.qualification_min_score_nurture:
            # Medium lead → nurture queue
            await self.bothelp.subscribe_to_sequence(
                telegram_user_id=session.chat_id,
                sequence_id=settings.bothelp_sequence_welcome,
            )
            routing = "nurture"

        else:
            # Low-value → disqualify
            routing = "disqualified"

        # Clean up session
        del self._sessions[session.chat_id]
        return routing

    async def _alert_sales_team(self, session: QualificationSession) -> None:
        """Send structured lead alert to the sales Telegram channel."""
        import httpx
        if not settings.telegram_bot_token or not settings.telegram_sales_channel_id:
            return

        text = (
            f"🎯 *QUALIFIED LEAD*\n\n"
            f"💬 Platform: {session.platform}\n"
            f"🆔 Chat ID: `{session.chat_id}`\n"
            f"📊 Score: {session.score}/3\n\n"
            f"*Answers:*\n"
        )
        for key, value in session.answers.items():
            text += f"  • {key}: {value}\n"

        text += f"\n📌 Deal ID: {session.lead_id}"

        async with httpx.AsyncClient(timeout=15) as client:
            await client.post(
                f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage",
                json={
                    "chat_id": settings.telegram_sales_channel_id,
                    "text": text,
                    "parse_mode": "Markdown",
                },
            )
