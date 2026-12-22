import { useEffect, useState } from "react";
import type { ApiClient } from "./api";
import { corridorSchema, displayMs, type Corridor } from "./signboardDecision";
import "./signboard.css";

const initial = {speed:68, limit:50, uncertainty:2, age:0, targets:1, direction:"eastbound",
  network:"online", sensor:"healthy", calibration:"valid", record:"verified", controller:true};
const scenes = [
  ["Above limit", {}], ["Within limit", {speed:42}], ["Borderline", {speed:51, uncertainty:3}],
  ["Mixed traffic", {targets:3}],
  ["Network loss", {network:"offline"}], ["Expired limit", {record:"expired"}],
  ["Sensor fault", {sensor:"unavailable"}], ["Power loss", {controller:false}],
] as const;
const sliders = [
  ["speed","Speed",0,120], ["limit","Posted limit",20,120], ["uncertainty","Uncertainty",0,15],
  ["targets","Targets",0,3], ["age","Sample age",-5,20]
] as const;
const choices = {
  calibration:["valid","invalid"], sensor:["healthy","unavailable"],
  network:["online","offline"], record:["verified","expired","conflicting","wrong_site"]
};

export function SignboardSimulator({client}: {client: ApiClient}) {
  const [reading,setReading] = useState(initial);
  const [scenario,setScenario] = useState("sustained");
  const [night,setNight] = useState(false);
  const [step,setStep] = useState<number|null>(null);
  const [activeScene,setActiveScene] = useState<number|null>(0);
  const [selectedStation,setSelectedStation] = useState<"A" | "B" | "C">("B");
  const [attempt,retry] = useState(0);
  const [response,setResponse] = useState<{key:string; result?:Corridor; expired?:boolean; error?:string}>();
  const body = JSON.stringify({...reading,scenario});
  const key = body + ":" + attempt;
  const current = response?.key === key ? response : undefined;
  const result = current?.result;

  useEffect(() => {
    const request = new AbortController();
    let expiry: number | undefined;
    const timer = window.setTimeout(async () => {
      const start = performance.now();
      try {
        const raw = await client.localDemo("/api/v1/dashboard/corridor-demo", body, request.signal);
        if (request.signal.aborted) return;
        const result = corridorSchema.parse(raw);
        const ms = displayMs(result, performance.now()-start);
        setResponse({key,result,expired:!ms && !!result.board.message});
        if (ms) expiry = window.setTimeout(()=>setResponse({key,result,expired:true}),ms);
      } catch {
        if (!request.signal.aborted) {
          setStep(null);
          setResponse({key,error:"Simulation unavailable. Check the local API and operator access."});
        }
      }
    },150);
    return () => { clearTimeout(timer); clearTimeout(expiry); request.abort(); };
  },[client,key,body]);

  function play(i: number) {
    setReading({...initial,...scenes[i][1]});
    retry(v=>v+1);
    setStep(i);
    setActiveScene(i);
  }
  useEffect(() => {
    if (step === null || !result) return;
    const timer = setTimeout(()=>step+1 < scenes.length ? play(step+1) : setStep(null),3500);
    return ()=>clearTimeout(timer);
  },[step,result]);

  function edit(change: Partial<typeof initial>, sceneIdx: number | null = null) {
    setStep(null);
    setActiveScene(sceneIdx);
    setReading({...reading,...change});
    retry(v=>v+1);
  }
  const display = current?.expired ? "" : result?.board.message;
  const speedRatio = Math.min(1, Math.max(0, reading.speed / 120));
  const limitRatio = Math.min(1, Math.max(0, reading.limit / 120));
  const isOver = reading.speed > reading.limit + reading.uncertainty;
  const isBorder = !isOver && reading.speed + reading.uncertainty >= reading.limit;
  const gaugeColor = !reading.controller || reading.sensor !== "healthy" ? "#64748b" : isOver ? "#ef4444" : isBorder ? "#f59e0b" : "#22c55e";
  const arcLen = 157;
  const limitAngle = -Math.PI + limitRatio * Math.PI;
  const lx = 70 + 50 * Math.cos(limitAngle);
  const ly = 65 + 50 * Math.sin(limitAngle);
  const statusPill = !reading.controller ? "POWER OFF" : current?.expired ? "HOLD EXPIRED" : result?.board.message ? "DISPLAY ACTIVE" : "SUPPRESSED";
  return <div className="rural">
    <div className="panel">
      <div className="panel-head">
        <div><h2>Village approach · Eastbound</h2><small>Synthetic replay only · No physical sign or enforcement</small></div>
        <button className="primary" onClick={()=>step === null ? play(0) : setStep(null)}>{step === null ? `Play ${scenes.length} scenes` : "Stop replay"}</button>
      </div>
      <div className="scenes">{scenes.map(([name,change],i)=>
        <button key={name} aria-pressed={step === i || (step === null && activeScene === i)} onClick={()=>edit({...initial,...change}, i)}>{name}</button>)}</div>
      <div className="corridor-visual" aria-label="Interactive corridor diagram">
        <svg viewBox="0 0 800 164" className="corridor-svg">
          {/* Roadside shoulders */}
          <rect x="0" y="24" width="800" height="104" rx="4" fill="#e2e8f0" />
          {/* Grassy verge */}
          <rect x="0" y="24" width="800" height="10" fill="#cbd5e1" />
          <rect x="0" y="118" width="800" height="10" fill="#cbd5e1" />
          {/* Asphalt carriageway */}
          <rect x="0" y="34" width="800" height="84" fill={night ? "#0f172a" : "#1e293b"} />
          {/* Solid white edge lines */}
          <line x1="0" y1="38" x2="800" y2="38" stroke="#f8fafc" strokeWidth="2" opacity="0.8" />
          <line x1="0" y1="114" x2="800" y2="114" stroke="#f8fafc" strokeWidth="2" opacity="0.8" />
          {/* Dashed lane divider */}
          <line x1="16" y1="76" x2="784" y2="76" stroke="#cbd5e1" strokeWidth="2" strokeDasharray="14 12" opacity="0.6" />
          {/* Lane direction label */}
          <text x="165" y="100" fill="#94a3b8" fontSize="11" fontWeight="700" opacity="0.55">EASTBOUND APPROACH →</text>

          {/* Zebra village crossing at Station C */}
          <g onClick={() => setSelectedStation("C")} style={{ cursor: "pointer" }}>
            {[42, 54, 66, 78, 90, 102].map(yPos => (
              <rect key={yPos} x="688" y={yPos} width="34" height="7" rx="1" fill="#f8fafc" opacity="0.85" />
            ))}
            <polygon points="705,6 694,24 716,24" fill="#fef3c7" stroke="#d97706" strokeWidth="2" />
            <text x="705" y="21" textAnchor="middle" fill="#92400e" fontSize="10" fontWeight="800">!</text>
            <text x="705" y="145" textAnchor="middle" fill={selectedStation === "C" ? "#0f766e" : "#334155"} fontSize="11" fontWeight="700">C · Village crossing (500 m)</text>
          </g>

          {/* Station A: Upstream sensor */}
          <g onClick={() => setSelectedStation("A")} style={{ cursor: "pointer" }}>
            <line x1="88" y1="22" x2="88" y2="36" stroke="#475569" strokeWidth="3" />
            <circle cx="88" cy="20" r="7" fill="#0284c7" stroke="#fff" strokeWidth="2" />
            <circle cx="88" cy="76" r="6" fill="#38bdf8" stroke="#fff" strokeWidth="2" />
            <text x="88" y="145" textAnchor="middle" fill={selectedStation === "A" ? "#0f766e" : "#334155"} fontSize="11" fontWeight="700">A · Upstream (0 m)</text>
          </g>

          {/* Station B: Digital signboard gantry + radar zone */}
          <g onClick={() => setSelectedStation("B")} style={{ cursor: "pointer" }}>
            {reading.sensor === "healthy" && reading.controller && (
              <>
                <polygon points="410,34 250,62 250,112" fill={gaugeColor} opacity="0.18" />
                <path d="M 390 42 A 24 24 0 0 0 384 58" fill="none" stroke={gaugeColor} strokeWidth="2" opacity="0.7" />
                <path d="M 378 44 A 36 36 0 0 0 370 66" fill="none" stroke={gaugeColor} strokeWidth="1.8" opacity="0.45" />
              </>
            )}
            <rect x="352" y="4" width="116" height="24" rx="4" fill="#0f172a" stroke={display ? "#f59e0b" : "#475569"} strokeWidth="2" />
            <text x="410" y="20" textAnchor="middle" fill={display ? "#fbbf24" : "#94a3b8"} fontSize="10" fontWeight="800">
              {display ? display.slice(0, 16) : !reading.controller ? "POWER OFF" : "SIGN BLANK"}
            </text>
            <circle cx="486" cy="16" r="11" fill="#fff" stroke="#dc2626" strokeWidth="2.5" />
            <text x="486" y="20" textAnchor="middle" fill="#0f172a" fontSize="9" fontWeight="800">{reading.limit}</text>
            <text x="410" y="145" textAnchor="middle" fill={selectedStation === "B" ? "#0f766e" : "#334155"} fontSize="11" fontWeight="700">B · Digital signboard (250 m)</text>
          </g>

          {/* Animated Vehicles */}
          {Array.from({ length: Math.max(0, reading.targets) }).map((_, idx) => {
            const isEast = reading.direction === "eastbound";
            const x = isEast ? 245 - idx * 58 : 515 + idx * 58;
            const y = isEast ? 86 : 48;
            const delta = reading.speed - reading.limit;
            return (
              <g key={idx} className={reading.speed > 0 ? "corridor-car" : undefined}>
                {/* Headlight glow in night mode */}
                {night && (
                  <polygon
                    points={isEast ? `${x+36},${y+5} ${x+72},${y-4} ${x+72},${y+22} ${x+36},${y+13}` : `${x},${y+5} ${x-36},${y-4} ${x-36},${y+22} ${x},${y+13}`}
                    fill="#fef08a"
                    opacity="0.28"
                  />
                )}
                {/* Car body */}
                <rect x={x} y={y} width="36" height="17" rx="4" fill={gaugeColor} stroke="#fff" strokeWidth="1.5" />
                {/* Windshield */}
                <rect x={isEast ? x + 21 : x + 6} y={y + 3} width="9" height="11" rx="2" fill="#e2e8f0" opacity="0.85" />
                {/* Speed pill */}
                <rect x={x - 6} y={y - 17} width="48" height="14" rx="3" fill="#0f172a" />
                <text x={x + 18} y={y - 7} textAnchor="middle" fill="#f8fafc" fontSize="9" fontWeight="700">
                  {reading.speed} {delta > 0 ? `(+${delta})` : ""}
                </text>
              </g>
            );
          })}
          {reading.targets === 0 && (
            <text x="290" y="99" textAnchor="middle" fill="#94a3b8" fontSize="11" fontWeight="600">No targets in radar zone</text>
          )}
        </svg>
        <div className="corridor-telemetry">
          <span><strong>Selected:</strong> Station {selectedStation} — {selectedStation === "A" ? "Upstream baseline speed capture" : selectedStation === "B" ? `Signboard gate (${display || "suppressed"} · age ${reading.age}s)` : "Village & pedestrian crossing zone"}</span>
          <span><strong>Est. stopping distance:</strong> ~{Math.round((reading.speed * reading.speed) / 110)} m (vs ~{Math.round((reading.limit * reading.limit) / 110)} m at limit)</span>
          <span><strong>Radar / Link:</strong> {reading.sensor} · {reading.network} · {reading.record.replaceAll("_", " ")}</span>
        </div>
      </div>
    </div>
    <div className="sim-grid">
      <section className={"roadside-sign"+(night?" night":"")}>
        <div style={{ display: "flex", justifyContent: "space-between", width: "100%", alignItems: "center" }}>
          <span className="sim-label">B · DIGITAL SIGNBOARD (SIMULATED)</span>
          <span className="badge" style={{ background: display ? "#fef3c7" : "#334155", color: display ? "#92400e" : "#f8fafc" }}>{statusPill}</span>
        </div>
        <svg viewBox="0 0 140 82" width="124" height="72" style={{ marginTop: 4 }} aria-label={`Speed gauge ${reading.speed} km/h`}>
          <path d="M 20 65 A 50 50 0 0 1 120 65" fill="none" stroke="#334155" strokeWidth="10" strokeLinecap="round"/>
          <path d="M 20 65 A 50 50 0 0 1 120 65" fill="none" stroke={gaugeColor} strokeWidth="10" strokeLinecap="round"
            strokeDasharray={`${speedRatio * arcLen} ${arcLen}`} style={{ transition: "stroke-dasharray 250ms ease, stroke 200ms ease" }}/>
          <circle cx={lx} cy={ly} r="4" fill="#fff" stroke="#0f172a" strokeWidth="1.5"/>
          <text x="70" y="56" textAnchor="middle" fill="#f8fafc" fontSize="22" fontWeight="700">{reading.speed}</text>
          <text x="70" y="71" textAnchor="middle" fill="#cbd5e1" fontSize="10">km/h · Limit {reading.limit}</text>
        </svg>
        <div className="led-display" role="status">
          {display || <span className="led-muted">{!reading.controller ? "SIGNBOARD OFF" : current?.expired ? "DISPLAY EXPIRED" : "NO ACTIVE WARNING"}</span>}
        </div>
        <small>{current?.error || (current?.expired ? "Hold window expired — click Resample" : result ? result.board.mode.replaceAll("_"," ") : "Checking sample…")}</small>
        <p className="sim-reasons">{result?.board.reason_codes.length ? result.board.reason_codes.join(" · ").replaceAll("_"," ").toLowerCase() : "All safety checks passed"}</p>
        <button className="ghost" onClick={()=>edit({}, activeScene)}>Resample</button>
      </section>
      <section className="control-panel">
        <div>
          <h2>Single measurement</h2>
          <div className="inputs">{sliders.map(([field,label,min,max])=>
            <label key={field} className={field === "age" ? "full-span" : undefined}>{label}<div className="control-row">
              <input type="range" min={min} max={max} value={reading[field]} onChange={e=>edit({[field]:Number(e.target.value)})}/>
              <output>{reading[field]}{field==="age"?" s":field==="targets"?"":" km/h"}</output>
            </div></label>)}
            {Object.entries(choices).map(([field,values])=>
              <label key={field}>{field}<select value={String(reading[field as keyof typeof reading])} onChange={e=>edit({[field]:e.target.value})}>
                {values.map(v=><option key={v} value={v}>{v.replaceAll("_"," ")}</option>)}
              </select></label>)}
          </div>
        </div>
        <div className="control-checks">
          <label><input type="checkbox" checked={reading.controller} onChange={e=>edit({controller:e.target.checked})}/> Board power</label>
          <label><input type="checkbox" checked={night} onChange={e=>setNight(e.target.checked)}/> Night display</label>
        </div>
      </section>
    </div>
    <section className="panel">
      <div className="panel-head"><div><h2>Do speeds drop at the crossing?</h2>
        <small>Independent synthetic batches · ±2 km/h uncertainty · No vehicle matching</small></div>
        <select aria-label="Crossing scenario" value={scenario} onChange={e=>{setScenario(e.target.value); setStep(null);}}>
          <option value="sustained">Sustained slowdown</option><option value="rebound">Speed rebounds</option>
          <option value="missing">Crossing counter offline</option>
        </select>
      </div>
      <div className="stations">{result?.stations.map(({site,before,after})=>
        <article key={site}><strong>{site}</strong>
          {[before,after].map((d,i)=><div key={i}>
            <div className="pair"><span>{i ? "After" : "Before"}</span><b>{d.p85 == null ? "Unavailable" : d.p85+" km/h"}</b></div>
            {d.p85 != null && <><meter aria-label={site+" P85 "+(i?"after":"before")} min={0} max={120} value={d.p85}/>
              <small>Median {d.median} · {d.samples} samples<br/>{d.above} above · {d.within} within · {d.uncertain} uncertain</small></>}
          </div>)}
        </article>)}</div>
      <p role="status">{result?.review || current?.error || "Loading comparison…"}</p>
      <small>Bars show the 85th percentile speed (P85). Only the posted limit and record validity affect batch classification. These scenarios are illustrative.</small>
    </section>
  </div>;
}
