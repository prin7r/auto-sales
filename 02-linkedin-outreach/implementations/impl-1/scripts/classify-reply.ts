/**
 * Reply Intent Classifier — LinkedIn Outreach impl-1
 *
 * Classifies incoming LinkedIn replies into intent categories
 * and generates suggested responses.
 *
 * Can be run standalone or imported by personalize.ts.
 *
 * Usage:
 *   npx ts-node classify-reply.ts --reply "Yes, I'd be interested in a call" --firstName John --headline "CMO at Acme"
 *   npx ts-node classify-reply.ts --reply "Не актуально, спасибо" --firstName Иван --headline "Директор по маркетингу"
 *
 * Output (JSON):
 *   {
 *     "intent": "NOT_INTERESTED",
 *     "confidence": 0.95,
 *     "summary": "Lead politely declined",
 *     "urgency": "low",
 *     "suggested_response": "...",
 *     "action_required": false,
 *     "include_calendar": false
 *   }
 */

import * as https from "https";

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

export type ReplyIntent =
  | "INTERESTED"
  | "NOT_INTERESTED"
  | "QUESTION"
  | "SCHEDULING"
  | "CONFUSED"
  | "OUT_OF_OFFICE";

export type Urgency = "high" | "medium" | "low";

export interface ClassificationResult {
  intent: ReplyIntent;
  confidence: number;
  summary: string;
  urgency: Urgency;
  suggested_response: string;
  action_required: boolean;
  include_calendar: boolean;
  detected_language: "ru" | "en";
  processing_time_ms: number;
}

interface ProspectContext {
  firstName: string;
  headline?: string;
  company?: string;
}

// ---------------------------------------------------------------------------
// Config
// ---------------------------------------------------------------------------

const config = {
  apiKey: process.env.ANTHROPIC_API_KEY || "",
  model: process.env.CLAUDE_MODEL || "claude-haiku-4-5",
  senderName: process.env.SENDER_NAME || "the team",
  companyName: process.env.COMPANY_NAME || "our company",
  calendarLink: process.env.CALENDAR_LINK || "",
  valueProp:
    process.env.COMPANY_VALUE_PROP ||
    "We help B2B marketing teams turn scattered campaign data into clear ROI stories",
};

// ---------------------------------------------------------------------------
// Language Detection
// ---------------------------------------------------------------------------

function detectLanguageFromText(text: string): "ru" | "en" {
  const cyrillicCount = (text.match(/[а-яёА-ЯЁ]/g) || []).length;
  const totalLetters = (text.match(/[a-zA-Za-яёА-ЯЁ]/g) || []).length;
  return cyrillicCount > 0 && cyrillicCount / totalLetters > 0.3 ? "ru" : "en";
}

// ---------------------------------------------------------------------------
// Intent Classification via Claude
// ---------------------------------------------------------------------------

function buildClassifierPrompt(
  replyText: string,
  prospect: ProspectContext,
  language: "ru" | "en"
): { system: string; user: string } {
  const respLang = language === "ru" ? "Russian" : "English";
  const companyCtx = `Company: ${config.companyName}. Sender: ${config.senderName}. Value prop: ${config.valueProp}.`;
  const calendarNote = config.calendarLink
    ? `Calendar link for scheduling: ${config.calendarLink}`
    : "";

  const system = `You are a B2B sales assistant classifying LinkedIn messages.
${companyCtx}

Intent categories:
- INTERESTED: genuine interest in product/service/learning more
- SCHEDULING: wants to book a call, proposing times, "let's talk"
- QUESTION: asking a specific question about product, pricing, company, process
- NOT_INTERESTED: declining, "not relevant", "not needed", "no thanks"
- CONFUSED: message is unclear, needs clarification, non-sequitur
- OUT_OF_OFFICE: automated OOO, vacation responder

Suggested response language: ${respLang}
${calendarNote}

Output valid JSON only. No markdown. No code fences. No preamble.`;

  const user = `Classify this LinkedIn reply and output JSON:

Reply text: "${replyText}"

Sender: ${prospect.firstName}
Title: ${prospect.headline || "unknown"}
Company: ${prospect.company || "unknown"}

Required JSON schema:
{
  "intent": "INTERESTED|NOT_INTERESTED|QUESTION|SCHEDULING|CONFUSED|OUT_OF_OFFICE",
  "confidence": 0.0-1.0,
  "summary": "1 sentence in English describing what they said",
  "urgency": "high|medium|low",
  "suggested_response": "Draft reply in ${respLang}. Max 3 sentences. Warm, professional, natural. ${language === "ru" ? "Не используй формальное 'Вы' — используй 'ты' в профессиональном контексте только если это естественно. По умолчанию — 'Вы'." : ""}",
  "action_required": true/false,
  "include_calendar": true/false
}

Urgency rules:
- high: SCHEDULING + INTERESTED with budget/timeline mentions + "call today/this week"
- medium: INTERESTED without urgency, QUESTION
- low: CONFUSED, OUT_OF_OFFICE, NOT_INTERESTED`;

  return { system, user };
}

