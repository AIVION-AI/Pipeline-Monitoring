import { useState } from "react";
import { useApi } from "../api.js"; import { Btn, Input, Loading, Page, Panel, Select, Table, downloadCSV } from "../ui.jsx"; import { runCols, usePipelineOptions } from "../shared.jsx";
export default function Runs() {
  const [f, setF] = useState({ pipeline_id: "", status: "", date_from: "", date_to: "" }); const set = (k) => (v) => setF({ ...f, [k]: v });
  const { data, error } = useApi("/runs", f, 15000); const opts = usePipelineOptions();
  if (!data) return <Loading error={error} />;
  return (<Page title="Execution history" actions={<Btn onClick={() => downloadCSV("runs.csv", runCols, data)}>Export CSV</Btn>}><Panel>
    <div className="flex flex-wrap gap-2 mb-4"><Select value={f.pipeline_id} onChange={set("pipeline_id")} all="All pipelines" options={opts} />
      <Select value={f.status} onChange={set("status")} all="All statuses" options={["success", "failed", "cancelled"]} />
      <Input type="date" value={f.date_from} onChange={(e) => set("date_from")(e.target.value)} aria-label="From date" />
      <Input type="date" value={f.date_to} onChange={(e) => set("date_to")(e.target.value)} aria-label="To date" /></div>
    <Table rows={data} cols={runCols} max={300} /></Panel></Page>);
}
