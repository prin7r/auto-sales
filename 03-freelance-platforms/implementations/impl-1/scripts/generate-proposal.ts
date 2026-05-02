#!/usr/bin/env -S deno run --allow-net --allow-env --allow-read

/**
 * generate-proposal.ts — AI proposal/cover letter generator for freelance leads
 *
 * Usage:
 *   deno run --allow-net --allow-env scripts/generate-proposal.ts \
 *     --title="Marketing Analytics Dashboard" \
 *     --description="We need a data analyst to build..." \
 *     --budget="$500-1500" \
 *     --score=8 \
 *     --key-skills="Python, Tableau, SQL"
 *
 * Output: proposal text to stdout (or JSON with --json flag)
 */

import { parse as parseArgs } from "https://deno.land/std@0.224.0/flags/mod.ts";
import { load as loadEnv } from "https://deno.land/std@0.224.0/dotenv/mod.ts";

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

export interface ProposalInput {
  title: string;
  description: string;
  budget?: string;
  platform?: string;
  category?: string;
  score?: number;
  score_rationale?: string;
  key_skills?: string;
}

export interface ProposalResult {
  proposal: string;
  hook_question: string;
  estimated_hours: number;
  suggested_rate: string;
  word_count: number;
  model_used: string;
  tokens_used?: number;
  generated_at: string;
}

// ---------------------------------------------------------------------------
// Config
// ---------------------------------------------------------------------------

interface Config {
  openrouterApiKey: string;
  proposalModel: string;
  companyName: string;
  companySpecialization: string;
  companySkills: string;
  companyExperienceYears: string;
  companyAverageRating: string;
  companyCompletedProjects: string;
  companyPortfolioUrl: string;
  companyTimezone: string;
  caseStudy1: string;
  caseStudy2: string;
  caseStudy3: string;
}

async function loadConfig(): Promise<Config> {
  try {
    await loadEnv({ export: true });
  } catch {
    // .env not found
  }

  const key = Deno.env.get("OPENROUTER_API_KEY");
  if (!key) {
    throw new Error("OPENROUTER_API_KEY not set. Add it to .env or export it.");
  }

  return {
    openrouterApiKey: key,
    proposalModel:
      Deno.env.get("PROPOSAL_MODEL") ?? "anthropic/claude-sonnet-4-6",
    companyName: Deno.env.get("COMPANY_NAME") ?? "YourCompany",
    companySpecialization:
      Deno.env.get("COMPANY_SPECIALIZATION") ??
      "B2B marketing analytics, business intelligence dashboards, campaign attribution",
    companySkills:
      Deno.env.get("COMPANY_SKILLS") ??
      "Python, SQL, Tableau, Power BI, Google Analytics 4, Looker, dbt",
    companyExperienceYears: Deno.env.get("COMPANY_EXPERIENCE_YEARS") ?? "5",
    companyAverageRating: Deno.env.get("COMPANY_AVERAGE_RATING") ?? "4.9",
    companyCompletedProjects:
      Deno.env.get("COMPANY_COMPLETED_PROJECTS") ?? "47",
    companyPortfolioUrl:
      Deno.env.get("COMPANY_PORTFOLIO_URL") ?? "https://yourcompany.com/portfolio",
    companyTimezone: Deno.env.get("COMPANY_TIMEZONE") ?? "UTC+3",
    caseStudy1:
      Deno.env.get("CASE_STUDY_1") ??
      "Reduced CAC by 34% for SaaS company via multi-touch attribution model",
    caseStudy2:
      Deno.env.get("CASE_STUDY_2") ??
      "Built real-time marketing dashboard processing 2M events/day for e-commerce",
    caseStudy3:
      Deno.env.get("CASE_STUDY_3") ??
      "Implemented revenue forecasting saving $200K/year in ad spend",
  };
}

// ---------------------------------------------------------------------------
// Proposal generation (exportable)
// ---------------------------------------------------------------------------

