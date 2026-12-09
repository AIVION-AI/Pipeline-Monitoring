import { Link, useNavigate } from "react-router-dom";
import { Area, AreaChart, Bar, BarChart, CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { useApi } from "../api.js";
import { Badge, Empty, fmtDur, fmtTime, Loading, Page, Panel, Stat, Table } from "../ui.jsx";
import { runCols } from "../shared.jsx";

const axis = { stroke: "#8693a7", fontSize: 11, tickLine: false };
const tip = { contentStyle: { background: "#1b2330", border: "1px solid #273142", borderRadius: 8 } };
const SEG = [["healthy", "bg-ok"], ["failed", "bg-bad"], ["running", "bg-info"], ["disabled", "bg-muted"]];
const ORDER = { failed: 0, running: 1, healthy: 2, unknown: 3, disabled: 4 };

function FleetHealth({ c }) {
  const total = c.total || 1;
  return (
    <Panel title="Fleet health" right={<span className="text-muted text-sm">{c.total} pipelines</span>}>
      <div className="flex h-3 rounded-full overflow-hidden bg-raised">
        {SEG.map(([k, cls]) => c[k] > 0 && <div key={k} className={cls} style={{ width: `${(100 * c[k]) / total}%` }} title={`${k}: ${c[k]}`} />)}
      </div>
      <div className="flex flex-wrap gap-x-6 gap-y-2 mt-4">
        {SEG.map(([k, cls]) => (
          <div key={k} className="flex items-center gap-2 text-sm">
            <span className={`w-2.5 h-2.5 rounded-full ${cls}`} /><span className="capitalize text-muted">{k}</span><span className="font-semibold num">{c[k]}</span>
          </div>
        ))}
      </div>
    </Panel>
  );
}

const ChartPanel = ({ title, hint, empty, children }) => (
  <Panel title={title} right={<span className="text-xs text-muted">{hint}</span>}>
    <div className="h-52">{empty ? <Empty>No runs yet</Empty> : <ResponsiveContainer>{children}</ResponsiveContainer>}</div>
  </Panel>
);

function TopFailed({ rows }) {
  if (!rows.length) return <Empty>No failures in the last 30 days</Empty>;
  const max = Math.max(...rows.map((r) => r.failures));
  return (
    <ul className="space-y-4">
      {rows.map((r) => (
        <li key={r.pipeline}>
          <div className="flex justify-between text-sm mb-1.5"><span className="truncate pr-3">{r.pipeline}</span><span className="num text-bad font-medium">{r.failures}</span></div>
          <div className="h-1.5 rounded-full bg-raised"><div className="h-full rounded-full bg-bad" style={{ width: `${(100 * r.failures) / max}%` }} /></div>
        </li>
      ))}
    </ul>
  );
}

export default function Dashboard() {
  const { data: d, error } = useApi("/dashboard", null, 15000);
  const { data: pipes } = useApi("/pipelines", null, 15000);
  const nav = useNavigate();
  if (!d) return <Loading error={error} />;
  const c = d.cards, t = d.trend.map((x) => ({ ...x, date: x.date.slice(5) }));
  const open = (r) => nav(`/pipelines/${r.pipeline_id}`);
  const grid = <CartesianGrid stroke="#273142" vertical={false} />;
  const rateTone = !d.trend.length ? undefined : c.success_rate >= 95 ? "ok" : c.success_rate >= 80 ? "warn" : "bad";

  if (c.total === 0) {
    return (
      <Page title="Dashboard" subtitle="Waiting for the first pipeline to report">
        <Panel><Empty>No pipelines have reported yet. Run a pipeline, then this page fills in within 15 seconds.</Empty></Panel>
      </Page>
    );
  }

  const health = [...(pipes || [])].sort((a, b) => (ORDER[a.status] ?? 9) - (ORDER[b.status] ?? 9) || a.name.localeCompare(b.name));
  const healthCols = [
    { key: "name", label: "Pipeline" },
    { key: "status", label: "Status", render: (r) => <Badge v={r.status} /> },
    { key: "success_pct", label: "Success", num: true, render: (r) => (r.success_pct == null ? "—" : `${r.success_pct}%`) },
    { key: "avg_runtime", label: "Avg runtime", num: true, render: (r) => fmtDur(r.avg_runtime) },
    { key: "last_run", label: "Last run", num: true, render: (r) => fmtTime(r.last_run) },
    { key: "source", label: "Source", render: (r) => <span className={r.source === "production" ? "text-accent" : "text-muted"}>{r.source}</span> },
  ];

  return (
    <Page title="Dashboard" subtitle="Last 30 days, refreshes every 15 seconds"
      actions={<span className="text-xs text-muted">Updated {new Date().toLocaleTimeString()}</span>}>
      <div className="grid lg:grid-cols-3 gap-4">
        <div className="lg:col-span-1"><FleetHealth c={c} /></div>
        <div className="lg:col-span-2 grid grid-cols-2 md:grid-cols-5 gap-3 content-start">
          <Stat label="Today's runs" value={c.runs_today} />
          <Stat label="Success rate" value={c.success_rate} unit="%" tone={rateTone} />
          <Stat label="Average runtime" value={fmtDur(c.avg_runtime)} />
          <Stat label="MTTR" value={c.mttr_minutes} unit="min" />
          <Stat label="MTBF" value={c.mtbf_hours} unit="h" />
        </div>
      </div>

      <div className="grid lg:grid-cols-3 gap-4">
        <ChartPanel title="Successful runs" hint="per day" empty={!t.length}>
          <AreaChart data={t}>{grid}<XAxis dataKey="date" {...axis} /><YAxis {...axis} width={30} allowDecimals={false} /><Tooltip {...tip} /><Area dataKey="success" stroke="#3fb98a" fill="#3fb98a33" /></AreaChart>
        </ChartPanel>
        <ChartPanel title="Failed runs" hint="per day" empty={!t.length}>
          <BarChart data={t}>{grid}<XAxis dataKey="date" {...axis} /><YAxis {...axis} width={30} allowDecimals={false} /><Tooltip {...tip} /><Bar dataKey="failed" fill="#f0626f" radius={[3, 3, 0, 0]} /></BarChart>
        </ChartPanel>
        <ChartPanel title="Average runtime" hint="seconds" empty={!t.length}>
          <LineChart data={t}>{grid}<XAxis dataKey="date" {...axis} /><YAxis {...axis} width={34} /><Tooltip {...tip} /><Line dataKey="avg_runtime" stroke="#5aa2ff" dot={false} strokeWidth={2} /></LineChart>
        </ChartPanel>
      </div>

      <Panel title="Pipeline health" right={<Link to="/pipelines" className="text-accent text-sm">All pipelines</Link>}>
        <Table rows={health} cols={healthCols} onRow={open} />
      </Panel>

      <div className="grid lg:grid-cols-3 gap-4">
        <Panel title="Recent failures" className="lg:col-span-2">
          <Table onRow={open} rows={d.recent_failures} empty="No failures in the last 30 days"
            cols={[runCols[1], runCols[3], { key: "error", label: "Error", render: (r) => <span className="text-bad">{r.error || "—"}</span> }]} />
        </Panel>
        <Panel title="Top failing pipelines"><TopFailed rows={d.top_failed} /></Panel>
      </div>

      <Panel title="Recent executions" right={<Link to="/runs" className="text-accent text-sm">View all</Link>}>
        <Table rows={d.recent_runs} onRow={open} cols={runCols} />
      </Panel>
    </Page>
  );
}
