import { useEffect, useRef, useState } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import "./mapLabels.css";
import history from "./history/accident-history.json";

const sites = history.sites.map(site => ({...site, point: site.point as L.LatLngTuple}));
type Site = typeof sites[number];

type Feature = [string, string, GeoJSON.Geometry];
type Overview = { features: Feature[]; cells: string[]; bounds: [number, number, number, number] };
async function loadLayer<T>(key: string, signal: AbortSignal): Promise<T> {
  const response = await fetch(`/districts/${key}.json`, { signal });
  if (!response.ok) throw new Error(`Map data returned HTTP ${response.status}`);
  return response.json();
}

function textLabel(name: string) {
  const label = document.createElement("span");
  label.textContent = name;
  return label;
}

const routes = ["tertiary", "secondary", "primary", "express", "rail"];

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

export function MapPanel() {
  const element = useRef<HTMLDivElement>(null);
  const focusSite = useRef<(site: Site) => void>();
  const showDistrict = useRef<(index: number) => void>();
  const closeDetails = useRef<() => void>();
  const locate = useRef<() => void>();
  const [position, setPosition] = useState<L.LatLng | null>(null);
  const [locationMessage, setLocationMessage] = useState("");
  const [locating, setLocating] = useState(false);
  const [selected, select] = useState<Site | null>(null);
  const [index, setIndex] = useState(-1);
  const district = history.districts[index];
  const [status, setStatus] = useState<"loading" | "ready" | "failed">("loading");
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    if (!element.current) return;
    const controller = new AbortController();
    const map = L.map(element.current, { preferCanvas: true, minZoom: 8, maxZoom: 18 })
      .fitBounds(sites.map(s => s.point), {padding:[32,45]});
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
    const markers = new Map<Site, L.Marker>();
    closeDetails.current = () => map.closePopup();
    for (const site of sites) {
      const title = site.code + " · 2014 · Approximate area: " + site.area;
      const icon = L.divIcon({
        className: "history-pin", iconSize: [70, 30], iconAnchor: [35, 15],
        html: '<span style="display:block;text-align:center;background:#573b91;border:2px solid white;color:white;border-radius:16px;padding:5px 0;font-weight:700">' + site.code + '</span>'
      });
      const marker = L.marker(site.point, { icon, title, riseOnHover:true })
        .bindPopup(title, {maxWidth:200, offset:[0,-12]})
        .on("popupopen", () => { setIndex(-1); select(site); })
        .on("popupclose", () => select(active => active === site ? null : active))
        .addTo(pins);
      markers.set(site, marker);
    }
    showDistrict.current = i => {
      map.closePopup();
      select(null);
      setIndex(i);
      if (i < 0) {
        pins.addTo(map);
        map.fitBounds(sites.map(s => s.point), {padding:[32,45]});
      } else {
        map.setView(history.districts[i].point as L.LatLngTuple, 11, {animate:false});
      }
    };
    focusSite.current = site => {
      pins.addTo(map);
      map.setView(site.point, 12, { animate: false });
      markers.get(site)?.openPopup();
    };
    L.control.layers({}, { "Place names": labels, "2014 black spot areas": pins }).addTo(map);
    L.control.scale({ imperial: false }).addTo(map);
    const loaded = new Map<string, { group: L.LayerGroup; features: Feature[] }>();
    let request: AbortController | undefined;

    function failed() {
      if (!controller.signal.aborted) setStatus("failed");
    }

    loadLayer<Overview>("overview", controller.signal).then(({ features, cells, bounds }) => {
      if (controller.signal.aborted) return;
      const [west, south, east, north] = bounds;
      map.setMaxBounds(L.latLngBounds([south, west], [north, east]).pad(0.05));
      draw(features.filter(([kind]) => !routes.includes(kind)), L.layerGroup().addTo(map));
      const highways = L.featureGroup().addTo(map);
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
        const occupied: L.Bounds[] = map.hasLayer(pins) ? sites.map(({ point }) => {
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
            group.addTo(map);
            loaded.set(key, { group, features: data });
          }));
          if (signal.aborted) return;
          highways.bringToFront();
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
      focusSite.current = undefined;
      showDistrict.current = undefined;
      closeDetails.current = undefined;
      map.remove();
    };
  }, [attempt]);

  return <div className="map-wrap">
    <div className="map-toolbar">
      <div className="district-switch" role="group" aria-label="Historical reports">
        <button aria-pressed={!district} onClick={() => showDistrict.current?.(-1)}>2014 black spots</button>
        {history.districts.map((item,i) =>
          <button key={item.name} aria-pressed={i === index} onClick={() => showDistrict.current?.(i)}>{item.name}</button>)}
      </div>
      <small role="status">{locationMessage || "One-time location · Stays in this tab"}</small>
    </div>
    <div className="map-notice">
      {district ? <div role="status">
        <strong>{district.name} · {history.districtPeriod}</strong>
        <span>{district.crashes.toLocaleString("en-IN")} crashes · {district.deaths} deaths across all roads</span>
        <small>District totals only. Individual crash locations unavailable.</small>
        <a href={history.districtSource} target="_blank" rel="noopener noreferrer">TN report · p. 13</a>
      </div> : <>
        <div role="status"><strong>Historical black spots · NH 45</strong>
          <span>Approximate areas only. Current conditions unknown.</span>
        </div>
        <div className="map-actions">{sites.map(site =>
          <button key={site.code} onClick={()=>focusSite.current?.(site)}>{site.code} · {site.area}</button>)}</div>
      </>}
    </div>
    <div className="hazard-map-layout">
      <div style={{ flex: "999 1 270px", minWidth: 0, position: "relative", isolation: "isolate" }}>
        <div ref={element} className="map" />
        <button type="button" disabled={locating || status !== "ready"} onClick={() => locate.current?.()}
          aria-busy={locating} style={{ position: "absolute", bottom: 34, right: 12, zIndex: 1001,
            display: "flex", alignItems: "center", gap: 8, minHeight: 44, padding: "10px 14px",
            border: 0, borderRadius: 24, background: "#fff", color: "#1255b8", fontWeight: 600,
            boxShadow: "0 2px 8px #14233840", cursor: locating ? "wait" : "pointer" }}>
          <svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3" fill="currentColor"/>
            <path d="M12 1v3m0 16v3M1 12h3m16 0h3"/>
          </svg>
          {locating ? "Locating…" : position ? "Update my location" : "My location"}
        </button>
      </div>
      {selected && <section className="hazard-side-panel" aria-label="Hazard details" aria-live="polite">
        <button type="button" aria-label="Close hazard details" onClick={() => closeDetails.current?.()}>×</button>
        <strong>{selected.code} · Historical black spot</strong>
        <h3>{selected.name}</h3>
        <p>{selected.deaths} fatalities reported in 2014</p>
        <p>{history.sitePeriod}</p>
        <p>Marker at the OpenStreetMap locality of {selected.area}. Exact crash coordinates unavailable.</p>
        <a href={history.siteSource} target="_blank" rel="noopener noreferrer">MoRTH · Appendix I · p. 14</a>
        <p>Current status unknown. No live warning.</p>
        <div className="map-actions">
          <button onClick={() => closeDetails.current?.()}>Close</button>
        </div>
      </section>}
    </div>
    {status === "loading" && <div role="status">Loading local roads…</div>}
    {status === "failed" && <div className="error-banner" role="alert">
      Local map data unavailable. <button onClick={() => {
        setStatus("loading");
        setAttempt(n => n + 1);
      }}>Retry</button>
    </div>}
    <div className="map-legend" style={{ position: "static", flexWrap: "wrap" }}>
      <span>Offline map · Zoom to 13+ for streets</span>
      <span>{sites.length} approximate historical areas · No live alerts</span>
      <small><a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors · ODbL</a></small>
    </div>
  </div>;
}
