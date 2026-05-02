import Anthropic from '@anthropic-ai/sdk';
import { prisma } from '@engine/db';
import { scheduleSend } from '@engine/queue';

const anthropic = new Anthropic({
  apiKey: process.env.ANTHROPIC_API_KEY,
});

const WRITING_MODEL = process.env.ANTHROPIC_WRITING_MODEL ?? 'claude-sonnet-4-6';

// ── Russian spam words (Mail.ru / Yandex filters) ─────────────────────────────

const RU_SPAM_WORDS = [
  'бесплатно', 'акция', 'скидка', 'выгода', 'деньги', 'заработок',
  'кредит', 'займ', 'срочно', 'сейчас же', 'немедленно', 'гарантированно',
  'успех', 'победа', 'миллион', 'прибыль', 'эксклюзивный',
];

const EN_SPAM_WORDS = [
  'free', 'guaranteed', 'winner', 'urgent', 'click here', 'buy now',
  'limited time', 'act now', 'earn money', 'risk-free', 'no obligation',
  'special offer', 'amazing', 'incredible', '100%',
];

// ── Email step definitions ────────────────────────────────────────────────────

interface EmailContent {
  subject: string;
  body: string;
}

interface GeneratedEmails {
  step1: EmailContent;
  step2: EmailContent;
  step3: EmailContent;
  step4: EmailContent;
}

// ── System prompts ────────────────────────────────────────────────────────────

function buildSystemPrompt(market: 'RU' | 'GLOBAL'): string {
  if (market === 'RU') {
    return `Ты — B2B-специалист по холодным письмам для компании по маркетинговой аналитике.

НАШИ УСЛУГИ: Маркетинговая аналитика, атрибуция кампаний, аналитические дашборды для маркетинговых команд, стратегические отчёты по ROI.

ПРАВИЛА НАПИСАНИЯ:
- Язык: русский, деловой стиль, форма обращения "Вы"
- Структура: проблема → усиление → решение (PAS)
- Лимит: строго до 70 слов в теле письма
- CTA: предложить 15-минутный звонок (не "демо")
- Начало: "Добрый день, {first_name}!"
- Не использовать: агрессивный американский стиль продаж, восклицательные знаки, слово "бесплатно"
- Упомяни ОДИН конкретный факт из контекста

ФОРМАТ ОТВЕТА (строго JSON):
{
  "subject": "тема письма до 7 слов",
  "body": "тело письма"
}`;
  }

  return `You are a B2B cold email specialist for a marketing analytics company.

OUR SERVICES: Marketing analytics, campaign ROI attribution, marketing data dashboards, strategic analytics reports for marketing teams.

WRITING RULES:
- Framework: PAS (Pain → Agitate → Solve)
- Limit: strictly under 80 words in the body
- CTA: request a 15-minute call (not "book a demo")
- Subject: under 7 words, no questions, no "I hope this finds you well"
- Reference ONE specific fact from the research context
- Avoid: spam trigger words, excessive punctuation, claims you can't verify
- Tone: direct, professional, peer-to-peer (not vendor → buyer)

RESPONSE FORMAT (strict JSON):
{
  "subject": "subject line under 7 words",
  "body": "email body"
}`;
}

function buildStepPrompt(
  step: 1 | 2 | 3 | 4,
  market: 'RU' | 'GLOBAL',
  lead: { firstName: string | null; company: string; position: string | null },
  researchContext: string,
): string {
  const stepInstructions: Record<number, string> = {
    1: market === 'RU'
      ? `Первое касание. Представьтесь, упомяните конкретную боль компании ${lead.company} и предложите 15-минутный звонок.`
      : `Initial outreach to ${lead.firstName ?? 'there'} at ${lead.company}. Identify their likely pain point, agitate it briefly, present our solution.`,
    2: market === 'RU'
      ? `Follow-up #1. Короткое напоминание через 3 дня. Другой угол — результат клиента (например: "Наш клиент в похожей отрасли снизил CPA на 30% за 2 месяца"). CTA: 15-минутный звонок.`
      : `Follow-up #1 (day 3). Short reminder with a different angle — use a specific client result or industry stat. Keep it under 60 words.`,
    3: market === 'RU'
      ? `Follow-up #2. Через 7 дней после первого. Добавьте социальное доказательство или кейс. Покажите, что понимаете их бизнес.`
      : `Follow-up #2 (day 7). Add social proof or a mini case study. Demonstrate you understand their specific situation.`,
    4: market === 'RU'
      ? `Финальное письмо. Мягко закрывает последовательность. Спросите, актуально ли это направление сейчас. Без давления.`
      : `Final email (breakup). Light touch — ask if this is even a priority right now. No pressure. Leave the door open.`,
  };

  return `Step ${step} email for: ${lead.firstName ?? 'the decision maker'} (${lead.position ?? 'unknown role'}) at ${lead.company}.

Research Context:
${researchContext}

Instruction: ${stepInstructions[step]}`;
}

// ── Quality Gate ──────────────────────────────────────────────────────────────

