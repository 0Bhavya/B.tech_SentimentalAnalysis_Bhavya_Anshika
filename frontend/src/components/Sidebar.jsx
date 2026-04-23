const MENU_ITEMS = [
  { key: "dashboard", label: "Dashboard" },
  { key: "upload", label: "Upload Dataset" },
  { key: "insights", label: "Insights" },
  { key: "model", label: "Model Info" }
];

export default function Sidebar({ activePage, onChange }) {
  return (
    <aside className="w-64 border-r border-slate-800 bg-slate-950/80 p-4">
      <h2 className="mb-1 text-lg font-bold text-white">Hinglytics AI</h2>
      <p className="mb-5 text-xs text-slate-400">Review Intelligence Platform</p>
      <nav className="space-y-2">
        {MENU_ITEMS.map((item) => (
          <button
            key={item.key}
            onClick={() => onChange(item.key)}
            className={`w-full rounded-lg px-3 py-2 text-left text-sm transition ${
              activePage === item.key
                ? "bg-indigo-600 text-white"
                : "text-slate-300 hover:bg-slate-800"
            }`}
          >
            {item.label}
          </button>
        ))}
      </nav>
    </aside>
  );
}
