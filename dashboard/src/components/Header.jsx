import { Sun, Moon, Zap, RefreshCw } from "lucide-react";
import { useTheme } from "../ThemeContext";

export default function Header({ onRefresh }) {
  const { dark, toggle } = useTheme();
  return (
    <header className="sticky top-0 z-50 border-b" style={{ background: "var(--bg-card)", borderColor: "var(--border)" }}>
      <div className="max-w-[1400px] mx-auto px-6 h-14 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Zap size={20} className="text-indigo-500" />
          <span className="font-bold text-lg" style={{ color: "var(--text-primary)" }}>AI Lead Gen</span>
          <span className="text-xs px-2 py-0.5 rounded-full font-medium" style={{ background: "var(--accent-light)", color: "var(--accent)" }}>India</span>
        </div>
        <div className="flex items-center gap-3">
          <button onClick={onRefresh} className="p-2 rounded-lg hover:opacity-80 transition cursor-pointer" style={{ background: "var(--bg-secondary)" }} title="Refresh data">
            <RefreshCw size={16} style={{ color: "var(--text-secondary)" }} />
          </button>
          <button onClick={toggle} className="p-2 rounded-lg hover:opacity-80 transition cursor-pointer" style={{ background: "var(--bg-secondary)" }} title="Toggle theme">
            {dark ? <Sun size={16} style={{ color: "var(--text-secondary)" }} /> : <Moon size={16} style={{ color: "var(--text-secondary)" }} />}
          </button>
        </div>
      </div>
    </header>
  );
}
