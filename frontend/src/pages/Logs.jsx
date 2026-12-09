import { useState } from "react";
import { api, useApi } from "../api.js"; import { Btn, Input, Loading, Page, Select, downloadCSV } from "../ui.jsx"; import { LogLines, usePipelineOptions } from "../shared.jsx";

const csvCols = [{ key: "timestamp", label: "Timestamp" }, { key: "level", label: "Level" }, { key: "pipeline_name", label: "Pipeline" },
  { key: "pipeline_id", label: "Pipeline ID" }, { key: "run_id", label: "Run ID" }, { key: "message", label: "Message" }];

export default function Logs() {
  const [f, setF] = useState({ q: "", pipeline_id: "", level: "", date_from: "", date_to: "", limit: 500 }); const set = (k) => (v) => setF({ ...f, [k]: v });
  const [busy, setBusy] = useState(false);
  const { data, error } = useApi("/logs", f, 15000); const opts = usePipelineOptions();
  const exportCsv = async () => {
    setBusy(true);
    try { const rows = await api("/logs", { ...f, limit: 100000 }); downloadCSV(`logs_${new Date().toISOString().slice(0, 10)}.csv`, csvCols, rows); }
    finally { setBusy(false); }
  };
  return (
    <Page title="Log viewer" subtitle="Showing the latest 500 matching lines. Download CSV exports every match (up to 100,000) using the current filters."
      actions={<Btn onClick={exportCsv} disabled={busy}>{busy ? "Preparing…" : "Download CSV"}</Btn>}>
      <div className="flex flex-wrap gap-2">
        <Input placeholder="Search messages" value={f.q} onChange={(e) => set("q")(e.target.value)} />
        <Select value={f.pipeline_id} onChange={set("pipeline_id")} all="All pipelines" options={opts} />
        <Select value={f.level} onChange={set("level")} all="All levels" options={["INFO", "WARNING", "ERROR"]} />
        <Input type="date" value={f.date_from} onChange={(e) => set("date_from")(e.target.value)} aria-label="From date" />
        <Input type="date" value={f.date_to} onChange={(e) => set("date_to")(e.target.value)} aria-label="To date" />
      </div>
      {data ? <LogLines rows={data} max={500} /> : <Loading error={error} />}
    </Page>
  );
}
