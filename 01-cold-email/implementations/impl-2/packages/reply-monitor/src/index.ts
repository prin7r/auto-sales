import Imap from 'imap';
import { simpleParser } from 'mailparser';
import { prisma } from '@engine/db';
import { classifyReply } from '@engine/ai-writer';

// ── Telegram notification ─────────────────────────────────────────────────────

async function sendTelegram(message: string, chatId?: string): Promise<void> {
  const token = process.env.TELEGRAM_BOT_TOKEN;
  const id = chatId ?? process.env.TELEGRAM_CHAT_ID;
  if (!token || !id) return;

  await fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      chat_id: id,
      text: message,
      parse_mode: 'HTML',
    }),
  });
}

// ── HubSpot contact creation ──────────────────────────────────────────────────

async function createHubSpotContact(lead: {
  email: string;
  firstName: string | null;
  lastName: string | null;
  company: string;
}): Promise<void> {
  const token = process.env.HUBSPOT_ACCESS_TOKEN;
  if (!token) return;

  try {
    await fetch('https://api.hubapi.com/crm/v3/objects/contacts', {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${token}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        properties: {
          email: lead.email,
          firstname: lead.firstName ?? '',
          lastname: lead.lastName ?? '',
          company: lead.company,
          lifecyclestage: 'lead',
          hs_lead_status: 'NEW',
          lead_source: 'Cold Email Outreach',
        },
      }),
    });
  } catch {
    // Non-fatal — log only
    console.error('[REPLY_MONITOR] HubSpot contact creation failed for', lead.email);
  }
}

// ── IMAP monitor (Yandex 360) ─────────────────────────────────────────────────

function parseYandexMailboxes(): Array<{ user: string; pass: string }> {
  const raw = process.env.YANDEX_MAILBOXES ?? '';
  return raw.split(',').map((entry) => {
    const [user, pass] = entry.trim().split(':');
    return { user: user ?? '', pass: pass ?? '' };
  }).filter((m) => m.user && m.pass);
}

async function checkImapMailbox(mailboxConfig: { user: string; pass: string }): Promise<void> {
  return new Promise((resolve, reject) => {
    const imap = new Imap({
      user: mailboxConfig.user,
      password: mailboxConfig.pass,
      host: 'imap.yandex.ru',
      port: 993,
      tls: true,
      authTimeout: 10000,
    });

    imap.once('ready', () => {
      imap.openBox('INBOX', false, (err, box) => {
        if (err) { imap.end(); reject(err); return; }

        // Search for unseen messages in last 24h
        const since = new Date();
        since.setDate(since.getDate() - 1);

        imap.search(['UNSEEN', ['SINCE', since]], (searchErr, results) => {
          if (searchErr || !results?.length) {
            imap.end();
            resolve();
            return;
          }

          const fetch = imap.fetch(results, { bodies: '', markSeen: true });

          fetch.on('message', (msg) => {
            const chunks: Buffer[] = [];
            msg.on('body', (stream) => {
              stream.on('data', (chunk: Buffer) => chunks.push(chunk));
            });
            msg.once('end', () => {
              const buffer = Buffer.concat(chunks);
              simpleParser(buffer).then(async (parsed) => {
                const fromAddress = parsed.from?.value[0]?.address;
                if (!fromAddress) return;

                await processReply(fromAddress, parsed.text ?? parsed.html?.toString() ?? '');
              }).catch(console.error);
            });
          });

          fetch.once('end', () => { imap.end(); resolve(); });
          fetch.once('error', (fetchErr: Error) => { imap.end(); reject(fetchErr); });
        });
      });
    });

    imap.once('error', reject);
    imap.connect();
  });
}

// ── Reply processor ───────────────────────────────────────────────────────────

async function processReply(fromEmail: string, replyText: string): Promise<void> {
  // Find the lead by email
  const lead = await prisma.lead.findUnique({
    where: { email: fromEmail.toLowerCase() },
  });

  if (!lead) return; // Not in our outreach pipeline

  // Already processed this reply
  if (lead.status === 'REPLIED') return;

  const intent = await classifyReply(replyText);

  await prisma.lead.update({
    where: { id: lead.id },
    data: {
      status: 'REPLIED',
      repliedAt: new Date(),
      replyIntent: intent,
      replyText: replyText.slice(0, 1000),
    },
  });

  await prisma.outreachEvent.create({
    data: {
      leadId: lead.id,
      leadEmail: lead.email,
      market: lead.market,
      eventType: 'REPLIED',
      metadata: { intent, replyExcerpt: replyText.slice(0, 200) },
    },
  });

  // Route by intent
  switch (intent) {
    case 'INTERESTED': {
      await sendTelegram(
        `<b>HOT LEAD!</b> ${lead.firstName ?? ''} ${lead.lastName ?? ''} at <b>${lead.company}</b> replied!\n\n` +
        `Intent: <code>INTERESTED</code>\n` +
        `Reply: "${replyText.slice(0, 300)}"\n\n` +
        `Email: ${lead.email}\n` +
        `Market: ${lead.market}`,
      );
      await createHubSpotContact(lead);
      break;
    }

    case 'QUESTION': {
      await sendTelegram(
        `<b>Question from lead</b>: ${lead.firstName ?? ''} at <b>${lead.company}</b>\n\n` +
        `"${replyText.slice(0, 300)}"\n\n` +
        `Reply manually to: ${lead.email}`,
      );
      break;
    }

    case 'UNSUBSCRIBE': {
      await prisma.suppressionList.upsert({
        where: { email: lead.email },
        create: { email: lead.email, reason: 'unsubscribe', leadId: lead.id },
        update: {},
      });
      await prisma.lead.update({
        where: { id: lead.id },
        data: { status: 'UNSUBSCRIBED', unsubscribedAt: new Date() },
      });
      await prisma.auditLog.create({
        data: {
          actor: 'system',
          action: 'UNSUBSCRIBE',
          targetEmail: lead.email,
          targetInn: lead.inn ?? null,
          details: { source: 'reply_monitor', replyExcerpt: replyText.slice(0, 200) },
        },
      });
      break;
    }

    case 'OUT_OF_OFFICE': {
      // Delay sequence by 7 days
      const newNextSend = new Date();
      newNextSend.setDate(newNextSend.getDate() + 7);
      await prisma.lead.update({
        where: { id: lead.id },
        data: { nextSendAt: newNextSend, status: `SENT_${lead.stage}` as 'SENT_1' | 'SENT_2' | 'SENT_3' },
      });
      break;
    }

    case 'NOT_INTERESTED': {
      await prisma.lead.update({
        where: { id: lead.id },
        data: { status: 'FINISHED' },
      });
      break;
    }

    default:
      // NO_REPLY, WRONG_PERSON, AUTO_REPLY — no action needed
      break;
  }
}

// ── Main Monitor ──────────────────────────────────────────────────────────────

export async function runReplyMonitor(): Promise<void> {
  const yandexMailboxes = parseYandexMailboxes();

  console.log(`[REPLY_MONITOR] Checking ${yandexMailboxes.length} IMAP mailboxes`);

  await Promise.allSettled(
    yandexMailboxes.map((mb) => checkImapMailbox(mb)),
  );

  console.log('[REPLY_MONITOR] Done');
}
