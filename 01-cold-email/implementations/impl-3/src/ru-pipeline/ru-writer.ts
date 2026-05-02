// ============================================================
// Russian Email Writer
// Claude Sonnet with Russian-specific prompts for the RU pipeline
// ============================================================

import { generateEmail, EmailGenerationResult, LeadContext } from "../shared/anthropic-client.js";
import { runQualityGate } from "../shared/quality-gate.js";

const RU_SYSTEM_PROMPT = `Ты — B2B-специалист по холодным письмам для компании по маркетинговой аналитике.

НАШИ УСЛУГИ:
- Маркетинговая аналитика и атрибуция для B2B
- Измерение ROI маркетинговых вложений
- Data инфраструктура для маркетинговых команд
- BI-дашборды для маркетинга
- Стратегические отчёты и тактические рекомендации

ТИПИЧНЫЙ РЕЗУЛЬТАТ: снижение CAC на 25–35% за 90 дней благодаря точной атрибуции.

ПРАВИЛА ПИСЬМА:
1. Обращение: Добрый день, {first_name}!
2. Структура PAS: Проблема → Усиление → Решение
3. Упомяни ОДИН конкретный факт о компании (из контекста)
4. Лимит: 65–80 слов в теле письма
5. Один CTA: предложи 15-минутный звонок
6. НЕ используй: "хочу предложить", "уникальное предложение", "гарантированно"
7. Стиль: деловой, не продажный, экспертный
8. Тема письма: до 7 слов, без вопросов

ФОРМАТ ОТВЕТА (JSON только):
{
  "subject": "тема письма",
  "body": "тело письма"
}`;

const RU_USER_TEMPLATE = `Напиши холодное письмо этапа {stage}.

ЛИИД:
- Имя: {first_name} {last_name}
- Должность: {position}
- Компания: {company}
- ОКВЭД: {okved}
- Выручка: {revenue_rub} руб.

КОНТЕКСТ ДЛЯ ПЕРСОНАЛИЗАЦИИ:
{company_research}

${stage === 1 ? "" : "Это письмо является {stage}-м в последовательности. Не повторяй первое письмо. Добавь новую точку зрения или кейс."}

Верни только JSON с ключами "subject" и "body".`;

const STAGE_PROMPTS: Record<number, string> = {
  1: `Это первое письмо (холодный аутрич). Установи проблему конкретно для их отрасли.`,
  2: `Это второе письмо (3 дня после первого). Упомяни, что не получил ответа. Добавь конкретный кейс или результат из схожей компании.`,
  3: `Это третье письмо (7 дней). Поделись инсайтом, полезным для их роли — без прямого питча.`,
  4: `Это финальное письмо (14 дней). Скажи, что это последнее сообщение. Сделай мягкий, человечный CTA.`,
};

export async function generateRuEmail(
  lead: LeadContext,
  stage: number
): Promise<EmailGenerationResult & { quality_passed: boolean }> {
  const stageNote = STAGE_PROMPTS[stage] || STAGE_PROMPTS[1];
  const systemPrompt = `${RU_SYSTEM_PROMPT}\n\nДОПОЛНИТЕЛЬНО ДЛЯ ЭТОГО ЭТАПА: ${stageNote}`;

  let result: EmailGenerationResult | null = null;
  let lastError: string = "";

  // Up to 2 retries
  for (let attempt = 1; attempt <= 2; attempt++) {
    try {
      result = await generateEmail(lead, stage, systemPrompt, RU_USER_TEMPLATE);

      const qc = runQualityGate(result.subject, result.body, "ru");

      if (qc.passed) {
        return { ...result, quality_passed: true };
      }

      // On first failure, retry with stricter prompt
      lastError = qc.errors.join("; ");
      console.warn(
        `[RU_WRITER] Attempt ${attempt} failed quality gate: ${lastError}`
      );

      if (attempt === 1) {
        // Modify prompt to be stricter
        systemPrompt.replace(
          "65–80 слов",
          `65–80 слов СТРОГО. Предыдущая попытка не прошла: ${lastError}`
        );
      }
    } catch (err) {
      lastError = err instanceof Error ? err.message : String(err);
      console.error(`[RU_WRITER] Attempt ${attempt} error: ${lastError}`);
    }
  }

  // Return last result even if quality check failed — caller decides
  if (result) {
    return { ...result, quality_passed: false };
  }

  throw new Error(`[RU_WRITER] Failed to generate email after 2 attempts: ${lastError}`);
}

export async function generateRuSequence(
  lead: LeadContext
): Promise<Array<EmailGenerationResult & { quality_passed: boolean; stage: number }>> {
  const stages = [1, 2, 3, 4];
  const emails = [];

  for (const stage of stages) {
    const email = await generateRuEmail(lead, stage);
    emails.push({ ...email, stage });
    // Small delay to avoid rate limits
    await new Promise((r) => setTimeout(r, 1000));
  }

  return emails;
}
