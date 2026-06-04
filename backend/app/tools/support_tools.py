import json
import uuid
from datetime import datetime, timezone
from typing import Any, Callable

from app.rag.knowledge_base import search_knowledge

_tickets: dict[str, dict] = {}


def search_support_knowledge(query: str) -> str:
    results = search_knowledge(query)
    if not results:
        return "No matching knowledge base articles found. Suggest support@resumeflow.ai or a ticket."
    return json.dumps(results, indent=2)


def get_order_status(order_id: str, email: str) -> str:
    oid = order_id.strip().upper()
    if not oid.startswith("RF-"):
        return json.dumps({"error": "Invalid order ID format. Expected RF-XXXXXX."})
    return json.dumps(
        {
            "order_id": oid,
            "email": email,
            "plan": "Pro Annual",
            "status": "active",
            "renewal_date": "2026-12-01",
            "amount_usd": 99.0,
        }
    )


def create_support_ticket(subject: str, description: str, email: str, priority: str = "normal") -> str:
    ticket_id = f"TCK-{uuid.uuid4().hex[:8].upper()}"
    ticket = {
        "ticket_id": ticket_id,
        "subject": subject,
        "description": description,
        "email": email,
        "priority": priority,
        "status": "open",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    _tickets[ticket_id] = ticket
    return json.dumps(ticket)


def list_recent_tickets(email: str) -> str:
    matches = [t for t in _tickets.values() if t.get("email", "").lower() == email.lower()]
    return json.dumps(matches[:10] if matches else {"message": "No tickets found for this email."})


SUPPORT_TOOL_IMPLS: dict[str, Callable[..., str]] = {
    "search_support_knowledge": search_support_knowledge,
    "get_order_status": get_order_status,
    "create_support_ticket": create_support_ticket,
    "list_recent_tickets": list_recent_tickets,
}

SUPPORT_TOOL_SCHEMAS: list[dict] = [
    {
        "type": "function",
        "function": {
            "name": "search_support_knowledge",
            "description": "Search product knowledge base for policies, billing, account, troubleshooting.",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": "Look up order/subscription status. Requires RF- order id and email.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string"},
                    "email": {"type": "string"},
                },
                "required": ["order_id", "email"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_support_ticket",
            "description": "Create a support ticket for human follow-up.",
            "parameters": {
                "type": "object",
                "properties": {
                    "subject": {"type": "string"},
                    "description": {"type": "string"},
                    "email": {"type": "string"},
                    "priority": {"type": "string", "enum": ["low", "normal", "high"]},
                },
                "required": ["subject", "description", "email"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_recent_tickets",
            "description": "List open tickets for a customer email.",
            "parameters": {
                "type": "object",
                "properties": {"email": {"type": "string"}},
                "required": ["email"],
            },
        },
    },
]


def run_support_tool(name: str, args: dict[str, Any]) -> str:
    fn = SUPPORT_TOOL_IMPLS.get(name)
    if not fn:
        return json.dumps({"error": f"Unknown tool: {name}"})
    return fn(**args)
