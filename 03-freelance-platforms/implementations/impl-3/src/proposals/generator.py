"""
Proposal Generator
Claude claude-sonnet-4-6 powered proposal writer with deep context injection
"""

import os
import json
import logging
import psycopg2
import psycopg2.extras
from typing import Any

import anthropic
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6")


SYSTEM_PROMPT = """Ты — эксперт по B2B-маркетинговой аналитике с 8-летним опытом.

Твоя задача — писать убедительные предложения (cover letters) на фриланс-платформах от имени
компании по маркетинговой аналитике. Каждое предложение должно демонстрировать:
1. Понимание конкретной проблемы клиента (не generic)
2. Релевантный опыт из нашего портфолио
3. Конкретный первый шаг engagement

ЗАПРЕЩЕНО ИСПОЛЬЗОВАТЬ:
- "I am excited to apply"
- "I would love to help"
- "I am a perfect fit"
- "I am passionate about"
- Generic opening без привязки к задаче клиента
- Перечисление навыков без контекста"""


def get_company_kb() -> str:
    """Fetch company knowledge base from PostgreSQL."""
    conn = psycopg2.connect(os.environ["DATABASE_URL"])
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(
                "SELECT category, title, content FROM company_kb WHERE active = TRUE ORDER BY category"
            )
            rows = cur.fetchall()

        if not rows:
            return "Company knowledge base is empty. Add entries via load_company_kb.py"

        kb_text = ""
        for row in rows:
            kb_text += f"\n[{row['category'].upper()}] {row['title']}:\n{row['content']}\n"
        return kb_text
    finally:
        conn.close()


def generate_proposal(
    job: dict,
    client_research: dict,
    client_history: dict | None = None,
    language: str = "en",
) -> dict:
    """
    Generate a personalized proposal using Claude claude-sonnet-4-6.

    Returns:
        {
            "cover_letter": str,
            "clarifying_questions": [str, str],
            "recommended_rate": str,
            "language": str,
        }
    """
    company_kb = get_company_kb()

    # Build user prompt
    user_prompt = _build_user_prompt(job, client_research, client_history, company_kb, language)

    logger.info(f"Generating proposal for: {job.get('title', '')[:60]}")

    response = client.messages.create(
        model=MODEL,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )

    text = response.content[0].text

    # Parse structured output
    return _parse_proposal_response(text)


def _build_user_prompt(
    job: dict,
    client_research: dict,
    client_history: dict | None,
    company_kb: str,
    language: str,
) -> str:
    budget_str = ""
    if job.get("budget_hourly"):
        budget_str = f"${job['budget_hourly']}/hr"
    elif job.get("budget_fixed_min"):
        budget_str = f"${job.get('budget_fixed_min', 0)}–${job.get('budget_fixed_max', 0)} fixed"

    client_history_str = ""
    if client_history:
        client_history_str = f"""
ИСТОРИЯ КЛИЕНТА НА ПЛАТФОРМЕ:
- Общие траты: ${client_history.get('total_spent', 'N/A')}
- Средняя оценка: {client_history.get('avg_rating', 'N/A')}/5
- Всего проектов: {client_history.get('total_reviews', 'N/A')}
- Процент найма: {client_history.get('hire_rate', 'N/A')}%
- Последние проекты: {json.dumps(client_history.get('past_projects', [])[:3], ensure_ascii=False)}
"""

    lang_instruction = (
        "Язык: русский" if language == "ru"
        else "Language: English (professional, conversational — not corporate)"
    )

    return f"""ВАКАНСИЯ:
Платформа: {job.get('platform', 'upwork')}
Заголовок: {job.get('title', '')}
Описание:
{(job.get('description') or '')[:2000]}

Бюджет: {budget_str or 'не указан'}
Конкурентов (bidders): {job.get('bid_count', 0)}
Страна клиента: {job.get('client_country', 'N/A')}
Intelligence Score: {job.get('intelligence_score', 0):.2f}

ИССЛЕДОВАНИЕ КЛИЕНТА (Tavily):
{client_research.get('research_summary', 'Нет данных')}
{client_history_str}

НАШИ УСЛУГИ И КЕЙСЫ:
{company_kb[:3000]}

ЗАДАЧА:
{lang_instruction}

Напиши cover letter со структурой:
1. Первый абзац: покажи понимание КОНКРЕТНОЙ проблемы клиента (не generic).
   Используй данные из описания вакансии и исследования.
2. Второй абзац: 1–2 конкретных кейса из портфолио, прямо релевантных их задаче.
   Упомяни конкретную цифру/результат.
3. Третий абзац: предложи конкретный первый шаг (mini-audit, discovery call, пример анализа).
4. Заверши 2 экспертными вопросами, демонстрирующими понимание их бизнеса.

ОГРАНИЧЕНИЯ:
- 150–250 слов в cover letter
- Рекомендуй ставку исходя из бюджета клиента и сложности задачи

ФОРМАТ ОТВЕТА (строго JSON):
<cover_letter>
...текст cover letter...
</cover_letter>
<questions>
1. Первый вопрос?
2. Второй вопрос?
</questions>
<recommended_rate>
$XX/hr или $XXX fixed
</recommended_rate>"""


def _parse_proposal_response(text: str) -> dict:
    """Parse Claude's structured response."""
    import re

    cover_letter = ""
    cl_match = re.search(r"<cover_letter>(.*?)</cover_letter>", text, re.DOTALL)
    if cl_match:
        cover_letter = cl_match.group(1).strip()

    questions = []
    q_match = re.search(r"<questions>(.*?)</questions>", text, re.DOTALL)
    if q_match:
        q_text = q_match.group(1).strip()
        questions = [
            q.strip().lstrip("12.-) ")
            for q in q_text.split("\n")
            if q.strip() and q.strip()[0].isdigit() or q.strip()
        ][:2]

    rate = ""
    r_match = re.search(r"<recommended_rate>(.*?)</recommended_rate>", text, re.DOTALL)
    if r_match:
        rate = r_match.group(1).strip()

    if not cover_letter:
        # Fallback: use the whole text as cover letter
        cover_letter = text[:2000]
        logger.warning("Could not parse cover_letter tags, using raw text")

    word_count = len(cover_letter.split())

    return {
        "cover_letter": cover_letter,
        "clarifying_questions": questions,
        "recommended_rate": rate,
        "word_count": word_count,
        "quality_ok": 100 <= word_count <= 350,
    }


def save_proposal(job_id: str, proposal: dict, client_research: dict) -> str:
    """Save generated proposal to PostgreSQL."""
    conn = psycopg2.connect(os.environ["DATABASE_URL"])
    try:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO proposals (
                    job_id, cover_letter, clarifying_questions, recommended_rate,
                    client_research, status
                ) VALUES (%s, %s, %s, %s, %s, 'draft')
                RETURNING id
            """, [
                job_id,
                proposal["cover_letter"],
                proposal.get("clarifying_questions", []),
                proposal.get("recommended_rate"),
                json.dumps(client_research),
            ])
            proposal_id = cur.fetchone()[0]
            conn.commit()
            return str(proposal_id)
    finally:
        conn.close()
