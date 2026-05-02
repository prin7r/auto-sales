/**
 * Cold Email Pipeline — Reply Intent Classifier
 *
 * Classifies incoming replies using Claude Sonnet.
 * Called from n8n Workflow 3 (Reply Monitor) via HTTP Request node to Anthropic API.
 *
 * Also handles pre-classification heuristics (out-of-office, auto-reply detection)
 * to save API calls for obvious cases.
 */

export type ReplyIntent =
  | "interested"
  | "not_interested"
  | "question"
  | "wrong_person"
  | "unsubscribe"
  | "out_of_office"
  | "auto_reply";

export interface ClassificationResult {
  intent: ReplyIntent;
  confidence: number;
  reason: string;
  usedHeuristic: boolean;
}

// ─── Heuristic Pre-classifiers ────────────────────────────────────────────────
// Catch obvious cases without spending API tokens

const OOO_PATTERNS = [
  /out of office/i,
  /автоответ/i,
  /i am out/i,
  /я нахожусь в отпуске/i,
  /i will be back/i,
  /я вернусь/i,
  /на больничном/i,
  /в командировке/i,
  /automatic reply/i,
  /auto-reply/i,
  /vacation/i,
  /отсутствую/i,
];

const UNSUBSCRIBE_PATTERNS = [
  /unsubscribe/i,
  /отпишите/i,
  /remove me/i,
  /удалите меня/i,
  /stop emailing/i,
  /прекратите писать/i,
  /don.t contact/i,
  /не пишите/i,
  /do not contact/i,
  /больше не пишите/i,
  /take me off/i,
  /уберите меня/i,
];

const AUTO_REPLY_PATTERNS = [
  /ticket.*created/i,
  /your message.*received/i,
  /we.*received.*inquiry/i,
  /support ticket/i,
  /case number/i,
  /do not reply to this email/i,
  /this is an automated/i,
  /noreply/i,
  /no-reply/i,
  /calendly/i,
  /meeting.*confirmed/i,
  /your appointment/i,
];

// ─── Heuristic Classifier ─────────────────────────────────────────────────────

export function heuristicClassify(
  subject: string,
  body: string,
  fromAddress: string,
): ClassificationResult | null {
  const fullText = `${subject} ${body}`.toLowerCase();

  // Check for no-reply sender
  if (/no.?reply|noreply|donotreply/.test(fromAddress.toLowerCase())) {
    return {
      intent: "auto_reply",
      confidence: 0.95,
      reason: "Sent from no-reply address",
      usedHeuristic: true,
    };
  }

  // OOO detection
  if (OOO_PATTERNS.some((p) => p.test(fullText))) {
    return {
      intent: "out_of_office",
      confidence: 0.9,
      reason: "Out-of-office pattern detected",
      usedHeuristic: true,
    };
  }

  // Unsubscribe detection (highest priority — must catch all variants)
  if (UNSUBSCRIBE_PATTERNS.some((p) => p.test(fullText))) {
    return {
      intent: "unsubscribe",
      confidence: 0.95,
      reason: "Unsubscribe language detected",
      usedHeuristic: true,
    };
  }

  // Auto-reply detection
  if (AUTO_REPLY_PATTERNS.some((p) => p.test(fullText))) {
    return {
      intent: "auto_reply",
      confidence: 0.85,
      reason: "Automated reply pattern detected",
      usedHeuristic: true,
    };
  }

  return null; // No heuristic match — use Claude
}

// ─── Anthropic API Request Builder ───────────────────────────────────────────
// Returns the request body for POST https://api.anthropic.com/v1/messages

export function buildClassificationRequest(
  replyBody: string,
  originalSubject: string,
  apiKey: string,
): {
  url: string;
  headers: Record<string, string>;
  body: string;
} {
  const systemPrompt = `You classify cold email replies for a B2B marketing analytics company.

Classify the reply into EXACTLY ONE of these categories:
- interested: They want to talk, schedule a call, or asked a positive follow-up question showing intent
- not_interested: Clear rejection ("not interested", "not for us", "no budget", "we handle this internally")
- question: Substantive question about the service but no clear commitment yet
- wrong_person: They redirected to someone else or said they are not responsible
- unsubscribe: ANY form of "stop emailing me", "remove me", "unsubscribe" — check carefully
- out_of_office: Vacation auto-reply or absence notice
- auto_reply: CRM ack, ticket system, Calendly confirmation

IMPORTANT: If there is any unsubscribe language present, ALWAYS classify as "unsubscribe".
Output ONLY valid JSON: { "intent": "...", "confidence": 0.0-1.0, "reason": "one sentence" }`;

  const userMessage = `Original email subject: "${originalSubject}"

Reply to classify:
---
${replyBody.slice(0, 1500)}
---

Classify the intent. Output JSON only.`;

  return {
    url: "https://api.anthropic.com/v1/messages",
    headers: {
      "x-api-key": apiKey,
      "anthropic-version": "2023-06-01",
      "content-type": "application/json",
    },
    body: JSON.stringify({
      model: "claude-sonnet-4-6",
      max_tokens: 256,
      system: systemPrompt,
      messages: [{ role: "user", content: userMessage }],
    }),
  };
}

