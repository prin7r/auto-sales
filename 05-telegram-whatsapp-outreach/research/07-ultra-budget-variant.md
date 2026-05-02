---
title: "Ultra-Budget Telegram/WhatsApp Channel — $0–50/mo"
date: 2026-04-16
scope: B2B marketing analytics company — Telegram/WhatsApp outreach
channel: 05 — Telegram/WhatsApp Outreach
based_on:
  - 01-tools-and-platforms.md
  - 02-libraries-and-code-tools.md
  - 03-automation-templates.md
  - 04-guides-and-methodologies.md
  - 05-architecture-variants.md
  - 06-comparison-and-selection.md
constraints:
  - budget: "$0–50/mo hard ceiling"
  - no_russian_llms: "YandexGPT and GigaChat excluded"
  - image_gen: "gpt-image-1, Flux Pro 2, Midjourney v7 only"
  - date: "April 2026"
---

# Ultra-Budget Telegram/WhatsApp Channel — $0–50/mo

**Context:** B2B marketing analytics company, Russia-primary (Telegram) + Global (WhatsApp).  
**Constraint:** Hard budget ceiling of $0–50/month total including hosting.  
**Goal:** Automated outreach with AI-powered BANT qualification, drip sequences, and booking — at near-zero infrastructure cost.

---

## Executive Summary

The standard recommended stacks in this research series cost $57–175/mo at minimum. This variant strips every paid SaaS component and replaces it with self-hosted open-source alternatives running on a single Hetzner CX11 instance (€4.51/mo ≈ $5/mo).

**What you get at $0–50/mo:**
- Telegram Bot API (Aiogram v3): free, 30 msg/s, 0.1 Stars for paid broadcasts
- Optional personal-account outreach: Pyrofork MTProto (free, with ban risk)
- WhatsApp: Meta Cloud API free tier (1,000 business-initiated conversations/month)
- CRM: Chatwoot self-hosted (free) or Bitrix24 cloud free tier (12 users)
- Drip sequences: built manually in Aiogram (replaces BotHelp $30/mo)
- Calendar booking: Cal.com self-hosted (free, replaces Cal.com $12/mo SaaS)
- Database: Supabase PostgreSQL free tier (500 MB, replaces paid Postgres)
- AI BANT qualification: Claude subscription via API (claude-haiku-4-5, ~$5–15/mo at low volume)
- Image generation (when needed): gpt-image-1, Flux Pro 2, or Midjourney v7

**Total monthly cost: ~$10–40/mo** depending on LLM usage volume.

---

## Part 1: Component-by-Component Breakdown

### 1.1 Telegram — Bot API (Free Tier)

**Library:** Aiogram v3 (Python 3.10+)  
**API:** Official Telegram Bot API  
**Cost:** Free  
**Rate limits:**
- 30 messages/second globally (free, no payment required)
- 20 messages/minute per group chat
- Paid broadcasts: up to 1,000 msg/s at 0.1 Telegram Stars/message (opt-in subscriber broadcasts only)
- Bot API 8.0 (Dec 2025): adaptive `retry_after` with `adaptive_retry` float field — Aiogram v3.27+ handles this automatically

**What Aiogram replaces:** BotHelp ($30–60/mo), SendPulse Bot ($10+/mo), any no-code bot builder.

**Drip sequence implementation in Aiogram (no BotHelp):**

```python
# scheduler.py — APScheduler-based drip runner
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram import Bot
from datetime import datetime, timedelta
import asyncio
import logging

logger = logging.getLogger(__name__)

DRIP_SEQUENCE = [
    {"delay_days": 0,  "template": "welcome"},
    {"delay_days": 3,  "template": "case_study"},
    {"delay_days": 7,  "template": "education"},
    {"delay_days": 14, "template": "soft_pitch"},
    {"delay_days": 21, "template": "breakup"},
]

async def schedule_drip(bot: Bot, scheduler: AsyncIOScheduler, chat_id: int, enrolled_at: datetime):
    for step in DRIP_SEQUENCE:
        send_at = enrolled_at + timedelta(days=step["delay_days"])
        if send_at > datetime.utcnow():
            scheduler.add_job(
                send_drip_message,
                "date",
                run_date=send_at,
                args=[bot, chat_id, step["template"]],
                id=f"drip_{chat_id}_{step['template']}",
                replace_existing=True,
            )

async def send_drip_message(bot: Bot, chat_id: int, template: str):
    text = TEMPLATES.get(template, "")
    if text:
        await bot.send_message(chat_id=chat_id, text=text, parse_mode="HTML")
        logger.info(f"[DRIP_SEQ] Sent template={template} to chat_id={chat_id}")
```

**FSM BANT qualification (replaces paid chatbot builders):**

