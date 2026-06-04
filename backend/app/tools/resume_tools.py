import json
from typing import Any, Callable

from app.services.resume_store import get_resume, reset_resume, update_resume


def build_resume_tool_impls(session_id: str) -> dict[str, Callable[..., str]]:
    def get_current_resume() -> str:
        return json.dumps(get_resume(session_id), indent=2)

    def update_resume_section(section: str, data: str) -> str:
        allowed = {
            "contact",
            "summary",
            "skills",
            "experience",
            "education",
            "projects",
            "certifications",
        }
        if section not in allowed:
            return json.dumps({"error": f"Invalid section. Use one of: {sorted(allowed)}"})
        try:
            payload = json.loads(data)
        except json.JSONDecodeError:
            return json.dumps({"error": "data must be valid JSON"})

        resume = get_resume(session_id)
        if section == "contact":
            patch = {
                k: payload.get(k, resume.get(k, ""))
                for k in ("full_name", "email", "phone", "location", "linkedin")
            }
        elif section == "summary":
            patch = {"summary": payload.get("summary", payload.get("text", ""))}
        elif section == "skills":
            patch = {"skills": payload.get("skills", payload if isinstance(payload, list) else [])}
        else:
            existing = list(resume.get(section, []))
            if payload.get("action") == "append" and "item" in payload:
                existing.append(payload["item"])
                patch = {section: existing}
            elif payload.get("action") == "replace":
                patch = {section: payload.get("items", payload.get(section, []))}
            else:
                existing.append(payload)
                patch = {section: existing}

        updated = update_resume(session_id, patch)
        return json.dumps({"status": "ok", "section": section, "resume": updated}, indent=2)

    def tailor_resume_to_job(job_description: str) -> str:
        resume = get_resume(session_id)
        jd_lower = job_description.lower()
        common = [
            "python", "javascript", "react", "aws", "docker", "sql",
            "machine learning", "langchain", "fastapi", "leadership", "agile",
        ]
        matched = [s for s in common if s in jd_lower]
        missing = [s for s in matched if s.lower() not in " ".join(resume.get("skills", [])).lower()]
        return json.dumps(
            {"keywords_found": matched, "skills_to_highlight": missing[:8], "tip": "Mirror JD language in bullets."},
            indent=2,
        )

    def clear_resume() -> str:
        return json.dumps(reset_resume(session_id))

    return {
        "get_current_resume": get_current_resume,
        "update_resume_section": update_resume_section,
        "tailor_resume_to_job": tailor_resume_to_job,
        "clear_resume": clear_resume,
    }


RESUME_TOOL_SCHEMAS: list[dict] = [
    {
        "type": "function",
        "function": {
            "name": "get_current_resume",
            "description": "Return current resume JSON for this session.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_resume_section",
            "description": "Update contact, summary, skills, experience, education, projects, or certifications. data is JSON string.",
            "parameters": {
                "type": "object",
                "properties": {
                    "section": {"type": "string"},
                    "data": {"type": "string"},
                },
                "required": ["section", "data"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "tailor_resume_to_job",
            "description": "Analyze job description and suggest tailoring.",
            "parameters": {
                "type": "object",
                "properties": {"job_description": {"type": "string"}},
                "required": ["job_description"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "clear_resume",
            "description": "Reset resume to empty.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]


def run_resume_tool(session_id: str, name: str, args: dict[str, Any]) -> str:
    impls = build_resume_tool_impls(session_id)
    fn = impls.get(name)
    if not fn:
        return json.dumps({"error": f"Unknown tool: {name}"})
    return fn(**args)
