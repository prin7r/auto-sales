# Cold Email Automation Templates & Workflow Research

**Дата исследования:** 2026-04-16  
**Контекст:** B2B marketing analytics company  
**Цель:** Найти готовые автоматизации и шаблоны workflow для полностью автоматизированного cold email outreach

---

## Краткое резюме

Исследовано 25+ готовых workflow и automation templates для cold email outreach на платформах n8n, Make.com, Zapier, Activepieces, а также кастомные GitHub-проекты. n8n является доминирующей платформой с 1000+ шаблонов для email-аутрича, многие из которых включают AI-персонализацию, верификацию email, CRM-интеграции и многоэтапные follow-up последовательности.

---

## Категория 1: n8n Cold Email Workflows

### 1.1 Automated Bulk Cold Email Sender (Gmail/SMTP + Google Sheets)

**Платформа:** n8n  
**Источник:** https://n8n.io/workflows/6005-automated-bulk-cold-email-sender-using-gmail-smtp-and-google-sheets/  
**Сложность:** Начальная / Средняя  
**Время настройки:** 30-60 минут

**Описание:**  
Базовый шаблон для массовой рассылки персонализированных cold email. Берёт список контактов из Google Sheets и отправляет письма через Gmail или SMTP.

**Архитектура (что к чему подключено):**
```
Google Sheets (список лидов) 
    → n8n (чтение строк, подстановка переменных)
    → Gmail / SMTP (отправка)
    → Google Sheets (обновление статуса: отправлено/ошибка)
```

**Шаги workflow:**
1. Schedule Trigger — запуск по расписанию
2. Google Sheets Node — получение строк с лидами (не отправленных)
3. Personalization — подстановка имени, компании в шаблон письма
4. Gmail/SMTP Node — отправка письма
5. Google Sheets Node — обновление статуса строки

**Инструменты:** Google Sheets, Gmail или SMTP-сервер, n8n  
**Что автоматизирует:** Массовую рассылку с базовой персонализацией из таблицы

---

### 1.2 Automated Cold Email Campaign with Email Verification & SMTP

**Платформа:** n8n  
**Источник:** https://n8n.io/workflows/6758-automated-cold-email-campaign-with-google-sheets-email-verification-and-smtp/  
**Сложность:** Средняя  
**Время настройки:** 45-90 минут

**Описание:**  
Улучшенная версия базового sender — добавляет верификацию email перед отправкой, что снижает bounce rate до <2%.

**Архитектура:**
```
Google Sheets (список лидов)
    → Email Verification API (NeverBounce / ZeroBounce / Hunter Verifier)
    │   ├── Valid → SMTP Send
    │   └── Invalid → Google Sheets (пометить как невалидный)
    → SMTP (отправка персонализированного письма)
    → Google Sheets (статус: отправлено / invalid)
```

**Шаги workflow:**
1. Schedule Trigger (ежедневно в заданное время)
2. Google Sheets — получение необработанных лидов
3. Email Verifier Node — проверка адреса через API
4. IF Node — разветвление: valid / invalid
5. SMTP Node — отправка (только valid)
6. Wait Node — задержка между письмами (анти-спам)
7. Google Sheets — обновление статусов

**Инструменты:** Google Sheets, Email Verification API, SMTP  
**Что автоматизирует:** Верификацию + рассылку с отслеживанием статусов

---

### 1.3 Smart Email Outreach Sequence — AI-Powered & Customizable

**Платформа:** n8n  
**Источник:** https://n8n.io/workflows/2833-smart-email-outreach-sequence-ai-powered-and-customizable/  
**Сложность:** Средняя  
**Время настройки:** 1-2 часа

**Описание:**  
Трёхэтапная email-последовательность с AI-персонализацией через GPT-4o-mini (шаблон изначально создан с GPT-3.5, рекомендуется обновить до актуальной модели). Анализирует сайт компании через Jina.ai и генерирует уникальные письма для каждого лида. Отправляет первое письмо и два follow-up с интервалом в 3 дня каждый.

**Архитектура:**
```
Google Sheets (лиды с URL сайтов)
    → Jina.ai (парсинг сайта компании)
    → GPT-4o-mini (генерация персонализированного текста)
    → Gmail/SMTP (Email #1: первый контакт)
    → Wait 3 дня
    → Gmail/SMTP (Email #2: follow-up)
    → Wait 3 дня
    → Gmail/SMTP (Email #3: последний follow-up)
    → Google Sheets (обновление статуса)
```

**Шаги workflow:**
1. Trigger: новая строка в Google Sheets / Schedule
2. Jina.ai Reader — скрейпинг сайта компании
3. GPT-4o-mini — генерация subject + body письма (JSON output)
4. Gmail — отправка первого письма
5. Wait Node (72 часа)
6. Check for Reply — IMAP мониторинг ответов
7. IF ответ получен → стоп; иначе → follow-up #2
8. Wait + check + follow-up #3

**Инструменты:** Google Sheets, Jina.ai, OpenAI GPT-4o-mini (или Claude Haiku), Gmail/SMTP  
**Что автоматизирует:** 3-этапную AI-персонализированную последовательность с автоматическими follow-up

---

### 1.4 Apollo + AI + Instantly.ai — Lead Generation & Personalized Outreach

**Платформа:** n8n  
**Источник:** https://n8n.io/workflows/6983-automate-lead-generation-and-personalized-outreach-with-apollo-ai-and-instantlyai/  
**Сложность:** Средняя / Продвинутая  
**Время настройки:** 2-4 часа

**Описание:**  
Полный end-to-end pipeline: Apollo.io для поиска лидов → AI для персонализации → Instantly.ai для отправки кампании. Мониторинг ответов через API Instantly каждые 5 минут.

**Архитектура:**
```
Apollo.io (поиск лидов по фильтрам: отрасль, должность, размер компании)
    → ZeroBounce (верификация email)
    │   └── Invalid → отбросить
    → AI Model (генерация персонализированного тела письма)
    → Instantly.ai (создание лида в кампании + добавление персонализированного сообщения)
    → Instantly API Polling (каждые 5 мин)
    │   └── Positive Reply → Slack Notification + CRM Update
```

