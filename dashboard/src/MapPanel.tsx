import { useEffect, useRef, useState } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import "./mapLabels.css";
import history from "./history/accident-history.json";
import { HazardEvidencePreview } from "./HazardEvidencePreview";
import { TAMIL_NADU_HAZARDS, type TamilNaduHazard } from "./tamilNaduHazards";

const hazards = TAMIL_NADU_HAZARDS;

type Feature = [string, string, GeoJSON.Geometry];
type Overview = { features: Feature[]; cells: string[]; bounds: [number, number, number, number] };
type IndiaStates = GeoJSON.FeatureCollection<GeoJSON.Geometry, { name: string }> & {
  bounds?: [number, number, number, number];
};
async function loadLayer<T>(key: string, signal: AbortSignal): Promise<T> {
  const response = await fetch(`/districts/${key}.json`, { signal });
  if (!response.ok) throw new Error(`Map data returned HTTP ${response.status}`);
  return response.json();
}
async function loadIndia(signal: AbortSignal): Promise<IndiaStates> {
  const response = await fetch("/india-states.geojson", { signal });
  if (!response.ok) throw new Error(`India map returned HTTP ${response.status}`);
  return response.json();
}

function textLabel(name: string) {
  const label = document.createElement("span");
  label.textContent = name;
  return label;
}

const routes = ["tertiary", "secondary", "primary", "express", "rail"];

const CATEGORY_COLORS: Record<string, string> = {
  "Stationary vehicle": "#dc2626",
  "Illegal parking": "#b91c1c",
  "Work zone": "#d97706",
  "Roadside obstruction": "#d97706",
  "Visibility hazard": "#7c3aed",
  "Blind curve": "#7c3aed",
  "Surface hazard": "#0284c7",
  "Grade / congestion": "#ea580c",
  "Pedestrian crossing": "#ea580c",
};

const CATEGORY_ICONS: Record<string, string> = {
  "Stationary vehicle": "▲",
  "Illegal parking": "■",
  "Work zone": "◆",
  "Roadside obstruction": "◆",
  "Visibility hazard": "●",
  "Blind curve": "◐",
  "Surface hazard": "≈",
  "Grade / congestion": "▼",
  "Pedestrian crossing": "✦",
};

function draw(features: Feature[], group: L.LayerGroup) {
  const styles: Record<string, L.PathOptions> = {
    sea: { stroke: false, fillColor: "#a8d4de", fillOpacity: 1 },
    land: { color: "#a68aad", weight: 1.5, dashArray: "5 4", fillColor: "#f6f4ee", fillOpacity: 1 },
    green: { stroke: false, fillColor: "#b7dca7", fillOpacity: 1 },
    beach: { stroke: false, fillColor: "#f7e8bb", fillOpacity: 1 },
    farmland: { stroke: false, fillColor: "#e3ebcd", fillOpacity: 1 },
    residential: { stroke: false, fillColor: "#e7e5e3", fillOpacity: 1 },
    industrial: { stroke: false, fillColor: "#e0d8e1", fillOpacity: 1 },
    commercial: { stroke: false, fillColor: "#efdedb", fillOpacity: 1 },
    retail: { stroke: false, fillColor: "#f4dcdc", fillOpacity: 1 },
    campus: { stroke: false, fillColor: "#f1e6cb", fillOpacity: 1 },
    water: { stroke: false, fillColor: "#a2d4e1", fillOpacity: 1 },
    river: { color: "#91c9dd", weight: 2 },
    rail: { color: "#626272", weight: 1.3, dashArray: "5 3", opacity: 0.8 },
    express: { color: "#e77c85", weight: 4 },
    primary: { color: "#f6a06d", weight: 3.2 },
    secondary: { color: "#f3c47c", weight: 2.5 },
    tertiary: { color: "#c5c5c1", weight: 1.3 },
    street: { color: "#bcbdbf", weight: 1 },
  };
  for (const [kind, name, geometry] of features) {
    if (geometry.type === "Point") continue;
    const layer = L.geoJSON(geometry, { style: styles[kind], interactive: Boolean(name) && kind !== "land" });
    if (name) layer.bindTooltip(textLabel(name), { sticky: true });
    layer.addTo(group);
  }
}

