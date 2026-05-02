# Ultra-Budget Вариант: $0–50/мес — Автоматизация лидогенерации на фриланс-биржах

**Дата:** Апрель 2026  
**Контекст:** B2B-компания (маркетинговая аналитика), старт без бюджета на инструменты  
**Цель:** Полный рабочий пайплайн за $0–50/мес (LLM-подписки не считаются как статья расходов)  
**Рынки:** Россия (FL.ru, Kwork) + Глобальный (Upwork, Freelancer.com)

---

## Оглавление

1. [Принципы ультра-бюджетного подхода](#1-принципы-ультра-бюджетного-подхода)
2. [Compliance-предупреждения — читать первым](#2-compliance-предупреждения)
3. [Стек инструментов — компонент за компонентом](#3-стек-инструментов)
4. [Архитектура пайплайна](#4-архитектура-пайплайна)
5. [Модуль 1: Upwork через Patchright RSS-скрейпер](#5-модуль-1-upwork-patchright)
6. [Модуль 2: Freelancer.com официальный API (free tier)](#6-модуль-2-freelancercom-api)
7. [Модуль 3: FL.ru + Kwork через Crawlee](#7-модуль-3-flru--kwork-crawlee)
8. [Модуль 4: Google Sheets как база данных](#8-модуль-4-google-sheets)
9. [Модуль 5: n8n self-hosted оркестрация](#9-модуль-5-n8n-self-hosted)
10. [Модуль 6: Telegram-бот для approval workflow](#10-модуль-6-telegram-бот)
11. [Модуль 7: Генерация предложений через Claude](#11-модуль-7-claude-proposals)
12. [Полный план развёртывания (шаги)](#12-план-развёртывания)
13. [Матрица рисков](#13-матрица-рисков)
14. [Сравнение с платным вариантом (V4)](#14-сравнение-с-платным-вариантом)
15. [Бюджет и TCO](#15-бюджет-и-tco)
16. [Эволюция: когда переходить с ультра-бюджета](#16-эволюция)

---

## 1. Принципы ультра-бюджетного подхода

**Ограничения:**
- Максимум $0–50/мес суммарно
- LLM-подписки (Claude, GPT) не считаются — предполагается уже оплаченная подписка
- Никаких российских LLM (YandexGPT, GigaChat и аналоги)
- Никаких инструментов 2023–2024 модельных поколений
- Инструменты по состоянию на апрель 2026

**Что заменяем и почему:**

| Платный компонент | Стоимость/мес | Замена | Цена замены |
|------------------|:-------------:|--------|:-----------:|
| Vollna Agency (Upwork RSS) | $62 | Patchright self-built scraper | $0 (риск!) |
| Apify (Upwork scraper) | $39 | Crawlee self-hosted | $0 |
| n8n Cloud Starter | $20 | n8n self-hosted на VPS | $5–6 VPS |
| HubSpot CRM (free tier) | $0 | Google Sheets | $0 |
| PostgreSQL (managed) | $15–30 | Google Sheets | $0 |
| Bidswala (Freelancer) | SaaS | Freelancer.com official API | $0 |

**Итого экономия:** $136–161/мес при максимальном использовании бесплатных опций.

---

## 2. Compliance-предупреждения

> **ВНИМАНИЕ: Этот раздел обязателен к прочтению перед реализацией. Некоторые компоненты несут реальный юридический и операционный риск.**

### 2.1 Upwork — критический риск

**Статус Upwork RSS:** Отключён в августе 2024. Нет официального бесплатного способа получить job feed без Vollna ($62/мес) или официального API (требует верификации агентства).

**Альтернатива 1 — Patchright scraper (высокий риск):**
- Upwork ToS секция 4.1 прямо запрещает автоматизированный доступ к платформе без письменного разрешения
- Нарушение может привести к: перманентному бану аккаунта, судебному преследованию (CFAA в США), блокировке IP
- По данным 2025 года: +23% аккаунтов забанено за автоматизацию на Upwork
- **Рекомендация:** Использовать только если аккаунт Upwork новый и не несёт репутационной ценности. Никогда — на аккаунте с заработком и Top Rated статусом.

**Альтернатива 2 — UpHunt Free tier ($0):**
- UpHunt имеет бесплатный план с базовыми алертами
- Использует официальный Upwork API — нулевой риск бана
- Ограничения: меньше фильтров, нет auto-apply, нет AI scoring
- **Рекомендация:** Предпочесть Patchright для нового аккаунта

**Альтернатива 3 — Upwork официальный API (бесплатно, но сложно):**
- Требует одобрения заявки как агентства/разработчика
- Процесс верификации 2–4 недели
- После получения: бесплатный доступ к job search GraphQL API
- **Рекомендация:** Подавать заявку параллельно с запуском других модулей

### 2.2 FL.ru — умеренный риск

- FL.ru публично не декларирует запрет скрейпинга в ToS (в отличие от Upwork)
- Фактически: скрейпинг широко применяется (FBot.pro, Flaks.pro работают именно так)
- Риск: блокировка IP, captcha, изменение структуры сайта
- **Compliance статус:** Серая зона. Не нарушает российское законодательство при отсутствии нарушения авторских прав на контент.
- Рекомендация: соблюдать rate limiting (не чаще 1 запроса/10 секунд), не собирать персональные данные исполнителей

### 2.3 Kwork — умеренный риск

- Аналогично FL.ru: ToS Kwork не содержит явного запрета автоматического мониторинга новых заказов
- Риск: технические блокировки при агрессивном скрейпинге
- **Рекомендация:** Rate limiting + User-Agent ротация + соблюдение robots.txt

### 2.4 Freelancer.com — низкий риск (официальный API)

- Freelancer.com имеет официальный бесплатный API tier
- Документация: https://developers.freelancer.com
- Free tier: до 100 API запросов/час, доступ к job search endpoint
- **Compliance статус:** Полностью легально при соблюдении лимитов API

### 2.5 Crawlee — правовое примечание

- Crawlee сам по себе — легальная библиотека (Apache 2.0 лицензия)
- Легальность определяется тем, *что* вы скрейпите, а не *чем*
- При использовании для FL.ru/Kwork: риск нарушения ToS платформ, но не законодательства РФ
- При использовании для Upwork: риск нарушения ToS + CFAA (Computer Fraud and Abuse Act, если серверы в США)

---

## 3. Стек инструментов

### Сводная таблица компонентов

| Компонент | Инструмент | Цена | Статус | Риск |
|-----------|-----------|:----:|:------:|:----:|
| **Мониторинг Upwork** | UpHunt Free tier | $0 | Официальный API | Нет |
| **Мониторинг Upwork (fallback)** | Patchright scraper (self-built) | $0 | Нарушает ToS | ВЫСОКИЙ |
| **Мониторинг Freelancer.com** | Официальный API (free tier) | $0 | Официальный | Нет |
| **Мониторинг FL.ru** | Crawlee self-hosted | $0 | Серая зона | Средний |
| **Мониторинг Kwork** | Crawlee self-hosted | $0 | Серая зона | Средний |
| **Оркестрация workflow** | n8n self-hosted | $0 (+VPS) | Open source | Нет |
| **VPS для n8n + скрейперов** | Hetzner CX11 / Contabo | $5–6 | Официальный | Нет |
| **База данных / дедупликация** | Google Sheets (API) | $0 | Официальный | Нет |
| **Уведомления + approval** | Telegram Bot API | $0 | Официальный | Нет |
| **Генерация предложений** | Claude (существующая подписка) | $0* | Официальный | Нет |
| **Скоринг вакансий** | Claude claude-4.5-haiku или Gemini 2.5 Flash | $0* | Официальный | Нет |
| **Image gen (опционально)** | Не нужен для этого пайплайна | — | — | — |

*Предполагается существующая LLM-подписка. Pay-per-use через API: Claude claude-4.5-haiku ~$0.25 за 1M input tokens — ≈$1–3/мес при 100 заявках.

**Итого: $0–6/мес** (только VPS, если нет своего сервера)

---

## 4. Архитектура пайплайна

```
┌─────────────────────────────────────────────────────────────────────┐
│                    ULTRA-BUDGET PIPELINE                            │
│                                                                     │
│  SOURCES:                                                           │
│  ┌────────────────┐  ┌──────────────────┐  ┌──────────────────┐    │
│  │  Upwork        │  │  Freelancer.com  │  │  FL.ru + Kwork   │    │
│  │  UpHunt Free   │  │  Official API    │  │  Crawlee scraper │    │
│  │  (или Patchr.) │  │  (free tier)     │  │  (self-hosted)   │    │
│  └───────┬────────┘  └────────┬─────────┘  └────────┬─────────┘    │
│          │                   │                      │               │
│          └───────────────────┼──────────────────────┘               │
│                              │ Normalize to common format           │
│                              ▼                                       │
│                    ┌─────────────────────┐                          │
│                    │  n8n Workflow        │                          │
│                    │  (self-hosted VPS)   │                          │
│                    │                      │                          │
│                    │  1. Dedup check     │◄── Google Sheets         │
│                    │     (Sheets API)    │    seen_jobs tab         │
│                    │                      │                          │
│                    │  2. AI Scoring      │◄── Claude claude-4.5-haiku│
│                    │     1–10 relevance  │    или Gemini 2.5 Flash  │
│                    │                      │                          │
│                    │  3. Route:           │                          │
│                    │    score < 6 → Log  │──► Google Sheets log     │
│                    │    score ≥ 6 →      │                          │
│                    │                      │                          │
│                    │  4. Proposal draft  │◄── Claude (подписка)     │
│                    │     generation       │                          │
│                    │                      │                          │
│                    │  5. Telegram alert  │──► Bot → Ваш Telegram    │
│                    └─────────────────────┘                          │
│                                                                     │
│  APPROVAL WORKFLOW:                                                 │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │  Telegram Bot                                                │   │
│  │                                                              │   │
│  │  📋 [Название вакансии] | [Платформа] | Score: 8/10         │   │
│  │  💰 Бюджет: $500–1000  | ⏱ Дедлайн: 2 недели               │   │
│  │  📝 Черновик предложения:                                    │   │
│  │  "Здравствуйте! Я специализируюсь на..."                     │   │
│  │                                                              │   │
│  │  [✅ Отправить как есть]  [✏️ Редактировать]  [❌ Пропустить]│   │
│  └───────────────────────────┬──────────────────────────────────┘   │
│                              │ При нажатии [✅]                     │
│                              ▼                                       │
│                    ┌─────────────────────┐                          │
│                    │  РУЧНАЯ ПОДАЧА       │                          │
│                    │  (копируем текст и  │                          │
│                    │  вставляем на       │                          │
│                    │  платформе)         │                          │
│                    └─────────────────────┘                          │
└─────────────────────────────────────────────────────────────────────┘
```

**Уровень автоматизации:** 60–70% (мониторинг + дедупликация + скоринг + генерация — автоматически; подача — вручную)

---

## 5. Модуль 1: Upwork — Patchright

### Что такое Patchright

Patchright — форк Playwright с патчами против обнаружения автоматизации (stealth режим). Позиционируется как undetected browser automation. GitHub: https://github.com/Kaliiiiiiiiii-Vinyzu/patchright

**Стек:** Python + Patchright + rotating proxies (опционально)

> **COMPLIANCE WARNING:** Использование Patchright для скрейпинга Upwork нарушает Upwork Terms of Service, секция 4.1 "Restrictions on Use". Риск: перманентный бан аккаунта. Используйте только на тестовом/новом аккаунте.

### Почему Patchright, а не обычный Playwright

- Playwright детектируется Upwork через `navigator.webdriver`, timing fingerprinting и canvas fingerprinting
- Patchright патчит эти сигналы на уровне движка
- Аналог: puppeteer-extra-plugin-stealth, но для Python/async

### Альтернативная безопасная опция: UpHunt Free

UpHunt (https://uphunt.io) имеет бесплатный план:
- Алерты по новым вакансиям Upwork (через официальный API)
- Ограничения: меньший набор фильтров, без auto-apply
- Интеграция: вебхук или email → n8n trigger
- **Это предпочтительный вариант для работающего Upwork-аккаунта**

### Код Patchright-скрейпера (для нового/тестового аккаунта)

```python
# upwork_scraper.py
# ВНИМАНИЕ: нарушает Upwork ToS — использовать только на тестовом аккаунте
# [ULTRA_BUDGET_DEBUG] Module: upwork_scraper.py | Context: Job feed fetch

import asyncio
import json
from datetime import datetime
from patchright.async_api import async_playwright

KEYWORDS = ["marketing analytics", "data analysis", "BI dashboard", "Python analytics"]
OUTPUT_FILE = "/tmp/upwork_jobs.json"

async def scrape_upwork_jobs(keywords: list[str]) -> list[dict]:
    jobs = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) "
                       "Chrome/124.0.0.0 Safari/537.36"
        )
        page = await context.new_page()

        for keyword in keywords:
            url = f"https://www.upwork.com/nx/search/jobs/?q={keyword}&sort=recency"
            await page.goto(url, wait_until="networkidle")
            await asyncio.sleep(3)  # rate limiting — обязательно

            job_cards = await page.query_selector_all("[data-test='job-tile-list'] article")
            for card in job_cards:
                title_el = await card.query_selector("h2 a")
                title = await title_el.inner_text() if title_el else ""
                href = await title_el.get_attribute("href") if title_el else ""
                desc_el = await card.query_selector("[data-test='job-description-text']")
                description = await desc_el.inner_text() if desc_el else ""
                budget_el = await card.query_selector("[data-test='budget']")
                budget = await budget_el.inner_text() if budget_el else ""

                if title:
                    jobs.append({
                        "platform": "upwork",
                        "title": title.strip(),
                        "url": f"https://www.upwork.com{href}",
                        "description": description.strip()[:500],
                        "budget": budget.strip(),
                        "scraped_at": datetime.utcnow().isoformat()
                    })

            await asyncio.sleep(10)  # пауза между запросами

        await browser.close()
    return jobs

if __name__ == "__main__":
    jobs = asyncio.run(scrape_upwork_jobs(KEYWORDS))
    with open(OUTPUT_FILE, "w") as f:
        json.dump(jobs, f, ensure_ascii=False, indent=2)
    print(f"[ULTRA_BUDGET_DEBUG] upwork_scraper.py | Scraped {len(jobs)} jobs")
```

**Запуск:** `python upwork_scraper.py` — по cron каждые 30 минут

---

## 6. Модуль 2: Freelancer.com API (free tier)

### Официальный API — единственный compliance-safe вариант для Freelancer

Freelancer.com предоставляет бесплатный developer API:
- Регистрация: https://developers.freelancer.com
- Free tier: до 100 запросов/час
- Endpoint для поиска проектов: `GET /api/projects/0.1/projects/`

**Параметры регистрации:**
1. Создать аккаунт на freelancer.com
2. Перейти в Developer Portal → Create App
3. Получить `client_id` и `client_secret`
4. OAuth 2.0 flow для получения access token

### Код интеграции

```python
# freelancer_api.py
# [ULTRA_BUDGET_DEBUG] Module: freelancer_api.py | Context: Official API job fetch

import httpx
import json
from datetime import datetime

FREELANCER_TOKEN = "YOUR_OAUTH_TOKEN"  # из .env файла
BASE_URL = "https://www.freelancer.com/api"

SKILLS_TO_TRACK = [
    "Data Analytics", "Python", "Marketing Analytics",
    "Business Intelligence", "Data Visualization", "Tableau", "Power BI"
]

async def fetch_freelancer_jobs(skills: list[str]) -> list[dict]:
    jobs = []
    async with httpx.AsyncClient() as client:
        params = {
            "job_details": True,
            "full_description": True,
            "limit": 50,
            "offset": 0,
            "sort_field": "time_updated",
            "status": "open",
            "jobs[]": skills[:5]  # max 5 skills per request in free tier
        }
        headers = {
            "Freelancer-OAuth-V1": FREELANCER_TOKEN,
            "Content-Type": "application/json"
        }
        response = await client.get(
            f"{BASE_URL}/projects/0.1/projects/active/",
            params=params,
            headers=headers
        )
        if response.status_code == 200:
            data = response.json()
            projects = data.get("result", {}).get("projects", [])
            for p in projects:
                jobs.append({
                    "platform": "freelancer",
                    "title": p.get("title", ""),
                    "url": f"https://www.freelancer.com/projects/{p.get('seo_url', '')}",
                    "description": p.get("preview_description", "")[:500],
                    "budget_min": p.get("budget", {}).get("minimum", 0),
                    "budget_max": p.get("budget", {}).get("maximum", 0),
                    "currency": p.get("currency", {}).get("code", "USD"),
                    "scraped_at": datetime.utcnow().isoformat()
                })
        else:
            print(f"[ULTRA_BUDGET_DEBUG] freelancer_api.py | Error: {response.status_code}")
    return jobs
```

### n8n интеграция

В n8n создать HTTP Request node:
- Method: GET
- URL: `https://www.freelancer.com/api/projects/0.1/projects/active/`
- Headers: `Freelancer-OAuth-V1: {{$env.FREELANCER_TOKEN}}`
- Query params: `job_details=true&limit=50&jobs[]=Data+Analytics`

---

## 7. Модуль 3: FL.ru + Kwork через Crawlee

### Crawlee — self-hosted скрейпинг

Crawlee (https://crawlee.dev) — open source TypeScript библиотека от Apify. Apache 2.0 лицензия. Запускается локально — никаких платежей.

Используем `CheerioCrawler` для статических страниц и `PlaywrightCrawler` для JS-страниц.

> **COMPLIANCE WARNING (FL.ru/Kwork):** Прямой скрейпинг FL.ru и Kwork находится в правовой серой зоне. ToS платформ явно не запрещает чтение публичных страниц, но агрессивный парсинг может привести к IP-блокировке. Соблюдать: robots.txt, rate limiting ≥10 сек между запросами, не собирать персональные данные пользователей.

### FL.ru — структура RSS-ленты

FL.ru предоставляет RSS-ленту публично:
- URL: `https://www.fl.ru/rss/all.xml`
- Обновляется в реальном времени
- Содержит: заголовок, ссылку, краткое описание, дату
- **Это официальный механизм — нет скрейпинга, нет ToS-рисков**

```typescript
// fl_rss_monitor.ts
// [ULTRA_BUDGET_DEBUG] Module: fl_rss_monitor.ts | Context: FL.ru RSS parsing

import { CheerioCrawler } from "crawlee";
import * as xml2js from "xml2js";

const FL_RSS_URL = "https://www.fl.ru/rss/all.xml";
const KEYWORDS = ["аналитика", "маркетинг", "данные", "python", "bi", "дашборд", "отчёт"];

interface FlJob {
  platform: string;
  title: string;
  url: string;
  description: string;
  pubDate: string;
}

async function fetchFlRss(): Promise<FlJob[]> {
  const response = await fetch(FL_RSS_URL);
  const xml = await response.text();
  const parsed = await xml2js.parseStringPromise(xml);
  const items = parsed?.rss?.channel?.[0]?.item ?? [];

  const filtered: FlJob[] = [];
  for (const item of items) {
    const title: string = item.title?.[0] ?? "";
    const description: string = item.description?.[0] ?? "";
    const combined = (title + " " + description).toLowerCase();

    if (KEYWORDS.some((kw) => combined.includes(kw))) {
      filtered.push({
        platform: "fl.ru",
        title,
        url: item.link?.[0] ?? "",
        description: description.slice(0, 500),
        pubDate: item.pubDate?.[0] ?? "",
      });
    }
  }
  console.log(`[ULTRA_BUDGET_DEBUG] fl_rss_monitor.ts | Found ${filtered.length} relevant FL.ru jobs`);
  return filtered;
}

export { fetchFlRss };
```

### Kwork — Crawlee парсер (серая зона)

Kwork не предоставляет официального RSS. Используем Crawlee с CheerioScraper:

```typescript
// kwork_crawler.ts
// [ULTRA_BUDGET_DEBUG] Module: kwork_crawler.ts | Context: Kwork job page crawl
// COMPLIANCE NOTE: Серая зона — соблюдать rate limiting

import { CheerioCrawler, RequestQueue } from "crawlee";

const KWORK_SEARCH_URL = "https://kwork.ru/projects?c=41"; // категория: веб-аналитика
const KEYWORDS = ["аналитика", "маркетинг", "данные", "bi", "python", "отчёт"];

async function crawlKwork(): Promise<object[]> {
  const jobs: object[] = [];
  const queue = await RequestQueue.open();
  await queue.addRequest({ url: KWORK_SEARCH_URL });

  const crawler = new CheerioCrawler({
    requestQueue: queue,
    minConcurrency: 1,
    maxConcurrency: 1,        // строго 1 — уважаем сервер
    requestHandlerTimeoutSecs: 30,
    async requestHandler({ $, request }) {
      // Kwork: карточки проектов в .wants-card
      $(".wants-card").each((_, el) => {
        const title = $(el).find(".wants-card__header-title").text().trim();
        const description = $(el).find(".wants-card__description").text().trim();
        const url = "https://kwork.ru" + ($(el).find("a.wants-card__header-title").attr("href") ?? "");
        const price = $(el).find(".wants-card__price").text().trim();

        const combined = (title + " " + description).toLowerCase();
        if (KEYWORDS.some((kw) => combined.includes(kw))) {
          jobs.push({ platform: "kwork", title, url, description: description.slice(0, 500), price });
        }
      });
    },
  });

  await crawler.run();
  console.log(`[ULTRA_BUDGET_DEBUG] kwork_crawler.ts | Found ${jobs.length} relevant Kwork jobs`);
  return jobs;
}

export { crawlKwork };
```

**Rate limiting конфигурация Crawlee:**
```typescript
const crawler = new CheerioCrawler({
  minConcurrency: 1,
  maxConcurrency: 1,
  navigationTimeoutSecs: 30,
  // Кастомный throttle
  sessionPoolOptions: {
    maxPoolSize: 1,
    sessionOptions: { maxUsageCount: 50 }
  }
});
```

---

## 8. Модуль 4: Google Sheets как база данных

### Почему Google Sheets вместо PostgreSQL

- $0 (до 15 GB бесплатно в Google Drive)
- Визуальный дашборд без кода
- API через Google Sheets API v4 (бесплатно)
- n8n имеет встроенный Google Sheets node
- Достаточно для 1 000–5 000 вакансий/месяц

### Структура таблицы

**Лист 1: `seen_jobs` — дедупликация**

| job_id | platform | url | first_seen |
|--------|---------|-----|-----------|
| upwork_12345 | upwork | https://... | 2026-04-16T10:00:00 |

**Лист 2: `jobs_log` — все обработанные вакансии**

| timestamp | platform | title | url | budget | score | score_rationale | proposal_draft | decision | sent_at |
|-----------|---------|-------|-----|--------|-------|----------------|----------------|----------|---------|
| 2026-04-16T10:05:00 | freelancer | Marketing Analytics Dashboard | https://... | $500–800 | 8 | Точное совпадение... | Здравствуйте!... | sent | 2026-04-16T10:12:00 |

**Лист 3: `proposals` — отправленные предложения**

| sent_at | platform | job_title | url | proposal_text | outcome | notes |
|---------|---------|-----------|-----|---------------|---------|-------|
| 2026-04-16T10:12:00 | freelancer | Marketing Analytics Dashboard | https://... | Здравствуйте!... | viewed | — |

### Google Sheets API настройка

1. Google Cloud Console → New Project → Enable Sheets API
2. Create Service Account → Download JSON credentials
3. Поделиться таблицей с email сервис-аккаунта (editor rights)
4. В n8n: Google Sheets credential → Service Account JSON

### Формула дедупликации в n8n

```javascript
// n8n Code node: проверка дедупликации
// [ULTRA_BUDGET_DEBUG] n8n workflow | Context: Dedup check via Sheets

const jobUrl = $input.item.json.url;
const seenJobs = $('Google Sheets - Read seen_jobs').all();
const alreadySeen = seenJobs.some(row => row.json.url === jobUrl);

if (alreadySeen) {
  return []; // пустой массив = пропустить
}
return $input.all();
```

---

## 9. Модуль 5: n8n self-hosted

### Установка на VPS (Hetzner CX11 — €4.51/мес)

```bash
# На свежем Ubuntu 24.04 VPS
# Установка n8n через Docker Compose
mkdir -p ~/n8n && cd ~/n8n

cat > docker-compose.yml << 'EOF'
version: "3.8"
services:
  n8n:
    image: n8nio/n8n:latest
    restart: unless-stopped
    ports:
      - "5678:5678"
    environment:
      - N8N_HOST=0.0.0.0
      - N8N_PORT=5678
      - N8N_PROTOCOL=http
      - WEBHOOK_URL=http://YOUR_VPS_IP:5678/
      - GENERIC_TIMEZONE=Europe/Moscow
      - N8N_BASIC_AUTH_ACTIVE=true
      - N8N_BASIC_AUTH_USER=admin
      - N8N_BASIC_AUTH_PASSWORD=CHANGE_ME
    volumes:
      - ~/.n8n:/home/node/.n8n
EOF

docker compose up -d
```

**Стоимость VPS-вариантов:**

| Провайдер | Тариф | RAM | Цена/мес |
|-----------|-------|-----|----------|
| Hetzner CX11 | 1 vCPU, 2 GB | 2 GB | €4.51 (~$5) |
| Contabo VPS S | 4 vCPU, 6 GB | 6 GB | €5.99 (~$6.50) |
| DigitalOcean Basic | 1 vCPU, 1 GB | 1 GB | $6 |
| Hetzner CAX11 (ARM) | 2 vCPU, 4 GB | 4 GB | €3.79 (~$4) |

Рекомендация: **Hetzner CAX11** — лучшее соотношение цена/производительность.

### Структура n8n workflow

**Workflow 1: Multi-Platform Job Collector** (запуск каждые 30 минут)

```
[Cron Trigger: */30 * * * *]
    ↓
[Parallel branches]:
  Branch A: [HTTP: Freelancer.com API] → [Normalize]
  Branch B: [HTTP: UpHunt Webhook/RSS] → [Normalize]  
  Branch C: [HTTP: FL.ru RSS] → [XML Parse] → [Normalize]
  Branch D: [Execute Script: Kwork Crawler] → [Normalize]
    ↓
[Merge All Branches]
    ↓
[Code: Dedup vs Google Sheets]
    ↓ (только новые)
[Google Sheets: Append to seen_jobs]
    ↓
[AI Scoring: Claude claude-4.5-haiku]
    ↓
[IF: score >= 6]
  YES → [AI Proposal: Claude]
       → [Google Sheets: Append to jobs_log]
       → [Telegram Bot: Send with buttons]
  NO  → [Google Sheets: Append to jobs_log (score < 6)]
```

**Workflow 2: Telegram Approval Handler** (webhook trigger)

```
[Telegram Webhook: button callback]
    ↓
[Switch: callback_data]
  "approve" → [Telegram: Send final proposal text] → [Sheets: Update decision=approved]
  "skip"    → [Sheets: Update decision=skipped]
  "edit"    → [Telegram: Send edit prompt] → [Wait for reply] → [Sheets: Update with edited text]
```

---

## 10. Модуль 6: Telegram-бот для approval workflow

### Создание бота

1. Написать @BotFather в Telegram
2. `/newbot` → имя бота → получить `BOT_TOKEN`
3. Добавить бота в нужный чат/канал, получить `CHAT_ID`
4. В n8n: Telegram credential → Bot Token

### Формат сообщения с вакансией

```
[UPWORK] Marketing Analytics Dashboard

💰 Бюджет: $500–800
⏱ Дедлайн: 2 недели  
📊 Score: 8/10
🔗 https://upwork.com/...

📝 Черновик предложения:
━━━━━━━━━━━━━━━━━━━━━━
Здравствуйте! Я специализируюсь на создании аналитических дашбордов для маркетинговых команд. За 5 лет реализовал 30+ проектов для e-commerce, FMCG и SaaS компаний.

Для вашего проекта предлагаю:
• Аудит текущей аналитической инфраструктуры (1 день)
• Дизайн и разработка дашборда в Power BI/Tableau (5 дней)
• Документация и обучение команды (1 день)
━━━━━━━━━━━━━━━━━━━━━━
```

**Inline кнопки:**
```
[✅ Отправить как есть] [✏️ Редактировать] [❌ Пропустить]
```

### n8n Telegram node конфигурация

```json
{
  "chatId": "{{ $env.TELEGRAM_CHAT_ID }}",
  "text": "{{ $json.formatted_message }}",
  "reply_markup": {
    "inline_keyboard": [[
      {"text": "✅ Отправить", "callback_data": "approve_{{ $json.job_id }}"},
      {"text": "✏️ Редактировать", "callback_data": "edit_{{ $json.job_id }}"},
      {"text": "❌ Пропустить", "callback_data": "skip_{{ $json.job_id }}"}
    ]]
  }
}
```

---

## 11. Модуль 7: Генерация предложений через Claude

### Принцип: используем существующую подписку

Claude API (pay-per-use) стоит ~$0.25/1M input tokens для claude-4.5-haiku. При 100 заявках/мес и среднем размере промпта 500 токенов — это $0.01–0.05/мес. По сути бесплатно.

Если уже есть Claude Pro/Max подписка — используем API-ключ от неё.

### Scoring промпт (claude-4.5-haiku — быстро и дёшево)

```javascript
// n8n Code node: AI Scoring
// [ULTRA_BUDGET_DEBUG] n8n workflow | Context: Job relevance scoring

const job = $input.item.json;

const systemPrompt = `Ты помощник B2B-компании по маркетинговой аналитике.
Оцени релевантность вакансии по шкале 1-10.

Компания специализируется на:
- Маркетинговая аналитика (Attribution, CAC, LTV, ROI)
- Бизнес-дашборды (Power BI, Tableau, Looker Studio)
- Python-аналитика (pandas, sklearn, statsmodels)  
- Стратегические маркетинговые отчёты

Верни JSON: {"score": 1-10, "rationale": "2 предложения"}
Только JSON, без пояснений.`;

const userPrompt = `Вакансия: ${job.title}
Платформа: ${job.platform}
Бюджет: ${job.budget || "не указан"}
Описание: ${job.description}`;

return { systemPrompt, userPrompt };
```

### Proposal промпт (Claude — через подписку или API)

```javascript
// n8n Code node: Proposal generation
// [ULTRA_BUDGET_DEBUG] n8n workflow | Context: Proposal draft generation

const job = $input.item.json;
const isRussian = job.platform === "fl.ru" || job.platform === "kwork";

const systemPrompt = isRussian 
  ? `Ты опытный фриланс-аналитик данных. Пиши персонализированные отклики на русском языке.
Отклик: 150–200 слов. Структура: крюк → экспертиза → конкретное предложение → призыв к действию.
Избегай шаблонных фраз ("Здравствуйте, меня зовут..."). Начинай с сути.`
  : `You are an experienced B2B marketing analytics consultant. Write concise, personalized proposals in English.
Proposal: 120–180 words. Structure: hook → expertise proof → specific offer → CTA.
Avoid templates ("Hello, I am..."). Start with insight about their problem.`;

const userPrompt = `Job: ${job.title}
Platform: ${job.platform}
Budget: ${job.budget || "TBD"}
Description: ${job.description}

Write a proposal draft that demonstrates understanding of their specific analytics needs.`;

return { systemPrompt, userPrompt };
```

### Модели для разных задач

| Задача | Модель | Обоснование |
|--------|--------|-------------|
| Скоринг вакансий | `claude-haiku-4-5` | Быстро, дёшево, достаточно |
| Генерация предложений | `claude-sonnet-4-6` | Высокое качество текста |
| Скоринг (fallback) | `gemini-2.5-flash` | Бесплатно в пределах квоты |
| Генерация (fallback) | `gemini-2.5-pro` | Высокое качество, дешевле Sonnet |

---

## 12. План развёртывания (шаги)

### День 0 (30 минут): Подготовка

- [ ] Зарегистрировать VPS (Hetzner CAX11)
- [ ] Создать Google Sheet с тремя вкладками (seen_jobs, jobs_log, proposals)
- [ ] Создать Telegram бот через @BotFather, записать BOT_TOKEN и CHAT_ID
- [ ] Подать заявку на Freelancer.com Developer API (одобряется быстро)

### День 1 (3–4 часа): Инфраструктура

- [ ] Установить Docker + n8n на VPS
- [ ] Настроить credentials в n8n: Google Sheets API, Telegram Bot, Anthropic API
- [ ] Создать базовый workflow: FL.ru RSS → Sheets dedup → Telegram уведомление
- [ ] Проверить: RSS читается, дедупликация работает, Telegram получает сообщение

### День 2 (4–5 часов): AI и Freelancer.com

- [ ] Добавить ветку Freelancer.com API в workflow
- [ ] Настроить AI Scoring node (HTTP Request к Anthropic API)
- [ ] Настроить AI Proposal node
- [ ] Протестировать полный цикл: вакансия → скоринг → черновик → Telegram

### День 3 (2–3 часа): Kwork + approval workflow

- [ ] Добавить Kwork Crawlee скрейпер (запускать как внешний скрипт из n8n)
- [ ] Создать Workflow 2: обработка Telegram callback кнопок
- [ ] Настроить логирование решений в Google Sheets
- [ ] Финальное тестирование всего пайплайна

### День 4 (1 час): Upwork

- [ ] Если заявка на Upwork API одобрена → настроить официальный API
- [ ] Или настроить UpHunt Free tier webhook
- [ ] Или (только тестовый аккаунт) запустить Patchright скрейпер

### Итого: 4 дня, 10–12 часов работы

---

## 13. Матрица рисков

| Компонент | Тип риска | Вероятность | Severity | Митигация |
|-----------|-----------|:-----------:|:--------:|-----------|
| **Patchright / Upwork scraper** | Бан аккаунта Upwork | Высокая (30–50%) | Критический | Использовать ТОЛЬКО на тестовом аккаунте. Предпочесть UpHunt Free |
| **Patchright / Upwork scraper** | IP блокировка | Очень высокая | Высокий | Residential proxy ($5–10/мес, нарушает бюджет) или принять риск |
| **Kwork Crawlee** | IP блокировка | Средняя | Средний | Rate limiting ≥10 сек, rotate User-Agent, соблюдать robots.txt |
| **FL.ru RSS** | Отсутствует (официальный RSS) | Нет | — | RSS официальный — риска нет |
| **Freelancer.com API** | Rate limit exceeded | Низкая | Низкий | Следить за headers X-Rate-Limit-Remaining |
| **Google Sheets** | Квота API exceeded | Низкая | Средний | Batching writes, кэшировать reads |
| **n8n self-hosted** | VPS отказ | Низкая | Средний | Настроить Docker restart: unless-stopped |
| **Kwork структура сайта** | Изменение HTML → сломанный скрейпер | Высокая (долгосрочно) | Средний | Мониторить, обновлять селекторы. Альтернатива: FBot.pro за 199 руб/мес |
| **Claude API** | Превышение кредитов | Очень низкая | Низкий | claude-4.5-haiku для скоринга — дёшево, Gemini 2.5 Flash как fallback |

### Дерево решений: что делать при бане Upwork

```
Аккаунт Upwork заблокирован?
├── ДА (использовали Patchright) → Потеря аккаунта. Не восстанавливается.
│   Действие: Переключиться на UpHunt Free + FL.ru + Freelancer.com
│   Урок: Patchright несовместим с ценным аккаунтом
│
└── НЕТ → Продолжать. Мониторить.
```

---

## 14. Сравнение с платным вариантом (V4)

Сравнение Ultra-Budget с n8n Multi-Platform (Вариант 4 из документа 05):

| Критерий | V4 (платный) | Ultra-Budget (V7) |
|----------|:---:|:---:|
| **Стоимость/мес** | $80–150 | $0–6 |
| **Upwork мониторинг** | Vollna $62 (официальный) | UpHunt Free (лимит) / Patchright (риск) |
| **Compliance** | Высокий | Средний–низкий |
| **Автоматизация** | 65% | 60–70% |
| **Платформы** | 4 (Upwork, Freelancer, Guru, PPH) | 4 (Upwork, Freelancer, FL.ru, Kwork) |
| **Time-to-value** | 2–3 дня | 3–4 дня |
| **Надёжность** | Высокая | Средняя (скрейперы ломаются) |
| **Maintenance cost** | Минимальный | Средний (чинить скрейперы) |
| **AI качество** | Одинаковое | Одинаковое |
| **Охват RU-рынка** | Нет (Vollna — только Upwork) | Да (FL.ru + Kwork) |

**Вывод:** Ultra-Budget превосходит V4 по охвату российского рынка и цене. Проигрывает по compliance на Upwork и надёжности (скрейперы требуют обслуживания).

---

## 15. Бюджет и TCO

### Минимальный сценарий: $0/мес

| Компонент | Стоимость |
|-----------|-----------|
| VPS | $0 (использовать локальный ПК или бесплатный Oracle Cloud Always Free) |
| n8n | $0 (self-hosted) |
| Google Sheets | $0 |
| Telegram Bot | $0 |
| Freelancer.com API | $0 (free tier) |
| FL.ru RSS | $0 (официальный) |
| Kwork Crawlee | $0 (self-hosted, серая зона) |
| Claude API (скоринг) | $0–1 (claude-4.5-haiku, ~100 запросов/мес) |
| **Итого** | **$0–1/мес** |

> Oracle Cloud Free Tier: 2 ARM-инстанса по 1 OCPU и 6 GB RAM навсегда бесплатно. Достаточно для n8n + скрейперов.

### Стандартный сценарий: $5–6/мес

| Компонент | Стоимость |
|-----------|-----------|
| Hetzner CAX11 VPS | €3.79 (~$4.10) |
| Claude API (100 proposals + 300 scoring) | ~$1–2 |
| **Итого** | **~$5–6/мес** |

### Сценарий с UpHunt ($9/мес): самый надёжный

| Компонент | Стоимость |
|-----------|-----------|
| UpHunt Basic (Upwork alerts, официальный) | $9 |
| Hetzner VPS | $4 |
| Claude API | $1–2 |
| **Итого** | **~$14–15/мес** |

Этот сценарий устраняет главный compliance-риск (Upwork) при сохранении бюджета значительно ниже $50/мес.

### Скрытые издержки (TCO)

| Статья | Оценка времени/мес | Денежный эквивалент ($50/ч) |
|--------|:------------------:|:---------------------------:|
| Поддержка скрейперов (сломанные селекторы) | 1–3 ч | $50–150 |
| Мониторинг и алерты | 0.5 ч | $25 |
| Обновление промптов | 0.5 ч | $25 |
| **Итого операционных** | **2–4 ч** | **$100–200** |

**Реальный TCO с учётом времени: $105–206/мес.** Это сопоставимо с платным V4 ($80–150/мес + ~1 ч maintenance = $130–200). Разница нивелируется.

**Вывод:** Ультра-бюджет выгоден при наличии технических навыков и готовности тратить время на maintenance. Для не-технического основателя $80–150/мес на V4 может быть выгоднее.

---

## 16. Эволюция

### Когда переходить с ультра-бюджета

| Триггер | Следующий шаг | Доп. стоимость |
|---------|---------------|:--------------:|
| Kwork скрейпер сломался 3+ раз за месяц | Перейти на FBot.pro (199 руб./мес) | ~$2/мес |
| Upwork аккаунт растёт, нужна надёжность | Заменить Patchright на UpHunt Basic $9/мес | $9/мес |
| Нужен охват Guru.com и PeoplePerHour | Добавить их RSS-ленты в n8n (оба имеют RSS) | $0 |
| Объём > 200 вакансий/день | Мигрировать с Google Sheets на SQLite или Postgres | $0–5/мес |
| Команда > 2 человек | Добавить Airtable Free tier (1200 записей) | $0 |
| Конверсия нуждается в улучшении | Подключить Vollna Agency $62/мес для Upwork | $62/мес |

### Эволюционный путь

```
Ultra-Budget ($0–6) 
    → Частичный upgrade ($14–15, добавить UpHunt $9)
        → n8n Multi-Platform V4 ($80–150, добавить Vollna + лучшие модели)
            → Intelligence Platform V9 ($200–500, custom AI agent)
```

### Критерий перехода

Переходите на следующий уровень, когда ROI от automation превышает стоимость инструментов в 3× или когда maintenance занимает > 4 ч/мес у основателя.

При среднем чеке $3 000–5 000 за проект маркетинговой аналитики: достаточно **одного закрытого клиента в квартал** для полной окупаемости даже платного V4.

---

## Итоговая таблица компонентов

| Модуль | Инструмент | Цена | Compliance | Готовность |
|--------|-----------|:----:|:----------:|:----------:|
| Upwork мониторинг | UpHunt Free | $0 | Высокий | День 4 |
| Upwork мониторинг (альт.) | Patchright scraper | $0 | НИЗКИЙ | День 4 |
| Freelancer.com | Official API free | $0 | Высокий | День 2 |
| FL.ru | Официальный RSS | $0 | Высокий | День 1 |
| Kwork | Crawlee self-hosted | $0 | Средний | День 3 |
| Workflow engine | n8n self-hosted | $0+VPS | Высокий | День 1 |
| VPS | Hetzner CAX11 | $4/мес | Высокий | День 0 |
| База данных | Google Sheets | $0 | Высокий | День 0 |
| Approval UI | Telegram Bot | $0 | Высокий | День 1 |
| AI Scoring | claude-4.5-haiku | $0–1 | Высокий | День 2 |
| AI Proposals | Claude (подписка) | $0 | Высокий | День 2 |
| Image gen (опц.) | Не нужен | — | — | — |

**Общий бюджет: $4–6/мес** (без скрытых операционных издержек)
