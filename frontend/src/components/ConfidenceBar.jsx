export default function ConfidenceBar({ confidence = 0 }) {
  const pct = Math.round((confidence || 0) * 100);
  return (
    <div className="card">
      <div className="mb-2 flex items-center justify-between">
        <span className="text-sm text-slate-300">Confidence</span>
        <span className="text-sm font-semibold">{pct}%</span>
      </div>
      <div className="h-3 w-full overflow-hidden rounded-full bg-slate-800">
        <div className="h-full bg-emerald-500" style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}
