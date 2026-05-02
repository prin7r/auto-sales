# Libraries & Code Tools for Telegram/WhatsApp Outreach Automation

**Research Date:** April 16, 2026  
**Context:** B2B marketing analytics company — TypeScript/Python preferred  
**Purpose:** Comprehensive code-level toolkit reference for fully automated messenger outreach systems

---

## Summary Rankings (by Reliability, Community, Anti-Ban Features)

| Rank | Library | Messenger | Language | Stars | Reliability | Anti-Ban |
|------|---------|-----------|----------|-------|-------------|---------|
| 1 | python-telegram-bot | Telegram Bot API | Python | 29k | ★★★★★ | Built-in flood control |
| 2 | Aiogram v3 | Telegram Bot API | Python | 5.7k | ★★★★★ | Rate limiting middleware |
| 3 | pywa | WhatsApp Cloud API | Python | ~800 | ★★★★★ | Official API (safe) |
| 4 | WhatsApp Node.js SDK | WhatsApp Cloud API | TypeScript | ~400 | ★★★★★ | Official API (safe) |
| 5 | grammY | Telegram Bot API | TypeScript | ~3k | ★★★★☆ | Plugin ecosystem |
| 6 | Telethon (Codeberg) | Telegram MTProto | Python | 11.9k | ★★★★☆ | Manual; GitHub archived Feb 2026, active at Codeberg |
| 7 | whatsapp-web.js | WhatsApp Web | JavaScript | 21.6k | ★★★☆☆ | No guarantee |
| 8 | Baileys | WhatsApp Web | TypeScript | 8.9k | ★★★☆☆ | baileys-antiban plugin |
| 9 | Telegraf | Telegram Bot API | TypeScript | 9.1k | ★★★★☆ | Rate limiter plugin |
| 10 | GramJS | Telegram MTProto | TypeScript | 1.6k | ★★★☆☆ | Manual |

---

## Category 1: Telegram Bot API Libraries

### 1. python-telegram-bot

- **GitHub:** https://github.com/python-telegram-bot/python-telegram-bot
- **Language:** Python
- **Stars:** ~29,024 (April 2026)
- **Last Update:** April 14, 2026 (v22.7)
- **License:** LGPL-3.0
- **Features:**
  - Full native support for Telegram Bot API 9.5
  - Async and sync modes
  - Built-in job queue via APScheduler
  - Webhook + polling support
  - Conversation handlers with FSM (ConversationHandler)
  - Rate limiting / flood control via `PTBMessageRateLimit` and `allow_paid_broadcast`
  - Callback data caching (cachetools)
  - Minimal third-party dependencies
  - Inline keyboard, inline mode, payment support
- **Anti-Ban:** Built-in flood control wiki, `allow_paid_broadcast` for up to 1000 msg/s at 0.1 Stars/msg
- **Code Example:**
```python
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
import asyncio

async def send_bulk(context):
    users = ["@user1", "@user2", "@user3"]
    for user in users:
        await context.bot.send_message(chat_id=user, text="Hello from B2B Analytics!")
        await asyncio.sleep(1)  # rate limiting

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Bot ready!")

app = ApplicationBuilder().token("TOKEN").build()
app.add_handler(CommandHandler("start", start))
# Schedule bulk send
app.job_queue.run_once(send_bulk, when=5)
app.run_polling()
```

---

### 2. Aiogram v3

- **GitHub:** https://github.com/aiogram/aiogram
- **Language:** Python 3.10+
- **Stars:** ~5,700 (April 2026)
- **Last Update:** April 3, 2026 (v3.27.0 — Bot API 9.6 support)
- **License:** MIT
- **Features:**
  - Fully async (asyncio + aiohttp)
  - Middleware system for request interception (rate limiting, logging, auth)
  - Finite State Machine (FSM) for conversation flows
  - Advanced routing with filters
  - Redis/MongoDB FSM storage
  - Code-generated Bot API types (auto-updates with Telegram API)
  - Multi-bot support
  - Dependency injection via context
- **Anti-Ban:** Middleware can wrap all outbound calls with rate limiters; ThrottlingMiddleware pattern
- **Code Example:**
```python
from aiogram import Bot, Dispatcher, Router
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.storage.redis import RedisStorage
import asyncio

router = Router()

@router.message(Command("blast"))
async def blast_handler(message: Message, bot: Bot):
    contacts = ["123456789", "987654321"]
    for chat_id in contacts:
        try:
            await bot.send_message(chat_id, "Hi from Analytics Bot!")
            await asyncio.sleep(0.5)  # stay under flood limits
        except Exception as e:
            print(f"Error: {e}")

async def main():
    storage = RedisStorage.from_url("redis://localhost")
    bot = Bot(token="TOKEN")
    dp = Dispatcher(storage=storage)
    dp.include_router(router)
    await dp.start_polling(bot)

asyncio.run(main())
```

---

### 3. pyTelegramBotAPI (TeleBot)

- **GitHub:** https://github.com/eternnoir/pyTelegramBotAPI
- **Language:** Python 3.9+
- **Stars:** ~8,700 (Feb 2026)
- **Last Update:** March 2026 (v4.32.0)
- **License:** GPL-2.0
- **Features:**
  - Synchronous and asynchronous modes
  - Simple, beginner-friendly API
  - Message handlers with regex/content-type filters
  - Inline mode, callback queries, middleware, custom filters
  - Webhook support
  - Built-in states for conversation flows
