import { useEffect, useState } from "react";
import { getStats, getLeads } from "./api";
import { useTheme } from "./ThemeContext";
import Header from "./components/Header";
import StatsBar from "./components/StatsBar";
import { CategoryPie, SignalsBar, ScoreHistogram } from "./components/Charts";
import NetworkGraph from "./components/NetworkGraph";
import LeadsTable from "./components/LeadsTable";
import LeadDetail from "./components/LeadDetail";
import { Search } from "lucide-react";

const FILTERS = ["all", "hot", "warm", "cold"];

export default function App() {
  const [stats, setStats] = useState(null);
  const [leads, setLeads] = useState([]);
  const [filter, setFilter] = useState("all");
  const [search, setSearch] = useState("");
  const [selected, setSelected] = useState(null);

  const load = async () => {
    const [s, l] = await Promise.all([
      getStats(),
      getLeads({ category: filter === "all" ? undefined : filter, limit: 100 }),
    ]);
    setStats(s);
    setLeads(l);
  };

  useEffect(() => { load(); }, [filter]);

  const visible = search
    ? leads.filter(l => l.name.toLowerCase().includes(search.toLowerCase()) || (l.industry || "").toLowerCase().includes(search.toLowerCase()))
    : leads;

  return (
    <div className="min-h-screen" style={{ background: "var(--bg-primary)" }}>
      <Header onRefresh={load} />

      <main className="max-w-[1400px] mx-auto px-6 py-6">
        {/* Insights header */}
        <div className="mb-6">
          <h1 className="text-xl font-bold" style={{ color: "var(--text-primary)" }}>Lead Pipeline</h1>
          <p className="text-sm mt-1" style={{ color: "var(--text-muted)" }}>Real-time overview of your AI-discovered leads across India</p>
        </div>

        <StatsBar stats={stats} />

        {/* Charts row */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 mb-6">
          <CategoryPie byCategory={stats?.by_category} />
          <SignalsBar signals={stats?.signals} />
          <ScoreHistogram distribution={stats?.score_distribution} />
        </div>

        {/* Network graph */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 mb-6">
          <NetworkGraph leads={leads} />
          <div className="rounded-xl border p-5" style={{ background: "var(--bg-card)", borderColor: "var(--border)" }}>
            <h3 className="text-xs font-semibold uppercase tracking-wider mb-4" style={{ color: "var(--text-muted)" }}>Pipeline Funnel</h3>
            <div className="space-y-3">
              {[
                { label: "Discovered", value: stats?.total_companies || 0, color: "#6366f1", width: "100%" },
                { label: "With Website", value: leads.filter(l => l.website).length, color: "#0891b2", width: `${stats?.total_companies ? (leads.filter(l => l.website).length / stats.total_companies * 100) : 0}%` },
                { label: "Qualified (WARM+HOT)", value: (stats?.by_category?.warm || 0) + (stats?.by_category?.hot || 0), color: "#f59e0b", width: `${stats?.total_companies ? (((stats?.by_category?.warm || 0) + (stats?.by_category?.hot || 0)) / stats.total_companies * 100) : 0}%` },
                { label: "Hot Leads", value: stats?.by_category?.hot || 0, color: "#ef4444", width: `${stats?.total_companies ? ((stats?.by_category?.hot || 0) / stats.total_companies * 100) : 0}%` },
              ].map(({ label, value, color, width }) => (
                <div key={label}>
                  <div className="flex justify-between mb-1">
                    <span className="text-xs font-medium" style={{ color: "var(--text-secondary)" }}>{label}</span>
                    <span className="text-xs font-bold" style={{ color }}>{value}</span>
                  </div>
                  <div className="h-2 rounded-full overflow-hidden" style={{ background: "var(--border)" }}>
                    <div className="h-full rounded-full transition-all" style={{ width: width || "0%", background: color, minWidth: value > 0 ? "4px" : "0" }}></div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Table controls */}
        <div className="flex flex-wrap items-center gap-3 mb-4">
          <div className="flex items-center gap-1 p-1 rounded-lg border" style={{ background: "var(--bg-secondary)", borderColor: "var(--border)" }}>
            {FILTERS.map(f => (
              <button key={f} onClick={() => setFilter(f)}
                className="px-4 py-1.5 rounded-md text-xs font-semibold transition-all cursor-pointer"
                style={{
                  background: filter === f ? "var(--accent)" : "transparent",
                  color: filter === f ? "#ffffff" : "var(--text-secondary)",
                }}>
                {f.toUpperCase()}
              </button>
            ))}
          </div>
          <div className="ml-auto relative">
            <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2" style={{ color: "var(--text-muted)" }} />
            <input value={search} onChange={e => setSearch(e.target.value)}
              placeholder="Search company or industry…"
              className="pl-9 pr-4 py-2 rounded-lg text-sm border outline-none transition-all"
              style={{ background: "var(--bg-secondary)", borderColor: "var(--border)", color: "var(--text-primary)", width: 260 }} />
          </div>
        </div>

        <LeadsTable leads={visible} onSelect={setSelected} />
      </main>

      {selected && <LeadDetail lead={selected} onClose={() => setSelected(null)} />}
    </div>
  );
}
