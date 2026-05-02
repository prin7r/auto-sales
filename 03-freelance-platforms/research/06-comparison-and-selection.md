# Сравнение и выбор архитектур: Автоматизация лидогенерации на фриланс-платформах

**Дата:** Апрель 2026  
**Контекст:** B2B-компания (маркетинговая аналитика, тактические/стратегические услуги)  
**Рынки:** Россия (FL.ru, Kwork, Freelance.ru) + Глобальный (Upwork, Fiverr, Freelancer.com, Guru, PeoplePerHour)  
**Назначение:** Выбор TOP 3 вариантов для реализации из 10 архитектурных вариантов

---

## 1. Матрица сравнения: 10 вариантов по 7 критериям

### Шкала оценки
Каждый критерий оценивается от 1 до 10, где 10 — наилучший результат для B2B-компании маркетинговой аналитики.

| # | Вариант | Автоматизация | Стоимость (эфф-сть) | Масштабируемость | Охват платформ RU+Global | AI-возможности | Compliance / риск бана | Поддержка |
|---|---------|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 1 | RSS Sentry | 2 | 10 | 2 | 5 | 1 | 10 | 10 |
| 2 | Telegram Pipeline | 4 | 9 | 3 | 7 | 4 | 9 | 9 |
| 3 | n8n + Vollna Lite | 6 | 7 | 5 | 3 | 5 | 9 | 7 |
| 4 | n8n Multi-Platform | 7 | 8 | 6 | 6 | 6 | 8 | 6 |
| 5 | SaaS Hybrid RU+Global | 7 | 5 | 5 | 8 | 6 | 10 | 9 |
| 6 | Custom Python Agent | 8 | 7 | 8 | 7 | 8 | 7 | 3 |
| 7 | LangGraph Multi-Agent | 9 | 6 | 9 | 8 | 10 | 6 | 2 |
| 8 | Full SaaS Autonomous | 9 | 3 | 6 | 2 | 7 | 5 | 10 |
| 9 | Intelligence Platform | 8 | 4 | 7 | 7 | 9 | 10 | 4 |
| 10 | Omnichannel AI Nerve | 10 | 2 | 10 | 10 | 10 | 5 | 2 |

### Пояснения по критериям

**Автоматизация** — доля рутинных операций, выполняемых без участия человека (мониторинг, скоринг, генерация, подача).

**Стоимость (эффективность)** — соотношение ценности к TCO (Total Cost of Ownership включая разработку). 10 = минимальные затраты при высокой отдаче.

**Масштабируемость** — способность увеличивать объём (платформы, заявки, регионы) без архитектурного переписывания.

**Охват платформ RU+Global** — покрытие как российского (FL.ru, Kwork, Freelance.ru), так и глобального рынка (Upwork, Freelancer.com, Guru, PPH). Максимум при охвате 6+ платформ.

**AI-возможности** — качество AI в пайплайне: наличие скоринга, глубины персонализации, клиентского исследования, замкнутого цикла обратной связи.

**Compliance / риск бана** — соответствие ToS платформ. 10 = нулевой риск (только официальные механизмы), 1 = высокий риск бана аккаунта.

**Поддержка** — простота операционной поддержки: насколько легко поддерживать работоспособность без специалиста. 10 = no-code SaaS, 1 = требует выделенного инженера.

---

## 2. Взвешенная оценка для B2B маркетинговой аналитики

### Обоснование весов

Для B2B-компании маркетинговой аналитики приоритеты следующие:

| Критерий | Вес | Обоснование |
|----------|-----|-------------|
| **AI-возможности** | 25% | Персонализированные предложения — ключевое конкурентное преимущество в нише аналитики. Клиенты ожидают глубокого понимания их бизнеса. |
| **Охват платформ RU+Global** | 20% | Двойной рынок (RU + Global) удваивает pipeline. Упущение одного рынка = потеря 40–60% возможностей. |
| **Compliance / риск бана** | 20% | Профиль на Upwork — стратегический актив. Бан нового профиля = потеря 2–6 месяцев репутации. Для B2B-компании репутационный риск критичен. |
| **Автоматизация** | 15% | Экономия времени оператора важна, но не критична: B2B цикл сделки длиннее, объём < 50 заявок/день оптимален. |
| **Масштабируемость** | 10% | Горизонт 6–12 месяцев: рост нужен, но не немедленно. |
| **Стоимость (эффективность)** | 5% | B2B-маркетинговая аналитика = высокий средний чек ($3K–$15K), ROI от автоматизации высокий. Стоимость инструментов — не главный ограничитель. |
| **Поддержка** | 5% | Малая команда, но наличие технической компетенции предполагается. |

### Взвешенные итоговые баллы

