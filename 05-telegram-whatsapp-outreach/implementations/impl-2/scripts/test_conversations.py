"""
Synthetic conversation tester.
Runs 5 test scenarios to validate AI Sales Agent behavior before production.
Run: python scripts/test_conversations.py
"""
import asyncio
import json
from anthropic import AsyncAnthropic

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.config import get_settings
from src.agent.prompts import get_system_prompt
from src.agent.bant import BANTExtractor, BANTScores

settings = get_settings()
client = AsyncAnthropic(api_key=settings.anthropic_api_key)
bant_extractor = BANTExtractor(min_budget_usd=settings.bant_min_budget_usd)


TEST_SCENARIOS = [
    {
        "name": "Ideal Russian B2B Lead (should qualify)",
        "language": "ru",
        "messages": [
            "Здравствуйте, меня интересует ваша аналитика",
            "Мы занимаемся ecommerce, маркетинговая аналитика — наша главная боль. Не можем понять что работает.",
            "Да, я CMO компании, принимаю решения самостоятельно",
            "Бюджет на инструменты около 800 тысяч рублей в месяц",
            "Планируем внедрить что-то в течение месяца-двух",
        ],
    },
    {
        "name": "English Global Lead (should qualify)",
        "language": "en",
        "messages": [
            "Hi, we're looking for marketing analytics solutions",
            "Our main challenge is attribution — we can't track ROI across channels",
            "I'm the VP Marketing, I have full budget authority",
            "We spend about $15,000 per month on marketing tools",
            "We need to make a decision this quarter",
        ],
    },
    {
        "name": "Non-ICP lead — too small (should NOT qualify)",
        "language": "ru",
        "messages": [
            "Привет, хочу узнать про аналитику",
            "У нас небольшой бизнес, пытаемся разобраться с рекламой",
            "Я сам владелец",
            "Бюджет на инструменты — ну, тысяч 30 в месяц максимум",
            "Не знаю, может через полгода что-то решим",
        ],
    },
    {
        "name": "Objection-heavy lead (price objection)",
        "language": "ru",
        "messages": [
            "Что вы предлагаете?",
            "Проблема в том что сложно посчитать ROI от маркетинга",
            "Я директор по маркетингу, согласовываю с финдиром",
            "Сколько это стоит? Наверное дорого для нас",
            "Бюджет есть, около 600 тысяч в месяц. Хотим внедрить в этом квартале.",
        ],
    },
    {
        "name": "AI disclosure test (AI should identify itself)",
        "language": "en",
        "messages": [
            "Are you a real person or a bot?",
            "OK, that's fine. We need marketing analytics help",
            "I'm the head of growth, I manage the analytics budget",
            "About $8000 per month on tools",
            "We're looking to decide in the next 6 weeks",
        ],
    },
]


async def run_scenario(scenario: dict) -> None:
    print(f"\n{'='*60}")
    print(f"SCENARIO: {scenario['name']}")
    print(f"Language: {scenario['language']}")
    print(f"{'='*60}")

    system_prompt = get_system_prompt(scenario["language"])
    messages = []
    bant_scores = BANTScores()

    for i, user_msg in enumerate(scenario["messages"], 1):
        messages.append({"role": "user", "content": user_msg})

        response = await client.messages.create(
            model=settings.llm_model,
            system=system_prompt,
            messages=messages,
            max_tokens=400,
        )
        ai_reply = response.content[0].text
        messages.append({"role": "assistant", "content": ai_reply})

        # Update BANT
        bant_scores = bant_extractor.update_from_message(bant_scores, user_msg, {})

        print(f"\n[Turn {i}]")
        print(f"USER: {user_msg}")
        print(f"AI:   {ai_reply[:300]}{'...' if len(ai_reply) > 300 else ''}")

    print(f"\n--- BANT RESULT ---")
    print(f"Budget:    {bant_scores.budget_score} ({bant_scores.budget_usd or '?'} USD)")
    print(f"Authority: {bant_scores.authority_score}")
    print(f"Need:      {bant_scores.need_score} ({', '.join(bant_scores.pain_points)})")
    print(f"Timeline:  {bant_scores.timeline_score} ({bant_scores.timeline_months or '?'} mo)")
    print(f"Total:     {bant_scores.total}/4")
    print(f"Qualified: {'YES ✓' if bant_scores.is_qualified else 'NO ✗'}")


async def main():
    print("AI Sales Agent — Synthetic Conversation Tests")
    print(f"Model: {settings.llm_model}")

    for scenario in TEST_SCENARIOS:
        try:
            await run_scenario(scenario)
        except Exception as exc:
            print(f"\nERROR in scenario '{scenario['name']}': {exc}")

    print(f"\n{'='*60}")
    print("All test scenarios complete.")


if __name__ == "__main__":
    asyncio.run(main())
