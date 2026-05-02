"""
Redis-backed conversation memory.
Per-user state stored as JSON with TTL.
Key format: agent:conv:{channel}:{user_id}
"""
import json
import structlog
import redis.asyncio as aioredis
from typing import Optional

from src.config import get_settings

logger = structlog.get_logger(__name__)
settings = get_settings()


class RedisMemory:
    """Manages per-user conversation state in Redis."""

    KEY_PREFIX = "agent:conv"

    def __init__(self, redis_url: Optional[str] = None):
        url = redis_url or settings.redis_url
        self._redis = aioredis.from_url(url, decode_responses=True)

    def _key(self, user_id: str, channel: str) -> str:
        return f"{self.KEY_PREFIX}:{channel}:{user_id}"

    async def get_state(self, user_id: str, channel: str) -> dict:
        """Load conversation state. Returns empty dict if not found."""
        key = self._key(user_id, channel)
        raw = await self._redis.get(key)
        if not raw:
            return {}
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            logger.error("[AI_SALES_AGENT_REDIS] Failed to parse state JSON", key=key)
            return {}

    async def set_state(self, user_id: str, channel: str, state: dict) -> None:
        """Save conversation state with TTL reset."""
        key = self._key(user_id, channel)
        await self._redis.setex(
            key,
            settings.redis_ttl_seconds,
            json.dumps(state, ensure_ascii=False),
        )

    async def delete_state(self, user_id: str, channel: str) -> None:
        """Delete conversation state (e.g. after booking complete)."""
        key = self._key(user_id, channel)
        await self._redis.delete(key)

    async def set_human_takeover(self, user_id: str, channel: str, rep_id: str) -> None:
        """Mark conversation as under human control."""
        state = await self.get_state(user_id, channel)
        state["human_takeover"] = True
        state["takeover_rep"] = rep_id
        await self.set_state(user_id, channel, state)

    async def clear_human_takeover(self, user_id: str, channel: str) -> None:
        """Remove human takeover flag, resume AI."""
        state = await self.get_state(user_id, channel)
        state.pop("human_takeover", None)
        state.pop("takeover_rep", None)
        await self.set_state(user_id, channel, state)

    async def ping(self) -> bool:
        """Health check."""
        try:
            return await self._redis.ping()
        except Exception:
            return False

    async def close(self) -> None:
        await self._redis.aclose()