| # | Вариант | AI(25%) | Охват(20%) | Comp(20%) | Авто(15%) | Масшт(10%) | Стоим(5%) | Подд(5%) | **ИТОГО** |
|---|---------|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 1 | RSS Sentry | 0.25 | 1.00 | 2.00 | 0.30 | 0.20 | 0.50 | 0.50 | **4.75** |
| 2 | Telegram Pipeline | 1.00 | 1.40 | 1.80 | 0.60 | 0.30 | 0.45 | 0.45 | **6.00** |
| 3 | n8n + Vollna Lite | 1.25 | 0.60 | 1.80 | 0.90 | 0.50 | 0.35 | 0.35 | **5.75** |
| **4** | **n8n Multi-Platform** | **1.50** | **1.20** | **1.60** | **1.05** | **0.60** | **0.40** | **0.30** | **6.65** |
| **5** | **SaaS Hybrid RU+Global** | **1.50** | **1.60** | **2.00** | **1.05** | **0.50** | **0.25** | **0.45** | **7.35** |
| 6 | Custom Python Agent | 2.00 | 1.40 | 1.40 | 1.20 | 0.80 | 0.35 | 0.15 | **7.30** |
| **7** | **LangGraph Multi-Agent** | **2.50** | **1.60** | **1.20** | **1.35** | **0.90** | **0.30** | **0.10** | **7.95** |
| 8 | Full SaaS Autonomous | 1.75 | 0.40 | 1.00 | 1.35 | 0.60 | 0.15 | 0.50 | **5.75** |
| 9 | Intelligence Platform | 2.25 | 1.40 | 2.00 | 1.20 | 0.70 | 0.20 | 0.20 | **7.95** |
| 10 | Omnichannel AI Nerve | 2.50 | 2.00 | 1.00 | 1.50 | 1.00 | 0.10 | 0.10 | **8.20** |

### Итоговый рейтинг

| Место | Вариант | Балл | Тип |
|:---:|---------|:---:|-----|
| 🥇 1 | Omnichannel AI Nerve (V10) | 8.20 | Custom AI + All Platforms |
| 🥈 2 | LangGraph Multi-Agent (V7) | 7.95 | Custom Code (AI Agents) |
| 🥈 2 | Intelligence Platform (V9) | 7.95 | Custom Code + SaaS hybrid |
| 4 | SaaS Hybrid RU+Global (V5) | 7.35 | SaaS/No-code |
| 5 | Custom Python Agent (V6) | 7.30 | Custom Code |
| 6 | n8n Multi-Platform (V4) | 6.65 | n8n workflow |
| 7 | Telegram Pipeline (V2) | 6.00 | SaaS (RU-only) |
| 8 | n8n + Vollna Lite (V3) | 5.75 | n8n workflow |
| 8 | Full SaaS Autonomous (V8) | 5.75 | SaaS (Upwork-only) |
| 10 | RSS Sentry (V1) | 4.75 | No-code minimal |

> **Ключевое наблюдение:** V10 набирает максимум, но требует 120–200 ч разработки и $340–600/мес. Это avoid для раннего старта. Для реальной реализации применяется фильтр практичности.

---

## 3. Фильтр практичности: применение ограничений реального старта

**Отфильтрованы как нереалистичные для немедленного старта:**
- V10 (Omnichannel AI Nerve): $340–600/мес + 120–200 ч dev — overshoot для старта
- V8 (Full SaaS Autonomous): только Upwork, $208–470/мес, нарушает ToS — высокий риск бана нового профиля
- V7 (LangGraph Multi-Agent): 80–120 ч разработки — неоправданно для валидации гипотезы

**Результирующий TOP 3 с учётом практичности, баланса типов и комбинирования инструментов:**

| Место | Вариант | Балл | Тип | Time-to-Value |
|:---:|---------|:---:|-----|:---:|
| **#1** | **n8n Multi-Platform (V4)** | 6.65 | n8n Workflow | 2–3 дня |
| **#2** | **SaaS Hybrid RU+Global (V5)** | 7.35 | SaaS + No-code | 1–2 дня |
| **#3** | **Intelligence Platform (V9)** | 7.95 | Custom Code + SaaS | 1–2 нед |

Эти три варианта образуют **эволюционный путь**: #1 → #2 → #3, покрывают разные типы реализации и обеспечивают мультиплатформенное покрытие (RU + Global).

---

## 4. TOP 3: Детальный анализ

---

### TOP 1: n8n Multi-Platform (Вариант 4)

#### Тип: n8n Workflow (Low-code)

#### Обоснование выбора

n8n Multi-Platform — **оптимальная точка старта** для B2B-компании маркетинговой аналитики по трём причинам:

1. **Быстрая валидация**: Запуск за 2–3 дня позволяет немедленно тестировать конверсию на 4 глобальных платформах.
2. **Баланс автоматизации и контроля**: 65% автоматизации при обязательном human review — оптимально для нового профиля (риск спам-бана минимален).
3. **Прозрачность**: Все данные в Google Sheets — полный контроль над метриками без внешних дашбордов.