```python
# bant.py — Finite State Machine qualification flow
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram import Router, Bot
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import Command

router = Router()

class BANTFlow(StatesGroup):
    budget    = State()
    authority = State()
    need      = State()
    timeline  = State()

BUDGET_KB = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="< $500/mo")],
    [KeyboardButton(text="$500–2,000/mo")],
    [KeyboardButton(text="> $2,000/mo")],
], resize_keyboard=True, one_time_keyboard=True)

@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    await message.answer(
        "Привет! Я помогу подобрать подходящее решение по аналитике.\n"
        "Какой примерный бюджет на маркетинговые инструменты?",
        reply_markup=BUDGET_KB,
    )
    await state.set_state(BANTFlow.budget)

@router.message(BANTFlow.budget)
async def process_budget(message: Message, state: FSMContext):
    await state.update_data(budget=message.text)
    await message.answer(
        "Вы принимаете решения о покупке инструментов для вашей команды?",
        reply_markup=ReplyKeyboardMarkup(keyboard=[
            [KeyboardButton(text="Да, я ЛПР")],
            [KeyboardButton(text="Нет, согласую с руководством")],
        ], resize_keyboard=True, one_time_keyboard=True),
    )
    await state.set_state(BANTFlow.authority)

@router.message(BANTFlow.authority)
async def process_authority(message: Message, state: FSMContext):
    await state.update_data(authority=message.text)
    await message.answer("Какая главная задача в аналитике сейчас?")
    await state.set_state(BANTFlow.need)

@router.message(BANTFlow.need)
async def process_need(message: Message, state: FSMContext):
    await state.update_data(need=message.text)
    await message.answer(
        "Когда планируете внедрение решения?",
        reply_markup=ReplyKeyboardMarkup(keyboard=[
            [KeyboardButton(text="В этом квартале")],
            [KeyboardButton(text="В следующем квартале")],
            [KeyboardButton(text="Пока изучаю")],
        ], resize_keyboard=True, one_time_keyboard=True),
    )
    await state.set_state(BANTFlow.timeline)

@router.message(BANTFlow.timeline)
async def process_timeline(message: Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    data["timeline"] = message.text
    score = compute_bant_score(data)

    await state.clear()

    if score >= 3:
        # Hot lead — notify sales rep
        await notify_sales_rep(bot, message.from_user, data, score)
        await message.answer(
            "Отлично! Давайте запланируем короткий звонок.\n"
            "Выберите удобное время: https://cal.example.com/demo"
        )
    else:
        # Warm lead — enroll in drip
        await enroll_drip(message.from_user.id)
        await message.answer(
            "Спасибо! Пришлю вам полезные материалы по аналитике."
        )

def compute_bant_score(data: dict) -> int:
    score = 0
    if "> $2,000" in data.get("budget", "") or "$500–2,000" in data.get("budget", ""):
        score += 1
    if "ЛПР" in data.get("authority", ""):
        score += 1
    if data.get("need"):
        score += 1
    if "этом квартале" in data.get("timeline", ""):
        score += 1
    return score
```

---

### 1.2 Personal Accounts: Pyrofork (MTProto) — With Ban Risk Warning

> **WARNING — READ BEFORE USING:**  
> Using personal Telegram accounts for automated outreach violates Telegram ToS Section 8.3.  
> Risk: account ban (temporary 24h–7d, or permanent).  
> Recommended safeguards: max 30–50 DMs/day per account, 7–14 day account warming, residential proxies, random delays 30–120s between messages, 100% message variation (no exact copy-paste).  
> **Never automate personal accounts at scale without explicit informed consent that this carries ban risk.**

**Library:** Pyrofork (active fork of archived Pyrogram)  
**URL:** https://github.com/Mayuri-Chan/pyrofork  
**Cost:** Free (open source)  
**Python version:** 3.10+  
**Use cases:** Scraping group members for lead lists, sending personalized cold DMs, monitoring keywords in groups.

**When to use Pyrofork vs Bot API:**

| Use Case | Bot API (Aiogram) | Pyrofork (MTProto) |
|----------|-------------------|-------------------|
| Inbound bot responses | Yes (recommended) | Not needed |
| Broadcast to bot subscribers | Yes (free, 30 msg/s) | Overkill |
| Cold DM to non-subscribers | No (impossible) | Yes (ban risk) |
| Group member scraping | No | Yes |
| Channel monitoring/forwarding | Limited | Yes |
| Account warming workflows | No | Yes |

**Safe cold DM template with Pyrofork:**

