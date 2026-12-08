import { useState } from "react";
import { useApi } from "../api.js"; import { Input, Loading, Page, Select } from "../ui.jsx"; import { LogLines, usePipelineOptions } from "../shared.jsx";
export default function Logs() {
  const [f, setF] = useState({ q: "", pipeline_id: "", level: "", date_from: "", date_to: "", limit: 500 }); const set = (k) => (v) => setF({ ...f, [k]: v });
  const { data, error } = useApi("/logs", f, 15000); const opts = usePipelineOptions();
  return (<Page title="Log viewer"><div className="flex flex-wrap gap-2">
    <Input placeholder="Search messages" value={f.q} onChange={(e) => set("q")(e.target.value)} />
    <Select value={f.pipeline_id} onChange={set("pipeline_id")} all="All pipelines" options={opts} />
    <Select value={f.level} onChange={set("level")} all="All levels" options={["INFO", "WARNING", "ERROR"]} />
    <Input type="date" value={f.date_from} onChange={(e) => set("date_from")(e.target.value)} aria-label="From date" />
    <Input type="date" value={f.date_to} onChange={(e) => set("date_to")(e.target.value)} aria-label="To date" /></div>
    {data ? <LogLines rows={data} max={500} /> : <Loading error={error} />}</Page>);
}
