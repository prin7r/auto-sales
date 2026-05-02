"""
Conversation Manager — orchestrates the full message processing pipeline:
1. Load conversation context from Redis
2. Run BANT extraction on new user message
3. Generate LLM response
4. Persist to PostgreSQL
5. Trigger integrations on qualification/booking
"""
import structlog
from typing import Optional

from src.config import get_settings
from src.agent.llm import LLMCore
from src.agent.bant import BANTScores, BANTExtractor
from src.storage.redis_memory import RedisMemory
from src.storage.database import Database

logger = structlog.get_logger(__name__)
settings = get_settings()


class ConversationManager:
    """
    Central orchestrator for a single user conversation session.
    One instance per request (stateless, state is in Redis + Postgres).
    """

    def __init__(
        self,
        llm: LLMCore,
        memory: RedisMemory,
        db: Database,
        bant_extractor: BANTExtractor,
    ):
        self._llm = llm
        self._memory = memory
        self._db = db
        self._bant = bant_extractor

    async def handle_message(
        self,
        user_id: str,
        channel: str,
        text: str,
    ) -> tuple[str, bool]:
        """
        Process an incoming user message.
        Returns (response_text, is_newly_qualified).
        """
        # Load or create conversation state from Redis
        state = await self._memory.get_state(user_id, channel)

        # Check if conversation is paused for human takeover
        if state.get("human_takeover"):
            logger.info("[AI_SALES_AGENT_CONV] Conversation in human takeover mode, skipping AI", user_id=user_id)
            return "", False

        # Detect language from first user message if not already set
        if not state.get("language"):
            language = await self._llm.detect_language(text)
            state["language"] = language
        else:
            language = state["language"]

        # A/B prompt variant — assigned once at conversation start
        if not state.get("prompt_variant"):
            import random
            state["prompt_variant"] = "B" if random.randint(1, 100) <= settings.ab_test_percentage else "A"

        # Load message history
        messages = state.get("messages", [])

        # Append new user message
        messages.append({"role": "user", "content": text})

        # Summarize if too long
        if len(messages) > settings.llm_max_turns * 2:
            logger.info("[AI_SALES_AGENT_CONV] Summarizing long conversation", user_id=user_id, turns=len(messages))
            summary = await self._llm.summarize_conversation(messages[:-2])
            messages = [
                {"role": "user", "content": f"[Conversation summary so far]\n{summary}"},
                {"role": "assistant", "content": "Understood, continuing from where we left off."},
                messages[-1],  # keep last user message
            ]
            state["summarized"] = True

        # Generate LLM response
        response = await self._llm.generate_response(
            messages=messages,
            language=language,
            prompt_variant=state.get("prompt_variant", "A"),
        )

        # Append assistant response to history
        messages.append({"role": "assistant", "content": response})
        state["messages"] = messages
        state["turn_count"] = state.get("turn_count", 0) + 1

        # Update BANT scores
        bant_dict = state.get("bant", {})
        bant_scores = BANTScores(**{k: v for k, v in bant_dict.items() if k in BANTScores.__dataclass_fields__})
        updated_scores = self._bant.update_from_message(bant_scores, text, state)
        state["bant"] = updated_scores.to_dict()

        # Save updated state to Redis
        await self._memory.set_state(user_id, channel, state)

        # Persist to PostgreSQL
        conv_id = await self._db.upsert_conversation(
            user_id=user_id,
            channel=channel,
            language=language,
            prompt_variant=state["prompt_variant"],
        )
        if settings.log_conversations:
            await self._db.save_message(conv_id, "user", text, state["turn_count"])
            await self._db.save_message(conv_id, "assistant", response, state["turn_count"])

        # Check if newly qualified this turn
        was_qualified = bant_dict.get("is_qualified", False)
        is_qualified_now = updated_scores.is_qualified
        is_newly_qualified = is_qualified_now and not was_qualified

        if is_newly_qualified:
            logger.info(
                "[AI_SALES_AGENT_CONV] Lead newly qualified!",
                user_id=user_id,
                channel=channel,
                bant_total=updated_scores.total,
            )
            await self._db.update_conversation_status(conv_id, "qualified")
            await self._db.save_bant_scores(conv_id, updated_scores)

        return response, is_newly_qualified

    async def start_human_takeover(self, user_id: str, channel: str, rep_id: str) -> bool:
        """Mark conversation as paused for human takeover. Returns True if successful."""
        state = await self._memory.get_state(user_id, channel)
        if not state:
            return False
        state["human_takeover"] = True
        state["takeover_rep"] = rep_id
        await self._memory.set_state(user_id, channel, state)
        return True

    async def release_human_takeover(self, user_id: str, channel: str) -> bool:
        """Resume AI conversation after human takeover."""
        state = await self._memory.get_state(user_id, channel)
        if not state:
            return False
        state["human_takeover"] = False
        state.pop("takeover_rep", None)
        await self._memory.set_state(user_id, channel, state)
        return True

    async def get_bant_summary(self, user_id: str, channel: str) -> Optional[dict]:
        """Get current BANT scores for a conversation."""
        state = await self._memory.get_state(user_id, channel)
        if not state:
            return None
        return state.get("bant", {})
