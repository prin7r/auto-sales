#!/usr/bin/env python3
"""
AI Personalization Engine — Hiring Signal Tracker
Generates personalized 3-touch email sequences using Gemini 2.5 Flash.
Anchors each sequence to the specific job posting + company context.
"""

import json
import logging
import os
import time
from dataclasses import dataclass
from typing import Optional

import psycopg2
import psycopg2.extras
import requests
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [AI_PERSONALIZER] %(levelname)s %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
log = logging.getLogger(__name__)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
GEMINI_API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"


@dataclass
class PersonalizationContext:
    company_name: str
    job_title: str
    contact_first_name: str
    contact_job_title: str
    keyword_matched: str
    icp_score: float
    job_url: str
    language: str  # 'ru' or 'en'


def detect_language(company_name: str, domain: Optional[str]) -> str:
    """
    Simple heuristic: .ru domain or Cyrillic in company name → Russian.
    """
    if domain and domain.endswith(".ru"):
        return "ru"
    if any("\u0400" <= c <= "\u04FF" for c in company_name):
        return "ru"
    return "en"


SYSTEM_PROMPT_EN = """You are an expert B2B sales copywriter for a marketing analytics company.

Company background:
- We provide a marketing analytics platform for B2B companies
- Key value props: unified data from all marketing channels, attribution modeling, ROI dashboards
- Case studies: reduced marketing spend waste by 30-40% for similar companies
- Typical clients: B2B companies with 50-500 employees, 2+ marketing channels

Your task: Write a 3-touch cold email sequence triggered by a hiring signal.
The company is hiring for analytics/marketing operations — meaning they need our product NOW.

RULES:
- Touch 1 (Day 0): Short (3-4 sentences). Lead with the specific job posting insight. No pitch yet. Ask one question.
- Touch 2 (Day 4): Reference T1. Add ONE specific value stat relevant to their situation. CTA = 15-min call.
- Touch 3 (Day 9): "Breakup" tone. Low pressure. Leave door open.
- All emails: conversational, no buzzwords, no "I hope this email finds you well"
- Subject lines: specific, curiosity-based, max 8 words
- Sign as: [Your Name], [Company]

Output format (strict JSON, no markdown):
{
  "touch_1": {"subject": "...", "body": "..."},
  "touch_2": {"subject": "...", "body": "..."},
  "touch_3": {"subject": "...", "body": "..."}
}"""

SYSTEM_PROMPT_RU = """Ты — эксперт по B2B продажам в сфере маркетинговой аналитики.

О компании:
- Мы предоставляем платформу маркетинговой аналитики для B2B компаний
- Ключевые преимущества: единый источник данных из всех каналов, атрибуция, ROI-дашборды
- Кейсы: сократили нецелевые траты маркетинга на 30-40% у похожих компаний
- Целевые клиенты: B2B компании, 50-500 сотрудников, 2+ маркетинговых канала

Задача: написать 3-касания холодного письма, triggered by hiring signal.
Компания нанимает аналитика/маркетолога — значит им нужен наш продукт ПРЯМО СЕЙЧАС.

ПРАВИЛА:
- Касание 1 (День 0): Коротко (3-4 предложения). Начни с конкретного инсайта о найме. Без питча. Один вопрос в конце.
- Касание 2 (День 4): Ссылка на К1. Одна конкретная цифра пользы. CTA = звонок 15 минут.
- Касание 3 (День 9): Тон "последнее письмо". Без давления. Оставь дверь открытой.
- Все письма: разговорный стиль, без канцеляризма, без "надеюсь это письмо застанет вас в добром здравии"
- Темы писем: конкретные, вызывают любопытство, максимум 8 слов
- Подпись: [Имя], [Компания]

Формат вывода (строгий JSON, без markdown):
{
  "touch_1": {"subject": "...", "body": "..."},
  "touch_2": {"subject": "...", "body": "..."},
  "touch_3": {"subject": "...", "body": "..."}
}"""


def build_user_prompt(ctx: PersonalizationContext) -> str:
    if ctx.language == "ru":
        return f"""Компания: {ctx.company_name}
Вакансия, которую они открыли: {ctx.job_title}
Ключевое слово, которое её нашло: {ctx.keyword_matched}
Контакт: {ctx.contact_first_name}, {ctx.contact_job_title}
Ссылка на вакансию: {ctx.job_url}
ICP Score: {ctx.icp_score}/10

Напиши 3-касания email-последовательности на русском языке."""
    else:
        return f"""Company: {ctx.company_name}
Job they posted: {ctx.job_title}
Keyword that matched: {ctx.keyword_matched}
Contact: {ctx.contact_first_name}, {ctx.contact_job_title}
Job posting URL: {ctx.job_url}
ICP Score: {ctx.icp_score}/10

Write a 3-touch email sequence in English."""


