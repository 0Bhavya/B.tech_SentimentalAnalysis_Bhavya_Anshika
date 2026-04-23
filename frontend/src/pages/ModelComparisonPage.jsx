import { useMemo } from "react";

const metrics = [
  { model: "MuRIL", accuracy: 0.86, f1: 0.85 },
  { model: "BERT", accuracy: 0.81, f1: 0.8 },
  { model: "mBERT", accuracy: 0.83, f1: 0.82 }
];

export default function ModelComparisonPage() {
  const rows = useMemo(() => metrics, []);
  return (
    <div className="space-y-4">
      <div className="card">
        <h2 className="text-xl font-semibold">Model Comparison Dashboard</h2>
        <p className="mt-1 text-sm text-slate-400">Research benchmark view for Hinglish sentiment classification.</p>
      </div>
      <div className="grid gap-3 md:grid-cols-3">
        {rows.map((m) => (
          <div key={m.model} className="card">
            <h3 className="font-medium">{m.model}</h3>
            <p className="mt-2 text-sm">Accuracy: {(m.accuracy * 100).toFixed(1)}%</p>
            <p className="text-sm">F1: {(m.f1 * 100).toFixed(1)}%</p>
            <div className="mt-3 h-2 rounded bg-slate-700">
              <div className="h-2 rounded bg-indigo-500" style={{ width: `${m.accuracy * 100}%` }} />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
