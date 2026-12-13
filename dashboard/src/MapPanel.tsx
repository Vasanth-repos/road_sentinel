import { useEffect, useRef } from "react";
import maplibregl from "maplibre-gl";
import type { Hazard } from "./types";

export function MapPanel({ hazards }: { hazards: Hazard[] }) {
  const element = useRef<HTMLDivElement>(null);
  useEffect(() => { if (!element.current) return; const map = new maplibregl.Map({ container: element.current, attributionControl: false, center: [80.2447, 13.0358], zoom: 11, style: { version: 8, sources: { road: { type: "geojson", data: { type: "FeatureCollection", features: [{ type: "Feature", geometry: { type: "LineString", coordinates: [[80.20, 13.02], [80.2447, 13.0358], [80.29, 13.05]] }, properties: {} }] } } }, layers: [{ id: "road", type: "line", source: "road", paint: { "line-color": "#1d5f8a", "line-width": 6 } }] } }); map.on("load", () => { if (hazards.length) map.addControl(new maplibregl.NavigationControl(), "top-right"); }); return () => map.remove(); }, [hazards.length]);
  return <div className="map-wrap"><div ref={element} className="map"/><div className="map-legend"><span><i className="legend-line navy"/>Road segment</span><span><i className="legend-dot amber-dot"/>Pending</span><span><i className="legend-dot red-dot"/>Verified hazard</span><small>{hazards.length} authorized records in view</small></div></div>;
}
