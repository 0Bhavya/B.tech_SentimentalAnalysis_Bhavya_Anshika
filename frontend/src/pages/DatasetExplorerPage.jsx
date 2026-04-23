import { useEffect, useState } from "react";
import { fetchDataset } from "../services/api";

export default function DatasetExplorerPage() {
  const [category, setCategory] = useState("");
  const [data, setData] = useState({ records: [], total: 0, page: 1, page_size: 8 });

  useEffect(() => {
    fetchDataset({ page: 1, pageSize: 8, category }).then(setData).catch(() => {});
  }, [category]);

  return (
    <div className="space-y-4">
      <div className="card flex items-center justify-between">
        <h2 className="text-xl font-semibold">Dataset Explorer</h2>
        <input
          className="rounded border border-slate-700 bg-slate-950 px-2 py-1"
          placeholder="Filter by category"
          value={category}
          onChange={(e) => setCategory(e.target.value)}
        />
      </div>
      <div className="grid gap-3 md:grid-cols-2">
        {data.records.map((r, idx) => (
          <div key={idx} className="card">
            <p className="text-sm text-slate-300">{r.review_text}</p>
            <p className="mt-2 text-xs uppercase text-indigo-300">{r.sentiment}</p>
            <p className="text-xs text-slate-400">{r.category}</p>
            {r.image_url && <img src={r.image_url} alt="sample" className="mt-2 h-32 w-full rounded object-cover" />}
          </div>
        ))}
      </div>
    </div>
  );
}