export function MapPanel({ showLocation = true }: { showLocation?: boolean }) {
  const element = useRef<HTMLDivElement>(null);
  const showDistrict = useRef<(index: number) => void>();
  const closeDetails = useRef<() => void>();
  const locate = useRef<() => void>();
  const [position, setPosition] = useState<L.LatLng | null>(null);
  const [locationMessage, setLocationMessage] = useState("");
  const [locating, setLocating] = useState(false);
  const [selected, select] = useState<TamilNaduHazard | null>(null);
  const [index, setIndex] = useState(-1);
  const [searchQuery, setSearchQuery] = useState("");
  const [severityFilter, setSeverityFilter] = useState<"All" | "High" | "Medium">("All");
  const [categoryFilter, setCategoryFilter] = useState("All");
  const markersRef = useRef<Map<TamilNaduHazard, L.Marker>>(new Map());
  const pinsLayerRef = useRef<L.LayerGroup | null>(null);
  const district = index >= 0 ? history.districts[index] : undefined;
  const [status, setStatus] = useState<"loading" | "ready" | "failed">("loading");
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    if (!element.current) return;
    const controller = new AbortController();
    const indiaDefaultBounds = L.latLngBounds([6.756, 68.193], [37.078, 97.415]);
    const fourDistrictBounds = L.latLngBounds([12.2320256, 79.2832875], [13.5639111, 80.3592991]);
    const map = L.map(element.current, { preferCanvas: true, minZoom: 4, maxZoom: 18 })
      .fitBounds(fourDistrictBounds, { padding: [18, 18] });
    select(null);
    setIndex(-1);
    setPosition(null);
    setLocationMessage("");
    setLocating(false);
    const observer = typeof ResizeObserver !== "undefined"
      ? new ResizeObserver(() => map.invalidateSize({ pan: true, animate: false }))
      : undefined;
    observer?.observe(element.current);
    const location = L.layerGroup().addTo(map);
    locate.current = () => {
      map.closePopup();
      location.clearLayers();
      setPosition(null);
      select(null);
      if (!navigator.geolocation) {
        setLocationMessage("Location unavailable. Use HTTPS or localhost in a supported browser.");
        return;
      }
      setLocating(true);
      setLocationMessage("Finding your location…");
      navigator.geolocation.getCurrentPosition(({ coords }) => {
        if (controller.signal.aborted) return;
        setLocating(false);
        const point = L.latLng(coords.latitude, coords.longitude);
        if (map.options.maxBounds instanceof L.LatLngBounds && !map.options.maxBounds.contains(point)) {
          setLocationMessage("Your location is outside the offline map bounds.");
          return;
        }
        const icon = L.divIcon({
          className: "location-dot", iconSize: [20, 20],
          html: '<span style="display:block;width:20px;height:20px;border-radius:50%;background:#1769e0;border:3px solid white;box-shadow:0 0 0 7px #1769e033,0 1px 5px #1237"></span>',
        });
        L.marker(point, { icon, title: "Your location", interactive: false, keyboard: false })
          .addTo(location);
        map.setView(point, 15, { animate: false });
        setPosition(point);
        setLocationMessage(`Blue dot · Location snapshot · Accuracy ±${Math.ceil(coords.accuracy)} m`);
      }, error => {
        if (controller.signal.aborted) return;
        setLocating(false);
        setLocationMessage(error.code === 1
          ? "Location blocked. Allow location in browser settings and try again."
          : "Could not get your location. Check device location services and try again.");
      }, { enableHighAccuracy: true, timeout: 15000, maximumAge: 0 });
    };
    const labels = L.layerGroup().addTo(map);
    const pins = L.layerGroup().addTo(map);
    const indiaLayer = L.layerGroup().addTo(map);
    const offlineDistricts = L.layerGroup();
    const onlineTiles = L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19,
      minZoom: 4,
      referrerPolicy: "strict-origin-when-cross-origin",
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
    }).addTo(map);
    const offlineBase = L.layerGroup();
    let tileFailed = false;
    onlineTiles.on("tileerror", () => {
      if (!tileFailed && !controller.signal.aborted) {
        tileFailed = true;
        setLocationMessage("Online map tiles unavailable — switch to Offline mode in Layers");
      }
    });
    const markers = new Map<TamilNaduHazard, L.Marker>();
    markersRef.current = markers;
    pinsLayerRef.current = pins;
    closeDetails.current = () => map.closePopup();
    for (const hazard of hazards) {
      const title = `${hazard.code} · ${hazard.district} · ${hazard.title}`;
      const pinEl = document.createElement("span");
      const bg = CATEGORY_COLORS[hazard.category] ?? (hazard.severity === "High" ? "#dc2626" : "#d97706");
      const glyph = CATEGORY_ICONS[hazard.category] ?? "●";
      pinEl.style.cssText = `display:block;text-align:center;background:${bg};border:2px solid white;color:white;border-radius:16px;padding:4px 0;font-size:11px;font-weight:700;box-shadow:0 2px 6px #0004`;
      pinEl.textContent = `${glyph} ${hazard.code}`;
      const icon = L.divIcon({
        className: "history-pin", iconSize: [84, 28], iconAnchor: [42, 14],
        html: pinEl,
      });
      const marker = L.marker(hazard.point, { icon, title, riseOnHover: true })
        .bindPopup(textLabel(title), { maxWidth: 230, offset: [0, -12] })
        .on("popupopen", () => select(hazard))
        .on("popupclose", () => select(active => active === hazard ? null : active))
        .addTo(pins);
      markers.set(hazard, marker);
    }
    showDistrict.current = i => {
      map.closePopup();
      select(null);
      setIndex(i);
      if (i < 0) {
        pins.addTo(map);
        map.fitBounds(fourDistrictBounds, { padding: [18, 18] });
      } else {
        map.setView(history.districts[i].point as L.LatLngTuple, 11, {animate:false});
      }
    };
    L.control.layers({
      "Online India (OSM roads & districts)": onlineTiles,
      "Offline (India states + 4 districts)": offlineBase,
    }, {
      "India state boundaries": indiaLayer,
      "4-district offline atlas": offlineDistricts,
      "Place names": labels,
      "Tamil Nadu hazards (demo)": pins,
    }).addTo(map);
    L.control.scale({ imperial: false }).addTo(map);
    const loaded = new Map<string, { group: L.LayerGroup; features: Feature[] }>();
    let request: AbortController | undefined;

    function failed() {
      if (!controller.signal.aborted) setStatus("failed");
    }

    Promise.all([
      loadIndia(controller.signal),
      loadLayer<Overview>("overview", controller.signal),
    ]).then(([india, { features, cells, bounds }]) => {
      if (controller.signal.aborted) return;
      const indiaBounds = india.bounds
        ? L.latLngBounds([india.bounds[1], india.bounds[0]], [india.bounds[3], india.bounds[2]])
        : indiaDefaultBounds;
      map.setMaxBounds(indiaBounds.pad(0.08));
      const stateGeo = L.geoJSON(india, {
        style: feature => {
          const isTN = feature?.properties?.name === "Tamil Nadu";
          const isOffline = map.hasLayer(offlineBase);
          return {
            color: isTN ? "#1559ce" : "#4e5d6c",
            weight: isTN ? 2.0 : 1.0,
            fillColor: isTN ? "#dfecf5" : "#f3f1ea",
            fillOpacity: isOffline ? 1 : 0,
          };
        },
        onEachFeature: (feature, layer) => {
          const stateName = feature?.properties?.name;
          if (stateName) layer.bindTooltip(textLabel(stateName), { sticky: true });
        },
      }).addTo(indiaLayer);
      map.on("baselayerchange", e => {
        const isOffline = e.layer === offlineBase;
        stateGeo.setStyle(feature => {
          const isTN = feature?.properties?.name === "Tamil Nadu";
          return {
            color: isTN ? "#1559ce" : "#4e5d6c",
            weight: isTN ? 2.0 : 1.0,
            fillColor: isTN ? "#dfecf5" : "#f3f1ea",
            fillOpacity: isOffline ? 1 : 0,
          };
        });
        if (isOffline) offlineDistricts.addTo(map);
        else offlineDistricts.remove();
      });
      const [west, south, east, north] = bounds;
      const regionBox = L.rectangle(L.latLngBounds([south, west], [north, east]), {
        color: "#008c95",
        weight: 2,
        dashArray: "6 4",
        fill: false,
        interactive: false,
      });
      const syncRegionBox = () => {
        if (map.getZoom() < 9) regionBox.addTo(map);
        else regionBox.remove();
      };
      syncRegionBox();
      map.on("zoomend", syncRegionBox);
      draw(features.filter(([kind]) => !routes.includes(kind)), offlineDistricts);
      const highways = L.featureGroup().addTo(offlineDistricts);
      for (const route of routes) draw(features.filter(([kind]) => kind === route), highways);
      const names = features.filter(([, , g]) => g.type === "Point");
      const namedLines = features.filter(([, name, g]) => name && g.type === "LineString");

      function showNames() {
        labels.clearLayers();
        const zoom = map.getZoom();
        const view = map.getBounds();
        const places = names.slice();
        function addNames(data: Feature[]) {
          for (const [kind, name, g] of data) {
            if (!name) continue;
            if (g.type === "Point") places.push([kind, name, g]);
            if (zoom < 14 || g.type !== "LineString" || kind === "rail") continue;
            const coordinates = g.coordinates[Math.floor(g.coordinates.length / 2)];
            if (view.contains([coordinates[1], coordinates[0]]))
              places.push([kind === "street" ? "streetName" : "routeName", name, { type: "Point", coordinates }]);
          }
        }
        if (zoom >= 14) addNames(namedLines);
        for (const cell of loaded.values()) addNames(cell.features);
        const occupied: L.Bounds[] = map.hasLayer(pins) ? hazards.map(({ point }) => {
          const tip = map.latLngToContainerPoint(point);
          return L.bounds(tip.subtract([18, 42]), tip.add([18, 2]));
        }) : [];
        const priority: Record<string, number> = {
          city: 8, town: 9, suburb: 10, shield: 10, lake: 11, park: 12, station: 12,
          village: 13, neighbourhood: 13, landmark: 14, routeName: 14, streetName: 16,
        };
        const shown = new Set<string>();
        places.sort(([a], [b]) => priority[a] - priority[b]);
        for (const [kind, name, g] of places) {
          if (g.type !== "Point" || zoom < priority[kind] || shown.has(name)) continue;
          const point = L.latLng(g.coordinates[1], g.coordinates[0]);
          if (!view.contains(point)) continue;
          const center = map.latLngToContainerPoint(point);
          const size = L.point(name.length * (kind === "city" ? 5.5 : 3.8) + 7, 12);
          const box = L.bounds(center.subtract(size), center.add(size));
          if (occupied.some(other => other.intersects(box))) continue;
          occupied.push(box);
          shown.add(name);
          L.tooltip({ permanent: true, direction: "center", opacity: 1, className: `atlas-label atlas-${kind}` })
            .setLatLng(point).setContent(textLabel(name)).addTo(labels);
        }
      }

      async function refresh() {
        request?.abort();
        request = new AbortController();
        const { signal } = request;
        const view = map.getBounds();
        const wanted = new Set(map.getZoom() < 13 ? [] : cells.filter(key => {
          const [x, y] = key.split("-").map(Number);
          return view.intersects(L.latLngBounds([y / 20, x / 20], [(y + 1) / 20, (x + 1) / 20]));
        }));
        for (const [key, cell] of loaded) {
          if (!wanted.has(key)) {
            cell.group.remove();
            loaded.delete(key);
          }
        }
        try {
          await Promise.all(Array.from(wanted, async key => {
            if (loaded.has(key)) return;
            const data = await loadLayer<Feature[]>(key, signal);
            if (signal.aborted) return;
            const group = L.layerGroup();
            draw(data, group);
            group.addTo(offlineDistricts);
            loaded.set(key, { group, features: data });
          }));
          if (signal.aborted) return;
          if (map.hasLayer(offlineDistricts)) highways.bringToFront();
          showNames();
          setStatus("ready");
        } catch {
          if (!signal.aborted) failed();
        }
      }
      map.on("moveend", refresh);
      void refresh();
    }).catch(failed);

    return () => {
      controller.abort();
      observer?.disconnect();
      locate.current = undefined;
      request?.abort();
      showDistrict.current = undefined;
      closeDetails.current = undefined;
      map.remove();
    };
  }, [attempt]);

  useEffect(() => {
    const pins = pinsLayerRef.current;
    if (!pins) return;
    const q = searchQuery.trim().toLowerCase();
    for (const [hazard, marker] of markersRef.current.entries()) {
      const matchesSeverity = severityFilter === "All" || hazard.severity === severityFilter;
      const matchesCategory = categoryFilter === "All" || hazard.category === categoryFilter;
      const matchesQuery = !q || hazard.district.toLowerCase().includes(q) || hazard.corridor.toLowerCase().includes(q) || hazard.title.toLowerCase().includes(q) || hazard.code.toLowerCase().includes(q);
      const visible = matchesSeverity && matchesCategory && matchesQuery;
      if (visible && !pins.hasLayer(marker)) marker.addTo(pins);
      if (!visible && pins.hasLayer(marker)) pins.removeLayer(marker);
    }
  }, [searchQuery, severityFilter, categoryFilter]);

  const categories = Array.from(new Set(hazards.map(h => h.category)));

  return <div className="map-wrap">
    <div className="filter-bar">
      <input type="search" placeholder="Search district, corridor, or hazard…" value={searchQuery} onChange={e => setSearchQuery(e.target.value)} aria-label="Search map hazards"/>
      <select value={severityFilter} onChange={e => setSeverityFilter(e.target.value as "All" | "High" | "Medium")} aria-label="Filter map by severity">
        <option value="All">All severities</option>
        <option value="High">High severity</option>
        <option value="Medium">Medium severity</option>
      </select>
      <select value={categoryFilter} onChange={e => setCategoryFilter(e.target.value)} aria-label="Filter map by category">
        <option value="All">All categories</option>
        {categories.map(cat => <option key={cat} value={cat}>{cat}</option>)}
      </select>
    </div>
    <div className="hazard-map-layout">
      <div style={{ flex: "999 1 270px", minWidth: 0, position: "relative", isolation: "isolate" }}>
        <div ref={element} className="map" />
        {showLocation && <button type="button" disabled={locating || status !== "ready"} onClick={() => locate.current?.()}
          aria-busy={locating} style={{ position: "absolute", bottom: 34, right: 12, zIndex: 1001,
            display: "flex", alignItems: "center", gap: 8, minHeight: 44, padding: "10px 14px",
            border: 0, borderRadius: 24, background: "#fff", color: "#1255b8", fontWeight: 600,
            boxShadow: "0 2px 8px #14233840", cursor: locating ? "wait" : "pointer" }}>
          <svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3" fill="currentColor"/>
            <path d="M12 1v3m0 16v3M1 12h3m16 0h3"/>
          </svg>
          {locating ? "Locating…" : position ? "Update my location" : "My location"}
        </button>}
      </div>
      {selected && <section className="hazard-side-panel" aria-label="Hazard details" aria-live="polite">
        <button type="button" aria-label="Close hazard details" onClick={() => closeDetails.current?.()}>×</button>
        <strong>{selected.code} · {selected.severity} severity · {selected.category}</strong>
        <h3>{selected.title}</h3>
        <p>{selected.district} · {selected.corridor}</p>
        <HazardEvidencePreview hazard={selected} />
        <p>{selected.summary}</p>
        <p><strong>Recommended action:</strong> {selected.recommendedAction}</p>
        <p>Simulated demo hazard · No live public road alert.</p>
      </section>}
    </div>
    {status === "loading" && <div role="status">Loading local roads…</div>}
    {status === "failed" && <div className="error-banner" role="alert">
      Local map data unavailable. <button onClick={() => {
        setStatus("loading");
        setAttempt(n => n + 1);
      }}>Retry</button>
    </div>}
    <div className="map-legend">
      <span><i className="legend-dot" style={{ background: "#dc2626" }}/> ▲ Stationary / Illegal parking</span>
      <span><i className="legend-dot" style={{ background: "#d97706" }}/> ◆ Work zone / Obstruction</span>
      <span><i className="legend-dot" style={{ background: "#7c3aed" }}/> ● Visibility / Blind curve</span>
      <span><i className="legend-dot" style={{ background: "#0284c7" }}/> ≈ Surface hazard</span>
      <span><i className="legend-dot" style={{ background: "#ea580c" }}/> ▼ Grade / Crossing</span>
    </div>
  </div>;
}
