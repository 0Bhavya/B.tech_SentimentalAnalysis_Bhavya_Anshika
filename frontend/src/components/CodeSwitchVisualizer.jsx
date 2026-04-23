import { useEffect, useRef } from "react";
import * as d3 from "d3";

export default function CodeSwitchVisualizer({ tokenWeights = [] }) {
  const svgRef = useRef(null);

  useEffect(() => {
    const width = 780;
    const height = 110;
    const svg = d3.select(svgRef.current);
    svg.selectAll("*").remove();
    svg.attr("viewBox", `0 0 ${width} ${height}`);

    const spacing = 8;
    let x = 10;
    const y = 45;

    tokenWeights.forEach((t) => {
      const color = t.lang === "hi" ? "#f59e0b" : "#38bdf8";
      const w = Math.max(35, t.token.length * 10);
      svg
        .append("rect")
        .attr("x", x)
        .attr("y", y - 24)
        .attr("rx", 8)
        .attr("width", w)
        .attr("height", 32)
        .attr("fill", color)
        .attr("opacity", 0.2 + Math.min(0.8, t.importance || 0.2));
      svg
        .append("text")
        .attr("x", x + 6)
        .attr("y", y - 3)
        .attr("fill", "#e2e8f0")
        .attr("font-size", 12)
        .text(t.token);
      x += w + spacing;
    });
  }, [tokenWeights]);

  return (
    <div className="card">
      <h3 className="mb-2 font-medium">D3 Code-Switch Visualizer</h3>
      <p className="mb-3 text-xs text-slate-400">
        Hindi tokens are amber, English tokens are blue. Opacity scales with token importance.
      </p>
      <svg ref={svgRef} className="w-full rounded bg-slate-950" />
    </div>
  );
}
