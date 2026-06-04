import type { AgentHint, ChatMessage, ChatResponse, HealthResponse } from "./types";

const API = "/api";

export async function fetchHealth(): Promise<HealthResponse> {
  const res = await fetch(`${API}/health`);
  if (!res.ok) throw new Error("Health check failed");
  return res.json();
}

export async function sendChat(
  message: string,
  sessionId: string,
  history: ChatMessage[],
  agentHint: AgentHint
): Promise<ChatResponse> {
  const res = await fetch(`${API}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message,
      session_id: sessionId,
      history: history.map((m) => ({ role: m.role, content: m.content })),
      agent_hint: agentHint,
    }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error((err as { detail?: string }).detail || "Chat request failed");
  }
  return res.json();
}

export async function exportResume(sessionId: string, format: "html" | "markdown" | "json"): Promise<Blob> {
  const res = await fetch(`${API}/resume/export`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId, format }),
  });
  if (!res.ok) throw new Error("Export failed");
  return res.blob();
}
