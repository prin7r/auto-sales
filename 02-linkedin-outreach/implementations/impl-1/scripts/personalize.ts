/**
 * Claude AI Personalization Script — LinkedIn Outreach impl-1
 *
 * Standalone script that generates personalized LinkedIn messages.
 * Can be run directly or called from n8n via Execute Command node.
 *
 * Usage:
 *   npx ts-node personalize.ts --step connection --firstName John --headline "VP Marketing at Acme" --company Acme --location "San Francisco"
 *   npx ts-node personalize.ts --step day0 --firstName John --headline "CMO at SaaS Co" --company "SaaS Co" --location Moscow
 *
 * Environment:
 *   ANTHROPIC_API_KEY — required
 *   CLAUDE_MODEL — optional, defaults to claude-haiku-4-5
 *   COMPANY_NAME — your company name
 *   SENDER_NAME — your name
 *   COMPANY_VALUE_PROP — one-line value proposition
 *   CALENDAR_LINK — booking link (used in day14 CTA)
 */

import * as https from "https";
import * as fs from "fs";
import * as path from "path";

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

interface ProspectData {
  firstName: string;
  lastName?: string;
  headline: string;
  company: string;
  location: string;
  language?: "ru" | "en" | "auto";
}

type MessageStep =
  | "connection"
  | "day0"
  | "day4"
  | "day8"
  | "day14"
  | "classify";

interface PersonalizationResult {
  step: MessageStep;
  language: "ru" | "en";
  message: string;
  charCount: number;
  model: string;
  promptTokens?: number;
  outputTokens?: number;
}

interface ReplyClassification {
  intent:
    | "INTERESTED"
    | "NOT_INTERESTED"
    | "QUESTION"
    | "SCHEDULING"
    | "CONFUSED"
    | "OUT_OF_OFFICE";
  confidence: number;
  summary: string;
  urgency: "high" | "medium" | "low";
  suggested_response: string;
  action_required: boolean;
  include_calendar: boolean;
}

// ---------------------------------------------------------------------------
// Config
// ---------------------------------------------------------------------------

const config = {
  apiKey: process.env.ANTHROPIC_API_KEY || "",
  model: process.env.CLAUDE_MODEL || "claude-haiku-4-5",
  companyName: process.env.COMPANY_NAME || "our company",
  senderName: process.env.SENDER_NAME || "the team",
  senderTitle: process.env.SENDER_TITLE || "",
  valueProp:
    process.env.COMPANY_VALUE_PROP ||
    "We help B2B marketing teams turn scattered campaign data into clear ROI stories",
  calendarLink: process.env.CALENDAR_LINK || "",
  painPoints: process.env.COMPANY_PAIN_POINTS || "attribution, ROI measurement, marketing analytics",
  caseStudy: process.env.COMPANY_CASE_STUDY_TEASER || "",
};

const RU_LOCATIONS = [
  "russia",
  "moscow",
  "saint petersburg",
  "novosibirsk",
  "yekaterinburg",
  "kazan",
  "россия",
  "москва",
  "санкт-петербург",
  "беларусь",
  "belarus",
  "minsk",
  "kazakhstan",
  "almaty",
  "ukraine",
  "kyiv",
];

// ---------------------------------------------------------------------------
// Language Detection
// ---------------------------------------------------------------------------

function detectLanguage(location: string, override?: string): "ru" | "en" {
  if (override === "ru") return "ru";
  if (override === "en") return "en";

  const loc = location.toLowerCase();
  return RU_LOCATIONS.some((rl) => loc.includes(rl)) ? "ru" : "en";
}

// ---------------------------------------------------------------------------
// Anthropic API Call
// ---------------------------------------------------------------------------