**Ключевое ограничение RSS-выпадения Upwork**: С августа 2024 нативный RSS Upwork отключён. Vollna.com заполняет этот пробел как RSS-прокси поверх официального Business Manager Upwork — единственный compliance-безопасный способ получить real-time фид Upwork без кода.

#### Стек технологий (с версиями)

| Компонент | Инструмент | Версия/План | Роль |
|-----------|-----------|------------|------|
| **Workflow Engine** | n8n | Cloud Starter $20/мес (или Self-hosted free на VPS $5/мес) | Оркестрация всего пайплайна |
| **Upwork мониторинг** | Vollna.com | Agency Plan $62/мес | RSS-прокси поверх Upwork, 30+ фильтров |
| **Freelancer.com** | Официальный RSS + API | Бесплатно (RSS) | Нативный фид вакансий |
| **Guru.com** | RSS | Бесплатно | Нативный фид |
| **PeoplePerHour** | RSS | Бесплатно | Нативный фид |
| **AI Scoring** | OpenRouter | Pay-per-use ~$5–15/мес | Маршрутизация на Claude claude-4.5-haiku (скоринг 1–10) |
| **AI Proposal** | OpenRouter → claude-sonnet-4-6 | ~$5–10/мес (100 proposals) | Генерация черновика cover letter |
| **Дедупликация** | Google Sheets | Бесплатно | Хранение seen_jobs per platform |
| **Уведомления** | Telegram Bot API | Бесплатно | Алерты + inline-кнопки (Approve/Edit/Skip) |
| **Логирование** | Google Sheets | Бесплатно | Аудит trail: job + score + draft + decision |

#### Архитектура пайплайна

```
┌─────────────────────────────────────────────────────────────────┐
│                    n8n Multi-Platform Pipeline                   │
│                                                                 │
│  [Vollna RSS]──┐                                                │
│  [Freelancer RSS]──┤                                            │
│  [Guru RSS]────┤  → Merge & Normalize → Sheets Dedup           │
│  [PPH RSS]─────┘                           │                   │
│                                        [New jobs]              │
│                                            │                   │
│                              ┌─────────────▼───────────────┐   │
│                              │  OpenRouter: claude-4.5-haiku│   │
│                              │  Score 1–10 + rationale      │   │
│                              └─────────────┬───────────────┘   │
│                                            │                   │
│                            [Score < 7] ────► Sheets Log Only   │
│                            [Score ≥ 7] ────►                   │
│                                            │                   │
│                              ┌─────────────▼───────────────┐   │
│                              │  OpenRouter: claude-sonnet-4-6│  │
│                              │  Generate proposal draft      │  │
│                              └─────────────┬───────────────┘   │
│                                            │                   │
│                              ┌─────────────▼───────────────┐   │
│                              │  Telegram Bot                │   │
│                              │  [✅ Отправить]              │   │
│                              │  [✏️ Редактировать]          │   │
│                              │  [❌ Пропустить]             │   │
│                              └─────────────┬───────────────┘   │
│                                            │                   │
│                                    Ручная подача               │
└─────────────────────────────────────────────────────────────────┘
```

#### Готовые n8n шаблоны для ускорения

1. **Workflow #3125** (n8n.io) — Automated Upwork Job Alerts с Airtable & Slack (адаптировать: заменить Airtable → Google Sheets, Slack → Telegram)
2. **Workflow #2834** — Upwork Job Alerts с MongoDB & Slack (для высоких объёмов)
3. **Apify Upwork Scraper actor** — альтернатива Vollna для скрейпинга (Apify $39/мес Starter)

#### План реализации

**День 1 (4–6 ч):**
- Регистрация в Vollna Agency, подключение Upwork Business Manager
- Создание Telegram Bot через @BotFather, настройка chat ID
- Создание Google Sheets с вкладками: `jobs_seen`, `jobs_log`, `proposals`
- Установка n8n Cloud (или self-hosted на VPS)

**День 2 (4–6 ч):**
- Импорт/создание n8n workflow: 4 параллельных RSS-ветки → Merge → Dedup → AI Scoring
- Настройка OpenRouter API ключа, выбор моделей (Haiku для скоринга, Sonnet для proposals)
- Написание system prompt для маркетинговой аналитики (портфолио + кейсы)
- Тест на 10–20 реальных вакансиях

**День 3 (2–3 ч):**
- Настройка Telegram inline-кнопок (Approve/Edit/Skip)
- Отладка Sheets logging
- Первые живые алерты, калибровка порога скоринга

#### Сроки и метрики успеха

- **Запуск**: 2–3 дня
- **Целевые метрики через 30 дней**:
  - Processed jobs/день: 50–200
  - Proposals sent: 5–15/день
  - View Rate (Upwork PVR): цель > 30%
  - Reply Rate: цель > 10%

