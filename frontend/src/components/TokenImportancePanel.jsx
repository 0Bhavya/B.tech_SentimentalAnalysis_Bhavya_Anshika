export default function TokenImportancePanel({ tokenWeights = [] }) {
  return (
    <div className="card">
      <h3 className="mb-3 font-medium">Token Explainability</h3>
      <div className="flex flex-wrap gap-2">
        {tokenWeights.map((tw, idx) => {
          const intensity = Math.min(1, (tw.importance || 0) + 0.1);
          return (
            <span
              key={`${tw.token}-${idx}`}
              className="rounded px-2 py-1 text-sm"
              style={{ backgroundColor: `rgba(99, 102, 241, ${intensity})` }}
            >
              {tw.token}
            </span>
          );
        })}
      </div>
    </div>
  );
}
