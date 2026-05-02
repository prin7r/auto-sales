#!/usr/bin/env ts-node
/**
 * Expandi Stats Monitor
 *
 * Fetches campaign statistics from Expandi API and sends a weekly digest
 * to Telegram. Run via cron or manually.
 *
 * Usage:
 *   ts-node scripts/expandi-stats.ts            # Print stats to console
 *   ts-node scripts/expandi-stats.ts --telegram  # Send to Telegram
 *   ts-node scripts/expandi-stats.ts --weekly    # Weekly report (Sunday 8PM)
 */

interface CampaignStats {
  id: string;
  name: string;
  total_prospects: number;
  invites_sent: number;
  connections: number;
  messages_sent: number;
  replies: number;
  connection_rate: number; // connections / invites_sent
  reply_rate: number;      // replies / messages_sent
}

interface ExpandiCampaign {
  id: string;
  name: string;
  stats: {
    total: number;
    sent: number;
    accepted: number;
    messaged: number;
    replied: number;
  };
}

// ── Expandi API client ────────────────────────────────────────────────────────

async function fetchCampaignStats(): Promise<CampaignStats[]> {
  const apiKey = process.env.EXPANDI_API_KEY;
  if (!apiKey) throw new Error('EXPANDI_API_KEY not set');

  const res = await fetch('https://api.expandi.io/api/v1/campaigns', {
    headers: { Authorization: `Bearer ${apiKey}` },
  });

  if (!res.ok) {
    throw new Error(`Expandi API error: ${res.status} ${await res.text()}`);
  }

  const campaigns = (await res.json()) as { data: ExpandiCampaign[] };

  return campaigns.data.map((c) => ({
    id: c.id,
    name: c.name,
    total_prospects: c.stats.total,
    invites_sent: c.stats.sent,
    connections: c.stats.accepted,
    messages_sent: c.stats.messaged,
    replies: c.stats.replied,
    connection_rate: c.stats.sent > 0
      ? Math.round((c.stats.accepted / c.stats.sent) * 1000) / 10
      : 0,
    reply_rate: c.stats.messaged > 0
      ? Math.round((c.stats.replied / c.stats.messaged) * 1000) / 10
      : 0,
  }));
}

// ── Safety check ──────────────────────────────────────────────────────────────

async function checkSafetyMetrics(stats: CampaignStats[]): Promise<string[]> {
  const warnings: string[] = [];

  for (const campaign of stats) {
    // Low acceptance rate warning (should be >25%)
    if (campaign.invites_sent > 20 && campaign.connection_rate < 25) {
      warnings.push(
        `LOW ACCEPTANCE: "${campaign.name}" at ${campaign.connection_rate}% (target: >25%). ` +
        'Pause and revise connection note.',
      );
    }

    // Very low reply rate warning (should be >3%)
    if (campaign.messages_sent > 20 && campaign.reply_rate < 3) {
      warnings.push(
        `LOW REPLY RATE: "${campaign.name}" at ${campaign.reply_rate}% (target: >3%). ` +
        'Review message copy.',
      );
    }
  }

  return warnings;
}

// ── Report formatter ──────────────────────────────────────────────────────────

function formatReport(stats: CampaignStats[], warnings: string[]): string {
  const date = new Date().toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' });

  const totals = stats.reduce(
    (acc, c) => ({
      invites: acc.invites + c.invites_sent,
      connections: acc.connections + c.connections,
      messages: acc.messages + c.messages_sent,
      replies: acc.replies + c.replies,
    }),
    { invites: 0, connections: 0, messages: 0, replies: 0 },
  );

  const overallConnectionRate = totals.invites > 0
    ? Math.round((totals.connections / totals.invites) * 1000) / 10
    : 0;
  const overallReplyRate = totals.messages > 0
    ? Math.round((totals.replies / totals.messages) * 1000) / 10
    : 0;

  let report = `LinkedIn Outreach Report — ${date}\n\n`;
  report += `OVERALL\n`;
  report += `Invites Sent: ${totals.invites} | Connected: ${totals.connections} (${overallConnectionRate}%)\n`;
  report += `Messaged: ${totals.messages} | Replied: ${totals.replies} (${overallReplyRate}%)\n\n`;

  report += `BY CAMPAIGN\n`;
  for (const c of stats) {
    report += `• ${c.name}\n`;
    report += `  ${c.invites_sent} invites → ${c.connections} connections (${c.connection_rate}%)\n`;
    report += `  ${c.messages_sent} messages → ${c.replies} replies (${c.reply_rate}%)\n`;
  }

  if (warnings.length > 0) {
    report += `\nWARNINGS\n`;
    for (const w of warnings) {
      report += `• ${w}\n`;
    }
  }

  return report;
}

// ── Telegram sender ───────────────────────────────────────────────────────────

async function sendToTelegram(message: string): Promise<void> {
  const token = process.env.TELEGRAM_BOT_TOKEN;
  const chatId = process.env.TELEGRAM_CHAT_ID;
  if (!token || !chatId) {
    console.error('TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID not set');
    return;
  }

  await fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      chat_id: chatId,
      text: `<pre>${message}</pre>`,
      parse_mode: 'HTML',
    }),
  });
}

// ── Main ──────────────────────────────────────────────────────────────────────

async function main() {
  const args = process.argv.slice(2);
  const sendTelegram = args.includes('--telegram') || args.includes('--weekly');

  try {
    const stats = await fetchCampaignStats();
    const warnings = await checkSafetyMetrics(stats);
    const report = formatReport(stats, warnings);

    console.log(report);

    if (sendTelegram) {
      await sendToTelegram(report);
      console.log('Report sent to Telegram');
    }
  } catch (err) {
    console.error('Failed to fetch stats:', err);
    process.exit(1);
  }
}

main();
