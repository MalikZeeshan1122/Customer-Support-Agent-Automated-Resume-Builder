import type { CSSProperties } from "react";
import type { ResumeData } from "./types";

interface Props {
  resume: ResumeData | null;
}

function completeness(resume: ResumeData): number {
  let score = 0;
  if (resume.full_name) score += 25;
  if (resume.email || resume.phone) score += 15;
  if (resume.summary) score += 20;
  if (resume.skills?.length) score += 20;
  if (resume.experience?.length) score += 20;
  return Math.min(100, score);
}

export function ResumePreview({ resume }: Props) {
  if (!resume) {
    return (
      <div className="resume-empty-state">
        <div className="resume-empty-icon" aria-hidden>
          <svg width="32" height="32" viewBox="0 0 24 24" fill="none">
            <path
              d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8l-6-6z"
              stroke="currentColor"
              strokeWidth="1.25"
            />
            <path d="M14 2v6h6" stroke="currentColor" strokeWidth="1.25" />
          </svg>
        </div>
        <h3>Live resume canvas</h3>
        <p>Chat with the Resume Builder and your document updates here in real time.</p>
      </div>
    );
  }

  const hasContent =
    resume.full_name ||
    resume.summary ||
    (resume.skills && resume.skills.length > 0) ||
    (resume.experience && resume.experience.length > 0);

  const pct = completeness(resume);

  if (!hasContent) {
    return (
      <div className="resume-empty-state">
        <div className="resume-progress-ring" style={{ "--pct": `${pct}%` } as CSSProperties}>
          <span>{pct}%</span>
        </div>
        <h3>Almost there</h3>
        <p>Share your name, target role, and one role you held — we’ll structure it for you.</p>
      </div>
    );
  }

  return (
    <div className="resume-doc-wrap">
      <div className="resume-doc-toolbar">
        <span className="resume-doc-label">Preview</span>
        <div className="resume-progress-bar" role="progressbar" aria-valuenow={pct} aria-valuemin={0} aria-valuemax={100}>
          <div className="resume-progress-fill" style={{ width: `${pct}%` }} />
        </div>
        <span className="resume-progress-text">{pct}% complete</span>
      </div>
      <article className="resume-doc">
        <header className="resume-doc-header">
          <h2>{resume.full_name || "Your Name"}</h2>
          {(resume.email || resume.phone || resume.location) && (
            <p className="resume-contact">
              {[resume.email, resume.phone, resume.location].filter(Boolean).join(" · ")}
            </p>
          )}
          {resume.linkedin && <p className="resume-link">{resume.linkedin}</p>}
        </header>

        {resume.summary && (
          <section>
            <h3>Summary</h3>
            <p className="resume-summary-text">{resume.summary}</p>
          </section>
        )}

        {resume.skills && resume.skills.length > 0 && (
          <section>
            <h3>Skills</h3>
            <div className="skill-tags">
              {resume.skills.map((s) => (
                <span key={s}>{s}</span>
              ))}
            </div>
          </section>
        )}

        {resume.experience && resume.experience.length > 0 && (
          <section>
            <h3>Experience</h3>
            {resume.experience.map((exp, i) => (
              <div key={i} className="resume-entry">
                <div className="resume-entry-title">
                  <strong>{String(exp.title || exp.role || "Role")}</strong>
                  {exp.company ? <em>{String(exp.company)}</em> : null}
                </div>
                {Boolean(exp.dates || exp.period) && (
                  <span className="resume-entry-dates">{String(exp.dates ?? exp.period)}</span>
                )}
              </div>
            ))}
          </section>
        )}

        {resume.education && resume.education.length > 0 && (
          <section>
            <h3>Education</h3>
            {resume.education.map((ed, i) => (
              <div key={i} className="resume-entry">
                <strong>{String(ed.degree || ed.school || "Education")}</strong>
              </div>
            ))}
          </section>
        )}
      </article>
    </div>
  );
}