#### Риски и митигация

| Риск | Вероятность | Воздействие | Митигация |
|------|:-----------:|:-----------:|-----------|
| Vollna меняет тарифы | Средняя | Средняя | Альтернатива: Apify Upwork Scraper actor |
| RSS-форматы Guru/PPH изменятся | Средняя | Низкая | Резервный парсер через Apify |
| Google Sheets лимит (rate) | Низкая | Средняя | Миграция на Airtable или PostgreSQL |
| Upwork скоринг алгоритм: copy-paste detection | Средняя | Высокая | Каждый proposal уникален (AI generiert + human review) |
| n8n Cloud outage | Очень низкая | Средняя | Self-hosted резерв на VPS |

#### Стоимость

| Компонент | Стоимость/мес |
|-----------|:---:|
| n8n Cloud Starter | $20 |
| Vollna Agency | $62 |
| OpenRouter (100–300 jobs/мес) | $10–25 |
| Telegram Bot | $0 |
| Google Sheets | $0 |
| **ИТОГО** | **$92–107** |

---

### TOP 2: SaaS Hybrid RU+Global (Вариант 5)

#### Тип: SaaS / No-code Hybrid

#### Обоснование выбора

SaaS Hybrid RU+Global — **наиболее compliance-безопасный вариант** с двойным рыночным покрытием, не требующий технических знаний. Идеален как параллельный трек к n8n Multi-Platform или как самостоятельный старт при отсутствии технических ресурсов.

Ключевые дифференциаторы:
1. **Vollna Auto-bidding ($149/мес)** использует официальный Upwork Business Manager: заявки подаёт реальный Upwork-аккаунт, не бот. Это единственный известный инструмент с нулевыми задокументированными банами.
2. **WorkSonar.ru** покрывает 6 российских платформ с AI-скорингом на базе DeepSeek — единственный полностью автоматизированный агрегатор RU-рынка.
3. **HubSpot CRM Free** — воронка лидов с первого дня без дополнительных затрат.
4. **Нулевой код** — всё через UI-конфигурацию.

#### Стек технологий (с версиями)

| Компонент | Инструмент | Версия/План | Роль |
|-----------|-----------|------------|------|
| **Upwork автобиддинг** | Vollna.com | Auto-bidding $149/мес | Compliance-safe автоподача через Business Manager |
| **Upwork фильтрация** | Vollna 30+ фильтров | Встроено | Бюджет, история клиента, страна, тип контракта |
| **Upwork proposals** | Vollna AI Cover Letters | Встроено | Генерация черновиков (black-box AI) |
| **RU-мониторинг** | WorkSonar.ru | $749 руб./мес (~$8) | AI-матчинг 0–100%, 6 платформ: FL.ru, Kwork, Freelance.ru + др. |
| **RU-агрегация** | Flaks.pro | 490–2990 руб./мес | Profi.ru, Яндекс Услуги в дополнение к WorkSonar |
| **CRM** | HubSpot Free | $0 | Pipeline: Lead → Proposal → Negotiation → Won |
| **Уведомления** | Telegram (WorkSonar встроен) | $0 | Алерты + one-click отклик по RU |
| **Аналитика** | Vollna Analytics Dashboard | Встроено | PVR, reply rate, proposal stats |

#### Двойной поток данных

```
ГЛОБАЛЬНЫЙ ТРЕК (Upwork)                РОССИЙСКИЙ ТРЕК
─────────────────────────                ────────────────
Upwork Job Feed                          Kwork / FL.ru / Freelance.ru
      │                                        │
      ▼                                        ▼
Vollna Filter (30+ params)           WorkSonar.ru AI Match (0–100%)
      │                                        │
      ▼                                        ▼
AI Cover Letter Generation           Telegram: Score + Draft
      │                                        │
Business Manager подаёт              [Human: Approve in 1 click]
      │                                        │
      ▼                                        ▼
Client Reply → Telegram Alert        Ручная подача на RU-платформе
      │                                        │
      └──────────────┬──────────────────────────┘
                     ▼
              HubSpot CRM
        Lead → Contacted → Won
```

#### Конфигурация Vollna для маркетинговой аналитики

Рекомендуемые фильтры (30+ доступных):
```yaml
job_filters:
  budget_hourly_min: 25      # $25/hr минимум
  budget_fixed_min: 500      # $500 минимум для fixed-price
  client_rating_min: 4.5     # Только хорошие клиенты
  client_spent_min: 1000     # Клиент потратил минимум $1K на Upwork
  proposals_max: 20          # Не более 20 конкурентов
  posted_within_hours: 2     # Только свежие (первые 2 часа)
  
keywords:
  include: ["marketing analytics", "data analytics", "BI dashboard", 
            "marketing data", "Google Analytics", "attribution model",
            "marketing report", "analytics consultant"]
  exclude: ["logo", "design", "wordpress", "SEO link"]
```

