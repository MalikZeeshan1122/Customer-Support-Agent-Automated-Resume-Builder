export type AgentHint = "auto" | "support" | "resume";

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  agent?: string;
}

export interface ResumeData {
  full_name?: string;
  email?: string;
  phone?: string;
  location?: string;
  linkedin?: string;
  summary?: string;
  skills?: string[];
  experience?: Record<string, unknown>[];
  education?: Record<string, unknown>[];
  projects?: Record<string, unknown>[];
  certifications?: Record<string, unknown>[];
}

export interface ChatResponse {
  reply: string;
  agent: string;
  session_id: string;
  resume: ResumeData | null;
  tool_calls: string[];
}

export interface HealthResponse {
  status: string;
  llm_configured: boolean;
  demo_mode: boolean;
}
