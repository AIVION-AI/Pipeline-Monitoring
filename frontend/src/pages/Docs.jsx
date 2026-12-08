import { useState } from "react";
import { useApi } from "../api.js"; import { Loading, Page, Panel } from "../ui.jsx";
export const DocView = ({ doc }) => !doc ? <Panel>No documentation yet.</Panel> : (<div className="space-y-4">
  <Panel><dl className="grid md:grid-cols-3 gap-4">{["purpose", "source", "target", "schedule", "owner"].map((k) => <div key={k}><dt className="text-muted text-xs capitalize">{k}</dt><dd>{doc[k]}</dd></div>)}</dl></Panel>
  <Panel title="Business description">{doc.business_description}</Panel>
  <Panel title="Troubleshooting guide">{doc.troubleshooting.length ? <ul className="space-y-2">{doc.troubleshooting.map((t) => <li key={t.symptom}><b>{t.symptom}.</b> <span className="text-muted">{t.action}</span></li>)}</ul> : "Not documented yet."}</Panel>
  <Panel title="Runbook">{doc.runbook.length ? <ol className="list-decimal pl-5 space-y-1">{doc.runbook.map((s) => <li key={s}>{s}</li>)}</ol> : "Not documented yet."}</Panel></div>);
export default function Docs() {
  const { data, error } = useApi("/documentation"); const [sel, setSel] = useState(null);
  if (!data) return <Loading error={error} />;
  const cur = data.find((d) => d.pipeline_id === sel) || data[0];
  return (<Page title="Documentation"><div className="grid md:grid-cols-[220px_1fr] gap-4">
    <div className="space-y-1">{data.map((d) => <button key={d.pipeline_id} onClick={() => setSel(d.pipeline_id)} className={`block w-full text-left px-3 py-2 rounded ${cur.pipeline_id === d.pipeline_id ? "bg-raised" : "text-muted hover:text-white"}`}>{d.name}</button>)}</div>
    <DocView doc={cur} /></div></Page>);
}