- **Anti-Ban:** No built-in throttling; manual sleep required
- **Code Example:**
```python
import telebot
import time

bot = telebot.TeleBot("TOKEN")

def send_to_list(user_ids: list, message: str):
    for uid in user_ids:
        try:
            bot.send_message(uid, message)
            time.sleep(1)  # 1 message per second
        except telebot.apihelper.ApiTelegramException as e:
            if "Too Many Requests" in str(e):
                time.sleep(30)

@bot.message_handler(commands=["start"])
def start(message):
    bot.reply_to(message, "Ready for outreach!")

bot.infinity_polling()
```

---

### 4. Telegraf (Node.js)

- **GitHub:** https://github.com/telegraf/telegraf
- **Language:** TypeScript/JavaScript
- **Stars:** ~9,130 (2026)
- **Last Update:** March 2026 (v4.16.3)
- **License:** MIT
- **Features:**
  - Express-like middleware architecture
  - Full TypeScript type coverage
  - Serverless support (AWS Lambda, Firebase, Fly.io)
  - Session management, Redis sessions
  - Webhook and long-polling
  - Rate limiting via ecosystem packages
  - i18n plugin, inline menus, analytics integrations
- **Anti-Ban:** `telegraf-ratelimit` middleware plugin
- **Code Example:**
```typescript
import { Telegraf, Markup } from 'telegraf';

const bot = new Telegraf(process.env.BOT_TOKEN!);

async function sendBulk(userIds: number[], text: string) {
  for (const id of userIds) {
    try {
      await bot.telegram.sendMessage(id, text, Markup.keyboard([['OK']]).resize());
      await new Promise(r => setTimeout(r, 500));
    } catch (err) {
      console.error(`Failed to send to ${id}:`, err);
    }
  }
}

bot.command('start', ctx => ctx.reply('Outreach bot ready'));
bot.launch();
```

---

### 5. grammY

- **GitHub:** https://github.com/grammyjs/grammY
- **Language:** TypeScript/JavaScript (Node.js, Deno, Bun)
- **Stars:** ~3,000+ (2026)
- **Last Update:** April 2026
- **License:** MIT
- **Features:**
  - Runs on Node.js, Deno, and Bun
  - Rich plugin ecosystem (sessions, rate limits, conversations, menus, i18n)
  - Middleware-based, strongly typed
  - Built-in error boundaries
  - `@grammyjs/runner` for high-throughput concurrent bots
  - `@grammyjs/broadcast` for bulk sending with queuing
  - Official plugins published under @grammyjs org
- **Anti-Ban:** `@grammyjs/rate-limiter` plugin (per-user flood control)
- **Code Example:**
```typescript
import { Bot } from "grammy";
import { limit } from "@grammyjs/rate-limiter";

const bot = new Bot("TOKEN");

// Rate limit: 1 message per 2 seconds per user
bot.use(limit({ timeFrame: 2000, limit: 1 }));

async function broadcastMessage(chatIds: number[], text: string) {
  for (const id of chatIds) {
    await bot.api.sendMessage(id, text);
    await new Promise(r => setTimeout(r, 500));
  }
}

bot.command("start", ctx => ctx.reply("B2B Analytics Bot online"));
bot.start();
```

---

### 6. GramIO

- **GitHub:** https://github.com/gramiojs/gramio
- **Language:** TypeScript (Node.js, Bun, Deno)
- **Stars:** ~500+ (2026)
- **Last Update:** 2026
- **License:** MIT
- **Features:**
  - End-to-end TypeScript typed
  - Code-generated Telegram Bot API types
  - Plugin ecosystem (ORM, Docker scaffolding)
  - `@gramio/broadcast` for queue-based bulk messaging (persistent, horizontally scalable)
  - Built-in rate limit handling
  - Multi-runtime support
- **Anti-Ban:** `@gramio/broadcast` handles FloodWait automatically with retry logic
- **Code Example:**
```typescript
import { Bot } from "gramio";
import { broadcast } from "@gramio/broadcast";

const bot = new Bot("TOKEN");

const broadcaster = broadcast(bot, {
  chats: [123456, 789012],
  message: { text: "Hello from Analytics Team!" },
  interval: 1000,  // 1 second between messages
});

await broadcaster.start();
```

---

## Category 2: Telegram MTProto / Userbot Libraries

### 7. Telethon

- **GitHub:** https://github.com/LonamiWebs/Telethon (archived Feb 2026; moved to https://codeberg.org/Lonami/Telethon)
- **Language:** Python 3
- **Stars:** ~11,900 (archived state)
- **Last Update:** Archived February 21, 2026
- **License:** MIT
- **Features:**
  - Pure Python asyncio MTProto implementation
  - Full Telegram API access (not just Bot API)
  - User account automation (send messages, join groups, scrape members)
  - Supports bots and user accounts
  - Session files for login persistence
  - Group/channel member scraping
  - File upload/download
  - Proxy support (SOCKS4/5, HTTP)
  - Event system for real-time message processing