#### Конфигурация WorkSonar для маркетинговой аналитики

```
Категории: IT → Аналитика и Big Data, Маркетинг → Аналитика
Ключевые слова: аналитика, маркетинг, данные, Python, BI, дашборд, Power BI, Tableau
Минус-слова: дизайн, сайт, SEO-статьи, перевод
Минимальный бюджет: 5 000 руб.
```

#### План реализации

**День 1 (3–4 ч):**
- Регистрация в Vollna, добавление Upwork-аккаунта через Business Manager (следовать инструкции Vollna — занимает 30–60 мин)
- Настройка фильтров по шаблону выше
- Активация Telegram-алертов Vollna

**День 2 (2–3 ч):**
- Регистрация в WorkSonar.ru, настройка категорий и ключевых слов
- Настройка Telegram-бота WorkSonar
- Опционально: подключение Flaks.pro для расширенного покрытия RU

**День 3 (2–3 ч):**
- Создание HubSpot account, настройка deal pipeline
- Написание шаблонов откликов для RU-платформ (3–5 базовых)
- Первые живые алерты, калибровка фильтров

#### Сроки и метрики успеха

- **Запуск**: 1–2 дня
- **Целевые метрики через 30 дней**:
  - Upwork: 3–8 автоматических proposals/день (только релевантные через фильтры)
  - RU: 5–15 алертов/день, 3–8 откликов
  - Vollna PVR: цель > 35%
  - HubSpot: 10+ leads в pipeline за месяц

#### Риски и митигация

| Риск | Вероятность | Воздействие | Митигация |
|------|:-----------:|:-----------:|-----------|
| Vollna AI proposals — black box, низкая персонализация | Высокая | Средняя | Использовать Vollna только как monitoring, proposal писать вручную/через n8n |
| Vollna увеличивает тариф или меняет API | Средняя | Средняя | Переход на UpHunt ($89/мес auto-apply) как замена |
| WorkSonar не покрывает специфическую нишу | Средняя | Низкая | Добавить FBot.pro как дополнение ($199 руб.) |
| Upwork новый профиль без JSS — Vollna менее эффективна | Высокая | Высокая | Первые 30 дней — только мониторинг Vollna, proposals вручную |

#### Стоимость

| Компонент | Стоимость/мес |
|-----------|:---:|
| Vollna Auto-bidding | $149 |
| WorkSonar.ru | ~$8 |
| Flaks.pro | ~$5–33 (490–2990 руб./мес) |
| HubSpot Free | $0 |
| Telegram Bot | $0 |
| **ИТОГО** | **~$162–190** |

---

### TOP 3: Intelligence Platform (Вариант 9)

#### Тип: Custom Code + SaaS Hybrid (прицельная высококачественная аналитика)

#### Обоснование выбора

Intelligence Platform — **наиболее соответствующая B2B-стратегии маркетинговой аналитики** архитектура. Вместо объёмного биддинга — прицельные удары: 5–10 высококачественных предложений в день, каждое подкреплённое исследованием бизнеса клиента.

Почему это идеально для B2B-маркетинговой аналитики:
1. **Нишевое позиционирование**: Клиент, ищущий маркетинговую аналитику, ценит демонстрацию понимания его бизнеса в proposal — это само по себе продажа компетентности.
2. **Blue Ocean**: Поиск вакансий с высоким бюджетом и малым числом конкурентов (<5 bids) — уникальное конкурентное преимущество.
3. **Market Intelligence**: PostgreSQL data warehouse + BI-дашборд показывает тренды рынка аналитики — стратегическая ценность сверх лидогенерации.
4. **Compliance**: Human review всех proposals — нулевой риск бана.

#### Стек технологий (с версиями)

| Компонент | Инструмент | Версия/Plan | Роль |
|-----------|-----------|------------|------|
| **Сбор данных: Global** | Apify | Scale $199/мес | Upwork Scraper Actor + PPH Scraper + Freelancer Scraper |
| **Сбор данных: RU** | WorkSonar.ru + Bright Data | $8 + $50–100/мес | RU-платформы + прокси для FL.ru/Kwork |
| **Data Warehouse** | PostgreSQL 16 | Self-hosted (VPS $20/мес) | Центральное хранилище: 6000+ jobs/день |
| **Оркестрация** | n8n | Self-hosted (тот же VPS) | ETL пайплайн Apify → PostgreSQL → Analytics |
| **Analytics Engine** | PostgreSQL SQL + dbt | Бесплатно | Scoring: client_spend × budget_realism × low_competition |
| **Исследование клиента** | Tavily Search API | ~$5–10/мес (50 researches) | Автоматический research компании клиента |
| **Upwork Client History** | Apify Upwork Client Scraper | Включено в план | История трат, рейтинг, предыдущие проекты |
| **AI Proposal** | Anthropic Claude claude-sonnet-4-6 | ~$10–20/мес (50 proposals) | Глубоко персонализированные proposals |
| **BI Dashboard** | Metabase | Self-hosted, бесплатно | Win rate, budget map, trending niches |
| **CRM** | HubSpot Free | $0 | Lead tracking, attribution |
| **Уведомления** | Telegram Bot | $0 | Daily digest: TOP 5–10 opportunities |

