"""
LLM core — wraps Anthropic claude-4.5-haiku for the AI Sales Agent.
Handles message formatting, summarization, and response generation.
"""
import structlog
from anthropic import AsyncAnthropic
from tenacity import retry, stop_after_attempt, wait_exponential

from src.config import get_settings
from src.agent.prompts import get_system_prompt, SUMMARIZATION_PROMPT

logger = structlog.get_logger(__name__)

settings = get_settings()


class LLMCore:
    """Thin wrapper over Anthropic API for the sales agent."""

    def __init__(self):
        self._client = AsyncAnthropic(api_key=settings.anthropic_api_key)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def generate_response(
        self,
        messages: list[dict],
        language: str = "ru",
        prompt_variant: str = "A",
    ) -> str:
        """
        Generate a sales agent response.
        messages: list of {"role": "user"|"assistant", "content": str}
        Returns the assistant text response.
        """
        system_prompt = get_system_prompt(language)
        if prompt_variant == "B":
            # Variant B: slightly more direct tone, for A/B testing
            system_prompt = system_prompt + "\n\nВАРИАНТ Б: будь чуть более прямым и конкретным в вопросах."

        logger.debug(
            "[AI_SALES_AGENT_LLM] Sending request to LLM",
            model=settings.llm_model,
            language=language,
            variant=prompt_variant,
            turn_count=len(messages),
        )

        response = await self._client.messages.create(
            model=settings.llm_model,
            system=system_prompt,
            messages=messages,
            max_tokens=512,
        )

        text = response.content[0].text
        logger.debug(
            "[AI_SALES_AGENT_LLM] Got response",
            response_length=len(text),
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
        )
        return text

    @retry(stop=stop_after_attempt(2), wait=wait_exponential(multiplier=1, min=2, max=8))
    async def summarize_conversation(self, messages: list[dict]) -> str:
        """
        Summarize a long conversation for context compression.
        Used when turn count exceeds LLM_MAX_TURNS.
        """
        conversation_text = "\n".join(
            f"{m['role'].upper()}: {m['content']}"
            for m in messages
        )
        prompt = SUMMARIZATION_PROMPT.format(conversation=conversation_text)

        response = await self._client.messages.create(
            model=settings.llm_model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
        )
        return response.content[0].text

    async def detect_language(self, text: str) -> str:
        """
        Detect language of user message — returns 'ru' or 'en'.
        Uses simple heuristics first, falls back to LLM if ambiguous.
        """
        # Fast heuristic: check for Cyrillic characters
        cyrillic_count = sum(1 for c in text if "\u0400" <= c <= "\u04ff")
        if cyrillic_count > len(text) * 0.3:
            return "ru"
        if cyrillic_count == 0 and len(text) > 10:
            return "en"

        # Ambiguous — use LLM
        response = await self._client.messages.create(
            model=settings.llm_model,
            messages=[{
                "role": "user",
                "content": f"Detect language. Reply with ONLY 'ru' or 'en'. Text: {text[:100]}"
            }],
            max_tokens=5,
        )
        result = response.content[0].text.strip().lower()
        return "ru" if "ru" in result else "en"