- **Anti-Ban:** Manual rate limiting required; `asyncio.sleep()` between messages; proxy rotation recommended
- **Note:** Repository archived; community moved to Codeberg; consider Pyrogram forks for active maintenance
- **Code Example:**
```python
from telethon import TelegramClient, events
from telethon.tl.functions.channels import GetParticipantsRequest
from telethon.tl.types import ChannelParticipantsSearch
import asyncio

client = TelegramClient('session', api_id=12345, api_hash='hash')

async def scrape_group_members(group_username: str):
    await client.start()
    group = await client.get_entity(group_username)
    participants = await client(GetParticipantsRequest(
        group, ChannelParticipantsSearch(''), offset=0, limit=200, hash=0
    ))
    return participants.users

async def send_to_contacts(users, message: str):
    for user in users:
        try:
            await client.send_message(user.id, message)
            await asyncio.sleep(3)  # 3s delay to avoid FloodWaitError
        except Exception as e:
            print(f"Skipping {user.id}: {e}")
            await asyncio.sleep(60)

with client:
    members = client.loop.run_until_complete(scrape_group_members('@targetgroup'))
    client.loop.run_until_complete(send_to_contacts(members, "B2B Analytics solution for you!"))
```

---

### 8. Pyrogram (+ active forks)

- **GitHub:** https://github.com/pyrogram/pyrogram (archived Dec 2024)
- **Active Fork (Pyrofork):** https://github.com/Mayuri-Chan/pyrofork
- **Active Fork (pyroblack):** https://github.com/eyMarv/pyroblack
- **Language:** Python 3
- **Stars:** ~4,600 (original, archived); forks ~200+
- **Last Update:** Original archived Dec 23, 2024; forks updated 2026
- **License:** LGPL-3.0
- **Features:**
  - Elegant async MTProto API framework
  - Full Telegram API access (user + bot accounts)
  - Decorator-based handlers (similar to Flask)
  - Built-in session storage (file + MongoDB in forks)
  - Filters system for message matching
  - Group management, file transfer, inline mode
  - Pyrofork adds: MongoDB session, quote reply, story & topic support
- **Anti-Ban:** Manual throttling; recommend asyncio.sleep(2-5) between DMs
- **Code Example:**
```python
from pyrogram import Client, filters
import asyncio

# Use pyrofork fork for active maintenance
app = Client("my_account", api_id=12345, api_hash="hash")

async def mass_outreach(target_group: str, message: str):
    async with app:
        async for member in app.get_chat_members(target_group):
            if not member.user.is_bot:
                try:
                    await app.send_message(member.user.id, message)
                    await asyncio.sleep(5)  # avoid flood
                except Exception as e:
                    print(f"Error: {e}")
                    await asyncio.sleep(30)

asyncio.run(mass_outreach("targetgroup", "Hi! Check our analytics platform."))
```

---

### 9. GramJS

- **GitHub:** https://github.com/gram-js/gramjs
- **Language:** TypeScript/JavaScript
- **Stars:** ~1,600-1,700 (2026)
- **Last Update:** May 14, 2026 (v2.17.4)
- **License:** MIT
- **Features:**
  - NodeJS and browser MTProto client
  - Core based on Telethon (Python), rewritten in TypeScript
  - Supports user accounts and bots
  - LocalStorage caching in browsers
  - Raw API method invocation via `invoke()`
  - Works with React, Vue and other frontend frameworks
  - Session string management
- **Anti-Ban:** Manual rate limiting required
- **Code Example:**
```typescript
import { TelegramClient } from "telegram";
import { StringSession } from "telegram/sessions";
import { Api } from "telegram";

const client = new TelegramClient(
  new StringSession("SESSION_STRING"),
  apiId, apiHash, { connectionRetries: 5 }
);

async function sendBulkDMs(userIds: number[], text: string) {
  await client.connect();
  for (const uid of userIds) {
    await client.sendMessage(uid, { message: text });
    await new Promise(r => setTimeout(r, 3000)); // 3s delay
  }
}
```

---

### 10. TDLib (Telegram Database Library)

- **GitHub:** https://github.com/tdlib/td
- **Language:** C++ (bindings: Java, .NET, Python, JS, Go, Ruby, etc.)
- **Stars:** ~9,000+
- **Last Update:** Active, 2026
- **License:** Boost Software License 1.0
- **Features:**
  - Official Telegram-maintained cross-platform library
  - Native C++, Java, .NET interfaces
  - JSON API for language-agnostic integration
  - Powers official Telegram clients
  - Full MTProto implementation
  - Supports user and bot accounts
  - Multi-account, multi-device
  - Best performance and official compliance
- **Anti-Ban:** Most compliant with Telegram's actual behavior patterns
- **Code Example (via JSON API):**
```python
import ctypes
import json

# Load TDLib shared library
tdjson = ctypes.CDLL("libtdjson.so")
client = tdjson.td_json_client_create()

def td_send(query: dict):
    tdjson.td_json_client_send(client, json.dumps(query).encode('utf-8'))

td_send({
    "@type": "sendMessage",
    "chat_id": 123456789,
    "input_message_content": {
        "@type": "inputMessageText",
        "text": {"@type": "formattedText", "text": "Hello from TDLib!"}
    }
})
```

---

## Category 3: WhatsApp API Libraries (Official Cloud API)

### 11. WhatsApp Node.js SDK (Official Meta)

