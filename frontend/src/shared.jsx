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
const LOG_GRID = "grid grid-cols-[150px_72px_190px_210px_minmax(300px,1fr)] gap-4 px-4";
const LEVEL_CLS = { INFO: "text-info", WARNING: "text-warn", ERROR: "text-bad" };
export const LogLines = ({ rows, max = 300 }) => (
  <div className="font-mono text-xs bg-bg border border-line rounded-xl max-h-[640px] overflow-auto">
    <div className="min-w-[980px]">
      <div className={`${LOG_GRID} py-2 sticky top-0 z-[1] bg-raised text-muted border-b border-line`}>
        <span>Timestamp</span><span>Level</span><span>Pipeline</span><span>Run ID</span><span>Message</span>
      </div>
      {rows.slice(0, max).map((l) => (
        <div key={l.log_id} className={`${LOG_GRID} py-1.5 border-b border-line/40 hover:bg-raised/40 ${l.level === "ERROR" ? "bg-bad/5" : ""}`}>
          <span className="text-muted num">{fmtTime(l.timestamp)}</span>
          <span className={LEVEL_CLS[l.level]}>{l.level}</span>
          <span className="text-muted truncate" title={l.pipeline_name}>{l.pipeline_name}</span>
          <span className="text-muted truncate" title={l.run_id}>{l.run_id || "—"}</span>
          <span className="break-words whitespace-pre-wrap">{l.message}</span>
        </div>
      ))}
      {!rows.length && <div className="p-6 text-center text-muted font-sans">No log lines match.</div>}
    </div>
  </div>
);
