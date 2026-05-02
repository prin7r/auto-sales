# LinkedIn Outreach — Implementation 3: Claude AI-SDR Agent + HeyReach MCP + PostgreSQL Memory

**Category:** Custom Code / Hybrid Agentic Stack  
**Weighted Score:** 3.78 (highest in custom code category)  
**Recommended Phase:** Month 3–4 (after V4 n8n+Unipile is validated with 200+ prospects)

## Overview

This is the forward-looking, compounding architecture. Claude acts as an autonomous SDR that:
- Qualifies prospects using LinkedIn search and profile data
- Generates personalized outreach via HeyReach campaigns
- Handles replies autonomously (or escalates via Telegram)
- Learns from outcomes: every accepted/rejected/converted prospect improves future decisions

Architecture: Claude Sonnet as orchestrator → linkedin-mcp-server (read) → HeyReach MCP (execute) → Tavily (research) → PostgreSQL memory → n8n + Telegram (escalation)

### Key Differentiator

The agent does not replace the human — it replaces human *thinking* at scale. Every decision (qualify this prospect? what angle? handle this reply?) is made by Claude with full context. Humans receive only escalations requiring judgment.

## Cost Breakdown

| Component | Cost/mo |
|-----------|---------|
| Claude Sonnet 4.6 (orchestrator) | $30–60 |
| Claude Haiku 4.5 (fast classification) | $15–30 |
| HeyReach Agency (3 accounts) | $79 |
| HeyReach MCP (included) | $0 |
| Tavily Research API | $20 |
| PostgreSQL (Hetzner Managed or Supabase) | $20–25 |
| n8n self-hosted | $10 |
| Smartproxy Residential (1GB) | $20 |
| **Total** | **$194–244/mo** |

## Quick Start

```bash
cd impl-3

# 1. Install dependencies
pip install -r requirements.txt
npm install  # for n8n webhook handler

# 2. Configure environment
cp .env.example .env
# Fill in API keys

# 3. Initialize database
psql $DATABASE_URL < sql/001-agent-schema.sql

# 4. Start the MCP server (LinkedIn)
./scripts/start-linkedin-mcp.sh

# 5. Test agent with a single prospect
python src/agent/sdr_agent.py --test-mode

# 6. Start n8n for scheduling and escalation
docker compose up -d n8n

# 7. Activate production workflows
python src/agent/sdr_agent.py --mode=morning_session
```

## Directory Structure

```
impl-3/
├── README.md
├── .env.example
├── docker-compose.yml
├── requirements.txt               # Python dependencies
├── package.json                   # Node.js (n8n webhook handler)
│
├── sql/
│   └── 001-agent-schema.sql       # agent_memory, prospect_conversations, message_performance
│
├── src/
│   ├── agent/
│   │   ├── sdr_agent.py           # Main Claude agent orchestrator
│   │   ├── system_prompt.py       # Agent system prompt (full ICP, rules, escalation)
│   │   └── tool_definitions.py    # Tool schemas for Claude API
│   │
│   ├── tools/
│   │   ├── linkedin_tools.py      # linkedin-mcp-server wrappers
│   │   ├── heyreach_tools.py      # HeyReach API client + MCP wrappers
│   │   ├── tavily_tools.py        # Tavily search client
│   │   └── postgres_tools.py      # Memory read/write for PostgreSQL
│   │
│   ├── workflows/
│   │   ├── morning_session.py     # 9 AM daily: check replies + qualify 5 new prospects
│   │   ├── reply_handler.py       # Webhook-triggered reply classification + response
│   │   └── weekly_learning.py     # Sunday: performance analysis + prompt improvement
│   │
│   └── api/
│       └── webhook_server.py      # FastAPI server for n8n + HeyReach webhooks
│
├── n8n-workflows/
│   ├── 01-morning-session-trigger.json   # Cron 9 AM → Python agent
│   ├── 02-reply-webhook.json             # HeyReach reply → Claude reply handler
│   └── 03-telegram-escalation.json      # Claude escalation → Telegram + callback
│
└── scripts/
    ├── setup.sh                   # Full environment setup
    ├── start-linkedin-mcp.sh      # Start linkedin-mcp-server with proxy
    └── test-tools.sh              # Test all tool connections
```

