// ============================================================
// Weekly Report Worker
// Generates and sends bilingual performance report every Friday
// ============================================================

import { generateWeeklyReport } from "../shared/anthropic-client.js";
import { sendWeeklyReport, alertOpsError, alertBounceRate } from "../shared/telegram-bot.js";

interface MarketStats {
  sent: number;
  opened: number;
  replied: number;
  bounced: number;
  reply_rate: number;
  bounce_rate: number;
}

async function fetchWeeklyStats(
  market: "ru" | "global"
): Promise<MarketStats> {
  const supabaseUrl = process.env.SUPABASE_URL!;
  const supabaseKey = process.env.SUPABASE_SERVICE_KEY!;

  const oneWeekAgo = new Date();
  oneWeekAgo.setDate(oneWeekAgo.getDate() - 7);

  const response = await fetch(
    `${supabaseUrl}/rest/v1/outreach_events?select=event_type,occurred_at&market=eq.${market}&occurred_at=gte.${oneWeekAgo.toISOString()}`,
    {
      headers: {
        apikey: supabaseKey,
        Authorization: `Bearer ${supabaseKey}`,
      },
    }
  );

  const events = await response.json() as Array<{ event_type: string }>;

  const counts = {
    sent: 0,
    opened: 0,
    replied: 0,
    bounced: 0,
  };

  for (const event of events) {
    if (event.event_type in counts) {
      counts[event.event_type as keyof typeof counts]++;
    }
  }

  const reply_rate =
    counts.sent > 0 ? (counts.replied / counts.sent) * 100 : 0;
  const bounce_rate =
    counts.sent > 0 ? (counts.bounced / counts.sent) * 100 : 0;

  return { ...counts, reply_rate, bounce_rate };
}

export async function runWeeklyReport(): Promise<void> {
  console.log("[REPORT_WORKER] Starting weekly report generation");

  try {
    const [ruStats, globalStats] = await Promise.all([
      fetchWeeklyStats("ru"),
      fetchWeeklyStats("global"),
    ]);

    // Check bounce rates and alert if too high
    await alertBounceRate("ru", ruStats.bounce_rate, 2.0);
    await alertBounceRate("global", globalStats.bounce_rate, 1.5);

    // Generate AI report
    const reportText = await generateWeeklyReport(
      {
        sent: ruStats.sent,
        opened: ruStats.opened,
        replied: ruStats.replied,
        bounced: ruStats.bounced,
        reply_rate: ruStats.reply_rate,
      },
      {
        sent: globalStats.sent,
        opened: globalStats.opened,
        replied: globalStats.replied,
        bounced: globalStats.bounced,
        reply_rate: globalStats.reply_rate,
      }
    );

    await sendWeeklyReport(reportText, {
      ru: {
        sent: ruStats.sent,
        replied: ruStats.replied,
        reply_rate: ruStats.reply_rate,
      },
      global: {
        sent: globalStats.sent,
        replied: globalStats.replied,
        reply_rate: globalStats.reply_rate,
      },
    });

    console.log("[REPORT_WORKER] Weekly report sent successfully");
  } catch (err) {
    const msg = err instanceof Error ? err.message : String(err);
    console.error(`[REPORT_WORKER] Error: ${msg}`);
    await alertOpsError({
      context: "Weekly Report Worker",
      message: msg,
    });
  }
}

// Run if called directly
if (import.meta.url === `file://${process.argv[1]}`) {
  runWeeklyReport().catch(console.error);
}