**Шаги workflow:**
1. Apollo People Search — поиск по ICP-фильтрам
2. ZeroBounce — верификация только после квалификации (экономия кредитов)
3. AI генерация — персонализированное тело письма на основе данных лида
4. Instantly.ai API — добавление лида в активную кампанию
5. Schedule Trigger (каждые 5 мин) — polling Instantly API на новые ответы
6. Classification — позитивный / негативный / нейтральный ответ
7. Slack + CRM — уведомление и запись контакта

**Инструменты:** Apollo.io, ZeroBounce, OpenAI/Anthropic, Instantly.ai, Slack, CRM  
**Что автоматизирует:** Полный цикл от поиска лида до мониторинга ответов

---

### 1.5 Cold Email Icebreaker Generator (Apify + GPT-4 + Website Scraping)

**Платформа:** n8n  
**Источник:** https://n8n.io/workflows/5388-cold-email-icebreaker-generator-with-apify-gpt-4-and-website-scraping/  
**Сложность:** Средняя  
**Время настройки:** 1-2 часа

> **Примечание по модели:** Шаблон n8n изначально создан с GPT-4. URL шаблона изменить нельзя. При использовании замените модель на `gpt-4.1-mini` (OpenAI) или `claude-haiku-4-5` (Anthropic) — они дешевле и быстрее.

**Описание:**  
Генерирует гиперперсонализированные открывающие строки (icebreaker) для cold email на основе парсинга сайта компании. Не отправляет email самостоятельно — создаёт контент для других инструментов.

**Архитектура:**
```
Список лидов (Google Sheets / CSV)
    → Apify Actor (парсинг сайта компании: About, Blog, News)
    → AI (GPT-4.1-mini / claude-haiku-4-5 — анализ контента → 1-sentence icebreaker)
    → Google Sheets (запись icebreaker рядом с данными лида)
    → [передача в Instantly / Lemlist / SMTP для отправки]
```

**Шаги workflow:**
1. Input: список URL сайтов компаний
2. Apify Web Scraper — сбор текстового контента со страниц
3. AI (gpt-4.1-mini или claude-haiku-4-5) — написание краткого (1 предложение) персонального вступления
4. Output: Google Sheets с заполненной колонкой icebreaker

**Инструменты:** Apify, OpenAI (gpt-4.1-mini), Google Sheets  
**Что автоматизирует:** Генерацию персонализированных icebreaker'ов в масштабе

---

### 1.6 Personalized Cold Email System (Google Gemini + Telegram Approval + Google Sheets)

**Платформа:** n8n  
**Источник:** https://n8n.io/workflows/9267-personalized-cold-email-system-with-google-gemini-telegram-approval-and-google-sheets/  
**Сложность:** Средняя  
**Время настройки:** 1.5-2.5 часа

**Описание:**  
Human-in-the-loop система: AI генерирует письмо → отправляет на одобрение в Telegram → после approve отправляет. Идеально для команд, которым нужен контроль качества.

**Архитектура:**
```
Google Sheets (список лидов)
    → Google Gemini (генерация персонализированного draft письма)
    → Telegram Bot (отправка draft на одобрение менеджеру)
    │   ├── Approve → SMTP/Gmail (отправка)
    │   └── Reject → Google Sheets (статус: rejected)
    → Google Sheets (логирование результатов)
```

**Шаги workflow:**
1. Schedule / Manual Trigger
2. Google Sheets — чтение данных лида
3. Gemini AI — генерация полного письма (тема + тело)
4. Telegram — отправка draft с кнопками [Approve] / [Reject]
5. Webhook wait — ожидание решения
6. Conditional routing — approve → отправить / reject → пропустить
7. Google Sheets — обновление статуса + метрики

**Инструменты:** Google Sheets, Google Gemini AI, Telegram Bot, Gmail/SMTP  
**Что автоматизирует:** AI-генерацию с человеческим контролем перед отправкой

---

### 1.7 B2B Outreach: LinkedIn → Email Sequence (GPT + AnyMailFinder + Perplexity)

**Платформа:** n8n  
**Источник:** https://n8n.io/workflows/7929-b2b-outreach-automation-linkedin-to-email-sequence-with-gpt-anymailfinder-and-perplexity/  
**Сложность:** Продвинутая  
**Время настройки:** 3-5 часов

> **Примечание по модели:** Шаблон n8n изначально создан с GPT-4. При использовании замените модель на `gpt-4.1-mini` или `claude-sonnet-4-6` — они актуальнее и дешевле.

**Описание:**  
Превращает LinkedIn URL профиля в полностью персонализированную 5-шаговую email-последовательность. Использует Perplexity для исследования компании и AnyMailFinder для нахождения email.

**Архитектура:**
```
LinkedIn Profile URLs (Google Sheets)
    → LinkedIn Scraper (данные профиля: должность, опыт, компания)
    → AnyMailFinder (поиск рабочего email по имени + компании)
    → Perplexity AI (исследование компании: новости, продукты, кейсы)
    → AI (gpt-4.1-mini / claude-sonnet-4-6 — 5-шаговый email sequence)
    → Google Sheets (запись всей последовательности)
    → Email Platform (загрузка в Instantly / Smartlead для отправки)
```

**Шаги workflow:**
1. Input: список LinkedIn profile URLs
2. LinkedIn scraping через API/Apify
3. AnyMailFinder — нахождение verified business email
4. Perplexity — AI-исследование: последние новости, продукты, болевые точки компании
5. AI (gpt-4.1-mini или claude-sonnet-4-6) — генерация 5 писем со связанным narrative
6. Google Sheets — сохранение всей последовательности
7. Export → платформа рассылки

**Инструменты:** LinkedIn, AnyMailFinder, Perplexity AI, gpt-4.1-mini, Google Sheets  
**Что автоматизирует:** Полный pipeline от LinkedIn до готовой email-последовательности

---

### 1.8 Automated 4-Stage Email Follow-Up System (AI + Database Tracking)

