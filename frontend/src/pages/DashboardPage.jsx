import ChartsPanel from "../components/ChartsPanel";
import MetricCard from "../components/MetricCard";
import ReviewsTable from "../components/ReviewsTable";

export default function DashboardPage({ analytics, loading, error }) {
  if (loading) {
    return <div className="card">Loading analytics...</div>;
  }
  if (error) {
    return <div className="card text-red-300">{error}</div>;
  }

  return (
    <div className="space-y-4">
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        <MetricCard label="Total Reviews" value={analytics.total_reviews} accent="text-indigo-300" />
        <MetricCard label="Positive %" value={`${analytics.positive_percentage}%`} accent="text-green-300" />
        <MetricCard label="Negative %" value={`${analytics.negative_percentage}%`} accent="text-red-300" />
        <MetricCard label="Neutral %" value={`${analytics.neutral_percentage}%`} accent="text-slate-300" />
      </div>
      <ChartsPanel analytics={analytics} />
      <ReviewsTable rows={analytics.rows || []} />
    </div>
  );
}