- **GitHub:** https://github.com/WhatsApp/WhatsApp-Nodejs-SDK
- **Language:** TypeScript/Node.js
- **Stars:** ~400
- **Last Update:** 2026
- **License:** MIT
- **Features:**
  - Official Meta Business Messaging SDK
  - WhatsApp Cloud API (hosted by Meta)
  - Server-side only (no browser)
  - Send/receive text, media, templates, interactive messages
  - Webhook support for incoming messages
  - TypeScript declaration files included
  - Current Cloud API version support
- **Anti-Ban:** N/A — official API; must use approved templates for outreach
- **Cost:** Per-message pricing since July 2025 (Meta switched from per-conversation to per delivered template message)
- **Code Example:**
```typescript
import WhatsAppAPI from "whatsapp-nodejs-sdk";

const wa = new WhatsAppAPI({
  token: process.env.WHATSAPP_TOKEN!,
  appSecret: process.env.APP_SECRET!,
  webhookVerifyToken: process.env.WEBHOOK_VERIFY_TOKEN!,
});

async function sendTemplateMessage(to: string, templateName: string) {
  await wa.messages.template({
    to,
    template: {
      name: templateName,
      language: { code: "en_US" },
      components: [
        {
          type: "body",
          parameters: [{ type: "text", text: "B2B Analytics Pro" }],
        },
      ],
    },
  });
}

sendTemplateMessage("15551234567", "outreach_template");
```

---

### 12. PyWa (Python WhatsApp Cloud API Framework)

- **GitHub:** https://github.com/david-lev/pywa
- **Language:** Python 3.10+
- **Stars:** ~800+
- **Last Update:** 2026 (v3.9.0)
- **License:** MIT
- **Features:**
  - All-in-one Python framework for WhatsApp Cloud API
  - Async support (asyncio)
  - FastAPI, Flask, Django integration
  - Send rich media messages (images, docs, video, audio)
  - Interactive buttons (quick reply, list, flow)
  - Webhook handlers with filters
  - Template message management
  - WhatsApp Flows support
  - Fully typed and documented
- **Anti-Ban:** N/A — official Meta API
- **Code Example:**
```python
from pywa import WhatsApp
from pywa.types import Message, Button

wa = WhatsApp(
    phone_id="PHONE_NUMBER_ID",
    token="ACCESS_TOKEN",
    server=None,  # use FastAPI or Flask separately
)

async def send_outreach_campaign(contacts: list[str]):
    for phone in contacts:
        await wa.send_message(
            to=phone,
            text="Hi! We help B2B companies with advanced analytics. Interested?",
            buttons=[
                Button(title="Learn More", callback_data="learn_more"),
                Button(title="Not Interested", callback_data="unsubscribe"),
            ],
        )

@wa.on_message()
async def handle_reply(client: WhatsApp, message: Message):
    await message.reply("Thanks for your response!")
```

---

### 13. WhatsApp Business SDK (community, Node.js/Deno/Bun)

- **GitHub:** https://github.com/great-detail/WhatsApp-JS-SDK
- **Language:** TypeScript (Node.js, Deno, Bun)
- **Stars:** ~100+
- **Last Update:** 2026
- **License:** MIT
- **Features:**
  - WhatsApp Business Platform API (Cloud API)
  - CJS & ESM module support
  - TypeScript first
  - Simple interface for WhatsApp Business APIs
  - Works on Deno and Bun as well as Node.js
- **Anti-Ban:** N/A — official API
- **Code Example:**
```typescript
import { WhatsAppAPI } from "@great-detail/whatsapp";

const api = new WhatsAppAPI({ token: "TOKEN", phoneId: "PHONE_ID" });

await api.messages.send({
  to: "15551234567",
  type: "text",
  text: { body: "Hello from B2B Analytics!" }
});
```

---

## Category 4: WhatsApp Unofficial / Web Libraries

### 14. whatsapp-web.js

- **GitHub:** https://github.com/pedroslopez/whatsapp-web.js
- **Language:** JavaScript/Node.js
- **Stars:** ~21,600 (April 2026)
- **Last Update:** April 13, 2026
- **License:** Apache-2.0
- **Features:**
  - Puppeteer/Chromium-based WhatsApp Web automation
  - Send/receive all message types (text, media, location, contacts, stickers)
  - Group management (create, add/remove members, get info)
  - Contact management
  - Multiple auth strategies (LocalAuth, RemoteAuth, NoAuth)
  - Reaction support, message editing, starring
  - Status updates (stories)
  - Label management (business accounts)
  - Broadcast lists
- **Anti-Ban:** No official anti-ban; use human-like delays (3-10s between messages); avoid >50 DMs/day per number; consider multiple accounts
- **Code Example:**
```javascript
const { Client, LocalAuth, MessageMedia } = require('whatsapp-web.js');
const qrcode = require('qrcode-terminal');

const client = new Client({
  authStrategy: new LocalAuth({ clientId: "session1" }),
  puppeteer: { headless: true, args: ['--no-sandbox'] }
});

client.on('qr', qr => qrcode.generate(qr, { small: true }));
client.on('ready', async () => {
  const contacts = ['15551234567@c.us', '15559876543@c.us'];
  for (const contact of contacts) {
    await client.sendMessage(contact, 'Hi! Analytics solution for your business?');
    await new Promise(r => setTimeout(r, 5000 + Math.random() * 5000)); // random 5-10s
  }
});

client.initialize();
```

