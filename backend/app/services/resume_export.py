import json
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.config import TEMPLATES_DIR
from app.services.resume_store import get_resume

_env = Environment(
    loader=FileSystemLoader(str(TEMPLATES_DIR)),
    autoescape=select_autoescape(["html", "xml"]),
)


def render_html(resume: dict[str, Any]) -> str:
    template = _env.get_template("resume.html")
    return template.render(resume=resume)


def render_markdown(resume: dict[str, Any]) -> str:
    lines = []
    if resume.get("full_name"):
        lines.append(f"# {resume['full_name']}")
    contact = " | ".join(
        filter(
            None,
            [resume.get("email"), resume.get("phone"), resume.get("location"), resume.get("linkedin")],
        )
    )
    if contact:
        lines.append(contact)
    if resume.get("summary"):
        lines.extend(["", "## Summary", resume["summary"]])
    if resume.get("skills"):
        lines.extend(["", "## Skills", ", ".join(resume["skills"])])
    for section, title in (
        ("experience", "Experience"),
        ("education", "Education"),
        ("projects", "Projects"),
        ("certifications", "Certifications"),
    ):
        items = resume.get(section) or []
        if not items:
            continue
        lines.append(f"\n## {title}")
        for item in items:
            if isinstance(item, dict):
                header = item.get("title") or item.get("role") or item.get("name") or item.get("degree", "")
                sub = item.get("company") or item.get("school") or item.get("issuer", "")
                dates = item.get("dates") or item.get("period", "")
                lines.append(f"\n### {header}" + (f" — {sub}" if sub else "") + (f" ({dates})" if dates else ""))
                for bullet in item.get("bullets") or item.get("description", "").split("\n"):
                    if bullet.strip():
                        lines.append(f"- {bullet.strip()}")
            else:
                lines.append(f"- {item}")
    return "\n".join(lines) + "\n"


def export_resume(session_id: str, fmt: str) -> tuple[str, str, str]:
    resume = get_resume(session_id)
    if fmt == "json":
        return json.dumps(resume, indent=2), "application/json", "resume.json"
    if fmt == "markdown":
        body = render_markdown(resume)
        return body, "text/markdown", "resume.md"
    body = render_html(resume)
    return body, "text/html", "resume.html"
