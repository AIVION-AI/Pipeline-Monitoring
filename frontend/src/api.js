// All HTTP lives here. Pages never know about execution modes or storage.
import { useEffect, useState, useCallback } from "react";
const BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";
const qs = (p) => { const s = new URLSearchParams(Object.entries(p || {}).filter(([, v]) => v !== "" && v != null)); return s.toString() ? "?" + s : ""; };
export async function api(path, params, opts) {
  const r = await fetch(BASE + path + qs(params), opts);
  const body = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(body.detail || r.statusText);
  return body;
}
export const post = (path, body) => api(path, null, { method: "POST", headers: { "Content-Type": "application/json" }, body: body && JSON.stringify(body) });
export function useApi(path, params, pollMs = 0) {
  const [data, setData] = useState(null); const [error, setError] = useState(null);
  const key = path + qs(params);
  const load = useCallback(() => api(path, params).then(setData).then(() => setError(null)).catch(setError), [key]);
  useEffect(() => { load(); if (!pollMs) return; const t = setInterval(load, pollMs); return () => clearInterval(t); }, [load, pollMs]);
  return { data, error, reload: load };
}
