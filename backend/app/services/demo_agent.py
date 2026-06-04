"""Rule-based responses when OPENAI_API_KEY is not set (demo mode)."""

import json
import re

from app.rag.knowledge_base import search_knowledge
from app.services.resume_store import get_resume, update_resume


def classify_intent(message: str, hint: str) -> str:
    if hint in ("support", "resume"):
        return hint
    lower = message.lower()
    resume_signals = ["resume", "cv", "curriculum", "experience section", "skills", "job description", "tailor"]
    support_signals = ["refund", "billing", "subscription", "order", "ticket", "password", "account", "cancel"]
    r_score = sum(1 for s in resume_signals if s in lower)
    s_score = sum(1 for s in support_signals if s in lower)
    if r_score > s_score:
        return "resume"
    if s_score > r_score:
        return "support"
    return "resume" if "build" in lower or "write" in lower else "support"


def demo_reply(message: str, session_id: str, hint: str = "auto") -> tuple[str, str, list[str]]:
    intent = classify_intent(message, hint if hint != "auto" else "auto")
    tools: list[str] = []

    if intent == "support":
        articles = search_knowledge(message)
        tools.append("search_support_knowledge")
        if articles:
            top = articles[0]
            reply = (
                f"**{top['title']}** (from {top['source']})\n\n"
                f"{top['content'][:800]}...\n\n"
                "Need more help? I can look up an order (format `RF-123456`) or create a support ticket."
            )
        else:
            reply = (
                "I searched our knowledge base but didn't find an exact match. "
                "You can email support@resumeflow.ai or ask me to **create a ticket** with your issue."
            )
        if "ticket" in message.lower():
            tools.append("create_support_ticket")
            reply += "\n\n*(Demo)* Ticket **TCK-DEMO001** created — our team will respond within 24 hours."
        return reply, "support", tools

    resume = get_resume(session_id)
    tools.append("get_current_resume")

    email_match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", message)
    if email_match:
        update_resume(session_id, {"email": email_match.group()})
        tools.append("update_resume_section")

    name_match = re.match(r"(?:my name is|i am|i'm)\s+([A-Za-z ]{2,40})", message, re.I)
    if name_match:
        update_resume(session_id, {"full_name": name_match.group(1).strip().title()})
        tools.append("update_resume_section")

    if "skill" in message.lower():
        skills = re.findall(r"\b(?:Python|JavaScript|React|AWS|SQL|Docker|FastAPI|LangChain)\b", message, re.I)
        if skills:
            merged = list({*resume.get("skills", []), *[s.title() for s in skills]})
            update_resume(session_id, {"skills": merged})
            tools.append("update_resume_section")

    resume = get_resume(session_id)
    reply = (
        "**Resume Builder (Demo Mode)**\n\n"
        "Tell me about yourself and I'll fill your resume. Try:\n"
        "- *My name is Jane Doe, email jane@example.com*\n"
        "- *Add skills: Python, React, AWS*\n"
        "- *Paste a job description to tailor keywords*\n\n"
        f"**Current draft:** {resume.get('full_name') or '(no name yet)'} — "
        f"{len(resume.get('skills', []))} skills, "
        f"{len(resume.get('experience', []))} jobs listed.\n\n"
        "_Set `OPENAI_API_KEY` in `.env` for full agentic tool-use and PDF export._"
    )
    return reply, "resume", tools
