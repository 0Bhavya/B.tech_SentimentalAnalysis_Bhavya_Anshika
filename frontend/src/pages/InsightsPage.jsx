export default function InsightsPage({ analytics }) {
  return (
    <div className="space-y-4">
      <div className="card">
        <h2 className="text-xl font-semibold">Business Insights</h2>
        <p className="mt-2 text-slate-300">
          {analytics.total_reviews > 0
            ? `Out of ${analytics.total_reviews} reviews, ${analytics.positive_percentage}% are positive and ${analytics.negative_percentage}% are negative.`
            : "Upload a dataset to generate insights."}
        </p>
      </div>
      <div className="card">
        <h3 className="font-semibold">Hinglish Penetration</h3>
        <p className="mt-2 text-slate-300">
          Hinglish share in reviewed text: <span className="font-bold">{analytics.hinglish_percentage}%</span>
        </p>
      </div>
    </div>
  );
}
