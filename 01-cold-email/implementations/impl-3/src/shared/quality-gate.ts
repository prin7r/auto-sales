// ============================================================
// Email Quality Gate
// Validates Claude-generated emails before sending
// ============================================================

export interface QualityCheckResult {
  passed: boolean;
  errors: string[];
  warnings: string[];
  word_count: number;
}

// Russian spam words (Mail.ru / Yandex spam filters)
const RU_SPAM_WORDS = [
  "бесплатно",
  "акция",
  "скидка",
  "распродажа",
  "выиграйте",
  "победитель",
  "миллион",
  "заработок",
  "гарантировано",
  "срочно",
  "кредит",
  "займ",
];

// English spam words (Gmail / Outlook spam filters)
const EN_SPAM_WORDS = [
  "free",
  "guaranteed",
  "winner",
  "congratulations",
  "million dollars",
  "no obligation",
  "act now",
  "limited time",
  "click here",
  "unsubscribe here",
  "100% free",
  "make money fast",
];

// Banned generic phrases (quality signal)
const BANNED_GENERIC_PHRASES_EN = [
  "I hope this finds you well",
  "I wanted to reach out",
  "I am reaching out",
  "touch base",
  "synergy",
  "I would love to",
  "I am excited to",
  "perfect fit",
  "passionate about",
];

const BANNED_GENERIC_PHRASES_RU = [
  "надеюсь",
  "хочу предложить",
  "хочу рассказать",
  "мы лучшие",
  "уникальное предложение",
  "гарантированный результат",
];

export function runQualityGate(
  subject: string,
  body: string,
  market: "ru" | "global",
  requiresResearchFact: boolean = true
): QualityCheckResult {
  const errors: string[] = [];
  const warnings: string[] = [];

  const fullText = `${subject} ${body}`;
  const words = body.split(/\s+/).filter(Boolean);
  const wordCount = words.length;

  // --- Hard limits ---
  if (wordCount > 100) {
    errors.push(`Email body too long: ${wordCount} words (max 100)`);
  }
  if (wordCount < 30) {
    errors.push(`Email body too short: ${wordCount} words (min 30)`);
  }

  if (!subject || subject.length < 3) {
    errors.push("Missing or too short subject line");
  }
  if (subject && subject.split(/\s+/).length > 8) {
    warnings.push(`Subject line may be too long: "${subject}"`);
  }

  // --- Spam word checks ---
  const spamWords = market === "ru" ? RU_SPAM_WORDS : EN_SPAM_WORDS;
  const foundSpam = spamWords.filter((word) =>
    fullText.toLowerCase().includes(word.toLowerCase())
  );
  if (foundSpam.length > 0) {
    errors.push(`Spam words detected: ${foundSpam.join(", ")}`);
  }

  // --- Generic phrase checks ---
  const bannedPhrases =
    market === "ru" ? BANNED_GENERIC_PHRASES_RU : BANNED_GENERIC_PHRASES_EN;
  const foundBanned = bannedPhrases.filter((phrase) =>
    fullText.toLowerCase().includes(phrase.toLowerCase())
  );
  if (foundBanned.length > 0) {
    warnings.push(`Generic phrases detected: ${foundBanned.join(", ")}`);
  }

  // --- CTA check ---
  const ctaKeywords =
    market === "ru"
      ? ["звонок", "минут", "обсудим", "созвонимся", "встреч"]
      : ["call", "chat", "talk", "meet", "15 min", "calendar"];
  const hasCTA = ctaKeywords.some((kw) =>
    fullText.toLowerCase().includes(kw.toLowerCase())
  );
  if (!hasCTA) {
    warnings.push("No clear CTA detected in email");
  }

  // --- Multiple CTAs check ---
  const ctaMatches = ctaKeywords.filter((kw) =>
    fullText.toLowerCase().includes(kw.toLowerCase())
  );
  if (ctaMatches.length > 3) {
    warnings.push("Multiple CTAs detected — email should have single CTA");
  }

  // --- Research fact check (heuristic: presence of specific company/person mention) ---
  if (requiresResearchFact) {
    // Simple heuristic: must contain a number/stat or a specific company name reference
    const hasResearchFact =
      /\d+%|\$\d+|₽\d+|\d+x|\d+ (раз|times|clients|кли)/.test(body) ||
      body.includes("{{") === false; // no unfilled templates
    if (!hasResearchFact) {
      warnings.push(
        "No specific fact or statistic detected — email may lack personalization"
      );
    }
  }

  // --- Template variable check ---
  const unfilledVars = fullText.match(/\{[a-z_]+\}/gi);
  if (unfilledVars) {
    errors.push(`Unfilled template variables: ${unfilledVars.join(", ")}`);
  }

  // --- Subject question check ---
  if (subject && subject.includes("?")) {
    warnings.push("Subject line contains question mark — avoid per best practices");
  }

  return {
    passed: errors.length === 0,
    errors,
    warnings,
    word_count: wordCount,
  };
}