**Платформа:** n8n  
**Источник:** https://n8n.io/workflows/9108-automated-4-stage-email-follow-up-system-with-ai-personalization-and-database-tracking/  
**Сложность:** Средняя / Продвинутая  
**Время настройки:** 2-4 часа

**Описание:**  
Полностью автоматизированная 4-этапная follow-up система с AI-персонализацией на каждом этапе и полным трекингом в базе данных. Автоматически определяет, на каком этапе находится лид.

**Архитектура:**
```
Database (NocoDB / Supabase / PostgreSQL)
    → Schedule Trigger (ежедневно)
    → Filter: лиды, которым нужен follow-up сегодня
    → AI Model (определение этапа 1/2/3/4 + генерация письма)
    → Email Service (SMTP / Gmail / Mailgun)
    → Database Update (дата следующего follow-up, статус)
    │   └── Reply Detected → стоп последовательности
```

**Шаги workflow:**
1. Daily Schedule Trigger
2. DB Query — лиды с pending follow-up
3. Stage Classifier — определение этапа (1-4)
4. AI Personalizer — уникальный текст для каждого этапа
5. Email Send — отправка
6. DB Update — stage++, next_followup_date = +3 дня
7. Reply Monitor (IMAP) — прекратить при ответе

**Инструменты:** База данных (NocoDB/Supabase), AI Model (GPT/Claude), Gmail/SMTP  
**Что автоматизирует:** 4-этапные follow-up с умным трекингом состояния

---

### 1.9 LinkedIn Profile Scraper + Personalized Outreach (PhantomBuster + GPT-4)

**Платформа:** n8n  
**Источник:** https://n8n.io/workflows/5069-linkedin-profile-scraper-and-personalized-outreach-using-phantombuster-gpt-4/  
**Сложность:** Средняя / Продвинутая  
**Время настройки:** 2-4 часа

> **Примечание по модели:** Шаблон n8n создан с GPT-4. При использовании замените модель на `gpt-4.1-mini` (OpenAI) или `claude-haiku-4-5` (Anthropic).

**Описание:**  
Собирает данные LinkedIn через PhantomBuster и генерирует персонализированные outreach-сообщения через AI на основе профессионального профиля каждого лида.

**Архитектура:**
```
LinkedIn Search URL / Sales Navigator List
    → PhantomBuster Actor (LinkedIn Profile Scraper)
    │   Данные: имя, должность, компания, опыт, LinkedIn summary
    → AI (gpt-4.1-mini / claude-haiku-4-5 — персонализированное сообщение)
    → Output (Google Sheets / Instantly / Lemlist)
```

**Шаги workflow:**
1. PhantomBuster — запуск LinkedIn scraper с заданными параметрами поиска
2. Wait для завершения Phantom
3. Fetch results — загрузка JSON с профилями
4. Loop — для каждого профиля
5. AI (gpt-4.1-mini или claude-haiku-4-5) — персонализация на основе headline, experience, company
6. Google Sheets — запись готовых сообщений

**Инструменты:** PhantomBuster, OpenAI gpt-4.1-mini, Google Sheets  
**Что автоматизирует:** LinkedIn prospecting + AI-персонализацию outreach  
**Примечание:** Требует соблюдения Terms of Service LinkedIn

---

### 1.10 AI Sales Agent — Fully Automated Email Handling & Lead Scoring

**Платформа:** n8n  
**Источник:** https://n8n.io/workflows/10128-ai-sales-agent-fully-automated-email-handling-and-lead-scoring-system/  
**Сложность:** Продвинутая  
**Время настройки:** 4-6 часов

**Описание:**  
Полностью автономный AI sales agent: обрабатывает входящие письма, скорит лидов (hot/warm/cold), автоматически отвечает и синхронизирует с CRM. Ежедневные отчёты с рекомендациями.

**Архитектура:**
```
Email Inbox (IMAP/Gmail)
    → AI Classifier (Claude/GPT: intent analysis, lead scoring)
    │   ├── Hot Lead → Immediate AI Reply + CRM Priority Flag
    │   ├── Warm Lead → Scheduled Follow-up + CRM Update
    │   └── Cold / Unsubscribe → Tag + Remove from sequence
    → CRM (HubSpot / Pipedrive / Salesforce) ← sync
    → Slack (уведомления о hot leads)
    → Schedule (ежедневный отчёт: open rate, reply rate, распределение лидов)
```

**Шаги workflow:**
1. IMAP Trigger — новое входящее письмо
2. GPT/Claude — извлечение intent + scoring (0-100)
3. Category routing: hot / warm / cold / bounce / unsubscribe
4. Auto-reply generation (для warm/hot) — контекстный ответ
5. CRM sync — создание/обновление контакта
6. Notification routing — Slack для горячих лидов
7. Daily report — агрегация метрик за день

**Инструменты:** Gmail/IMAP, OpenAI или Anthropic Claude, HubSpot/Pipedrive, Slack  
**Что автоматизирует:** Полную обработку входящей почты с AI-квалификацией

---

### 1.11 Bounce Email Management (Gmail + NocoDB)

**Платформа:** n8n  
**Источник:** https://n8n.io/workflows/10406-automate-bounce-email-management-for-lead-generation-with-gmail-and-nocodb/  
**Сложность:** Средняя  
**Время настройки:** 1-2 часа

**Описание:**  
Автоматически обрабатывает bounce-уведомления из Gmail, извлекает невалидные адреса и обновляет базу лидов. Отправляет ежедневную статистику bounce'ов в Slack.

**Архитектура:**
```
Gmail Inbox
    → IMAP Trigger (мониторинг входящих bounce-уведомлений)
    → Email Parser (извлечение failed email address из тела MAILER-DAEMON)
    → NocoDB (поиск лида по email)
    → NocoDB Update (статус: bounced, исключить из рассылок)
    → Slack (ежедневный Bounce Report: кол-во, причины)
```

