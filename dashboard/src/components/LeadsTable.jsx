import { ChevronRight, Globe, MapPin } from "lucide-react";

function Badge({ category }) {
  return (
    <span style={{ background: `var(--badge-${category}-bg)`, color: `var(--badge-${category}-text)`, padding: "3px 10px", borderRadius: 99, fontSize: 11, fontWeight: 600 }}>
      {category?.toUpperCase() || "—"}
    </span>
  );
}

function SignalChip({ label }) {
  return (
    <span style={{ background: "var(--signal-bg)", color: "var(--signal-text)", padding: "2px 8px", borderRadius: 4, fontSize: 10, fontWeight: 600 }}>
      {label}
    </span>
  );
}

export default function LeadsTable({ leads, onSelect }) {
  return (
    <div className="rounded-xl border overflow-hidden" style={{ background: "var(--bg-card)", borderColor: "var(--border)" }}>
      <table className="w-full text-sm">
        <thead>
          <tr style={{ background: "var(--bg-secondary)", borderBottom: "1px solid var(--border)" }}>
            {["Company", "Industry", "Location", "Score", "Category", "Signals", ""].map(h => (
              <th key={h} className="text-left px-4 py-3 text-xs font-semibold uppercase tracking-wider" style={{ color: "var(--text-muted)" }}>{h}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {leads.map((lead, i) => {
            const signals = Object.entries(lead.signals || {}).filter(([, v]) => v).map(([k]) => k.replace("_", " "));
            return (
              <tr key={lead.id} onClick={() => onSelect(lead)}
                className="cursor-pointer transition-colors"
                onMouseEnter={e => e.currentTarget.style.background = "var(--hover-row)"}
                onMouseLeave={e => e.currentTarget.style.background = "transparent"}
                style={{ borderBottom: i < leads.length - 1 ? "1px solid var(--border)" : "none" }}>
                <td className="px-4 py-3">
                  <div className="font-medium" style={{ color: "var(--text-primary)" }}>{lead.name}</div>
                  {lead.website && (
                    <div className="flex items-center gap-1 mt-0.5">
                      <Globe size={11} style={{ color: "var(--text-muted)" }} />
                      <span className="text-xs" style={{ color: "var(--text-muted)" }}>{lead.website}</span>
                    </div>
                  )}
                </td>
                <td className="px-4 py-3" style={{ color: "var(--text-secondary)" }}>{lead.industry || "—"}</td>
                <td className="px-4 py-3">
                  <div className="flex items-center gap-1" style={{ color: "var(--text-secondary)" }}>
                    <MapPin size={12} /> <span className="text-xs">{lead.location || "—"}</span>
                  </div>
                </td>
                <td className="px-4 py-3">
                  <span className="text-lg font-bold" style={{ color: "var(--accent)" }}>{lead.score ?? "—"}</span>
                </td>
                <td className="px-4 py-3">
                  <Badge category={lead.category || "cold"} />
                </td>
                <td className="px-4 py-3">
                  <div className="flex flex-wrap gap-1">
                    {signals.length ? signals.map(s => <SignalChip key={s} label={s} />) : <span style={{ color: "var(--text-muted)" }} className="text-xs">—</span>}
                  </div>
                </td>
                <td className="px-4 py-3">
                  <ChevronRight size={16} style={{ color: "var(--text-muted)" }} />
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
      {leads.length === 0 && (
        <div className="text-center py-12" style={{ color: "var(--text-muted)" }}>No leads found</div>
      )}
    </div>
  );
}
