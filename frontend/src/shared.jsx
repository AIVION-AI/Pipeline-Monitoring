import { Badge, fmtTime, fmtDur } from "./ui.jsx";
import { useApi } from "./api.js";
export const usePipelineOptions = () => { const { data } = useApi("/pipelines"); return (data || []).map((p) => [p.pipeline_id, p.name]); };
export const runCols = [
  { key: "run_id", label: "Run ID" }, { key: "pipeline_name", label: "Pipeline" },
  { key: "status", label: "Status", render: (r) => <Badge v={r.status} /> },
  { key: "start_time", label: "Start time", num: true, render: (r) => fmtTime(r.start_time) },
  { key: "end_time", label: "End time", num: true, render: (r) => fmtTime(r.end_time) },
  { key: "duration_seconds", label: "Duration", num: true, render: (r) => fmtDur(r.duration_seconds) },
  { key: "environment", label: "Environment" }, { key: "triggered_by", label: "Triggered by" },
  { key: "source", label: "Source", render: (r) => <span className={r.source === "production" ? "text-accent" : "text-muted"}>{r.source}</span> }];
export const alertCols = [
  { key: "timestamp", label: "Date", num: true, render: (r) => fmtTime(r.timestamp) }, { key: "pipeline_name", label: "Pipeline" },
  { key: "alert_type", label: "Alert type" }, { key: "severity", label: "Severity", render: (r) => <Badge v={r.severity} /> }, { key: "message", label: "Message" }];
export const LogLines = ({ rows, max = 300 }) => (
  <div className="font-mono text-xs bg-bg border border-line rounded max-h-[560px] overflow-auto">
    {rows.slice(0, max).map((l) => (<div key={l.log_id} className="flex gap-3 px-3 py-1 border-b border-line/40 whitespace-nowrap">
      <span className="text-muted num">{fmtTime(l.timestamp)}</span>
      <span className={`w-16 ${{ INFO: "text-info", WARNING: "text-warn", ERROR: "text-bad" }[l.level]}`}>{l.level}</span>
      <span className="text-muted w-24">{l.pipeline_name}</span><span className="text-muted">{l.run_id}</span><span>{l.message}</span></div>))}
    {!rows.length && <div className="p-6 text-center text-muted">No log lines match.</div>}</div>);
