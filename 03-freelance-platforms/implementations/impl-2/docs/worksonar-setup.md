# WorkSonar.ru Setup Guide

## 1. Registration

1. Go to [worksonar.ru](https://worksonar.ru)
2. Register with email
3. Select **paid plan** (~749 RUB/mo = ~$8/mo)
4. Wait for account activation (usually instant)

## 2. Configure Searches

Create 3 separate searches as defined in `config/worksonar-config.yaml`:

### Search #1: Аналитика и BI

1. Click **"New Search"** or **"Новый поиск"**
2. **Categories:** IT → Аналитика и Big Data
3. **Positive keywords** (enter each separately):
   ```
   аналитика, маркетинговая аналитика, бизнес-аналитика, BI, дашборд,
   dashboard, Power BI, Tableau, Looker Studio, анализ данных, отчётность
   ```
4. **Negative keywords:**
   ```
   дизайн, вёрстка, SEO, копирайтинг, перевод, 1С
   ```
5. **Budget minimum:** 5,000 ₽
6. **Platforms:** Select all available (FL.ru, Kwork, Freelance.ru, etc.)

### Search #2: Маркетинг-аналитика

1. **Categories:** Маркетинг → Аналитика, Маркетинг → Интернет-маркетинг
2. **Positive keywords:**
   ```
   маркетинг аналитика, Google Analytics, GA4, Яндекс.Метрика,
   атрибуция, UTM, сквозная аналитика, Roistat, ROAS, ROI, CPA, CRM, amoCRM
   ```
3. **Negative keywords:**
   ```
   SEO-статьи, ссылочная масса, контент, тексты, дизайн баннеров, SMM
   ```
4. **Budget minimum:** 5,000 ₽

### Search #3: Python Data

1. **Categories:** IT → Python, IT → Аналитика и Big Data
2. **Positive keywords:**
   ```
   Python, pandas, аналитика, автоматизация отчётов, PostgreSQL, ETL
   ```
3. **Negative keywords:**
   ```
   парсинг товаров, телеграм бот, автопостинг
   ```
4. **Budget minimum:** 10,000 ₽

## 3. Telegram Notification Setup

WorkSonar sends job alerts directly to Telegram.

1. In WorkSonar → **Settings → Notifications → Telegram**
2. Enter your **Bot Token** (from TELEGRAM_BOT_TOKEN in .env)
3. Enter your **Chat ID** (from TELEGRAM_CHAT_ID in .env)
4. Click **"Test"** — you should receive a test message in Telegram

**How it works with n8n:**
WorkSonar sends formatted messages to your Telegram bot. The n8n Telegram Bot Trigger (workflow 02) receives these messages and processes them through the scoring and proposal pipeline.

**Important:** WorkSonar and n8n must use the SAME Telegram bot token.

## 4. Configure WorkSonar AI Match

WorkSonar uses its own AI to match jobs (0–100% match score). You'll see this score in the Telegram alert.

- In WorkSonar settings, enable **AI matching** if available
- Our n8n pipeline adds an additional scoring layer on top of WorkSonar's match

## 5. Understanding WorkSonar Alert Format

When WorkSonar finds a match, it sends a Telegram message like:

```
🔥 Новый заказ [87%]
📌 Разработка аналитического дашборда для маркетинга
💰 Бюджет: 50 000 руб.
🏷 Платформа: FL.ru
👤 Заказчик: ООО "Рога и Копыта"
📝 Описание: Нам нужен специалист...
🔗 https://fl.ru/projects/123456
```

The n8n workflow `02-worksonar-hubspot-sync.json` parses this format automatically.

## 6. Flaks.pro Supplement (Optional)

Flaks.pro covers Profi.ru and Яндекс Услуги — platforms not in WorkSonar.

1. Register at [flaks.pro](https://flaks.pro) (~$5–10/mo)
2. Configure similar categories and keywords
3. Enable Telegram notifications (same bot token and chat ID)
4. Workflow 02 handles Flaks.pro alerts with the same parser

## 7. Manual Response on RU Platforms

Unlike Upwork (where Vollna can auto-bid), Russian platforms require manual submission:

1. You receive Telegram alert with job + AI score + draft proposal
2. Review the draft (tap ✏️ to edit or ✅ to approve in concept)
3. Open the job URL from the message
4. Manually submit your response on the platform
5. After submission, notify n8n by replying /sent to update HubSpot stage

This hybrid approach (AI draft + human submission) is the safest strategy for Russian platforms due to ToS variability.

## Target Metrics (30 days)

| Metric | Target |
|--------|--------|
| Alerts per day | 5–15 |
| Relevant (>60% match) | 3–8/day |
| Proposals sent | 2–5/day |
| Reply rate | >10% |