**Шаги workflow:**
1. IMAP Trigger — входящее MAILER-DAEMON / delivery failed
2. Email content parser — regex extraction адреса
3. NocoDB query — найти запись лида
4. NocoDB update — пометить как bounced
5. Aggregate (daily) → Slack notification

**Инструменты:** Gmail, NocoDB (open-source Airtable), Slack  
**Что автоматизирует:** Автоматическую очистку списка лидов от bounce'ов

---

### 1.12 Tracking Cold Email Engagement Metrics (Smartlead + Google Sheets)

**Платформа:** n8n  
**Источник:** https://n8n.io/workflows/7710-tracking-cold-email-engagement-metrics-using-smartlead-and-google-sheets/  
**Сложность:** Начальная / Средняя  
**Время настройки:** 30-60 минут

**Описание:**  
Синхронизирует метрики email-кампаний из Smartlead в Google Sheets каждые 2 часа. Даёт живой дашборд без доступа к Smartlead для всей команды.

**Архитектура:**
```
Schedule Trigger (каждые 2 часа)
    → Smartlead API (campaign stats: opens, clicks, replies, bounces, unsubscribes)
    → Pagination Handler (offset/limit)
    → Google Sheets (appendOrUpdate — без дублей)
```

**Метрики:** lead_name, lead_email, lead_category, sequence_number, open_count, click_count, reply_time, is_bounced, is_unsubscribed

**Инструменты:** Smartlead, Google Sheets  
**Что автоматизирует:** Real-time синхронизацию аналитики кампаний

---

### 1.13 Personalized Cold Email Generator (Supabase + Smartlead + Google Gemini)

**Платформа:** n8n  
**Источник:** https://n8n.io/workflows/7713-personalized-cold-email-generator-with-supabase-smartlead-and-google-gemini-ai/  
**Сложность:** Средняя  
**Время настройки:** 1.5-3 часа

**Описание:**  
Генерирует персонализированные cold emails через Gemini AI на основе данных из Supabase и добавляет лидов в кампании Smartlead для автоматической рассылки.

**Архитектура:**
```
Supabase Database (CRM-данные лидов: компания, должность, pain points)
    → Google Gemini AI (генерация subject + body письма)
    → Smartlead API (создание/обновление лида в кампании)
    → Smartlead (автоматическая отправка + follow-up sequence)
```

**Инструменты:** Supabase, Google Gemini AI, Smartlead  
**Что автоматизирует:** AI-генерацию писем + загрузку в Smartlead кампании

---

### 1.14 LinkedIn to Gmail (Dumpling AI + GPT-4 + Dropcontact)

**Платформа:** n8n  
**Источник:** https://n8n.io/workflows/9129-linkedin-to-gmail-generate-cold-emails-with-dumpling-ai-gpt-4-and-dropcontact/  
**Сложность:** Средняя / Продвинутая  
**Время настройки:** 2-3 часа

> **Примечание по модели:** Шаблон n8n создан с GPT-4. При использовании замените модель на `gpt-4.1-mini` (OpenAI) или `claude-haiku-4-5` (Anthropic).

**Описание:**  
Из LinkedIn профиля → верифицированный email через Dropcontact → персонализированное письмо через AI → отправка через Gmail. Полный конвейер без ручного труда.

**Архитектура:**
```
LinkedIn Profile URL (input)
    → Dumpling AI (парсинг LinkedIn профиля без API ограничений)
    → Dropcontact (обогащение данных + нахождение/верификация email)
    → AI (gpt-4.1-mini / claude-haiku-4-5 — персонализированное письмо)
    → Gmail (отправка)
```

**Инструменты:** LinkedIn, Dumpling AI, Dropcontact, gpt-4.1-mini, Gmail  
**Что автоматизирует:** Полный pipeline LinkedIn → Email с AI-персонализацией

---

### 1.15 Cold Email Icebreakers (Perplexity Research + Claude Sonnet)

**Платформа:** n8n  
**Источник:** https://n8n.io/workflows/9629-generate-personalized-cold-email-icebreakers-with-perplexity-research-and-claude-sonnet/  
**Сложность:** Средняя  
**Время настройки:** 15-30 минут

**Описание:**  
Использует Perplexity для поиска актуальной информации о компании/персоне (новости, достижения, публикации), затем Claude Sonnet пишет гиперперсонализированный icebreaker. Обрабатывает 25 лидов за батч. Стоимость ~$0.02/лид.

**Архитектура:**
```
Google Sheets (лиды + company info)
    → Skip Filter (уже обработанные лиды)
    → Perplexity Sonar (web research: новости компании, публикации, достижения)
    → Claude Sonnet (написание icebreaker, ссылающегося на найденные факты)
    → Google Sheets (запись icebreaker)
    → Batch Loop (следующие 25 лидов)
```

**Инструменты:** Perplexity AI, Anthropic Claude Sonnet, Google Sheets  
**Что автоматизирует:** Исследование + написание персонализированных icebreaker'ов  
**Результат:** 2-3x выше response rate по сравнению с generic templates

---

### 1.16 Send Cold Outreach Emails + Follow-ups (Resend + Postgres + HubSpot)

**Платформа:** n8n  
**Источник:** https://n8n.io/workflows/12810-send-cold-outreach-emails-and-follow-ups-with-resend-postgres-and-hubspot/  
**Сложность:** Средняя  
**Время настройки:** 2-3 часа

**Описание:**  
3-этапный workflow: отправка через Resend (надёжный email delivery), хранение состояния в PostgreSQL, синхронизация с HubSpot CRM. Follow-up автоматически через 3 дня при отсутствии ответа.

**Архитектура:**
```
PostgreSQL (contact lists + campaign state)
    → Resend API (Email #1: initial outreach)
    → PostgreSQL Update (sent_at, next_followup = +3 days)
    → Schedule Trigger (ежедневно)
    → PostgreSQL Query (лиды для follow-up)
    → Resend API (Email #2/3: follow-ups)
    → HubSpot (sync: contact created/updated, interactions logged)
```

**Инструменты:** Resend (email delivery), PostgreSQL, HubSpot CRM  
**Что автоматизирует:** Structured outreach с CRM-трекингом и надёжной доставкой

