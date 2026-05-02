import nodemailer from 'nodemailer';
import { Resend } from 'resend';
import { prisma, Market } from '@engine/db';
import { redisConnection } from '@engine/queue';

// ── DKIM Configuration ────────────────────────────────────────────────────────

function getDkimOptions(market: Market) {
  if (market === 'RU') {
    const pk = process.env.DKIM_PRIVATE_KEY_RU;
    return pk ? {
      domainName: process.env.DKIM_DOMAIN_RU ?? '',
      keySelector: process.env.DKIM_KEY_SELECTOR_RU ?? 'mail',
      privateKey: Buffer.from(pk, 'base64').toString('utf-8'),
    } : undefined;
  }
  const pk = process.env.DKIM_PRIVATE_KEY_GLOBAL;
  return pk ? {
    domainName: process.env.DKIM_DOMAIN_GLOBAL ?? '',
    keySelector: process.env.DKIM_KEY_SELECTOR_GLOBAL ?? 'mail',
    privateKey: Buffer.from(pk, 'base64').toString('utf-8'),
  } : undefined;
}

// ── Mailbox Pool ──────────────────────────────────────────────────────────────

interface MailboxConfig {
  user: string;
  pass: string;
  market: Market;
  host: string;
  port: number;
  secure: boolean;
}

function parseMailboxes(envVar: string, market: Market, host: string, port: number): MailboxConfig[] {
  const raw = process.env[envVar] ?? '';
  return raw.split(',').map((entry) => {
    const [user, pass] = entry.trim().split(':');
    return { user: user ?? '', pass: pass ?? '', market, host, port, secure: true };
  }).filter((m) => m.user && m.pass);
}

const RU_MAILBOXES = parseMailboxes(
  'YANDEX_MAILBOXES',
  'RU',
  process.env.YANDEX_SMTP_HOST ?? 'smtp.yandex.ru',
  parseInt(process.env.YANDEX_SMTP_PORT ?? '465', 10),
);

const GLOBAL_MAILBOXES = parseMailboxes(
  'GOOGLE_MAILBOXES',
  'GLOBAL',
  process.env.GOOGLE_SMTP_HOST ?? 'smtp.gmail.com',
  parseInt(process.env.GOOGLE_SMTP_PORT ?? '465', 10),
);

const MAX_PER_MAILBOX = parseInt(process.env.MAX_SENDS_PER_MAILBOX_PER_DAY ?? '30', 10);

// ── Daily counter in Redis ────────────────────────────────────────────────────

function todayKey(): string {
  return new Date().toISOString().slice(0, 10); // YYYY-MM-DD
}

async function getMailboxCount(mailbox: string): Promise<number> {
  const key = `mailbox:count:${mailbox}:${todayKey()}`;
  const val = await redisConnection.get(key);
  return parseInt(val ?? '0', 10);
}

async function incrementMailboxCount(mailbox: string): Promise<void> {
  const key = `mailbox:count:${mailbox}:${todayKey()}`;
  const pipeline = redisConnection.pipeline();
  pipeline.incr(key);
  pipeline.expireat(key, Math.floor(new Date().setHours(23, 59, 59, 999) / 1000));
  await pipeline.exec();
}

// ── Mailbox selector (round-robin with daily limit guard) ─────────────────────

async function selectMailbox(market: Market): Promise<MailboxConfig | null> {
  const pool = market === 'RU' ? RU_MAILBOXES : GLOBAL_MAILBOXES;

  for (const mailbox of pool) {
    const count = await getMailboxCount(mailbox.user);
    if (count < MAX_PER_MAILBOX) {
      return mailbox;
    }
  }

  return null; // All mailboxes at daily limit
}

// ── Nodemailer transporter factory ───────────────────────────────────────────

function createTransport(mailbox: MailboxConfig, dkim: ReturnType<typeof getDkimOptions>) {
  return nodemailer.createTransport({
    host: mailbox.host,
    port: mailbox.port,
    secure: mailbox.secure,
    auth: { user: mailbox.user, pass: mailbox.pass },
    dkim,
    pool: false,
    connectionTimeout: 30000,
    socketTimeout: 30000,
  });
}

// ── Bounce code analysis ──────────────────────────────────────────────────────

// Yandex uses non-standard codes — map them
const YANDEX_BOUNCE_MAP: Record<string, 'SOFT' | 'HARD'> = {
  '450': 'SOFT', '421': 'SOFT', '452': 'SOFT', // Temporary
  '550': 'HARD', '551': 'HARD', '552': 'HARD', // Permanent
  '553': 'HARD', '554': 'HARD', '521': 'HARD',
};

function classifyBounce(code: string): 'SOFT' | 'HARD' {
  const prefix = code.slice(0, 3);
  if (YANDEX_BOUNCE_MAP[prefix]) return YANDEX_BOUNCE_MAP[prefix];
  if (prefix.startsWith('4')) return 'SOFT';
  if (prefix.startsWith('5')) return 'HARD';
  return 'SOFT';
}

