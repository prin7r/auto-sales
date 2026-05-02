/**
 * Cold Email Pipeline — Email Quality Gate
 *
 * Validates AI-generated emails before they go into the sending queue.
 * Used in n8n Workflow 1 (Research Pipeline) as a Code node.
 *
 * Rules:
 *   1. Word count within limits
 *   2. Subject line within 7 words
 *   3. No spam trigger words
 *   4. Contains at least one research-derived fact reference
 *   5. Has a clear CTA
 */

export interface EmailContent {
  subject: string;
  body: string;
}

export interface QualityResult {
  passed: boolean;
  issues: string[];
  wordCount: number;
  subjectWordCount: number;
}

// ─── Spam Words (common triggers for Gmail, Yandex, Mail.ru) ─────────────────

const SPAM_WORDS_EN = [
  // Financial spam triggers
  "free money", "make money fast", "earn extra cash", "extra income",
  "financial freedom", "work from home", "no experience required",
  // Aggressive sales
  "act now", "limited time offer", "don't miss out", "once in a lifetime",
  "guaranteed", "100% free", "no risk", "risk free",
  // Superlatives that trigger filters
  "best price", "lowest price", "amazing offer", "incredible offer",
  // Phishing patterns
  "click here", "verify your account", "confirm your email",
  // Overpromise
  "double your", "triple your", "increase sales by",
];

const SPAM_WORDS_RU = [
  "бесплатно", "акция", "скидка 100%", "только сегодня",
  "срочно", "немедленно", "гарантированный доход",
  "ваш выигрыш", "вы выиграли", "подтвердите",
  "нажмите здесь", "перейдите по ссылке",
  "уникальное предложение", "лучшая цена",
];

// ─── CTA Indicators ───────────────────────────────────────────────────────────

const CTA_INDICATORS_EN = [
  "15-minute", "15 minute", "15-min", "quick call", "brief call",
  "would you be open", "happy to", "let me know", "worth a conversation",
  "case study", "share more", "thoughts?", "make sense?",
];

const CTA_INDICATORS_RU = [
  "15-минутный", "15 минут", "звонок", "удобно ли", "было бы интересно",
  "готов поделиться", "дайте знать", "имеет смысл", "кейс", "расскажу",
];

// ─── Research Fact Indicators ─────────────────────────────────────────────────
// These indicate the email references specific research (not generic)

const RESEARCH_INDICATORS_EN = [
  // Time-specific references
  /\b(recently|last week|last month|this year|2025|2026|Q[1-4])\b/i,
  // Company-specific language
  /\b(your team|your company|your recent|your growth|your campaign|you launched|you raised|you expanded)\b/i,
  // Metric references
  /\b(\d+%|\$\d+|\d+ million|\d+x|[0-9]+ customers)\b/i,
  // Action references
  /\b(noticed|saw|read|came across|spotted)\b/i,
];

const RESEARCH_INDICATORS_RU = [
  /\b(недавно|в этом году|2025|2026|Q[1-4]|на прошлой неделе)\b/i,
  /\b(ваша команда|ваша компания|вы запустили|вы привлекли|ваш рост)\b/i,
  /\b(\d+%|\d+ млн|\d+ тыс)\b/i,
  /\b(заметил|увидел|прочитал|обратил внимание)\b/i,
];

// ─── Main Validator ───────────────────────────────────────────────────────────

export function validateEmail(email: EmailContent, market: "ru" | "global"): QualityResult {
  const issues: string[] = [];
  const isRussian = market === "ru";

  const bodyWords = email.body.trim().split(/\s+/).filter((w) => w.length > 0);
  const subjectWords = email.subject.trim().split(/\s+/).filter((w) => w.length > 0);
  const wordCount = bodyWords.length;
  const subjectWordCount = subjectWords.length;

  // Rule 1: Word count
  const maxBodyWords = isRussian ? 90 : 80;
  if (wordCount > maxBodyWords) {
    issues.push(`Body too long: ${wordCount} words (max ${maxBodyWords})`);
  }
  if (wordCount < 20) {
    issues.push(`Body too short: ${wordCount} words (min 20)`);
  }

  // Rule 2: Subject length
  if (subjectWordCount > 7) {
    issues.push(`Subject too long: ${subjectWordCount} words (max 7)`);
  }
  if (subjectWordCount === 0) {
    issues.push("Subject line is empty");
  }

  // Rule 3: Spam words
  const bodyLower = email.body.toLowerCase();
  const subjectLower = email.subject.toLowerCase();
  const spamWords = isRussian ? SPAM_WORDS_RU : SPAM_WORDS_EN;

  for (const spamWord of spamWords) {
    if (bodyLower.includes(spamWord) || subjectLower.includes(spamWord)) {
      issues.push(`Spam trigger word detected: "${spamWord}"`);
      break; // Report first one, don't spam the issues list
    }
  }

  // Rule 4: Research fact present
  const researchIndicators = isRussian ? RESEARCH_INDICATORS_RU : RESEARCH_INDICATORS_EN;
  const hasResearchFact = researchIndicators.some((pattern) =>
    pattern.test(email.body) || pattern.test(email.subject)
  );
  if (!hasResearchFact) {
    issues.push("No research-derived fact detected — email may be too generic");
  }

  // Rule 5: CTA present
  const ctaIndicators = isRussian ? CTA_INDICATORS_RU : CTA_INDICATORS_EN;
  const hasCta = ctaIndicators.some((indicator) => bodyLower.includes(indicator.toLowerCase()));
  if (!hasCta) {
    issues.push("No clear CTA detected in email body");
  }

  // Rule 6: No HTML
  if (/<[a-z][\s\S]*>/i.test(email.body)) {
    issues.push("HTML tags detected in email body — must be plain text");
  }

  // Rule 7: No question mark in subject (spam signal)
  if (email.subject.includes("?")) {
    issues.push("Question mark in subject line — high spam risk");
  }

  return {
    passed: issues.length === 0,
    issues,
    wordCount,
    subjectWordCount,
  };
}

// ─── Prompt Stripper ──────────────────────────────────────────────────────────
// Sometimes Claude wraps JSON in markdown code fences — strip those

export function extractJsonFromResponse(response: string): EmailContent {
  // Try to find JSON block
  const jsonMatch = response.match(/```(?:json)?\s*([\s\S]*?)\s*```/);
  const jsonString = jsonMatch ? jsonMatch[1] : response.trim();

  try {
    const parsed = JSON.parse(jsonString);
    if (typeof parsed.subject !== "string" || typeof parsed.body !== "string") {
      throw new Error("Missing subject or body field");
    }
    return {
      subject: parsed.subject.trim(),
      body: parsed.body.trim(),
    };
  } catch (e) {
    throw new Error(`Failed to parse Claude response as JSON: ${(e as Error).message}\nRaw: ${response.slice(0, 200)}`);
  }
}

// ─── n8n Code Node Export ────────────────────────────────────────────────────
// When used directly in n8n Code node, paste everything above + this block:

/*
// n8n Code node usage:
const emailJson = $json.claude_response;
const market = $json.market;

const email = extractJsonFromResponse(emailJson);
const result = validateEmail(email, market);

if (result.passed) {
  return [{ json: { ...email, quality_check: result, status: 'passed' } }];
} else {
  return [{ json: { quality_check: result, status: 'failed', raw_response: emailJson } }];
}
*/