#### Архитектура пайплайна

```
┌──────────────────────────────────────────────────────────────────────┐
│                     Intelligence Platform Pipeline                    │
│                                                                      │
│  DATA COLLECTION (24/7)                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────────┐    │
│  │ Apify actors │  │ WorkSonar.ru │  │ Bright Data Proxy      │    │
│  │ • Upwork     │  │ • FL.ru      │  │ • Kwork scraping       │    │
│  │ • PPH        │  │ • Freelance.ru│  │ • Rotating IPs         │    │
│  │ • Freelancer │  └──────┬───────┘  └──────────┬─────────────┘    │
│  └──────┬───────┘         │                     │                   │
│         └─────────────────┼─────────────────────┘                   │
│                           ▼                                          │
│  INTELLIGENCE ENGINE                                                 │
│  ┌────────────────────────────────────────────────────────────┐     │
│  │  PostgreSQL Data Warehouse                                 │     │
│  │  jobs | clients | market_trends | proposals | results     │     │
│  │                                                            │     │
│  │  Analytics Query (ежедневно):                             │     │
│  │  SELECT * FROM jobs                                       │     │
│  │  WHERE client_total_spent > 5000                          │     │
│  │    AND bid_count < 10                                     │     │
│  │    AND budget_hourly > 30                                 │     │
│  │    AND posted_at > NOW() - INTERVAL '6 hours'             │     │
│  │  ORDER BY (client_total_spent * (1/bid_count)) DESC       │     │
│  │  LIMIT 10;                                                │     │
│  └────────────────────────┬───────────────────────────────────┘     │
│                           │ TOP 5–10 opportunities                  │
│                           ▼                                          │
│  DEEP RESEARCH LAYER                                                 │
│  Per each TOP job:                                                   │
│  Tavily → client company research brief (industry, size, pain)      │
│  Upwork API → client history (spent, reviews, projects)             │
│                           │                                          │
│                           ▼                                          │
│  PROPOSAL GENERATION                                                 │
│  Claude claude-sonnet-4-6:                                           │
│  Input: job_desc + client_research + company_KB + portfolio         │
│  Output: 150–250 word proposal + 2 clarifying questions             │
│                           │                                          │
│                           ▼                                          │
│  HUMAN REVIEW (30–45 мин/день)                                      │
│  Telegram daily digest → Review → Edit → Manual submit              │
│                           │                                          │
│                           ▼                                          │
│  RESULTS → PostgreSQL → Metabase BI Dashboard                       │
│  Win rate | PVR | Budget map | Trending niches                      │
└──────────────────────────────────────────────────────────────────────┘
```

#### Scoring-формула для маркетинговой аналитики

```sql
-- Intelligence Score Formula
SELECT 
  job_id,
  title,
  platform,
  
  -- Weighted Intelligence Score
  (
    -- Client quality (40%)
    (CASE WHEN client_total_spent > 10000 THEN 4.0
          WHEN client_total_spent > 5000  THEN 3.0
          WHEN client_total_spent > 1000  THEN 2.0
          ELSE 1.0 END) * 0.40 +
    
    -- Competition level (30%) — Blue Ocean bonus
    (CASE WHEN bid_count < 5  THEN 3.0
          WHEN bid_count < 10 THEN 2.0
          WHEN bid_count < 20 THEN 1.5
          ELSE 1.0 END) * 0.30 +
    
    -- Budget realism (20%)
    (CASE WHEN budget_hourly BETWEEN 30 AND 150 THEN 2.0
          WHEN budget_hourly > 150 THEN 1.5
          ELSE 0.5 END) * 0.20 +
    
    -- Freshness (10%) — first-mover advantage
    (CASE WHEN EXTRACT(EPOCH FROM (NOW() - posted_at))/3600 < 1 THEN 1.0
          WHEN EXTRACT(EPOCH FROM (NOW() - posted_at))/3600 < 3 THEN 0.8
          ELSE 0.5 END) * 0.10
  ) AS intelligence_score

FROM jobs
WHERE 
  is_seen = FALSE
  AND platform_category ILIKE ANY(ARRAY['%analytics%', '%marketing%', '%data%', '%BI%'])
ORDER BY intelligence_score DESC
LIMIT 10;
```

#### Prompt-шаблон для Claude claude-sonnet-4-6

