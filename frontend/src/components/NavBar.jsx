import { NavLink } from "react-router-dom";

const links = [
  ["/", "Live Demo"],
  ["/dataset", "Dataset Explorer"],
  ["/comparison", "Model Dashboard"],
  ["/api", "API"],
  ["/about", "About"]
];

export default function NavBar() {
  return (
    <header className="sticky top-0 z-10 border-b border-slate-800 bg-slate-950/90 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3">
        <h1 className="font-semibold">Hinglish Multimodal Sentiment</h1>
        <nav className="flex gap-2">
          {links.map(([to, label]) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                `rounded px-3 py-1 text-sm ${isActive ? "bg-indigo-600 text-white" : "text-slate-300 hover:bg-slate-800"}`
              }
            >
              {label}
            </NavLink>
          ))}
        </nav>
      </div>
    </header>
  );
}