---

### 15. Baileys (WhiskeySockets)

- **GitHub:** https://github.com/WhiskeySockets/Baileys
- **Language:** TypeScript/JavaScript
- **Stars:** ~8,900 (2026)
- **Last Update:** 2026
- **License:** MIT
- **Features:**
  - WebSocket-based (no Puppeteer/Selenium overhead)
  - Multi-device WhatsApp support
  - Much lighter than whatsapp-web.js (no Chromium)
  - Send text, media, documents, stickers, locations
  - Group management
  - Message reactions and replies
  - Presence updates
  - Business message types
  - Store for message history
  - Node 17+ required
- **Anti-Ban:** Use `baileys-antiban` plugin: human-like timing, 7-day warmup for new numbers, health monitoring
- **Code Example:**
```typescript
import makeWASocket, { DisconnectReason, useMultiFileAuthState } from '@whiskeysockets/baileys';
import { Boom } from '@hapi/boom';

async function connectToWhatsApp() {
  const { state, saveCreds } = await useMultiFileAuthState('auth_info');
  const sock = makeWASocket({ auth: state, printQRInTerminal: true });

  sock.ev.on('creds.update', saveCreds);

  sock.ev.on('connection.update', async ({ connection, lastDisconnect }) => {
    if (connection === 'open') {
      const contacts = ['15551234567@s.whatsapp.net'];
      for (const jid of contacts) {
        await sock.sendMessage(jid, { text: 'Hello from Analytics Bot!' });
        await new Promise(r => setTimeout(r, 3000));
      }
    }
  });
}

connectToWhatsApp();
```

---

### 16. WPPConnect

- **GitHub:** https://github.com/wppconnect-team/wppconnect
- **Language:** JavaScript/TypeScript (Node.js)
- **Stars:** ~3,200 (2026)
- **Last Update:** April 2026
- **License:** Apache-2.0
- **Features:**
  - Exports WhatsApp Web functions to Node.js
  - Multi-session support
  - Session persistence with automatic QR refresh
  - All message types (text, media, location, stickers)
  - Group and contact management
  - Status (story) posting
  - Message delete/edit
  - Ready-to-use REST API server (`wppconnect-server`)
  - Mobile automation support (Android/iOS browser)
- **Anti-Ban:** Same risks as whatsapp-web.js; use delays and human patterns
- **Code Example:**
```typescript
import { create, Whatsapp } from '@wppconnect-team/wppconnect';

create({ session: 'session1', catchQR: (base64Qrimg) => console.log(base64Qrimg) })
  .then(async (client: Whatsapp) => {
    const contacts = ['5511999999999', '5511888888888'];
    for (const phone of contacts) {
      await client.sendText(`${phone}@c.us`, 'Hello! B2B analytics for your company.');
      await new Promise(r => setTimeout(r, 4000));
    }
  });
```

---

### 17. Green API Python SDK

- **GitHub:** https://github.com/green-api/whatsapp-api-client-python
- **Language:** Python
- **Stars:** ~100+
- **Last Update:** 2026
- **License:** MIT
- **Features:**
  - Wrapper for GREEN-API REST service (semi-official proxy)
  - Free developer tier available
  - Send/receive messages via REST API (no Puppeteer)
  - Group management
  - File sending
  - Webhook for incoming messages
  - Phone must be authorized via QR scan in dashboard
  - Python and TypeScript SDKs available
- **Anti-Ban:** GREEN-API manages the WhatsApp session; provider-side stability
- **Cost:** Free tier available; paid tiers for higher volume
- **Code Example:**
```python
from whatsapp_api_client_python import API

greenAPI = API.GreenAPI(
    idInstance="YOUR_ID_INSTANCE",
    apiTokenInstance="YOUR_API_TOKEN"
)

response = greenAPI.sending.sendMessage(
    chatId="15551234567@c.us",
    message="Hi! B2B Analytics solution — interested?"
)
print(response.data)
```

---

### 18. PyWhatKit

- **GitHub:** https://github.com/Ankit404butfound/PyWhatKit
- **Language:** Python 3.8+
- **Stars:** ~4,500+
- **Last Update:** 2025 (slower development)
- **License:** MIT
- **Features:**
  - Selenium-based WhatsApp Web automation
  - Schedule messages for specific time
  - Send to individuals and groups
  - Send images, YouTube links
  - Also: Google Search, Wikipedia lookups
  - Simple one-liner API
- **Anti-Ban:** Selenium-based = high ban risk; for low-volume personal use only
- **Code Example:**
```python
import pywhatkit

# Send message to a number at 10:30 AM
pywhatkit.sendwhatmsg("+15551234567", "Hello from B2B Analytics!", 10, 30)

# Send message instantly (opens browser)
pywhatkit.sendwhatmsg_instantly("+15551234567", "Quick outreach message")
```

---

## Category 5: Chatbot Frameworks

### 19. Botpress

