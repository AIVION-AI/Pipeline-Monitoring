import { Link, useNavigate } from "react-router-dom";
import { Area, AreaChart, Bar, BarChart, CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { useApi } from "../api.js"; import { Loading, Page, Panel, Stat, Table } from "../ui.jsx"; import { runCols } from "../shared.jsx";
const Chart = ({ title, children, data }) => (
  <Panel title={title}><div className="h-48"><ResponsiveContainer>{children}</ResponsiveContainer></div></Panel>);
const axis = { stroke: "#8693a7", fontSize: 11, tickLine: false };
const tip = { contentStyle: { background: "#1b2330", border: "1px solid #273142", borderRadius: 4 } };
export default function Dashboard() {
  const { data: d, error } = useApi("/dashboard", null, 15000); const nav = useNavigate();
  if (!d) return <Loading error={error} />;
  const c = d.cards, t = d.trend.map((x) => ({ ...x, date: x.date.slice(5) }));
  const grid = <CartesianGrid stroke="#273142" vertical={false} />;
  return (<Page title="Dashboard">
    <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
      <Stat label="Total pipelines" value={c.total} /><Stat label="Healthy" value={c.healthy} tone="ok" /><Stat label="Failed" value={c.failed} tone="bad" />
      <Stat label="Running" value={c.running} tone="info" /><Stat label="Disabled" value={c.disabled} />
      <Stat label="Today's runs" value={c.runs_today} /><Stat label="Success rate (30d)" value={c.success_rate} unit="%" />
      <Stat label="Average runtime" value={c.avg_runtime} unit="s" /><Stat label="MTTR" value={c.mttr_minutes} unit="min" /><Stat label="MTBF" value={c.mtbf_hours} unit="h" /></div>
    <div className="grid lg:grid-cols-3 gap-4">
      <Chart title="Success trend (runs/day)"><AreaChart data={t}>{grid}<XAxis dataKey="date" {...axis} /><YAxis {...axis} width={30} /><Tooltip {...tip} /><Area dataKey="success" stroke="#3fb98a" fill="#3fb98a33" /></AreaChart></Chart>
      <Chart title="Failure trend (runs/day)"><BarChart data={t}>{grid}<XAxis dataKey="date" {...axis} /><YAxis {...axis} width={30} allowDecimals={false} /><Tooltip {...tip} /><Bar dataKey="failed" fill="#f0626f" /></BarChart></Chart>
      <Chart title="Runtime trend (avg seconds)"><LineChart data={t}>{grid}<XAxis dataKey="date" {...axis} /><YAxis {...axis} width={34} /><Tooltip {...tip} /><Line dataKey="avg_runtime" stroke="#5aa2ff" dot={false} /></LineChart></Chart></div>
    <div className="grid lg:grid-cols-2 gap-4">
      <Panel title="Recent failures"><Table onRow={(r) => nav(`/pipelines/${r.pipeline_id}`)} rows={d.recent_failures} cols={[runCols[1], runCols[3], { key: "error", label: "Error" }]} /></Panel>
      <Panel title="Top failed pipelines (30 days)"><Table rows={d.top_failed} cols={[{ key: "pipeline", label: "Pipeline" }, { key: "failures", label: "Failures", num: true }]} /></Panel></div>
    <Panel title="Recent executions" right={<Link to="/runs" className="text-accent text-sm">View all</Link>}>
      <Table rows={d.recent_runs} onRow={(r) => nav(`/pipelines/${r.pipeline_id}`)} cols={runCols} /></Panel></Page>);
}
