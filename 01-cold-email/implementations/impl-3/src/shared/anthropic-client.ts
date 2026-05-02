import Anthropic from "@anthropic-ai/sdk";

const client = new Anthropic({
  apiKey: process.env.ANTHROPIC_API_KEY!,
});

export const MODELS = {
  SONNET: process.env.ANTHROPIC_MODEL || "claude-sonnet-4-6",
  HAIKU: process.env.ANTHROPIC_HAIKU_MODEL || "claude-haiku-4-5",
} as const;

export interface EmailGenerationResult {
  subject: string;
  body: string;
  word_count: number;
  market: "ru" | "global";
}

export interface LeadContext {
  first_name: string;
  last_name?: string;
  company: string;
  position: string;
  market: "ru" | "global";
  linkedin_data?: {
    headline?: string;
    recent_posts?: string[];
    skills?: string[];
  };
  company_research?: string;
  website_content?: string;
  icebreaker?: string;
  company_pain?: string;
  trigger_event?: string;
  // Russian-specific
  inn?: string;
  okved?: string;
  revenue_rub?: number;
}

export async function generateEmail(
  leadContext: LeadContext,
  stage: number,
  systemPrompt: string,
  userPromptTemplate: string
): Promise<EmailGenerationResult> {
  const userPrompt = interpolateTemplate(userPromptTemplate, {
    ...leadContext,
    stage: stage.toString(),
    today: new Date().toISOString().split("T")[0],
  });

  const response = await client.messages.create({
    model: MODELS.SONNET,
    messages: [
      {
        role: "user",
        content: userPrompt,
      },
    ],
    system: systemPrompt,
  });

  const text =
    response.content[0].type === "text" ? response.content[0].text : "";

  // Parse JSON response from Claude
  const jsonMatch = text.match(/\{[\s\S]*\}/);
  if (!jsonMatch) {
    throw new Error(`Claude did not return valid JSON: ${text.slice(0, 200)}`);
  }

  const parsed = JSON.parse(jsonMatch[0]);

  if (!parsed.subject || !parsed.body) {
    throw new Error(`Missing subject or body in response: ${text.slice(0, 200)}`);
  }

  const wordCount = parsed.body.split(/\s+/).filter(Boolean).length;

  return {
    subject: parsed.subject,
    body: parsed.body,
    word_count: wordCount,
    market: leadContext.market,
  };
}

export async function classifyReplyIntent(
  replyText: string,
  prospectContext: string
): Promise<{
  intent: "interested" | "not_interested" | "question" | "unsubscribe" | "out_of_office" | "auto_reply" | "scheduling";
  confidence: number;
  summary: string;
  suggested_response?: string;
}> {
  const response = await client.messages.create({
    model: MODELS.HAIKU,
    messages: [
      {
        role: "user",
        content: `Classify this email reply into exactly one intent category.

Prospect context: ${prospectContext}

Reply text:
"""
${replyText}
"""

Output valid JSON only:
{
  "intent": "interested|not_interested|question|unsubscribe|out_of_office|auto_reply|scheduling",
  "confidence": 0.0-1.0,
  "summary": "One sentence summary of the reply",
  "suggested_response": "Draft response if applicable, null otherwise"
}`,
      },
    ],
  });

  const text =
    response.content[0].type === "text" ? response.content[0].text : "{}";
  const jsonMatch = text.match(/\{[\s\S]*\}/);
  if (!jsonMatch) {
    return {
      intent: "not_interested",
      confidence: 0.5,
      summary: "Could not parse reply",
    };
  }

  return JSON.parse(jsonMatch[0]);
}

export async function generateWeeklyReport(
  ruStats: Record<string, number>,
  globalStats: Record<string, number>
): Promise<string> {
  const response = await client.messages.create({
    model: MODELS.SONNET,
    messages: [
      {
        role: "user",
        content: `Generate a weekly outreach performance report in both Russian and English.

RU Pipeline (Coldy.ai → Yandex/Mail.ru):
- Sent: ${ruStats.sent}
- Opened: ${ruStats.opened}
- Replied: ${ruStats.replied}
- Bounced: ${ruStats.bounced}
- Reply rate: ${ruStats.reply_rate?.toFixed(1)}%

Global Pipeline (Instantly.ai → Gmail/Outlook):
- Sent: ${globalStats.sent}
- Opened: ${globalStats.opened}
- Replied: ${globalStats.replied}
- Bounced: ${globalStats.bounced}
- Reply rate: ${globalStats.reply_rate?.toFixed(1)}%

Write a 200-word bilingual executive summary:
1. Compare performance between markets
2. Highlight best-performing segment
3. Highlight worst-performing segment
4. Give one actionable recommendation

Format: Russian section first, then English section. Keep it factual and concise.`,
      },
    ],
  });

  return response.content[0].type === "text" ? response.content[0].text : "";
}

function interpolateTemplate(
  template: string,
  vars: Record<string, string | number | undefined>
): string {
  return template.replace(/\{(\w+)\}/g, (match, key) => {
    const val = vars[key];
    return val !== undefined ? String(val) : match;
  });
}

export { client as anthropic };
