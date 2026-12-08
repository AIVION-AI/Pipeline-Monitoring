import { useState } from "react";
import { Link } from "react-router-dom";

export const fmtTime = (s) => (s ? s.replace("T", " ").slice(0, 19).replace(/\+.*/, "") : "—");
export const fmtDur = (s) => (s == null ? "—" : s >= 60 ? `${Math.floor(s / 60)}m ${Math.round(s % 60)}s` : `${s}s`);

const TONE = { healthy: "ok", success: "ok", failed: "bad", critical: "bad", ERROR: "bad", running: "info", info: "info", INFO: "info",
  warning: "warn", WARNING: "warn", cancelled: "warn", disabled: "muted", unknown: "muted" };
const CLS = { ok: "text-ok bg-ok/10 ring-ok/20", bad: "text-bad bg-bad/10 ring-bad/20", info: "text-info bg-info/10 ring-info/20",
  warn: "text-warn bg-warn/10 ring-warn/20", muted: "text-muted bg-white/5 ring-white/10" };
const TEXT = { ok: "text-ok", bad: "text-bad", info: "text-info", warn: "text-warn" };
const ACCENT = { ok: "border-l-ok", bad: "border-l-bad", info: "border-l-info", warn: "border-l-warn" };

export const Badge = ({ v }) => {
  const tone = TONE[v] || "muted";
  return (
    <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-xs font-medium ring-1 ring-inset ${CLS[tone]}`}>
      <span className={`w-1.5 h-1.5 rounded-full bg-current ${v === "running" ? "animate-pulse" : ""}`} />{v}
    </span>
  );
};

export const Panel = ({ title, right, children, className = "" }) => (
  <section className={`bg-panel/90 border border-line rounded-xl shadow-lg shadow-black/20 ${className}`}>
    {title && (
      <header className="flex items-center justify-between px-5 py-3.5 border-b border-line">
        <h2 className="font-semibold">{title}</h2>{right}
      </header>
    )}
    <div className="p-5">{children}</div>
  </section>
);

const Chevron = ({ dir = "left" }) => (
  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d={dir === "left" ? "M15 18l-6-6 6-6" : "M9 18l6-6-6-6"} />
  </svg>
);

// back = { to: "/pipelines", label: "All pipelines" }
export const Page = ({ title, subtitle, back, actions, children }) => (
  <div className="p-6 lg:p-8 space-y-6 max-w-[1500px] mx-auto">
    {back && (
      <Link to={back.to} className="inline-flex items-center gap-1 text-sm text-muted hover:text-white -mb-2">
        <Chevron /> {back.label}
      </Link>
    )}
    <div className="flex flex-wrap items-center justify-between gap-3">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">{title}</h1>
        {subtitle && <p className="text-muted mt-1">{subtitle}</p>}
      </div>
      <div className="flex flex-wrap items-center gap-2">{actions}</div>
    </div>
    {children}
  </div>
);

export const Stat = ({ label, value, unit, tone }) => (
  <div className={`bg-panel/90 border border-line rounded-xl px-4 py-3.5 border-l-4 ${tone ? ACCENT[tone] : "border-l-line"}`}>
    <div className="text-muted text-xs">{label}</div>
    <div className={`text-2xl font-semibold num mt-1 ${tone ? TEXT[tone] : ""}`}>
      {value ?? "—"}<span className="text-sm text-muted ml-1 font-normal">{unit}</span>
    </div>
  </div>
);

export const Btn = ({ kind, ...p }) => (
  <button {...p} className={`px-3.5 py-1.5 rounded-lg text-sm border transition-colors disabled:opacity-40 disabled:cursor-not-allowed ${
    kind === "primary" ? "bg-accent text-bg border-accent hover:bg-accent/90 font-medium" : "border-line bg-raised/50 hover:bg-raised"}`} />
);

const field = "bg-raised/70 border border-line rounded-lg px-3 py-1.5 text-sm placeholder:text-muted focus:border-accent";
export const Input = (p) => <input {...p} className={field + " " + (p.className || "")} />;
export const Select = ({ value, onChange, options, all = "All", ...p }) => (
  <select {...p} value={value} onChange={(e) => onChange(e.target.value)} className={field}>
    <option value="">{all}</option>
    {options.map((o) => (Array.isArray(o) ? <option key={o[0]} value={o[0]}>{o[1]}</option> : <option key={o}>{o}</option>))}
  </select>
);

export const Empty = ({ children }) => (
  <div className="text-muted text-center py-12">
    <div className="text-3xl mb-2 opacity-60">∅</div>{children}
  </div>
);

export const Loading = ({ error }) =>
  error ? (
    <div className="m-8 p-5 rounded-xl border border-bad/40 bg-bad/10 text-bad">
      <div className="font-semibold mb-1">Could not load data</div>
      <div className="text-sm opacity-90">{error.message}. Check that the backend is running on port 8000.</div>
    </div>
  ) : (
    <div className="p-8 space-y-4 animate-pulse">
      <div className="h-8 w-56 rounded bg-raised" />
      <div className="grid grid-cols-2 md:grid-cols-5 gap-3">{[...Array(5)].map((_, i) => <div key={i} className="h-20 rounded-xl bg-raised" />)}</div>
      <div className="h-64 rounded-xl bg-raised" />
    </div>
  );

// Sortable table. cols: [{key, label, render?, num?}]
export function Table({ cols, rows, onRow, max = 200, empty = "No matching records." }) {
  const [sort, setSort] = useState(null);
  let data = rows;
  if (sort) data = [...rows].sort((a, b) => (a[sort.k] > b[sort.k] ? 1 : a[sort.k] < b[sort.k] ? -1 : 0) * sort.d);
  if (!rows.length) return <Empty>{empty}</Empty>;
  return (
    <div className="overflow-x-auto -mx-1">
      <table className="w-full text-left">
        <thead>
          <tr className="text-muted text-xs">
            {cols.map((c) => (
              <th key={c.key} onClick={() => setSort({ k: c.key, d: sort?.k === c.key ? -sort.d : 1 })}
                className="py-2.5 px-3 font-medium cursor-pointer select-none whitespace-nowrap bg-raised/40 first:rounded-l-lg hover:text-white">
                {c.label}{sort?.k === c.key ? (sort.d > 0 ? " ▲" : " ▼") : ""}
              </th>
            ))}
            {onRow && <th className="bg-raised/40 rounded-r-lg w-8" />}
          </tr>
        </thead>
        <tbody>
          {data.slice(0, max).map((r, i) => (
            <tr key={i} onClick={onRow && (() => onRow(r))}
              className={`border-b border-line/40 group ${onRow ? "cursor-pointer hover:bg-raised/60" : "hover:bg-raised/30"}`}>
              {cols.map((c) => <td key={c.key} className={`py-2.5 px-3 whitespace-nowrap ${c.num ? "num" : ""}`}>{c.render ? c.render(r) : r[c.key] ?? "—"}</td>)}
              {onRow && <td className="text-muted group-hover:text-accent pr-3"><Chevron dir="right" /></td>}
            </tr>
          ))}
        </tbody>
      </table>
      {rows.length > max && <div className="text-muted text-xs pt-3 px-3">Showing {max} of {rows.length}. Narrow the filters to see more.</div>}
    </div>
  );
}

export function downloadCSV(name, cols, rows) {
  const esc = (v) => `"${String(v ?? "").replace(/"/g, '""')}"`;
  const csv = [cols.map((c) => esc(c.label)).join(","), ...rows.map((r) => cols.map((c) => esc(r[c.key])).join(","))].join("\n");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
  a.download = name; a.click();
}
