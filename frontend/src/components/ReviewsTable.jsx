function badgeColor(sentiment) {
  if (sentiment === "POSITIVE") return "bg-green-600/25 text-green-300";
  if (sentiment === "NEGATIVE") return "bg-red-600/25 text-red-300";
  return "bg-slate-600/30 text-slate-300";
}

export default function ReviewsTable({ rows = [] }) {
  return (
    <div className="card">
      <h3 className="mb-3 font-semibold">Recent Reviews</h3>
      <div className="overflow-auto">
        <table className="min-w-full text-sm">
          <thead className="text-left text-slate-400">
            <tr>
              <th className="px-3 py-2">Review</th>
              <th className="px-3 py-2">Sentiment</th>
              <th className="px-3 py-2">Confidence</th>
            </tr>
          </thead>
          <tbody>
            {rows.length === 0 ? (
              <tr>
                <td className="px-3 py-3 text-slate-500" colSpan={3}>
                  Upload a dataset to see analyzed reviews.
                </td>
              </tr>
            ) : (
              rows.slice(0, 25).map((row, idx) => (
                <tr key={`${idx}-${row.review}`} className="border-t border-slate-800">
                  <td className="px-3 py-2 text-slate-200">{row.review}</td>
                  <td className="px-3 py-2">
                    <span className={`rounded-full px-2 py-1 text-xs font-semibold ${badgeColor(row.sentiment)}`}>
                      {row.sentiment}
                    </span>
                  </td>
                  <td className="px-3 py-2 text-slate-300">{Number(row.confidence).toFixed(3)}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
