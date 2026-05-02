#!/usr/bin/env -S deno run --allow-net --allow-env --allow-read

/**
 * score-job.ts — AI-based job scoring for freelance leads
 *
 * Usage:
 *   deno run --allow-net --allow-env scripts/score-job.ts \
 *     --title="Marketing Analytics Dashboard" \
 *     --description="We need a data analyst to build..." \
 *     --budget="$500-1500" \
 *     --platform="upwork"
 *
 * Or pipe JSON:
 *   echo '{"title":"...","description":"..."}' | deno run --allow-net --allow-env scripts/score-job.ts --stdin
 */

import { parse as parseArgs } from "https://deno.land/std@0.224.0/flags/mod.ts";
import { load as loadEnv } from "https://deno.land/std@0.224.0/dotenv/mod.ts";

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

export interface JobInput {
  title: string;
  description: string;
  budget?: string;
  platform?: string;
  category?: string;
}

export interface ScoringResult {
  score: number;
  rationale: string;
  key_skills: string[];
  budget_assessment: "low" | "fair" | "good" | "excellent" | "unknown";
  red_flags: string[];
  model_used: string;
  tokens_used?: number;
  scored_at: string;
}

// ---------------------------------------------------------------------------
// Config
// ---------------------------------------------------------------------------

interface Config {
  openrouterApiKey: string;
  scoringModel: string;
  companySpecialization: string;
  companySkills: string;
  companyExperienceYears: string;
}

async function loadConfig(): Promise<Config> {
  // Try to load .env from current dir or parent
  try {
    await loadEnv({ export: true });
  } catch {
    // .env not found, rely on environment
  }

  const key = Deno.env.get("OPENROUTER_API_KEY");
  if (!key) {
    throw new Error(
      "OPENROUTER_API_KEY not set. Add it to .env or export it."
    );
  }

  return {
    openrouterApiKey: key,
    scoringModel: Deno.env.get("SCORING_MODEL") ?? "anthropic/claude-haiku-4-5",
    companySpecialization:
      Deno.env.get("COMPANY_SPECIALIZATION") ??
      "B2B marketing analytics, business intelligence dashboards, campaign attribution, customer segmentation",
    companySkills:
      Deno.env.get("COMPANY_SKILLS") ??
      "Python, SQL, Tableau, Power BI, Google Analytics 4, Looker, dbt, marketing mix modeling",
    companyExperienceYears: Deno.env.get("COMPANY_EXPERIENCE_YEARS") ?? "5",
  };
}

// ---------------------------------------------------------------------------
// Scoring function (can be imported by other scripts)
// ---------------------------------------------------------------------------

export async function scoreJob(
  job: JobInput,
  config?: Config
): Promise<ScoringResult> {
  const cfg = config ?? (await loadConfig());

  const systemPrompt = `You are a B2B lead scoring specialist for a marketing analytics company.

Company specialization: ${cfg.companySpecialization}
Skills: ${cfg.companySkills}
Experience: ${cfg.companyExperienceYears} years

Score the incoming freelance job on a scale of 1-10 based on fit:
- 9-10: Perfect fit (exact skill match + good budget + clear scope)
- 7-8: Strong fit (good skill match, reasonable budget)
- 5-6: Partial fit (some relevant skills, unclear scope or low budget)
- 3-4: Weak fit (tangentially related, unclear requirements)
- 1-2: Poor fit (wrong domain, too small, unrealistic)

Scoring factors:
+ Analytics/BI/data tools mentioned → +2
+ Budget > $1000 → +1
+ Clear deliverables → +1
+ Enterprise/B2B client signals → +1
- Vague requirements → -1
- Budget < $200 → -2
- "Simple" or "quick" (unrealistic) → -1
- Requires skills we don't have → -2

Respond ONLY with valid JSON (no markdown):
{"score": <1-10>, "rationale": "<one sentence max 100 chars>", "key_skills": ["<skill1>", "<skill2>"], "budget_assessment": "<low|fair|good|excellent>", "red_flags": ["<flag if any>"]}`;

  const userMessage = `Platform: ${job.platform ?? "unknown"}
Title: ${job.title}
Budget: ${job.budget ?? "Not specified"}
Category: ${job.category ?? "Not specified"}

Description:
${job.description.substring(0, 2000)}`;

  const response = await fetch(
    "https://openrouter.ai/api/v1/chat/completions",
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${cfg.openrouterApiKey}`,
        "HTTP-Referer": "https://yourcompany.com",
        "X-Title": "Freelance Lead Monitor",
      },
      body: JSON.stringify({
        model: cfg.scoringModel,
        messages: [
          { role: "system", content: systemPrompt },
          { role: "user", content: userMessage },
        ],
      }),
    }
  );

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(
      `OpenRouter API error ${response.status}: ${errorText}`
    );
  }

  const data = await response.json();
  const content = data.choices?.[0]?.message?.content ?? "{}";

  let parsed: Partial<ScoringResult>;
  try {
    const cleaned = content.replace(/```json\n?|```/g, "").trim();
    parsed = JSON.parse(cleaned);
  } catch {
    console.error("[SCORE_JOB] Failed to parse AI response:", content);
    parsed = {
      score: 0,
      rationale: "Parse error — check raw response",
      key_skills: [],
      budget_assessment: "unknown",
      red_flags: ["ai_parse_error"],
    };
  }

  return {
    score: parsed.score ?? 0,
    rationale: parsed.rationale ?? "",
    key_skills: parsed.key_skills ?? [],
    budget_assessment: (parsed.budget_assessment as ScoringResult["budget_assessment"]) ?? "unknown",
    red_flags: parsed.red_flags ?? [],
    model_used: cfg.scoringModel,
    tokens_used: data.usage?.total_tokens,
    scored_at: new Date().toISOString(),
  };
}

// ---------------------------------------------------------------------------
// CLI entrypoint
// ---------------------------------------------------------------------------

if (import.meta.main) {
  const args = parseArgs(Deno.args, {
    string: ["title", "description", "budget", "platform", "category"],
    boolean: ["stdin", "verbose"],
    default: { platform: "upwork", verbose: false },
  });

  let job: JobInput;

  if (args.stdin) {
    const buf = new Uint8Array(100_000);
    const n = await Deno.stdin.read(buf);
    const stdinText = new TextDecoder().decode(n ? buf.subarray(0, n) : new Uint8Array());
    job = JSON.parse(stdinText);
  } else {
    if (!args.title || !args.description) {
      console.error(
        "Usage: score-job.ts --title=<title> --description=<description> [--budget=<budget>] [--platform=<platform>]"
      );
      Deno.exit(1);
    }
    job = {
      title: args.title,
      description: args.description,
      budget: args.budget,
      platform: args.platform,
      category: args.category,
    };
  }

  console.log("[SCORE_JOB] Scoring job:", job.title.substring(0, 60));

  try {
    const result = await scoreJob(job);

    if (args.verbose) {
      console.log("\n=== Full Result ===");
      console.log(JSON.stringify(result, null, 2));
    } else {
      console.log(`\nScore: ${result.score}/10`);
      console.log(`Rationale: ${result.rationale}`);
      console.log(`Key skills: ${result.key_skills.join(", ")}`);
      console.log(`Budget: ${result.budget_assessment}`);
      if (result.red_flags.length > 0) {
        console.log(`Red flags: ${result.red_flags.join(", ")}`);
      }
      if (result.tokens_used) {
        console.log(`Tokens used: ${result.tokens_used}`);
      }
    }
  } catch (err) {
    console.error("[SCORE_JOB] Error:", err instanceof Error ? err.message : err);
    Deno.exit(1);
  }
}
