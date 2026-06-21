import { Users, Flame, Thermometer, Snowflake, Filter } from "lucide-react";

const cards = [
  { key: "total", label: "Discovered", icon: Users, color: "#4f46e5" },
  { key: "hot", label: "Hot Leads", icon: Flame, color: "#dc2626" },
  { key: "warm", label: "Warm Leads", icon: Thermometer, color: "#d97706" },
  { key: "cold", label: "Cold Leads", icon: Snowflake, color: "#64748b" },
];

export default function StatsBar({ stats }) {
  if (!stats) return null;
  const values = { total: stats.total_companies, hot: stats.by_category?.hot || 0, warm: stats.by_category?.warm || 0, cold: stats.by_category?.cold || 0 };
  const qualified = values.hot + values.warm;

  return (
    <div className="grid grid-cols-2 lg:grid-cols-5 gap-4 mb-6">
      {cards.map(({ key, label, icon: Icon, color }) => (
        <div key={key} className="rounded-xl p-4 border transition-all hover:shadow-md" style={{ background: "var(--bg-card)", borderColor: "var(--border)" }}>
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-medium uppercase tracking-wide" style={{ color: "var(--text-muted)" }}>{label}</span>
            <Icon size={16} style={{ color }} />
          </div>
          <div className="text-2xl font-bold" style={{ color: "var(--text-primary)" }}>{values[key]}</div>
        </div>
      ))}
      <div className="rounded-xl p-4 border transition-all hover:shadow-md" style={{ background: "var(--bg-card)", borderColor: "var(--border)" }}>
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs font-medium uppercase tracking-wide" style={{ color: "var(--text-muted)" }}>Qualified</span>
          <Filter size={16} style={{ color: "#10b981" }} />
        </div>
        <div className="text-2xl font-bold" style={{ color: "#10b981" }}>{qualified}</div>
        <div className="text-xs mt-1" style={{ color: "var(--text-muted)" }}>HOT + WARM</div>
      </div>
    </div>
  );
}
