# Telegram Bot Commands Reference

## Partner-Facing Commands

Configure these in @BotFather using `/setcommands`:

```
stats - Моя статистика рефералов
link - Моя реферальная ссылка
qr - Скачать мой QR-код
help - Справка и условия программы
```

## Command Details

### /stats
Returns partner statistics via n8n webhook.

**Response format:**
```
📊 Ваша статистика:

Реферальный код: RU-MSK-042
Рефералов всего: 12
Закрытых сделок: 3
Ожидают закрытия: 4

💰 Финансы:
Выплачено: ₽45,000
Ожидает выплаты: ₽18,000

Тир: Partner (15%)
🚀 До тира Silver: ещё 3 реферала в этом месяце
```

### /link
Returns their unique referral link.

**Response format:**
```
🔗 Ваша реферальная ссылка:
https://yourcompany.ru/?ref=RU-MSK-042

Поделитесь с коллегами и получайте 15% с каждой сделки!
```

### /qr
Sends their QR code image as a photo message.

**Implementation note:** n8n stores QR code URL in PostgreSQL.
The bot fetches it and sends via Telegram Bot API `sendPhoto`.

### /help
Returns program overview.

**Response format:**
```
🤝 Партнёрская программа Your Company

Условия:
• Комиссия: 15% (Partner), 17% (Silver), 20% (Gold)
• Выплата: автоматически при закрытии сделки
• Способ: перевод на карту через ЮKassa
• Срок: 1-3 рабочих дня

Тиры (рефералов/месяц):
• Partner: 1-5 рефералов → 15%
• Silver: 6-15 рефералов → 17%
• Gold: 16+ рефералов → 20%

По вопросам: partners@yourcompany.ru
```

## Automatic Notifications (from n8n)

These are sent automatically by n8n — not commands:

### New referral notification
```
🎯 Новый реферал от вас!

Компания: Ромашка ООО
Статус: Передан менеджеру

Всего рефералов: 5
```

### Payout notification
```
💰 Выплата отправлена!

Сумма: ₽18,500
Комиссия: 15% от сделки ₽123,333

Деньги поступят на карту в течение 1-3 рабочих дней.
```

### Monthly leaderboard (posted to partner channel)
```
🏆 Топ партнёров за Апрель 2026

🥇 Иван Петров (Консалтинг Плюс) ⭐
   Рефералов: 18 | Закрыто: 4

🥈 Мария Сидорова
   Рефералов: 12 | Закрыто: 3

🥉 Александр Иванов (IT Solutions)
   Рефералов: 8 | Закрыто: 2

📊 Итого за месяц:
• Активных партнёров: 23
• Всего рефералов: 87
• Закрытых сделок: 15
• Объём: ₽1,245,000

Продолжайте в том же духе! 🚀
```

## n8n Implementation Note

Bot command handling requires an additional n8n workflow (WF-5) with a Telegram Trigger node:

```
Telegram Bot Trigger: /stats command
→ PostgreSQL: SELECT stats WHERE telegram_chat_id = $chat_id
→ Telegram: Send formatted stats message
```

Set up the Telegram Bot Trigger in n8n:
1. Create new workflow
2. Add "Telegram Trigger" node
3. Set your bot token credential
4. Add Code node to handle each command
5. Add Telegram Send Message node for responses

The 4 core workflows (WF-1 through WF-4) handle the business logic.
WF-5 bot command handler is a separate quality-of-life addition.