## Phase 1: Foundation (Weeks 1–2)

**Prerequisites:** V4 (n8n+Unipile) must be running with 200+ contacts in pipeline.

### Week 1 — Infrastructure

1. **PostgreSQL memory schema** — run `sql/001-agent-schema.sql`

2. **HeyReach setup** (Agency plan $79/mo):
   - Connect 3 LinkedIn accounts (main + 2 warmed accounts)
   - Create campaign templates: "AI-SDR Cold", "AI-SDR Signal", "AI-SDR Warm"
   - Enable MCP integration in HeyReach dashboard
   - Note API key from Settings → API

3. **linkedin-mcp-server setup**:
   ```bash
   git clone https://github.com/stickerdaniel/linkedin-mcp-server
   cd linkedin-mcp-server && pip install -e .
   export PROXY_URL="http://user:pass@proxy.smartproxy.com:10000"
   export LINKEDIN_COOKIE="your_li_at_cookie_value"
   python -m linkedin_mcp_server --port 8080 --proxy $PROXY_URL
   ```
   
   **Safety limits**: Max 10 profile reads/day. Only during business hours (9–18). Never run 24/7.

4. **Tavily API** — sign up at tavily.com, get API key

### Week 2 — Agent System Design

Test each tool individually:
```bash
./scripts/test-tools.sh
```

Load initial prospect data from V4 (Airtable) into PostgreSQL as training data.

## Phase 2: Agent Workflows (Weeks 3–4)

### Workflow 1: Morning Session (9:00 AM daily)

```
n8n cron trigger → Python agent:
  1. Check HeyReach for new replies (handle or escalate)
  2. Research + qualify 5 new prospects from today's batch
  3. For qualified: add to HeyReach + store in PostgreSQL
  4. Send daily report via Telegram
```

### Workflow 2: Reply Handler (event-driven)

```
HeyReach webhook → n8n → Python agent:
  1. Fetch full conversation from PostgreSQL
  2. Claude Haiku: classify intent + generate response
  3. IF confidence > 70% AND simple intent → auto-respond via HeyReach
  4. ELSE → Telegram escalation with draft + [APPROVE] [EDIT] buttons
```

### Workflow 3: Weekly Learning (Sunday 8 PM)

```
n8n cron → Python agent:
  1. Analyze message_performance table (all angles × roles)
  2. Identify top/bottom performing patterns
  3. Generate recommended prompt adjustments
  4. Send structured report via Telegram
```

## Agent System Prompt

See `src/agent/system_prompt.py` for the full prompt. Key rules:
- ICP: CMO, VP Marketing, Marketing Director at B2B SaaS, 50–500 employees
- Escalate when: pricing asked, call requested, strong positive intent, <70% confidence
- Russian prospects: Russian language, formal register (Вы), never mention automation
- Under 75 words for first messages
- Never: "I hope this finds you well", "I wanted to reach out", "synergy"

## Key Metrics Target

| Metric | Target |
|--------|--------|
| Prospects qualified/week | 25–50 |
| Acceptance rate | >30% |
| Reply rate | >15% |
| Meetings booked/month | 8–15 |
| Agent confidence (>70%) | >80% of decisions |
| Escalation rate | <20% |

## Safety Configuration

- **LinkedIn read limit**: 10 profiles/day (linkedin-mcp-server)
- **HeyReach send limit**: 15–20 invitations/day (configure in HeyReach settings)
- **Operating hours**: 9 AM–7 PM prospect's timezone only
- **Weekend**: Reduce to 1× morning session (not 2×)
- **Monitor**: HeyReach dashboard + SSI score weekly

## Risks and Mitigations

| Risk | Probability | Mitigation |
|------|:-----------:|-----------|
| linkedin-mcp-server ban (Patchright) | Medium | 10 reads/day max; residential proxy; business hours only |
| Agent sends inappropriate message | Medium | 3-check filter: length + banned phrases + ICP verified |
| Claude API cost overrun | Medium | Hard budget cap $150/mo in Anthropic console; haiku for classification |
| HeyReach MCP instability | Medium | Maintain V4 n8n+Unipile as immediate fallback |
| Agent hallucinates context | Low-Medium | System prompt requires citing specific LinkedIn evidence before qualifying |
