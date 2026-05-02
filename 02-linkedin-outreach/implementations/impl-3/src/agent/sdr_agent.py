#!/usr/bin/env python3
"""
Claude AI-SDR Agent — Main Orchestrator
Autonomous LinkedIn SDR powered by Claude claude-sonnet-4-6
"""

import os
import json
import logging
import argparse
from datetime import datetime
from typing import Any

import anthropic
from dotenv import load_dotenv

from .system_prompt import get_system_prompt
from .tool_definitions import TOOLS
from ..tools.linkedin_tools import LinkedInTools
from ..tools.heyreach_tools import HeyReachTools
from ..tools.tavily_tools import TavilyTools
from ..tools.postgres_tools import PostgresTools

load_dotenv()

logging.basicConfig(
    level=getattr(logging, os.getenv("LOG_LEVEL", "INFO")),
    format="%(asctime)s [SDR_AGENT] %(levelname)s %(message)s"
)
logger = logging.getLogger(__name__)


class SDRAgent:
    """Autonomous LinkedIn SDR Agent powered by Claude."""

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
        self.model = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6")
        self.haiku_model = os.getenv("ANTHROPIC_HAIKU_MODEL", "claude-haiku-4-5")
        self.confidence_threshold = float(
            os.getenv("AGENT_CONFIDENCE_THRESHOLD", "0.70")
        )

        # Initialize tools
        self.linkedin = LinkedInTools()
        self.heyreach = HeyReachTools()
        self.tavily = TavilyTools()
        self.db = PostgresTools()

        logger.info(f"SDR Agent initialized (model: {self.model})")

    def _execute_tool(self, tool_name: str, tool_input: dict[str, Any]) -> Any:
        """Execute a tool call from Claude and return the result."""
        logger.info(f"[TOOL_CALL] {tool_name}({json.dumps(tool_input)[:200]})")

        if tool_name == "linkedin_search":
            return self.linkedin.search(**tool_input)
        elif tool_name == "linkedin_get_profile":
            return self.linkedin.get_profile(**tool_input)
        elif tool_name == "heyreach_add_to_campaign":
            return self.heyreach.add_to_campaign(**tool_input)
        elif tool_name == "heyreach_get_replies":
            return self.heyreach.get_replies(**tool_input)
        elif tool_name == "heyreach_send_message":
            return self.heyreach.send_message(**tool_input)
        elif tool_name == "tavily_search":
            return self.tavily.search(**tool_input)
        elif tool_name == "postgres_query":
            return self.db.query(**tool_input)
        elif tool_name == "postgres_insert":
            return self.db.insert(**tool_input)
        elif tool_name == "telegram_escalate":
            return self._send_telegram_escalation(**tool_input)
        else:
            return {"error": f"Unknown tool: {tool_name}"}

    def _send_telegram_escalation(
        self,
        prospect_name: str,
        situation: str,
        prospect_company: str = "",
        reply_text: str = "",
        ai_draft: str = "",
        confidence: float = 0.0,
    ) -> dict:
        """Send escalation alert to Telegram."""
        import urllib.request

        token = os.environ["TELEGRAM_BOT_TOKEN"]
        chat_id = os.environ["TELEGRAM_ESCALATION_CHAT_ID"]

        text = (
            f"🚨 <b>Escalation Required</b>\n\n"
            f"<b>Prospect:</b> {prospect_name} @ {prospect_company}\n"
            f"<b>Situation:</b> {situation}\n"
            f"<b>Agent confidence:</b> {confidence:.0%}\n"
        )
        if reply_text:
            text += f"\n<b>Their reply:</b>\n<i>{reply_text[:300]}</i>\n"
        if ai_draft:
            text += f"\n<b>AI draft:</b>\n<code>{ai_draft[:400]}</code>\n"

        payload = json.dumps({
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML",
        }).encode()

        req = urllib.request.Request(
            f"https://api.telegram.org/bot{token}/sendMessage",
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read())

    def run_agentic_loop(
        self,
        task: str,
        market: str = "global",
        max_iterations: int = 20,
    ) -> str:
        """Run Claude agent with tool use until task is complete."""
        system_prompt = get_system_prompt(market)
        messages = [{"role": "user", "content": task}]

        for iteration in range(max_iterations):
            logger.info(f"Agent iteration {iteration + 1}/{max_iterations}")

            response = self.client.messages.create(
                model=self.model,
                system=system_prompt,
                tools=TOOLS,
                messages=messages,
            )

            # Check stop reason
            if response.stop_reason == "end_turn":
                # Extract final text response
                for block in response.content:
                    if hasattr(block, "text"):
                        logger.info("Agent completed task")
                        return block.text
                return "Task completed"

            if response.stop_reason != "tool_use":
                logger.warning(f"Unexpected stop reason: {response.stop_reason}")
                break

            # Process tool calls
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    try:
                        result = self._execute_tool(block.name, block.input)
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": json.dumps(result, default=str),
                        })
                    except Exception as e:
                        logger.error(f"Tool {block.name} failed: {e}")
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": f"ERROR: {e}",
                            "is_error": True,
                        })

            # Add assistant response and tool results to conversation
            messages.append({"role": "assistant", "content": response.content})
            messages.append({"role": "user", "content": tool_results})

        return "Max iterations reached"

    def morning_session(self, prospects_batch: list[dict]) -> str:
        """Daily morning session: handle replies + qualify new prospects."""
        today = datetime.now().strftime("%Y-%m-%d")

        task = f"""Morning session. Date: {today}.

Tasks:
1. Check HeyReach for new replies (use heyreach_get_replies tool)
2. Handle each reply appropriately:
   - INTERESTED/SCHEDULING → escalate to human immediately
   - FAQ/simple question → respond if confidence > 70%
   - NOT_INTERESTED → close in PostgreSQL
   - OUT_OF_OFFICE → note in PostgreSQL, retry in 7 days
3. Research and qualify these {len(prospects_batch)} new prospects:
{json.dumps(prospects_batch[:5], indent=2, default=str)}
4. For each qualified prospect (ICP score >= 0.7):
   - Add to appropriate HeyReach campaign with personalized note
   - Record in PostgreSQL with full context
5. Report: what you did, decisions made, anything needing human review.

Remember: Check PostgreSQL first to avoid contacting existing pipeline members."""

        return self.run_agentic_loop(task)

    def handle_reply(self, reply: dict) -> str:
        """Handle a single LinkedIn reply autonomously."""
        task = f"""Handle this LinkedIn reply from a prospect.

Prospect reply:
- From: {reply.get('lead_name', 'Unknown')} @ {reply.get('company', 'Unknown')}
- LinkedIn URL: {reply.get('linkedin_url', '')}
- HeyReach Lead ID: {reply.get('lead_id', '')}
- Message: {reply.get('message', '')}
- Received: {reply.get('timestamp', '')}

Steps:
1. Query PostgreSQL: get full conversation_history for this linkedin_url
2. Classify intent: interested / not_interested / question / scheduling / confused
3. If confidence >= {self.confidence_threshold}:
   - Generate appropriate response (<75 words)
   - Send via heyreach_send_message
   - Update PostgreSQL conversation_history
4. If confidence < {self.confidence_threshold} OR intent is INTERESTED/SCHEDULING:
   - Use telegram_escalate with full context and AI draft response
5. Record outcome in message_performance table"""

        return self.run_agentic_loop(task)

    def weekly_learning_session(self) -> str:
        """Sunday weekly analysis: identify patterns and generate recommendations."""
        task = """Perform weekly outreach performance analysis.

Steps:
1. Query: SELECT * FROM v_agent_performance WHERE week >= NOW() - INTERVAL '1 week'
2. Query: SELECT * FROM v_best_angles ORDER BY meeting_rate_pct DESC LIMIT 10
3. Query: SELECT message_angle, target_role, COUNT(*) as sent,
           SUM(CASE WHEN connection_accepted THEN 1 ELSE 0 END) as accepted,
           SUM(CASE WHEN meeting_booked THEN 1 ELSE 0 END) as booked
           FROM message_performance
           WHERE created_at > NOW() - INTERVAL '7 days'
           GROUP BY message_angle, target_role
           ORDER BY booked DESC

4. Analyze:
   - Top 3 message angles by meeting conversion
   - Bottom 3 angles (should be de-emphasized)
   - Best role × industry combinations
   - Patterns in what triggers positive responses

5. Generate structured recommendations:
   - Which angles to increase volume
   - Which to pause/modify
   - Any new angles to test based on patterns

6. Save recommendations to agent_memory table (memory_type='performance', key='weekly_recs')
7. Send Telegram summary to ops chat"""

        return self.run_agentic_loop(task)


