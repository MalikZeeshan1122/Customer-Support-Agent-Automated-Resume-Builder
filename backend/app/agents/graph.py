import json
from typing import Any

from app.config import settings
from app.services.demo_agent import classify_intent, demo_reply
from app.services.llm import chat_completion
from app.tools.resume_tools import RESUME_TOOL_SCHEMAS, run_resume_tool
from app.tools.support_tools import SUPPORT_TOOL_SCHEMAS, run_support_tool

ORCHESTRATOR_PROMPT = """Classify user intent. Reply with exactly one word: support or resume
- support: billing, refunds, subscriptions, orders, tickets, account, product how-to
- resume: building/editing CV, skills, experience, job tailoring, export resume
"""

SUPPORT_PROMPT = """You are ResumeFlow AI Customer Support — empathetic, concise, accurate.
Use tools to search the knowledge base before guessing.
Escalate with create_support_ticket when needed.
Never invent order IDs; ask for RF- format and email.
"""

RESUME_PROMPT = """You are ResumeFlow AI Resume Builder — career coach and ATS-savvy writer.
Use tools to read/update resume JSON. Ask clarifying questions when info is missing.
Use strong action-verb bullets with metrics. Use tailor_resume_to_job for job descriptions.
"""


def _history_to_messages(history: list[dict[str, str]]) -> list[dict]:
    out: list[dict] = []
    for h in history:
        out.append({"role": h["role"], "content": h["content"]})
    return out


def _classify_route(message: str, hint: str) -> str:
    if hint in ("support", "resume"):
        return hint
    if not settings.llm_available:
        return classify_intent(message, "auto")

    msg = chat_completion(
        [
            {"role": "system", "content": ORCHESTRATOR_PROMPT},
            {"role": "user", "content": message},
        ],
        temperature=0,
    )
    route = str(msg.get("content", "support")).strip().lower()
    return route if route in ("support", "resume") else "support"


def _run_tool_agent(
    system_prompt: str,
    user_message: str,
    history: list[dict[str, str]],
    tool_schemas: list[dict],
    run_tool: Any,
    max_turns: int = 6,
) -> tuple[str, list[str]]:
    messages: list[dict] = [{"role": "system", "content": system_prompt}]
    messages.extend(_history_to_messages(history))
    messages.append({"role": "user", "content": user_message})

    tool_names: list[str] = []
    for _ in range(max_turns):
        msg = chat_completion(messages, tools=tool_schemas)
        if msg.get("tool_calls"):
            messages.append(msg)
            for tc in msg["tool_calls"]:
                name = tc["function"]["name"]
                tool_names.append(name)
                try:
                    args = json.loads(tc["function"]["arguments"] or "{}")
                except json.JSONDecodeError:
                    args = {}
                result = run_tool(name, args)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "content": result,
                    }
                )
            continue
        return str(msg.get("content", "")), tool_names

    return str(messages[-1].get("content", "I need more information to help you.")), tool_names


def run_agent(
    message: str,
    session_id: str,
    history: list[dict[str, str]] | None = None,
    agent_hint: str = "auto",
) -> tuple[str, str, list[str]]:
    history = history or []

    if not settings.llm_available:
        return demo_reply(message, session_id, agent_hint)

    route = _classify_route(message, agent_hint if agent_hint != "auto" else "auto")

    if route == "support":
        reply, tools = _run_tool_agent(
            SUPPORT_PROMPT,
            message,
            history,
            SUPPORT_TOOL_SCHEMAS,
            lambda name, args: run_support_tool(name, args),
        )
    else:
        reply, tools = _run_tool_agent(
            RESUME_PROMPT,
            message,
            history,
            RESUME_TOOL_SCHEMAS,
            lambda name, args: run_resume_tool(session_id, name, args),
        )

    return reply, route, tools
