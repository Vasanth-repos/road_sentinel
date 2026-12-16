import { useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import type { Role } from "./types";
import { ApiClient } from "./api";
import { MapPanel } from "./MapPanel";
import { SignboardSimulator } from "./SignboardSimulator";

const roles: Role[] = ["system_administrator", "traffic_authority_operator", "maintenance_coordinator", "safety_analyst", "auditor"];

export default function App() {
  const [token, setToken] = useState(""); const [role, setRole] = useState<Role>("traffic_authority_operator"); const [connected, setConnected] = useState(false); const [tab, setTab] = useState(new URLSearchParams(window.location.search).get("tab") || "Overview");
  const client = useMemo(() => new ApiClient(import.meta.env.VITE_API_URL || "http://127.0.0.1:8000", token, role), [token, role]);
  const summary = useQuery({ queryKey: ["summary", token, role], queryFn: () => client.summary(), enabled: connected && token.length > 0, refetchInterval: 30000 });
  const queue = useQuery({ queryKey: ["queue", token, role], queryFn: () => client.queue(), enabled: connected && token.length > 0, refetchInterval: 30000 });
  const tasks = useQuery({ queryKey: ["tasks", token, role], queryFn: () => client.tasks(), enabled: connected && token.length > 0 });
  const audit = useQuery({ queryKey: ["audit", token, role], queryFn: () => client.audit(), enabled: connected && token.length > 0 && ["auditor", "system_administrator", "safety_analyst"].includes(role) });
  const speedAnalytics = useQuery({ queryKey: ["speed-analytics", token, role], queryFn: () => client.speedAnalytics(), enabled: connected && token.length > 0 });
  if (!connected) return <Login token={token} setToken={setToken} role={role} setRole={setRole} onConnect={() => setConnected(true)} />;
  if (tab === "Signboard simulator") return <SignboardSimulator onExit={() => setTab("Overview")} />;
  const error = summary.error || queue.error || tasks.error;
  return <div className="app-shell"><aside><div className="brand"><span className="brand-mark">RS</span><div><strong>Road Sentinel</strong><small>Authority console</small></div></div><nav>{["Overview", "Verification queue", "Map monitoring", "Maintenance", "Coverage", "Analytics", "Audit centre"].map((item) => <button className={tab === item ? "nav-active" : ""} onClick={() => setTab(item)} key={item}>{item}</button>)}</nav><div className="sidebar-foot"><span>{role.replaceAll("_", " ")}</span><button onClick={() => setConnected(false)}>Sign out</button></div></aside><main><header><div><p className="eyebrow">Prevent Before Impact</p><h1>{tab}</h1></div><div className="header-status"><span className="dot"/> Synthetic data · {summary.data ? summary.data.data_freshness : "syncing"}<button className="ghost" onClick={() => { void summary.refetch(); void queue.refetch(); void speedAnalytics.refetch(); }}>Refresh</button></div></header>{error && <div className="error-banner">Backend unavailable or unauthorized. Live dashboard values are not shown. <button onClick={() => setConnected(false)}>Change credentials</button></div>}{tab === "Overview" && <Overview summary={summary.data} queueCount={queue.data?.length ?? 0} />} {tab === "Verification queue" && <Queue hazards={queue.data ?? []} client={client} />} {tab === "Map monitoring" && <MapPanel hazards={queue.data ?? []} />} {tab === "Maintenance" && <Tasks tasks={tasks.data ?? []} />} {tab === "Coverage" && <Coverage summary={summary.data} />} {tab === "Analytics" && <Analytics summary={summary.data} speed={speedAnalytics.data} />} {tab === "Audit centre" && <AuditPanel items={audit.data ?? []} />} </main></div>;
}

function Login({ token, setToken, role, setRole, onConnect }: { token: string; setToken: (value: string) => void; role: Role; setRole: (value: Role) => void; onConnect: () => void }) { return <div className="login"><div className="login-card"><span className="brand-mark">RS</span><h1>Road Sentinel</h1><p>Authorized road safety command centre</p><label>Admin token<input type="password" value={token} onChange={(event) => setToken(event.target.value)} placeholder="Enter backend token" /></label><label>Role<select value={role} onChange={(event) => setRole(event.target.value as Role)}>{roles.map((item) => <option key={item}>{item}</option>)}</select></label><button className="primary" onClick={onConnect} disabled={!token}>Open console</button><small>Prototype access. Credentials are held in memory and never embedded in the frontend bundle.</small></div></div> }
function Overview({ summary, queueCount }: { summary?: import("./types").Summary; queueCount: number }) { const counts = summary?.counts ?? {}; return <><section className="metric-grid">{[["Active verified hazards", counts.active ?? 0, "Live eligible records"], ["Pending verification", queueCount, "Requires authorized review"], ["Under investigation", counts.under_investigation ?? 0, "Closed-loop follow-up"], ["Expired unresolved", counts.expired ?? 0, "Not automatically resolved"]].map(([label, value, hint]) => <article className="metric" key={String(label)}><span>{label}</span><strong>{String(value)}</strong><small>{hint}</small></article>)}</section><div className="two-column"><section className="panel"><div className="panel-head"><div><h2>Operational map</h2><small>Road-level metadata only · no raw CCTV</small></div><span className="badge amber">Synthetic prototype</span></div><MapPanel hazards={[]} /></section><section className="panel"><div className="panel-head"><div><h2>Recent authorized activity</h2><small>{summary?.data_freshness ?? "Unavailable"}</small></div></div>{summary?.recent_activity?.length ? summary.recent_activity.map((item, index) => <div className="activity" key={index}><span className="dot blue"/><div><strong>{String(item.action_type ?? "Action")}</strong><small>{String(item.outcome ?? "Recorded")}</small></div></div>) : <Empty text="No activity data available" />}</section></div></> }
function Queue({ hazards, client }: { hazards: import("./types").Hazard[]; client: ApiClient }) { return <section className="panel"><div className="panel-head"><div><h2>Verification queue</h2><small>Unverified observations remain ineligible for public advisories</small></div></div>{hazards.length ? hazards.map((hazard) => <div className="hazard-row" key={hazard.hazard_id}><div><strong>{hazard.hazard_type.replaceAll("_", " ")}</strong><small>{hazard.segment_id} · {hazard.direction} · {hazard.source_health}</small><p>{hazard.assurance.explanation}</p></div><div className="row-actions"><span className="badge amber">{hazard.lifecycle_status}</span><button onClick={() => void client.verify(hazard.hazard_id, "Authorized dashboard review")}>Verify</button></div></div>) : <Empty text="No pending observations returned" />}</section> }
function Tasks({ tasks }: { tasks: import("./types").Task[] }) { return <section className="panel"><div className="panel-head"><div><h2>Maintenance tasks</h2><small>Task completion never resolves a hazard automatically</small></div></div>{tasks.length ? tasks.map((task) => <div className="hazard-row" key={task.task_id}><div><strong>{task.task_id} · {task.category}</strong><small>{task.road_segment_id} · {task.priority}</small></div><span className="badge blue-badge">{task.state}</span></div>) : <Empty text="No maintenance tasks returned" />}</section> }
function Coverage({ summary }: { summary?: import("./types").Summary }) { return <section className="panel"><h2>Coverage intelligence</h2><p className="muted">Unknown coverage is not safe coverage. Road-length, source availability and monitored-time metrics remain separate.</p>{summary?.coverage?.length ? summary.coverage.map((item, index) => <div className="hazard-row" key={index}><div><strong>{String(item.source_id ?? "source")}</strong><small>{String(item.state ?? "unknown")}</small></div><span className="badge">{String(item.source_health ?? "unknown")}</span></div>) : <Empty text="Coverage data unavailable" />}</section> }
function Analytics({ summary, speed }: { summary?: import("./types").Summary; speed?: import("./types").SpeedAnalytics }) {
  const counts = Object.entries(summary?.counts ?? {});
  const peak = Math.max(0, ...counts.map(([, value]) => value));
  return <section className="panel analytics">
    <h2>Safety analytics</h2>
    <p className="muted">Only actual backend aggregates are shown. No crash-risk or accident-reduction claim is calculated.</p>
    {counts.length ? <div className="status-chart" role="list" aria-label="Hazards by status">
      {counts.map(([key, value]) => <div className="status-column" role="listitem" key={key}>
        {peak > 0 && <div className="status-track" aria-hidden="true">
          <div style={{ height: `${value / peak * 100}%` }} />
        </div>}
        <strong>{value}</strong>
        <span>{key.replaceAll("_", " ")}</span>
      </div>)}
    </div> : <Empty text="Hazard counts unavailable" />}
    <h3>Anonymous speed aggregates</h3>
    {speed ? <div className="speed-summary">
      <div><strong>{speed.total_measurements}</strong>Total</div>
      <div><strong>{speed.within_limit}</strong>Within limit</div>
      <div><strong>{speed.above_limit}</strong>Above limit</div>
      <div><strong>{speed.uncertain}</strong>Uncertain</div>
      <small>{speed.data_freshness} · synthetic</small>
    </div> : <Empty text="Speed aggregate data unavailable" />}
  </section>;
}
function AuditPanel({ items }: { items: import("./types").Audit[] }) { return <section className="panel"><h2>Restricted audit centre</h2>{items.length ? items.map((item) => <div className="activity" key={item.action_id}><span className="dot blue"/><div><strong>{item.action_type} · {item.record_id}</strong><small>{item.actor_role} · {item.reason}</small></div></div>) : <Empty text="No audit records returned" />}</section> }
function Empty({ text }: { text: string }) { return <div className="empty"><strong>{text}</strong><span>Unavailable data is not treated as zero.</span></div> }