def main():
    parser = argparse.ArgumentParser(description="LinkedIn AI-SDR Agent")
    parser.add_argument(
        "--mode",
        choices=["morning_session", "weekly_learning", "test"],
        default="test",
    )
    parser.add_argument(
        "--test-mode",
        action="store_true",
        help="Run validation of all tool connections",
    )
    args = parser.parse_args()

    agent = SDRAgent()

    if args.test_mode or args.mode == "test":
        print("Testing tool connections...")
        try:
            result = agent.db.query("SELECT 1 as test")
            print(f"  PostgreSQL: OK ({result})")
        except Exception as e:
            print(f"  PostgreSQL: FAILED ({e})")

        try:
            campaigns = agent.heyreach.get_campaigns()
            print(f"  HeyReach: OK ({len(campaigns)} campaigns)")
        except Exception as e:
            print(f"  HeyReach: FAILED ({e})")

        try:
            result = agent.tavily.search("marketing analytics B2B 2026", max_results=1)
            print(f"  Tavily: OK ({len(result)} results)")
        except Exception as e:
            print(f"  Tavily: FAILED ({e})")

        print("Tool check complete.")
        return

    if args.mode == "morning_session":
        # In production, fetch from queue or API
        prospects_batch = []  # Would be fetched from n8n or database
        result = agent.morning_session(prospects_batch)
        print(result)
    elif args.mode == "weekly_learning":
        result = agent.weekly_learning_session()
        print(result)


if __name__ == "__main__":
    main()
