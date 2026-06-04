import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";
import ReactMarkdown from "react-markdown";
import { exportResume, fetchHealth, sendChat } from "./api";
import {
  IconBot,
  IconFile,
  IconHeadset,
  IconRoute,
  IconSend,
  IconSparkles,
  IconUser,
} from "./icons";
import { ResumePreview } from "./ResumePreview";
import type { AgentHint, ChatMessage, ResumeData } from "./types";

const SESSION_KEY = "resumeflow_session_id";

function getSessionId(): string {
  let id = localStorage.getItem(SESSION_KEY);
  if (!id) {
    id = crypto.randomUUID();
    localStorage.setItem(SESSION_KEY, id);
  }
  return id;
}

const AGENTS: { id: AgentHint; label: string; desc: string; icon: ReactNode }[] = [
  { id: "auto", label: "Smart route", desc: "Auto-detect intent", icon: <IconRoute /> },
  { id: "support", label: "Support", desc: "Billing & help", icon: <IconHeadset /> },
  { id: "resume", label: "Resume", desc: "Build your CV", icon: <IconFile /> },
];

const STARTERS: Record<AgentHint, { title: string; text: string }[]> = {
  auto: [
    { title: "Refund help", text: "I need help with a refund on order RF-882491" },
    { title: "Build resume", text: "Help me build a resume — software engineer, 5 years experience" },
  ],
  support: [
    { title: "Refund policy", text: "What's your refund policy for annual plans?" },
    { title: "Open ticket", text: "Create a ticket: I can't log in after password reset" },
  ],
  resume: [
    { title: "Introduce yourself", text: "My name is Alex Chen. I'm a data scientist targeting ML engineer roles." },
    { title: "Add skills", text: "Add skills: Python, PyTorch, AWS, and SQL" },
  ],
};

function agentLabel(agent?: string) {
  if (agent === "support") return "Support Agent";
  if (agent === "resume") return "Resume Builder";
  return "Assistant";
}