export async function generateProposal(
  job: ProposalInput,
  config?: Config
): Promise<ProposalResult> {
  const cfg = config ?? (await loadConfig());

  const systemPrompt = `You are writing a cover letter / proposal for a B2B marketing analytics company responding to a freelance job posting.

Company: ${cfg.companyName}
Specialization: ${cfg.companySpecialization}
Key skills: ${cfg.companySkills}
Experience: ${cfg.companyExperienceYears} years, ${cfg.companyCompletedProjects} completed projects, ${cfg.companyAverageRating}/5.0 rating
Portfolio: ${cfg.companyPortfolioUrl}
Timezone: ${cfg.companyTimezone}

Top case studies (reference ONE only if genuinely relevant):
1. ${cfg.caseStudy1}
2. ${cfg.caseStudy2}
3. ${cfg.caseStudy3}

Writing rules (STRICTLY follow):
1. Start with a specific observation about THEIR project (not about us) — first 2 sentences must prove you read the brief
2. Structure: (1) their specific problem + our relevant experience, (2) concrete methodology/approach, (3) CTA
3. BANNED phrases: "I noticed", "I am excited", "perfect fit", "I would love to", "look no further", "best freelancer"
4. Include at most ONE case study — only if it directly mirrors their situation
5. End with a specific open question showing engagement (not "let me know if you have questions")
6. Total length: 150-220 words (count carefully)
7. Tone: confident, specific, peer-to-peer (not salesy or subservient)
8. No bullet points — flowing paragraphs only
9. Mention concrete numbers whenever possible

Respond ONLY with valid JSON (no markdown, no code blocks):
{"proposal": "<the proposal text>", "hook_question": "<one specific question>", "estimated_hours": <number>, "suggested_rate": "<rate range like '$75-95/hr' or '$2,500-4,000 fixed'>"}`;

  const userMessage = `Platform: ${job.platform ?? "unknown"}
Job Title: ${job.title}
Budget: ${job.budget ?? "Not specified"}
Category: ${job.category ?? "Not specified"}
AI Score: ${job.score ?? "N/A"}/10${job.score_rationale ? ` — ${job.score_rationale}` : ""}
Key skills needed: ${job.key_skills ?? "Not specified"}

Full description:
${job.description.substring(0, 2500)}`;

  const response = await fetch(
    "https://openrouter.ai/api/v1/chat/completions",
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${cfg.openrouterApiKey}`,
        "HTTP-Referer": "https://yourcompany.com",
        "X-Title": "Freelance Lead Monitor",
      },
      body: JSON.stringify({
        model: cfg.proposalModel,
        messages: [
          { role: "system", content: systemPrompt },
          { role: "user", content: userMessage },
        ],
      }),
    }
  );

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(`OpenRouter API error ${response.status}: ${errorText}`);
  }

  const data = await response.json();
  const content = data.choices?.[0]?.message?.content ?? "{}";

  let parsed: Partial<ProposalResult & { proposal: string }>;
  try {
    const cleaned = content.replace(/```json\n?|```/g, "").trim();
    parsed = JSON.parse(cleaned);
  } catch {
    console.error("[GENERATE_PROPOSAL] Failed to parse AI response:", content);
    parsed = {
      proposal: content, // Return raw if not JSON
      hook_question: "",
      estimated_hours: 0,
      suggested_rate: "",
    };
  }

  const proposalText = parsed.proposal ?? "";

  return {
    proposal: proposalText,
    hook_question: parsed.hook_question ?? "",
    estimated_hours: parsed.estimated_hours ?? 0,
    suggested_rate: parsed.suggested_rate ?? "",
    word_count: proposalText.split(/\s+/).filter(Boolean).length,
    model_used: cfg.proposalModel,
    tokens_used: data.usage?.total_tokens,
    generated_at: new Date().toISOString(),
  };
}

// ---------------------------------------------------------------------------
// CLI entrypoint
// ---------------------------------------------------------------------------

if (import.meta.main) {
  const args = parseArgs(Deno.args, {
    string: [
      "title",
      "description",
      "budget",
      "platform",
      "category",
      "score",
      "key-skills",
    ],
    boolean: ["stdin", "json", "verbose"],
    default: { platform: "upwork" },
  });

  let job: ProposalInput;

  if (args.stdin) {
    const decoder = new TextDecoder();
    const buf = new Uint8Array(200_000);
    const n = await Deno.stdin.read(buf);
    const stdinText = decoder.decode(n ? buf.subarray(0, n) : buf);
    job = JSON.parse(stdinText);
  } else {
    if (!args.title || !args.description) {
      console.error(
        "Usage: generate-proposal.ts --title=<title> --description=<description> [options]"
      );
      console.error("Options:");
      console.error("  --budget=<budget>       Job budget");
      console.error("  --platform=<platform>   Platform (upwork|freelancer|guru|pph)");
      console.error("  --score=<1-10>          AI score from scorer");
      console.error("  --key-skills=<skills>   Comma-separated skills");
      console.error("  --json                  Output full JSON result");
      Deno.exit(1);
    }
    job = {
      title: args.title,
      description: args.description,
      budget: args.budget,
      platform: args.platform,
      category: args.category,
      score: args.score ? parseInt(args.score) : undefined,
      key_skills: args["key-skills"],
    };
  }

  console.error("[GENERATE_PROPOSAL] Generating for:", job.title.substring(0, 60));

  try {
    const result = await generateProposal(job);

    if (args.json) {
      console.log(JSON.stringify(result, null, 2));
    } else {
      console.log("\n" + "=".repeat(60));
      console.log("PROPOSAL DRAFT");
      console.log("=".repeat(60));
      console.log(result.proposal);
      console.log("\n" + "-".repeat(60));
      console.log(`Hook question: ${result.hook_question}`);
      console.log(`Estimated hours: ${result.estimated_hours}h`);
      console.log(`Suggested rate: ${result.suggested_rate}`);
      console.log(`Word count: ${result.word_count}`);
      if (result.tokens_used) {
        console.log(`Tokens used: ${result.tokens_used}`);
      }
      console.log("=".repeat(60));
    }
  } catch (err) {
    console.error(
      "[GENERATE_PROPOSAL] Error:",
      err instanceof Error ? err.message : err
    );
    Deno.exit(1);
  }
}
