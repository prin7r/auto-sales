"""
Tool definitions for Claude AI-SDR Agent
All tools available to the agent via Anthropic tool_use API
"""

TOOLS = [
    {
        "name": "linkedin_search",
        "description": "Search LinkedIn for prospects matching ICP criteria. Returns list of profiles.",
        "input_schema": {
            "type": "object",
            "properties": {
                "keywords": {
                    "type": "string",
                    "description": "Job title keywords e.g. 'CMO', 'VP Marketing', 'Head of Marketing Analytics'"
                },
                "company_size": {
                    "type": "string",
                    "description": "Company size filter: '51-200', '201-500', '501-1000', '1001-5000'"
                },
                "industry": {
                    "type": "string",
                    "description": "Industry filter e.g. 'Software', 'Financial Services', 'Marketing'"
                },
                "limit": {
                    "type": "integer",
                    "description": "Max results to return (default: 10, max: 25)"
                }
            },
            "required": ["keywords"]
        }
    },
    {
        "name": "linkedin_get_profile",
        "description": "Get full LinkedIn profile for a specific person. Returns headline, experience, recent posts, skills, connections.",
        "input_schema": {
            "type": "object",
            "properties": {
                "linkedin_url": {
                    "type": "string",
                    "description": "Full LinkedIn profile URL e.g. https://linkedin.com/in/username"
                }
            },
            "required": ["linkedin_url"]
        }
    },
    {
        "name": "heyreach_add_to_campaign",
        "description": "Add a qualified prospect to a HeyReach LinkedIn campaign with a personalized connection note.",
        "input_schema": {
            "type": "object",
            "properties": {
                "linkedin_url": {
                    "type": "string",
                    "description": "LinkedIn profile URL of the prospect"
                },
                "campaign_id": {
                    "type": "string",
                    "description": "HeyReach campaign ID: use COLD, SIGNAL, or WARM"
                },
                "connection_note": {
                    "type": "string",
                    "description": "Personalized connection request note (max 280 characters)"
                },
                "custom_variables": {
                    "type": "object",
                    "description": "Variables for sequence messages: first_name, company, angle, etc."
                }
            },
            "required": ["linkedin_url", "campaign_id", "connection_note"]
        }
    },
    {
        "name": "heyreach_get_replies",
        "description": "Get new LinkedIn replies/messages from HeyReach campaigns (unread messages from prospects).",
        "input_schema": {
            "type": "object",
            "properties": {
                "campaign_id": {
                    "type": "string",
                    "description": "Optional: filter by campaign ID. Leave empty for all campaigns."
                },
                "since_hours": {
                    "type": "integer",
                    "description": "Get replies from last N hours (default: 24)"
                }
            },
            "required": []
        }
    },
    {
        "name": "heyreach_send_message",
        "description": "Send a direct LinkedIn message to a connected prospect via HeyReach.",
        "input_schema": {
            "type": "object",
            "properties": {
                "lead_id": {
                    "type": "string",
                    "description": "HeyReach lead ID"
                },
                "message": {
                    "type": "string",
                    "description": "Message text (under 300 characters for LinkedIn DMs)"
                }
            },
            "required": ["lead_id", "message"]
        }
    },
    {
        "name": "tavily_search",
        "description": "Research a company or person using Tavily web search. Returns recent news, company info, funding, job posts.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query e.g. '{company} marketing analytics strategy 2026' or '{company} funding news'"
                },
                "max_results": {
                    "type": "integer",
                    "description": "Number of results (default: 5)"
                }
            },
            "required": ["query"]
        }
    },
    {
        "name": "postgres_query",
        "description": "Query the PostgreSQL memory database. Use for: checking if prospect exists, reading conversation history, getting performance patterns.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "SQL SELECT query (read-only)"
                }
            },
            "required": ["query"]
        }
    },
    {
        "name": "postgres_insert",
        "description": "Insert or update data in PostgreSQL memory. Use after every action to record decisions.",
        "input_schema": {
            "type": "object",
            "properties": {
                "table": {
                    "type": "string",
                    "description": "Table name: prospect_conversations, message_performance, agent_memory"
                },
                "data": {
                    "type": "object",
                    "description": "Data to insert/upsert as key-value pairs"
                },
                "on_conflict": {
                    "type": "string",
                    "description": "Conflict resolution column e.g. 'linkedin_url' for upsert"
                }
            },
            "required": ["table", "data"]
        }
    },
    {
        "name": "telegram_escalate",
        "description": "Escalate a prospect conversation to the human operator via Telegram. Use when confidence < 70% or special situations arise.",
        "input_schema": {
            "type": "object",
            "properties": {
                "prospect_name": {
                    "type": "string",
                    "description": "Prospect full name"
                },
                "prospect_company": {
                    "type": "string",
                    "description": "Prospect company"
                },
                "situation": {
                    "type": "string",
                    "description": "Brief description of why escalating"
                },
                "reply_text": {
                    "type": "string",
                    "description": "The prospect's reply that triggered escalation"
                },
                "ai_draft": {
                    "type": "string",
                    "description": "Optional: AI-generated draft response for human to review/edit"
                },
                "confidence": {
                    "type": "number",
                    "description": "Agent confidence 0.0–1.0"
                }
            },
            "required": ["prospect_name", "situation"]
        }
    }
]
