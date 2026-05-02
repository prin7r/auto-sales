#!/usr/bin/env deno run -A
/**
 * test-sms.ts — Test SMSC.ru SMS gateway
 *
 * Usage:
 *   deno run -A scripts/test-sms.ts +7XXXXXXXXXX
 *   deno run -A scripts/test-sms.ts +7XXXXXXXXXX "Custom message"
 *   deno run -A scripts/test-sms.ts --balance    # Check balance only
 */

const SMSC_LOGIN = Deno.env.get("SMSC_LOGIN") ?? "";
const SMSC_PASSWORD = Deno.env.get("SMSC_PASSWORD") ?? "";
const YANDEX_MAPS_REVIEW_URL = Deno.env.get("YANDEX_MAPS_REVIEW_URL") ?? "https://yandex.ru/maps/...";

const PHONE_ARG = Deno.args.find(a => a.startsWith("+7") || a.startsWith("7") || a.startsWith("8"));
const MESSAGE_ARG = Deno.args.find(a => !a.startsWith("+") && !a.startsWith("--") && !a.startsWith("7") && !a.startsWith("8"));
const BALANCE_ONLY = Deno.args.includes("--balance");

if (!SMSC_LOGIN || !SMSC_PASSWORD) {
  console.error("ERROR: SMSC_LOGIN and SMSC_PASSWORD must be set in .env");
  console.error("Sign up at: https://smsc.ru");
  Deno.exit(1);
}

async function checkBalance(): Promise<void> {
  const url = new URL("https://smsc.ru/sys/balance.php");
  url.searchParams.set("login", SMSC_LOGIN);
  url.searchParams.set("psw", SMSC_PASSWORD);
  url.searchParams.set("fmt", "3");

  const response = await fetch(url.toString());
  const data = await response.json().catch(() => ({}));

  if (data.balance !== undefined) {
    console.log(`[smsc] ✅ Account balance: ₽${data.balance}`);
  } else if (data.error) {
    console.error(`[smsc] ❌ Error: ${data.error} (code: ${data.error_code})`);
  } else {
    console.log("[smsc] Response:", JSON.stringify(data));
  }
}

async function sendTestSMS(phone: string, message: string): Promise<void> {
  console.log(`[smsc] Sending test SMS to: ${phone}`);
  console.log(`[smsc] Message: "${message}"`);

  const url = new URL("https://smsc.ru/sys/send.php");
  url.searchParams.set("login", SMSC_LOGIN);
  url.searchParams.set("psw", SMSC_PASSWORD);
  url.searchParams.set("phones", phone);
  url.searchParams.set("mes", message);
  url.searchParams.set("charset", "utf-8");
  url.searchParams.set("fmt", "3");

  const response = await fetch(url.toString());
  const data = await response.json().catch(() => ({}));

  if (data.id) {
    console.log(`[smsc] ✅ SMS sent! ID: ${data.id}`);
    if (data.cost) console.log(`[smsc] Cost: ₽${data.cost}`);
    if (data.balance) console.log(`[smsc] Remaining balance: ₽${data.balance}`);
  } else if (data.error) {
    console.error(`[smsc] ❌ Send failed: ${data.error} (code: ${data.error_code})`);
    console.error("[smsc] SMSC error codes: https://smsc.ru/api/http/#send_sms");
  } else {
    console.log("[smsc] Response:", JSON.stringify(data));
  }
}

async function main() {
  if (BALANCE_ONLY) {
    await checkBalance();
    return;
  }

  if (!PHONE_ARG) {
    console.error("ERROR: Phone number required");
    console.error("Usage: deno run -A scripts/test-sms.ts +7XXXXXXXXXX");
    console.error("       deno run -A scripts/test-sms.ts --balance");
    Deno.exit(1);
  }

  const testMessage = MESSAGE_ARG
    ?? `Тест: Пожалуйста, оставьте отзыв на Яндекс Картах: ${YANDEX_MAPS_REVIEW_URL}`;

  // Check balance first
  await checkBalance();

  // Send test SMS
  await sendTestSMS(PHONE_ARG, testMessage);
}

await main();