// ── Resend fallback ───────────────────────────────────────────────────────────

const resend = new Resend(process.env.RESEND_API_KEY);

async function sendViaResend(
  from: string,
  to: string,
  subject: string,
  body: string,
): Promise<{ messageId: string }> {
  const { data, error } = await resend.emails.send({
    from,
    to,
    subject,
    text: body,
  });

  if (error) throw new Error(`Resend error: ${error.message}`);
  return { messageId: data?.id ?? 'resend-unknown' };
}

// ── Main Send Function ────────────────────────────────────────────────────────

export interface SendResult {
  success: boolean;
  mailbox?: string;
  messageId?: string;
  error?: string;
  bounceType?: 'SOFT' | 'HARD';
}

export async function sendEmail(leadId: string, step: 1 | 2 | 3 | 4): Promise<SendResult> {
  const lead = await prisma.lead.findUniqueOrThrow({
    where: { id: leadId },
    select: {
      email: true,
      firstName: true,
      generatedEmails: true,
      market: true,
      status: true,
    },
  });

  const generatedEmails = lead.generatedEmails as Record<string, { subject: string; body: string }> | null;
  const stepKey = `step${step}`;
  const emailContent = generatedEmails?.[stepKey];

  if (!emailContent) {
    return { success: false, error: `No generated email for step ${step}` };
  }

  const mailbox = await selectMailbox(lead.market);
  if (!mailbox) {
    return { success: false, error: 'All mailboxes at daily limit — will retry tomorrow' };
  }

  const dkim = getDkimOptions(lead.market);

  try {
    const transport = createTransport(mailbox, dkim);
    const info = await transport.sendMail({
      from: `"Analytics Team" <${mailbox.user}>`,
      to: lead.email,
      subject: emailContent.subject,
      text: emailContent.body,
      headers: {
        'List-Unsubscribe': `<mailto:${mailbox.user}?subject=unsubscribe>`,
        'X-Campaign-Step': String(step),
      },
    });

    await incrementMailboxCount(mailbox.user);

    // Record send in DB
    const stepDelays: Record<number, number> = {
      1: parseInt(process.env.SEQUENCE_STEP_2_DELAY_DAYS ?? '3', 10),
      2: parseInt(process.env.SEQUENCE_STEP_3_DELAY_DAYS ?? '4', 10),
      3: parseInt(process.env.SEQUENCE_STEP_4_DELAY_DAYS ?? '7', 10),
      4: 0,
    };

    const nextDelay = stepDelays[step] ?? 0;
    const nextSendAt = nextDelay > 0
      ? new Date(Date.now() + nextDelay * 24 * 60 * 60 * 1000)
      : null;

    const nextStatus = step < 4 ? `SENT_${step}` : 'SENT_4';

    await prisma.$transaction([
      prisma.send.create({
        data: {
          leadId,
          step,
          mailbox: mailbox.user,
          subject: emailContent.subject,
          bodyHash: Buffer.from(emailContent.body).toString('base64').slice(0, 64),
          messageId: info.messageId,
          sentAt: new Date(),
        },
      }),
      prisma.lead.update({
        where: { id: leadId },
        data: {
          status: nextStatus as 'SENT_1' | 'SENT_2' | 'SENT_3' | 'SENT_4',
          stage: step,
          lastSentAt: new Date(),
          lastMailbox: mailbox.user,
          nextSendAt,
          contactedAt: step === 1 ? new Date() : undefined,
        },
      }),
      prisma.outreachEvent.create({
        data: {
          leadId,
          leadEmail: lead.email,
          market: lead.market,
          eventType: 'SENT',
          metadata: { step, mailbox: mailbox.user },
        },
      }),
    ]);

    return { success: true, mailbox: mailbox.user, messageId: info.messageId };
  } catch (err) {
    const errMsg = String(err);
    const codeMatch = errMsg.match(/\b([45]\d{2})\b/);
    const bounceCode = codeMatch?.[1];
    const bounceType = bounceCode ? classifyBounce(bounceCode) : undefined;

    if (bounceType === 'HARD') {
      // Hard bounce → suppress
      await prisma.$transaction([
        prisma.lead.update({
          where: { id: leadId },
          data: { status: 'BOUNCED' },
        }),
        prisma.suppressionList.upsert({
          where: { email: lead.email },
          create: {
            email: lead.email,
            reason: 'hard_bounce',
            leadId,
          },
          update: {},
        }),
      ]);
    }

    // Try Resend as fallback for soft failures
    if (!bounceType || bounceType === 'SOFT') {
      try {
        const { messageId } = await sendViaResend(
          `Analytics Team <${mailbox.user}>`,
          lead.email,
          emailContent.subject,
          emailContent.body,
        );
        return { success: true, mailbox: `resend:${mailbox.user}`, messageId };
      } catch (resendErr) {
        return { success: false, error: `Both SMTP and Resend failed: ${String(resendErr)}`, bounceType };
      }
    }

    return { success: false, error: errMsg, bounceType };
  }
}
