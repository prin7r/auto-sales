"""
AI message generator for champion/job-change outreach.
Uses claude-4.5-haiku to write warm, personalized messages anchored to:
- The champion's previous relationship with the company
- Their new company and role
"""
import json
import structlog
from pathlib import Path
from anthropic import AsyncAnthropic
from tenacity import retry, stop_after_attempt, wait_exponential

from src.config import get_settings
from src.signals.models import JobChangeSignal, get_tier_label

logger = structlog.get_logger(__name__)
settings = get_settings()

PROMPTS_DIR = Path(__file__).parent.parent.parent / "prompts"


def _load_prompt(name: str, fallback: str) -> str:
    path = PROMPTS_DIR / name
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    return fallback.strip()


CHAMPION_PROMPT_RU = _load_prompt("champion_ru.txt", """
Ты — специалист по персонализированным B2B-продажам. Напиши короткое, тёплое сообщение человеку,
который ранее взаимодействовал с нашей компанией и теперь перешёл на новую работу.

КОНТЕКСТ О КОМПАНИИ:
Мы продаём маркетинговую аналитику, attribution и BI-решения для B2B-компаний.

ТОН: Личный, тёплый, не продажный. Это личное сообщение от коллеги, а не шаблон рассылки.
ДЛИНА: 3-5 предложений максимум.
СТРУКТУРА: Поздравление с новой должностью → упоминание предыдущего контакта → релевантность для новой роли → мягкий призыв к действию.

ВАЖНО:
- Никаких цен и конкретных KPI
- Не упоминай «демо» прямо в первом сообщении — предложи «поговорить» или «пообщаться»
- Отвечай JSON с полями "subject" и "body"
""")

CHAMPION_PROMPT_EN = _load_prompt("champion_en.txt", """
You are a B2B personalized sales specialist. Write a short, warm message to someone
who previously interacted with our company and has just changed jobs.

COMPANY CONTEXT:
We sell marketing analytics, attribution, and BI solutions for B2B companies.

TONE: Personal, warm, not salesy. This is a personal note from a colleague, not a mass email.
LENGTH: 3-5 sentences maximum.
STRUCTURE: Congratulate on new role → reference previous interaction → relevance for new role → soft CTA.

IMPORTANT:
- No prices or specific KPIs
- Don't mention "demo" directly in the first message — propose "catching up" or "a quick call"
- Return JSON with "subject" and "body" fields
""")


class MessageGenerator:
    """Generates personalized outreach messages for champion signals."""

    def __init__(self):
        self._client = AsyncAnthropic(api_key=settings.anthropic_api_key)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def generate(self, signal: JobChangeSignal) -> dict:
        """
        Generate outreach messages for email and Telegram.
        Returns dict with 'email' and 'telegram' keys, each with 'subject' and 'body'.
        """
        language = signal.language
        system_prompt = CHAMPION_PROMPT_RU if language == "ru" else CHAMPION_PROMPT_EN
        tier_label = get_tier_label(signal.relationship_tier)

        context = self._build_context(signal)
        user_prompt = self._build_user_prompt(signal, context, language)

        logger.debug(
            "[CHAMPION_TRACKER_MSGGEN] Generating message",
            contact=signal.contact_full_name,
            tier=signal.relationship_tier,
            language=language,
        )

        response = await self._client.messages.create(
            model=settings.llm_model,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )

        raw = response.content[0].text.strip()

        # Extract JSON
        try:
            # Try to find JSON block
            if "```json" in raw:
                raw = raw.split("```json")[1].split("```")[0].strip()
            elif "```" in raw:
                raw = raw.split("```")[1].split("```")[0].strip()
            parsed = json.loads(raw)
        except (json.JSONDecodeError, IndexError):
            # Fallback: use entire response as body
            logger.warning("[CHAMPION_TRACKER_MSGGEN] JSON parse failed, using raw text", contact=signal.contact_full_name)
            subject = f"Поздравляю с новой должностью" if language == "ru" else "Congrats on the new role"
            parsed = {"subject": subject, "body": raw}

        # Create Telegram variant (shorter, no subject)
        tg_body = parsed.get("body", "")
        if len(tg_body) > 500:
            tg_body = tg_body[:497] + "..."

        logger.info(
            "[CHAMPION_TRACKER_MSGGEN] Message generated",
            contact=signal.contact_full_name,
            subject=parsed.get("subject", "")[:50],
            body_length=len(tg_body),
        )

        return {
            "email": {
                "subject": parsed.get("subject", ""),
                "body": parsed.get("body", ""),
            },
            "telegram": {
                "subject": None,
                "body": tg_body,
            },
        }

    def _build_context(self, signal: JobChangeSignal) -> str:
        parts = []
        if signal.relationship_tier == "past_customer":
            parts.append("This person was a paying customer of our company.")
        elif signal.relationship_tier == "lost_deal":
            parts.append("This person was involved in a sales deal that didn't close.")
        elif signal.relationship_tier in ("engaged_prospect", "demo_attended"):
            parts.append("This person attended a demo or actively engaged with our content.")
        else:
            parts.append("This person previously interacted with our company (email engagement).")

        if signal.previous_company:
            parts.append(f"They previously worked at {signal.previous_company} as {signal.previous_role or 'unknown role'}.")

        return " ".join(parts)

    def _build_user_prompt(self, signal: JobChangeSignal, context: str, language: str) -> str:
        if language == "ru":
            return f"""
Напиши персонализированное сообщение для этого человека:

Имя: {signal.contact_full_name}
Предыдущая компания: {signal.previous_company or '—'}
Предыдущая должность: {signal.previous_role or '—'}
Новая компания: {signal.new_company_name}
Новая должность: {signal.new_role}
Тип контакта: {context}
Отрасль новой компании: {signal.new_company_industry or '—'}

Напиши тёплое личное сообщение. Верни JSON с полями "subject" (тема письма) и "body" (текст сообщения).
"""
        else:
            return f"""
Write a personalized message for this person:

Name: {signal.contact_full_name}
Previous company: {signal.previous_company or '—'}
Previous role: {signal.previous_role or '—'}
New company: {signal.new_company_name}
New role: {signal.new_role}
Contact context: {context}
New company industry: {signal.new_company_industry or '—'}

Write a warm, personal message. Return JSON with "subject" (email subject) and "body" (message text).
"""
