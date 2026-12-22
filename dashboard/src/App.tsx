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
      {tab === "Overview" && <Overview summary={summary.data} />}
      {tab === "Verification queue" && <Queue hazards={queue.data ?? []} client={client} onRefresh={() => { void queue.refetch(); void summary.refetch(); void tasks.refetch(); }} />}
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

function Overview({ summary }: { summary?: import("./types").Summary }) {
  const highCount = TAMIL_NADU_HAZARDS.filter(h => h.severity === "High").length;
  const mediumCount = TAMIL_NADU_HAZARDS.filter(h => h.severity === "Medium").length;

  return <>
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
function Queue({ hazards, client, onRefresh }: { hazards: import("./types").Hazard[]; client: ApiClient; onRefresh: () => void }) {
  const [query, setQuery] = useState("");
  const [severityFilter, setSeverityFilter] = useState("all");
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<string>("");

  const filtered = hazards.filter(h => {
    if (severityFilter !== "all" && h.severity !== severityFilter) return false;
    if (!query.trim()) return true;
    const q = query.toLowerCase();
    return h.segment_id.toLowerCase().includes(q) || h.evidence_summary.toLowerCase().includes(q) || h.direction.toLowerCase().includes(q);
  });

  async function handleVerify(hazardId: string) {
    setBusyId(hazardId);
    setFeedback("");
    try {
      await client.verify(hazardId, "Authorized dashboard review");
      setFeedback(`Verified ${hazardId} and updated publication eligibility.`);
      if (selectedId === hazardId) setSelectedId(null);
      onRefresh();
    } catch (e) {
      setFeedback(e instanceof Error ? e.message : "Verification failed");
    } finally {
      setBusyId(null);
    }
  }

  async function handleDispatch(hazardId: string, segmentId: string) {
    setBusyId(hazardId);
    setFeedback("");
    try {
      await client.createTask(hazardId, segmentId);
      setFeedback(`Dispatched field inspection task for ${segmentId.replaceAll("-", " ")}.`);
      onRefresh();
    } catch (e) {
      setFeedback(e instanceof Error ? e.message : "Dispatch failed");
    } finally {
      setBusyId(null);
    }
  }

  return <section className="panel">
    <div className="panel-head">
      <div><h2>Verification queue</h2><small>Select any pending detection to inspect camera evidence, confidence, and safety checks before publishing</small></div>
      <span className="badge amber">{filtered.length} awaiting review</span>
    </div>
    <div className="filter-bar">
      <input type="search" placeholder="Search corridor, evidence summary, or direction…" value={query} onChange={e => setQuery(e.target.value)} aria-label="Search verification queue"/>
      <select value={severityFilter} onChange={e => setSeverityFilter(e.target.value)} aria-label="Filter by severity">
        <option value="all">All severities</option>
        <option value="high">High severity</option>
        <option value="medium">Medium severity</option>
      </select>
    </div>
    {feedback && <div className="analytics-detail" role="status" style={{ marginBottom: 12 }}><strong>{feedback}</strong></div>}
    {filtered.length ? filtered.map((hazard) => {
      const isSelected = selectedId === hazard.hazard_id;
      const confPct = Math.round(hazard.detection_confidence * 100);
      const segmentName = hazard.segment_id.replaceAll("-", " ");
      const observedTime = new Date(hazard.observed_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
      const expiresTime = new Date(hazard.expires_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
      return <div key={hazard.hazard_id} style={{ borderTop: "1px solid #e2e8f0" }}>
        <div
          className="hazard-row"
          style={{ borderTop: 0, cursor: "pointer", background: isSelected ? "#f0fdfa" : undefined, paddingInline: 8, borderRadius: 4 }}
          onClick={() => setSelectedId(isSelected ? null : hazard.hazard_id)}
          role="button"
          tabIndex={0}
          onKeyDown={e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); setSelectedId(isSelected ? null : hazard.hazard_id); } }}
        >
          <div>
            <strong>{segmentName} · {hazard.direction.replace(/^\w/, c => c.toUpperCase())}</strong>
            <small>{hazard.hazard_id} · {confPct}% AI confidence · Camera {hazard.source_health} · Observed {observedTime}</small>
            <p>{hazard.evidence_summary}</p>
          </div>
          <div className="row-actions" onClick={e => e.stopPropagation()}>
            <span className={`badge ${hazard.severity === "high" ? "red-badge" : "amber"}`}>{hazard.severity}</span>
            <button type="button" className="ghost" onClick={() => setSelectedId(isSelected ? null : hazard.hazard_id)}>
              {isSelected ? "Hide details" : "Details"}
            </button>
            <button type="button" disabled={busyId === hazard.hazard_id} onClick={() => void handleVerify(hazard.hazard_id)}>
              {busyId === hazard.hazard_id ? "Verifying…" : "Verify"}
            </button>
          </div>
        </div>
        {isSelected && (
          <div style={{ background: "#f8fafc", border: "1px solid #cbd5e1", borderRadius: 6, padding: 16, margin: "0 8px 16px", display: "grid", gap: 10 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
              <strong style={{ color: "#0f172a", fontSize: 14 }}>Inspection Details · {hazard.event_id}</strong>
              <span className="badge blue-badge">Zone: {hazard.road_zone} · Coverage: {hazard.coverage_status}</span>
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))", gap: 10, fontSize: 13 }}>
              <div><strong>Detection Confidence:</strong> {confPct}%</div>
              <div><strong>Camera Source:</strong> {hazard.source_id} ({hazard.source_health})</div>
              <div><strong>Safety Engine:</strong> {hazard.assurance.decision_status} ({hazard.assurance.reason_codes.join(", ")})</div>
              <div><strong>Window:</strong> {observedTime} → {expiresTime}</div>
            </div>
            <p style={{ margin: 0, fontSize: 13, color: "#334155" }}><strong>Evidence:</strong> {hazard.evidence_summary}</p>
            <div className="row-actions">
              <button type="button" disabled={busyId === hazard.hazard_id} onClick={() => void handleVerify(hazard.hazard_id)}>Verify &amp; Approve for Signboard</button>
              <button type="button" className="ghost" disabled={busyId === hazard.hazard_id} onClick={() => void handleDispatch(hazard.hazard_id, hazard.segment_id)}>Dispatch Field Inspection</button>
            </div>
          </div>
        )}
      </div>;
    }) : <Empty text="No pending observations match your filter" />}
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
  const [viewMode, setViewMode] = useState<"count" | "percent">("count");
  const [selectedCategory, setSelectedCategory] = useState<string>("All");
  const counts = Object.entries(summary?.counts ?? {});
  const countMap = summary?.counts ?? {};
  const totalHazards = counts.reduce((sum, [, v]) => sum + v, 0);
  const peak = Math.max(0, ...counts.map(([, value]) => value));
  const selectedEntry = counts.find(([k]) => k === selectedStatus) ?? counts[0];

  const verifiedPool = (countMap.verified ?? 0) + (countMap.active ?? 0) + (countMap.under_investigation ?? 0) + (countMap.resolved ?? 0);
  const assuranceRate = totalHazards ? Math.round(verifiedPool / totalHazards * 100) : 0;
  const resolvablePool = (countMap.resolved ?? 0) + (countMap.expired ?? 0) + (countMap.active ?? 0) + (countMap.under_investigation ?? 0);
  const resolutionRate = resolvablePool ? Math.round((countMap.resolved ?? 0) / resolvablePool * 100) : 0;
  const coverageList = summary?.coverage ?? [];
  const healthyCams = coverageList.filter(c => String(c.source_health) === "healthy").length;
  const coverageHealthRate = coverageList.length ? Math.round(healthyCams / coverageList.length * 100) : 0;

  const withinPct = speed && speed.total_measurements ? Math.round(speed.within_limit / speed.total_measurements * 100) : 0;
  const abovePct = speed && speed.total_measurements ? Math.round(speed.above_limit / speed.total_measurements * 100) : 0;
  const uncertainPct = speed && speed.total_measurements ? Math.max(0, 100 - withinPct - abovePct) : 0;

  // Donut chart geometry (radius 42, circumference ~ 263.89)
  const r = 42;
  const circ = 2 * Math.PI * r;
  const withinLen = (withinPct / 100) * circ;
  const aboveLen = (abovePct / 100) * circ;
  const uncertainLen = (uncertainPct / 100) * circ;

  // Category & severity matrix from Tamil Nadu hazards
  const categoryStats = Array.from(new Set(TAMIL_NADU_HAZARDS.map(h => h.category))).map(cat => {
    const items = TAMIL_NADU_HAZARDS.filter(h => h.category === cat);
    const high = items.filter(h => h.severity === "High").length;
    const medium = items.filter(h => h.severity === "Medium").length;
    return { category: cat, total: items.length, high, medium, items };
  }).sort((a, b) => b.total - a.total);
  const maxCat = Math.max(1, ...categoryStats.map(c => c.total));

  return <div className="analytics-stack">
    <section className="panel analytics">
      <div className="panel-head">
        <div>
          <h2>Safety &amp; Operations Analytics</h2>
          <p className="muted" style={{ margin: "4px 0 0" }}>Multi-stage lifecycle telemetry, speed compliance, camera health, and regional risk breakdown.</p>
        </div>
        <div className="row-actions">
          <button type="button" className={viewMode === "count" ? "primary" : "ghost"} onClick={() => setViewMode("count")}>Counts</button>
          <button type="button" className={viewMode === "percent" ? "primary" : "ghost"} onClick={() => setViewMode("percent")}>Share %</button>
        </div>
      </div>
      <div className="analytics-kpis">
        <div className="analytics-kpi">
          <span>Verification Assurance</span>
          <strong style={{ color: "#0f766e" }}>{assuranceRate}%</strong>
          <small>{verifiedPool} of {totalHazards} records verified</small>
        </div>
        <div className="analytics-kpi">
          <span>Closed-Loop Resolution</span>
          <strong style={{ color: "#047857" }}>{resolutionRate}%</strong>
          <small>{countMap.resolved ?? 0} resolved · {countMap.expired ?? 0} expired</small>
        </div>
        <div className="analytics-kpi">
          <span>Camera Coverage Health</span>
          <strong style={{ color: "#0284c7" }}>{coverageHealthRate}%</strong>
          <small>{healthyCams} of {coverageList.length} sources healthy</small>
        </div>
        <div className="analytics-kpi">
          <span>Speed Limit Compliance</span>
          <strong style={{ color: "#334155" }}>{withinPct}%</strong>
          <small>{speed ? `${speed.within_limit} / ${speed.total_measurements} within limit` : "No speed data"}</small>
        </div>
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
              <strong>{viewMode === "count" ? value : `${pct}%`}</strong>
              <span>{key.replaceAll("_", " ")}</span>
              <small>{viewMode === "count" ? `${pct}%` : `${value} rec`}</small>
            </button>;
          })}
        </div>
        {selectedEntry && (
          <div className="analytics-detail" role="status">
            <span className="legend-dot" style={{ background: (STATUS_META[selectedEntry[0]] ?? { color: "#0d9488" }).color }} />
            <div>
              <strong>{selectedEntry[0].replaceAll("_", " ").replace(/^\w/, c => c.toUpperCase())}: {selectedEntry[1]} {selectedEntry[1] === 1 ? "record" : "records"} ({totalHazards ? Math.round(selectedEntry[1] / totalHazards * 100) : 0}%)</strong>
              <small>{(STATUS_META[selectedEntry[0]] ?? { description: "" }).description}</small>
            </div>
          </div>
        )}
      </> : <Empty text="Hazard counts unavailable" />}
    </section>

    <div className="analytics-two-col">
      <section className="panel analytics analytics-card-fill">
        <div>
          <div className="panel-head">
            <div>
              <h2>Anonymous Speed Compliance</h2>
              <small>{speed ? `${speed.total_measurements} aggregated observations · No vehicle IDs` : "Unavailable"}</small>
            </div>
            <span className="badge blue-badge">Synthetic aggregate</span>
          </div>
          {speed ? <div className="donut-layout">
            <svg viewBox="0 0 110 110" width="156" height="156" className="donut-svg" aria-label="Speed compliance donut chart">
              <circle cx="55" cy="55" r={r} fill="none" stroke="#e2e8f0" strokeWidth="14" />
              <circle cx="55" cy="55" r={r} fill="none" stroke="#10b981" strokeWidth="14"
                strokeDasharray={`${withinLen} ${circ}`} transform="rotate(-90 55 55)" />
              <circle cx="55" cy="55" r={r} fill="none" stroke="#dc2626" strokeWidth="14"
                strokeDasharray={`${aboveLen} ${circ}`} strokeDashoffset={-withinLen} transform="rotate(-90 55 55)" />
              <circle cx="55" cy="55" r={r} fill="none" stroke="#f59e0b" strokeWidth="14"
                strokeDasharray={`${uncertainLen} ${circ}`} strokeDashoffset={-(withinLen + aboveLen)} transform="rotate(-90 55 55)" />
              <text x="55" y="52" textAnchor="middle" fill="#0f172a" fontSize="18" fontWeight="700">{withinPct}%</text>
              <text x="55" y="66" textAnchor="middle" fill="#64748b" fontSize="9" fontWeight="600">COMPLIANT</text>
            </svg>
            <div className="speed-breakdown">
              <div className="speed-row">
                <span><i className="legend-dot" style={{ background: "#10b981" }} /> Within verified limit</span>
                <strong style={{ whiteSpace: "nowrap" }}>{speed.within_limit} ({withinPct}%)</strong>
              </div>
              <div className="speed-row">
                <span><i className="legend-dot" style={{ background: "#dc2626" }} /> Above verified limit</span>
                <strong style={{ whiteSpace: "nowrap" }}>{speed.above_limit} ({abovePct}%)</strong>
              </div>
              <div className="speed-row">
                <span><i className="legend-dot" style={{ background: "#f59e0b" }} /> Near threshold / uncertain</span>
                <strong style={{ whiteSpace: "nowrap" }}>{speed.uncertain} ({uncertainPct}%)</strong>
              </div>
              <div className="speed-bar" style={{ marginTop: 8, marginBottom: 0 }}>
                <div style={{ width: `${withinPct}%`, background: "#10b981" }} />
                <div style={{ width: `${abovePct}%`, background: "#dc2626" }} />
                <div style={{ width: `${uncertainPct}%`, background: "#f59e0b" }} />
              </div>
            </div>
          </div> : <Empty text="Speed aggregate data unavailable" />}
        </div>
        <div className="analytics-mini-grid">
          <div className="analytics-kpi">
            <span>Monitored Sources</span>
            <strong style={{ color: "#047857", fontSize: 20 }}>{coverageList.filter(c => String(c.state) === "monitored").length}</strong>
          </div>
          <div className="analytics-kpi">
            <span>Limited / Degraded</span>
            <strong style={{ color: "#b45309", fontSize: 20 }}>{coverageList.filter(c => String(c.state) === "limited_coverage").length}</strong>
          </div>
          <div className="analytics-kpi">
            <span>Unknown Coverage</span>
            <strong style={{ color: "#475569", fontSize: 20 }}>{coverageList.filter(c => String(c.state) === "unknown_coverage").length}</strong>
          </div>
        </div>
      </section>

      <section className="panel analytics analytics-card-fill">
        <div>
          <div className="panel-head">
            <div>
              <h2>Hazard Category &amp; Severity Matrix</h2>
              <small>Click a category to inspect affected Tamil Nadu corridors</small>
            </div>
            {selectedCategory !== "All" && <button type="button" className="ghost" onClick={() => setSelectedCategory("All")}>Clear filter</button>}
          </div>
          <div className="cat-matrix cat-matrix-grid">
            {categoryStats.map(cat => (
              <button type="button" key={cat.category} className={`cat-row${selectedCategory === cat.category ? " selected" : ""}`} onClick={() => setSelectedCategory(c => c === cat.category ? "All" : cat.category)}>
                <div className="cat-label">
                  <span>{cat.category}</span>
                  <strong>{cat.total}</strong>
                </div>
                <div className="cat-bar-track">
                  {cat.high > 0 && <div style={{ width: `${cat.high / maxCat * 100}%`, background: "#dc2626" }} title={`${cat.high} High severity`} />}
                  {cat.medium > 0 && <div style={{ width: `${cat.medium / maxCat * 100}%`, background: "#f59e0b" }} title={`${cat.medium} Medium severity`} />}
                </div>
              </button>
            ))}
          </div>
        </div>
        {selectedCategory !== "All" ? (
          <div className="analytics-detail" style={{ marginTop: 12 }}>
            <div>
              <strong>{selectedCategory} corridors:</strong>
              <small>{TAMIL_NADU_HAZARDS.filter(h => h.category === selectedCategory).map(h => `${h.code} (${h.district})`).join(" · ")}</small>
            </div>
          </div>
        ) : (
          <div className="analytics-detail" style={{ marginTop: 12 }}>
            <div>
              <strong>All {TAMIL_NADU_HAZARDS.length} Tamil Nadu corridor hazards</strong>
              <small>{TAMIL_NADU_HAZARDS.filter(h => h.severity === "High").length} high severity (red) · {TAMIL_NADU_HAZARDS.filter(h => h.severity === "Medium").length} medium severity (amber)</small>
            </div>
          </div>
        )}
      </section>
    </div>

    <section className="panel">
      <div className="panel-head">
        <div>
          <h2>District Historical Severity &amp; Corridor Risk Index</h2>
          <small>Published {history.districtPeriod} crash totals combined with fatality severity rate per 100 crashes</small>
        </div>
        <a className="badge blue-badge" href={history.districtSource} target="_blank" rel="noopener noreferrer">TNSTA Report · p. 13</a>
      </div>
      <div className="history-table-wrap">
        <table className="history-table">
          <thead>
            <tr>
              <th>District</th>
              <th>Crashes</th>
              <th>Fatalities</th>
              <th>Fatalities / 100 Crashes</th>
              <th>Relative Severity</th>
            </tr>
          </thead>
          <tbody>
            {history.districts.map(d => {
              const rate = d.crashes ? ((d.deaths / d.crashes) * 100).toFixed(1) : "0.0";
              const barPct = Math.min(100, Math.round((d.deaths / d.crashes) * 100 * 3.5));
              return (
                <tr key={d.name}>
                  <td><strong>{d.name}</strong></td>
                  <td>{d.crashes.toLocaleString("en-IN")}</td>
                  <td>{d.deaths.toLocaleString("en-IN")}</td>
                  <td><strong>{rate}%</strong></td>
                  <td style={{ minWidth: 140 }}>
                    <div className="speed-bar" style={{ margin: 0, height: 10 }}>
                      <div style={{ width: `${barPct}%`, background: Number(rate) > 22 ? "#dc2626" : "#0d9488" }} />
                    </div>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </section>
  </div>;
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