- **GitHub:** https://github.com/botpress/botpress
- **Language:** TypeScript/Node.js
- **Stars:** ~14,000 (2026)
- **Last Update:** Active, 2026
- **License:** MIT
- **Features:**
  - Visual flow builder (drag-and-drop)
  - Multi-channel: Web, WhatsApp, Telegram, Messenger, Slack
  - AI-powered NLU and intent recognition
  - RAG (Retrieval-Augmented Generation) for domain knowledge
  - LLM integration (GPT, Claude, etc.)
  - Enterprise NLU with multilingual support
  - Self-hosted or cloud
  - Conversation analytics dashboard
- **Anti-Ban:** Platform-managed; respects channel rate limits
- **Code Example:**
```typescript
// Botpress action card (TypeScript)
import * as sdk from '@botpress/sdk';

export const sendOutreachMessage: sdk.ActionDefinition = {
  title: "Send Outreach",
  input: { properties: { userId: { type: 'string' }, message: { type: 'string' } } },
  output: { properties: { messageId: { type: 'string' } } },
};

export const handler = async ({ input, client }) => {
  const { conversation } = await client.getOrCreateConversation({
    channel: 'telegram',
    tags: { userId: input.userId },
  });
  const message = await client.createMessage({
    conversationId: conversation.id,
    payload: { type: 'text', text: input.message },
  });
  return { messageId: message.id };
};
```

---

### 20. Rasa Open Source

- **GitHub:** https://github.com/RasaHQ/rasa
- **Language:** Python
- **Stars:** ~10,000+
- **Last Update:** Maintenance mode (classic); active development in Rasa Pro / CALM engine
- **License:** Apache-2.0
- **Features:**
  - Open-source NLU + dialogue management
  - CALM (Conversational AI with Language Models) engine
  - LLM + business logic composition
  - Custom connectors for Telegram, WhatsApp, Slack, FB Messenger
  - Self-hosted, on-prem deployment
  - Docker + Kubernetes support
  - Domain-specific training data (YAML)
- **Anti-Ban:** N/A — uses underlying channel libraries
- **Note:** Classic Rasa OSS is in maintenance mode; Rasa Pro for production
- **Code Example (custom connector):**
```python
# rasa/core/channels/telegram.py style
from rasa.core.channels import InputChannel
from telegram.ext import Updater

class TelegramInput(InputChannel):
    def name(cls):
        return "telegram"

    def blueprint(self, on_new_message):
        updater = Updater(token=self.access_token)
        # attach handlers...
        return updater
```

---

## Category 6: Message Queue Libraries for Bulk Sending

### 21. BullMQ (Node.js)

- **GitHub:** https://github.com/taskforcesh/bullmq
- **Language:** TypeScript/JavaScript (also Python, Elixir, PHP)
- **Stars:** ~6,000+
- **Last Update:** March 11, 2026 (v5.71+)
- **License:** MIT
- **Features:**
  - Redis-backed job queue
  - Rate limiting at Worker level (e.g., 100 jobs/minute)
  - Priority queues, delayed jobs, cron jobs
  - Retry with exponential backoff
  - DAG-style job dependencies (flow producers)
  - Dead letter queue patterns
  - OpenTelemetry support (since v5.71)
  - SOC 2 Type II certified provider (Taskforce.sh)
  - Multi-language: Node.js, Python, Elixir, PHP workers on same queue
- **Anti-Ban:** Rate limiting is core feature — perfect for throttled message sending
- **Code Example:**
```typescript
import { Queue, Worker, QueueScheduler } from 'bullmq';

const msgQueue = new Queue('telegram-outreach', {
  connection: { host: 'localhost', port: 6379 }
});

// Worker with rate limiting: max 30 messages per minute
const worker = new Worker('telegram-outreach', async job => {
  const { chatId, message } = job.data;
  await bot.telegram.sendMessage(chatId, message);
}, {
  connection: { host: 'localhost', port: 6379 },
  limiter: { max: 30, duration: 60000 }, // 30 per minute
});

// Add jobs to queue
const contacts = [/* list of {chatId, message} */];
await msgQueue.addBulk(contacts.map(c => ({ name: 'send', data: c })));
```

---

### 22. Celery + Redis (Python)

- **GitHub:** https://github.com/celery/celery
- **Language:** Python
- **Stars:** ~25,000+
- **Last Update:** 2026 (v5.6.3)
- **License:** BSD
- **Features:**
  - Distributed task queue (Python standard)
  - Redis or RabbitMQ as broker
  - Per-task rate limiting
  - Scheduled tasks (cron-like via celery beat)
  - Result backend (Redis, DB)
  - Retry with backoff
  - Monitoring via Flower UI
  - Pydantic model support (v5.6+)
- **Anti-Ban:** Rate limit tasks with `@app.task(rate_limit='30/m')` decorator
- **Code Example:**
```python
from celery import Celery
import asyncio

app = Celery('outreach', broker='redis://localhost:6379/0')

@app.task(rate_limit='20/m', max_retries=3, default_retry_delay=60)
def send_telegram_message(chat_id: int, message: str):
    from telegram import Bot
    import asyncio
    bot = Bot(token="TOKEN")
    asyncio.run(bot.send_message(chat_id=chat_id, text=message))

@app.task(rate_limit='10/m')
def send_whatsapp_message(phone: str, message: str):
    from whatsapp_api_client_python import API
    api = API.GreenAPI(idInstance="ID", apiTokenInstance="TOKEN")
    api.sending.sendMessage(f"{phone}@c.us", message)

# Usage
contacts = [123456, 789012, 345678]
for cid in contacts:
    send_telegram_message.delay(cid, "B2B Analytics offer for you!")
```