```
Ты — эксперт по B2B-маркетинговой аналитике с 8-летним опытом.

ВАКАНСИЯ:
{job_title}
{job_description}

ИССЛЕДОВАНИЕ КЛИЕНТА (Tavily):
{client_research_brief}

ИСТОРИЯ КЛИЕНТА НА UPWORK:
- Общие траты: ${client_total_spent}
- Средняя оценка фрилансеру: {client_avg_rating}/5
- Предыдущие проекты: {client_past_projects_summary}

НАШИ УСЛУГИ И КЕЙСЫ:
{company_knowledge_base}

ЗАДАЧА:
1. Напиши cover letter 150–250 слов. Структура:
   - Первый абзац: покажи, что понял конкретную проблему клиента (не generic)
   - Второй абзац: 1–2 конкретных кейса из нашего портфолио, прямо релевантных
   - Третий абзац: конкретное предложение mini-audit или first-step engagement
   - Закончи 1–2 уточняющими вопросами, демонстрирующими экспертизу

2. НЕ используй: "I am excited", "I would love to", "I am a perfect fit"

3. Язык: английский (для Upwork/Freelancer), русский (для FL.ru/Kwork)

ФОРМАТ ОТВЕТА:
<cover_letter>
...текст...
</cover_letter>
<questions>
- Вопрос 1
- Вопрос 2
</questions>
<recommended_rate>$XX/hr или $XXX fixed</recommended_rate>
```

#### Apify акторы для Intelligence Platform

| Актор | Marketplace URL | Стоимость | Данные |
|-------|----------------|:---:|--------|
| Upwork Jobs Scraper (apify/upwork-scraper) | apify.com/marketplace | Включено в Scale | title, desc, budget, client_history, bid_count |
| PeoplePerHour Scraper | apify.com/marketplace | Включено | jobs, budgets |
| Freelancer.com Scraper | apify.com/marketplace | Включено | jobs, skills, budget |
| Upwork Client Profile Scraper | Community actor | Включено | client total_spent, reviews, history |

#### План реализации

**Неделя 1 (20–25 ч):**
- Настройка VPS ($20/мес, Ubuntu 22.04): Docker, PostgreSQL 16, n8n self-hosted
- Регистрация Apify Scale ($199/мес), тест 3 акторов
- Создание схемы PostgreSQL: `jobs`, `clients`, `market_trends`, `proposals`, `results`
- n8n workflow: Apify → PostgreSQL ETL (каждые 30 мин)
- WorkSonar.ru для RU-платформ

**Неделя 2 (15–20 ч):**
- Analytics Engine: написание SQL-запросов (scoring formula выше)
- Интеграция Tavily API для research
- Создание company knowledge base (описание услуг, кейсы, портфолио)
- Написание Claude prompt-шаблона и тест на 20 реальных вакансиях
- Telegram Bot: ежедневный digest TOP 10

**Неделя 3 (10–15 ч):**
- Metabase: подключение к PostgreSQL, первые дашборды
- HubSpot CRM: pipeline + webhook при создании proposal
- Калибровка scoring weights по первым результатам
- Go-live: первые 5–10 реальных proposals

#### Сроки и метрики успеха

- **Запуск (MVP)**: 1–2 недели
- **Полная функциональность**: 2–3 недели
- **Целевые метрики через 30 дней**:
  - Proposals: 5–10/день (quality over quantity)
  - Upwork PVR: цель > 40% (выше рынка — за счёт исследования)
  - Reply Rate: цель > 20% (2× рынок — за счёт глубокой персонализации)
  - Blue Ocean jobs найдено/мес: 20–40 (высокий бюджет + мало конкурентов)

#### Риски и митигация

| Риск | Вероятность | Воздействие | Митигация |
|------|:-----------:|:-----------:|-----------|
| Apify акторы устаревают при смене структуры Upwork | Средняя | Средняя | Community поддерживает акторы; альтернатива — UpHunt API ($89/мес) |
| Tavily research возвращает нерелевантные данные | Средняя | Низкая | Добавить manual research для TOP 3 ежедневно |
| VPS outage — потеря данных | Низкая | Высокая | Ежедневные backups PostgreSQL → S3 ($1–2/мес) |
| Bright Data прокси стоят дорого для RU-платформ | Средняя | Средняя | WorkSonar.ru как primary RU-источник без необходимости в прокси |
| Сложность поддержки растёт | Средняя | Средняя | Метрики мониторинга в Metabase; Grafana alerts при падении пайплайна |
| Ограниченный объём (5–10/день) | Определённо | Намеренно | По достижению Top Rated на Upwork — переход к n8n Multi-Platform (V4) для масштаба |

#### Стоимость

