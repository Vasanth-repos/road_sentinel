import { useEffect, useMemo, useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import type { Role } from "./types";
import { ApiClient } from "./api";
import { MapPanel } from "./MapPanel";
import { DrivingMode } from "./DrivingMode";
import { VideoDemo } from "./VideoDemo";
import { SignboardSimulator } from "./SignboardSimulator";

const roles: Role[] = ["system_administrator", "traffic_authority_operator", "maintenance_coordinator", "safety_analyst", "auditor"];

const navigation = [
  ["Overview","M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z"],
  ["Verification queue","M9 5H4v16h16V5h-5 M9 3h6v4H9z M8 14l3 3 5-6"],
  ["Map monitoring","M3 5l6-2 6 3 6-2v15l-6 2-6-3-6 2z M9 3v15 M15 6v15"],
  ["Driving mode","M5 17H3v-5l2-5h14l2 5v5h-2 M7 17a2 2 0 1 0 4 0 M13 17a2 2 0 1 0 4 0 M5 12h14"],
  ["Video demo","M3 5h13v14H3z M16 10l6-4v12l-6-4"],
  ["Maintenance","M21 6a6 6 0 0 1-8 8l-7 7-3-3 7-7a6 6 0 0 1 8-8l-4 4 3 3z"],
  ["Coverage","M12 12h.01 M8 8a6 6 0 0 0 0 8 M16 8a6 6 0 0 1 0 8 M5 5a10 10 0 0 0 0 14 M19 5a10 10 0 0 1 0 14"],
  ["Analytics","M3 3v18h18 M8 16v-5 M13 16V5 M18 16V9"],
  ["Audit centre","M12 2l9 4v6q-1 7-9 10-8-3-9-10V6z M8 12l3 3 5-6"],
  ["Rural speeds","M3 18a10 10 0 1 1 18 0H3z M12 14l5-6 M7 11l-1-1 M12 7V5"]
];

function Icon({path}: {path: string}) {
  return <svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round"><path d={path}/></svg>;
}

function Brand() {
  return (
    <div className="brand" style={{ display: "flex", alignItems: "center", gap: 10 }}>
      <img
        src={import.meta.env.BASE_URL + "road-sentinel-logo.png"}
        alt="Road Sentinel"
        style={{ width: 42, height: 42, borderRadius: 10, background: "#fff", objectFit: "contain", flexShrink: 0 }}
      />
      <div>
        <strong style={{ display: "block", fontSize: 16, lineHeight: 1.15 }}>Road Sentinel</strong>
        <small style={{ color: "#9fb3c7", fontSize: 11 }}>Safety console</small>
      </div>
    </div>
  );
}

function readTab() {
  const value = new URLSearchParams(window.location.search).get("tab");
  if (value === "Signboard simulator") return "Rural speeds";
  return navigation.find(([name]) => name === value)?.[0] ?? "Overview";
}

export default function App() {
  const defaultDevToken = import.meta.env.DEV ? (import.meta.env.VITE_DEMO_ADMIN_TOKEN ?? "") : "";
  const [token, setToken] = useState(defaultDevToken); const [role, setRole] = useState<Role>("traffic_authority_operator"); const [connected, setConnected] = useState(false); const [tab, setTab] = useState(readTab);
  const cache = useQueryClient();
  const [checking, setChecking] = useState(false);
  const [loginError, setLoginError] = useState("");
  const [session, setSession] = useState(0);
  const [welcomeOpen, setWelcomeOpen] = useState(true);
  useEffect(() => {
    if (!welcomeOpen) return;
    const onKey = (e: KeyboardEvent) => { if (e.key === "Escape") setWelcomeOpen(false); };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [welcomeOpen]);
  useEffect(() => {
    const restore = () => setTab(readTab());
    window.addEventListener("popstate", restore);
    return () => window.removeEventListener("popstate", restore);
  }, []);
  function navigate(item: string) {
    if (tab === item) return;
    const url = new URL(window.location.href);
    url.searchParams.set("tab", item);
    window.history.pushState(null, "", url);
    setTab(item);
  }
  function signOut() {
    setConnected(false);
    setToken("");
    setLoginError("");
    cache.clear();
  }
  const client = useMemo(() => new ApiClient(import.meta.env.VITE_API_URL || "http://127.0.0.1:8000", token, role), [token, role]);
  const summary = useQuery({ queryKey: ["summary", session, role], queryFn: () => client.summary(), enabled: connected && token.length > 0, refetchInterval: 30000 });
  const queue = useQuery({ queryKey: ["queue", session, role], queryFn: () => client.queue(), enabled: connected && token.length > 0, refetchInterval: 30000 });
  const tasks = useQuery({ queryKey: ["tasks", session, role], queryFn: () => client.tasks(), enabled: connected && token.length > 0 });
  const audit = useQuery({ queryKey: ["audit", session, role], queryFn: () => client.audit(), enabled: connected && token.length > 0 && ["auditor", "system_administrator", "safety_analyst"].includes(role) });
  const speedAnalytics = useQuery({ queryKey: ["speed-analytics", session, role], queryFn: () => client.speedAnalytics(), enabled: connected && token.length > 0 });
  const accessForm = <Login token={token} setToken={setToken} role={role} setRole={setRole} checking={checking} error={loginError} onConnect={async () => {
    if (checking) return;
    setChecking(true);
    setLoginError("");
    try {
      const initial = await client.summary(AbortSignal.timeout(10000));
      cache.setQueryData(["summary", session + 1, role], initial);
      setSession(session + 1);
      setConnected(true);
    } catch {
      setLoginError("Could not open the console. Check the API connection, role and token.");
    } finally {
      setChecking(false);
    }
  }} />;
  const error = summary.error || queue.error || tasks.error;
  const refreshing = summary.isFetching || queue.isFetching || speedAnalytics.isFetching;
  return <div className="app-shell">
    <aside>
      <Brand/>
      <nav aria-label="Console">
        {navigation.map(([item, path]) => <button className={tab === item ? "nav-active" : ""} aria-current={tab === item ? "page" : undefined}
          onClick={() => navigate(item)} key={item}><Icon path={path}/>{item}</button>)}
      </nav>
      <div className="sidebar-foot">
        <span>{connected ? role.replaceAll("_", " ") : "Public workspace"}</span>
        {connected && <button onClick={signOut}><Icon path="M10 4H4v16h6 M9 12h12 M17 8l4 4-4 4"/>Sign out</button>}
      </div>
    </aside>
    <main>
      <header>
        <div><p className="eyebrow">Road safety operations</p><h1>{tab}</h1></div>
        <div className="header-status">
          <span className="environment">{!connected ? "Public view" : error ? "Data unavailable" : summary.data?.data_freshness ?? "Connecting"}</span>
          {connected && <button className="ghost" disabled={refreshing} onClick={() => {
            void summary.refetch(); void queue.refetch(); void speedAnalytics.refetch(); void tasks.refetch();
            if (audit.isEnabled) void audit.refetch();
          }}><Icon path="M20 10a8 8 0 1 0-1 7 M20 4v6h-6"/>{refreshing ? "Syncing" : "Refresh"}</button>}
        </div>
      </header>
      {!connected ? tab === "Driving mode" ? <DrivingMode /> : (tab === "Overview" || tab === "Map monitoring") ? <section className="panel public-map"><div className="panel-head"><div><h2>Regional road map</h2><small>Online India roads &amp; districts · Offline four-district atlas</small></div></div><MapPanel key={tab} showLocation={tab === "Map monitoring"} /></section> : accessForm : <>{(tab === "Signboard simulator" || tab === "Rural speeds") && <SignboardSimulator client={client} />}
      {error && <div className="error-banner">Backend unavailable or unauthorized. Live dashboard values are not shown. <button onClick={signOut}>Change credentials</button></div>}{tab === "Overview" && <Overview summary={summary.data} queueCount={queue.isSuccess ? queue.data.length : undefined} />} {tab === "Verification queue" && <Queue hazards={queue.data ?? []} client={client} />} {tab === "Map monitoring" && <MapPanel />} {tab === "Driving mode" && <DrivingMode />} {tab === "Video demo" && <VideoDemo client={client} />} {tab === "Maintenance" && <Tasks tasks={tasks.data ?? []} />} {tab === "Coverage" && <Coverage summary={summary.data} />} {tab === "Analytics" && <Analytics summary={summary.data} speed={speedAnalytics.data} />} {tab === "Audit centre" && <AuditPanel items={audit.data ?? []} />}</>} </main>
    {welcomeOpen && (
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby="welcome-title"
        style={{
          position: "fixed",
          inset: 0,
          zIndex: 2000,
          background: "rgba(16, 36, 61, 0.55)",
          display: "grid",
          placeItems: "center",
          padding: 20,
        }}
      >
        <div
          style={{
            width: "min(460px, 100%)",
            background: "#fff",
            borderRadius: 16,
            padding: 24,
            boxShadow: "0 20px 60px rgba(7, 21, 35, 0.32)",
            display: "grid",
            gap: 12,
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <img
              src={import.meta.env.BASE_URL + "road-sentinel-logo.png"}
              alt="Road Sentinel"
              style={{ width: 40, height: 40, borderRadius: 10, objectFit: "contain" }}
            />
            <div>
              <p className="eyebrow" style={{ margin: 0 }}>Welcome to Road Sentinel</p>
              <h2 id="welcome-title" style={{ marginTop: 2 }}>Prototype scope</h2>
            </div>
          </div>
          <p style={{ margin: 0, lineHeight: 1.5, color: "#233c52" }}>
            This prototype is designed to work in four districts of Tamil Nadu: Chennai, Tiruvallur, Kancheepuram, and Chengalpattu.
          </p>
          <button
            type="button"
            className="primary"
            autoFocus
            onClick={() => setWelcomeOpen(false)}
            style={{ justifySelf: "end", padding: "10px 20px", borderRadius: 10, cursor: "pointer" }}
          >
            Continue
          </button>
        </div>
      </div>
    )}
  </div>;
}

function Login({ token, setToken, role, setRole, onConnect, checking, error }: { token: string; setToken: (value: string) => void; role: Role; setRole: (value: Role) => void; onConnect: () => void; checking: boolean; error: string }) { return <div className="panel operator-access"><form className="login-card" onSubmit={e=>{ e.preventDefault(); if(token) onConnect(); }}>
      <h2>Operator access</h2>
      <p>This tool requires your assigned role and access token.</p>
      {error && <p role="alert">{error}</p>}
      <label>Role<select disabled={checking} value={role} onChange={e=>setRole(e.target.value as Role)}>
        {roles.map(item=><option key={item} value={item}>{item.replaceAll("_"," ")}</option>)}
      </select></label>
      <label>Admin token<input disabled={checking} type="password" autoComplete="current-password" value={token} onChange={e=>setToken(e.target.value)} placeholder="Enter your token" required/></label>
      <button className="primary" disabled={!token || checking}>{checking ? "Checking access…" : "Unlock tool"} <Icon path="M4 12h16 M14 6l6 6-6 6"/></button>
      <small>Prototype access. Credentials are held in memory only.</small>
    </form>
  </div>
}

function Overview({ summary, queueCount }: { summary?: import("./types").Summary; queueCount?: number }) { const counts = summary?.counts ?? {}; return <><section className="metric-grid">{[["Active verified hazards", counts.active ?? 0, "Live eligible records"], ["Pending verification", queueCount, "Requires authorized review"], ["Under investigation", counts.under_investigation ?? 0, "Closed-loop follow-up"], ["Expired unresolved", counts.expired ?? 0, "Not automatically resolved"]].map(([label, value, hint], i) => <article className="metric" key={String(label)}><span><Icon path={navigation[[7,1,5,4][i]][1]}/>{label}</span><strong>{summary && value != null ? String(value) : "\u2014"}</strong><small>{hint}</small></article>)}</section><div className="two-column"><section className="panel"><div className="panel-head"><div><h2>Crash history</h2><small>Published reports · Historical data</small></div><span className="badge amber">Archive</span></div><MapPanel showLocation={false} /></section><section className="panel"><div className="panel-head"><div><h2>Recent authorized activity</h2><small>{summary?.data_freshness ?? "Unavailable"}</small></div></div>{summary?.recent_activity?.length ? summary.recent_activity.map((item, index) => <div className="activity" key={index}><span className="dot blue"/><div><strong>{String(item.action_type ?? "Action")}</strong><small>{String(item.outcome ?? "Recorded")}</small></div></div>) : <Empty text="No activity data available" />}</section></div></> }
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
