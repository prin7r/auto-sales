// ============================================================
// Global Email Writer (English)
// Claude Sonnet with AIDA framework + Clay enrichment context
// ============================================================

import { generateEmail, EmailGenerationResult, LeadContext } from "../shared/anthropic-client.js";
import { runQualityGate } from "../shared/quality-gate.js";

const GLOBAL_SYSTEM_PROMPT = `You are a B2B cold email specialist for a marketing analytics company.

OUR SERVICES:
- Marketing analytics and attribution for B2B companies
- ROI measurement for marketing investments
- Marketing data infrastructure
- BI dashboards for marketing teams
- Strategic analytics reports and tactical recommendations

TYPICAL RESULT: 30% CAC reduction within 90 days through precise attribution.

EMAIL RULES:
1. Framework: AIDA (Attention → Interest → Desire → Action)
2. Reference ONE specific fact from the research context (not generic)
3. Under 80 words in the body
4. Single CTA: request a 15-minute call
5. Subject: under 7 words, no questions, no "quick question"
6. NEVER use: "I hope this finds you well", "I wanted to reach out", "synergy", "touch base"
7. Tone: professional peer, not salesperson
8. Do not mention "automation" or "AI tools" — focus on outcomes

RESPONSE FORMAT (JSON only):
{
  "subject": "email subject line",
  "body": "email body text"
}`;

const GLOBAL_USER_TEMPLATE = `Write a cold email for stage {stage}.

LEAD:
- Name: {first_name} {last_name}
- Title: {position}
- Company: {company}
- Website: {website}
- Industry: {industry}

CLAY RESEARCH CONTEXT:
Icebreaker: {icebreaker}
Company pain: {company_pain}
Trigger event: {trigger_event}
Relevant stat: {relevant_stat}

Company research (Claygent):
{company_research}

${"{stage}" === "1" ? "" : "This is email #{stage} in the sequence. Do not repeat the first email. Add a new angle — case study, insight, or social proof."}

Return JSON only with "subject" and "body" keys.`;

const STAGE_CONTEXT: Record<number, string> = {
  1: "First touch cold email. Lead with the most compelling icebreaker from the research. Be specific, not generic.",
  2: "Day 3 follow-up. Acknowledge no response. Share a relevant case study or data point. Keep it short.",
  3: "Day 7 follow-up. Lead with a value-first insight (no direct pitch). Something genuinely useful for their role.",
  4: "Day 14 final email. Make it human and brief. Say it's the last email. Keep the door open.",
};

export async function generateGlobalEmail(
  lead: LeadContext,
  stage: number
): Promise<EmailGenerationResult & { quality_passed: boolean }> {
  const stageContext = STAGE_CONTEXT[stage] || STAGE_CONTEXT[1];
  const systemPrompt = `${GLOBAL_SYSTEM_PROMPT}\n\nSTAGE CONTEXT: ${stageContext}`;

  let result: EmailGenerationResult | null = null;
  let lastError = "";

  for (let attempt = 1; attempt <= 2; attempt++) {
    try {
      result = await generateEmail(lead, stage, systemPrompt, GLOBAL_USER_TEMPLATE);
      const qc = runQualityGate(result.subject, result.body, "global");

      if (qc.passed) {
        return { ...result, quality_passed: true };
      }

      lastError = qc.errors.join("; ");
      console.warn(
        `[GLOBAL_WRITER] Attempt ${attempt} failed quality gate: ${lastError}`
      );
    } catch (err) {
      lastError = err instanceof Error ? err.message : String(err);
      console.error(`[GLOBAL_WRITER] Attempt ${attempt} error: ${lastError}`);
    }
  }

  if (result) {
    return { ...result, quality_passed: false };
  }

  throw new Error(
    `[GLOBAL_WRITER] Failed to generate email after 2 attempts: ${lastError}`
  );
}

export async function generateGlobalSequence(
  lead: LeadContext
): Promise<Array<EmailGenerationResult & { quality_passed: boolean; stage: number }>> {
  const stages = [1, 2, 3, 4];
  const emails = [];

  for (const stage of stages) {
    const email = await generateGlobalEmail(lead, stage);
    emails.push({ ...email, stage });
    await new Promise((r) => setTimeout(r, 1000));
  }

  return emails;
}
