import { useEffect, useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import type { Role } from "./types";
import { ApiClient } from "./api";
import { MapPanel } from "./MapPanel";
import { DrivingMode } from "./DrivingMode";
import { VideoDemo } from "./VideoDemo";
import { SignboardSimulator } from "./SignboardSimulator";
import { TAMIL_NADU_HAZARDS } from "./tamilNaduHazards";
import history from "./history/accident-history.json";

const navigation = [
  ["Overview","M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z"],
  ["Verification queue","M9 5H4v16h16V5h-5 M9 3h6v4H9z M8 14l3 3 5-6"],
  ["Driving mode","M5 17H3v-5l2-5h14l2 5v5h-2 M7 17a2 2 0 1 0 4 0 M13 17a2 2 0 1 0 4 0 M5 12h14"],
  ["Hazard detection demo","M3 5h13v14H3z M16 10l6-4v12l-6-4"],
  ["Maintenance","M21 6a6 6 0 0 1-8 8l-7 7-3-3 7-7a6 6 0 0 1 8-8l-4 4 3 3z"],
  ["Coverage","M12 12h.01 M8 8a6 6 0 0 0 0 8 M16 8a6 6 0 0 1 0 8 M5 5a10 10 0 0 0 0 14 M19 5a10 10 0 0 1 0 14"],
  ["Analytics","M3 3v18h18 M8 16v-5 M13 16V5 M18 16V9"],
  ["Audit Logs","M12 2l9 4v6q-1 7-9 10-8-3-9-10V6z M8 12l3 3 5-6"],
  ["Digital signboard","M3 18a10 10 0 1 1 18 0H3z M12 14l5-6 M7 11l-1-1 M12 7V5"]
];

function Icon({path}: {path: string}) {
  return <svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round"><path d={path}/></svg>;
}

function Brand({ collapsed, onToggle }: { collapsed: boolean; onToggle: () => void }) {
  return (
    <div className="brand">
      <div
        style={{ display: "flex", alignItems: "center", gap: 10, minWidth: 0, cursor: collapsed ? "pointer" : "default" }}
        onClick={collapsed ? onToggle : undefined}
        title={collapsed ? "Expand sidebar" : undefined}
      >
        <img
          src={import.meta.env.BASE_URL + "road-sentinel-logo.png"}
          alt="Road Sentinel"
          style={{ width: 38, height: 38, borderRadius: 10, background: "#fff", objectFit: "contain", flexShrink: 0 }}
        />
        <div className="brand-text">
          <strong style={{ display: "block", fontSize: 15, lineHeight: 1.15 }}>Road Sentinel</strong>
          <small style={{ color: "#94a3b8", fontSize: 11 }}>Authority Console</small>
        </div>
      </div>
      {!collapsed && (
        <button type="button" className="sidebar-toggle" onClick={onToggle} title="Collapse sidebar" aria-label="Collapse sidebar">
          «
        </button>
      )}
    </div>
  );
}

function readTab() {
  const value = new URLSearchParams(window.location.search).get("tab");
  if (value === "Signboard simulator" || value === "Rural speeds") return "Digital signboard";
  if (value === "Video demo") return "Hazard detection demo";
  if (value === "Audit centre") return "Audit Logs";
  return navigation.find(([name]) => name === value)?.[0] ?? "Overview";
}

export default function App() {
  const token = import.meta.env.VITE_DEMO_ADMIN_TOKEN || "local-synthetic-admin";
  const role: Role = "system_administrator";
  const [tab, setTab] = useState(readTab);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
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
  const client = useMemo(() => new ApiClient(import.meta.env.VITE_API_URL || "http://127.0.0.1:8000", token, role), [token, role]);
  const summary = useQuery({ queryKey: ["summary", role], queryFn: () => client.summary(), refetchInterval: 30000 });
  const queue = useQuery({ queryKey: ["queue", role], queryFn: () => client.queue(), refetchInterval: 30000 });
  const tasks = useQuery({ queryKey: ["tasks", role], queryFn: () => client.tasks() });
  const audit = useQuery({ queryKey: ["audit", role], queryFn: () => client.audit() });
  const speedAnalytics = useQuery({ queryKey: ["speed-analytics", role], queryFn: () => client.speedAnalytics() });
  const error = summary.error || queue.error || tasks.error;
  const refreshing = summary.isFetching || queue.isFetching || speedAnalytics.isFetching;
  const lastUpdated = summary.data?.generated_at ? new Date(summary.data.generated_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) : null;
  return <div className={`app-shell${sidebarCollapsed ? " sidebar-collapsed" : ""}`}>
    <aside>
      <Brand collapsed={sidebarCollapsed} onToggle={() => setSidebarCollapsed(c => !c)}/>
      <nav aria-label="Console">
        {navigation.map(([item, path]) => <button className={tab === item ? "nav-active" : ""} aria-current={tab === item ? "page" : undefined}
          onClick={() => navigate(item)} key={item} title={item}><Icon path={path}/><span>{item}</span></button>)}
      </nav>
      <div className="sidebar-foot">
        <span>Road Sentinel · Demo</span>
      </div>
    </aside>
    <main>
      <header>
        <div><p className="eyebrow">Road safety operations</p><h1>{tab}</h1></div>
        <div className="header-status">
          <span className={`dot ${error ? "red" : ""}`} aria-hidden="true"/>
          <span className="environment">{error ? "Offline · Data unavailable" : `Online · ${summary.data?.data_freshness ?? "Connecting"}${lastUpdated ? ` · Updated ${lastUpdated}` : ""}`}</span>
          <button className="ghost" disabled={refreshing} onClick={() => {
            void summary.refetch(); void queue.refetch(); void speedAnalytics.refetch(); void tasks.refetch(); void audit.refetch();
          }}><Icon path="M20 10a8 8 0 1 0-1 7 M20 4v6h-6"/>{refreshing ? "Refreshing…" : "Refresh"}</button>
        </div>
      </header>
      {(tab === "Digital signboard" || tab === "Signboard simulator" || tab === "Rural speeds") && <SignboardSimulator client={client} />}
      {error && <div className="error-banner">Backend unavailable. Live dashboard values are not shown. <button onClick={() => {
        void summary.refetch(); void queue.refetch(); void speedAnalytics.refetch(); void tasks.refetch(); void audit.refetch();
      }}>Retry</button></div>}
      {tab === "Overview" && <Overview summary={summary.data} queueCount={queue.isSuccess ? queue.data.length : undefined} onNavigate={navigate} />}
      {tab === "Verification queue" && <Queue hazards={queue.data ?? []} client={client} />}
      {tab === "Driving mode" && <DrivingMode />}
      {tab === "Hazard detection demo" && <VideoDemo client={client} />}
      {tab === "Maintenance" && <Tasks tasks={tasks.data ?? []} />}
      {tab === "Coverage" && <Coverage summary={summary.data} />}
      {tab === "Analytics" && <Analytics summary={summary.data} speed={speedAnalytics.data} />}
      {tab === "Audit Logs" && <AuditPanel items={audit.data ?? []} />}
    </main>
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
            This prototype is designed to work in Tamil Nadu state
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

function Overview({ summary, queueCount, onNavigate }: { summary?: import("./types").Summary; queueCount?: number; onNavigate: (tab: string) => void }) {
  const highCount = TAMIL_NADU_HAZARDS.filter(h => h.severity === "High").length;
  const mediumCount = TAMIL_NADU_HAZARDS.filter(h => h.severity === "Medium").length;

  return <>
    {queueCount != null && queueCount > 0 && (
      <div className="urgent-banner" role="region" aria-label="Pending reviews">
        <div>
          <strong>{queueCount} {queueCount === 1 ? "hazard awaits" : "hazards await"} operator verification</strong>
          <small>Unverified detections remain suppressed until reviewed by an authorized officer.</small>
        </div>
        <button className="primary" onClick={() => onNavigate("Verification queue")}>Review Hazards →</button>
      </div>
    )}
    <section className="panel" style={{ marginBottom: 20 }}>
      <MapPanel showLocation={false} />
    </section>
    <section className="panel" aria-label="Accident and hazard numerical history">
      <div className="panel-head">
        <div>
          <h2>Accident &amp; Hazard History (Numerical Summary)</h2>
          <small>Published 4-district crash statistics ({history.districtPeriod}) &amp; current hazard counts</small>
        </div>
        <a className="badge blue-badge" href={history.districtSource} target="_blank" rel="noopener noreferrer">TNSTA Report · p. 13</a>
      </div>
      <div className="history-kpis">
        <div className="history-kpi">
          <span>Total Crashes (4 Districts)</span>
          <strong>{history.districts.reduce((sum, d) => sum + d.crashes, 0).toLocaleString("en-IN")}</strong>
          <small>{history.districtPeriod}</small>
        </div>
        <div className="history-kpi">
          <span>Total Fatalities (4 Districts)</span>
          <strong>{history.districts.reduce((sum, d) => sum + d.deaths, 0).toLocaleString("en-IN")}</strong>
          <small>Published district totals</small>
        </div>
        <div className="history-kpi">
          <span>Simulated Tamil Nadu Hazards</span>
          <strong>{TAMIL_NADU_HAZARDS.length}</strong>
          <small>{highCount} high · {mediumCount} medium severity</small>
        </div>
        <div className="history-kpi">
          <span>Live System Hazard Records</span>
          <strong>{Object.values(summary?.counts ?? {}).reduce((a, b) => a + b, 0)}</strong>
          <small>{summary?.counts?.active ?? 0} active · {summary?.counts?.resolved ?? 0} resolved · {summary?.counts?.expired ?? 0} expired</small>
        </div>
      </div>
      <div className="history-table-wrap">
        <table className="history-table">
          <thead>
            <tr>
              <th>District</th>
              <th>Published Crashes</th>
              <th>Published Fatalities</th>
              <th>Simulated Hazards</th>
            </tr>
          </thead>
          <tbody>
            {history.districts.map(d => {
              const norm = d.name.replace(" City", "").replace("Thiruvallur", "Tiruvallur").replace("Kancheepuram", "Kancheepuram");
              const simCount = TAMIL_NADU_HAZARDS.filter(h => h.district === norm).length;
              return (
                <tr key={d.name}>
                  <td><strong>{d.name}</strong></td>
                  <td>{d.crashes.toLocaleString("en-IN")}</td>
                  <td>{d.deaths.toLocaleString("en-IN")}</td>
                  <td>{simCount}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </section>
  </>;
}
function Queue({ hazards, client }: { hazards: import("./types").Hazard[]; client: ApiClient }) {
  const [query, setQuery] = useState("");
  const [severityFilter, setSeverityFilter] = useState("all");
  const filtered = hazards.filter(h => {
    if (severityFilter !== "all" && h.severity !== severityFilter) return false;
    if (!query.trim()) return true;
    const q = query.toLowerCase();
    return h.segment_id.toLowerCase().includes(q) || h.hazard_type.toLowerCase().includes(q) || h.direction.toLowerCase().includes(q);
  });
  return <section className="panel">
    <div className="panel-head">
      <div><h2>Verification queue</h2><small>Unverified observations remain ineligible for public advisories</small></div>
      <span className="badge amber">{filtered.length} awaiting review</span>
    </div>
    <div className="filter-bar">
      <input type="search" placeholder="Search corridor, hazard type, or direction…" value={query} onChange={e => setQuery(e.target.value)} aria-label="Search verification queue"/>
      <select value={severityFilter} onChange={e => setSeverityFilter(e.target.value)} aria-label="Filter by severity">
        <option value="all">All severities</option>
        <option value="high">High severity</option>
        <option value="medium">Medium severity</option>
      </select>
    </div>
    {filtered.length ? filtered.map((hazard) => <div className="hazard-row" key={hazard.hazard_id}><div><strong>{hazard.hazard_type.replaceAll("_", " ")}</strong><small>{hazard.segment_id} · {hazard.direction} · {hazard.source_health}</small><p>{hazard.assurance.explanation}</p></div><div className="row-actions"><span className="badge amber">Awaiting verification</span><button onClick={() => void client.verify(hazard.hazard_id, "Authorized dashboard review")}>Verify</button></div></div>) : <Empty text="No pending observations match your filter" />}
  </section>;
}
const taskLabels: Record<string, string> = {
  obstruction_clearance: "Obstruction clearance",
  field_inspection: "Field inspection",
  signage_audit: "Signage audit",
  assigned: "Team assigned",
  under_investigation: "Inspection in progress",
  awaiting_resolution_verification: "Awaiting clearance check",
  completed: "Completed",
};
function formatLabel(value: string) {
  return taskLabels[value] ?? value.replaceAll("_", " ").replace(/^\w/, (c) => c.toUpperCase());
}
function Tasks({ tasks }: { tasks: import("./types").Task[] }) {
  return <section className="panel">
    <div className="panel-head">
      <div><h2>Maintenance tasks</h2><small>Field dispatch and follow-up · Task completion never resolves a hazard automatically</small></div>
    </div>
    {tasks.length ? tasks.map((task) => {
      const latestNote = task.progress_notes[task.progress_notes.length - 1] ?? task.resolution_evidence_summary;
      const priorityText = task.priority.replace(/^\w/, (c) => c.toUpperCase()) + " priority";
      return <div className="hazard-row" key={task.task_id}>
        <div>
          <strong>{formatLabel(task.category)} — {task.road_segment_id.replaceAll("-", " ")}</strong>
          <small>{[task.task_id, task.assigned_team ? `Assigned to ${task.assigned_team}` : null, task.target_response_minutes ? `Target ${task.target_response_minutes} min` : null, priorityText].filter(Boolean).join(" · ")}</small>
          {latestNote && <p>{latestNote}</p>}
        </div>
        <span className={`badge ${task.state === "awaiting_resolution_verification" ? "amber" : "blue-badge"}`}>{formatLabel(task.state)}</span>
      </div>;
    }) : <Empty text="No maintenance tasks returned" />}
  </section>;
}
function Coverage({ summary }: { summary?: import("./types").Summary }) {
  const badgeFor = (health: string) => health === "healthy" ? "green-badge" : health === "degraded" ? "amber" : "grey-badge";
  return <section className="panel"><h2>Maintenance &amp; Coverage Overview</h2><p className="muted">Unknown coverage is not safe coverage. Road-length, source availability and monitored-time metrics remain separate.</p>{summary?.coverage?.length ? summary.coverage.map((item, index) => <div className="hazard-row" key={index}><div><strong>{String(item.source_id ?? "source")}</strong><small>{String(item.state ?? "unknown").replaceAll("_", " ")}</small></div><span className={`badge ${badgeFor(String(item.source_health ?? ""))}`}>{String(item.source_health ?? "unknown")}</span></div>) : <Empty text="Coverage data unavailable" />}</section>;
}
const STATUS_META: Record<string, { color: string; description: string }> = {
  detected: { color: "#64748b", description: "Initial AI detection awaiting queue intake." },
  pending_verification: { color: "#d97706", description: "Held for authorized operator verification before public warning." },
  verified: { color: "#0284c7", description: "Verified by operator and eligible for publication." },
  active: { color: "#0f766e", description: "Currently published on upstream digital signboards." },
  under_investigation: { color: "#4f46e5", description: "Field patrol or maintenance unit investigating on site." },
  resolved: { color: "#10b981", description: "Hazard clearance verified and warning withdrawn." },
  expired: { color: "#94a3b8", description: "Observation window expired without resolution confirmation." },
  rejected: { color: "#dc2626", description: "Suppressed as false positive or non-qualifying event." },
};

function Analytics({ summary, speed }: { summary?: import("./types").Summary; speed?: import("./types").SpeedAnalytics }) {
  const [selectedStatus, setSelectedStatus] = useState<string>("active");
  const counts = Object.entries(summary?.counts ?? {});
  const totalHazards = counts.reduce((sum, [, v]) => sum + v, 0);
  const peak = Math.max(0, ...counts.map(([, value]) => value));
  const selectedEntry = counts.find(([k]) => k === selectedStatus) ?? counts[0];
  const withinPct = speed && speed.total_measurements ? Math.round(speed.within_limit / speed.total_measurements * 100) : 0;
  const abovePct = speed && speed.total_measurements ? Math.round(speed.above_limit / speed.total_measurements * 100) : 0;
  const uncertainPct = speed && speed.total_measurements ? Math.max(0, 100 - withinPct - abovePct) : 0;

  return <section className="panel analytics">
    <div className="panel-head">
      <div>
        <h2>Safety analytics</h2>
        <p className="muted" style={{ margin: "4px 0 0" }}>Interactive breakdown of {totalHazards} synthetic &amp; live hazard records across lifecycle stages.</p>
      </div>
      <span className="badge green-badge">{totalHazards} total records</span>
    </div>
    {counts.length ? <>
      <div className="status-chart" role="list" aria-label="Hazards by status">
        {counts.map(([key, value]) => {
          const meta = STATUS_META[key] ?? { color: "#0d9488", description: "Lifecycle status." };
          const pct = totalHazards ? Math.round(value / totalHazards * 100) : 0;
          const isSelected = selectedEntry?.[0] === key;
          return <button type="button" className={`status-column status-btn${isSelected ? " selected" : ""}`} role="listitem" key={key} onClick={() => setSelectedStatus(key)}>
            {peak > 0 && <div className="status-track" aria-hidden="true">
              <div style={{ height: `${value / peak * 100}%`, background: meta.color }} />
            </div>}
            <strong>{value}</strong>
            <span>{key.replaceAll("_", " ")}</span>
            <small>{pct}%</small>
          </button>;
        })}
      </div>
      {selectedEntry && (
        <div className="analytics-detail" role="status">
          <span className="legend-dot" style={{ background: (STATUS_META[selectedEntry[0]] ?? { color: "#0d9488" }).color }} />
          <div>
            <strong>{selectedEntry[0].replaceAll("_", " ").replace(/^\w/, c => c.toUpperCase())}: {selectedEntry[1]} {selectedEntry[1] === 1 ? "record" : "records"}</strong>
            <small>{(STATUS_META[selectedEntry[0]] ?? { description: "" }).description}</small>
          </div>
        </div>
      )}
    </> : <Empty text="Hazard counts unavailable" />}
    <h3>Anonymous speed aggregates</h3>
    {speed ? <>
      <div className="speed-bar" aria-label="Speed distribution bar">
        <div style={{ width: `${withinPct}%`, background: "#10b981" }} title={`Within limit: ${speed.within_limit} (${withinPct}%)`} />
        <div style={{ width: `${abovePct}%`, background: "#dc2626" }} title={`Above limit: ${speed.above_limit} (${abovePct}%)`} />
        <div style={{ width: `${uncertainPct}%`, background: "#f59e0b" }} title={`Uncertain: ${speed.uncertain} (${uncertainPct}%)`} />
      </div>
      <div className="speed-summary">
        <div><strong>{speed.total_measurements}</strong>Total measurements</div>
        <div><strong style={{ color: "#047857" }}>{speed.within_limit}</strong>Within limit ({withinPct}%)</div>
        <div><strong style={{ color: "#b91c1c" }}>{speed.above_limit}</strong>Above limit ({abovePct}%)</div>
        <div><strong style={{ color: "#b45309" }}>{speed.uncertain}</strong>Uncertain ({uncertainPct}%)</div>
        <small>{speed.data_freshness} · synthetic</small>
      </div>
    </> : <Empty text="Speed aggregate data unavailable" />}
  </section>;
}
function AuditPanel({ items }: { items: import("./types").Audit[] }) {
  const [query, setQuery] = useState("");
  const filtered = items.filter(item => {
    if (!query.trim()) return true;
    const q = query.toLowerCase();
    return item.action_type.toLowerCase().includes(q) || item.record_id.toLowerCase().includes(q) || item.reason.toLowerCase().includes(q) || item.actor_role.toLowerCase().includes(q);
  });
  return <section className="panel">
    <div className="panel-head"><div><h2>Audit Logs</h2><small>Chronological record of operator verifications, dispatches, and coverage checks</small></div></div>
    <div className="filter-bar"><input type="search" placeholder="Search audit action, record ID, or reason…" value={query} onChange={e => setQuery(e.target.value)} aria-label="Search audit logs"/></div>
    {filtered.length ? filtered.map((item) => <div className="activity" key={item.action_id}><span className="dot blue"/><div><strong>{item.action_type.replaceAll("_", " ")} · {item.record_id}</strong><small>{item.actor_role.replaceAll("_", " ")} · {item.reason}</small></div></div>) : <Empty text="No audit records match your search" />}
  </section>;
}
function Empty({ text }: { text: string }) { return <div className="empty"><strong>{text}</strong><span>Unavailable data is not treated as zero.</span></div> }
