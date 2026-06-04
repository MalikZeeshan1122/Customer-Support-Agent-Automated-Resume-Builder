from copy import deepcopy
from typing import Any

_sessions: dict[str, dict[str, Any]] = {}


def empty_resume() -> dict[str, Any]:
    return {
        "full_name": "",
        "email": "",
        "phone": "",
        "location": "",
        "linkedin": "",
        "summary": "",
        "skills": [],
        "experience": [],
        "education": [],
        "projects": [],
        "certifications": [],
    }


def get_resume(session_id: str) -> dict[str, Any]:
    if session_id not in _sessions:
        _sessions[session_id] = empty_resume()
    return _sessions[session_id]


def update_resume(session_id: str, patch: dict[str, Any]) -> dict[str, Any]:
    resume = get_resume(session_id)
    for key, value in patch.items():
        if value is None:
            continue
        resume[key] = value
    return deepcopy(resume)


def reset_resume(session_id: str) -> dict[str, Any]:
    _sessions[session_id] = empty_resume()
    return deepcopy(_sessions[session_id])