export default function App() {
  const [sessionId] = useState(getSessionId);
  const [agentHint, setAgentHint] = useState<AgentHint>("auto");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [resume, setResume] = useState<ResumeData | null>(null);
  const [llmLive, setLlmLive] = useState<boolean | null>(null);
  const [mobileTab, setMobileTab] = useState<"chat" | "resume">("chat");
  const bottomRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    fetchHealth()
      .then((h) => setLlmLive(h.llm_configured))
      .catch(() => setLlmLive(false));
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 140)}px`;
  }, [input]);

  const handleSend = useCallback(async () => {
    const text = input.trim();
    if (!text || loading) return;

    setInput("");
    const userMsg: ChatMessage = { role: "user", content: text };
    setMessages((m) => [...m, userMsg]);
    setLoading(true);

    try {
      const res = await sendChat(text, sessionId, messages, agentHint);
      setMessages((m) => [
        ...m,
        { role: "assistant", content: res.reply, agent: res.agent },
      ]);
      if (res.resume) {
        setResume(res.resume);
        if (res.agent === "resume") setMobileTab("resume");
      }
    } catch (e) {
      setMessages((m) => [
        ...m,
        {
          role: "assistant",
          content: `Sorry, something went wrong. Is the API running on port 8000?\n\n_${e instanceof Error ? e.message : "Unknown error"}_`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  }, [input, loading, messages, sessionId, agentHint]);

  const handleExport = async (format: "html" | "markdown" | "json") => {
    try {
      const blob = await exportResume(sessionId, format);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `resume.${format === "json" ? "json" : format === "markdown" ? "md" : "html"}`;
      a.click();
      URL.revokeObjectURL(url);
    } catch {
      alert("Export failed. Add resume content first.");
    }
  };

  const statusLabel =
    llmLive === null ? "Connecting" : llmLive ? "AI Active" : "Demo mode";

  return (
    <div className="app-shell">
      <div className="ambient" aria-hidden />

      <header className="topbar">
        <div className="brand">
          <div className="brand-mark">
            <IconSparkles />
          </div>
          <div className="brand-copy">
            <h1>ResumeFlow</h1>
            <p>Support & Resume Studio</p>
          </div>
        </div>

        <div className={`status-badge ${llmLive ? "live" : llmLive === null ? "pending" : "demo"}`}>
          <span className="status-dot" />
          {statusLabel}
        </div>
      </header>

      <div className={`workspace ${mobileTab === "resume" ? "show-resume" : "show-chat"}`}>
        <main className="chat-column">
          <div className="agent-selector" role="tablist" aria-label="Choose agent">
            {AGENTS.map((a) => (
              <button
                key={a.id}
                type="button"
                role="tab"
                aria-selected={agentHint === a.id}
                className={`agent-chip ${agentHint === a.id ? "active" : ""} agent-${a.id}`}
                onClick={() => setAgentHint(a.id)}
              >
                <span className="agent-chip-icon">{a.icon}</span>
                <span className="agent-chip-text">
                  <span className="agent-chip-label">{a.label}</span>
                  <span className="agent-chip-desc">{a.desc}</span>
                </span>
              </button>
            ))}
          </div>

          <div className="messages-scroll">
            {messages.length === 0 && (
              <div className="hero-empty">
                <div className="hero-badge">Multi-agent · RAG · Tools</div>
                <h2>How can we help today?</h2>
                <p className="hero-sub">
                  One workspace for customer support and resume building. Pick a mode or let Smart route decide.
                </p>
                <div className="prompt-grid">
                  {STARTERS[agentHint].map((s) => (
                    <button
                      key={s.title}
                      type="button"
                      className="prompt-card"
                      onClick={() => setInput(s.text)}
                    >
                      <span className="prompt-card-title">{s.title}</span>
                      <span className="prompt-card-text">{s.text}</span>
                    </button>
                  ))}
                </div>
              </div>
            )}

            <div className="messages-list">
              {messages.map((m, i) => (
                <div
                  key={i}
                  className={`msg-row ${m.role}`}
                  style={{ animationDelay: `${Math.min(i * 40, 200)}ms` }}
                >
                  <div className={`msg-avatar ${m.role}`} aria-hidden>
                    {m.role === "user" ? <IconUser /> : <IconBot agent={m.agent} />}
                  </div>
                  <div className="msg-content">
                    <div className="msg-bubble">
                      {m.role === "assistant" ? (
                        <ReactMarkdown>{m.content}</ReactMarkdown>
                      ) : (
                        <p>{m.content}</p>
                      )}
                    </div>
                    {m.role === "assistant" && m.agent && (
                      <span className={`msg-agent-tag tag-${m.agent}`}>{agentLabel(m.agent)}</span>
                    )}
                  </div>
                </div>
              ))}

              {loading && (
                <div className="msg-row assistant">
                  <div className="msg-avatar assistant" aria-hidden>
                    <IconBot />
                  </div>
                  <div className="msg-content">
                    <div className="msg-bubble typing">
                      <span />
                      <span />
                      <span />
                    </div>
                  </div>
                </div>
              )}
              <div ref={bottomRef} />
            </div>
          </div>

          <form
            className="composer-bar"
            onSubmit={(e) => {
              e.preventDefault();
              handleSend();
            }}
          >
            <div className="composer-inner">
              <textarea
                ref={textareaRef}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !e.shiftKey) {
                    e.preventDefault();
                    handleSend();
                  }
                }}
                placeholder={
                  agentHint === "support"
                    ? "Ask about billing, orders, or account…"
                    : agentHint === "resume"
                      ? "Describe your experience or paste a job description…"
                      : "Message support or resume builder…"
                }
                rows={1}
                disabled={loading}
                aria-label="Message"
              />
              <button
                type="submit"
                className="send-btn"
                disabled={loading || !input.trim()}
                aria-label="Send message"
              >
                <IconSend />
              </button>
            </div>
            <p className="composer-hint">Enter to send · Shift+Enter for new line</p>
          </form>
        </main>

        <aside className="resume-column">
          <div className="resume-panel-header">
            <div>
              <h2>Resume</h2>
              <p>Live document</p>
            </div>
            <div className="export-group">
              {(["html", "markdown", "json"] as const).map((fmt) => (
                <button
                  key={fmt}
                  type="button"
                  className="export-btn"
                  onClick={() => handleExport(fmt)}
                >
                  {fmt === "markdown" ? "MD" : fmt.toUpperCase()}
                </button>
              ))}
            </div>
          </div>
          <div className="resume-panel-body">
            <ResumePreview resume={resume} />
          </div>
        </aside>
      </div>

      <nav className="mobile-nav" aria-label="Mobile navigation">
        <button
          type="button"
          className={mobileTab === "chat" ? "active" : ""}
          onClick={() => setMobileTab("chat")}
        >
          Chat
        </button>
        <button
          type="button"
          className={mobileTab === "resume" ? "active" : ""}
          onClick={() => setMobileTab("resume")}
        >
          Resume
          {resume?.full_name ? <span className="nav-dot" /> : null}
        </button>
      </nav>
    </div>
  );
}
