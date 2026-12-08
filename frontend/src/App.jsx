import { NavLink, Route, Routes, Link, useLocation } from "react-router-dom";
import Dashboard from "./pages/Dashboard.jsx"; import Inventory from "./pages/Inventory.jsx"; import Detail from "./pages/Detail.jsx";
import Runs from "./pages/Runs.jsx"; import Alerts from "./pages/Alerts.jsx"; import Logs from "./pages/Logs.jsx";
import Docs from "./pages/Docs.jsx"; import Config from "./pages/Config.jsx";

const ICONS = {
  dashboard: "M3 3h7v7H3zM14 3h7v7h-7zM14 14h7v7h-7zM3 14h7v7H3z",
  pipelines: "M4 6h16M4 12h16M4 18h10",
  runs: "M12 7v5l3 2M21 12a9 9 0 11-18 0 9 9 0 0118 0z",
  alerts: "M18 8a6 6 0 10-12 0c0 7-3 9-3 9h18s-3-2-3-9M13.7 21a2 2 0 01-3.4 0",
  logs: "M4 17l6-6-6-6M12 19h8",
  docs: "M4 19.5A2.5 2.5 0 016.5 17H20V3H6.5A2.5 2.5 0 004 5.5v14zM4 19.5A2.5 2.5 0 006.5 22H20v-5",
  config: "M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3M1 14h6M9 8h6M17 16h6",
};
const NAV = [["/", "Dashboard", "dashboard"], ["/pipelines", "Pipelines", "pipelines"], ["/runs", "Execution history", "runs"],
  ["/alerts", "Alerts", "alerts"], ["/logs", "Logs", "logs"], ["/docs", "Documentation", "docs"], ["/config", "Configuration", "config"]];
const TITLES = { "": "Dashboard", pipelines: "Pipelines", runs: "Execution history", alerts: "Alerts", logs: "Logs", docs: "Documentation", config: "Configuration" };

const Icon = ({ name }) => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
    <path d={ICONS[name]} />
  </svg>
);

function TopBar() {
  const seg = useLocation().pathname.split("/").filter(Boolean);
  return (
    <header className="sticky top-0 z-10 flex items-center justify-between px-6 lg:px-8 h-12 border-b border-line bg-bg/80 backdrop-blur">
      <nav className="text-sm text-muted flex items-center gap-2">
        <Link to={"/" + (seg[0] || "")} className={seg[1] ? "hover:text-white" : "text-white"}>{TITLES[seg[0] || ""] || seg[0]}</Link>
        {seg[1] && <><span>/</span><span className="text-white">{seg[1]}</span></>}
      </nav>
      <div className="flex items-center gap-2 text-xs text-muted">
        <span className="relative flex w-2 h-2"><span className="absolute inline-flex w-full h-full rounded-full bg-ok opacity-60 animate-ping" /><span className="relative w-2 h-2 rounded-full bg-ok" /></span>
        Live, refreshes every 15s
      </div>
    </header>
  );
}

export default function App() {
  return (
    <div className="min-h-screen flex">
      <nav className="w-60 shrink-0 bg-panel/80 border-r border-line p-3 space-y-1 sticky top-0 h-screen">
        <div className="flex items-center gap-2.5 px-2 py-4 mb-1">
          <div className="w-8 h-8 rounded-lg bg-accent/15 text-accent grid place-items-center font-semibold">P</div>
          <div className="font-semibold leading-tight">Pipeline Monitor<div className="text-xs text-muted font-normal">Operations console</div></div>
        </div>
        {NAV.map(([to, label, icon]) => (
          <NavLink key={to} to={to} end={to === "/"}
            className={({ isActive }) => `flex items-center gap-3 px-3 py-2 rounded-lg border-l-2 transition-colors ${
              isActive ? "bg-raised text-white border-accent" : "text-muted border-transparent hover:text-white hover:bg-raised/50"}`}>
            <Icon name={icon} />{label}
          </NavLink>
        ))}
      </nav>
      <main className="flex-1 min-w-0">
        <TopBar />
        <Routes>
          <Route path="/" element={<Dashboard />} /><Route path="/pipelines" element={<Inventory />} /><Route path="/pipelines/:id" element={<Detail />} />
          <Route path="/runs" element={<Runs />} /><Route path="/alerts" element={<Alerts />} /><Route path="/logs" element={<Logs />} />
          <Route path="/docs" element={<Docs />} /><Route path="/config" element={<Config />} />
        </Routes>
      </main>
    </div>
  );
}
