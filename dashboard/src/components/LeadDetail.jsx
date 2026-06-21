import { useState } from "react";
import { X, Globe, MapPin, Building, ExternalLink, CheckCircle, Calendar, VolumeX, XCircle } from "lucide-react";
import { postFeedback } from "../api";

const OUTCOMES = [
  { value: "won", label: "Won", icon: CheckCircle, color: "#16a34a" },
  { value: "meeting_booked", label: "Meeting Booked", icon: Calendar, color: "#2563eb" },
  { value: "no_reply", label: "No Reply", icon: VolumeX, color: "#d97706" },
  { value: "lost", label: "Lost", icon: XCircle, color: "#dc2626" },
];

export default function LeadDetail({ lead, onClose }) {
  const [saved, setSaved] = useState(null);
  if (!lead) return null;
  const signals = Object.entries(lead.signals || {}).filter(([, v]) => v).map(([k]) => k.replace("_", " "));
  const scoreColor = lead.score >= 70 ? "#dc2626" : lead.score >= 30 ? "#d97706" : "#64748b";

  const handleFeedback = async (outcome) => {
    await postFeedback(lead.id, outcome);
    setSaved(outcome);
  };

  return (
    <div className="fixed inset-0 z-50 flex justify-end">
      <div className="absolute inset-0 bg-black/20 backdrop-blur-sm" onClick={onClose} />
      <div className="relative w-full max-w-md h-full overflow-y-auto shadow-2xl border-l" style={{ background: "var(--bg-primary)", borderColor: "var(--border)" }}>
        <div className="sticky top-0 px-6 py-4 flex items-center justify-between border-b" style={{ background: "var(--bg-primary)", borderColor: "var(--border)" }}>
          <h2 className="font-bold text-base" style={{ color: "var(--text-primary)" }}>Lead Details</h2>
          <button onClick={onClose} className="p-1.5 rounded-lg hover:opacity-70 cursor-pointer" style={{ background: "var(--bg-secondary)" }}>
            <X size={16} style={{ color: "var(--text-secondary)" }} />
          </button>
        </div>

        <div className="p-6 space-y-5">
          <div>
            <h3 className="text-lg font-bold" style={{ color: "var(--text-primary)" }}>{lead.name}</h3>
            <div className="flex flex-wrap gap-3 mt-2 text-xs" style={{ color: "var(--text-secondary)" }}>
              {lead.industry && <span className="flex items-center gap-1"><Building size={12} />{lead.industry}</span>}
              {lead.location && <span className="flex items-center gap-1"><MapPin size={12} />{lead.location}</span>}
            </div>
            {lead.website && (
              <a href={`https://${lead.website}`} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 mt-2 text-xs font-medium text-indigo-600 hover:underline">
                <Globe size={12} />{lead.website}<ExternalLink size={10} />
              </a>
            )}
          </div>

          {/* Score card */}
          <div className="rounded-xl p-5 text-center border" style={{ borderColor: "var(--border)", background: "var(--bg-secondary)" }}>
            <div className="text-xs font-semibold uppercase tracking-wider mb-1" style={{ color: "var(--text-muted)" }}>Lead Score</div>
            <div className="text-5xl font-black" style={{ color: scoreColor }}>{lead.score ?? "—"}</div>
            <div className="mt-1 text-sm font-semibold" style={{ color: scoreColor }}>{lead.category?.toUpperCase()}</div>
            <div className="mt-3 h-2 rounded-full overflow-hidden" style={{ background: "var(--border)" }}>
              <div className="h-full rounded-full transition-all" style={{ width: `${lead.score || 0}%`, background: scoreColor }} />
            </div>
          </div>

          {/* AI Summary */}
          {lead.ai_summary && (
            <div className="rounded-xl p-4 border" style={{ borderColor: "var(--border)", background: "var(--bg-secondary)" }}>
              <div className="text-xs font-semibold uppercase tracking-wider mb-2" style={{ color: "var(--text-muted)" }}>AI Insight</div>
              <p className="text-sm leading-relaxed" style={{ color: "var(--text-secondary)" }}>{lead.ai_summary}</p>
            </div>
          )}

          {/* Signals with Evidence */}
          <div className="rounded-xl p-4 border" style={{ borderColor: "var(--border)", background: "var(--bg-secondary)" }}>
            <div className="text-xs font-semibold uppercase tracking-wider mb-3" style={{ color: "var(--text-muted)" }}>Signal Breakdown</div>
            <div className="space-y-3">
              {(lead.signal_details && lead.signal_details.length > 0)
                ? lead.signal_details.map((sd) => (
                  <div key={sd.signal} className="rounded-lg p-3 border" style={{ borderColor: "var(--border)", background: "var(--bg-card)" }}>
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-xs font-semibold" style={{ color: sd.triggered ? "var(--accent)" : "var(--text-muted)" }}>
                        {sd.triggered ? "✓" : "✗"} {sd.signal.replace("_", " ").toUpperCase()}
                      </span>
                      <span className="text-xs font-bold" style={{ color: sd.triggered ? "#16a34a" : "var(--text-muted)" }}>
                        {sd.triggered ? `+${sd.score_contribution}` : "+0"}
                      </span>
                    </div>
                    <p className="text-xs leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                      {sd.evidence || "No data"}
                    </p>
                    {sd.source_url && (
                      <a href={sd.source_url} target="_blank" rel="noreferrer" className="text-[10px] mt-1 inline-block text-indigo-500 hover:underline">
                        View source →
                      </a>
                    )}
                  </div>
                ))
                : signals.length ? (
                  <div className="flex flex-wrap gap-2">
                    {signals.map(s => (
                      <span key={s} style={{ background: "var(--signal-bg)", color: "var(--signal-text)", padding: "4px 12px", borderRadius: 6, fontSize: 12, fontWeight: 600 }}>{s}</span>
                    ))}
                  </div>
                ) : <span className="text-sm" style={{ color: "var(--text-muted)" }}>No signals detected yet</span>
              }
            </div>
          </div>

          {/* Feedback */}
          <div className="rounded-xl p-4 border" style={{ borderColor: "var(--border)", background: "var(--bg-secondary)" }}>
            <div className="text-xs font-semibold uppercase tracking-wider mb-3" style={{ color: "var(--text-muted)" }}>Record Outcome</div>
            <div className="grid grid-cols-2 gap-2">
              {OUTCOMES.map(({ value, label, icon: Icon, color }) => (
                <button key={value} onClick={() => handleFeedback(value)}
                  className="flex items-center justify-center gap-2 px-3 py-2.5 rounded-lg text-xs font-semibold border transition-all cursor-pointer hover:scale-[1.02]"
                  style={{
                    background: saved === value ? color : "var(--bg-card)",
                    color: saved === value ? "#fff" : "var(--text-primary)",
                    borderColor: saved === value ? color : "var(--border)",
                  }}>
                  <Icon size={14} /> {label}
                </button>
              ))}
            </div>
            {saved && <div className="text-center text-xs font-medium mt-3" style={{ color: "#16a34a" }}>Outcome recorded</div>}
          </div>
        </div>
      </div>
    </div>
  );
}