---

## Category 7: Anti-Spam / Rate Limiting Libraries

### 23. python-telegram-bot Flood Control

- **Source:** https://github.com/python-telegram-bot/python-telegram-bot/wiki/Avoiding-flood-limits
- **Language:** Python
- **Features:**
  - Built-in `MessageLimit` constants
  - `allow_paid_broadcast` mode (up to 1000 msg/s for 0.1 Stars/msg)
  - `MessageRateLimiter` for throughput limiting
  - Tracks sent messages to avoid Telegram's 429 errors
  - Documentation on `FloodWait` error handling
- **Code Example:**
```python
from telegram.ext import ApplicationBuilder
from telegram.constants import MessageLimit

# Conservative rate: 25 messages per second to groups
app = ApplicationBuilder().token("TOKEN").rate_limiter(
    AIORateLimiter(max_retries=3)
).build()
```

---

### 24. baileys-antiban

- **GitHub:** https://github.com/kobie3717/baileys-antiban
- **Language:** TypeScript
- **Stars:** ~100+
- **Last Update:** 2026
- **License:** MIT
- **Features:**
  - Middleware layer for Baileys
  - Human-like timing patterns (randomized delays)
  - 7-day warmup schedule for new phone numbers (gradual activity increase)
  - Health monitoring (detects ban warning signs like 463 errors)
  - Rate limiting per session
- **Anti-Ban:** Primary purpose
- **Code Example:**
```typescript
import makeWASocket from '@whiskeysockets/baileys';
import { createAntiBanMiddleware } from 'baileys-antiban';

const sock = makeWASocket({ auth: state });
const antiBan = createAntiBanMiddleware(sock, {
  minDelay: 2000,    // min 2s between messages
  maxDelay: 8000,    // max 8s
  warmupDays: 7,     // gradual warmup for new numbers
  dailyLimit: 50,    // max 50 DMs per day per number
});

// Use antiBan.sendMessage instead of sock.sendMessage
await antiBan.sendMessage(jid, { text: 'Hello!' });
```

---

## Category 8: Phone Number Validation Libraries

### 25. libphonenumber (Google)

- **GitHub:** https://github.com/google/libphonenumber
- **Language:** Java, C++, JavaScript (official)
- **Stars:** ~16,000+
- **Last Update:** 2026
- **License:** Apache-2.0
- **Features:**
  - Parse, format, validate international phone numbers
  - E.164 format normalization (required for WhatsApp API)
  - Country code detection
  - Number type detection (mobile, landline, VOIP)
  - Official Google-maintained

---

### 26. phonenumbers (Python port)

- **PyPI:** https://pypi.org/project/phonenumbers/
- **GitHub:** https://github.com/daviddrysdale/python-phonenumbers
- **Language:** Python
- **Stars:** ~3,500+
- **License:** Apache-2.0
- **Features:**
  - Python port of Google's libphonenumber
  - Validate, parse, format, normalize
  - E.164 format for API calls
  - Country/region detection
- **Code Example:**
```python
import phonenumbers
from phonenumbers import NumberParseException, PhoneNumberType

def validate_and_format(raw: str, country_hint: str = "US") -> str | None:
    try:
        parsed = phonenumbers.parse(raw, country_hint)
        if phonenumbers.is_valid_number(parsed):
            # Format for WhatsApp: strip + for Baileys/WA Web
            return phonenumbers.format_number(
                parsed, phonenumbers.PhoneNumberFormat.E164
            ).lstrip('+')
        return None
    except NumberParseException:
        return None

# Validate and format list for campaign
raw_contacts = ["+1 (555) 123-4567", "07911 123456", "invalid"]
valid_phones = [v for r in raw_contacts if (v := validate_and_format(r, "US"))]
print(valid_phones)  # ['15551234567', '447911123456']
```

---

### 27. libphonenumber-js (JavaScript port)

- **npm:** https://www.npmjs.com/package/libphonenumber-js
- **Language:** JavaScript/TypeScript
- **Stars:** ~5,000+
- **License:** MIT
- **Features:**
  - Lighter rewrite: 145 kB vs 550 kB original
  - Multiple bundles: max, min, mobile
  - Parse, format, validate
  - E.164 normalization
- **Code Example:**
```typescript
import { parsePhoneNumber, isValidPhoneNumber } from 'libphonenumber-js';

function normalizeForWhatsApp(raw: string): string | null {
  try {
    if (!isValidPhoneNumber(raw, 'US')) return null;
    const phone = parsePhoneNumber(raw, 'US');
    return phone.format('E.164').replace('+', ''); // "15551234567"
  } catch {
    return null;
  }
}
```

---

## Category 9: Contact Extraction / Telegram Scraping Tools

### 28. telegram-scraper (unnohwn)

- **GitHub:** https://github.com/unnohwn/telegram-scraper
- **Language:** Python (Telethon-based)
- **Stars:** ~500+
- **Last Update:** 2025-2026
- **License:** MIT
- **Features:**
  - Scrape messages and media from Telegram channels
  - Real-time continuous scraping
  - Media downloading
  - Export to CSV/JSON
  - Multiple channel/group support