| Компонент | Стоимость/мес |
|-----------|:---:|
| Apify Scale | $199 |
| Bright Data (прокси для RU) | $50–100 |
| VPS (PostgreSQL + n8n + Metabase) | $20–40 |
| Tavily Search API | $5–10 |
| Anthropic Claude API | $10–20 |
| WorkSonar.ru | $8 |
| HubSpot CRM | $0 |
| **ИТОГО** | **$292–377** |

---

## 5. Сравнительная таблица TOP 3

| Критерий | TOP 1: n8n Multi-Platform | TOP 2: SaaS Hybrid | TOP 3: Intelligence Platform |
|----------|:---:|:---:|:---:|
| **Тип** | n8n Workflow | SaaS / No-code | Custom Code + SaaS |
| **Стоимость/мес** | $92–107 | $162–167 | $292–377 |
| **Запуск** | 2–3 дня | 1–2 дня | 1–2 недели |
| **Dev-часы** | 8–12 ч | 4–8 ч | 40–60 ч |
| **Платформы Global** | Upwork, Freelancer, Guru, PPH | Upwork | Upwork, Freelancer, PPH |
| **Платформы RU** | Нет | FL.ru, Kwork, 4 других | FL.ru, Kwork (WorkSonar) |
| **Proposals/день** | 5–15 | 3–8 (Upwork) + 3–8 (RU) | 5–10 |
| **Персонализация** | Средняя (AI draft) | Низкая (Vollna black box) | Высокая (research + Claude) |
| **Compliance риск** | Низкий | Очень низкий | Нулевой |
| **AI-возможности** | Скоринг + draft | Black box | Scoring + Research + Deep writing |
| **Масштабируемость** | Средняя | Ограниченная (SaaS caps) | Высокая (data warehouse) |
| **Market Intelligence** | Нет | Нет | Да (PostgreSQL + Metabase BI) |
| **Human Review** | Обязателен | Частичный (Upwork авто) | Обязателен |
| **Взвешенный балл** | 6.65 | 7.35 | 7.95 |

---

## 6. Рекомендованная стратегия развёртывания

### Эволюционный путь (рекомендуется)

```
НЕДЕЛЯ 1–2:   TOP 2 (SaaS Hybrid RU+Global)
              Немедленный старт, нулевая разработка.
              Цель: первые 10+ proposals на Upwork и RU.
              Стоимость: ~$162/мес
                        │
                        ▼
МЕСЯЦ 1–2:   + TOP 1 (n8n Multi-Platform) параллельно
              Добавить Freelancer.com, Guru, PPH.
              Итого: ~$250–270/мес за оба трека
                        │
                        ▼
МЕСЯЦ 2–3:   TOP 3 (Intelligence Platform)
              При накоплении данных о win rate — запуск
              Intelligence Platform для качественного слоя.
              Цель: Blue Ocean + Deep Research proposals.
              Итого: ~$450–550/мес (все три активны)
                        │
                        ▼
МЕСЯЦ 4–6:   Оптимизация
              По данным Metabase: отключить низкоэффективные
              платформы, перенаправить бюджет в TOP performer.
              Цель: снизить до $250–350/мес при сохранении результатов.
```

### Параллельное развёртывание (при наличии команды)

Если есть технический специалист: развернуть TOP 1 и TOP 3 одновременно (неделя 1), добавить TOP 2 как быстрый RU-трек (2–3 дня).

---

## 7. Почему именно эти три варианта: итоговые тезисы

**TOP 1 (n8n Multi-Platform)** — единственный вариант, дающий 4 глобальных платформы в одном пайплайне при бюджете < $110/мес. Прозрачность данных в Google Sheets + гибкость n8n делают его идеальным инструментом для итерации по промптам и скорингу.

**TOP 2 (SaaS Hybrid RU+Global)** — единственный вариант с compliance-safe автобиддингом на Upwork (Vollna Business Manager) и одновременным покрытием 6 российских платформ (WorkSonar). Нулевой код = нулевое время запуска. Незаменим для немедленного старта без технических ресурсов.

**TOP 3 (Intelligence Platform)** — единственный вариант, позволяющий B2B-компании маркетинговой аналитики продавать свою компетентность уже в proposal. Deep research клиента + Blue Ocean scoring + Metabase BI = долгосрочное конкурентное преимущество, недоступное конкурентам на no-code стеке.

**Вместе три варианта покрывают:**
- Все платформы (Upwork, Freelancer.com, Guru, PeoplePerHour, FL.ru, Kwork, Freelance.ru)
- Все типы реализации (n8n workflow, SaaS/no-code, custom code)
- Все уровни автоматизации (65%, 70%, 75%)
- Диапазон стоимости от $92 до $377/мес
- Ни один не дублирует другой по основной ценности

---

*Документ подготовлен на основе исследований 01–05 в /03-freelance-platforms/research/*  
*Все стоимости — апрель 2026. LLM-модели: claude-4.5-haiku (scoring), claude-sonnet-4-6 (proposal writing)*
