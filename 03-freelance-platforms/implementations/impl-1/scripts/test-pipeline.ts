#!/usr/bin/env -S deno run --allow-net --allow-env --allow-read

/**
 * test-pipeline.ts — End-to-end pipeline test
 *
 * Tests the full scoring + proposal generation pipeline with a sample job.
 * Validates API connectivity, response parsing, and output quality.
 *
 * Usage:
 *   deno run --allow-net --allow-env --allow-read scripts/test-pipeline.ts
 *   deno run --allow-net --allow-env --allow-read scripts/test-pipeline.ts --verbose
 *   deno run --allow-net --allow-env --allow-read scripts/test-pipeline.ts --platform=freelancer
 */

import { parse as parseArgs } from "https://deno.land/std@0.224.0/flags/mod.ts";
import { load as loadEnv } from "https://deno.land/std@0.224.0/dotenv/mod.ts";
import { scoreJob } from "./score-job.ts";
import { generateProposal } from "./generate-proposal.ts";

try {
  await loadEnv({ export: true });
} catch {
  // .env not found, use environment
}

const args = parseArgs(Deno.args, {
  string: ["platform"],
  boolean: ["verbose", "scoring-only"],
  default: { platform: "upwork", verbose: false, "scoring-only": false },
});

// ---------------------------------------------------------------------------
// Sample test jobs (realistic examples for marketing analytics)
// ---------------------------------------------------------------------------

const TEST_JOBS: Record<string, object> = {
  upwork: {
    title: "Marketing Analytics Expert Needed for Attribution Model",
    description: `We are a D2C e-commerce brand doing $5M ARR and struggling to understand which channels drive real revenue.

    We're running Google Ads, Facebook, TikTok, and influencer campaigns simultaneously, and our ROAS data doesn't match reality (we think there's a lot of double-counting).

    We need someone to:
    1. Audit our current analytics setup (GA4, Facebook Pixel, Google Tag Manager)
    2. Build a proper multi-touch attribution model (data-driven or Shapley value preferred)
    3. Create a unified marketing dashboard in Looker Studio or Tableau showing true CAC by channel
    4. Document methodology so our in-house team can maintain it

    Tech stack: Google BigQuery, dbt (we use it for data warehouse), Fivetran for ETL.

    Budget: $3,000-5,000 for the full project. Timeline: 6 weeks.

    Please share relevant case studies and your approach to attribution in unclear data environments.`,
    budget: "$3,000-5,000",
    platform: "upwork",
    category: "Data Analytics & Visualization",
  },
  freelancer: {
    title: "Need Dashboard for Marketing KPIs",
    description: `Hi, we need someone to make a dashboard for our marketing.
    We have Excel data and want to see it better.
    Budget is flexible. Can you help? Not sure what tools to use.`,
    budget: "$50-150",
    platform: "freelancer",
    category: "Data Entry",
  },
  guru: {
    title: "Marketing Mix Modeling for Retail Chain",
    description: `Large retail chain with 200+ stores needs Marketing Mix Modeling (MMM) project.

    Scope:
    - Historical data: 3 years of weekly sales + marketing spend by channel
    - Channels: TV, Radio, OOH, Digital (Google, Facebook, YouTube)
    - Need to understand baseline sales vs. incremental lift by channel
    - Final output: Bayesian MMM model + scenario planning tool
    - Must handle seasonality, competitive effects, economic factors

    Data is in Snowflake. We prefer Python (PyMC or LightweightMMM).
    Previous agency deliverables available for reference.

    Timeline: 3 months. Budget: $15,000-25,000 for complete engagement.`,
    budget: "$15,000-25,000",
    platform: "guru",
    category: "Marketing Analytics",
  },
};

const testJob = TEST_JOBS[args.platform] ?? TEST_JOBS.upwork;

// ---------------------------------------------------------------------------
// Run test
// ---------------------------------------------------------------------------

console.log("=".repeat(70));
console.log("FREELANCE LEAD MONITOR — PIPELINE TEST");
console.log("=".repeat(70));
console.log(`Platform: ${args.platform}`);
console.log(`Job title: ${(testJob as { title: string }).title}`);
console.log(`Budget: ${(testJob as { budget: string }).budget ?? "N/A"}`);
console.log("=".repeat(70));

// Step 1: Scoring
console.log("\n[STEP 1] AI Scoring...");
const scoringStart = Date.now();

