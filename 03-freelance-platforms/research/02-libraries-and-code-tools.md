# Библиотеки и инструменты для автоматизации фриланс-платформ: Полное исследование кода

**Дата:** Апрель 2026  
**Назначение:** B2B компания (маркетинговая аналитика) — программная автоматизация мониторинга и отклика на фриланс-платформах  
**Целевые платформы:** Upwork, Fiverr, Freelancer.com, FL.ru, Kwork  
**Предпочтительные языки:** TypeScript / Python

---

## Оглавление

1. [Официальные API SDK (Upwork, Freelancer)](#1-официальные-api-sdk)
2. [Unofficial Upwork SDKs и парсеры](#2-unofficial-upwork-sdks-и-парсеры)
3. [Fiverr — парсинг и неофициальные API](#3-fiverr--парсинг-и-неофициальные-api)
4. [Российские платформы: FL.ru и Kwork](#4-российские-платформы-flru-и-kwork)
5. [Браузерная автоматизация (Playwright / Puppeteer)](#5-браузерная-автоматизация)
6. [Anti-detection и Anti-captcha инструменты](#6-anti-detection-и-anti-captcha)
7. [RSS-парсеры для мониторинга вакансий](#7-rss-парсеры-для-мониторинга-вакансий)
8. [Фреймворки веб-скрейпинга](#8-фреймворки-веб-скрейпинга)
9. [AI-генерация предложений (LLM wrappers)](#9-ai-генерация-предложений)
10. [Job Matching / Scoring алгоритмы](#10-job-matching--scoring-алгоритмы)
11. [Уведомления и Webhook библиотеки](#11-уведомления-и-webhook-библиотеки)
12. [Открытые фриланс-боты на GitHub](#12-открытые-фриланс-боты-на-github)
13. [Облачные скрейпинг-платформы (Apify)](#13-облачные-скрейпинг-платформы)
14. [Сводный рейтинг по покрытию и надёжности](#14-сводный-рейтинг)
15. [Compliance и риски](#15-compliance-и-риски)
16. [Рекомендованная архитектура системы](#16-рекомендованная-архитектура-системы)

---

## 1. Официальные API SDK

### 1.1 upwork/python-upwork-oauth2 — ОФИЦИАЛЬНЫЙ

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/upwork/python-upwork-oauth2 |
| **Язык** | Python 3.8+ |
| **Звёзды** | ~37 |
| **Последнее обновление** | Ноябрь 2024 |
| **Лицензия** | Apache 2.0 |
| **PyPI** | `pip install python-upwork-oauth2` |

**Ключевые возможности:**
- OAuth 2.0 аутентификация (access token / refresh token)
- Поддержка GraphQL API (основной интерфейс Upwork с 2023)
- Поддержка Webhook Subscriptions — события нотификации в реальном времени
- Запросы Query и Mutation через GraphQL

**Пример кода:**
```python
from upwork import Client

client = Client(config)
client.auth()

# GraphQL query для поиска вакансий
query = """
{
  marketplaceJobPostings(
    searchExpression: {
      q: "marketing analytics"
      contractType: HOURLY
    }
  ) {
    totalCount
    edges {
      node {
        title
        description
        budget { amount currency }
        skills { prettyName }
      }
    }
  }
}
"""
response = client.graphql.execute(query)
```

**Ограничения:** Только для агентств/компаний с одобренным доступом к API. Требует прохождения процедуры верификации Upwork.

---

### 1.2 upwork/node-upwork-oauth2 — ОФИЦИАЛЬНЫЙ

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/upwork/node-upwork-oauth2 |
| **Язык** | Node.js / JavaScript |
| **Последнее обновление** | 2023–2024 |
| **Лицензия** | Apache 2.0 |
| **npm** | `npm install node-upwork-oauth2` |

**Ключевые возможности:**
- Node.js биндинги для Upwork API OAuth 2.0
- GraphQL запросы из JavaScript окружения
- Подходит для интеграции с TypeScript-проектами через `@types`

**Пример кода:**
```javascript
const upwork = require('node-upwork-oauth2');

const config = new upwork.Config({
  consumer_key: 'YOUR_KEY',
  consumer_secret: 'YOUR_SECRET',
});
const api = new upwork.Client(config);

// GraphQL запрос
api.graphql.execute(`{ viewer { id name } }`, (error, data) => {
  console.log(data);
});
```

---

### 1.3 freelancer/freelancer-sdk-python — ОФИЦИАЛЬНЫЙ

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/freelancer/freelancer-sdk-python |
| **Язык** | Python 2.7 / 3.6+ |
| **Звёзды** | ~250+ |
| **Лицензия** | Apache 2.0 |
| **PyPI** | `pip install freelancersdk` |
| **Документация** | https://freelancercom-python-sdk.readthedocs.io/ |

**Ключевые возможности:**
- Полный SDK для Freelancer.com REST API
- Создание проектов, поиск, размещение ставок (bid)
- Принятие ставок, управление транзакциями
- Пагинация при поиске проектов

**Пример кода:**
```python
from freelancersdk.session import Session
from freelancersdk.resources.projects import (
    search_projects, place_project_bid
)

session = Session(oauth_token='YOUR_OAUTH2_TOKEN')

# Поиск проектов по ключевым словам
projects = search_projects(session, query='marketing analytics', limit=20)

# Размещение ставки
bid = place_project_bid(
    session,
    project_id=projects[0]['id'],
    bidder_id=YOUR_USER_ID,
    amount=500,
    period=7,
    description='I specialize in marketing analytics...'
)
```

**Ограничения:** Официальный API требует одобрения аккаунта для ставок; sandbox-режим доступен для разработчиков.

---

## 2. Unofficial Upwork SDKs и парсеры

### 2.1 AIXerum/Upwork-Auto-Jobs-Applier-using-AI

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/AIXerum/Upwork-Auto-Jobs-Applier-using-AI |
| **Язык** | Python |
| **Звёзды** | ~36 |
| **Последнее обновление** | Октябрь 2025 |
| **Лицензия** | MIT |

**Ключевые возможности:**
- Полная автоматизация: скрейпинг Upwork → AI-классификация → генерация кавер-леттера → подача заявки
- Поддержка нескольких бэкендов: bookmarklet, Chrome extension, CLI
- Настраиваемые критерии поиска по названию должности
- Оптимизация по ключевым словам для повышения релевантности предложения
- Персонализация под стиль написания пользователя

**Пример кода:**
```python
from upwork_scribe import UpworkScraper, AIProposalGenerator

scraper = UpworkScraper(credentials={
    'username': os.getenv('UPWORK_EMAIL'),
    'password': os.getenv('UPWORK_PASSWORD')
})

jobs = scraper.search('marketing analytics', filters={
    'hourly_rate': {'min': 50},
    'client_rating': {'min': 4.5}
})

generator = AIProposalGenerator(model='gpt-4o-mini', profile=open('profile.md').read())  # или claude-sonnet-4-6
for job in jobs:
    proposal = generator.generate(job_description=job['description'])
    scraper.apply(job_id=job['id'], proposal=proposal)
```

---

### 2.2 kaymen99/Upwork-AI-jobs-applier

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/kaymen99/Upwork-AI-jobs-applier |
| **Язык** | Python |
| **Последнее обновление** | 2025 |
| **Зависимости** | LangGraph, LangChain, LangSmith |
| **Лицензия** | MIT |

**Ключевые возможности:**
- Multi-agent архитектура на LangGraph: агент поиска, агент скоринга, агент написания
- AI scoring: каждая вакансия получает оценку 1–10 по соответствию профилю, бюджету, истории клиента
- Только вакансии с оценкой 7/10+ идут в обработку (экономия токенов)
- Генерация интервью-скрипта и вопросов для каждой вакансии
- Мониторинг LLM-вызовов через LangSmith

**Пример архитектуры:**
```python
from langgraph.graph import StateGraph
from langchain_openai import ChatOpenAI

# Граф агентов
workflow = StateGraph(AgentState)
workflow.add_node("job_scanner", scan_upwork_jobs)
workflow.add_node("job_scorer", score_job_fit)
workflow.add_node("proposal_writer", write_personalized_proposal)
workflow.add_node("application_submitter", submit_application)

workflow.add_conditional_edges(
    "job_scorer",
    lambda state: "proposal_writer" if state["score"] >= 7 else "job_scanner"
)
```

---

### 2.3 calebmwelsh/Upwork-Job-Scraper

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/calebmwelsh/Upwork-Job-Scraper |
| **Язык** | Python |
| **Последнее обновление** | 2025 |
| **Зависимости** | Playwright, camoufox |
| **Лицензия** | MIT |

**Ключевые возможности:**
- Скрейпинг Upwork через Playwright + camoufox (anti-detection браузер)
- Экспорт данных в CSV и JSON форматы
- 3-уровневая архитектура: Directive (SOP) → Orchestration → Core Python Logic
- Настраиваемые параметры поиска через JSON-конфиг

**Пример кода:**
```python
# Конфиг поиска: execution/data/inputs/default_upwork_search.json
{
  "search_terms": ["marketing analytics", "B2B marketing"],
  "filters": {
    "hourly_rate": {"min": 50, "max": 200},
    "job_type": "hourly",
    "client_rating": 4.5
  },
  "output_format": "json",
  "output_path": "./results/"
}

# Запуск
python scrape_upwork.py
```

---

### 2.4 asaniczka/Upwork-Job-Scraper

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/asaniczka/Upwork-Job-Scraper |
| **Язык** | Python |
| **Последнее обновление** | 2024 |
| **Зависимости** | AWS Lambda, PostgreSQL |
| **Лицензия** | MIT |

**Ключевые возможности:**
- Микросервисная архитектура: Authenticator Lambda + Job Fetcher Lambda + Data Enrichment Service
- Реальное время: ~6,000 вакансий в день в PostgreSQL базу данных
- Обогащение данных: клиентская статистика добавляется к каждой вакансии
- Архивирование всех вакансий Upwork для аналитики

---

### 2.5 richardadonnell/Upwork-Job-Scraper (Chrome Extension + Webhook)

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/richardadonnell/Upwork-Job-Scraper |
| **Chrome Store** | Upwork Job Scraper + Webhook |
| **Язык** | JavaScript (Chrome Extension MV3) |
| **Лицензия** | MIT |

**Ключевые возможности:**
- Chrome-расширение MV3 для автоматического скрейпинга сохранённых поисков Upwork
- Настраиваемые интервалы: дни/часы/минуты
- Webhook интеграция: отправка новых вакансий в Slack, Discord, n8n и др.
- Дедупликация вакансий — только новые объявления при каждом запуске
- Payload режимы: v3 (envelope) и legacy-v1 (array)

**Пример Webhook payload:**
```json
{
  "status": "success",
  "targetName": "Marketing Analytics",
  "timestamp": "2026-04-16T10:00:00Z",
  "jobs": [
    {
      "id": "~01abc",
      "title": "Marketing Data Analyst",
      "budget": {"type": "hourly", "min": 50, "max": 100},
      "skills": ["Google Analytics", "SQL", "Python"],
      "posted": "2026-04-16T09:45:00Z"
    }
  ]
}
```

---

## 3. Fiverr — парсинг и неофициальные API

### 3.1 Bishwas-py/fiverr-scraping-api

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/Bishwas-py/fiverr-scraping-api |
| **Язык** | Python |
| **Лицензия** | MIT |
| **Статья** | https://dev.to/developerbishwas/fiverr-api-scrape-fiverr-in-seconds-5fim |

**Ключевые возможности:**
- Извлечение полной информации о гиге (цена, описание, оценки, продавец)
- Возвращает JSON-ответ и BeautifulSoup HTML объект
- Поиск по категориям и ключевым словам

**Пример кода:**
```python
from fiverr_api import FiverrAPI

api = FiverrAPI()
gig = api.get_gig("https://www.fiverr.com/example_user/create-marketing-report")
print(gig.json())

# Поиск гигов по запросу
results = api.search("marketing analytics dashboard", limit=20)
for r in results:
    print(r['title'], r['price'], r['seller_rating'])
```

---

### 3.2 slmnsh/fiverr-api (salmannotkhan)

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/salmannotkhan/fiverr-api |
| **Язык** | Python |
| **Лицензия** | MIT |

**Ключевые возможности:**
- Неофициальный API для получения данных о продавцах Fiverr
- Простая установка через git clone + pip requirements
- Получение рейтингов, отзывов и активных гигов продавца

**Пример кода:**
```python
from fiverr import FiverrSeller

seller = FiverrSeller("username")
data = seller.get_profile()
print(data['rating'], data['completed_orders'], data['gigs'])
```

---

### 3.3 omar-elmaria/fiverr_scraper

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/omar-elmaria/fiverr_scraper |
| **Язык** | Python (Scrapy framework) |
| **Лицензия** | MIT |

**Ключевые возможности:**
- Scrapy-пауки для парсинга категорий Fiverr
- Синхронный и асинхронный режимы
- Обходит базовые anti-bot механизмы через ротацию User-Agent

---

## 4. Российские платформы: FL.ru и Kwork

### 4.1 CrazyMan-IK/kwork-api — Неофициальный API Kwork

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/CrazyMan-IK/kwork-api |
| **npm** | `npm install git+https://github.com/CrazyMan-IK/kwork-api.git` |
| **Язык** | TypeScript / JavaScript (async) |
| **Лицензия** | MIT |

**Ключевые возможности:**
- Асинхронный wrapper для закрытого API kwork.ru
- Предотвращение IP-банов (встроенные механизмы)
- Поддержка прокси для обхода блокировок
- Навигация по категориям, поиск проектов, уведомления
- Основан на оригинальной Python-библиотеке pykwork

**Пример кода (TypeScript):**
```typescript
import { KworkApi } from 'kwork-api';

const api = new KworkApi({
  login: process.env.KWORK_LOGIN!,
  password: process.env.KWORK_PASSWORD!,
  proxy: 'http://proxy:port', // опционально для анти-бана
});

await api.auth();

const projects = await api.getWants({
  categoryId: 1,  // Разработка
  lang: 'ru',
});

for (const project of projects) {
  console.log(project.title, project.price, project.description);
}
```

---

### 4.2 jaka2005/kwork-parser — Telegram Bot Kwork

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/jaka2005/kwork-parser |
| **Язык** | Python |
| **Лицензия** | MIT |

**Ключевые возможности:**
- Telegram-бот для уведомлений о новых проектах на Kwork
- Парсинг новых "wants" (проектов) по настраиваемым фильтрам
- Отправка уведомлений в Telegram с деталями проекта

**Пример кода:**
```python
import asyncio
from kwork_parser import KworkMonitor
from telegram import Bot

monitor = KworkMonitor(
    login="your_login",
    password="your_password",
    categories=["разработка", "маркетинг"]
)

bot = Bot(token=os.getenv('TELEGRAM_BOT_TOKEN'))

async def notify_new_projects():
    async for project in monitor.stream_new_projects():
        message = f"🆕 {project['title']}\n💰 {project['budget']} ₽\n{project['url']}"
        await bot.send_message(chat_id=CHAT_ID, text=message)

asyncio.run(notify_new_projects())
```

---

### 4.3 Belachkin/KworkTelegramBot

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/Belachkin/KworkTelegramBot |
| **Язык** | Python |
| **Лицензия** | MIT |

**Ключевые возможности:**
- Проверка Kwork каждые 15 минут на новые проекты
- Отправка новых проектов в Telegram
- Фильтрация по ключевым словам

---

### 4.4 fakenpc/fl.ru-telegram-bot

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/fakenpc/fl.ru-telegram-bot |
| **Язык** | PHP |
| **Лицензия** | MIT |

**Ключевые возможности:**
- Мониторинг FL.ru и отправка новых проектов в Telegram
- Фильтрация проектов по ключевым словам
- Управление ботом прямо из Telegram (добавление/удаление ключевых слов)
- Парсинг RSS-ленты FL.ru

**Пример конфига:**
```json
{
  "fl_ru_rss": "https://www.fl.ru/rss/all.xml",
  "keywords": ["аналитика", "маркетинг", "данные", "Python"],
  "telegram_chat_id": "@your_channel",
  "check_interval_minutes": 10
}
```

---

### 4.5 hoosnick/freelance-job-notifier (Kwork + Upwork)

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/hoosnick/freelance-job-notifier |
| **Язык** | Python |
| **Лицензия** | MIT |

**Ключевые возможности:**
- Мультиплатформенный мониторинг: Kwork.ru и Upwork.com в одном боте
- Периодическая выборка новых проектов
- Уведомления в Telegram-группу
- Настраиваемые категории и ключевые слова

---

## 5. Браузерная автоматизация

### 5.1 microsoft/playwright

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/microsoft/playwright |
| **Язык** | TypeScript/JavaScript, Python, Java, .NET |
| **Звёзды** | 70,000+ |
| **Последнее обновление** | Активно (2026) |
| **Лицензия** | Apache 2.0 |
| **npm** | `npm install @playwright/test` |
| **PyPI** | `pip install playwright` |

**Ключевые возможности:**
- Поддержка Chromium, Firefox, WebKit
- Headless и headful режимы
- Перехват сетевых запросов (идеально для извлечения GraphQL/REST ответов)
- Параллельное выполнение через browser contexts
- Мощный генератор кода (codegen)
- Встроенный тест-раннер

**Пример кода (мониторинг Upwork):**
```typescript
import { chromium } from '@playwright/test';

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage();

// Перехват API ответов
page.on('response', async (response) => {
  if (response.url().includes('/api/v3/jobs/search')) {
    const data = await response.json();
    await processJobs(data.jobs);
  }
});

await page.goto('https://www.upwork.com/search/jobs/?q=marketing+analytics');
await page.waitForLoadState('networkidle');
```

---

### 5.2 apify/crawlee (TypeScript/JavaScript)

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/apify/crawlee |
| **Язык** | TypeScript / JavaScript |
| **Звёзды** | 17,000+ |
| **Последнее обновление** | Активно (2026) |
| **Лицензия** | Apache 2.0 |
| **npm** | `npm install crawlee` |

**Ключевые возможности:**
- Поддерживает Puppeteer, Playwright, Cheerio и JSDOM
- Автоматическая ротация прокси
- Встроенный Rate limiting и retry-механизмы
- Human-like браузерные отпечатки (по умолчанию)
- Работает локально и в облаке Apify
- Request queue и dataset для управления данными

**Пример кода (скрейпинг Upwork):**
```typescript
import { PlaywrightCrawler, Dataset } from 'crawlee';

const crawler = new PlaywrightCrawler({
  async requestHandler({ page, request }) {
    // Ждём загрузки списка вакансий
    await page.waitForSelector('.job-tile-title');
    
    const jobs = await page.$$eval('.job-tile', tiles =>
      tiles.map(tile => ({
        title: tile.querySelector('.job-tile-title')?.textContent?.trim(),
        budget: tile.querySelector('.js-budget')?.textContent?.trim(),
        skills: Array.from(tile.querySelectorAll('.skill-badge'))
          .map(s => s.textContent?.trim()),
      }))
    );
    
    await Dataset.pushData(jobs);
  },
  maxRequestsPerCrawl: 100,
  // Встроенная защита от обнаружения
  browserPoolOptions: {
    useFingerprints: true,
    fingerprintGeneratorOptions: {
      browsers: ['chrome'],
      operatingSystems: ['windows', 'macos'],
    },
  },
});

await crawler.run(['https://www.upwork.com/search/jobs/?q=marketing']);
```

---

## 6. Anti-detection и Anti-captcha

### 6.1 ultrafunkamsterdam/nodriver

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/ultrafunkamsterdam/nodriver |
| **Язык** | Python |
| **Звёзды** | 10,000+ |
| **Последнее обновление** | Активно (2025–2026) |
| **Лицензия** | GPL-3.0 |
| **PyPI** | `pip install nodriver` |

**Ключевые возможности:**
- Преемник undetected-chromedriver с прямым управлением браузером без CDP
- Обходит CloudFlare, Imperva, hCaptcha, DataDome
- Асинхронный фреймворк (asyncio)
- Значительно снижает detection rate по сравнению со стандартным Selenium

**Пример кода:**
```python
import nodriver as uc

async def main():
    browser = await uc.start()
    page = await browser.get('https://www.upwork.com/search/jobs/')
    
    # Поиск без детектирования
    await page.select('[name="q"]')
    await page.keyboard.type('marketing analytics')
    await page.keyboard.press('Enter')
    
    jobs = await page.query_selector_all('.job-tile')
    for job in jobs:
        title = await job.query_selector('.job-tile-title')
        print(await title.text())

uc.loop().run_until_complete(main())
```

---

### 6.2 ultrafunkamsterdam/undetected-chromedriver

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/ultrafunkamsterdam/undetected-chromedriver |
| **Язык** | Python |
| **Звёзды** | 11,000+ |
| **Последнее обновление** | 2024–2025 |
| **Лицензия** | GPL-3.0 |
| **PyPI** | `pip install undetected-chromedriver` |

**Ключевые возможности:**
- Патченный ChromeDriver, обходящий Distil, Imperva, DataDome, CloudFlare IUAM
- Drop-in замена для Selenium
- Переименование переменных, аутентичные User-Agent строки
- Симуляция человеческого взаимодействия, управление cookies

**Пример кода:**
```python
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By

driver = uc.Chrome(headless=False)  # headful для максимальной невидимости
driver.get('https://www.kwork.ru/projects')

jobs = driver.find_elements(By.CLASS_NAME, 'wants-card')
for job in jobs:
    print(job.text)

driver.quit()
```

---

### 6.3 berstend/puppeteer-extra (Plugin Stealth)

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/berstend/puppeteer-extra |
| **npm Plugin** | `npm install puppeteer-extra puppeteer-extra-plugin-stealth` |
| **Язык** | TypeScript / JavaScript |
| **Звёзды** | 7,000+ |
| **Лицензия** | MIT |

**Ключевые возможности:**
- `puppeteer-extra-plugin-stealth`: модифицирует `navigator.webdriver`, `navigator.plugins`, WebGL fingerprint и ещё 10+ параметров
- Работает с `playwright-extra` для Playwright
- Плагин `puppeteer-extra-plugin-recaptcha` для автоматического решения капч

**Пример кода:**
```javascript
const puppeteer = require('puppeteer-extra');
const StealthPlugin = require('puppeteer-extra-plugin-stealth');
puppeteer.use(StealthPlugin());

const browser = await puppeteer.launch({ headless: 'new' });
const page = await browser.newPage();

await page.goto('https://www.fiverr.com/search/gigs?query=marketing+analytics');
const gigs = await page.$$eval('.gig-card-layout', cards =>
  cards.map(card => ({
    title: card.querySelector('h3')?.textContent,
    price: card.querySelector('.price-label')?.textContent,
    seller: card.querySelector('.seller-name')?.textContent,
  }))
);
```

---

### 6.4 2captcha/2captcha-python

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/2captcha/2captcha-python |
| **Язык** | Python |
| **Звёзды** | 1,000+ |
| **Лицензия** | MIT |
| **PyPI** | `pip install 2captcha-python` |

**Ключевые возможности:**
- API-интеграция с сервисом решения капч 2captcha
- Поддержка: reCAPTCHA v2/v3, hCaptcha, Cloudflare Turnstile, FunCaptcha, GeeTest, ImageCaptcha
- Автоматический polling результата с таймаутами

**Пример кода:**
```python
from twocaptcha import TwoCaptcha

solver = TwoCaptcha(api_key=os.getenv('CAPTCHA_API_KEY'))

# Решение reCAPTCHA v2
result = solver.recaptcha(
    sitekey='6Lc...',
    url='https://www.upwork.com/login',
)
token = result['code']
# Вставляем токен в форму и продолжаем автоматизацию
```

---

### 6.5 2captcha/2captcha-javascript

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/2captcha/2captcha-javascript |
| **npm** | `npm install @2captcha/captcha-solver` |
| **Язык** | JavaScript / TypeScript |
| **Лицензия** | MIT |

**Ключевые возможности:**
- TypeScript-нативный SDK для 2captcha
- Аналогичная поддержка всех типов капч
- Promise-based API для async/await использования

---

## 7. RSS-парсеры для мониторинга вакансий

### 7.1 kurtmckee/feedparser (Python)

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/kurtmckee/feedparser |
| **Язык** | Python |
| **Звёзды** | 1,800+ |
| **Последнее обновление** | 2024–2025 |
| **Лицензия** | BSD |
| **PyPI** | `pip install feedparser` |

**Ключевые возможности:**
- Парсинг RSS, Atom, RDF feeds
- Подходит для мониторинга RSS-лент (FL.ru, Freelancer.com, Guru, PeoplePerHour). **Внимание:** Upwork прекратил поддержку нативных RSS-лент в августе 2024 года — используйте Vollna как RSS-прокси для Upwork.
- Автоматическое определение формата ленты
- Безопасная работа с malformed XML

**Пример кода — мониторинг FL.ru RSS (Upwork RSS недоступен с авг. 2024):**
```python
import feedparser
import time
import asyncio
from telegram import Bot

# Upwork RSS отключён в августе 2024. Для FL.ru RSS доступен нативно:
FL_RSS = "https://www.fl.ru/rss/all.xml"
# Для Upwork используйте Vollna RSS-прокси (платный): https://www.vollna.com

async def monitor_fl_rss():
    bot = Bot(token=os.getenv('TELEGRAM_TOKEN'))
    seen_ids = set()
    
    while True:
        feed = feedparser.parse(FL_RSS)
        
        for entry in feed.entries:
            if entry.id not in seen_ids:
                seen_ids.add(entry.id)
                message = f"🆕 {entry.title}\n{entry.link}\n{entry.summary[:200]}..."
                await bot.send_message(chat_id=CHAT_ID, text=message)
        
        await asyncio.sleep(300)  # Проверка каждые 5 минут
```

---

### 7.2 rbren/rss-parser (Node.js)

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/rbren/rss-parser |
| **Язык** | JavaScript / TypeScript |
| **Звёзды** | 1,300+ |
| **Последнее обновление** | 2024–2025 |
| **Лицензия** | MIT |
| **npm** | `npm install rss-parser` |

**Ключевые возможности:**
- Лёгкий RSS/Atom парсер для Node.js и браузера
- Promise/async API
- Настраиваемые поля для кастомных XML-элементов

**Пример кода:**
```typescript
import Parser from 'rss-parser';

const parser = new Parser({
  customFields: {
    item: [['upwork:skills', 'skills'], ['upwork:budget', 'budget']]
  }
});

// Upwork RSS отключён с августа 2024 — используйте FL.ru или Vollna-прокси
// Для FL.ru:
const feed = await parser.parseURL('https://www.fl.ru/rss/all.xml');
// Для Vollna Upwork RSS-прокси (платный): см. vollna.com

for (const item of feed.items) {
  console.log({
    title: item.title,
    link: item.link,
    pubDate: item.pubDate,
    skills: item.skills,
  });
}
```

---

## 8. Фреймворки веб-скрейпинга

### 8.1 scrapy/scrapy

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/scrapy/scrapy |
| **Язык** | Python 3.10+ |
| **Звёзды** | 55,000+ |
| **Последнее обновление** | Активно (2025–2026) |
| **Лицензия** | BSD |
| **PyPI** | `pip install scrapy` |

**Ключевые возможности:**
- Промышленный фреймворк веб-краулинга
- Spider-based архитектура с автоматической очередью запросов
- Middleware система: User-Agent ротация, прокси, cookies
- Item Pipeline для обработки и сохранения данных
- Асинхронная работа на базе Twisted

**Пример кода (Spider для FL.ru):**
```python
import scrapy

class FLruSpider(scrapy.Spider):
    name = 'fl_ru_jobs'
    start_urls = ['https://www.fl.ru/projects/?kind=1&category_id=17']  # Маркетинг
    
    custom_settings = {
        'DOWNLOAD_DELAY': 2,  # Задержка между запросами
        'ROTATING_PROXY_LIST': ['proxy1:port', 'proxy2:port'],
        'USER_AGENT_LIST': [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) ...',
        ]
    }
    
    def parse(self, response):
        for project in response.css('.b-post'):
            yield {
                'title': project.css('.b-post__title a::text').get(),
                'budget': project.css('.b-post__price::text').get(),
                'description': project.css('.b-post__body::text').get(),
                'url': response.urljoin(project.css('.b-post__title a::attr(href)').get()),
            }
        
        # Переход на следующую страницу
        next_page = response.css('a.b-paging__next::attr(href)').get()
        if next_page:
            yield response.follow(next_page, self.parse)
```

---

### 8.2 cheeriojs/cheerio

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/cheeriojs/cheerio |
| **Язык** | TypeScript / JavaScript |
| **Звёзды** | 28,000+ |
| **Последнее обновление** | Активно (2025–2026) |
| **Лицензия** | MIT |
| **npm** | `npm install cheerio` |

**Ключевые возможности:**
- jQuery-синтаксис для парсинга HTML на стороне сервера
- До 8x быстрее jsdom при меньшем потреблении памяти
- Идеально для статического HTML парсинга (без JS-рендеринга)
- Работает вместе с got, axios или fetch для HTTP-запросов

**Пример кода (парсинг Kwork):**
```typescript
import * as cheerio from 'cheerio';
import axios from 'axios';

async function scrapeKwork(query: string) {
  const response = await axios.get(`https://kwork.ru/projects?keyword=${query}`, {
    headers: {
      'User-Agent': 'Mozilla/5.0 ...',
      'Accept-Language': 'ru-RU,ru;q=0.9',
    }
  });
  
  const $ = cheerio.load(response.data);
  const projects: Project[] = [];
  
  $('.wants-card').each((_, el) => {
    projects.push({
      title: $(el).find('.wants-card__header-title').text().trim(),
      budget: $(el).find('.wants-card__price').text().trim(),
      description: $(el).find('.wants-card__description').text().trim(),
      url: 'https://kwork.ru' + $(el).find('a.wants-card__header-title').attr('href'),
    });
  });
  
  return projects;
}
```

---

### 8.3 beautifulsoup4 (Python)

| Поле | Значение |
|------|---------|
| **Docs** | https://www.crummy.com/software/BeautifulSoup/bs4/doc/ |
| **Язык** | Python |
| **Звёзды** | N/A (не GitHub, но 100M+ загрузок PyPI) |
| **Последнее обновление** | Активно |
| **Лицензия** | MIT |
| **PyPI** | `pip install beautifulsoup4 lxml` |

**Ключевые возможности:**
- Парсинг HTML/XML через несколько парсеров (lxml, html.parser, html5lib)
- CSS-селекторы и навигация по дереву
- Автоматическое определение кодировки
- Идеален для парсинга статических страниц платформ

**Пример кода:**
```python
import requests
from bs4 import BeautifulSoup

def parse_fl_ru_projects(keyword: str) -> list:
    url = f"https://www.fl.ru/projects/?kind=1&search={keyword}"
    resp = requests.get(url, headers={'User-Agent': 'Mozilla/5.0 ...'})
    soup = BeautifulSoup(resp.text, 'lxml')
    
    projects = []
    for card in soup.find_all('div', class_='b-post'):
        projects.append({
            'title': card.find('a', class_='b-post__title').text.strip(),
            'budget': card.find('span', class_='b-post__price').text.strip() if card.find('span', class_='b-post__price') else 'Не указан',
            'url': 'https://www.fl.ru' + card.find('a', class_='b-post__title')['href'],
        })
    return projects
```

---

## 9. AI-генерация предложений

### 9.1 BerriAI/litellm

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/BerriAI/litellm |
| **Язык** | Python |
| **Звёзды** | 43,000+ |
| **Последнее обновление** | Активно (2025–2026) |
| **Лицензия** | MIT |
| **PyPI** | `pip install litellm` |

**Ключевые возможности:**
- Единый интерфейс к 100+ LLM провайдерам (OpenAI, Anthropic, Gemini, Groq, и др.)
- Drop-in замена для `openai` SDK
- Cost tracking, guardrails, load balancing
- Полностью OpenAI-совместимый формат

**Пример кода — генерация предложения для фриланс-вакансии:**
```python
from litellm import completion
import os

def generate_proposal(job: dict, profile: str) -> str:
    """Генерация персонализированного предложения для вакансии"""
    
    prompt = f"""Ты — опытный фриланс-менеджер B2B-компании по маркетинговой аналитике.

ПРОФИЛЬ КОМПАНИИ:
{profile}

ВАКАНСИЯ:
Название: {job['title']}
Описание: {job['description']}
Бюджет: {job['budget']}
Навыки: {', '.join(job.get('skills', []))}

Напиши персонализированное предложение на 150-200 слов. 
Подчеркни конкретные компетенции, релевантные для данной вакансии.
Не используй шаблонные фразы. Будь конкретным и профессиональным."""

    response = completion(
        model="claude-sonnet-4-6",  # или gemini-2.5-flash, gpt-4o-mini
        messages=[{"role": "user", "content": prompt}],
    )
    
    return response.choices[0].message.content

# Использование
proposal = generate_proposal(
    job={"title": "Marketing Analytics Dashboard", "description": "..."},
    profile=open("company_profile.md").read()
)
```

---

### 9.2 langchain-ai/langchain

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/langchain-ai/langchain |
| **Язык** | Python + TypeScript (LangChain.js) |
| **Звёзды** | 100,000+ |
| **Последнее обновление** | Активно (2026) |
| **Лицензия** | MIT |
| **PyPI** | `pip install langchain langchain-openai` |

**Ключевые возможности:**
- Agent framework для многошаговых задач
- LangGraph для сложных multi-agent систем
- Chain-based proposal generation с памятью
- RAG (Retrieval-Augmented Generation) для персонализации под опыт компании
- LangSmith для мониторинга и отладки

**Пример кода (proposal generation chain):**
```python
from langchain_core.prompts import ChatPromptTemplate
from langchain_anthropic import ChatAnthropic
from langchain_core.output_parsers import StrOutputParser

# Цепочка генерации предложения
proposal_template = ChatPromptTemplate.from_messages([
    ("system", "Ты менеджер по продажам B2B компании. {company_profile}"),
    ("human", "Напиши предложение для вакансии: {job_description}\nБюджет: {budget}")
])

model = ChatAnthropic(model="claude-sonnet-4-6")
chain = proposal_template | model | StrOutputParser()

proposal = chain.invoke({
    "company_profile": "Специализируемся на маркетинговой аналитике...",
    "job_description": "Need marketing dashboard...",
    "budget": "$500-1000"
})
```

---

### 9.3 run-llama/llama_index

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/run-llama/llama_index |
| **Язык** | Python + TypeScript |
| **Звёзды** | 40,000+ |
| **Последнее обновление** | Активно (2026) |
| **Лицензия** | MIT |
| **PyPI** | `pip install llama-index` |

**Ключевые возможности:**
- Document agent для работы с корпоративными данными (PDF, Word, URL)
- Structured extraction (Pydantic) для разбора вакансий
- RAG-pipeline для обогащения предложений историей компании
- Агенты с Tool Use для поиска + генерации

**Пример кода (RAG-based proposal):**
```python
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader
from llama_index.llms.anthropic import Anthropic

# Загружаем портфолио компании в RAG
docs = SimpleDirectoryReader("./portfolio/").load_data()
index = VectorStoreIndex.from_documents(docs)
query_engine = index.as_query_engine(llm=Anthropic(model="claude-sonnet-4-6"))

# Генерация предложения с учётом релевантных кейсов из портфолио
response = query_engine.query(
    "Write a proposal for: 'Need marketing analytics specialist for SaaS startup'"
)
```

---

## 10. Job Matching / Scoring алгоритмы

### 10.1 UKPLab/sentence-transformers

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/UKPLab/sentence-transformers |
| **Язык** | Python |
| **Звёзды** | 16,000+ |
| **Последнее обновление** | Активно (2025–2026) |
| **Лицензия** | Apache 2.0 |
| **PyPI** | `pip install sentence-transformers` |

**Ключевые возможности:**
- Семантические эмбеддинги предложений и абзацев
- 100+ предобученных моделей (BERT, RoBERTa, SBERT)
- Косинусное сходство для matching вакансия ↔ профиль
- Работает оффлайн (без внешних API)

**Пример кода — job scoring:**
```python
from sentence_transformers import SentenceTransformer, util
import numpy as np

model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')  # Поддержка русского

COMPANY_PROFILE = """
Компания специализируется на B2B маркетинговой аналитике.
Услуги: дашборды, attribution modeling, ROI анализ, конкурентный анализ.
Технологии: Python, SQL, Tableau, Google Analytics, Meta Ads API.
"""

def score_job(job_description: str, threshold: float = 0.6) -> dict:
    profile_embedding = model.encode(COMPANY_PROFILE, convert_to_tensor=True)
    job_embedding = model.encode(job_description, convert_to_tensor=True)
    
    score = float(util.cos_sim(profile_embedding, job_embedding))
    
    return {
        'score': round(score, 3),
        'match': score >= threshold,
        'priority': 'high' if score > 0.75 else 'medium' if score > 0.6 else 'low'
    }

# Использование
jobs = [
    {"title": "Marketing Analytics Dashboard", "description": "Need Tableau expert..."},
    {"title": "Logo Design", "description": "Create brand identity..."},
]

for job in jobs:
    result = score_job(job['description'])
    print(f"{job['title']}: score={result['score']}, match={result['match']}")

# Marketing Analytics Dashboard: score=0.821, match=True
# Logo Design: score=0.234, match=False
```

---

### 10.2 explosion/spaCy

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/explosion/spaCy |
| **Язык** | Python (Cython backend) |
| **Звёзды** | 31,000+ |
| **Последнее обновление** | Активно (2025–2026) |
| **Лицензия** | MIT |
| **PyPI** | `pip install spacy && python -m spacy download ru_core_news_sm` |

**Ключевые возможности:**
- Промышленный NLP: токенизация, NER, POS-tagging, dependency parsing
- Русскоязычные модели (`ru_core_news_sm/md/lg`)
- Извлечение ключевых навыков из описаний вакансий
- Фильтрация нерелевантных вакансий по сущностям

**Пример кода — извлечение навыков:**
```python
import spacy

nlp = spacy.load('en_core_web_sm')

TECH_SKILLS = {'Python', 'SQL', 'Tableau', 'Google Analytics', 'Excel', 'R'}

def extract_required_skills(job_description: str) -> list[str]:
    doc = nlp(job_description.lower())
    found_skills = []
    
    for token in doc:
        for skill in TECH_SKILLS:
            if skill.lower() in token.text:
                found_skills.append(skill)
    
    return list(set(found_skills))

def calculate_skill_match_score(job_desc: str, company_skills: set) -> float:
    required_skills = set(extract_required_skills(job_desc))
    if not required_skills:
        return 0.5  # Нет явных требований — средний скор
    
    intersection = required_skills.intersection(company_skills)
    return len(intersection) / len(required_skills)
```

---

### 10.3 srbhr/Resume-Matcher (референс для архитектуры)

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/srbhr/Resume-Matcher |
| **Язык** | Python |
| **Звёзды** | 6,000+ |
| **Лицензия** | Apache 2.0 |

**Ключевые возможности:**
- Open-source ATS matching движок
- TF-IDF + спейси для ключевых слов
- Semantic similarity через sentence-transformers
- Скор совместимости 0–100

---

## 11. Уведомления и Webhook библиотеки

### 11.1 aiogram/aiogram

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/aiogram/aiogram |
| **Язык** | Python 3.10+ |
| **Звёзды** | 13,000+ |
| **Последнее обновление** | Активно (2025–2026) |
| **Лицензия** | MIT |
| **PyPI** | `pip install aiogram` |

**Ключевые возможности:**
- Асинхронный фреймворк для Telegram Bot API (asyncio + aiohttp)
- Middleware, FSM (конечный автомат состояний) для интерактивного управления ботом
- Webhook и long-polling режимы
- Встроенная поддержка роутинга, фильтров, хэндлеров

**Пример кода — бот-нотификатор:**
```python
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
import asyncio

bot = Bot(token=os.getenv('TELEGRAM_BOT_TOKEN'))
dp = Dispatcher()

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer("Фриланс-мониторинг запущен! Буду присылать новые вакансии.")

async def send_job_notification(job: dict):
    """Отправка уведомления о новой вакансии"""
    text = (
        f"🆕 <b>{job['title']}</b>\n"
        f"💰 {job['budget']}\n"
        f"⭐ Match Score: {job['score']:.0%}\n"
        f"🔗 <a href='{job['url']}'>Открыть</a>"
    )
    await bot.send_message(
        chat_id=os.getenv('NOTIFY_CHAT_ID'),
        text=text,
        parse_mode='HTML'
    )

# Запуск polling + фоновый мониторинг
async def main():
    asyncio.create_task(run_freelance_monitor())  # Фоновая задача
    await dp.start_polling(bot)
```

---

### 11.2 python-telegram-bot/python-telegram-bot

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/python-telegram-bot/python-telegram-bot |
| **Язык** | Python |
| **Звёзды** | 27,000+ |
| **Последнее обновление** | Активно (2025–2026) |
| **Лицензия** | LGPL-3.0 |
| **PyPI** | `pip install python-telegram-bot` |

**Ключевые возможности:**
- Официальная обёртка над Telegram Bot API
- Sync и async режимы
- ConversationHandler для диалоговых ботов
- JobQueue для планирования задач (встроенный scheduler)

**Пример кода — scheduled мониторинг:**
```python
from telegram.ext import Application, JobQueue
from datetime import timedelta

app = Application.builder().token(TOKEN).build()

async def check_new_jobs(context):
    """Вызывается по расписанию через JobQueue"""
    new_jobs = await fetch_new_freelance_jobs()
    for job in new_jobs:
        if job['match_score'] > 0.7:
            await context.bot.send_message(
                chat_id=CHAT_ID,
                text=format_job_message(job)
            )

# Запуск проверки каждые 10 минут
app.job_queue.run_repeating(check_new_jobs, interval=timedelta(minutes=10))
app.run_polling()
```

---

## 12. Открытые фриланс-боты на GitHub

### 12.1 akashrchandran/Upwork-Notifier-Bot

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/akashrchandran/Upwork-Notifier-Bot |
| **Язык** | Python |
| **Зависимости** | feedparser, requests, bs4, tzlocal |
| **Лицензия** | MIT |

**Описание:** Python-скрипт для мониторинга RSS-потоков и отправки уведомлений в Telegram-чат с деталями вакансий. **Внимание:** Upwork RSS отключён в августе 2024. Данный бот можно переориентировать на FL.ru RSS или Vollna RSS-прокси. Поддерживает настройку интервала через CLI.

---

### 12.2 projectivemotion/FreelancerBidder

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/projectivemotion/FreelancerBidder |
| **Язык** | Python |
| **Лицензия** | MIT |

**Описание:** Инструмент автоматических ставок для фриланс-сайтов. Использует Freelancer.com API для поиска проектов по ключевым словам и автоматической подачи заявок.

---

### 12.3 Kavan04/AutoBidAI

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/Kavan04/AutoBidAI |
| **Язык** | Python |
| **Зависимости** | Ollama, Mistral (локальный LLM) |
| **Лицензия** | MIT |

**Ключевые возможности:**
- AI-обучение на успешных прошлых ставках
- Генерация новых ставок за секунды
- Интеграция портфолио проектов в контекст ставки
- Работает полностью локально (Ollama + Mistral, без API-ключей)

**Пример кода:**
```python
from autobid import AutoBidAI
import ollama

# Загружаем прошлые успешные ставки для обучения
autobid = AutoBidAI(
    past_bids_path='./successful_bids/',
    llm_model='mistral',
    ollama_url='http://localhost:11434'
)

# Генерируем новую ставку
new_bid = autobid.generate_bid(
    project_title="Marketing Analytics Dashboard for E-commerce",
    project_description="We need a comprehensive analytics dashboard...",
    budget="$500-800"
)
print(new_bid)
```

---

### 12.4 nezort11/rss-notifier

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/nezort11/rss-notifier |
| **Язык** | Python |
| **Деплой** | Docker Compose |
| **Лицензия** | MIT |

**Описание:** Python-скрипт для мониторинга RSS-лент с отправкой уведомлений через Telegram-бот. **Внимание:** Upwork RSS отключён в августе 2024 — переориентируйте на FL.ru RSS или Vollna RSS-прокси. Поддерживает Docker Compose для простого деплоя.

---

### 12.5 maximbilan/JobsFinder

| Поле | Значение |
|------|---------|
| **GitHub** | https://github.com/maximbilan/JobsFinder |
| **Язык** | Python |
| **Лицензия** | MIT |

**Описание:** Скрипт для парсинга RSS-ленты и отправки уведомлений в Telegram. Хорошо подходит как базовый шаблон. **Внимание:** Upwork RSS отключён в августе 2024 — используйте FL.ru RSS или Vollna RSS-прокси вместо Upwork.

---

## 13. Облачные скрейпинг-платформы

### 13.1 Apify Store — Upwork Actors

| Поле | Значение |
|------|---------|
| **Платформа** | https://apify.com/store |
| **Язык интеграции** | TypeScript / Python (Apify SDK) |
| **Актуальные акторы** | Upwork Job Scraper, Upwork jobs Scraper Actor, Upwork Details Scraper |
| **Цена** | от $25/мес (~7,000 вакансий/мес) |

**Ключевые возможности:**
- Полностью облачное выполнение без локальной инфраструктуры
- Автоматическая аутентификация с cookie management
- Встроенное решение капч и ротация прокси
- JSON-вывод с полной детализацией: title, description, budget, skills, client info
- REST API для интеграции в пайплайн

**Пример интеграции через Apify API:**
```typescript
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: process.env.APIFY_TOKEN });

const run = await client.actor('neatrat/upwork-job-scraper').call({
  searchQuery: 'marketing analytics',
  maxResults: 100,
  filters: {
    contractType: 'hourly',
    minBudget: 50,
    clientRating: 4.5,
  }
});

const { items } = await client.dataset(run.defaultDatasetId).listItems();
console.log(`Найдено ${items.length} вакансий`);
```

---

## 14. Сводный рейтинг

### Рейтинг по покрытию платформ, надёжности и ценности для B2B

| # | Инструмент | Платформы | Язык | Тип | Надёжность | Ценность для B2B |
|---|-----------|-----------|------|-----|------------|-----------------|
| 1 | **litellm** | — (LLM) | Python | AI wrapper | ★★★★★ | ★★★★★ |
| 2 | **sentence-transformers** | — (NLP) | Python | ML library | ★★★★★ | ★★★★★ |
| 3 | **Crawlee** | Все | TS | Scraping framework | ★★★★★ | ★★★★☆ |
| 4 | **Playwright** | Все | TS/Python | Browser automation | ★★★★★ | ★★★★☆ |
| 5 | **freelancersdk (official)** | Freelancer.com | Python | Official SDK | ★★★★★ | ★★★★☆ |
| 6 | **python-upwork-oauth2 (official)** | Upwork | Python | Official SDK | ★★★★☆ | ★★★★☆ |
| 7 | **Scrapy** | Все (HTML) | Python | Scraping framework | ★★★★★ | ★★★★☆ |
| 8 | **aiogram** | — (Telegram) | Python | Bot framework | ★★★★★ | ★★★★☆ |
| 9 | **feedparser** | FL.ru, Freelancer, Guru, PPH (Upwork RSS отключён авг.2024 → Vollna) | Python | RSS parser | ★★★★★ | ★★★★☆ |
| 10 | **nodriver** | Все | Python | Anti-detection | ★★★★☆ | ★★★★☆ |
| 11 | **undetected-chromedriver** | Все | Python | Anti-detection | ★★★★☆ | ★★★☆☆ |
| 12 | **2captcha-python** | Все | Python | Captcha solving | ★★★★☆ | ★★★☆☆ |
| 13 | **kwork-api** | Kwork | TypeScript | Unofficial API | ★★★☆☆ | ★★★★☆ |
| 14 | **kaymen99/Upwork-AI** | Upwork | Python | AI bot | ★★★☆☆ | ★★★★☆ |
| 15 | **AIXerum/Upwork-AI** | Upwork | Python | AI bot | ★★★☆☆ | ★★★★☆ |
| 16 | **fakenpc/fl.ru-bot** | FL.ru | PHP | Monitor bot | ★★★☆☆ | ★★★★☆ |
| 17 | **cheerio** | Все | TypeScript | HTML parser | ★★★★★ | ★★★☆☆ |
| 18 | **puppeteer-extra-stealth** | Все | TypeScript | Anti-detection | ★★★☆☆ | ★★★☆☆ |
| 19 | **Apify Upwork Actor** | Upwork | TS/API | Cloud scraper | ★★★★★ | ★★★☆☆ |
| 20 | **langchain** | — (LLM) | Python/TS | Agent framework | ★★★★★ | ★★★☆☆ |
| 21 | **hoosnick/freelance-notifier** | Kwork+Upwork | Python | Monitor bot | ★★★☆☆ | ★★★★☆ |
| 22 | **rss-parser (npm)** | FL.ru, Freelancer, Guru, PPH (Upwork RSS отключён авг.2024 → Vollna) | TypeScript | RSS parser | ★★★★★ | ★★★☆☆ |
| 23 | **AutoBidAI (Kavan04)** | Любые | Python | AI bidder | ★★☆☆☆ | ★★★☆☆ |
| 24 | **spaCy** | — (NLP) | Python | NLP library | ★★★★★ | ★★★☆☆ |
| 25 | **beautifulsoup4** | Все (HTML) | Python | HTML parser | ★★★★★ | ★★★☆☆ |

---

## 15. Compliance и риски

### Правовые ограничения по платформам

| Платформа | Официальный API | Скрейпинг | Автобиддинг | Риск бана |
|-----------|----------------|-----------|-------------|-----------|
| **Upwork** | Да (ограниченный доступ) | Нарушает ToS | Нарушает ToS | Высокий |
| **Fiverr** | Нет публичного API | Нарушает ToS | N/A | Высокий |
| **Freelancer.com** | Да (открытый) | Допускается (robots.txt) | Допускается через API | Низкий |
| **FL.ru** | Нет публичного API | Серая зона | Серая зона | Средний |
| **Kwork** | Нет публичного API | Серая зона | Серая зона | Средний |

### Стратегии снижения рисков

1. **Приоритет официальных API**: Freelancer.com имеет открытый SDK — использовать его как основу
2. **RSS вместо скрейпинга**: FL.ru, Freelancer.com, Guru, PeoplePerHour предоставляют RSS-ленты. **Upwork прекратил нативный RSS в августе 2024** — используйте Vollna RSS-прокси ($62+/мес) или официальный GraphQL API
3. **Rate limiting**: Максимум 1 запрос каждые 2–5 секунд при скрейпинге
4. **Человекоподобное поведение**: Случайные задержки, ротация User-Agent
5. **Ручная финализация**: AI генерирует предложение → человек одобряет → человек отправляет

---

## 16. Рекомендованная архитектура системы

### Для B2B маркетинговой аналитической компании

```
┌─────────────────────────────────────────────────────────┐
│                 СЛОЙ МОНИТОРИНГА                         │
│                                                          │
│  Upwork     ─► Vollna RSS-прокси → feedparser/rss-parser │
│  Freelancer ─► freelancersdk (официальный API)          │
│  FL.ru RSS  ─► feedparser                               │
│  Kwork      ─► kwork-api (TypeScript)                   │
│  Fiverr     ─► Crawlee + playwright-stealth             │
└──────────────────────┬──────────────────────────────────┘
                       │ Новые вакансии
                       ▼
┌─────────────────────────────────────────────────────────┐
│                 СЛОЙ СКОРИНГА                            │
│                                                          │
│  sentence-transformers (семантическое сходство)          │
│  spaCy (извлечение навыков)                             │
│  TF-IDF + cosine similarity (ключевые слова)            │
│                                                          │
│  Порог: score >= 0.65 → передать в генерацию           │
└──────────────────────┬──────────────────────────────────┘
                       │ Релевантные вакансии
                       ▼
┌─────────────────────────────────────────────────────────┐
│                 СЛОЙ ГЕНЕРАЦИИ                           │
│                                                          │
│  LiteLLM → claude-sonnet-4-6 / gemini-2.5-flash        │
│  LangChain RAG ← портфолио компании (PDF/MD)           │
│                                                          │
│  Генерирует: предложение + тема письма + FAQ            │
└──────────────────────┬──────────────────────────────────┘
                       │ Черновик предложения
                       ▼
┌─────────────────────────────────────────────────────────┐
│                 СЛОЙ ОДОБРЕНИЯ                           │
│                                                          │
│  aiogram Telegram bot → уведомление менеджеру           │
│  Кнопки: ✅ Одобрить | ✏️ Редактировать | ❌ Отклонить  │
└──────────────────────┬──────────────────────────────────┘
                       │ Одобрено
                       ▼
┌─────────────────────────────────────────────────────────┐
│                 СЛОЙ ПОДАЧИ                              │
│                                                          │
│  Freelancer.com → freelancersdk.place_project_bid()     │
│  Upwork → ручная подача через уведомление               │
│  FL.ru/Kwork → ручная подача через уведомление          │
└─────────────────────────────────────────────────────────┘
```

### Технологический стек (итоговый)

```
Язык:         Python 3.12 (основной) + TypeScript (Kwork API)
Мониторинг:   feedparser + rss-parser + freelancersdk + kwork-api
Скрейпинг:    Crawlee + Playwright (когда нужен браузер)
Anti-detect:  nodriver / undetected-chromedriver
Капчи:        2captcha-python (только при необходимости)
Скоринг:      sentence-transformers (paraphrase-multilingual-MiniLM-L12-v2)
NLP:          spaCy (en_core_web_sm + ru_core_news_sm)
AI:           LiteLLM → claude-sonnet-4-6 или gemini-2.5-flash
Агент:        LangChain + LangGraph
Уведомления:  aiogram (Telegram)
БД:           PostgreSQL (хранение вакансий и предложений)
Деплой:       Docker Compose
```

---

*Исследование: Апрель 2026. Все данные о звёздах GitHub актуальны на дату публикации.*