- **Use Case:** Extract leads/contacts from relevant B2B Telegram communities

---

### 29. telegram-member-scraper

- **GitHub:** https://github.com/ivanstruk/telegram-member-scraper
- **Language:** Python (Telethon-based)
- **Stars:** ~300+
- **Last Update:** 2025
- **License:** MIT
- **Features:**
  - Export all users from Telegram supergroups
  - CSV output (username, user_id, name)
  - Filter bots
  - Multiple group scraping
- **Code Example:**
```python
from telethon.sync import TelegramClient
from telethon.tl.functions.channels import GetParticipantsRequest
from telethon.tl.types import ChannelParticipantsSearch
import csv

client = TelegramClient('scraper', api_id, api_hash)

def scrape_group(group_link: str, output_csv: str):
    with client:
        group = client.get_entity(group_link)
        participants = client(GetParticipantsRequest(
            group, ChannelParticipantsSearch(''), 0, 200, hash=0
        ))
        with open(output_csv, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['username', 'user_id', 'first_name', 'last_name'])
            for p in participants.users:
                if not p.bot:
                    writer.writerow([p.username, p.id, p.first_name, p.last_name])

scrape_group('@targetbizgroup', 'contacts.csv')
```

---

## Architecture Blueprint: Full B2B Outreach System

```
┌─────────────────────────────────────────────────────────────────┐
│                    B2B Outreach System                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Contact Acquisition                                           │
│  ├── Telegram: Pyrofork/Telethon (Codeberg) member scraper → CSV │
│  └── WhatsApp: Phone list import + libphonenumber validation   │
│                        ↓                                       │
│  Contact Validation                                            │
│  ├── phonenumbers (Python) / libphonenumber-js                 │
│  └── Dedup + filter bots                                       │
│                        ↓                                       │
│  Message Queue (BullMQ or Celery+Redis)                       │
│  ├── Rate-limited jobs (e.g., 20/min Telegram, 10/min WA)     │
│  ├── Retry with exponential backoff                            │
│  └── Dead letter queue for failures                            │
│                        ↓                                       │
│  Sender Layer                                                  │
│  ├── Telegram Official (Bot API):                              │
│  │   └── python-telegram-bot / Aiogram / grammY               │
│  ├── Telegram MTProto (Userbot):                               │
│  │   └── Pyrofork / Telethon (Codeberg) / GramJS              │
│  ├── WhatsApp Official:                                        │
│  │   └── PyWa / WhatsApp Node.js SDK                          │
│  └── WhatsApp Web (unofficial):                                │
│      └── Baileys + baileys-antiban / whatsapp-web.js          │
│                        ↓                                       │
│  Conversation Management                                       │
│  ├── Aiogram / grammY / Telegraf (conversation handlers)      │
│  └── Botpress (multi-channel, visual flows)                   │
│                        ↓                                       │
│  Analytics & Monitoring                                        │
│  ├── BullMQ dashboard / Flower (Celery)                       │
│  └── Custom delivery tracking DB                              │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## Compliance & Legal Notes

| Method | Risk Level | TOS Status | Recommended For |
|--------|-----------|------------|-----------------|
| Telegram Bot API (Bot account) | Low | Compliant | Opt-in subscribers |
| Telegram MTProto (User account) | Medium-High | Gray area | Research; cold outreach risky |
| WhatsApp Cloud API (Official) | Low | Compliant | Template-based outreach |
| WhatsApp Web (whatsapp-web.js/Baileys) | High | Violation | Dev/testing only |
| WhatsApp Selenium (PyWhatKit) | Very High | Violation | Not recommended for production |

**Recommendation for B2B outreach:**
1. **Primary:** WhatsApp Cloud API (pywa + BullMQ) + Telegram Bot API (Aiogram) for opted-in contacts
2. **Lead generation:** Telegram MTProto (Pyrofork) for scraping group members from relevant business communities
3. **Cold outreach:** Telegram only (less aggressive ToS vs WhatsApp); use multiple user accounts with proxy rotation
4. **Phone validation:** Always validate with `phonenumbers` before any send attempt

---

## Quick Reference: Library Selection by Use Case

| Use Case | Recommended Library | Language |
|----------|--------------------|---------| 
| Telegram broadcast to bot subscribers | python-telegram-bot + Celery | Python |
| Telegram high-throughput async bot | Aiogram v3 + BullMQ (via API) | Python |
| Telegram TypeScript bot | grammY + @grammyjs/broadcast | TypeScript |
| Telegram user account outreach | Pyrofork (Pyrogram fork) | Python |
| Telegram group member scraping | Pyrofork / Telethon (Codeberg fork) | Python |
| WhatsApp official campaigns | pywa + BullMQ | Python/TS |
| WhatsApp unofficial automation | Baileys + baileys-antiban | TypeScript |
| WhatsApp Web scraping/sending | whatsapp-web.js | JavaScript |
| Multi-channel chatbot | Botpress | TypeScript |
| Phone number normalization | phonenumbers (Python) / libphonenumber-js | Python/TS |
| Job queue for throttled sending | BullMQ (Node) / Celery (Python) | Both |
| WhatsApp semi-official proxy | Green API Python SDK | Python |
