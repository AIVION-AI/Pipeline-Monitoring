import { useState } from "react";
import { useApi } from "../api.js"; import { Loading, Page, Panel, Select, Stat, Table, Input } from "../ui.jsx"; import { alertCols, usePipelineOptions } from "../shared.jsx";
export default function Alerts() {
  const [f, setF] = useState({ pipeline_id: "", severity: "", date_from: "", date_to: "" }); const set = (k) => (v) => setF({ ...f, [k]: v });
  const { data, error } = useApi("/alerts", f, 15000); const all = useApi("/alerts", { limit: 5000 }).data; const opts = usePipelineOptions();
  if (!data) return <Loading error={error} />;
  const n = (s) => (all || []).filter((a) => a.severity === s).length;
  return (<Page title="Alerts"><div className="grid grid-cols-3 gap-3"><Stat label="Critical" value={n("critical")} tone="bad" /><Stat label="Warning" value={n("warning")} tone="warn" /><Stat label="Info" value={n("info")} tone="info" /></div>
    <Panel><div className="flex flex-wrap gap-2 mb-4"><Select value={f.severity} onChange={set("severity")} all="All severities" options={["critical", "warning", "info"]} />
      <Select value={f.pipeline_id} onChange={set("pipeline_id")} all="All pipelines" options={opts} />
      <Input type="date" value={f.date_from} onChange={(e) => set("date_from")(e.target.value)} aria-label="From date" />
      <Input type="date" value={f.date_to} onChange={(e) => set("date_to")(e.target.value)} aria-label="To date" /></div>
      <Table rows={data} cols={alertCols} max={300} /></Panel></Page>);
}
