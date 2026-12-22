import "./driving.css";
import { useEffect, useMemo, useRef, useState } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import history from "./history/accident-history.json";
import { TAMIL_NADU_HAZARDS } from "./tamilNaduHazards";

type PastDemoHazard = {
  id: string;
  title: string;
  corridor: string;
  recordedAt: string;
  status: "Resolved (verified)" | "Expired (unresolved)" | "Closed after inspection";
  note: string;
};

const PAST_DEMO_HAZARDS: PastDemoHazard[] = [
  {
    id: "RS-PAST-104",
    title: "Stopped cargo truck in left lane",
    corridor: "Anna Salai → Guindy · Eastbound",
    recordedAt: "2 days ago · 21:40 IST",
    status: "Resolved (verified)",
    note: "Towed off carriageway; operator confirmed lane clear before withdrawing alert.",
  },
  {
    id: "RS-PAST-103",
    title: "Waterlogging patch near junction",
    corridor: "Adyar → Tidel Park (OMR)",
    recordedAt: "4 days ago · 07:15 IST",
    status: "Closed after inspection",
    note: "Drainage cleared by maintenance; reinspected before closure.",
  },
  {
    id: "RS-PAST-102",
    title: "Poor visibility / unlit work zone",
    corridor: "Tambaram → Singaperumal Koil (NH 45)",
    recordedAt: "1 week ago · 22:05 IST",
    status: "Expired (unresolved)",
    note: "Advisory expired without confirmation — not marked resolved.",
  },
];

type DemoHazard = {
  id: number;
  title: string;
  fraction: number;
  detail: string;
};

type DemoCorridor = {
  id: string;
  name: string;
  lengthMeters: number;
  path: L.LatLngTuple[];
  hazards: DemoHazard[];
};

const ALERT_WINDOW_METERS = 500;

const CORRIDORS: DemoCorridor[] = [
  {
    id: "anna-salai-guindy",
    name: "Anna Salai → Guindy",
    lengthMeters: 2400,
    path: [
      [13.0402, 80.2496],
      [13.0356, 80.2460],
      [13.0298, 80.2414],
      [13.0238, 80.2367],
      [13.0185, 80.2314],
      [13.0126, 80.2248],
      [13.0085, 80.2194],
    ],
    hazards: [
      { id: 1, title: "Stopped truck in active lane", fraction: 0.25, detail: "Simulated stationary vehicle · Left lane" },
      { id: 2, title: "Roadworks lane taper", fraction: 0.56, detail: "Simulated maintenance zone · Reduce speed" },
      { id: 3, title: "Temporary lane closure", fraction: 0.84, detail: "Simulated obstruction ahead · Merge right" },
    ],
  },
  {
    id: "adyar-omr",
    name: "Adyar → Tidel Park (OMR)",
    lengthMeters: 2800,
    path: [
      [13.0067, 80.2565],
      [13.0019, 80.2542],
      [12.9964, 80.2519],
      [12.9912, 80.2498],
      [12.9896, 80.2484],
    ],
    hazards: [
      { id: 1, title: "Breakdown bus ahead", fraction: 0.28, detail: "Simulated stationary bus · Active lane" },
      { id: 2, title: "Poor night visibility zone", fraction: 0.62, detail: "Simulated lighting issue · Caution" },
      { id: 3, title: "Waterlogging patch", fraction: 0.88, detail: "Simulated surface hazard · Slow down" },
    ],
  },
  {
    id: "nh45-tambaram",
    name: "Tambaram → Singaperumal Koil (NH 45)",
    lengthMeters: 3200,
    path: [
      [12.9249, 80.1180],
      [12.9050, 80.1048],
      [12.8810, 80.0882],
      [12.8520, 80.0684],
      [12.8210, 80.0470],
    ],
    hazards: [
      { id: 1, title: "Stopped heavy truck", fraction: 0.24, detail: "Simulated highway obstruction · NH 45" },
      { id: 2, title: "Village crossing approach", fraction: 0.54, detail: "Simulated speed transition zone" },
      { id: 3, title: "Unplanned roadside parking", fraction: 0.82, detail: "Simulated shoulder spill-over" },
    ],
  },
];

