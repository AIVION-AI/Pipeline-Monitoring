import { useState } from "react"; import { useParams } from "react-router-dom";
import { post, useApi } from "../api.js"; import { Badge, Btn, fmtDur, fmtTime, Loading, Page, Panel, Stat, Table } from "../ui.jsx";
import { alertCols, LogLines, runCols } from "../shared.jsx"; import { DocView } from "./Docs.jsx";

export default function Detail() {
  const { id } = useParams(); const { data: p, error, reload } = useApi(`/pipeline/${id}`, null, 15000);
  const [tab, setTab] = useState("History"), [busy, setBusy] = useState(false), [msg, setMsg] = useState(null);
  if (!p) return <Loading error={error} />;

  const act = async (path) => {
    setBusy(true); setMsg({ tone: "text-muted", text: "Running, this takes a few seconds…" });
    try { const r = await post(path + id); setMsg({ tone: r.status === "success" ? "text-ok" : "text-bad", text: `Run ${r.run_id} ${r.status}` }); }
    catch (e) { setMsg({ tone: "text-bad", text: e.message }); }
    setBusy(false); reload();
  };
  const meta = [["Pipeline ID", p.pipeline_id], ["Owner", p.owner], ["Frequency", p.frequency], ["Environment", p.environment], ["Server", p.server],
    ["Execution mode", p.execution_mode], ["Source", p.source], ["Target", p.execution_mode === "local" ? p.script_path : p.task_name]];
  const tabs = [["History", p.runs.length], ["Alerts", p.alerts.length], ["Logs", p.logs.length], ["Documentation"]];

  return (
    <Page back={{ to: "/pipelines", label: "All pipelines" }}
      title={<span className="flex items-center gap-3">{p.name}<Badge v={p.status} /></span>}
      subtitle={`${p.owner} · ${p.frequency} · ${p.environment}`}
      actions={<>
        {msg && <span className={`text-sm ${msg.tone}`}>{msg.text}</span>}
        <Btn kind="primary" disabled={busy || p.status === "disabled"} onClick={() => act("/run-pipeline/")}>Run now</Btn>
        <Btn disabled={busy || p.last_status !== "failed"} onClick={() => act("/retry/")}>Retry last failure</Btn>
      </>}>
      <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
        <Stat label="Success" value={p.success_pct} unit="%" tone="ok" />
        <Stat label="Failure" value={p.failure_pct} unit="%" tone="bad" />
        <Stat label="Average runtime" value={fmtDur(p.avg_runtime)} />
        <Stat label="Last run" value={fmtTime(p.last_run)} />
        <Stat label="Last failure" value={fmtTime(p.last_failure)} tone={p.last_failure ? "warn" : undefined} />
      </div>
      <Panel title="Metadata">
        <dl className="grid grid-cols-2 md:grid-cols-4 gap-5">
          {meta.map(([k, v]) => <div key={k}><dt className="text-muted text-xs mb-0.5">{k}</dt><dd className="break-all">{v || "—"}</dd></div>)}
        </dl>
      </Panel>
      <div className="flex gap-1 border-b border-line">
        {tabs.map(([t, n]) => (
          <button key={t} onClick={() => setTab(t)}
            className={`px-4 py-2.5 -mb-px border-b-2 transition-colors ${tab === t ? "border-accent text-white" : "border-transparent text-muted hover:text-white"}`}>
            {t}{n != null && <span className="ml-2 text-xs bg-raised px-1.5 py-0.5 rounded-full text-muted">{n}</span>}
          </button>
        ))}
      </div>
      {tab === "History" && <Panel><Table rows={p.runs} cols={runCols} /></Panel>}
      {tab === "Alerts" && <Panel><Table rows={p.alerts} cols={alertCols} empty="No alerts for this pipeline." /></Panel>}
      {tab === "Logs" && <LogLines rows={p.logs} />}
      {tab === "Documentation" && <DocView doc={p.documentation} />}
    </Page>
  );
}
