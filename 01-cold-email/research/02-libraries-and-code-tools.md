# Cold Email Automation: Libraries, SDKs & Code-Level Tools

**Research date:** April 2026  
**Scope:** B2B marketing analytics company — programmatic/code-level tooling (TypeScript & Python preferred), not SaaS platforms  
**Ranking criteria:** maintenance activity, community size, ease of integration

---

## Table of Contents

1. [Email Sending Libraries & SDKs](#1-email-sending-libraries--sdks)
2. [SMTP Libraries & Transports](#2-smtp-libraries--transports)
3. [Email Template Rendering](#3-email-template-rendering)
4. [Email Verification / Validation APIs](#4-email-verification--validation-apis)
5. [Email Finding / Prospecting APIs](#5-email-finding--prospecting-apis)
6. [Email Warmup APIs](#6-email-warmup-apis)
7. [Email Tracking (Open / Click)](#7-email-tracking-open--click)
8. [DNS / SPF / DKIM / DMARC Tools](#8-dns--spf--dkim--dmarc-tools)
9. [Bounce Handling & Parsing](#9-bounce-handling--parsing)
10. [Queue & Rate-Limiting Infrastructure](#10-queue--rate-limiting-infrastructure)
11. [Cold Email Sequence Engines (Open Source)](#11-cold-email-sequence-engines-open-source)
12. [Cold Email SaaS Platforms with Programmable APIs](#12-cold-email-saas-platforms-with-programmable-apis)
13. [Self-Hosted Email Infrastructure](#13-self-hosted-email-infrastructure)
14. [Ranking Summary](#14-ranking-summary)

---

## 1. Email Sending Libraries & SDKs

### 1.1 Nodemailer
- **URL:** https://github.com/nodemailer/nodemailer
- **Language:** TypeScript / Node.js
- **Stars:** ~17 000+
- **License:** MIT
- **Last update:** Actively maintained (weekly releases)
- **Key features:**
  - Supports SMTP, SES, Sendmail, and any custom transport
  - OAuth2 authentication, DKIM signing, connection pooling
  - Attachments, embedded images, HTML/plain-text
  - First-class TypeScript types included
- **Code example:**
```typescript
import nodemailer from 'nodemailer';

const transporter = nodemailer.createTransport({
  host: 'smtp.example.com',
  port: 587,
  auth: { user: 'user@example.com', pass: process.env.SMTP_PASS },
});

await transporter.sendMail({
  from: '"Acme Sales" <sales@acme.io>',
  to: 'prospect@company.com',
  subject: 'Quick question about Q2 pipeline',
  text: 'Hi Jane, ...',
  html: '<p>Hi Jane, ...</p>',
});
```
- **Notes:** The de-facto standard for SMTP in Node.js. Pairs with BullMQ for rate-limited bulk sends.

---

### 1.2 Resend SDK (Node.js)
- **URL:** https://github.com/resend/resend-node
- **Docs:** https://resend.com/docs/send-with-nodejs
- **Language:** TypeScript / Node.js (also Python, Go, Ruby)
- **Stars:** ~2 000+
- **npm:** `resend` — latest v6.11.0
- **License:** MIT
- **Last update:** 2025-2026 (actively maintained by Resend team)
- **Key features:**
  - First-class TypeScript, clean API surface
  - Multi-region sending, built-in DKIM/SPF reputation
  - Native react-email integration
  - Scheduling, contacts/audience management, inbound email
  - Detailed analytics
- **Code example:**
```typescript
import { Resend } from 'resend';

const resend = new Resend(process.env.RESEND_API_KEY);

await resend.emails.send({
  from: 'Acme <noreply@acme.io>',
  to: ['prospect@company.com'],
  subject: 'Quick question',
  html: '<p>Hi there...</p>',
});
```
- **Notes:** Best modern developer-experience email API. Free tier includes full API access.

---

### 1.3 @sendgrid/mail (Twilio SendGrid)
- **URL:** https://github.com/sendgrid/sendgrid-nodejs
- **Language:** TypeScript / Node.js + Python (`sendgrid` on PyPI)
- **Stars:** ~4 500+
- **npm:** `@sendgrid/mail`
- **License:** MIT
- **Last update:** Actively maintained by Twilio
- **Key features:**
  - Web API v3, bulk email, templates, marketing campaigns
  - 1.65M+ weekly npm downloads
  - Dynamic transactional templates, suppression management
  - Unsubscribe groups, click/open tracking built-in
- **Code example (TypeScript):**
```typescript
import sgMail from '@sendgrid/mail';

sgMail.setApiKey(process.env.SENDGRID_API_KEY!);

await sgMail.sendMultiple({
  to: ['a@co.com', 'b@co.com'],
  from: 'sales@acme.io',
  subject: 'Partnership opportunity',
  templateId: 'd-xxxxxx',
  dynamicTemplateData: { firstName: 'Jane', company: 'Acme' },
});
```

---

### 1.4 mailgun.js (Mailgun)
- **URL:** https://github.com/mailgun/mailgun-js
- **Docs:** https://documentation.mailgun.com/docs/mailgun/sdk/nodejs_sdk
- **Language:** TypeScript / Node.js
- **Stars:** ~1 200+
- **npm:** `mailgun.js`
- **License:** MIT
- **Last update:** Actively maintained
- **Key features:**
  - Full Mailgun API v3 coverage
  - 360K+ weekly npm downloads
  - Domain management, email validation, mailing lists
  - Webhooks for bounces, complaints, clicks, opens
- **Code example:**
```typescript
import Mailgun from 'mailgun.js';
import formData from 'form-data';

const mailgun = new Mailgun(formData);
const mg = mailgun.client({ username: 'api', key: process.env.MAILGUN_API_KEY! });

await mg.messages.create('mg.acme.io', {
  from: 'Acme <sales@mg.acme.io>',
  to: ['prospect@company.com'],
  subject: 'Cold outreach',
  text: 'Hi, ...',
});
```

---

### 1.5 mailgun-python (Mailgun)
- **URL:** https://github.com/mailgun/mailgun-python
- **Language:** Python 3.6+
- **PyPI:** `mailgun`
- **License:** Apache 2.0
- **Last update:** 2024-2025
- **Key features:** Official Python SDK, mirrors Node.js feature set

---

### 1.6 @aws-sdk/client-ses (Amazon SES)
- **URL:** https://docs.aws.amazon.com/AWSJavaScriptSDK/v3/latest/client/ses/
- **npm:** `@aws-sdk/client-ses` — latest v3.1029.0
- **Language:** TypeScript / Node.js (boto3 for Python)
- **License:** Apache 2.0
- **Last update:** Weekly AWS SDK releases
- **Key features:**
  - Lowest cost: $0.10 per 1 000 emails
  - Bulk templated email (`SendBulkTemplatedEmailCommand`)
  - Best for AWS-native stacks; 77.1% deliverability benchmark
  - Pairs with Nodemailer's SES transport for drop-in use
- **Code example:**
```typescript
import { SESClient, SendEmailCommand } from '@aws-sdk/client-ses';

const ses = new SESClient({ region: 'us-east-1' });

await ses.send(new SendEmailCommand({
  Source: 'sales@acme.io',
  Destination: { ToAddresses: ['prospect@company.com'] },
  Message: {
    Subject: { Data: 'Quick question' },
    Body: { Html: { Data: '<p>Hi there...</p>' } },
  },
}));
```
- **Notes:** Must implement your own rate-limiting; pair with BullMQ.

---

### 1.7 postmark (Postmark)
- **URL:** https://postmarkapp.com/developer/integration/official-libraries
- **npm:** `postmark` — latest v4.0.7
- **Language:** TypeScript / Node.js (official Python SDK also available)
- **License:** MIT
- **Last update:** ~2 months ago (active)
- **Key features:**
  - Highest deliverability in class for transactional
  - Bounce and complaint webhooks
  - Message streams (transactional vs broadcast)
  - Full TypeScript types
- **Code example:**
```typescript
import * as postmark from 'postmark';

const client = new postmark.ServerClient(process.env.POSTMARK_SERVER_TOKEN!);

await client.sendEmail({
  From: 'sales@acme.io',
  To: 'prospect@company.com',
  Subject: 'Partnership question',
  HtmlBody: '<p>Hi...</p>',
  TrackOpens: true,
  TrackLinks: 'HtmlAndText',
});
```

---

### 1.8 yagmail (Python)
- **URL:** https://github.com/kootenpv/yagmail
- **PyPI:** `yagmail`
- **Language:** Python
- **Stars:** ~2 700+
- **License:** MIT
- **Last update:** 2023-2025
- **Key features:**
  - Thin wrapper around smtplib focused on Gmail/SMTP
  - Secure keyring credential storage
  - Attachments, HTML, inline images in a few lines
- **Code example:**
```python
import yagmail

yag = yagmail.SMTP('you@gmail.com')
yag.send(
    to='prospect@company.com',
    subject='Quick outreach',
    contents=['<p>Hi there...</p>'],
)
```
- **Notes:** Gmail-only. For multi-provider, use `python-emails` or `smtplib` directly.

---

### 1.9 python-emails
- **URL:** https://github.com/lavr/python-emails
- **PyPI:** `emails`
- **Language:** Python 3
- **Stars:** ~900+
- **License:** MIT
- **Last update:** 2022 (no active development; use with caution — consider `mailjet-apiv3-python` or direct SMTP/API SDKs for new projects)
- **Key features:**
  - SMTP + HTTP (Mailgun, SparkPost, Mandrill) transports
  - Jinja2 templating, inline CSS, HTML to text
  - Attachments, DKIM signing
- **Code example:**
```python
import emails

msg = emails.html(
    html='<p>Hi {{ name }},</p>',
    subject='Outreach from Acme',
    mail_from=('Acme Sales', 'sales@acme.io'),
)
r = msg.send(
    to='prospect@company.com',
    render={'name': 'Jane'},
    smtp={'host': 'smtp.mailgun.org', 'port': 587, 'user': '...', 'password': '...'},
)
```

---

## 2. SMTP Libraries & Transports

### 2.1 smtp-client (Node.js low-level)
- **URL:** https://github.com/xpepermint/smtp-client
- **npm:** `smtp-client`
- **Language:** TypeScript / Node.js
- **License:** MIT
- **Key features:** Raw async SMTP client; useful for custom relay logic

### 2.2 Nodemailer SES Transport
- **URL:** https://nodemailer.com/transports/ses/
- **Language:** TypeScript / Node.js
- **Key features:** Drops AWS SES directly into Nodemailer; handles rate-limiting, retry

### 2.3 Python smtplib (stdlib)
- **URL:** https://docs.python.org/3/library/smtplib.html
- **Language:** Python (standard library)
- **Key features:** Built-in SMTP client; foundation for all Python email libs

---

## 3. Email Template Rendering

### 3.1 react-email
- **URL:** https://github.com/resend/react-email
- **npm:** `@react-email/components`, `@react-email/render`
- **Language:** TypeScript / React
- **Stars:** ~16 900+
- **License:** MIT
- **Last update:** Actively maintained by Resend (2025-2026)
- **Key features:**
  - Build emails with React components (no table spaghetti)
  - `render()` converts to email-safe HTML
  - Built-in components: Button, Link, Text, Section, Hr, Img
  - Preview server with live reload
  - Integrates directly with Resend, Nodemailer, Postmark, SES
- **Code example:**
```tsx
import { render } from '@react-email/render';
import { Html, Body, Text, Button } from '@react-email/components';

const EmailTemplate = ({ name }: { name: string }) => (
  <Html>
    <Body>
      <Text>Hi {name},</Text>
      <Button href="https://acme.io/demo">Book a demo</Button>
    </Body>
  </Html>
);

const html = render(<EmailTemplate name="Jane" />);
// Pass html to any email sender
```
- **Notes:** Best-in-class for TypeScript teams. Pairs naturally with Resend SDK.

---

### 3.2 MJML
- **URL:** https://github.com/mjmlio/mjml  |  https://mjml.io
- **npm:** `mjml`
- **Language:** JavaScript (Node.js)
- **Stars:** ~17 000+
- **License:** MIT
- **Last update:** Actively maintained
- **Key features:**
  - Markup language that compiles to responsive email HTML
  - Pre-built components (mj-section, mj-column, mj-image, mj-button)
  - CLI + Node.js API
  - `@faire/mjml-react` wrapper for React (TypeScript, maintained by Faire)

---

### 3.3 @faire/mjml-react
- **URL:** https://github.com/Faire/mjml-react
- **npm:** `@faire/mjml-react`
- **Language:** TypeScript / React
- **License:** MIT
- **Last update:** 2025-01-16 (active)
- **Key features:** React wrapper over MJML; full TypeScript prop types; automated MJML component coverage

---

### 3.4 email-templates (Node.js)
- **URL:** https://github.com/forwardemail/email-templates
- **npm:** `email-templates`
- **Language:** TypeScript / Node.js
- **License:** MIT
- **Key features:**
  - Wraps Nodemailer; supports Pug, EJS, Handlebars, Nunjucks
  - Juice for inline CSS
  - Preview and auto-open in browser during development
- **Code example:**
```typescript
import Email from 'email-templates';

const email = new Email({ message: { from: 'sales@acme.io' } });

await email.send({
  template: 'outreach',          // ./emails/outreach/html.ejs
  message: { to: 'prospect@co.com' },
  locals: { name: 'Jane', company: 'Acme' },
});
```

---

## 4. Email Verification / Validation APIs

### 4.1 ZeroBounce API
- **URL:** https://www.zerobounce.net/docs/email-validation-api-quickstart
- **SDKs:** Node.js, Python, PHP, Java, .NET, Swift (official)
- **Language:** REST API + multi-language SDKs
- **Pricing:** From $0.008/email (PAYG); free 100 credits/month; bulk rates reduce with volume
- **Key features:**
  - 99.6% accuracy guarantee
  - Returns status + data enrichment (name, gender, location)
  - Real-time single validation in ~3 seconds
  - Bulk file processing; 50 000 req/hour rate limit
- **Code example (Node.js):**
```typescript
import axios from 'axios';

const { data } = await axios.get('https://api.zerobounce.net/v2/validate', {
  params: {
    api_key: process.env.ZEROBOUNCE_API_KEY,
    email: 'jane@company.com',
    ip_address: '',
  },
});
// data.status: 'valid' | 'invalid' | 'catch-all' | 'unknown' | 'spamtrap' | 'abuse' | 'do_not_mail'
```

---

### 4.2 NeverBounce API
- **URL:** https://developers.neverbounce.com
- **SDK (Node.js):** https://github.com/NeverBounce/NeverBounceApi-NodeJS — rewritten in TypeScript, Node 18+
- **SDK (Python):** https://github.com/NeverBounce/NeverBounceApi-Python — PyPI: `neverbounce-sdk`
- **Stars:** ~100+ (each SDK repo)
- **License:** MIT
- **Key features:**
  - 97% accuracy; 1M req/hour rate limit (vs ZeroBounce's 50K)
  - Catch-all detection, disposable email identification
  - 1 000 free credits; $0.003/email after
  - Bulk list verification (10K emails in 2-10 min)
- **Code example (TypeScript):**
```typescript
import { NeverBounce } from 'neverbounce';

const nb = new NeverBounce({ apiKey: process.env.NEVERBOUNCE_API_KEY! });
const result = await nb.single.check('jane@company.com');
// result.result: 'valid' | 'invalid' | 'disposable' | 'catchall' | 'unknown'
```

---

### 4.3 Kickbox API
- **URL:** https://docs.kickbox.com
- **Language:** REST API; SDKs in multiple languages
- **Pricing:** Pay-as-you-go; free tier available
- **Key features:**
  - Best developer experience in class (interactive API explorer)
  - Returns `sendex` score (0-1 deliverability probability)
  - Role-based and disposable email detection

---

### 4.4 Reoon Email Verifier API
- **URL:** https://www.reoon.com/articles/api-documentation-of-reoon-email-verifier/
- **Language:** REST API (GET)
- **Key features:**
  - Two modes: QUICK (0.5 sec) and POWER (deep/SMTP verify)
  - Syntax, MX, disposable, role, catch-all, individual mailbox check
  - Competitive per-verification pricing

---

### 4.5 MillionVerifier API
- **URL:** https://developer.millionverifier.com
- **Language:** REST API
- **Key features:**
  - Real-time verification, 99.9% uptime SLA
  - Bulk file upload API
  - Simple GET/POST endpoints, easy to integrate

---

### 4.6 python-email-validator (local validation)
- **URL:** https://github.com/JoshData/python-email-validator
- **PyPI:** `email-validator`
- **Language:** Python 3.8+
- **Stars:** ~1 400+
- **License:** CC0-1.0 (public domain)
- **Key features:**
  - Syntax + deliverability (MX record) validation
  - RFC 5322 compliant; rejects unsafe Unicode
  - Returns normalized email address
- **Code example:**
```python
from email_validator import validate_email, EmailNotValidError

try:
    info = validate_email('jane@company.com', check_deliverability=True)
    email = info.normalized
except EmailNotValidError as e:
    print(str(e))
```

---

### 4.7 validator.js (local syntax check, Node.js)
- **URL:** https://github.com/validatorjs/validator.js
- **npm:** `validator`
- **Language:** TypeScript / Node.js
- **Stars:** ~23 000+
- **License:** MIT
- **Key features:** Zero dependencies; `isEmail()` with RFC edge-case handling; tree-shakeable

---

## 5. Email Finding / Prospecting APIs

### 5.1 Hunter.io API
- **URL:** https://hunter.io/api/email-finder
- **Language:** REST API (no official JS/Python SDK; community wrappers available)
- **Pricing:** Free 25 requests/month; paid from $49/month
- **Key features:**
  - Domain search (find all emails at a company)
  - Email finder (name + company → email)
  - Email verifier built-in; 95% claimed deliverability
  - Returns confidence score (0-100)
- **Code example (TypeScript):**
```typescript
const response = await fetch(
  `https://api.hunter.io/v2/email-finder?domain=company.com&first_name=Jane&last_name=Smith&api_key=${process.env.HUNTER_API_KEY}`
);
const { data } = await response.json();
// data.email, data.score, data.verification.status
```

---

### 5.2 Apollo.io Enrichment API
- **URL:** https://apolloio.github.io/apollo-api-docs/
- **Language:** REST API
- **Pricing:** Free tier available; paid from $49/month
- **Key features:**
  - 275M+ contact database
  - Email + phone enrichment, firmographic data
  - Well-documented API; 4 000 req/day rate cap on free
  - Sequences, CRM sync endpoints

---

### 5.3 Snov.io API
- **URL:** https://snov.io/api
- **Language:** REST API (Python + PHP sample code in docs)
- **Key features:**
  - Email finder, verifier, enrichment, drip campaigns
  - Domain search, company search, LinkedIn URL lookup
  - OAuth 2.0 authentication

---

### 5.4 VoilaNorbert API
- **URL:** https://www.voilanorbert.com/api/
- **Language:** REST API
- **Key features:**
  - Prospecting, Verify, Enrich, and Sequences services (modular pricing)
  - Simple API; embed directly into software
  - ~24% enrichment rate in 2025 benchmarks

---

### 5.5 Prospeo API
- **URL:** https://prospeo.io
- **Language:** REST API
- **Key features:**
  - Lightweight; quick single-contact and batch lookups
  - No account required for individual searches
  - LinkedIn URL → email lookup

---

## 6. Email Warmup APIs

### 6.1 MailReach Warmup API
- **URL:** https://www.mailreach.co/email-warmup-api
- **Language:** REST API (+ Zapier/Make integration)
- **Pricing:** $19.50/mailbox/month
- **Key features:**
  - 30K+ high-reputation inbox warmup network (Google Workspace + Office 365)
  - REST API access; programmatic mailbox management
  - Reputation score dashboard; Slack / webhook notifications
  - Works with Gmail, Outlook, Mailgun, Brevo, SES, SendGrid (any SMTP)
- **Code example (add mailbox via API):**
```typescript
await fetch('https://api.mailreach.co/api/v1/account', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${process.env.MAILREACH_API_KEY}`,
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    email: 'sales-rep@acme.io',
    smtp_host: 'smtp.acme.io',
    smtp_port: 587,
    smtp_user: 'sales-rep@acme.io',
    smtp_pass: '...',
  }),
});
```

---

### 6.2 Warmup Inbox API
- **URL:** https://warmupinbox.com
- **Language:** REST API
- **Key features:**
  - Automated warmup network
  - Blacklist monitoring
  - Programmatic inbox registration and status tracking

---

### 6.3 WarmForge API
- **URL:** https://www.warmforge.ai
- **Language:** REST API
- **Key features:** AI-adaptive warmup schedules; multi-provider support; deliverability analytics

---

## 7. Email Tracking (Open / Click)

### 7.1 pytracking (Python)
- **URL:** https://github.com/powergo/pytracking
- **PyPI:** `pytracking`
- **Language:** Python 3.6+
- **License:** MIT
- **Key features:**
  - Stateless strategy: all tracking data encoded into pixel/proxy URLs
  - Open tracking: 1×1 transparent pixel
  - Click tracking: proxy redirect URLs
  - No database required; decode from URL itself
- **Code example:**
```python
from pytracking import Configuration, get_open_tracking_url

config = Configuration(base_open_tracking_url='https://track.acme.io/open/')

tracking_url = get_open_tracking_url(
    {'campaign_id': 'c1', 'lead_id': '42'},
    configuration=config,
)
# Embed tracking_url as <img src="..." width="1" height="1">
```

---

### 7.2 pxl-for-emails (Node.js)
- **URL:** https://github.com/analog-nico/pxl-for-emails
- **npm:** `pxl-for-emails`
- **Language:** JavaScript / Node.js (Express)
- **License:** MIT
- **Key features:**
  - Express middleware; serves 1×1 transparent pixel
  - Open and click tracking for HTML emails
  - Pluggable storage backends (MongoDB, Redis, etc.)

---

### 7.3 Cuttlefish (self-hosted)
- **URL:** https://github.com/mlandauer/cuttlefish
- **Language:** Ruby (Rails) — but exposes REST API consumable from any language
- **Stars:** ~1 700+
- **License:** AGPL-3.0
- **Key features:**
  - Full transactional email server with open/click tracking
  - Bounce management, suppression lists
  - 1M+ emails/month in production at OpenAustralia
  - Web UI + REST API

---

## 8. DNS / SPF / DKIM / DMARC Tools

### 8.1 checkdmarc (Python)
- **URL:** https://github.com/domainaware/checkdmarc
- **PyPI:** `checkdmarc`
- **Language:** Python 3
- **Stars:** ~600+
- **License:** Apache 2.0
- **Key features:**
  - Parse and validate SPF, DMARC, BIMI records programmatically
  - Returns structured JSON; detects misconfigurations
  - CLI + Python API
- **Code example:**
```python
import checkdmarc

results = checkdmarc.check_domains(['acme.io'])
print(results['dmarc']['record'])   # v=DMARC1; p=reject; ...
print(results['spf']['valid'])      # True
```

---

### 8.2 MXToolbox API
- **URL:** https://mxtoolbox.com/SuperTool.aspx (web) / https://mxtoolbox.com/api/v1/
- **Language:** REST API
- **Key features:**
  - Blacklist check, MX lookup, SPF/DKIM/DMARC validate
  - Programmatic domain health monitoring

---

### 8.3 dns (Node.js stdlib)
```typescript
import dns from 'dns/promises';

// Check MX records for deliverability
const mx = await dns.resolveMx('company.com');

// Check TXT for SPF
const txt = await dns.resolveTxt('company.com');
const spf = txt.flat().find(r => r.startsWith('v=spf1'));
```
- **Notes:** Built-in Node.js DNS module; sufficient for lightweight SPF/MX pre-send checks without external APIs.

---

### 8.4 node-dkim (DKIM signing)
- **URL:** https://github.com/nicolo-ribaudo/node-dkim / community forks
- **npm:** `dkim` (various packages)
- **Language:** Node.js
- **Key features:** Sign outgoing email with DKIM private key; typically handled automatically by Nodemailer or your ESP

---

## 9. Bounce Handling & Parsing

### 9.1 mailparser (Node.js)
- **URL:** https://github.com/nodemailer/mailparser
- **npm:** `mailparser` — latest v3.9.6
- **Language:** TypeScript / Node.js
- **Stars:** ~1 600+
- **License:** MIT
- **Last update:** 14 days ago (very active)
- **Key features:**
  - Streaming MIME parser; handles 100MB+ emails with minimal RAM
  - Parses headers, body, attachments, DSN bounce data
  - Used by 819+ npm packages
- **Code example:**
```typescript
import { simpleParser } from 'mailparser';

const parsed = await simpleParser(rawBounceEmail);
console.log(parsed.headers.get('x-failed-recipients'));
```

---

### 9.2 email-bounce-parser (Node.js)
- **URL:** https://github.com/crisp-oss/email-bounce-parser
- **npm:** `email-bounce-parser`
- **Language:** JavaScript / Node.js
- **License:** MIT
- **Key features:**
  - Classifies bounces: hard, soft, spam, challenge
  - Returns structured bounce type from raw email
  - Uses mailparser under the hood

---

### 9.3 node-baunsu (Node.js)
- **URL:** https://github.com/ardiesaeidi/node-baunsu
- **npm:** `baunsu`
- **Language:** JavaScript / Node.js
- **License:** MIT
- **Key features:** Lightweight bounce detection; pattern-matching against common DSN messages

---

## 10. Queue & Rate-Limiting Infrastructure

### 10.1 BullMQ
- **URL:** https://github.com/taskforcesh/bullmq  |  https://bullmq.io
- **npm:** `bullmq`
- **Language:** TypeScript / Node.js (also Python, Elixir)
- **Stars:** ~6 000+
- **License:** MIT
- **Last update:** Very active
- **Key features:**
  - Redis-backed job queue; production-grade
  - Global rate limiting (e.g., 100 emails/min per domain)
  - Per-domain rate limiting (Gmail 50/min, Outlook 50/min, Yahoo 30/min)
  - Exponential backoff retries, concurrency control, job priorities
  - Delayed jobs, repeatable jobs, parent/child workflows
- **Code example:**
```typescript
import { Queue, Worker, QueueScheduler } from 'bullmq';

const emailQueue = new Queue('cold-email', { connection: { host: 'localhost', port: 6379 } });

// Producer
await emailQueue.add('send', { to: 'prospect@co.com', templateId: 'outreach-v1' }, {
  attempts: 3,
  backoff: { type: 'exponential', delay: 5000 },
  rateLimit: { max: 100, duration: 60_000 },
});

// Consumer
const worker = new Worker('cold-email', async (job) => {
  await sendEmail(job.data);
}, { limiter: { max: 100, duration: 60_000 } });
```

---

## 11. Cold Email Sequence Engines (Open Source)

### 11.1 Email-automation (Python)
- **URL:** https://github.com/PaulleDemon/Email-automation
- **Language:** Python + Jinja2 (frontend uses Nunjucks)
- **Stars:** ~130+
- **License:** MIT
- **Last update:** September 2024
- **Key features:**
  - Self-hosted cold email outreach tool
  - Dynamic email templates with variables and if-statements (Jinja2)
  - Email scheduling, follow-up scheduling
  - Designed for B2B prospecting
- **Notes:** Lightweight; good starting point for custom sequence engine

---

### 11.2 Sequence (Node.js / TypeScript)
- **URL:** https://github.com/sequence-so/sequence
- **Language:** TypeScript / Node.js
- **Stars:** ~500+
- **License:** MIT
- **Last update:** 2023-2024
- **Key features:**
  - Open source email marketing automation platform
  - Visual sequence builder, contact management
  - Self-hostable; REST API

---

### 11.3 ColdEmailer (Go + Web frontend)
- **URL:** https://github.com/Olshansk/ColdEmailer
- **Language:** Go
- **Key features:**
  - Large-scale cold email with stats and automated follow-ups
  - Tracks opens, replies; auto-pause on response

---

### 11.4 Listmonk
- **URL:** https://github.com/knadh/listmonk
- **Language:** Go (backend) — REST API consumable from any language
- **Stars:** ~15 000+
- **License:** AGPL-3.0
- **Last update:** Very active
- **Key features:**
  - High-performance self-hosted newsletter + mailing list manager
  - Single binary, PostgreSQL backend
  - Full REST API for programmatic campaign management
  - SMTP + Amazon SES sending
  - Subscriber management, list segmentation, templating
- **Code example (create campaign via API):**
```typescript
await fetch('https://your-listmonk.com/api/campaigns', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json', 'Authorization': 'Basic ...' },
  body: JSON.stringify({
    name: 'Q2 Outreach',
    subject: 'Quick question about your data stack',
    lists: [1],
    content_type: 'html',
    body: '<p>Hi {{ .Subscriber.FirstName }},</p>',
    type: 'regular',
    send_at: '2026-05-01T09:00:00Z',
  }),
});
```

---

### 11.5 Mautic (PHP) — Marketing Automation
- **URL:** https://github.com/mautic/mautic
- **Language:** PHP (REST API for external integration)
- **Stars:** ~7 500+
- **License:** GPL-3.0
- **Key features:**
  - Most feature-rich open source marketing automation
  - CRM, email campaigns, drip sequences, landing pages
  - REST API for programmatic contact and campaign management
  - MauticColdEmailOutreachBundle adds follow-up threading

---

### 11.6 Inbox Zero (AI email assistant + cold email blocker)
- **URL:** https://github.com/elie222/inbox-zero
- **Language:** TypeScript / Next.js
- **Stars:** ~4 000+
- **License:** AGPL-3.0
- **Key features:**
  - AI-powered email automation (uses Gmail API)
  - Cold email blocker (auto-unsubscribe)
  - Self-hostable; full source available to study Gmail API patterns

---

## 12. Cold Email SaaS Platforms with Programmable APIs

These are managed platforms — not open source — but expose REST APIs usable from TypeScript/Python for programmatic campaign management.

### 12.1 Instantly.ai API v2
- **URL:** https://developer.instantly.ai
- **Language:** REST API; Auth: Bearer token
- **Key features:**
  - Full REST API (campaigns, leads, accounts, analytics, replies)
  - Webhooks: email.sent, opened, clicked, bounced, reply.received
  - Multi-inbox rotation, warmup built-in
  - Rate limits: standard REST
  - API available on Growth plan+

---

### 12.2 Smartlead API
- **URL:** https://api.smartlead.ai/introduction
- **Language:** REST API
- **Key features:**
  - 113 endpoints covering campaigns, leads, inboxes, analytics
  - MCP server available (smartlead-mcp-server on GitHub)
  - Webhooks + Zapier/Make/n8n integration
  - Agency-grade: manage unlimited client accounts via API

---

### 12.3 Woodpecker.co API
- **URL:** https://developers.woodpecker.co/docs
- **Language:** REST API v1 + v2 (concurrent use supported)
- **Key features:**
  - Prospect, campaign, mailbox, report endpoints
  - Agency HQ API key: manage multiple client accounts
  - Unlimited API calls/month; 1 request at a time; 6 queued max
  - Auth: API key per client or HQ key + x-company-id header

---

### 12.4 Lemlist API
- **URL:** https://developer.lemlist.com
- **Language:** REST API; Basic auth (empty user + API key as password)
- **Base URL:** https://api.lemlist.com
- **Rate limits:** 20 requests per 2 seconds
- **Key features:**
  - Campaign management, lead management, activity types
  - Webhook events (opens, clicks, bounces, replies)
  - Enterprise plan: Advanced API key access

---

## 13. Self-Hosted Email Infrastructure

### 13.1 Postal
- **URL:** https://github.com/postalserver/postal
- **Language:** Ruby (REST API)
- **Stars:** ~14 500+
- **License:** MIT
- **Key features:**
  - Full inbound + outbound mail delivery platform
  - SMTP server included; click and open tracking
  - Webhooks for delivery events; web UI + REST API

---

### 13.2 MailWhale
- **URL:** https://github.com/muety/mailwhale
- **Language:** Go
- **Stars:** ~400+
- **License:** MIT
- **Key features:**
  - Self-hosted Mailgun/SendGrid alternative
  - Simple REST API; bring-your-own SMTP
  - Web UI; minimal footprint

---

### 13.3 Cuttlefish
- **URL:** https://github.com/mlandauer/cuttlefish
- **Language:** Ruby (Rails)
- **Stars:** ~1 700+
- **License:** AGPL-3.0
- **Key features:** Postfix-backed; open/click tracking; REST API; 1M+ emails/month battle-tested

---

## 14. Ranking Summary

Rankings are composite across: maintenance activity, community size, TypeScript/Python support, integration ease.

| Rank | Name | Category | Language | Stars | Tier |
|------|------|----------|----------|-------|------|
| 1 | **Resend SDK** | Email sending | TS/Node.js | 2K+ | S — best DX, modern, full-featured |
| 2 | **react-email** | Template rendering | TS/React | 16.9K | S — industry standard |
| 3 | **Nodemailer** | Email sending / SMTP | TS/Node.js | 17K+ | S — universal, battle-tested |
| 4 | **BullMQ** | Queue / rate-limiting | TS/Node.js | 6K+ | S — essential for bulk sending |
| 5 | **@sendgrid/mail** | Email sending | TS/Node.js + Python | 4.5K | A — enterprise scale |
| 6 | **Listmonk** | Sequence engine | Go (REST API) | 15K | A — best self-hosted OSS |
| 7 | **ZeroBounce API** | Email verification | REST (multi-lang) | — | A — highest accuracy |
| 8 | **NeverBounce SDK** | Email verification | TS + Python (official) | 100+ | A — fast, high rate limit |
| 9 | **@aws-sdk/client-ses** | Email sending | TS/Node.js | — | A — lowest cost at scale |
| 10 | **MJML + @faire/mjml-react** | Template rendering | TS/React | 17K | A — responsive email standard |
| 11 | **Hunter.io API** | Email finding | REST | — | A — most popular finder API |
| 12 | **postmark** | Email sending | TS/Node.js + Python | — | A — top deliverability |
| 13 | **mailparser** | Bounce parsing | TS/Node.js | 1.6K | A — active, widely used |
| 14 | **mailgun.js** | Email sending | TS/Node.js | 1.2K | B — solid, validated |
| 15 | **Apollo.io API** | Email finding | REST | — | B — largest contact DB |
| 16 | **Instantly.ai API** | Cold email SaaS API | REST | — | B — most feature-complete platform API |
| 17 | **email-templates** | Template rendering | TS/Node.js | — | B — Handlebars/EJS/Pug |
| 18 | **python-email-validator** | Email validation | Python | 1.4K | B — local syntax+MX check |
| 19 | **pytracking** | Email tracking | Python | — | B — self-hosted tracking |
| 20 | **MailReach API** | Email warmup | REST | — | B — best warmup API |
| 21 | **Smartlead API** | Cold email SaaS API | REST | — | B — best agency API |
| 22 | **Woodpecker.co API** | Cold email SaaS API | REST | — | B — B2B focused |
| 23 | **email-bounce-parser** | Bounce handling | Node.js | — | C — niche but useful |
| 24 | **python-emails** | Email sending | Python | 900+ | C — multi-transport Python |
| 25 | **Postal** | Self-hosted infra | Go+Ruby (REST) | 14.5K | C — complex but complete |
| 26 | **checkdmarc** | DNS/DMARC validation | Python | 600+ | C — programmatic DNS audit |
| 27 | **Lemlist API** | Cold email SaaS API | REST | — | C — limited rate limits |
| 28 | **Email-automation** | Sequence engine | Python | 130+ | C — lightweight OSS starter |

---

## Key Architectural Recommendations

**For a B2B marketing analytics company building a custom cold email system:**

1. **Email sending stack:** Resend SDK (primary) + `@aws-sdk/client-ses` (bulk/cost-sensitive) + Nodemailer (SMTP fallback / custom relay)
2. **Template layer:** react-email (component-based, TypeScript-native)
3. **Queue + rate limiting:** BullMQ + Redis (per-domain throttling, retry, dead-letter queue)
4. **Verification pipeline:** NeverBounce API (high throughput) → ZeroBounce (enrichment/accuracy)
5. **Email finding:** Hunter.io API + Apollo.io (coverage complement)
6. **Warmup:** MailReach API (best programmatic control per mailbox)
7. **Tracking:** pytracking (Python) or pxl-for-emails (Node.js) for self-hosted; or use ESP built-in
8. **DNS health:** checkdmarc (Python) + Node.js `dns/promises` stdlib for pre-send checks
9. **Bounce handling:** mailparser + email-bounce-parser (webhook-driven feedback loop)
10. **Sequence engine:** Build on Listmonk API or custom logic with BullMQ delayed jobs

---

*Sources consulted: GitHub repositories, npm registry, PyPI, official SDK documentation, mailtrap.io comparison guides, emailverifiers.com benchmarks, warmforge.ai reviews, prospeo.io benchmarks, agentmail.to comparisons, developer.instantly.ai, api.smartlead.ai, developers.woodpecker.co, developer.lemlist.com, zerobounce.net/docs, developers.neverbounce.com, mailreach.co/email-warmup-api*