---

### 1.17 Automatically Reply to Cold Emails (GPT-4 + Instantly.ai)

**Платформа:** n8n  
**Источник:** https://n8n.io/workflows/5700-automatically-reply-to-cold-emails-with-gpt-4-and-instantlyai/  
**Сложность:** Средняя  
**Время настройки:** 1-2 часа

> **Примечание по модели:** Шаблон n8n создан с GPT-4. При использовании замените модель на `gpt-4.1-mini` (OpenAI) или `claude-haiku-4-5` (Anthropic).

**Описание:**  
Детектирует позитивные ответы на cold emails в Instantly.ai и автоматически генерирует человекоподобные ответы через AI для ускорения бронирования встреч.

**Архитектура:**
```
Instantly.ai Webhook (событие: reply received)
    → Intent Classifier (AI: positive / negative / question / unsubscribe)
    │   ├── Positive → AI Generate Reply (move toward booking)
    │   │   → Instantly.ai API (send reply)
    │   │   → Slack (notify sales rep)
    │   ├── Question → AI Answer + Queue for review
    │   └── Unsubscribe → Mark in DB
```

**Инструменты:** Instantly.ai, gpt-4.1-mini, Slack  
**Что автоматизирует:** Автоматические ответы на позитивные ответы лидов

---

## Категория 2: Make.com Cold Email Сценарии

### 2.1 Make.com: AI Personalization Pipeline (Google Sheets + GPT + Apollo/Instantly)

**Платформа:** Make.com  
**Источник:** https://rsla.io/work/ai-cold-email-personalization  
**Сложность:** Начальная (3 модуля)  
**Время настройки:** 90 минут

**Описание:**  
Реальный кейс: 1200+ персонализированных cold emails в день. 3-модульный Make.com scenario. Повышение deliverability, снижение spam-флагов, реальный рост response rate.

**Архитектура:**
```
Module 1: Google Sheets Watcher
    (поля: business_name, company_one_liner, optional: LinkedIn headline, job_title, tech_stack)
    ↓
Module 2: OpenAI ChatGPT (одновременно):
    1. Сокращение имени компании: "TechFlow Solutions LLC" → "TechFlow"  
    2. Генерация icebreaker: 1 персонализированное предложение на основе данных лида
    ↓
Module 3: Google Sheets Update
    (запись shortened_name + icebreaker в ту же строку)
    → Apollo.io / Instantly.ai подхватывает обновлённую таблицу для рассылки
```

**Результаты:**
- 1200+ email/день при стоимости ~$0/email
- Запускается 6 дней в неделю автоматически
- Deliverability выросла, spam-флаги снизились

**Инструменты:** Google Sheets, OpenAI GPT, Apollo.io или Instantly.ai  
**Что автоматизирует:** Фабрику персонализированного контента для рассылки

---

### 2.2 Make.com: Instantly.ai Reply Handler + CRM Sync

**Платформа:** Make.com  
**Источник:** https://instantly.ai/blog/build-cold-email-workflows-with-zapier-and-make/  
**Сложность:** Средняя / Продвинутая  
**Время настройки:** 30-90 минут

**Описание:**  
Make.com сценарий для обработки ответов из Instantly.ai с маршрутизацией в CRM, Slack, AI-ответчиком и обработкой ошибок.

**Архитектура:**
```
Instantly.ai Webhook (событие: reply received / lead interested)
    → Make Router (ветвление по кампании / территории)
    → Data Operations:
    │   - Стандартизация имён
    │   - Парсинг подписей
    │   - Очистка телефонных полей
    → CRM (HubSpot / Salesforce / Pipedrive):
    │   - Search or Create Contact
    │   - Update Opportunity stage
    │   - Log activity + email preview
    → AI Reply Agent (авто-ответ на простые вопросы)
    → Slack (уведомление для human review на сложные случаи)
    → Error Workflow (push errors to queue, alert RevOps)
```

**Инструменты:** Instantly.ai, Make.com Router, HubSpot/Salesforce/Pipedrive, OpenAI, Slack  
**Что автоматизирует:** Intelligent reply handling с CRM-синхронизацией

---

## Категория 3: Zapier Cold Email Workflows

### 3.1 Zapier: AI Cold Email Personalizer (ChatGPT + Google Sheets + Snov.io)

**Платформа:** Zapier  
**Источник:** https://zapier.com/automation/use-case/using-ai-generate-personalized-cold-email-templates-based-on-recipient-data  
**Сложность:** Средняя  
**Время настройки:** 1-2 часа

**Описание:**  
Автоматически генерирует персонализированные шаблоны cold email на основе данных получателя. Два варианта Zap'ов: webhook → ChatGPT → Sheets/Snov.io, или RSS-feed → AI analysis → Teams notification.

**Архитектура (вариант 1):**
```
Webhooks by Zapier (входящие данные лида)
    → ChatGPT (генерация персонализированного email)
    → Google Sheets (сохранение результата)
    → Snov.io (обновление CRM-записи)
```

**Архитектура (вариант 2 — event-triggered):**
```
RSS by Zapier (новый пост в блоге / новость компании-цели)
    → Filter by Zapier (фильтрация по ключевым словам)
    → AI by Zapier (анализ + генерация letter связанной с событием)
    → Microsoft Teams (уведомление маркетинга)
```

**Инструменты:** Zapier Webhooks, ChatGPT/AI by Zapier, Google Sheets, Snov.io, RSS, Teams  
**Что автоматизирует:** Event-driven персонализацию cold email

---

### 3.2 Zapier: Mailshake Cold Email Automation

**Платформа:** Zapier  
**Источник:** https://zapier.com/blog/automate-mailshake/  
**Сложность:** Начальная  
**Время настройки:** 30-60 минут

**Описание:**  
Серия готовых Zap-шаблонов для Mailshake: добавление лидов из CRM, Google Sheets, форм → автоматический запуск кампаний. Популярные готовые Zap Templates.

