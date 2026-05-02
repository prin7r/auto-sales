"""
BANT qualification logic.
Parses LLM responses to extract and score BANT signals.
"""
import re
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class BANTScores:
    """BANT qualification scores — each dimension 0 or 1."""
    budget_score: int = 0
    budget_raw: str = ""
    budget_usd: Optional[int] = None

    authority_score: int = 0
    authority_raw: str = ""
    is_decision_maker: Optional[bool] = None

    need_score: int = 0
    need_raw: str = ""
    pain_points: list[str] = field(default_factory=list)

    timeline_score: int = 0
    timeline_raw: str = ""
    timeline_months: Optional[int] = None

    @property
    def total(self) -> int:
        return self.budget_score + self.authority_score + self.need_score + self.timeline_score

    @property
    def is_qualified(self) -> bool:
        return self.total >= 3

    def to_dict(self) -> dict:
        return {
            "budget_score": self.budget_score,
            "budget_raw": self.budget_raw,
            "budget_usd": self.budget_usd,
            "authority_score": self.authority_score,
            "authority_raw": self.authority_raw,
            "is_decision_maker": self.is_decision_maker,
            "need_score": self.need_score,
            "need_raw": self.need_raw,
            "pain_points": self.pain_points,
            "timeline_score": self.timeline_score,
            "timeline_raw": self.timeline_raw,
            "timeline_months": self.timeline_months,
            "total": self.total,
            "is_qualified": self.is_qualified,
        }


# Budget parsing patterns
_RUB_PATTERNS = [
    (r"(\d[\d\s]*)\s*(?:млн|миллион)", lambda m: int(m.group(1).replace(" ", "")) * 1_000_000),
    (r"(\d[\d\s]*)\s*(?:тыс|тысяч|к\b)", lambda m: int(m.group(1).replace(" ", "")) * 1_000),
    (r"(\d[\d\s]+)\s*(?:руб|₽|рублей)?", lambda m: int(m.group(1).replace(" ", ""))),
]

_USD_PATTERNS = [
    (r"\$\s*(\d[\d,]*)\s*(?:k|K|thousand)?", lambda m: int(m.group(1).replace(",", "")) * (1000 if "k" in m.group(0).lower() else 1)),
    (r"(\d[\d,]*)\s*(?:k|K)?\s*(?:usd|dollars?|\$)", lambda m: int(m.group(1).replace(",", "")) * (1000 if "k" in m.group(0).lower() else 1)),
]

_RUB_TO_USD = 90  # approximate


def parse_budget_usd(text: str) -> Optional[int]:
    """Extract budget in USD from raw text. Returns None if not parseable."""
    text_lower = text.lower()

    for pattern, extractor in _USD_PATTERNS:
        m = re.search(pattern, text, re.IGNORECASE)
        if m:
            try:
                return extractor(m)
            except (ValueError, AttributeError):
                continue

    for pattern, extractor in _RUB_PATTERNS:
        m = re.search(pattern, text, re.IGNORECASE)
        if m:
            try:
                rub = extractor(m)
                return rub // _RUB_TO_USD
            except (ValueError, AttributeError):
                continue

    return None


def parse_timeline_months(text: str) -> Optional[int]:
    """Extract timeline in months from raw text."""
    text_lower = text.lower()

    # Direct month mentions
    m = re.search(r"(\d+)\s*(?:месяц|month|мес\.?)", text_lower)
    if m:
        return int(m.group(1))

    # Quarter / квартал
    if re.search(r"квартал|quarter|q[1-4]\b", text_lower):
        return 3

    # Urgent / срочно
    if re.search(r"срочно|сейчас|сегодня|urgent|now|asap|immediately", text_lower):
        return 1

    # Week / неделя
    m = re.search(r"(\d+)\s*(?:недель|неделю|week)", text_lower)
    if m:
        return max(1, int(m.group(1)) // 4)

    return None


class BANTExtractor:
    """
    Extracts BANT scores from conversation context.
    Called after each user message turn to update scores.
    """

    def __init__(self, min_budget_usd: int = 5000):
        self.min_budget_usd = min_budget_usd

    def update_from_message(self, scores: BANTScores, user_message: str, context: dict) -> BANTScores:
        """
        Update BANT scores based on new user message.
        context may contain keys: 'need_asked', 'authority_asked', 'budget_asked', 'timeline_asked'
        """
        msg_lower = user_message.lower()

        # --- NEED ---
        if not scores.need_score:
            pain_keywords = [
                "attribution", "аналитик", "analytic", "отчёт", "report",
                "бюджет", "budget", "roi", "конверс", "conversion",
                "данные", "data", "метрик", "metric", "дашборд", "dashboard",
                "считаем", "tracking", "трекинг", "не понимаем", "don't know",
                "непонятно", "unclear", "сложно", "hard", "проблем", "problem",
            ]
            matched_pains = [kw for kw in pain_keywords if kw in msg_lower]
            if matched_pains:
                scores.need_score = 1
                scores.need_raw = user_message[:200]
                scores.pain_points = matched_pains[:5]

        # --- AUTHORITY ---
        if not scores.authority_score:
            decision_yes = ["я решаю", "i decide", "моё решение", "my decision",
                            "да, я", "yes, i", "сам решаю", "i'm the", "cmo", "ceo",
                            "директор", "director", "руководитель", "head of", "vp "]
            decision_group = ["вместе", "together", "команда", "team", "согласовываем",
                              "we decide", "мы решаем", "коллегиально"]
            if any(kw in msg_lower for kw in decision_yes + decision_group):
                scores.authority_score = 1
                scores.authority_raw = user_message[:200]
                scores.is_decision_maker = any(kw in msg_lower for kw in decision_yes)

        # --- BUDGET ---
        if not scores.budget_score:
            budget_usd = parse_budget_usd(user_message)
            if budget_usd is not None:
                scores.budget_usd = budget_usd
                scores.budget_raw = user_message[:200]
                if budget_usd >= self.min_budget_usd:
                    scores.budget_score = 1

        # --- TIMELINE ---
        if not scores.timeline_score:
            months = parse_timeline_months(user_message)
            if months is not None:
                scores.timeline_months = months
                scores.timeline_raw = user_message[:200]
                if months <= 3:
                    scores.timeline_score = 1

        return scores