def call_gemini(system_prompt: str, user_prompt: str) -> Optional[dict]:
    """Call Gemini 2.5 Flash and parse JSON response."""
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [{"text": f"{system_prompt}\n\n---\n\n{user_prompt}"}],
            }
        ],
        "generationConfig": {
            "responseMimeType": "application/json",
        },
    }
    headers = {"Content-Type": "application/json"}
    url = f"{GEMINI_API_URL}?key={GEMINI_API_KEY}"

    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        return json.loads(text)
    except (requests.RequestException, KeyError, json.JSONDecodeError) as e:
        log.error(f"Gemini API error: {e}")
        return None


def personalize_and_store() -> dict:
    """
    Find enriched contacts without AI sequences and generate personalization.
    """
    stats = {"attempted": 0, "generated": 0, "failed": 0}

    conn = psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB", "hiring_tracker"),
        user=os.getenv("POSTGRES_USER", "hiring_tracker"),
        password=os.getenv("POSTGRES_PASSWORD", "change_me"),
    )
    try:
        with conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                # Get contacts with no outreach sequence yet
                cur.execute(
                    """
                    SELECT c.id as contact_id, c.first_name, c.last_name,
                           c.email, c.job_title as contact_title,
                           c.company_domain,
                           jp.id as posting_id, jp.company_name,
                           jp.job_title, jp.keyword_matched, jp.icp_score,
                           jp.job_url
                    FROM contacts c
                    JOIN job_postings jp ON jp.id = c.job_posting_id
                    LEFT JOIN outreach_sequences os ON os.contact_id = c.id
                    WHERE os.id IS NULL
                      AND c.email IS NOT NULL
                    ORDER BY jp.icp_score DESC
                    LIMIT 30
                    """
                )
                rows = cur.fetchall()
                log.info(f"Found {len(rows)} contacts to personalize")

                for row in rows:
                    stats["attempted"] += 1

                    language = detect_language(
                        row["company_name"] or "",
                        row["company_domain"],
                    )
                    ctx = PersonalizationContext(
                        company_name=row["company_name"] or "",
                        job_title=row["job_title"] or "",
                        contact_first_name=row["first_name"] or "there",
                        contact_job_title=row["contact_title"] or "",
                        keyword_matched=row["keyword_matched"] or "",
                        icp_score=float(row["icp_score"] or 5),
                        job_url=row["job_url"] or "",
                        language=language,
                    )

                    log.info(
                        f"Personalizing for {ctx.company_name} / {ctx.contact_first_name} (lang={language})"
                    )
                    system_prompt = SYSTEM_PROMPT_RU if language == "ru" else SYSTEM_PROMPT_EN
                    user_prompt = build_user_prompt(ctx)
                    sequence = call_gemini(system_prompt, user_prompt)

                    if not sequence:
                        stats["failed"] += 1
                        continue

                    # Validate structure
                    required_keys = {"touch_1", "touch_2", "touch_3"}
                    if not required_keys.issubset(sequence.keys()):
                        log.warning(f"Gemini returned incomplete sequence: {sequence.keys()}")
                        stats["failed"] += 1
                        continue

                    cur.execute(
                        """
                        INSERT INTO outreach_sequences
                            (contact_id, job_posting_id, sequence_status,
                             ai_generated_subject, ai_generated_body_t1,
                             ai_generated_body_t2, ai_generated_body_t3)
                        VALUES
                            (%(contact_id)s, %(posting_id)s, 'pending',
                             %(subject)s, %(body_t1)s, %(body_t2)s, %(body_t3)s)
                        ON CONFLICT DO NOTHING
                        """,
                        {
                            "contact_id": row["contact_id"],
                            "posting_id": row["posting_id"],
                            "subject": sequence["touch_1"]["subject"],
                            "body_t1": sequence["touch_1"]["body"],
                            "body_t2": sequence["touch_2"]["body"],
                            "body_t3": sequence["touch_3"]["body"],
                        },
                    )
                    stats["generated"] += 1
                    log.info(
                        f"  Generated sequence. Subject: '{sequence['touch_1']['subject']}'"
                    )
                    time.sleep(1.0)  # Gemini rate limit

    finally:
        conn.close()

    log.info(f"Personalization complete: {stats}")
    return stats


if __name__ == "__main__":
    stats = personalize_and_store()
    print(json.dumps(stats, indent=2))