**Популярные Zap Templates:**
- New HubSpot contact → Add to Mailshake campaign
- New Google Sheets row → Create Mailshake lead
- Mailshake click event → Update CRM
- Mailshake reply → Create Slack notification

**Инструменты:** Mailshake, HubSpot/Pipedrive/Salesforce, Google Sheets, Slack  
**Что автоматизирует:** Подачу лидов в Mailshake из любого источника

---

### 3.3 Zapier: Instantly.ai Complete Outbound Stack

**Платформа:** Zapier  
**Источник:** https://instantly.ai/blog/zapier-automation-guide/  
**Сложность:** Продвинутая  
**Время настройки:** 2-4 часа

**Описание:**  
Полный outbound stack через Zapier + Instantly: от захвата лида до CRM-атрибуции. Поддержка 8000+ Zapier-интеграций.

**Архитектура:**
```
Lead Source (форма, LinkedIn, реклама)
    → Zapier (обогащение через Clay / Persana AI)
    → Instantly.ai (добавление в кампанию)
    → Instantly Webhook (reply / bounce / open)
    → Zapier:
    │   ├── Positive Reply → CRM Deal Creation → Slack
    │   ├── Bounce → Remove from list
    │   └── No Response 14 days → Move to cold nurture
    → CRM (HubSpot / Salesforce / Pipedrive) ← атрибуция
```

**Инструменты:** Instantly.ai, Clay/Persana AI, HubSpot/Salesforce, Slack  
**Что автоматизирует:** End-to-end outbound с полной атрибуцией

---

## Категория 4: Activepieces Cold Email Flows

### 4.1 Activepieces: AI Sales Agent для Cold Email Outreach

**Платформа:** Activepieces (open-source, self-hosted)  
**Источник:** https://www.activepieces.com/blog/how-to-build-ai-sales-agents-for-cold-email-outreach  
**GitHub:** https://github.com/activepieces/activepieces  
**Сложность:** Средняя  
**Время настройки:** 1-3 часа

**Описание:**  
Open-source no-code платформа с visual builder для создания AI sales agents. Интеграции с 300+ инструментами. Human-like sending с рандомными интервалами, timezone-based sending windows, automatic reply detection.

**Архитектура:**
```
Trigger: New Lead (Google Sheets / HubSpot / Форма)
    → OpenAI / Gemini (генерация персонализированного письма)
    → Gmail / SMTP (отправка с рандомными задержками между письмами)
    → Conditional: Reply Detected?
    │   ├── Да → Stop sequence + Notify Slack
    │   └── Нет → Schedule Follow-up (timezone-aware)
    → CRM Update (HubSpot / Pipedrive)
```

**Ключевые фичи:**
- Human-like sending intervals (не burst-рассылка)
- Sending windows по timezone лида
- Automatic stop при получении ответа
- A/B тестирование шаблонов
- 300+ интеграций (включая Instantly, Google Sheets, HubSpot)

**Инструменты:** Google Sheets, OpenAI/Gemini, Gmail, HubSpot, Slack, Instantly  
**Что автоматизирует:** Полный cold email workflow с AI, защитой deliverability

---

## Категория 5: Custom Code / GitHub Projects

### 5.1 Email-automation (PaulleDemon) — Open Source Django Tool

**Платформа:** Python / Django / self-hosted  
**Источник:** https://github.com/PaulleDemon/Email-automation  
**Сложность:** Средняя / Продвинутая (требует DevOps)  
**Время настройки:** 4-8 часов

**Описание:**  
Open-source cold email outreach инструмент на Django. Полноценное веб-приложение с UI для управления кампаниями, шаблонами (Jinja2), расписанием (Celery), follow-up последовательностями.

**Архитектура:**
```
Django Web App (UI для управления кампаниями)
    → PostgreSQL (хранение контактов, шаблонов, статусов)
    → Celery + Redis (task queue для scheduled email sending)
    → SMTP (отправка через собственный mail server)
    → Jinja2 / Nunjucks (персонализация шаблонов с условной логикой)
```

**Стек:** Python 3.8+, Django, PostgreSQL, Redis, Celery, Jinja2, Tailwind CSS  
**Деплой:** Railway, Render, DigitalOcean  
**Что автоматизирует:** Полный email outreach cycle с UI-управлением

---

### 5.2 AI Agent for Cold Emails (Ionio-io) — LangChain Agent

**Платформа:** Python / LangChain / Jupyter  
**Источник:** https://github.com/Ionio-io/AI-agent-for-cold-emails  
**Сложность:** Продвинутая  
**Время настройки:** 3-6 часов

**Описание:**  
Автономный AI-агент на LangChain, который управляет inbox и автоматизирует cold email workflow для Smartlead кампаний. Обучается на истории переписки, чтобы писать в стиле пользователя.

**Архитектура:**
```
Past Email History
    → Knowledge Base (векторный индекс стиля/тона пользователя)
    → Email Classifier (категоризация входящих)
    → Apollo API (данные о лиде + компании)
    → Semantic Search (поиск похожих писем в KB)
    → OpenAI (генерация ответа в стиле пользователя)
    → Smartlead API (автоматическая отправка reply)
```

**Стек:** Python, LangChain, OpenAI API, Apollo API, Smartlead API, Jupyter  
**Что автоматизирует:** Классификацию + AI-ответы в стиле пользователя

---

## Категория 6: Process Engines (Kestra / Dagu)

### 6.1 Kestra — YAML Email Outreach Pipeline

**Платформа:** Kestra (open-source orchestration)  
**Источник:** https://kestra.io/plugins/plugin-email/io.kestra.plugin.email.mailsend  
**Сложность:** Продвинутая (требует DevOps / YAML знания)  
**Время настройки:** 4-8 часов

**Описание:**  
Kestra — production-grade workflow orchestrator с YAML-синтаксисом. Подходит для тяжёлых данных: enrichment больших баз лидов, ML-скоринг, batch sending. Email-плагин поддерживает SMTP/SendGrid, IMAP-триггер для мониторинга inbox.