function callClaude(
  systemPrompt: string,
  userPrompt: string,
  maxTokens = 400
): Promise<{ text: string; inputTokens: number; outputTokens: number }> {
  return new Promise((resolve, reject) => {
    if (!config.apiKey) {
      reject(new Error("ANTHROPIC_API_KEY not set"));
      return;
    }

    const body = JSON.stringify({
      model: config.model,
      max_tokens: maxTokens,
      system: systemPrompt,
      messages: [{ role: "user", content: userPrompt }],
    });

    const options = {
      hostname: "api.anthropic.com",
      port: 443,
      path: "/v1/messages",
      method: "POST",
      headers: {
        "x-api-key": config.apiKey,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
        "content-length": Buffer.byteLength(body),
      },
    };

    const req = https.request(options, (res) => {
      let data = "";
      res.on("data", (chunk) => (data += chunk));
      res.on("end", () => {
        try {
          const parsed = JSON.parse(data);
          if (parsed.error) {
            reject(new Error(`Anthropic API error: ${parsed.error.message}`));
            return;
          }
          resolve({
            text: parsed.content?.[0]?.text?.trim() || "",
            inputTokens: parsed.usage?.input_tokens || 0,
            outputTokens: parsed.usage?.output_tokens || 0,
          });
        } catch (e) {
          reject(new Error(`Failed to parse API response: ${data}`));
        }
      });
    });

    req.on("error", reject);
    req.write(body);
    req.end();
  });
}

// ---------------------------------------------------------------------------
// System Prompts per Step
// ---------------------------------------------------------------------------

function getSystemPrompt(step: MessageStep, language: "ru" | "en"): string {
  const ctx = `Company: ${config.companyName}. Value prop: ${config.valueProp}. Sender: ${config.senderName}${config.senderTitle ? ", " + config.senderTitle : ""}.`;

  const prompts: Record<MessageStep, Record<"ru" | "en", string>> = {
    connection: {
      ru: `Ты эксперт в B2B продажах и LinkedIn-аутриче. Пишешь персонализированные заявки на подключение в LinkedIn.

СТРОГИЕ ПРАВИЛА:
- Максимум 280 символов
- НЕТ шаблонных фраз: "интересный профиль", "заметил ваш профиль", "у нас есть общие связи", "хотел бы подключиться"
- Конкретная привязка к роли или компании человека
- Профессиональный, не навязчивый тон
- НЕТ вопроса в конце (создает ощущение продажи)
- Цель: вызвать интерес, не продать

${ctx}

Output ТОЛЬКО текст заявки. Без кавычек, без пояснений.`,

      en: `You write personalized LinkedIn connection request notes for a B2B marketing analytics company.

STRICT RULES:
- Maximum 280 characters
- NO generic phrases: "came across your profile", "mutual connections", "interesting profile", "would love to connect"
- Specific reference to their role, company, or visible context
- Professional, non-pushy tone
- Do NOT end with a question (feels salesy on connection notes)
- Goal: spark curiosity, not close a sale

${ctx}

Output ONLY the note text. No quotes, no explanation.`,
    },

    day0: {
      ru: `Ты пишешь приветственное сообщение сразу после принятия заявки в LinkedIn.

ПРАВИЛА:
- 2-3 предложения максимум
- Поблагодари за подключение (одна фраза, не "рад что вы приняли мою заявку")
- Одно предложение о том, чем занимаемся — конкретно, не рекламно
- НЕТ призыва к действию, НЕТ ссылки на встречу
- НЕТ вопросов про "болевые точки"
- Тон: тёплый, дружелюбный

${ctx}`,

      en: `You write a LinkedIn welcome DM sent right after connection acceptance.

RULES:
- 2-3 sentences maximum
- Thank for connecting (brief, not "I'm so happy you accepted")
- One sentence about what we do — specific, not corporate-speak
- NO call to action, NO meeting request link
- NO "what are your pain points" questions
- Tone: warm, genuine, peer-level

${ctx}`,
    },

    day4: {
      ru: `Ты пишешь follow-up в LinkedIn на 4-й день после первого касания. Ответа не было.

ПРАВИЛА:
- 3-4 предложения
- Поделись конкретным инсайтом, данными или наблюдением полезным для их роли
- Привяжи к их отрасли или должности
- НЕТ питча, НЕТ ссылки на звонок
- Можно мягко упомянуть что "пишешь это подробнее" или "есть короткий разбор"
- Цель: дать реальную ценность

${ctx}. Боли клиентов: ${config.painPoints}.`,

      en: `You write a Day 4 LinkedIn follow-up after no reply.

RULES:
- 3-4 sentences
- Share a specific data insight, framework, or observation useful for their role
- Connect it to their industry or specific job function
- NO pitch, NO meeting link
- Can softly mention you're "writing this up" or "have a quick breakdown"
- Goal: deliver real value, spark curiosity

${ctx}. Client pain points: ${config.painPoints}.`,
    },

    day8: {
      ru: `Ты пишешь follow-up в LinkedIn на 8-й день. Ответа не было.
Тема: кейс или результат похожей компании/роли.

ПРАВИЛА:
- 3-4 предложения
- Упомяни конкретный результат (можно анонимно: "один из наших клиентов в B2B SaaS")
- Привяжи к ситуации получателя
- Мягкий намёк что можешь помочь, но НЕТ прямого питча

${ctx}. Пример кейса: ${config.caseStudy || "сократили время подготовки маркетинговых отчётов с 3 дней до 4 часов"}.`,

      en: `You write a Day 8 LinkedIn follow-up after no reply.
Theme: a relevant case study or result.

RULES:
- 3-4 sentences
- Mention a concrete result (anonymized: "a B2B SaaS marketing team we work with")
- Connect it to their situation
- Soft implication you could help, NOT a direct pitch

${ctx}. Case study: ${config.caseStudy || "reduced marketing report prep from 3 days to 4 hours"}.`,
    },

    day14: {
      ru: `Ты пишешь финальное follow-up сообщение в LinkedIn (14-й день, последнее в цепочке).

ПРАВИЛА:
- 2-3 предложения
- Короткий прямой призыв к действию
- Предложи 15-минутный звонок или конкретный вопрос
- Дай понять что это последнее сообщение (без давления: "не буду больше писать, но...")
- Уважи их время: "если не актуально — всё равно рад был подключиться"
- Включи ссылку на календарь: ${config.calendarLink}

${ctx}`,

      en: `You write the final Day 14 LinkedIn follow-up (last in sequence).

RULES:
- 2-3 sentences
- Short, direct CTA
- Offer 15-min call or a direct yes/no question
- Signal this is the last outreach (no pressure: "I won't bother you further, but...")
- Respect their time: "either way, glad we're connected"
- Include calendar link: ${config.calendarLink}

${ctx}`,
    },

    classify: {
      ru: `Ты B2B sales ассистент, анализирующий ответы в LinkedIn. Классифицируй намерение и предложи ответ. Выводи только валидный JSON без markdown.`,
      en: `You are a B2B sales assistant analyzing LinkedIn replies. Classify intent and draft a response. Output valid JSON only, no markdown fences.`,
    },
  };

  return prompts[step][language];
}