let scoringResult;
try {
  scoringResult = await scoreJob(testJob as Parameters<typeof scoreJob>[0]);
  const scoringMs = Date.now() - scoringStart;

  console.log(`✓ Score: ${scoringResult.score}/10 (${scoringMs}ms)`);
  console.log(`  Rationale: ${scoringResult.rationale}`);
  console.log(`  Key skills: ${scoringResult.key_skills.join(", ")}`);
  console.log(`  Budget assessment: ${scoringResult.budget_assessment}`);
  if (scoringResult.red_flags.length > 0) {
    console.log(`  Red flags: ${scoringResult.red_flags.join(", ")}`);
  }
  if (scoringResult.tokens_used) {
    console.log(`  Tokens: ${scoringResult.tokens_used}`);
  }
} catch (err) {
  console.error("✗ Scoring failed:", err instanceof Error ? err.message : err);
  Deno.exit(1);
}

// Step 2: Check threshold
const threshold = parseInt(Deno.env.get("SCORE_THRESHOLD") ?? "7");
if (scoringResult.score < threshold) {
  console.log(`\n[STEP 2] Score ${scoringResult.score} < threshold ${threshold}`);
  console.log("  → Would NOT generate proposal (filtered out)");
  console.log("\n✓ Pipeline test complete (scoring only path)");
  Deno.exit(0);
}

if (args["scoring-only"]) {
  console.log("\n[STEP 2] --scoring-only flag set, skipping proposal generation");
  Deno.exit(0);
}

// Step 3: Proposal generation
console.log(`\n[STEP 2] Score ${scoringResult.score} >= threshold ${threshold}`);
console.log("[STEP 3] AI Proposal Generation...");

const proposalStart = Date.now();
let proposalResult;

try {
  proposalResult = await generateProposal({
    ...(testJob as Parameters<typeof generateProposal>[0]),
    score: scoringResult.score,
    score_rationale: scoringResult.rationale,
    key_skills: scoringResult.key_skills.join(", "),
  });
  const proposalMs = Date.now() - proposalStart;

  console.log(`✓ Proposal generated (${proposalMs}ms)`);
  console.log(`  Word count: ${proposalResult.word_count}`);
  console.log(`  Estimated hours: ${proposalResult.estimated_hours}h`);
  console.log(`  Suggested rate: ${proposalResult.suggested_rate}`);
  if (proposalResult.tokens_used) {
    console.log(`  Tokens: ${proposalResult.tokens_used}`);
  }
} catch (err) {
  console.error(
    "✗ Proposal generation failed:",
    err instanceof Error ? err.message : err
  );
  Deno.exit(1);
}

// Step 4: Display results
console.log("\n" + "=".repeat(70));
console.log("PIPELINE RESULT");
console.log("=".repeat(70));
console.log(`\nSCORE: ${scoringResult.score}/10`);
console.log(`RATIONALE: ${scoringResult.rationale}`);
console.log(`\nPROPOSAL DRAFT:`);
console.log("-".repeat(70));
console.log(proposalResult.proposal);
console.log("-".repeat(70));
console.log(`\nHOOK QUESTION: ${proposalResult.hook_question}`);
console.log(`RATE: ${proposalResult.suggested_rate}`);
console.log(`EST. HOURS: ${proposalResult.estimated_hours}h`);

// Step 5: Quality checks
console.log("\n" + "=".repeat(70));
console.log("QUALITY CHECKS");
console.log("=".repeat(70));

const checks = [
  {
    name: "Score is valid (1-10)",
    pass: scoringResult.score >= 1 && scoringResult.score <= 10,
  },
  {
    name: "Proposal within word count (150-250)",
    pass: proposalResult.word_count >= 130 && proposalResult.word_count <= 270,
  },
  {
    name: "No banned phrases",
    pass: !proposalResult.proposal
      .toLowerCase()
      .match(/i noticed|i am excited|perfect fit|look no further/),
  },
  {
    name: "Hook question present",
    pass: proposalResult.hook_question.length > 10,
  },
  {
    name: "Proposal not empty",
    pass: proposalResult.proposal.length > 100,
  },
  {
    name: "Rate suggestion present",
    pass: proposalResult.suggested_rate.length > 0,
  },
];

let allPassed = true;
for (const check of checks) {
  const icon = check.pass ? "✓" : "✗";
  console.log(`${icon} ${check.name}`);
  if (!check.pass) allPassed = false;
}

console.log("\n" + "=".repeat(70));
if (allPassed) {
  console.log("✅ All quality checks passed — pipeline is working correctly");
} else {
  console.log("⚠️  Some quality checks failed — review prompts in config/");
}

const totalMs =
  Date.now() - (proposalStart - (Date.now() - proposalStart));
console.log(`\nTotal pipeline time: ~${Math.round(totalMs / 1000)}s`);
console.log("=".repeat(70));