**Пример YAML workflow:**
```yaml
id: cold-email-outreach
namespace: sales.outreach
triggers:
  - id: daily_trigger
    type: io.kestra.core.models.triggers.Schedule
    cron: "0 9 * * MON-FRI"
tasks:
  - id: fetch_leads
    type: io.kestra.plugin.scripts.python.Script
    script: |
      # Query Supabase/PostgreSQL for today's leads
      import psycopg2
      # ... fetch uncontacted leads
  - id: enrich_leads
    type: io.kestra.plugin.http.Request
    uri: https://api.hunter.io/v2/email-finder
    # Hunter.io email finding
  - id: generate_email
    type: io.kestra.plugin.scripts.python.Script
    script: |
      # Call OpenAI for personalization
      import openai
  - id: send_email
    type: io.kestra.plugin.email.MailSend
    from: outreach@company.com
    to: "{{ lead.email }}"
    host: smtp.sendgrid.net
    port: 587
    subject: "{{ generated.subject }}"
    htmlTextContent: "{{ generated.body }}"
  - id: update_crm
    type: io.kestra.plugin.http.Request
    # HubSpot / Pipedrive API update
```

**Инструменты:** Kestra, Python scripts, SMTP/SendGrid, Hunter.io, OpenAI, PostgreSQL  
**Что автоматизирует:** Production-grade batch outreach с полным observability (логи, метрики, ретраи)  
**Преимущество:** Built-in retry логика, error handling, мониторинг каждого шага

---

## Общая Таблица Сравнения