function qualityCheck(email: EmailContent, market: 'RU' | 'GLOBAL'): {
  passed: boolean;
  issues: string[];
} {
  const issues: string[] = [];
  const words = email.body.trim().split(/\s+/).length;

  if (words > 100) issues.push(`Too long: ${words} words (max 100)`);
  if (email.subject.split(/\s+/).length > 10) issues.push('Subject too long');
  if (!email.subject || !email.body) issues.push('Missing subject or body');

  const spamWords = market === 'RU' ? RU_SPAM_WORDS : EN_SPAM_WORDS;
  const bodyLower = email.body.toLowerCase();
  const foundSpam = spamWords.filter((w) => bodyLower.includes(w));
  if (foundSpam.length > 0) issues.push(`Spam words detected: ${foundSpam.join(', ')}`);

  return { passed: issues.length === 0, issues };
}

// ── Main Generator ────────────────────────────────────────────────────────────

async function generateEmailStep(
  step: 1 | 2 | 3 | 4,
  market: 'RU' | 'GLOBAL',
  lead: { firstName: string | null; company: string; position: string | null },
  researchContext: string,
  retries = 2,
): Promise<EmailContent> {
  for (let attempt = 0; attempt <= retries; attempt++) {
    const stricterInstruction = attempt > 0 ? '\n\nIMPORTANT: Be more concise. Strictly under 70 words.' : '';

    const response = await anthropic.messages.create({
      model: WRITING_MODEL,
      max_tokens: 512,
      system: buildSystemPrompt(market),
      messages: [
        {
          role: 'user',
          content: buildStepPrompt(step, market, lead, researchContext) + stricterInstruction,
        },
      ],
    });

    const content = response.content[0];
    if (content?.type !== 'text') continue;

    try {
      // Extract JSON from response (may be wrapped in markdown)
      const jsonMatch = content.text.match(/\{[\s\S]*\}/);
      if (!jsonMatch) continue;

      const parsed = JSON.parse(jsonMatch[0]) as EmailContent;
      const { passed } = qualityCheck(parsed, market);

      if (passed || attempt === retries) {
        return parsed;
      }
    } catch {
      if (attempt === retries) throw new Error(`Failed to parse AI response for step ${step}`);
    }
  }

  throw new Error(`Failed to generate email step ${step} after retries`);
}

export async function writeEmails(leadId: string, market: 'RU' | 'GLOBAL'): Promise<void> {
  const lead = await prisma.lead.findUniqueOrThrow({
    where: { id: leadId },
    select: { firstName: true, company: true, position: true, researchContext: true, status: true },
  });

  if (!lead.researchContext) {
    throw new Error(`Lead ${leadId} has no research context — run enrichment first`);
  }

  // Generate all 4 steps (can be parallelized)
  const [step1, step2, step3, step4] = await Promise.all([
    generateEmailStep(1, market, lead, lead.researchContext),
    generateEmailStep(2, market, lead, lead.researchContext),
    generateEmailStep(3, market, lead, lead.researchContext),
    generateEmailStep(4, market, lead, lead.researchContext),
  ]);

  const generatedEmails: GeneratedEmails = { step1, step2, step3, step4 };

  const step1DelayDays = parseInt(process.env.SEQUENCE_STEP_1_DELAY_DAYS ?? '0', 10);
  const nextSendAt = new Date();
  nextSendAt.setDate(nextSendAt.getDate() + step1DelayDays);

  await prisma.lead.update({
    where: { id: leadId },
    data: {
      generatedEmails,
      status: 'READY',
      nextSendAt,
    },
  });

  // Schedule first send
  await scheduleSend(leadId, 1);
}

// ── Reply Classifier ──────────────────────────────────────────────────────────

const CLASSIFY_MODEL = process.env.ANTHROPIC_CLASSIFY_MODEL ?? 'claude-haiku-4-5'; // haiku-4-5 is latest haiku (no haiku-4-6 yet)

export type ReplyIntent =
  | 'INTERESTED'
  | 'NOT_INTERESTED'
  | 'QUESTION'
  | 'WRONG_PERSON'
  | 'UNSUBSCRIBE'
  | 'OUT_OF_OFFICE'
  | 'AUTO_REPLY';

export async function classifyReply(replyText: string): Promise<ReplyIntent> {
  const response = await anthropic.messages.create({
    model: CLASSIFY_MODEL,
    max_tokens: 64,
    system: 'Classify this email reply into exactly one category. Reply with ONLY the category name, nothing else.',
    messages: [
      {
        role: 'user',
        content: `Categories: INTERESTED, NOT_INTERESTED, QUESTION, WRONG_PERSON, UNSUBSCRIBE, OUT_OF_OFFICE, AUTO_REPLY\n\nReply text:\n${replyText.slice(0, 1000)}`,
      },
    ],
  });

  const content = response.content[0];
  if (content?.type !== 'text') return 'QUESTION';

  const intent = content.text.trim().toUpperCase() as ReplyIntent;
  const valid: ReplyIntent[] = ['INTERESTED', 'NOT_INTERESTED', 'QUESTION', 'WRONG_PERSON', 'UNSUBSCRIBE', 'OUT_OF_OFFICE', 'AUTO_REPLY'];
  return valid.includes(intent) ? intent : 'QUESTION';
}
