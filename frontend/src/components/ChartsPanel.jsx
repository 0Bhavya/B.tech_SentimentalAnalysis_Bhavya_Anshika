import { useEffect, useState } from "react";

const COLORS = {
  POSITIVE: "#22c55e",
  NEGATIVE: "#ef4444",
  NEUTRAL: "#94a3b8"
};

export default function ChartsPanel({ analytics }) {
  const [recharts, setRecharts] = useState(null);

  useEffect(() => {
    let mounted = true;
    const moduleName = "re" + "charts";
    import(moduleName)
      .then((mod) => {
        if (mounted) setRecharts(mod);
      })
      .catch(() => {
        if (mounted) setRecharts(null);
      });
    return () => {
      mounted = false;
    };
  }, []);

  const sentimentData = [
    { name: "Positive", value: analytics.positive_percentage, key: "POSITIVE" },
    { name: "Negative", value: analytics.negative_percentage, key: "NEGATIVE" },
    { name: "Neutral", value: analytics.neutral_percentage, key: "NEUTRAL" }
  ];

  const languageData = [
    { name: "Hinglish", percentage: analytics.hinglish_percentage },
    { name: "Other", percentage: Math.max(0, 100 - analytics.hinglish_percentage) }
  ];

  if (!recharts) {
    return (
      <div className="grid gap-4 lg:grid-cols-2">
        <div className="card">
          <h3 className="mb-3 font-semibold">Sentiment Distribution</h3>
          <div className="space-y-2 text-sm">
            {sentimentData.map((item) => (
              <div key={item.name}>
                <div className="mb-1 flex justify-between">
                  <span>{item.name}</span>
                  <span>{item.value}%</span>
                </div>
                <div className="h-2 rounded bg-slate-800">
                  <div className="h-2 rounded" style={{ width: `${item.value}%`, backgroundColor: COLORS[item.key] }} />
                </div>
              </div>
            ))}
          </div>
        </div>
        <div className="card">
          <h3 className="mb-3 font-semibold">Language Mix</h3>
          <div className="space-y-2 text-sm">
            {languageData.map((item) => (
              <div key={item.name}>
                <div className="mb-1 flex justify-between">
                  <span>{item.name}</span>
                  <span>{item.percentage}%</span>
                </div>
                <div className="h-2 rounded bg-slate-800">
                  <div className="h-2 rounded bg-indigo-500" style={{ width: `${item.percentage}%` }} />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  const { Bar, BarChart, Cell, Legend, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } = recharts;

  return (
    <div className="grid gap-4 lg:grid-cols-2">
      <div className="card h-80">
        <h3 className="mb-3 font-semibold">Sentiment Distribution</h3>
        <ResponsiveContainer width="100%" height="90%">
          <PieChart>
            <Pie data={sentimentData} dataKey="value" nameKey="name" outerRadius={95}>
              {sentimentData.map((entry) => (
                <Cell key={entry.name} fill={COLORS[entry.key]} />
              ))}
            </Pie>
            <Tooltip />
            <Legend />
          </PieChart>
        </ResponsiveContainer>
      </div>

      <div className="card h-80">
        <h3 className="mb-3 font-semibold">Language Mix</h3>
        <ResponsiveContainer width="100%" height="90%">
          <BarChart data={languageData}>
            <XAxis dataKey="name" stroke="#cbd5e1" />
            <YAxis stroke="#cbd5e1" />
            <Tooltip />
            <Bar dataKey="percentage" fill="#6366f1" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