function interpolatePath(path: L.LatLngTuple[], fraction: number): L.LatLngTuple {
  const clamped = Math.max(0, Math.min(1, fraction));
  const scaled = clamped * (path.length - 1);
  const idx = Math.min(path.length - 2, Math.floor(scaled));
  const t = scaled - idx;
  const [aLat, aLng] = path[idx];
  const [bLat, bLng] = path[idx + 1];
  return [aLat + (bLat - aLat) * t, aLng + (bLng - aLng) * t];
}

function textNode(text: string): HTMLSpanElement {
  const span = document.createElement("span");
  span.textContent = text;
  return span;
}

function pillElement(text: string, cssText: string): HTMLDivElement {
  const div = document.createElement("div");
  div.style.cssText = cssText;
  div.textContent = text;
  return div;
}


export function DrivingMode() {
  const mapRef = useRef<HTMLDivElement>(null);
  const leafletRef = useRef<L.Map | null>(null);
  const routeLayerRef = useRef<L.LayerGroup | null>(null);
  const pastLayerRef = useRef<L.LayerGroup | null>(null);
  const vehicleMarkerRef = useRef<L.Marker | null>(null);

  const [corridorId, setCorridorId] = useState(CORRIDORS[0].id);
  const [progressMeters, setProgressMeters] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [speedMultiplier, setSpeedMultiplier] = useState<1 | 2 | 4>(2);
  const [showPastOnMap, setShowPastOnMap] = useState(true);
  const [voiceEnabled, setVoiceEnabled] = useState(true);
  const announcedRef = useRef<Set<string>>(new Set());

  function speak(text: string, interrupt = true) {
    if (!voiceEnabled || typeof window === "undefined" || !("speechSynthesis" in window)) return;
    if (interrupt) window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = "en-IN";
    utterance.rate = 1.0;
    window.speechSynthesis.speak(utterance);
  }

  const corridor = useMemo(
    () => CORRIDORS.find(item => item.id === corridorId) ?? CORRIDORS[0],
    [corridorId],
  );

  const fraction = progressMeters / corridor.lengthMeters;
  const upcoming = corridor.hazards
    .map(hazard => ({ ...hazard, atMeters: Math.round(hazard.fraction * corridor.lengthMeters) }))
    .filter(hazard => hazard.atMeters > progressMeters)
    .map(hazard => ({ ...hazard, remaining: hazard.atMeters - progressMeters }));
  const nextHazard = upcoming[0] ?? null;
  const inAlertWindow = nextHazard !== null && nextHazard.remaining > 0 && nextHazard.remaining <= ALERT_WINDOW_METERS;
  const remainingTotal = Math.max(0, corridor.lengthMeters - progressMeters);
  const complete = progressMeters >= corridor.lengthMeters;

  // Initialize Leaflet map once.
  useEffect(() => {
    if (!mapRef.current) return;
    const map = L.map(mapRef.current, { preferCanvas: true, minZoom: 4, maxZoom: 19 })
      .fitBounds(CORRIDORS[0].path, { padding: [36, 36] });
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19,
      referrerPolicy: "strict-origin-when-cross-origin",
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
    }).addTo(map);
    L.control.scale({ imperial: false }).addTo(map);
    routeLayerRef.current = L.layerGroup().addTo(map);
    pastLayerRef.current = L.layerGroup().addTo(map);
    leafletRef.current = map;

    const observer = typeof ResizeObserver !== "undefined"
      ? new ResizeObserver(() => map.invalidateSize({ animate: false }))
      : undefined;
    observer?.observe(mapRef.current);

    return () => {
      observer?.disconnect();
      if (typeof window !== "undefined" && "speechSynthesis" in window) {
        window.speechSynthesis.cancel();
      }
      map.remove();
      leafletRef.current = null;
      routeLayerRef.current = null;
      pastLayerRef.current = null;
      vehicleMarkerRef.current = null;
    };
  }, []);

  // Plot simulated Tamil Nadu regional hazards on the map (kept separate from active 500 m route alerts).
  useEffect(() => {
    const group = pastLayerRef.current;
    if (!group) return;
    group.clearLayers();
    if (!showPastOnMap) return;
    TAMIL_NADU_HAZARDS.forEach(hazard => {
      const bg = hazard.severity === "High" ? "#c24b12" : "#b86b00";
      const icon = L.divIcon({
        className: "",
        iconSize: [70, 24],
        iconAnchor: [35, 12],
        html: pillElement(
          hazard.code,
          `text-align:center;background:${bg};color:#fff;border:2px solid #fff;border-radius:14px;padding:2px 0;font-size:10px;font-weight:700;box-shadow:0 2px 6px #0004`,
        ),
      });
      L.marker(hazard.point, { icon, title: `${hazard.code} · ${hazard.district}` })
        .bindTooltip(textNode(`${hazard.code} · ${hazard.district} · ${hazard.title} (Simulated)`), { direction: "top" })
        .addTo(group);
    });
  }, [showPastOnMap]);

  // Draw route & hazard markers when corridor changes.
  useEffect(() => {
    const map = leafletRef.current;
    const group = routeLayerRef.current;
    if (!map || !group) return;
    group.clearLayers();
    L.polyline(corridor.path, { color: "#ffffff", weight: 9, opacity: 0.9 }).addTo(group);
    L.polyline(corridor.path, { color: "#1559ce", weight: 5, opacity: 0.95 }).addTo(group);

    const endIcon = L.divIcon({
      className: "",
      iconSize: [24, 24],
      iconAnchor: [12, 12],
      html: '<div style="width:24px;height:24px;border-radius:50%;background:#086454;color:#fff;border:2px solid #fff;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:12px;box-shadow:0 2px 6px #0004">B</div>',
    });
    L.marker(corridor.path[corridor.path.length - 1], { icon: endIcon, title: "Destination" }).addTo(group);

    corridor.hazards.forEach(hazard => {
      const point = interpolatePath(corridor.path, hazard.fraction);
      const hazardIcon = L.divIcon({
        className: "",
        iconSize: [24, 24],
        iconAnchor: [12, 12],
        html: pillElement(
          String(hazard.id),
          "width:24px;height:24px;border-radius:50%;background:#c24b12;color:#fff;border:2px solid #fff;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:12px;box-shadow:0 2px 6px #0004",
        ),
      });
      L.marker(point, { icon: hazardIcon, title: hazard.title })
        .bindTooltip(textNode(`${hazard.id}. ${hazard.title}`), { direction: "top" })
        .addTo(group);
    });

    const vehicleIcon = L.divIcon({
      className: "",
      iconSize: [20, 20],
      iconAnchor: [10, 10],
      html: '<div style="width:20px;height:20px;border-radius:50%;background:#1559ce;border:3px solid #fff;box-shadow:0 0 0 7px #1559ce33,0 2px 6px #0005"></div>',
    });
    vehicleMarkerRef.current = L.marker(corridor.path[0], { icon: vehicleIcon, title: "Simulated vehicle", zIndexOffset: 1000 }).addTo(group);
    map.fitBounds(corridor.path, { padding: [36, 36] });
  }, [corridor]);

  // Move vehicle marker as simulation advances.
  useEffect(() => {
    const marker = vehicleMarkerRef.current;
    if (!marker) return;
    marker.setLatLng(interpolatePath(corridor.path, fraction));
  }, [corridor, fraction]);

  // Advance simulated trip timer.
  useEffect(() => {
    if (!playing) return;
    const id = window.setInterval(() => {
      setProgressMeters(current => {
        const next = Math.min(corridor.lengthMeters, current + 25 * speedMultiplier);
        if (next >= corridor.lengthMeters) setPlaying(false);
        return next;
      });
    }, 600);
    return () => window.clearInterval(id);
  }, [playing, speedMultiplier, corridor.lengthMeters]);

  // Speak hazard alerts when entering the 500m window and upon arrival.
  useEffect(() => {
    if (!voiceEnabled) {
      if (typeof window !== "undefined" && "speechSynthesis" in window) window.speechSynthesis.cancel();
      return;
    }
    if (!playing) return;
    if (inAlertWindow && nextHazard) {
      const key = `${corridor.id}:${nextHazard.id}`;
      if (!announcedRef.current.has(key)) {
        announcedRef.current.add(key);
        speak(`Caution. ${nextHazard.title} in ${nextHazard.remaining} meters.`);
      }
    }
  }, [voiceEnabled, playing, inAlertWindow, nextHazard, corridor.id]);

  useEffect(() => {
    if (!voiceEnabled || !complete) return;
    const key = `${corridor.id}:complete`;
    if (!announcedRef.current.has(key)) {
      announcedRef.current.add(key);
      speak(`Destination reached. ${destination ?? ""}`);
    }
  }, [voiceEnabled, complete, corridor.id]);

  function selectCorridor(id: string) {
    setPlaying(false);
    setCorridorId(id);
    setProgressMeters(0);
    announcedRef.current.clear();
    if (typeof window !== "undefined" && "speechSynthesis" in window) window.speechSynthesis.cancel();
  }

  const position = interpolatePath(corridor.path, fraction);
  const ahead = interpolatePath(corridor.path, fraction + 0.001);
  const angle = Math.atan2((ahead[1] - position[1]) * Math.cos(position[0] * Math.PI / 180), ahead[0] - position[0]);
  const heading = ["north", "northeast", "east", "southeast", "south", "southwest", "west", "northwest"][(Math.round(angle * 4 / Math.PI) + 8) % 8];
  const destination = corridor.name.split("→").pop()?.trim();
  return (
    <section className="drive-view" aria-label="Driving mode demo">
      <div className="drive-stage">
        <div ref={mapRef} className="drive-canvas" />
        <div className="drive-guidance">
          <small>Road Sentinel · Simulated drive</small>
          <strong>{complete ? "Destination reached" : inAlertWindow && nextHazard ? nextHazard.title : `Head ${heading}`}</strong>
          <span>{inAlertWindow && nextHazard ? `${nextHazard.remaining} m ahead · Simulated hazard` : `Towards ${destination}`}</span>
        </div>
        <div className="drive-tools">
          <button onClick={() => leafletRef.current?.setView(position, 15)}>Centre vehicle</button>
        </div>
      </div>
      <div className="drive-sheet">
        <div className="drive-trip">
          <div><strong>{remainingTotal >= 1000 ? `${(remainingTotal / 1000).toFixed(1)} km` : `${remainingTotal} m`}</strong><small>remaining to {destination}</small></div>
          <label>Demo route <select value={corridorId} onChange={e => selectCorridor(e.target.value)}>{CORRIDORS.map(item => <option key={item.id} value={item.id}>{item.name}</option>)}</select></label>
        </div>
        <progress aria-label="Route progress" value={progressMeters} max={corridor.lengthMeters}/>
        <div className="drive-controls">
          <button className="primary" onClick={() => {
            const restarting = complete || progressMeters === 0;
            if (complete) {
              setProgressMeters(0);
              announcedRef.current.clear();
            }
            const nextPlaying = !playing;
            setPlaying(nextPlaying);
            if (nextPlaying && restarting) {
              speak(`Driving mode started on ${corridor.name}.`);
            } else if (!nextPlaying && typeof window !== "undefined" && "speechSynthesis" in window) {
              window.speechSynthesis.cancel();
            }
          }}>{playing ? "Pause drive" : complete ? "Replay drive" : progressMeters ? "Resume drive" : "Start drive"}</button>
          <button aria-pressed={voiceEnabled} onClick={() => setVoiceEnabled(v => !v)}>
            Voice: {voiceEnabled ? "On" : "Off"}
          </button>
        </div>
        <details><summary>Trip settings and hazard history</summary>
          <div className="drive-controls">
            <button onClick={() => selectCorridor(corridorId)}>Reset trip</button>
            <button aria-pressed={showPastOnMap} onClick={() => setShowPastOnMap(!showPastOnMap)}>Past hazards {showPastOnMap ? "on" : "off"}</button>
            <label>Playback <select value={speedMultiplier} onChange={e => setSpeedMultiplier(Number(e.target.value) as 1 | 2 | 4)}>{[1,2,4].map(n => <option key={n} value={n}>{n}×</option>)}</select></label>
          </div>
      <div style={{ display: "grid", gap: 6, marginBottom: 16 }}>
        <strong style={{ fontSize: 13 }}>Simulated hazards on this route</strong>
        {corridor.hazards.map(hazard => {
          const at = Math.round(hazard.fraction * corridor.lengthMeters);
          const remaining = at - progressMeters;
          const statusLabel = remaining <= 0 ? "Passed" : remaining <= ALERT_WINDOW_METERS ? `${remaining} m · Alert active` : `${remaining} m`;
          return (
            <div
              key={hazard.id}
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                padding: "8px 12px",
                borderRadius: 8,
                background: remaining > 0 && remaining <= ALERT_WINDOW_METERS ? "#fff4dc" : "#f7fafc",
                fontSize: 13,
              }}
            >
              <span><strong>{hazard.id}. {hazard.title}</strong></span>
              <span style={{ color: remaining <= 0 ? "#7a8c99" : remaining <= ALERT_WINDOW_METERS ? "#9c3211" : "#365268", fontWeight: 600 }}>
                {statusLabel}
              </span>
            </div>
          );
        })}
      </div>

      <div style={{ display: "grid", gap: 8, borderTop: "1px solid #e2eaf0", paddingTop: 14 }}>
        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: 6 }}>
          <strong style={{ fontSize: 14 }}>Past hazards (demo log &amp; published archive)</strong>
          <small>Historical records only</small>
        </div>
        {PAST_DEMO_HAZARDS.map(item => (
          <div
            key={item.id}
            style={{
              padding: "10px 12px",
              borderRadius: 8,
              border: "1px solid #e2eaf0",
              background: "#fafcfe",
              fontSize: 13,
              display: "grid",
              gap: 3,
            }}
          >
            <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", gap: 6 }}>
              <strong>{item.id} · {item.title}</strong>
              <span
                style={{
                  fontSize: 11,
                  fontWeight: 700,
                  padding: "2px 8px",
                  borderRadius: 99,
                  background: item.status.startsWith("Expired") ? "#fde8e0" : "#e3f2ee",
                  color: item.status.startsWith("Expired") ? "#9c3211" : "#0b5e4b",
                }}
              >
                {item.status}
              </span>
            </div>
            <div style={{ color: "#526b7b", fontSize: 12 }}>{item.corridor} · {item.recordedAt} · Simulated past log</div>
            <div style={{ color: "#365268", fontSize: 12 }}>{item.note}</div>
          </div>
        ))}
        {history.sites.map(site => (
          <div
            key={site.code}
            style={{
              padding: "10px 12px",
              borderRadius: 8,
              border: "1px solid #dfd7f2",
              background: "#f7f4fc",
              fontSize: 13,
              display: "grid",
              gap: 3,
            }}
          >
            <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", gap: 6 }}>
              <strong>{site.code} · {site.name}</strong>
              <span style={{ fontSize: 11, fontWeight: 700, padding: "2px 8px", borderRadius: 99, background: "#573b91", color: "#fff" }}>
                Published · 2014
              </span>
            </div>
            <div style={{ color: "#526b7b", fontSize: 12 }}>
              Approximate area: {site.area} · {site.deaths} fatalities reported ({history.sitePeriod})
            </div>
          </div>
        ))}
      </div>
        </details></div></section>
  );
}