// ---------------------------------------------------------------------------
// Message Generators per Step
// ---------------------------------------------------------------------------

async function generateMessage(
  step: MessageStep,
  prospect: ProspectData
): Promise<PersonalizationResult> {
  const language = detectLanguage(prospect.location, prospect.language);
  const system = getSystemPrompt(step, language);

  let userPrompt: string;

  if (step === "classify") {
    throw new Error("Use classifyReply() for reply classification");
  }

  userPrompt = `Prospect:
- Name: ${prospect.firstName}${prospect.lastName ? " " + prospect.lastName : ""}
- Title / Headline: ${prospect.headline}
- Company: ${prospect.company}
- Location: ${prospect.location}
- Language: ${language}

Write the ${step} LinkedIn message now. Output ONLY the message text.`;

  const maxTokens = step === "connection" ? 150 : 500;
  const result = await callClaude(system, userPrompt, maxTokens);

  let message = result.text;

  // Enforce 280 char limit for connection notes
  if (step === "connection" && message.length > 280) {
    message = message.substring(0, 277) + "...";
    console.warn(
      `[PERSONALIZE] Connection note truncated from ${result.text.length} to 280 chars`
    );
  }

  return {
    step,
    language,
    message,
    charCount: message.length,
    model: config.model,
    promptTokens: result.inputTokens,
    outputTokens: result.outputTokens,
  };
}

