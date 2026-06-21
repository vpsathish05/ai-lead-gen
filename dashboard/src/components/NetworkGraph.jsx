import { useRef, useEffect, useMemo } from "react";
import ForceGraph2D from "react-force-graph-2d";
import { useTheme } from "../ThemeContext";

const SIGNAL_COLORS = {
  hiring: "#6366f1",
  funding: "#10b981",
  expansion: "#f59e0b",
  seo_weakness: "#ef4444",
  running_ads: "#8b5cf6",
};

const CAT_COLORS = { hot: "#ef4444", warm: "#f59e0b", cold: "#64748b" };

export default function NetworkGraph({ leads }) {
  const { dark } = useTheme();
  const fgRef = useRef();

  const graphData = useMemo(() => {
    if (!leads || !leads.length) return { nodes: [], links: [] };

    const nodes = [];
    const links = [];
    const industries = new Set();

    // Industry nodes
    leads.forEach((lead) => {
      if (lead.industry && !industries.has(lead.industry)) {
        industries.add(lead.industry);
        nodes.push({ id: `ind_${lead.industry}`, label: lead.industry, type: "industry", size: 14 });
      }
    });

    // Signal nodes
    Object.keys(SIGNAL_COLORS).forEach((sig) => {
      nodes.push({ id: `sig_${sig}`, label: sig.replace("_", " "), type: "signal", size: 10 });
    });

    // Company nodes + links
    leads.forEach((lead) => {
      const compId = `comp_${lead.id}`;
      nodes.push({
        id: compId,
        label: lead.name?.length > 20 ? lead.name.slice(0, 20) + "..." : lead.name,
        type: "company",
        category: lead.category,
        score: lead.score,
        size: 4 + (lead.score || 0) / 10,
      });

      // Link to industry
      if (lead.industry) {
        links.push({ source: `ind_${lead.industry}`, target: compId, color: dark ? "#334155" : "#e2e8f0" });
      }

      // Link to active signals
      const sigs = lead.signals || {};
      Object.entries(sigs).forEach(([sig, active]) => {
        if (active) {
          links.push({ source: compId, target: `sig_${sig}`, color: SIGNAL_COLORS[sig] + "66" });
        }
      });
    });

    return { nodes, links };
  }, [leads, dark]);

  useEffect(() => {
    if (fgRef.current) {
      fgRef.current.d3Force("charge").strength(-80);
      fgRef.current.d3Force("link").distance(60);
    }
  }, [graphData]);

  const paintNode = (node, ctx) => {
    const size = node.size || 6;
    ctx.beginPath();

    if (node.type === "industry") {
      // Diamond for industry
      ctx.moveTo(node.x, node.y - size);
      ctx.lineTo(node.x + size, node.y);
      ctx.lineTo(node.x, node.y + size);
      ctx.lineTo(node.x - size, node.y);
      ctx.closePath();
      ctx.fillStyle = "#6366f1";
    } else if (node.type === "signal") {
      // Square for signal
      ctx.rect(node.x - size / 2, node.y - size / 2, size, size);
      ctx.fillStyle = SIGNAL_COLORS[node.label.replace(" ", "_")] || "#6366f1";
    } else {
      // Circle for company
      ctx.arc(node.x, node.y, size, 0, 2 * Math.PI);
      ctx.fillStyle = CAT_COLORS[node.category] || "#64748b";
    }

    ctx.fill();

    // Labels
    if (node.type !== "company" || node.score >= 30) {
      ctx.font = `${node.type === "company" ? 3 : 4}px Inter, sans-serif`;
      ctx.fillStyle = dark ? "#94a3b8" : "#475569";
      ctx.textAlign = "center";
      ctx.fillText(node.label, node.x, node.y + size + 5);
    }
  };

  return (
    <div className="rounded-xl border overflow-hidden" style={{ background: "var(--bg-card)", borderColor: "var(--border)" }}>
      <div className="px-5 pt-4 pb-2 flex items-center justify-between">
        <h3 className="text-xs font-semibold uppercase tracking-wider" style={{ color: "var(--text-muted)" }}>Signal Network</h3>
        <div className="flex gap-3">
          <span className="flex items-center gap-1 text-[10px]" style={{ color: "var(--text-muted)" }}>
            <span style={{ width: 8, height: 8, background: "#6366f1", display: "inline-block", transform: "rotate(45deg)" }}></span> Industry
          </span>
          <span className="flex items-center gap-1 text-[10px]" style={{ color: "var(--text-muted)" }}>
            <span style={{ width: 8, height: 8, background: "#ef4444", borderRadius: "50%", display: "inline-block" }}></span> HOT
          </span>
          <span className="flex items-center gap-1 text-[10px]" style={{ color: "var(--text-muted)" }}>
            <span style={{ width: 8, height: 8, background: "#f59e0b", borderRadius: "50%", display: "inline-block" }}></span> WARM
          </span>
          <span className="flex items-center gap-1 text-[10px]" style={{ color: "var(--text-muted)" }}>
            <span style={{ width: 8, height: 8, background: "#64748b", borderRadius: "50%", display: "inline-block" }}></span> COLD
          </span>
        </div>
      </div>
      <ForceGraph2D
        ref={fgRef}
        graphData={graphData}
        width={460}
        height={280}
        backgroundColor="transparent"
        nodeCanvasObject={paintNode}
        nodePointerAreaPaint={(node, color, ctx) => {
          ctx.beginPath();
          ctx.arc(node.x, node.y, node.size || 6, 0, 2 * Math.PI);
          ctx.fillStyle = color;
          ctx.fill();
        }}
        linkColor={(link) => link.color}
        linkWidth={0.5}
        cooldownTicks={50}
        enableZoomInteraction={false}
        enablePanInteraction={false}
      />
    </div>
  );
}