async function callClaude(
  system: string,
  userPrompt: string
): Promise<{ text: string; inputTokens: number; outputTokens: number }> {
  return new Promise((resolve, reject) => {
    if (!config.apiKey) {
      reject(new Error("ANTHROPIC_API_KEY not set"));
      return;
    }

    const body = JSON.stringify({
      model: config.model,
      max_tokens: 600,
      system,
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
            reject(
              new Error(`Anthropic API error: ${JSON.stringify(parsed.error)}`)
            );
            return;
          }
          resolve({
            text: parsed.content?.[0]?.text?.trim() || "",
            inputTokens: parsed.usage?.input_tokens || 0,
            outputTokens: parsed.usage?.output_tokens || 0,
          });
        } catch {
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
// Main Classifier Function
// ---------------------------------------------------------------------------

export async function classifyReply(
  replyText: string,
  prospect: ProspectContext
): Promise<ClassificationResult> {
  const startTime = Date.now();
  const language = detectLanguageFromText(replyText);
  const { system, user } = buildClassifierPrompt(replyText, prospect, language);

  const apiResult = await callClaude(system, user);

  // Strip markdown code fences if Claude adds them despite instructions
  const cleaned = apiResult.text
    .replace(/^```json\s*/i, "")
    .replace(/\s*```\s*$/, "")
    .trim();

  let parsed: Omit<ClassificationResult, "detected_language" | "processing_time_ms">;

  try {
    parsed = JSON.parse(cleaned);
  } catch {
    console.error("[CLASSIFY_REPLY] JSON parse failed:", apiResult.text);
    parsed = {
      intent: "CONFUSED",
      confidence: 0.5,
      summary: "Could not parse reply — manual review needed",
      urgency: "low",
      suggested_response: "",
      action_required: true,
      include_calendar: false,
    };
  }

  return {
    ...parsed,
    detected_language: language,
    processing_time_ms: Date.now() - startTime,
  };
}

// ---------------------------------------------------------------------------
// Batch Processor (for bulk classification)
// ---------------------------------------------------------------------------

export interface BatchItem {
  id: string;
  replyText: string;
  prospect: ProspectContext;
}

export async function classifyBatch(
  items: BatchItem[],
  delayMs = 500
): Promise<Array<{ id: string; result: ClassificationResult }>> {
  const results = [];
  for (const item of items) {
    const result = await classifyReply(item.replyText, item.prospect);
    results.push({ id: item.id, result });
    if (delayMs > 0 && items.indexOf(item) < items.length - 1) {
      await new Promise((resolve) => setTimeout(resolve, delayMs));
    }
  }
  return results;
}

// ---------------------------------------------------------------------------
// Telegram Alert Formatter
// ---------------------------------------------------------------------------

export function formatTelegramAlert(
  classification: ClassificationResult,
  prospect: ProspectContext & { linkedInUrl?: string; company?: string },
  replyText: string
): string {
  const intentEmoji: Record<ReplyIntent, string> = {
    INTERESTED: "🔥",
    SCHEDULING: "📅",
    QUESTION: "❓",
    NOT_INTERESTED: "❌",
    CONFUSED: "🤔",
    OUT_OF_OFFICE: "✈️",
  };

  const urgencyEmoji: Record<Urgency, string> = {
    high: "🚨",
    medium: "⚡",
    low: "💤",
  };

  const emoji = intentEmoji[classification.intent];
  const uEmoji = urgencyEmoji[classification.urgency];

  let message = `${emoji} *${classification.intent}* — ${uEmoji} ${classification.urgency.toUpperCase()}\n\n`;
  message += `*Prospect:* ${prospect.firstName} — ${prospect.headline || "Unknown role"}\n`;
  if (prospect.company) message += `*Company:* ${prospect.company}\n`;
  if (prospect.linkedInUrl)
    message += `*LinkedIn:* ${prospect.linkedInUrl}\n`;
  message += `\n`;
  message += `*Their message:*\n_${replyText}_\n\n`;
  message += `*AI Summary:* ${classification.summary}\n`;
  message += `*Confidence:* ${Math.round(classification.confidence * 100)}%\n\n`;

  if (classification.suggested_response) {
    message += `*Suggested reply:*\n${classification.suggested_response}\n\n`;
  }

  if (classification.include_calendar && config.calendarLink) {
    message += `*Book a meeting:* ${config.calendarLink}\n`;
  }

  return message;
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

  const reply = flags.reply;
  if (!reply) {
    console.error("Usage: ts-node classify-reply.ts --reply \"message text\" --firstName Name [--headline Title] [--company Company]");
    process.exit(1);
  }

  const prospect: ProspectContext = {
    firstName: flags.firstName || "Unknown",
    headline: flags.headline,
    company: flags.company,
  };

  console.error("[CLASSIFY_REPLY] Classifying reply...");
  const result = await classifyReply(reply, prospect);

  if (flags.format === "telegram") {
    console.log(formatTelegramAlert(result, prospect, reply));
  } else {
    console.log(JSON.stringify(result, null, 2));
  }
}

if (require.main === module) {
  runCLI().catch((err) => {
    console.error("Error:", err.message);
    process.exit(1);
  });
}