| # | Название | Платформа | URL | Сложность | Время настройки | AI | CRM | Bounce | Follow-up |
|---|----------|-----------|-----|-----------|-----------------|----|----|--------|-----------|
| 1 | Bulk Cold Email Sender | n8n | [6005](https://n8n.io/workflows/6005-automated-bulk-cold-email-sender-using-gmail-smtp-and-google-sheets/) | Начальная | 30-60 мин | Нет | Нет | Нет | Нет |
| 2 | Cold Email + Email Verification | n8n | [6758](https://n8n.io/workflows/6758-automated-cold-email-campaign-with-google-sheets-email-verification-and-smtp/) | Средняя | 45-90 мин | Нет | Нет | Да | Нет |
| 3 | Smart Outreach Sequence AI | n8n | [2833](https://n8n.io/workflows/2833-smart-email-outreach-sequence-ai-powered-and-customizable/) | Средняя | 1-2 ч | GPT-3.5 | Нет | Нет | 3-step |
| 4 | Apollo + AI + Instantly | n8n | [6983](https://n8n.io/workflows/6983-automate-lead-generation-and-personalized-outreach-with-apollo-ai-and-instantlyai/) | Продвинутая | 2-4 ч | Да | Да | Да | Да |
| 5 | Icebreaker Generator (Apify+GPT-4) | n8n | [5388](https://n8n.io/workflows/5388-cold-email-icebreaker-generator-with-apify-gpt-4-and-website-scraping/) | Средняя | 1-2 ч | GPT-4 | Нет | Нет | Нет |
| 6 | Gemini + Telegram Approval | n8n | [9267](https://n8n.io/workflows/9267-personalized-cold-email-system-with-google-gemini-telegram-approval-and-google-sheets/) | Средняя | 1.5-2.5 ч | Gemini | Нет | Нет | Нет |
| 7 | LinkedIn → Email Sequence (Perplexity+GPT) | n8n | [7929](https://n8n.io/workflows/7929-b2b-outreach-automation-linkedin-to-email-sequence-with-gpt-anymailfinder-and-perplexity/) | Продвинутая | 3-5 ч | GPT-4 | Нет | Нет | 5-step |
| 8 | 4-Stage Follow-Up System | n8n | [9108](https://n8n.io/workflows/9108-automated-4-stage-email-follow-up-system-with-ai-personalization-and-database-tracking/) | Продвинутая | 2-4 ч | Да | DB | Нет | 4-step |
| 9 | PhantomBuster + GPT-4 Outreach | n8n | [5069](https://n8n.io/workflows/5069-linkedin-profile-scraper-and-personalized-outreach-using-phantombuster-gpt-4/) | Продвинутая | 2-4 ч | GPT-4 | Нет | Нет | Нет |
| 10 | AI Sales Agent + Lead Scoring | n8n | [10128](https://n8n.io/workflows/10128-ai-sales-agent-fully-automated-email-handling-and-lead-scoring-system/) | Продвинутая | 4-6 ч | Да | Да | Да | Да |
| 11 | Bounce Management (Gmail+NocoDB) | n8n | [10406](https://n8n.io/workflows/10406-automate-bounce-email-management-for-lead-generation-with-gmail-and-nocodb/) | Средняя | 1-2 ч | Нет | NocoDB | Да | Нет |
| 12 | Smartlead Analytics Dashboard | n8n | [7710](https://n8n.io/workflows/7710-tracking-cold-email-engagement-metrics-using-smartlead-and-google-sheets/) | Начальная | 30-60 мин | Нет | Sheets | Да | Нет |
| 13 | Gemini + Supabase + Smartlead | n8n | [7713](https://n8n.io/workflows/7713-personalized-cold-email-generator-with-supabase-smartlead-and-google-gemini-ai/) | Средняя | 1.5-3 ч | Gemini | Supabase | Нет | Да |
| 14 | LinkedIn → Gmail (Dropcontact+GPT-4) | n8n | [9129](https://n8n.io/workflows/9129-linkedin-to-gmail-generate-cold-emails-with-dumpling-ai-gpt-4-and-dropcontact/) | Продвинутая | 2-3 ч | GPT-4 | Нет | Нет | Нет |
| 15 | Icebreakers (Perplexity+Claude) | n8n | [9629](https://n8n.io/workflows/9629-generate-personalized-cold-email-icebreakers-with-perplexity-research-and-claude-sonnet/) | Средняя | 15-30 мин | Claude | Нет | Нет | Нет |
| 16 | Resend + Postgres + HubSpot | n8n | [12810](https://n8n.io/workflows/12810-send-cold-outreach-emails-and-follow-ups-with-resend-postgres-and-hubspot/) | Средняя | 2-3 ч | Нет | HubSpot | Нет | Да |
| 17 | Auto-Reply to Cold Emails (GPT+Instantly) | n8n | [5700](https://n8n.io/workflows/5700-automatically-reply-to-cold-emails-with-gpt-4-and-instantlyai/) | Средняя | 1-2 ч | GPT-4 | Нет | Нет | Да |
| 18 | Make.com: AI Personalization 1200/day | Make.com | [rsla.io](https://rsla.io/work/ai-cold-email-personalization) | Начальная | 90 мин | GPT | Нет | Нет | Нет |
| 19 | Make.com: Instantly Reply Handler | Make.com | [instantly.ai](https://instantly.ai/blog/build-cold-email-workflows-with-zapier-and-make/) | Продвинутая | 30-90 мин | AI | Да | Нет | Нет |
| 20 | Zapier: ChatGPT + Snov.io | Zapier | [zapier.com](https://zapier.com/automation/use-case/using-ai-generate-personalized-cold-email-templates-based-on-recipient-data) | Средняя | 1-2 ч | GPT | Snov.io | Нет | Нет |
| 21 | Zapier: Mailshake Templates | Zapier | [zapier.com](https://zapier.com/blog/automate-mailshake/) | Начальная | 30-60 мин | Нет | Да | Нет | Нет |
| 22 | Zapier: Instantly Full Stack | Zapier | [instantly.ai](https://instantly.ai/blog/zapier-automation-guide/) | Продвинутая | 2-4 ч | AI | Да | Да | Да |
| 23 | Activepieces: AI Sales Agent | Activepieces | [activepieces.com](https://www.activepieces.com/blog/how-to-build-ai-sales-agents-for-cold-email-outreach) | Средняя | 1-3 ч | Да | HubSpot | Нет | Да |
| 24 | Email-automation Django (GitHub) | Python/Django | [github.com](https://github.com/PaulleDemon/Email-automation) | Продвинутая | 4-8 ч | Нет | DB | Нет | Да |
| 25 | AI Agent for Cold Emails (LangChain) | Python/LangChain | [github.com](https://github.com/Ionio-io/AI-agent-for-cold-emails) | Продвинутая | 3-6 ч | GPT | Нет | Нет | Нет |
| 26 | Kestra YAML Email Pipeline | Kestra | [kestra.io](https://kestra.io/plugins/plugin-email) | Продвинутая | 4-8 ч | Да | Да | Да | Да |

---

## Ключевые Паттерны и Инсайты

### Архитектурные паттерны, встречающиеся чаще всего:

**1. Источник лидов:**
- Apollo.io — самый популярный B2B database (210M+ контактов)
- LinkedIn (через PhantomBuster, Apify, Dumpling AI)
- Google Sheets (для работы с готовыми списками)
- HubSpot / CRM (для обработки inbound лидов)

**2. Email Enrichment & Verification:**
- Hunter.io — поиск + верификация email по домену
- Dropcontact — обогащение из LinkedIn данных
- ZeroBounce / NeverBounce — верификация deliverability
- AnyMailFinder — email по LinkedIn профилю

**3. AI Персонализация:**
- GPT-4 / GPT-4o — наиболее распространённый
- Claude Sonnet (Anthropic) — используется для icebreaker'ов
- Google Gemini — бесплатный tier привлекателен
- Perplexity — для real-time web research о компании

**4. Email Delivery:**
- Instantly.ai — для холодных кампаний с warmup
- Smartlead — популярная альтернатива
- Gmail/SMTP — для небольших объёмов
- Resend / Mailgun — для надёжной delivery
- Lemlist — multi-channel (email + LinkedIn)

**5. Отслеживание & CRM:**
- Google Sheets — наиболее распространённый трекинг
- HubSpot — наиболее популярная CRM интеграция
- NocoDB / Supabase — для self-hosted решений
- PostgreSQL — для production-grade трекинга

### Рекомендации для B2B Marketing Analytics компании:

**Оптимальный stack для быстрого старта (1-2 недели):**
```
Apollo.io (лиды) 
→ n8n workflow #9629 (Perplexity + Claude Sonnet icebreakers)
→ Instantly.ai (отправка + warmup)
→ n8n workflow #7710 (Smartlead/Instantly analytics → Google Sheets)
→ n8n workflow #5700 (auto-reply на позитивные ответы)
```

**Оптимальный stack для масштаба (1-2 месяца):**
```
Clay.com (enrichment из 100+ источников)
→ n8n (оркестрация + AI персонализация через Claude/GPT)
→ Instantly.ai (отправка через несколько прогретых доменов)
→ HubSpot (CRM + deal pipeline)
→ n8n (bounce handling + unsubscribe management)
```

---

## Дополнительные Ресурсы

### Коллекции шаблонов n8n на GitHub:
- https://github.com/enescingoz/awesome-n8n-templates — 280+ готовых шаблонов
- https://github.com/Danitilahun/n8n-workflow-templates — 2053 workflow с поиском
- https://github.com/nusquama/n8nworkflows.xyz — каталог с категориями
- https://github.com/lucaswalter/n8n-ai-automations — AI automation workflows

### Специализированные B2B lead enrichment + cold email GitHub проекты:
- https://github.com/PaulleDemon/Email-automation — open-source Django tool
- https://github.com/Ionio-io/AI-agent-for-cold-emails — LangChain inbox agent
- https://github.com/Olshansk/ColdEmailer — mass sending + stats + follow-ups

### Make.com Blueprints:
- https://automatewithmax.com/templates/ — бесплатные Make.com blueprints
- https://www.get-blueprint.com/ — дополнительные Make.com шаблоны

### Платформы для cold email sending (нужны для интеграции с n8n):
- https://instantly.ai — warmup + отправка + 450M contacts
- https://smartlead.ai — гибкие кампании + analytics
- https://lemlist.com — multi-channel + персонализированные изображения
- https://woodpecker.co — B2B cold email + follow-up sequences
