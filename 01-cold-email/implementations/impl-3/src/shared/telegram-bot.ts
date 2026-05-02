// ============================================================
// Telegram Bot — Alerts and Weekly Reports
// ============================================================

const TELEGRAM_API = "https://api.telegram.org/bot";

async function sendMessage(
  chatId: string,
  text: string,
  parseMode: "HTML" | "Markdown" = "HTML"
): Promise<void> {
  const token = process.env.TELEGRAM_BOT_TOKEN!;
  const url = `${TELEGRAM_API}${token}/sendMessage`;

  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      chat_id: chatId,
      text,
      parse_mode: parseMode,
    }),
  });

  if (!response.ok) {
    const body = await response.text();
    console.error(`[COLD_EMAIL_TELEGRAM] Failed to send message: ${body}`);
  }
}

export async function alertHotLead(lead: {
  first_name?: string;
  last_name?: string;
  email: string;
  company: string;
  position?: string;
  market: string;
  reply_text: string;
  intent: string;
  ai_summary?: string;
}): Promise<void> {
  const chatId = process.env.TELEGRAM_HOT_LEADS_CHAT_ID!;

  const marketEmoji = lead.market === "ru" ? "🇷🇺" : "🌐";
  const intentEmoji = lead.intent === "interested" ? "🔥" : lead.intent === "scheduling" ? "📅" : "❓";

  const text = `${intentEmoji} <b>HOT LEAD</b> ${marketEmoji}

<b>Name:</b> ${lead.first_name || ""} ${lead.last_name || ""}
<b>Email:</b> ${lead.email}
<b>Company:</b> ${lead.company}
<b>Role:</b> ${lead.position || "Unknown"}
<b>Intent:</b> ${lead.intent}
<b>Market:</b> ${lead.market.toUpperCase()}

<b>Reply:</b>
<i>${lead.reply_text.slice(0, 300)}${lead.reply_text.length > 300 ? "..." : ""}</i>

${lead.ai_summary ? `<b>AI Summary:</b> ${lead.ai_summary}` : ""}`;

  await sendMessage(chatId, text);
}

export async function alertOpsError(error: {
  context: string;
  message: string;
  details?: string;
}): Promise<void> {
  const chatId = process.env.TELEGRAM_OPS_CHAT_ID!;

  const text = `⚠️ <b>Pipeline Error</b>

<b>Context:</b> ${error.context}
<b>Error:</b> ${error.message}
${error.details ? `<b>Details:</b> <code>${error.details.slice(0, 500)}</code>` : ""}

<i>Time: ${new Date().toISOString()}</i>`;

  await sendMessage(chatId, text);
}

export async function sendWeeklyReport(
  reportText: string,
  stats: {
    ru: { sent: number; replied: number; reply_rate: number };
    global: { sent: number; replied: number; reply_rate: number };
  }
): Promise<void> {
  const chatId = process.env.TELEGRAM_OPS_CHAT_ID!;

  const header = `📊 <b>Weekly Outreach Report</b>
${new Date().toLocaleDateString("ru-RU")}

<b>🇷🇺 RU:</b> Sent: ${stats.ru.sent} | Replied: ${stats.ru.replied} | Rate: ${stats.ru.reply_rate.toFixed(1)}%
<b>🌐 Global:</b> Sent: ${stats.global.sent} | Replied: ${stats.global.replied} | Rate: ${stats.global.reply_rate.toFixed(1)}%

---

${reportText}`;

  await sendMessage(chatId, header.slice(0, 4096));
}

export async function alertBounceRate(
  market: string,
  bounceRate: number,
  threshold: number = 2.0
): Promise<void> {
  if (bounceRate < threshold) return;

  const chatId = process.env.TELEGRAM_OPS_CHAT_ID!;

  const text = `🚨 <b>HIGH BOUNCE RATE ALERT</b>

<b>Market:</b> ${market.toUpperCase()}
<b>Current Rate:</b> ${bounceRate.toFixed(2)}%
<b>Threshold:</b> ${threshold}%

<b>Action Required:</b> Pause sending and check deliverability.
Run: <code>./scripts/deliverability-test.sh</code>`;

  await sendMessage(chatId, text);
}