// ─── Response Parser ──────────────────────────────────────────────────────────

export function parseClassificationResponse(
  claudeResponse: string,
): ClassificationResult {
  const jsonMatch = claudeResponse.match(/```(?:json)?\s*([\s\S]*?)\s*```/) ??
    claudeResponse.match(/\{[\s\S]*\}/);
  const jsonStr = jsonMatch ? jsonMatch[0].replace(/```(?:json)?/g, "").replace(/```/g, "").trim() : claudeResponse.trim();

  try {
    const parsed = JSON.parse(jsonStr);
    return {
      intent: parsed.intent as ReplyIntent,
      confidence: Number(parsed.confidence) || 0.7,
      reason: parsed.reason ?? "Classified by Claude",
      usedHeuristic: false,
    };
  } catch {
    // Fallback: try to extract intent from raw text
    const intentMatch = claudeResponse.match(
      /\b(interested|not_interested|question|wrong_person|unsubscribe|out_of_office|auto_reply)\b/,
    );
    if (intentMatch) {
      return {
        intent: intentMatch[1] as ReplyIntent,
        confidence: 0.5,
        reason: "Extracted from unstructured response",
        usedHeuristic: false,
      };
    }
    throw new Error(`Cannot parse classification: ${claudeResponse.slice(0, 200)}`);
  }
}

// ─── Routing Logic ────────────────────────────────────────────────────────────
// Maps intent to downstream actions in n8n

export interface RoutingAction {
  sendTelegramAlert: boolean;
  alertPriority: "high" | "normal" | "none";
  stopSequence: boolean;
  createHubspotContact: boolean;
  delaySequenceDays: number; // 0 = no delay
  saveDraftReply: boolean;
  updateStatus: string;
  updateReplyIntent: string;
}

export function getRoutingAction(intent: ReplyIntent): RoutingAction {
  switch (intent) {
    case "interested":
      return {
        sendTelegramAlert: true,
        alertPriority: "high",
        stopSequence: true,
        createHubspotContact: true,
        delaySequenceDays: 0,
        saveDraftReply: false,
        updateStatus: "replied",
        updateReplyIntent: "interested",
      };

    case "question":
      return {
        sendTelegramAlert: true,
        alertPriority: "normal",
        stopSequence: true,
        createHubspotContact: false,
        delaySequenceDays: 0,
        saveDraftReply: true, // Generate draft reply via Claude
        updateStatus: "replied",
        updateReplyIntent: "question",
      };

    case "unsubscribe":
      return {
        sendTelegramAlert: false,
        alertPriority: "none",
        stopSequence: true,
        createHubspotContact: false,
        delaySequenceDays: 0,
        saveDraftReply: false,
        updateStatus: "unsubscribed",
        updateReplyIntent: "unsubscribe",
      };

    case "out_of_office":
      return {
        sendTelegramAlert: false,
        alertPriority: "none",
        stopSequence: false,
        createHubspotContact: false,
        delaySequenceDays: 7, // Delay next touch by 1 week
        saveDraftReply: false,
        updateStatus: "sending", // Keep in sequence, just delay
        updateReplyIntent: "out_of_office",
      };

    case "auto_reply":
      return {
        sendTelegramAlert: false,
        alertPriority: "none",
        stopSequence: false,
        createHubspotContact: false,
        delaySequenceDays: 0,
        saveDraftReply: false,
        updateStatus: "sending", // Ignore, continue sequence
        updateReplyIntent: "auto_reply",
      };

    case "not_interested":
      return {
        sendTelegramAlert: false,
        alertPriority: "none",
        stopSequence: true,
        createHubspotContact: false,
        delaySequenceDays: 0,
        saveDraftReply: false,
        updateStatus: "replied",
        updateReplyIntent: "not_interested",
      };

    case "wrong_person":
      return {
        sendTelegramAlert: true,
        alertPriority: "normal",
        stopSequence: true,
        createHubspotContact: false,
        delaySequenceDays: 0,
        saveDraftReply: false,
        updateStatus: "replied",
        updateReplyIntent: "wrong_person",
      };
  }
}
