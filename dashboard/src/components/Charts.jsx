import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend, RadialBarChart, RadialBar } from "recharts";

const CAT_COLORS = { hot: "#dc2626", warm: "#d97706", cold: "#64748b" };
const CAT_LABELS = { hot: "Hot", warm: "Warm", cold: "Cold" };

function Card({ title, children }) {
  return (
    <div className="rounded-xl border p-5" style={{ background: "var(--bg-card)", borderColor: "var(--border)" }}>
      <h3 className="text-xs font-semibold uppercase tracking-wider mb-4" style={{ color: "var(--text-muted)" }}>{title}</h3>
      {children}
    </div>
  );
}

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null;
  return (
    <div className="rounded-lg shadow-lg px-3 py-2 border text-xs" style={{ background: "var(--chart-tooltip-bg)", borderColor: "var(--border)", color: "var(--text-primary)" }}>
      <div className="font-semibold">{label || payload[0].name}</div>
      <div style={{ color: "var(--text-secondary)" }}>{payload[0].value} leads</div>
    </div>
  );
};

export function CategoryPie({ byCategory }) {
  const data = Object.entries(byCategory || {}).map(([name, value]) => ({ name: CAT_LABELS[name] || name, value, key: name }));
  const total = data.reduce((s, d) => s + d.value, 0);
  return (
    <Card title="Lead Funnel">
      <ResponsiveContainer width="100%" height={200}>
        <PieChart>
          <Pie data={data} dataKey="value" nameKey="name" cx="50%" cy="50%" innerRadius={50} outerRadius={80} strokeWidth={2} stroke="var(--bg-card)"
            label={({ name, value }) => `${name} (${total ? Math.round(value / total * 100) : 0}%)`} labelLine={{ stroke: "var(--text-muted)" }}>
            {data.map(({ key }) => <Cell key={key} fill={CAT_COLORS[key] || "#4f46e5"} />)}
          </Pie>
          <Tooltip content={<CustomTooltip />} />
        </PieChart>
      </ResponsiveContainer>
      {/* Legend */}
      <div className="flex justify-center gap-4 mt-2">
        {data.map(({ name, key }) => (
          <div key={key} className="flex items-center gap-1.5 text-xs" style={{ color: "var(--text-secondary)" }}>
            <div className="w-2.5 h-2.5 rounded-full" style={{ background: CAT_COLORS[key] }} />
            {name}
          </div>
        ))}
      </div>
    </Card>
  );
}

export function SignalsBar({ signals }) {
  const data = Object.entries(signals || {}).map(([name, value]) => ({
    name: name.replace("_", " ").replace(/^\w/, c => c.toUpperCase()),
    value,
    fill: value > 0 ? "#4f46e5" : "var(--border)",
  }));
  return (
    <Card title="Signal Breakdown">
      <ResponsiveContainer width="100%" height={200}>
        <BarChart data={data} barSize={32} layout="vertical">
          <CartesianGrid strokeDasharray="3 3" stroke="var(--chart-grid)" horizontal={false} />
          <XAxis type="number" tick={{ fill: "var(--text-muted)", fontSize: 11 }} axisLine={false} tickLine={false} />
          <YAxis type="category" dataKey="name" tick={{ fill: "var(--text-secondary)", fontSize: 11 }} axisLine={false} tickLine={false} width={80} />
          <Tooltip content={<CustomTooltip />} cursor={{ fill: "var(--hover-row)" }} />
          <Bar dataKey="value" radius={[0, 4, 4, 0]}>
            {data.map((entry, i) => <Cell key={i} fill={entry.value > 0 ? "#4f46e5" : "var(--border)"} />)}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </Card>
  );
}

export function ScoreHistogram({ distribution }) {
  const enriched = (distribution || []).map(d => ({
    ...d,
    fill: d.score >= 70 ? "#dc2626" : d.score >= 30 ? "#d97706" : "#64748b",
  }));
  return (
    <Card title="Score Distribution">
      <ResponsiveContainer width="100%" height={200}>
        <BarChart data={enriched} barSize={24}>
          <CartesianGrid strokeDasharray="3 3" stroke="var(--chart-grid)" />
          <XAxis dataKey="score" tick={{ fill: "var(--text-muted)", fontSize: 11 }} axisLine={false} tickLine={false} label={{ value: "Score", position: "bottom", offset: -5, fill: "var(--text-muted)", fontSize: 10 }} />
          <YAxis tick={{ fill: "var(--text-muted)", fontSize: 11 }} axisLine={false} tickLine={false} />
          <Tooltip content={<CustomTooltip />} cursor={{ fill: "var(--hover-row)" }} />
          <Bar dataKey="count" radius={[4, 4, 0, 0]}>
            {enriched.map((entry, i) => <Cell key={i} fill={entry.fill} />)}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </Card>
  );
}
