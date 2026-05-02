"""
Telegram channel handler using Aiogram v3.
Handles incoming messages, admin commands, and webhook registration.
"""
import structlog
from aiogram import Bot, Dispatcher, Router
from aiogram.types import Message, Update
from aiogram.filters import Command
from aiogram.fsm.storage.memory import MemoryStorage

from src.config import get_settings
from src.agent.conversation import ConversationManager
from src.integrations.calcom import CalComClient
from src.integrations.kommo import KommoClient
from src.integrations.notifications import NotificationService

logger = structlog.get_logger(__name__)
settings = get_settings()

router = Router()


def _is_admin(user_id: int) -> bool:
    return user_id in settings.admin_ids_list


class TelegramChannel:
    """Aiogram v3 Telegram bot handler."""

    def __init__(
        self,
        conversation_manager: ConversationManager,
        calcom: CalComClient,
        kommo: KommoClient,
        notifications: NotificationService,
    ):
        self._conv = conversation_manager
        self._calcom = calcom
        self._kommo = kommo
        self._notify = notifications

        self._bot = Bot(token=settings.telegram_bot_token, parse_mode="HTML")
        self._dp = Dispatcher(storage=MemoryStorage())
        self._dp.include_router(router)

        # Pass self reference to handlers via router data
        router["channel"] = self

    async def process_update(self, update_data: dict) -> None:
        """Entry point: process a raw Telegram update dict."""
        update = Update.model_validate(update_data)
        await self._dp.feed_update(self._bot, update)

    async def set_webhook(self, base_url: str) -> bool:
        url = f"{base_url}/webhook/telegram"
        result = await self._bot.set_webhook(
            url=url,
            secret_token=settings.telegram_webhook_secret,
            drop_pending_updates=True,
        )
        logger.info("[AI_SALES_AGENT_TG] Webhook set", url=url, result=result)
        return result

    async def close(self) -> None:
        await self._bot.session.close()


# ---- Route handlers ---- #

@router.message(Command("start"))
async def cmd_start(message: Message) -> None:
    channel: TelegramChannel = message.bot.get("channel")
    if message.from_user.language_code and message.from_user.language_code.startswith("ru"):
        text = (
            "Привет! 👋 Я ИИ-ассистент компании по маркетинговой аналитике.\n\n"
            "Расскажите, какие маркетинговые задачи стоят перед вашей командой прямо сейчас?"
        )
    else:
        text = (
            "Hi there! 👋 I'm an AI assistant from a B2B marketing analytics company.\n\n"
            "What's the main marketing challenge your team is currently working on?"
        )
    await message.answer(text)


@router.message(Command("takeover"))
async def cmd_takeover(message: Message) -> None:
    """Admin: pause AI for a specific user."""
    if not _is_admin(message.from_user.id):
        return

    parts = message.text.split()
    if len(parts) < 2:
        await message.answer("Usage: /takeover {user_id}")
        return

    target_user_id = parts[1]
    channel: TelegramChannel = message.bot.get("channel")
    success = await channel._conv.start_human_takeover(target_user_id, "telegram", str(message.from_user.id))

    if success:
        await message.answer(f"✅ Takeover active for user {target_user_id}. AI is paused.")
        logger.info("[AI_SALES_AGENT_TG] Human takeover started", target=target_user_id, rep=message.from_user.id)
    else:
        await message.answer(f"❌ No active conversation found for user {target_user_id}")


@router.message(Command("release"))
async def cmd_release(message: Message) -> None:
    """Admin: resume AI for a specific user."""
    if not _is_admin(message.from_user.id):
        return

    parts = message.text.split()
    if len(parts) < 2:
        await message.answer("Usage: /release {user_id}")
        return

    target_user_id = parts[1]
    channel: TelegramChannel = message.bot.get("channel")
    success = await channel._conv.release_human_takeover(target_user_id, "telegram")

    if success:
        await message.answer(f"✅ AI resumed for user {target_user_id}")
    else:
        await message.answer(f"❌ No conversation found for user {target_user_id}")


@router.message(Command("bant"))
async def cmd_bant(message: Message) -> None:
    """Admin: show current BANT scores for a user."""
    if not _is_admin(message.from_user.id):
        return

    parts = message.text.split()
    if len(parts) < 2:
        await message.answer("Usage: /bant {user_id}")
        return

    target_user_id = parts[1]
    channel: TelegramChannel = message.bot.get("channel")
    scores = await channel._conv.get_bant_summary(target_user_id, "telegram")

    if not scores:
        await message.answer(f"No BANT data for user {target_user_id}")
        return

    text = (
        f"BANT for {target_user_id}:\n"
        f"Budget: {scores.get('budget_score', 0)} ({scores.get('budget_raw', '?')})\n"
        f"Authority: {scores.get('authority_score', 0)}\n"
        f"Need: {scores.get('need_score', 0)} ({', '.join(scores.get('pain_points', []))})\n"
        f"Timeline: {scores.get('timeline_score', 0)} ({scores.get('timeline_months', '?')} mo)\n"
        f"Total: {scores.get('total', 0)}/4 | Qualified: {scores.get('is_qualified', False)}"
    )
    await message.answer(text)


@router.message()
async def handle_message(message: Message) -> None:
    """Handle regular user messages — route to ConversationManager."""
    if not message.text:
        if message.from_user.language_code and message.from_user.language_code.startswith("ru"):
            await message.answer("Пожалуйста, отправьте текстовое сообщение.")
        else:
            await message.answer("Please send a text message.")
        return

    user_id = str(message.from_user.id)
    channel: TelegramChannel = message.bot.get("channel")

    try:
        response, is_newly_qualified = await channel._conv.handle_message(
            user_id=user_id,
            channel="telegram",
            text=message.text,
        )

        if not response:
            # Human takeover mode — silent
            return

        await message.answer(response)

        # If newly qualified, trigger integrations
        if is_newly_qualified:
            from src.agent.bant import BANTScores
            bant_dict = await channel._conv.get_bant_summary(user_id, "telegram")
            bant = BANTScores(**{k: v for k, v in bant_dict.items() if k in BANTScores.__dataclass_fields__})

            # Get Cal.com slots
            slots = await channel._calcom.get_available_slots()
            slots_msg = channel._calcom.format_slots_message(slots, "ru")

            # Create Kommo deal
            kommo_deal_id = await channel._kommo.create_qualified_deal(
                user_id=user_id,
                channel="telegram",
                first_name=message.from_user.first_name or "Unknown",
                last_name=message.from_user.last_name or "",
                bant=bant,
            )

            # Notify reps
            await channel._notify.send_qualified_lead_alert(
                user_id=user_id,
                channel="telegram",
                first_name=message.from_user.first_name or "User",
                bant=bant,
                kommo_deal_id=kommo_deal_id,
            )

            # Send booking slots to user
            await message.answer(slots_msg)

    except Exception as exc:
        logger.error("[AI_SALES_AGENT_TG] Error handling message", error=str(exc), user_id=user_id)
        await message.answer("Извините, произошла техническая ошибка. Попробуйте позже.")
