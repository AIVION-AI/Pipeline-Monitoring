import { useState } from "react"; import { useNavigate } from "react-router-dom";
import { useApi } from "../api.js"; import { Badge, fmtDur, fmtTime, Input, Loading, Page, Panel, Select, Table } from "../ui.jsx";
export default function Inventory() {
  const { data, error } = useApi("/pipelines", null, 15000); const nav = useNavigate();
  const [q, setQ] = useState(""), [status, setStatus] = useState(""), [owner, setOwner] = useState("");
  if (!data) return <Loading error={error} />;
  const rows = data.filter((p) => (!q || p.name.toLowerCase().includes(q.toLowerCase())) && (!status || p.status === status) && (!owner || p.owner === owner));
  const cols = [{ key: "name", label: "Pipeline" }, { key: "owner", label: "Owner" }, { key: "frequency", label: "Frequency" },
    { key: "status", label: "Status", render: (r) => <Badge v={r.status} /> }, { key: "last_run", label: "Last run", num: true, render: (r) => fmtTime(r.last_run) },
    { key: "avg_runtime", label: "Avg runtime", num: true, render: (r) => fmtDur(r.avg_runtime) }, { key: "server", label: "Server" }, { key: "environment", label: "Environment" }];
  return (<Page title="Pipeline inventory"><Panel>
    <div className="flex flex-wrap gap-2 mb-4"><Input placeholder="Search pipelines" value={q} onChange={(e) => setQ(e.target.value)} />
      <Select value={status} onChange={setStatus} all="All statuses" options={["healthy", "failed", "running", "disabled"]} />
      <Select value={owner} onChange={setOwner} all="All owners" options={[...new Set(data.map((p) => p.owner))]} /></div>
    <Table rows={rows} cols={cols} onRow={(r) => nav(`/pipelines/${r.pipeline_id}`)} /></Panel></Page>);
}