```python
# pyrofork_outreach.py — safe rate-limited personal-account DM
import asyncio
import random
from pyrogram import Client
from pyrogram.errors import FloodWait, UserPrivacyRestricted, PeerIdInvalid
import logging

logger = logging.getLogger(__name__)

app = Client(
    "sales_account",
    api_id=API_ID,         # from my.telegram.org
    api_hash=API_HASH,
    proxy={"scheme": "socks5", "hostname": PROXY_HOST, "port": PROXY_PORT},
)

MESSAGES = [
    "Добрый день, {name}! Вижу вы работаете в {industry}. "
    "Мы помогаем компаниям вашего профиля с маркетинговой аналитикой — "
    "могу прислать короткий кейс?",

    "{name}, привет. Занимаемся аналитикой для {industry}-компаний. "
    "Есть кейс по вашей нише — интересно было бы обсудить?",
]

async def send_dm_safe(username: str, name: str, industry: str):
    try:
        text = random.choice(MESSAGES).format(name=name, industry=industry)
        await app.send_message(username, text)
        logger.info(f"[PYROFORK_DM] Sent to {username}")
        # Random delay: 30–120 seconds between messages
        delay = random.randint(30, 120)
        await asyncio.sleep(delay)
    except FloodWait as e:
        logger.warning(f"[PYROFORK_DM] FloodWait {e.value}s for {username}")
        await asyncio.sleep(e.value + 5)
    except UserPrivacyRestricted:
        logger.info(f"[PYROFORK_DM] Privacy restricted: {username} — skip")
    except PeerIdInvalid:
        logger.info(f"[PYROFORK_DM] Invalid peer: {username} — skip")
    except Exception as e:
        logger.error(f"[PYROFORK_DM] Unexpected error for {username}: {e}")

async def run_campaign(leads: list[dict], daily_limit: int = 40):
    """Send max daily_limit DMs per day with safe delays."""
    async with app:
        for i, lead in enumerate(leads[:daily_limit]):
            await send_dm_safe(
                username=lead["username"],
                name=lead.get("first_name", ""),
                industry=lead.get("industry", "вашей сфере"),
            )
```

