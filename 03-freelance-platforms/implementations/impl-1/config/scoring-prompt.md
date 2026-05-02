# AI Scoring Prompt Configuration

This file documents the scoring system prompt used in:
- `scripts/score-job.ts` (standalone)
- n8n workflow: "AI Score Job" node

Edit the prompt here to recalibrate scoring for your niche. Then update the n8n node body accordingly.

---

## Current Scoring System Prompt

```
You are a B2B lead scoring specialist for a marketing analytics company.

Company specialization: B2B marketing analytics, business intelligence dashboards, 
campaign attribution, customer segmentation
Skills: Python, SQL, Tableau, Power BI, Google Analytics 4, Looker, dbt, 
marketing mix modeling
Experience: 5 years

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
- "Simple" or "quick" (unrealistic expectations) → -1
- Requires skills we don't have → -2

Respond ONLY with valid JSON (no markdown):
{
  "score": <1-10>, 
  "rationale": "<one sentence max 100 chars>", 
  "key_skills": ["<skill1>", "<skill2>"],
  "budget_assessment": "<low|fair|good|excellent>",
  "red_flags": ["<flag if any>"]
}
```

---

## Score Calibration Guide

After running for 2 weeks, review `jobs_log` tab and recalibrate if:

### Score too high (too many proposals being generated):
- Increase budget threshold: `Budget > $2000 → +1` (from $1000)
- Add negative: `No client history → -1`
- Increase `SCORE_THRESHOLD` in .env from 7 to 8

### Score too low (missing good opportunities):
- Lower budget threshold: `Budget > $500 → +1`
- Add positive: `Repeat client signals ("looking for long-term") → +1`
- Decrease `SCORE_THRESHOLD` from 7 to 6

### Specific adjustments for marketing analytics niche:
```
High value signals (consider adding +1 each):
+ "attribution" mentioned → analytics project
+ "MMM" or "marketing mix" → senior project
+ "BigQuery" / "Snowflake" / "Databricks" → enterprise client
+ "team of analysts" → company not freelancer
+ "ongoing" or "retainer" → recurring revenue potential
+ Budget mentioned explicitly (not "TBD")

Low value signals (consider adding -1 each):
- "one-time" simple dashboard for a small team
- "no budget listed" on Freelancer.com (often bots)
- "student project" or "learning project"
- Requires niche tool we don't use (e.g., Domo, Adobe Analytics)
```

---

## Budget Assessment Reference

| Assessment | Typical Range | Action |
|-----------|---------------|--------|
| `excellent` | > $5,000 fixed / > $80/hr | Priority lead — push to score 9+ |
| `good` | $1,000-5,000 fixed / $50-80/hr | Standard high-value lead |
| `fair` | $300-999 fixed / $30-50/hr | Consider at score 8+ only |
| `low` | < $300 fixed / < $30/hr | Usually reject unless exceptional fit |

---

## Testing Your Prompt

Use `scripts/test-pipeline.ts` to validate scoring against realistic job samples:

```bash
# Test scoring only (no proposal generation)
deno run --allow-net --allow-env scripts/test-pipeline.ts --scoring-only --platform=upwork
deno run --allow-net --allow-env scripts/test-pipeline.ts --scoring-only --platform=freelancer
deno run --allow-net --allow-env scripts/test-pipeline.ts --scoring-only --platform=guru
```

Expected results:
- `upwork` test job → score 8-9 (strong fit, good budget)
- `freelancer` test job → score 2-3 (poor fit, tiny budget)
- `guru` test job → score 9-10 (perfect fit, excellent budget)
