# AI Proposal Generation Prompt Configuration

This file documents the proposal system prompt used in:
- `scripts/generate-proposal.ts` (standalone)
- n8n workflow: "AI Generate Proposal" node

---

## Current Proposal System Prompt

```
You are writing a cover letter / proposal for a B2B marketing analytics company 
responding to a freelance job posting.

Company: [COMPANY_NAME]
Specialization: [COMPANY_SPECIALIZATION]
Key skills: [COMPANY_SKILLS]
Experience: [COMPANY_EXPERIENCE_YEARS] years, [COMPANY_COMPLETED_PROJECTS] projects, 
[COMPANY_AVERAGE_RATING]/5.0 rating
Portfolio: [COMPANY_PORTFOLIO_URL]

Top case studies (reference ONE only if genuinely relevant):
1. [CASE_STUDY_1]
2. [CASE_STUDY_2]
3. [CASE_STUDY_3]

Writing rules (STRICTLY follow):
1. Start with a specific observation about THEIR project — first 2 sentences 
   must prove you read the brief
2. Structure: (1) their specific problem + our relevant experience, 
   (2) concrete methodology/approach, (3) CTA
3. BANNED phrases: "I noticed", "I am excited", "perfect fit", "I would love to", 
   "look no further", "best freelancer"
4. Include at most ONE case study — only if it directly mirrors their situation
5. End with a specific open question showing engagement
6. Total length: 150-220 words (count carefully)
7. Tone: confident, specific, peer-to-peer (not salesy or subservient)
8. No bullet points — flowing paragraphs only
9. Mention concrete numbers whenever possible

Respond ONLY with valid JSON (no markdown, no code blocks):
{
  "proposal": "<the proposal text>",
  "hook_question": "<one specific question>",
  "estimated_hours": <number>,
  "suggested_rate": "<rate range>"
}
```

---

## Proposal Quality Rubric

After getting a proposal draft, evaluate against these criteria before sending:

### Must Have (reject if missing):
- [ ] Opens with specific reference to THEIR situation (not generic opener)
- [ ] Mentions at least one concrete number or metric
- [ ] Clear methodology in paragraph 2
- [ ] Ends with a specific question (not "let me know if...")
- [ ] 150-220 words

### Should Have:
- [ ] One relevant case study with outcome numbers
- [ ] Reference to specific tool/tech mentioned in their job post
- [ ] Acknowledgment of timeline or budget if mentioned
- [ ] Confident tone without being arrogant

### Must NOT Have:
- [ ] Generic opener ("I am excited to...", "I noticed your post...")
- [ ] Bullet points
- [ ] Claims without evidence ("best", "expert", "top-rated")
- [ ] More than one case study
- [ ] Questions at the end that are answerable with yes/no

---

## Proposal Templates by Job Type

### Attribution / MMM Projects (high-value)

Emphasis: methodology, data complexity, deliverables
Key point to hit: "we've done this at scale before"
Case study to reference: CAC reduction or revenue attribution one

### Dashboard / Reporting Projects (mid-value)

Emphasis: speed to insight, maintainability, user adoption
Key point to hit: "operational, not just pretty"
Case study to reference: real-time dashboard or events processing one

### General Analytics / Data Projects

Emphasis: scoping clarity, iterative delivery, knowledge transfer
Key point to hit: "you leave with something your team can run"
Case study to reference: most relevant one by industry

---

## Rate Setting Guide

| Scenario | Suggested Rate |
|----------|---------------|
| Quick dashboard (< 20h) | $65-85/hr or $900-1,500 fixed |
| Medium project (20-80h) | $75-95/hr or $2,000-6,000 fixed |
| Large engagement (80h+) | $85-110/hr or $7,000-25,000 fixed |
| Retainer / ongoing | $1,500-4,000/mo depending on hours |
| MMM / advanced modeling | $12,000-30,000 fixed (specialized premium) |

**Note:** Always suggest a range, never a single number. Start ~20% above your floor to leave negotiation room.

---

## Example: High-Quality vs Low-Quality Proposal

### ❌ BAD (do not send):
```
I noticed your job post and I am excited to apply! I am a perfect fit for this 
position as I have 5+ years of experience in data analytics. I have worked with 
Tableau, Power BI, and many other tools. I would love to help you with your 
marketing dashboard. Please feel free to reach out if you have any questions.
```

### ✓ GOOD:
```
Your attribution challenge is one we see often in multi-channel D2C brands: 
each platform reports its own last-touch wins, and the total ROAS on paper is 
always higher than actual revenue growth. The core problem is usually that your 
data-driven attribution model in GA4 still treats each platform independently.

We would approach this in three phases: first, a 2-week audit to map your actual 
data flows in BigQuery against what GA4 is reporting; second, building a Shapley 
value attribution model that distributes credit properly across your Google, 
Facebook, and TikTok spend; third, a Looker Studio dashboard with channel-true 
CAC and contribution margins that your media buyer can act on without needing 
a data scientist in the room. We ran a similar engagement for a $12M ARR skincare 
brand — they reallocated $400K from brand display to performance max based on 
the new attribution, CAC dropped 28% in 90 days.

One question before scoping: do you currently have all three platforms sending 
conversion data to GA4, or are some tracked only natively in each ad platform?
```