**Note on Telethon:** GitHub repo archived Feb 21, 2026; the active community fork continues at Codeberg (https://codeberg.org/Lonami/Telethon). Pyrofork is preferred as the primary active choice; use Telethon (Codeberg fork) only if you specifically need its data-collection or forwarding patterns.

---

### 1.3 WhatsApp — Meta Cloud API Free Tier

**API:** Meta WhatsApp Business Cloud API (direct, no BSP middleman)  
**Free tier (April 2026):** 1,000 business-initiated conversations/month  
**Per-message pricing (since July 2025):** charged per delivered template message; first 1,000 business-initiated conversations/month free.  
**Cost at low volume:** $0/mo (within free tier) — then ~$0.005–0.015/message depending on country  
**Library:** `pywa` (Python, ~800 stars) — official Cloud API wrapper

> **No BSP required.** Skip 360Dialog ($10+/mo), AiSensy ($10/mo), WATI ($49/mo). Register directly at business.facebook.com → WhatsApp → API Setup. Takes 1–3 hours.

**Setup checklist:**
1. Facebook Business Manager account (free)
2. Verify business (Facebook Business Verification — free, ~7–14 days)
3. Create WhatsApp Business App in Meta Developer portal
4. Get permanent token via System User (not page access token)
5. Submit message templates for approval (24–72h, free)
6. Configure webhook to your VPS endpoint

**pywa quick integration:**

```python
# whatsapp_handler.py
from pywa import WhatsApp
from pywa.types import Message, CallbackButton
import logging

logger = logging.getLogger(__name__)

wa = WhatsApp(
    phone_id="YOUR_PHONE_NUMBER_ID",
    token="YOUR_PERMANENT_TOKEN",
    server=app,           # FastAPI/Flask app for webhook
    verify_token="SECRET",
)

@wa.on_message()
async def handle_inbound(client: WhatsApp, msg: Message):
    logger.info(f"[WA_INBOUND] From={msg.from_user.wa_id} Text={msg.text}")
    # Route to same BANT qualification logic as Telegram
    await route_to_bant(channel="whatsapp", user_id=msg.from_user.wa_id, text=msg.text)

async def send_wa_template(to: str, template_name: str, params: list[str]):
    """Send approved template message — counts against free 1000/mo."""
    await wa.send_template(
        to=to,
        template=template_name,
        language="ru",
        components=[{"type": "body", "parameters": [{"type": "text", "text": p} for p in params]}],
    )
    logger.info(f"[WA_OUTBOUND] Template={template_name} sent to {to}")
```

**Template message approval tips:**
- Templates must be pre-approved by Meta (24–72h)
- Avoid promotional language in first template — use informational framing
- One approved template: "Здравствуйте, {name}! Спасибо за интерес к нашей аналитике. Можем ли мы рассказать подробнее?"
- Marketing category templates (0.1–0.15¢/message) vs utility templates (0.05¢/message) — use utility where possible

---

### 1.4 CRM — Chatwoot Self-Hosted (Free) or Bitrix24 Free Tier

**Option A: Chatwoot self-hosted**  
**URL:** https://github.com/chatwoot/chatwoot  
**Stars:** 22k+ (April 2026)  
**Cost:** Free (open source); hosted on same CX11 VPS  
**What it covers:** unified inbox for Telegram (via bot webhook), WhatsApp, email; lead assignment; conversation labels; basic pipeline; team chat; API for external integrations  
**Setup time:** ~2 hours with Docker Compose

**Option B: Bitrix24 free tier**  
**URL:** https://www.bitrix24.com  
**Free tier (2026):** 12 users, unlimited contacts, CRM pipeline, basic automation, Telegram/WhatsApp integration via Bitrix24 Open Channels  
**Cost:** $0/mo  
**Tradeoff:** Less customizable than Chatwoot; hosted by Bitrix24 (Russian company, GDPR considerations for global); built-in telephony and calendar

**Recommendation:** Chatwoot self-hosted for full control and no vendor lock-in. Bitrix24 free tier if team prefers no-code setup and is Russia-only.

**Chatwoot Docker Compose (minimal):**

```yaml
# docker-compose.yml (Chatwoot on CX11 alongside the bot)
version: "3"
services:
  chatwoot_rails:
    image: chatwoot/chatwoot:latest
    depends_on:
      - postgres
      - redis
    environment:
      RAILS_ENV: production
      SECRET_KEY_BASE: ${SECRET_KEY_BASE}
      POSTGRES_HOST: postgres
      REDIS_URL: redis://redis:6379
      FRONTEND_URL: https://crm.yourdomain.com
    ports:
      - "3000:3000"

  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: chatwoot
      POSTGRES_USER: chatwoot
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

**Chatwoot Telegram integration:**
- Use Chatwoot's built-in Telegram agent bot (Settings → Inboxes → Telegram)
- Connects via Bot API — every inbound Telegram message creates a conversation in Chatwoot inbox
- Agents reply from Chatwoot UI; messages sent back via bot
- BANT-qualified leads tagged automatically via Chatwoot API from the bot

```python
# chatwoot_api.py — create/update contact and conversation
import httpx
import logging

logger = logging.getLogger(__name__)

CHATWOOT_URL = "https://crm.yourdomain.com"
CHATWOOT_TOKEN = "YOUR_API_TOKEN"  # from Chatwoot Settings → API

async def upsert_contact(telegram_id: int, name: str, phone: str = None) -> dict:
    async with httpx.AsyncClient() as client:
        r = await client.post(
            f"{CHATWOOT_URL}/api/v1/accounts/1/contacts",
            headers={"api_access_token": CHATWOOT_TOKEN},
            json={
                "name": name,
                "identifier": str(telegram_id),
                "additional_attributes": {"telegram_id": telegram_id},
            },
        )
        logger.info(f"[CHATWOOT_API] Upsert contact tg_id={telegram_id} status={r.status_code}")
        return r.json()

async def label_conversation(conversation_id: int, labels: list[str]):
    async with httpx.AsyncClient() as client:
        r = await client.post(
            f"{CHATWOOT_URL}/api/v1/accounts/1/conversations/{conversation_id}/labels",
            headers={"api_access_token": CHATWOOT_TOKEN},
            json={"labels": labels},
        )
        logger.info(f"[CHATWOOT_API] Label conv={conversation_id} labels={labels} status={r.status_code}")
```

---

### 1.5 AI BANT Qualification — Claude (Anthropic) Subscription

**Model:** claude-haiku-4-5 (cheapest Anthropic model as of April 2026)  
**Cost at low volume:** $5–15/mo for 500–2,000 qualification conversations  
**Alternative:** gemini-2.5-flash (Google) — similar capability, comparable pricing  
**Excluded:** YandexGPT, GigaChat (per constraint)  
**Excluded:** Any model from 2023–2024 vintage (gpt-4-turbo, gpt-3.5, etc.)

> **Key rule:** Do NOT pass `max_tokens` or `temperature` to LLM calls unless specifically required. Use model defaults.

**AI qualification layer (wraps Aiogram FSM for open-ended conversations):**

```python
# ai_qualifier.py — Claude-powered open qualification
import anthropic
import logging

logger = logging.getLogger(__name__)

client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env

SYSTEM_PROMPT = """
Ты — ИИ-ассистент компании по маркетинговой аналитике. Твоя задача: 
квалифицировать входящие лиды по методологии BANT.

Правила:
- Веди естественный диалог, не анкету
- Задавай один вопрос за раз
- Если собеседник уклоняется — мягко возвращай к теме
- Когда собран Budget, Authority, Need, Timeline — верни JSON с результатом
- Если явно не ICP (бюджет < $500, нет полномочий, нет потребности) — вежливо завершай
- Отвечай на языке собеседника (русский или английский)
- Никогда не называй конкретные цены — говори "обсудим детали с менеджером"
- Если спросят, ИИ ли ты — отвечай честно: да

Формат завершения квалификации:
{"qualified": true/false, "budget": "...", "authority": "...", "need": "...", "timeline": "..."}
"""

async def qualify_with_ai(conversation_history: list[dict], new_message: str) -> str:
    """
    conversation_history: [{"role": "user"/"assistant", "content": "..."}]
    Returns assistant reply text.
    """
    messages = conversation_history + [{"role": "user", "content": new_message}]
    response = client.messages.create(
        model="claude-haiku-4-5",
        system=SYSTEM_PROMPT,
        messages=messages,
    )
    reply = response.content[0].text
    logger.info(
        f"[AI_BANT] input_tokens={response.usage.input_tokens} "
        f"output_tokens={response.usage.output_tokens} "
        f"reply_preview={reply[:80]!r}"
    )
    return reply
```

**Cost control:** Use AI only for replies after initial /start; FSM handles structured button flows. AI kicks in only for open-text responses. Cap per-conversation turns at 8 — after turn 8, gracefully route to human.

---

### 1.6 Calendar Booking — Cal.com Self-Hosted (Free)

**URL:** https://github.com/calcom/cal.com  
**Cost:** Free (self-hosted on same VPS or Hetzner CX11)  
**Alternative:** Cal.com free cloud tier (limited features but zero hosting overhead)  
**Setup time:** ~3 hours with Docker  
**Features needed:** Single event type (30-min demo), availability rules, confirmation emails, Chatwoot/CRM webhook on booking

**Cal.com Docker minimal setup:**

```bash
# On CX11 VPS
git clone https://github.com/calcom/cal.com.git
cd cal.com
cp .env.example .env
# Edit .env: DATABASE_URL (Supabase), NEXTAUTH_SECRET, NEXTAUTH_URL
docker compose up -d
```

**Booking link integration in bot:**

```python
# In BANT flow — after hot lead identified
CAL_BOOKING_URL = "https://cal.yourdomain.com/team/demo"

async def send_booking_link(bot: Bot, chat_id: int, lead_name: str):
    await bot.send_message(
        chat_id=chat_id,
        text=(
            f"Отлично, {lead_name}! Предлагаю запланировать короткую демонстрацию — 30 минут.\n\n"
            f"Выберите удобное время: {CAL_BOOKING_URL}\n\n"
            "После бронирования вы получите подтверждение на email."
        ),
    )
    logger.info(f"[BOOKING_SENT] Booking link sent to chat_id={chat_id}")
```

---

### 1.7 Database — Supabase PostgreSQL Free Tier

**URL:** https://supabase.com  
**Free tier (April 2026):** 500 MB storage, 2 projects, unlimited API requests, 50,000 monthly active users  
**Cost:** $0/mo  
**Use:** Store leads, BANT scores, conversation state, drip enrollment status, booking records

**Schema (minimal):**

```sql
-- leads table
CREATE TABLE leads (
    id              SERIAL PRIMARY KEY,
    channel         TEXT NOT NULL,          -- 'telegram' | 'whatsapp'
    external_id     TEXT NOT NULL UNIQUE,   -- telegram chat_id or wa_id
    name            TEXT,
    username        TEXT,
    company         TEXT,
    bant_score      INTEGER DEFAULT 0,
    bant_budget     TEXT,
    bant_authority  TEXT,
    bant_need       TEXT,
    bant_timeline   TEXT,
    status          TEXT DEFAULT 'new',     -- new | nurturing | qualified | booked | closed
    drip_step       INTEGER DEFAULT 0,
    drip_enrolled_at TIMESTAMPTZ,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

-- conversation_history table (for AI context)
CREATE TABLE conversation_history (
    id          SERIAL PRIMARY KEY,
    lead_id     INTEGER REFERENCES leads(id),
    role        TEXT NOT NULL,              -- 'user' | 'assistant'
    content     TEXT NOT NULL,
    turn_number INTEGER NOT NULL,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

-- drip_log table
CREATE TABLE drip_log (
    id          SERIAL PRIMARY KEY,
    lead_id     INTEGER REFERENCES leads(id),
    template    TEXT NOT NULL,
    sent_at     TIMESTAMPTZ DEFAULT NOW(),
    status      TEXT DEFAULT 'sent'        -- sent | bounced | replied
);
```

---

### 1.8 Image Generation (When Needed)

For content creation (channel posts, carousels, infographics for drip sequences):

| Tool | Pricing (April 2026) | Quality | Use Case |
|------|---------------------|---------|----------|
| **gpt-image-1** | $0.02–0.08/image (size-based) | High | Quick graphics, infographics |
| **Flux Pro 2** | ~$0.05/image via API (fal.ai / Replicate) | Very High | Hero images, campaign visuals |
| **Midjourney v7** | $10/mo basic (25 fast images) | Highest | Brand-quality visuals |

**At ultra-budget:** Use gpt-image-1 sparingly for infographics (≈ 5–10 images/mo = $0.10–0.80). Skip Midjourney unless already subscribed. Flux Pro 2 via Replicate for occasional high-quality visuals ($0.05/image, pay-as-you-go).

---

## Part 2: Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                          LEAD SOURCES                                │
│   Telegram channel posts  |  WhatsApp links  |  Referrals/inbound   │
└────────────────┬───────────────────┬─────────────────────────────────┘
                 │                   │
    ┌────────────▼────────┐  ┌───────▼──────────────┐
    │  Aiogram v3 Bot     │  │  Meta Cloud API       │
    │  (Telegram Bot API) │  │  WhatsApp free tier   │
    │  Free — 30 msg/s    │  │  1,000 convos/mo free │
    │                     │  │  pywa library         │
    └────────────┬────────┘  └───────┬──────────────┘
                 │                   │
                 └─────────┬─────────┘
                           │
              ┌────────────▼────────────────┐
              │      Message Router          │
              │  (FastAPI on CX11 VPS)       │
              │                              │
              │  1. Check DB: existing lead? │
              │  2. Route: FSM or AI mode    │
              │  3. Log to Supabase          │
              └────────────┬────────────────┘
                           │
          ┌────────────────┼────────────────────┐
          │                │                    │
 ┌────────▼──────┐  ┌──────▼─────────┐  ┌──────▼──────────┐
 │  FSM BANT     │  │  AI Qualifier   │  │  Drip Scheduler │
 │  (Aiogram)    │  │  claude-haiku   │  │  (APScheduler)  │
 │  Structured   │  │  -4-5 / gemini  │  │  Day 0/3/7/14/21│
 │  button flows │  │  -2.5-flash     │  │  APScheduler    │
 └────────┬──────┘  └──────┬─────────┘  └──────┬──────────┘
          │                │                    │
          └────────────────┼────────────────────┘
                           │
              ┌────────────▼────────────────┐
              │      Supabase PostgreSQL     │
              │      (free tier — 500 MB)    │
              │      leads / history / drip  │
              └────────────┬────────────────┘
                           │
          ┌────────────────┼─────────────────────┐
          │                │                     │
 ┌────────▼──────┐  ┌──────▼──────────┐  ┌──────▼──────────┐
 │  Chatwoot     │  │  Cal.com        │  │  Rep Alert      │
 │  Self-hosted  │  │  Self-hosted    │  │  (Telegram msg  │
 │  CRM/inbox    │  │  Booking        │  │   to sales ch.) │
 │  Free OSS     │  │  Free OSS       │  │  Free           │
 └───────────────┘  └─────────────────┘  └─────────────────┘

                  OPTIONAL: Pyrofork MTProto
                  ┌─────────────────────────┐
                  │  Personal account DMs    │
                  │  (cold outreach, ban     │
                  │   risk — use carefully)  │
                  │  Pyrofork — free OSS     │
                  └─────────────────────────┘
```

---

## Part 3: Hosting — Hetzner CX11

**Server:** Hetzner Cloud CX11  
**Specs:** 2 vCPU (shared), 2 GB RAM, 40 GB SSD, 20 TB traffic  
**Cost:** €4.51/mo ≈ $5/mo  
**Location:** Nuremberg or Helsinki (low latency to Russia and Europe)

**What runs on CX11:**
- FastAPI app (message router + webhook handler)
- Aiogram v3 bot (webhook mode, not polling — lower resource usage)
- APScheduler (drip job runner, embedded in FastAPI process)
- Chatwoot (Docker Compose — ~600 MB RAM)
- Cal.com (Docker Compose — ~400 MB RAM)
- Redis (for Aiogram FSM storage — ~50 MB RAM)
- Nginx (reverse proxy + SSL via Let's Encrypt — free)

**RAM allocation check (2 GB total):**

| Service | RAM estimate |
|---------|-------------|
| FastAPI + Aiogram + APScheduler | ~150 MB |
| Chatwoot Rails | ~400 MB |
| Chatwoot Sidekiq | ~200 MB |
| Cal.com Next.js | ~300 MB |
| Redis | ~50 MB |
| PostgreSQL (local for Chatwoot only) | ~150 MB |
| Nginx | ~20 MB |
| OS + overhead | ~200 MB |
| **Total** | **~1,470 MB** |

> Supabase handles the bot's lead/conversation data (free tier). Local PostgreSQL on CX11 is only for Chatwoot's internal data.

**CX11 is tight but viable.** If RAM pressure appears, upgrade to CX21 (4 GB, €8.90/mo) — still under $50 total budget.

**Deploy script (bare minimum):**

```bash
#!/bin/bash
# deploy.sh — run on fresh Hetzner CX11 (Ubuntu 24.04)
set -euo pipefail

# System deps
apt-get update && apt-get install -y docker.io docker-compose-v2 nginx certbot python3-certbot-nginx ufw

# Firewall
ufw allow 22 && ufw allow 80 && ufw allow 443 && ufw --force enable

# Clone bot repo
git clone https://github.com/yourorg/sales-bot.git /opt/sales-bot
cd /opt/sales-bot

# Python env
apt-get install -y python3.12 python3.12-venv
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt

# Start services
docker compose -f docker/chatwoot.yml up -d
docker compose -f docker/calcom.yml up -d

# Nginx config + SSL
certbot --nginx -d bot.yourdomain.com -d crm.yourdomain.com -d cal.yourdomain.com --non-interactive --agree-tos -m admin@yourdomain.com

# Bot as systemd service
cp ops/sales-bot.service /etc/systemd/system/
systemctl daemon-reload && systemctl enable sales-bot && systemctl start sales-bot

echo "Deploy complete."
```

---

## Part 4: Total Cost Breakdown

### Monthly Cost Table

| Component | Tool | Cost/mo |
|-----------|------|---------|
| VPS hosting | Hetzner CX11 | €4.51 (~$5) |
| Telegram Bot API | Free (Aiogram v3) | $0 |
| WhatsApp Cloud API | Meta free tier (1,000 convos) | $0 |
| CRM / inbox | Chatwoot self-hosted | $0 |
| Calendar booking | Cal.com self-hosted | $0 |
| Database | Supabase free tier | $0 |
| AI qualification | claude-haiku-4-5 API | $5–15 |
| Image generation | gpt-image-1 (5–10 imgs) | $0.10–0.80 |
| Domain (optional) | Namecheap or Cloudflare | $1–2 |
| Redis FSM | Included in VPS (self-hosted) | $0 |
| Drip sequences | Built in Aiogram (no BotHelp) | $0 |
| **TOTAL** | | **$11–23/mo** |

### What Is NOT Used (and Why)

| Tool | Cost Avoided | Replaced By |
|------|-------------|-------------|
| BotHelp | $30–60/mo | Aiogram FSM + APScheduler (hand-coded) |
| Kommo (amoCRM) | $75/mo | Chatwoot self-hosted or Bitrix24 free |
| Wazzup | $20–40/mo | Meta Cloud API direct integration |
| Cal.com SaaS | $12/mo | Cal.com self-hosted |
| Redis (Upstash) | $10/mo | Redis on VPS (included) |
| Dedicated Postgres | $10–25/mo | Supabase free tier |
| YandexGPT / GigaChat | N/A | Excluded per constraint |
| BSP (AiSensy, WATI) | $10–49/mo | Meta Cloud API direct |

**Savings vs. Selection #1 (Russia CRM Stack):** $125–175/mo → $11–23/mo = **$102–152/mo saved**.  
**Savings vs. Selection #2 (AI Sales Agent):** $57–127/mo → $11–23/mo = **$34–104/mo saved**.

---

## Part 5: Capability Comparison — Ultra-Budget vs. Paid Stacks

| Capability | Ultra-Budget ($11–23/mo) | Russia CRM Stack ($125–175/mo) | AI Sales Agent ($57–127/mo) |
|-----------|--------------------------|-------------------------------|------------------------------|
| Bot inbound responses | Yes (Aiogram FSM) | Yes (BotHelp) | Yes (Aiogram + LLM) |
| Drip sequences (5-step) | Yes (APScheduler) | Yes (BotHelp) | Yes (APScheduler) |
| AI BANT qualification | Yes (claude-haiku-4-5) | Partial (Kommo Salesbot) | Yes (claude-haiku-4-5) |
| WhatsApp integration | Yes (Meta Cloud API) | Yes (Wazzup) | Yes (Meta Cloud API) |
| CRM pipeline | Basic (Chatwoot) | Full (Kommo) | Partial (API calls) |
| Personal account DMs | Yes (Pyrofork — risk) | Yes (Wazzup) | No |
| Cal.com booking | Yes (self-hosted) | No (manual) | Yes (SaaS) |
| Analytics dashboard | Basic (Chatwoot) | Full (Kommo) | Manual queries |
| Setup complexity | Medium-High | Low (no-code) | Medium |
| Setup time | 2–3 weeks | 1 week | 3–4 weeks |
| Ban risk (personal accts) | High (Pyrofork) | Medium (Wazzup) | Low |
| Maintenance burden | Medium | Low | Low |

**Key limitation:** Ultra-budget requires developer time to set up and maintain. It replaces SaaS products with code and self-hosted services. If no developer is available, use Bitrix24 free tier + Meta Cloud API direct (still ~$5–10/mo) with reduced features.

---

## Part 6: Implementation Roadmap

### Week 1 — Infrastructure + Telegram Bot

**Day 1–2: Server setup**
- Provision Hetzner CX11 (Ubuntu 24.04)
- Install Docker, Nginx, Python 3.12
- Configure UFW firewall, Let's Encrypt SSL
- Set up domain DNS (3 subdomains: bot, crm, cal)

**Day 3–4: Supabase + Redis**
- Create Supabase project; run schema migrations
- Start Redis container on VPS
- Test connection from bot code

**Day 5–7: Aiogram bot + BANT FSM**
- BotFather → create bot → get token
- Implement: /start → BANT FSM → score → route to drip or booking
- Implement: drip scheduler (APScheduler, 5-step sequence)
- Deploy as systemd service with webhook mode
- Test with 5 synthetic leads end-to-end

---

### Week 2 — WhatsApp + AI Layer

**Day 8–10: Meta Cloud API setup**
- Create Facebook Business Manager, verify business
- Create WhatsApp Business App, get permanent token
- Submit 2 message templates for approval (24–72h wait)
- Implement pywa webhook handler in FastAPI

**Day 11–12: Claude BANT integration**
- Integrate anthropic SDK; implement `qualify_with_ai()`
- Route open-text messages (non-button responses) to AI
- Implement conversation history storage in Supabase
- Set turn limit (8 turns → human handoff)

**Day 13–14: End-to-end test**
- Run 20 synthetic conversations across Telegram and WhatsApp
- Verify: hot lead → Chatwoot alert + booking link; warm lead → drip enrolled
- Fix issues; deploy

---

### Week 3 — CRM + Booking + Rep Workflow

**Day 15–17: Chatwoot**
- Deploy Chatwoot via Docker Compose on CX11
- Connect Telegram inbox (bot webhook)
- Connect WhatsApp inbox (via pywa or Chatwoot's native WA integration)
- Create pipeline labels: New / BANT Qualified / Demo Booked / Closed

**Day 18–19: Cal.com**
- Deploy Cal.com self-hosted or configure free cloud tier
- Create "30-min Demo" event type with availability rules
- Set up confirmation email template
- Configure booking webhook → update Supabase lead status

**Day 20–21: Rep notification workflow**
- On BANT score ≥ 3: send structured Telegram message to sales channel:
  ```
  🎯 HOT LEAD
  Name: {name}
  Company: {company}
  Budget: {budget}
  Need: {need}
  Timeline: {timeline}
  Booking: {cal_link}
  Chatwoot: {chatwoot_link}
  ```
- Test with real team

---

### Week 4+ — Optimization

- A/B test 2 BANT system prompts (200 leads each)
- Monitor drip open rates via Chatwoot reports
- Monitor WhatsApp template delivery rates in Meta Business Manager
- Add Pyrofork cold outreach module if team accepts ban risk (optional)
- Scale: if conversations exceed 1,000/mo on WhatsApp → review per-message costs; consider upgrading to CX21 if RAM pressure appears

---

## Part 7: Risk Register

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| Telegram bot rate limit hit (30 msg/s) | Low | Low | Unlikely at early stage; add queue if needed |
| WhatsApp template rejected | Medium | Medium | Submit 2+ template variants; use conservative informational framing |
| WhatsApp free 1,000 convos/mo exceeded | Low | Low | ~$5–15 overage at B2B volumes; acceptable |
| Supabase 500 MB limit hit | Low | Low | ~50,000 leads before limit; upgrade to Pro ($25/mo) if needed |
| Pyrofork personal account banned | High (if misused) | High | Hard daily limit 30–50 DMs; 7-day account warming; never run without delay |
| CX11 RAM exhaustion | Medium | Medium | Disable Chatwoot or Cal.com temporarily; upgrade to CX21 (€8.90/mo) |
| Chatwoot self-hosted maintenance | Medium | Low | Docker Compose makes updates 1 command: `docker compose pull && docker compose up -d` |
| Meta Business Verification delayed | Medium | High | Start Meta BV process Week 1; it takes 7–14 days |
| LLM cost spike (many long conversations) | Low | Medium | Cap at 8 turns/conversation; monitor Anthropic dashboard weekly |
| YandexGPT/GigaChat — do not use | — | — | Excluded per constraint; only claude-haiku-4-5 or gemini-2.5-flash |

---

## Part 8: Quick Reference — Stack Summary

| Layer | Tool | Version/Status | Cost |
|-------|------|----------------|------|
| Hosting | Hetzner CX11 | Ubuntu 24.04 | €4.51/mo |
| Telegram Bot | Aiogram v3 | v3.27+ (Apr 2026) | Free |
| Personal TG (optional) | Pyrofork | Active fork of archived Pyrogram | Free + ban risk |
| WhatsApp | Meta Cloud API + pywa | Direct (no BSP) | Free tier 1K/mo |
| AI Qualifier | claude-haiku-4-5 | April 2026 | ~$0.25/1M tokens |
| Alt AI Qualifier | gemini-2.5-flash | April 2026 | ~$0.15/1M tokens |
| CRM | Chatwoot self-hosted | Latest Docker | Free |
| Alt CRM | Bitrix24 free tier | 12 users | Free |
| Database | Supabase PostgreSQL | Free tier 500 MB | Free |
| Booking | Cal.com self-hosted | Latest Docker | Free |
| Drip sequences | Aiogram + APScheduler | Built-in | Free |
| FSM storage | Redis (self-hosted) | Redis 7 Alpine | Free |
| Image gen | gpt-image-1 | April 2026 | $0.02–0.08/img |
| Image gen alt | Flux Pro 2 (Replicate) | April 2026 | ~$0.05/img |
| Image gen alt | Midjourney v7 | Basic $10/mo | $10/mo (optional) |
| Reverse proxy | Nginx + Let's Encrypt | Free | Free |
| **Excluded** | YandexGPT | — | Not used |
| **Excluded** | GigaChat | — | Not used |
| **Excluded** | Kommo/amoCRM | — | $75/mo saved |
| **Excluded** | Wazzup | — | $20–40/mo saved |
| **Excluded** | BotHelp | — | $30–60/mo saved |
| **Excluded** | BSP (AiSensy/WATI) | — | $10–49/mo saved |

---

## Conclusion

The ultra-budget stack achieves approximately 80% of the capability of the $125–175/mo Russia CRM Stack at $11–23/mo — a 6–8× cost reduction. The primary trade-offs are:

1. **Developer time**: 2–3 weeks of setup vs. 1 week for no-code SaaS
2. **Maintenance burden**: self-hosted services require occasional updates
3. **Analytics**: Chatwoot provides basic reporting; Kommo provides full funnel analytics
4. **Personal account risk**: Pyrofork carries ban risk; Wazzup manages this more safely

**Recommended path:** Start with ultra-budget for the first 3 months while validating the outreach channel. If it proves ROI-positive, upgrade to the Russia CRM Stack (Variant 3 from file 06) or the AI Sales Agent stack with the now-validated playbook in hand.
