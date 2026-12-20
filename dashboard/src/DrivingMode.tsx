import { useEffect, useMemo, useRef, useState } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import history from "./history/accident-history.json";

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

function speakDemoAlert(text: string): boolean {
  if (typeof window === "undefined" || !("speechSynthesis" in window)) return false;
  try {
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 1.0;
    utterance.lang = "en-IN";
    window.speechSynthesis.speak(utterance);
    return true;
  } catch {
    return false;
  }
}

export function DrivingMode() {
  const mapRef = useRef<HTMLDivElement>(null);
  const leafletRef = useRef<L.Map | null>(null);
  const routeLayerRef = useRef<L.LayerGroup | null>(null);
  const pastLayerRef = useRef<L.LayerGroup | null>(null);
  const vehicleMarkerRef = useRef<L.Marker | null>(null);
  const gpsLayerRef = useRef<L.LayerGroup | null>(null);

  const [corridorId, setCorridorId] = useState(CORRIDORS[0].id);
  const [progressMeters, setProgressMeters] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [speedMultiplier, setSpeedMultiplier] = useState<1 | 2 | 4>(2);
  const [voiceEnabled, setVoiceEnabled] = useState(true);
  const [showPastOnMap, setShowPastOnMap] = useState(true);
  const [gpsStatus, setGpsStatus] = useState("On-device GPS off · Simulated vehicle active");
  const [locating, setLocating] = useState(false);
  const lastSpokenRef = useRef<string | null>(null);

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
    gpsLayerRef.current = L.layerGroup().addTo(map);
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
      gpsLayerRef.current = null;
    };
  }, []);

  // Plot historical 2014 black spot areas on the map (kept separate from active 500 m alerts).
  useEffect(() => {
    const group = pastLayerRef.current;
    if (!group) return;
    group.clearLayers();
    if (!showPastOnMap) return;
    history.sites.forEach(site => {
      const icon = L.divIcon({
        className: "",
        iconSize: [68, 26],
        iconAnchor: [34, 13],
        html: pillElement(
          site.code,
          "text-align:center;background:#573b91;color:#fff;border:2px solid #fff;border-radius:14px;padding:3px 0;font-size:11px;font-weight:700;box-shadow:0 2px 6px #0004",
        ),
      });
      L.marker(site.point as L.LatLngTuple, { icon, title: `${site.code} · ${site.area} (2014)` })
        .bindTooltip(textNode(`${site.code} · 2014 historical · ${site.deaths} fatalities (${site.area})`), { direction: "top" })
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

  // Voice announcement strictly within 500 m alert window (and again at <= 150 m).
  useEffect(() => {
    if (!voiceEnabled || !inAlertWindow || !nextHazard) return;
    const stage = nextHazard.remaining <= 150 ? "near" : "500m";
    const key = `${corridor.id}-${nextHazard.id}-${stage}`;
    if (key === lastSpokenRef.current) return;
    const rounded = nextHazard.remaining >= 100
      ? Math.round(nextHazard.remaining / 50) * 50
      : nextHazard.remaining;
    const spoken = speakDemoAlert(`Demo hazard ahead. ${nextHazard.title} in ${rounded} meters.`);
    if (spoken) lastSpokenRef.current = key;
  }, [corridor.id, inAlertWindow, nextHazard, voiceEnabled]);

  function selectCorridor(id: string) {
    setPlaying(false);
    setCorridorId(id);
    setProgressMeters(0);
    lastSpokenRef.current = null;
  }

  function locateMe() {
    const map = leafletRef.current;
    const layer = gpsLayerRef.current;
    if (!map || !layer) return;
    if (!navigator.geolocation) {
      setGpsStatus("Browser geolocation unavailable.");
      return;
    }
    setLocating(true);
    setGpsStatus("Finding your location…");
    navigator.geolocation.getCurrentPosition(
      ({ coords }) => {
        setLocating(false);
        layer.clearLayers();
        const point: L.LatLngTuple = [coords.latitude, coords.longitude];
        L.circle(point, { radius: Math.min(coords.accuracy, 250), color: "#1769e0", fillColor: "#1769e0", fillOpacity: 0.14, weight: 1 }).addTo(layer);
        const icon = L.divIcon({
          className: "",
          iconSize: [18, 18],
          iconAnchor: [9, 9],
          html: '<div style="width:18px;height:18px;border-radius:50%;background:#0a7f5a;border:3px solid #fff;box-shadow:0 0 0 6px #0a7f5a33"></div>',
        });
        L.marker(point, { icon, title: "Your GPS location" }).addTo(layer);
        map.setView(point, 14, { animate: false });
        setGpsStatus(`My GPS · ±${Math.ceil(coords.accuracy)} m · Stays in this tab`);
      },
      error => {
        setLocating(false);
        setGpsStatus(error.code === 1 ? "Location permission denied." : "Could not get GPS fix.");
      },
      { enableHighAccuracy: true, timeout: 12000, maximumAge: 0 },
    );
  }

  return (
    <section className="panel" aria-label="Driving mode demo">
      <div className="panel-head">
        <div>
          <h2>Driving mode (demo preview)</h2>
          <small>Parked demo only · Voice alerts trigger strictly within the next {ALERT_WINDOW_METERS} m</small>
        </div>
        <span className="badge amber">Synthetic demo</span>
      </div>

      <div style={{ display: "flex", flexWrap: "wrap", gap: 8, alignItems: "center", justifyContent: "space-between", marginBottom: 12 }}>
        <div className="district-switch" role="group" aria-label="Demo routes">
          {CORRIDORS.map(item => (
            <button
              key={item.id}
              type="button"
              aria-pressed={item.id === corridor.id}
              onClick={() => selectCorridor(item.id)}
            >
              {item.name}
            </button>
          ))}
        </div>
        <small role="status">{gpsStatus}</small>
      </div>

      <div style={{ position: "relative", borderRadius: 10, overflow: "hidden", border: "1px solid #d8e3eb", marginBottom: 12 }}>
        <div ref={mapRef} style={{ height: "clamp(320px, 50dvh, 520px)", width: "100%" }} />
        <button
          type="button"
          disabled={locating}
          onClick={locateMe}
          style={{
            position: "absolute",
            bottom: 30,
            right: 12,
            zIndex: 1001,
            display: "flex",
            alignItems: "center",
            gap: 6,
            padding: "9px 14px",
            border: 0,
            borderRadius: 24,
            background: "#fff",
            color: "#0a7f5a",
            fontWeight: 600,
            boxShadow: "0 2px 8px #14233840",
            cursor: locating ? "wait" : "pointer",
          }}
        >
          {locating ? "Locating…" : "My location"}
        </button>
      </div>

      <div
        role="status"
        aria-live="polite"
        style={{
          padding: 14,
          borderRadius: 10,
          marginBottom: 12,
          border: inAlertWindow ? (nextHazard && nextHazard.remaining <= 150 ? "1px solid #e08e68" : "1px solid #f0c97a") : "1px solid #d8e3eb",
          background: inAlertWindow ? (nextHazard && nextHazard.remaining <= 150 ? "#ffe7dc" : "#fff4dc") : "#f7fafc",
          display: "flex",
          flexWrap: "wrap",
          gap: 10,
          alignItems: "center",
          justifyContent: "space-between",
        }}
      >
        <div>
          {complete ? (
            <>
              <strong>Demo trip complete</strong>
              <div style={{ fontSize: 13, color: "#526b7b" }}>All simulated stops reached. Real road conditions unknown.</div>
            </>
          ) : inAlertWindow && nextHazard ? (
            <>
              <strong style={{ color: nextHazard.remaining <= 150 ? "#9c3211" : "#8a4b00" }}>
                Next hazard · {nextHazard.remaining} m ahead
              </strong>
              <div style={{ fontSize: 16, fontWeight: 700, marginTop: 2 }}>{nextHazard.title}</div>
              <div style={{ fontSize: 12, color: "#5c4a2e" }}>{nextHazard.detail} · Within {ALERT_WINDOW_METERS} m alert zone</div>
            </>
          ) : (
            <>
              <strong>No hazard alert within next {ALERT_WINDOW_METERS} m</strong>
              <div style={{ fontSize: 13, color: "#526b7b" }}>
                {nextHazard
                  ? `Next simulated hazard: ${nextHazard.title} in ${nextHazard.remaining} m (alert triggers at ${ALERT_WINDOW_METERS} m)`
                  : "No further simulated hazards on this corridor."}
              </div>
            </>
          )}
        </div>
        {inAlertWindow && nextHazard && (
          <button
            type="button"
            className="ghost"
            onClick={() => speakDemoAlert(`Demo hazard ahead. ${nextHazard.title} in ${nextHazard.remaining} meters.`)}
          >
            Speak alert
          </button>
        )}
      </div>

      <div style={{ display: "flex", flexWrap: "wrap", gap: 8, alignItems: "center", marginBottom: 10 }}>
        <button
          type="button"
          className="primary"
          onClick={() => {
            if (complete) {
              setProgressMeters(0);
              lastSpokenRef.current = null;
            }
            setPlaying(p => !p);
          }}
        >
          {playing ? "Pause drive" : complete ? "Replay drive" : progressMeters > 0 ? "Resume drive" : "Start drive"}
        </button>
        <button
          type="button"
          className="ghost"
          onClick={() => {
            setPlaying(false);
            setProgressMeters(0);
            lastSpokenRef.current = null;
          }}
        >
          Reset
        </button>
        <button
          type="button"
          className="ghost"
          aria-pressed={voiceEnabled}
          onClick={() => {
            setVoiceEnabled(v => {
              const next = !v;
              if (!next && "speechSynthesis" in window) window.speechSynthesis.cancel();
              if (next) lastSpokenRef.current = null;
              return next;
            });
          }}
        >
          {voiceEnabled ? "Voice alert: ON" : "Voice alert: MUTED"}
        </button>
        <button
          type="button"
          className="ghost"
          aria-pressed={showPastOnMap}
          onClick={() => setShowPastOnMap(v => !v)}
        >
          {showPastOnMap ? "Past hazards on map: ON" : "Past hazards on map: OFF"}
        </button>
        <div className="district-switch" role="group" aria-label="Playback speed" style={{ marginLeft: "auto" }}>
          {([1, 2, 4] as const).map(mult => (
            <button key={mult} type="button" aria-pressed={speedMultiplier === mult} onClick={() => setSpeedMultiplier(mult)}>
              {mult}×
            </button>
          ))}
        </div>
      </div>

      <div style={{ marginBottom: 12 }}>
        <div style={{ display: "flex", justifyContent: "space-between", fontSize: 12, color: "#526b7b", marginBottom: 4 }}>
          <span>{progressMeters} m traveled</span>
          <span>{remainingTotal} m to destination</span>
        </div>
        <div style={{ height: 8, borderRadius: 99, background: "#e5ecf2", overflow: "hidden" }}>
          <div style={{ height: "100%", width: `${Math.min(100, fraction * 100)}%`, background: "#1559ce", transition: "width 0.25s linear" }} />
        </div>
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
          <small>Not included in active 500 m voice alerts</small>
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
    </section>
  );
}
