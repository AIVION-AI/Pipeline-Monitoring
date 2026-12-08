import { useState } from "react";
import { post, useApi } from "../api.js"; import { Badge, Btn, Input, Loading, Page, Panel, Select, Table } from "../ui.jsx";
const blank = { name: "", owner: "", frequency: "", environment: "DEV", execution_mode: "local", script_path: "", server: "", task_name: "" };
const Field = ({ label, children }) => <label className="block"><span className="text-muted text-xs">{label}</span><div className="mt-1 [&>*]:w-full">{children}</div></label>;
export default function Config() {
  const { data, error, reload } = useApi("/pipelines"); const [f, setF] = useState(blank); const [msg, setMsg] = useState(null);
  const set = (k) => (e) => setF({ ...f, [k]: e.target ? e.target.value : e });
  const submit = async () => {
    try { const body = Object.fromEntries(Object.entries(f).filter(([, v]) => v !== ""));
      const p = await post("/pipelines", body); setMsg({ ok: true, text: `Registered ${p.name} as ${p.pipeline_id}. Metadata only; nothing was executed.` }); setF(blank); reload();
    } catch (e) { setMsg({ ok: false, text: e.message }); } };
  const local = f.execution_mode === "local", remote = f.execution_mode !== "local";
  return (<Page title="Pipeline configuration"><Panel title="Add pipeline">
    <div className="grid md:grid-cols-4 gap-4">
      <Field label="Name"><Input value={f.name} onChange={set("name")} /></Field><Field label="Owner"><Input value={f.owner} onChange={set("owner")} /></Field>
      <Field label="Frequency"><Input placeholder="e.g. Daily 06:00" value={f.frequency} onChange={set("frequency")} /></Field>
      <Field label="Environment"><Select all="" value={f.environment} onChange={set("environment")} options={["DEV", "UAT", "PROD"]} /></Field>
      <Field label="Execution mode"><Select all="" value={f.execution_mode} onChange={set("execution_mode")} options={["local", "external", "remote_task_scheduler", "azure_function", "rest_trigger"]} /></Field>
      {local && <Field label="Script path"><Input placeholder="./fake_pipelines/my_job.py" value={f.script_path} onChange={set("script_path")} /></Field>}
      {remote && <><Field label="Server"><Input value={f.server} onChange={set("server")} /></Field><Field label="Task name"><Input value={f.task_name} onChange={set("task_name")} /></Field></>}</div>
    <div className="flex items-center gap-4 mt-4"><Btn kind="primary" onClick={submit} disabled={!f.name || !f.owner || !f.frequency}>Add pipeline</Btn>
      {msg && <span className={msg.ok ? "text-ok" : "text-bad"}>{msg.text}</span>}</div></Panel>
    <Panel title="Registered pipelines">{data ? <Table rows={data} cols={[{ key: "pipeline_id", label: "ID" }, { key: "name", label: "Name" }, { key: "execution_mode", label: "Mode" },
      { key: "status", label: "Status", render: (r) => <Badge v={r.status} /> }, { key: "target", label: "Target", render: (r) => r.script_path || r.task_name || "—" }]} /> : <Loading error={error} />}</Panel></Page>);
}
