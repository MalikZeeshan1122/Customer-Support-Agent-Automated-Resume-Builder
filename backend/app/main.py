import json

from starlette.applications import Starlette
from starlette.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse, PlainTextResponse, Response
from starlette.routing import Route

from app.agents.graph import run_agent
from app.config import settings
from app.services.resume_export import export_resume
from app.services.resume_store import get_resume


async def health(_: Request) -> JSONResponse:
    return JSONResponse(
        {
            "status": "ok",
            "llm_configured": settings.llm_available,
            "demo_mode": not settings.llm_available,
        }
    )


async def chat(request: Request) -> JSONResponse:
    try:
        req = await request.json()
    except json.JSONDecodeError:
        return JSONResponse({"detail": "Invalid JSON"}, status_code=400)

    message = (req.get("message") or "").strip()
    if not message:
        return JSONResponse({"detail": "Message cannot be empty"}, status_code=400)

    session_id = req.get("session_id") or "default"
    agent_hint = req.get("agent_hint") or "auto"
    history = req.get("history") or []

    reply, route, tools = run_agent(
        message=message,
        session_id=session_id,
        history=history,
        agent_hint=agent_hint,
    )

    resume = get_resume(session_id)
    has_resume_data = any(resume.get(k) for k in ("full_name", "summary", "skills", "experience"))

    return JSONResponse(
        {
            "reply": reply,
            "agent": route,
            "session_id": session_id,
            "resume": resume if route == "resume" or has_resume_data else None,
            "tool_calls": tools,
        }
    )


async def get_resume_api(request: Request) -> JSONResponse:
    session_id = request.path_params["session_id"]
    return JSONResponse(get_resume(session_id))


async def export_resume_api(request: Request) -> Response:
    try:
        req = await request.json()
    except json.JSONDecodeError:
        return JSONResponse({"detail": "Invalid JSON"}, status_code=400)

    session_id = req.get("session_id") or "default"
    fmt = req.get("format") or "html"
    try:
        body, media_type, filename = export_resume(session_id, fmt)
    except Exception as exc:
        return JSONResponse({"detail": str(exc)}, status_code=500)

    headers = {"Content-Disposition": f'attachment; filename="{filename}"'}
    if fmt == "html":
        return HTMLResponse(content=body, headers=headers)
    if fmt == "markdown":
        return PlainTextResponse(content=body, media_type=media_type, headers=headers)
    return Response(content=body, media_type=media_type, headers=headers)


routes = [
    Route("/api/health", health, methods=["GET"]),
    Route("/api/chat", chat, methods=["POST"]),
    Route("/api/resume/{session_id}", get_resume_api, methods=["GET"]),
    Route("/api/resume/export", export_resume_api, methods=["POST"]),
]

app = Starlette(routes=routes)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