// ---------------------------------------------------------------------------
// Reply Classifier
// ---------------------------------------------------------------------------

async function classifyReply(
  replyText: string,
  prospect: ProspectData
): Promise<ReplyClassification & { suggested_response: string }> {
  // Detect language from reply text heuristic (Cyrillic chars = Russian)
  const hasCyrillic = /[а-яёА-ЯЁ]/.test(replyText);
  const language = hasCyrillic ? "ru" : "en";

  const system = getSystemPrompt("classify", language);

  const userPrompt = `Analyze this LinkedIn reply and output JSON with these exact fields:
{
  "intent": "INTERESTED|NOT_INTERESTED|QUESTION|SCHEDULING|CONFUSED|OUT_OF_OFFICE",
  "confidence": 0.0-1.0,
  "summary": "1-sentence English summary",
  "urgency": "high|medium|low",
  "suggested_response": "Draft response in ${language === "ru" ? "Russian" : "English"}, max 3 sentences. Warm, professional.",
  "action_required": true/false,
  "include_calendar": true/false
}

Reply text: ${replyText}
Sender name: ${prospect.firstName}
Sender title: ${prospect.headline}
Company: ${prospect.company}`;

  const result = await callClaude(system, userPrompt, 600);

  // Parse JSON, stripping any markdown fences Claude might add
  const cleaned = result.text
    .replace(/```json\n?/g, "")
    .replace(/```\n?/g, "")
    .trim();

  try {
    return JSON.parse(cleaned);
  } catch {
    console.error("[PERSONALIZE] Failed to parse classification JSON:", result.text);
    return {
      intent: "CONFUSED",
      confidence: 0.5,
      summary: "Could not parse reply",
      urgency: "low",
      suggested_response: "",
      action_required: true,
      include_calendar: false,
    };
  }
}

// ---------------------------------------------------------------------------
// CLI Interface
// ---------------------------------------------------------------------------

async function runCLI() {
  const args = process.argv.slice(2);
  const flags: Record<string, string> = {};

  for (let i = 0; i < args.length; i += 2) {
    const key = args[i].replace(/^--/, "");
    flags[key] = args[i + 1] || "";
  }

  const step = (flags.step || "connection") as MessageStep;

  if (step === "classify") {
    const replyText = flags.reply;
    if (!replyText) {
      console.error("Error: --reply required for classify step");
      process.exit(1);
    }

    const prospect: ProspectData = {
      firstName: flags.firstName || "Unknown",
      headline: flags.headline || "",
      company: flags.company || "",
      location: flags.location || "",
    };

    const classification = await classifyReply(replyText, prospect);
    console.log(JSON.stringify(classification, null, 2));
    return;
  }

  const requiredFields = ["firstName", "headline", "company", "location"];
  for (const field of requiredFields) {
    if (!flags[field]) {
      console.error(`Error: --${field} is required`);
      process.exit(1);
    }
  }

  const prospect: ProspectData = {
    firstName: flags.firstName,
    lastName: flags.lastName,
    headline: flags.headline,
    company: flags.company,
    location: flags.location,
    language: flags.language as "ru" | "en" | "auto" | undefined,
  };

  const result = await generateMessage(step, prospect);

  if (flags.format === "json") {
    console.log(JSON.stringify(result, null, 2));
  } else {
    console.log("\n" + "=".repeat(60));
    console.log(`Step: ${result.step} | Language: ${result.language} | Chars: ${result.charCount}`);
    console.log("=".repeat(60));
    console.log(result.message);
    console.log("=".repeat(60) + "\n");
  }
}

// ---------------------------------------------------------------------------
// Module Exports (for n8n Code nodes and tests)
// ---------------------------------------------------------------------------

export { generateMessage, classifyReply, detectLanguage, ProspectData, PersonalizationResult, ReplyClassification };

// Run CLI if called directly
if (require.main === module) {
  runCLI().catch((err) => {
    console.error("Error:", err.message);
    process.exit(1);
  });
}
