import { useEffect, useState } from "react";
import type { ApiClient } from "./api";
import { corridorSchema, displayMs, type Corridor } from "./signboardDecision";
import "./signboard.css";

const initial = {speed:68, limit:50, uncertainty:2, age:0, targets:1, direction:"eastbound",
  network:"online", sensor:"healthy", calibration:"valid", record:"verified", controller:true};
const scenes = [
  ["Above limit", {}], ["Within limit", {speed:42}], ["Borderline", {speed:51, uncertainty:3}],
  ["Mixed traffic", {targets:3}], ["Opposite lane", {direction:"westbound"}],
  ["Network loss", {network:"offline"}], ["Expired limit", {record:"expired"}],
  ["Sensor fault", {sensor:"unavailable"}], ["Power loss", {controller:false}],
] as const;
const sliders = [
  ["speed","Speed",0,120], ["limit","Posted limit",20,120], ["uncertainty","Uncertainty",0,15],
  ["targets","Targets",0,3], ["age","Sample age",-5,20]
] as const;
const choices = {
  direction:["eastbound","westbound"], calibration:["valid","invalid"], sensor:["healthy","unavailable"],
  network:["online","offline"], record:["verified","expired","conflicting","wrong_site"]
};

export function SignboardSimulator({client}: {client: ApiClient}) {
  const [reading,setReading] = useState(initial);
  const [scenario,setScenario] = useState("sustained");
  const [night,setNight] = useState(false);
  const [step,setStep] = useState<number|null>(null);
  const [activeScene,setActiveScene] = useState<number|null>(0);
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
        <button className="primary" onClick={()=>step === null ? play(0) : setStep(null)}>{step === null ? "Play 9 scenes" : "Stop replay"}</button>
      </div>
      <div className="scenes">{scenes.map(([name,change],i)=>
        <button key={name} aria-pressed={step === i || (step === null && activeScene === i)} onClick={()=>edit({...initial,...change}, i)}>{name}</button>)}</div>
      <div className="corridor-visual" aria-label="Interactive corridor diagram">
        <svg viewBox="0 0 720 110" className="corridor-svg">
          <rect x="0" y="24" width="720" height="62" rx="8" fill={night ? "#1e293b" : "#334155"}/>
          <line x1="16" y1="55" x2="704" y2="55" stroke="#eab308" strokeWidth="2.5" strokeDasharray="12 10"/>
          <circle cx="80" cy="55" r="7" fill="#38bdf8"/>
          <text x="80" y="16" textAnchor="middle" fill="#475569" fontSize="11" fontWeight="600">A · Upstream</text>
          <rect x="342" y="10" width="36" height="14" rx="3" fill={display ? "#f59e0b" : "#475569"}/>
          <text x="360" y="103" textAnchor="middle" fill="#475569" fontSize="11" fontWeight="600">B · Digital signboard ({reading.limit} km/h)</text>
          {reading.sensor === "healthy" && reading.controller && (
            <polygon points="360,24 238,52 238,76" fill={gaugeColor} opacity="0.22"/>
          )}
          {Array.from({ length: Math.max(0, reading.targets) }).map((_, idx) => {
            const x = reading.direction === "eastbound" ? 210 - idx * 38 : 470 + idx * 38;
            const y = reading.direction === "eastbound" ? 64 : 34;
            return (
              <g key={idx}>
                <rect x={x} y={y} width="28" height="13" rx="4" fill={gaugeColor} stroke="#fff" strokeWidth="1.5"/>
                <rect x={x + 2} y={y - 16} width="24" height="13" rx="3" fill="#0f172a"/>
                <text x={x + 14} y={y - 6} textAnchor="middle" fill="#f8fafc" fontSize="9" fontWeight="700">{reading.speed}</text>
              </g>
            );
          })}
          <rect x="615" y="24" width="26" height="62" fill="#ffffff28"/>
          <text x="628" y="16" textAnchor="middle" fill="#475569" fontSize="11" fontWeight="600">C · Village crossing</text>
        </svg>
      </div>
    </div>
    <div className="sim-grid">
      <section className={"roadside-sign"+(night?" night":"")}>
        <div style={{ display: "flex", justifyContent: "space-between", width: "100%", alignItems: "center" }}>
          <span className="sim-label">B · DIGITAL SIGNBOARD (SIMULATED)</span>
          <span className="badge" style={{ background: display ? "#fef3c7" : "#334155", color: display ? "#92400e" : "#f8fafc" }}>{statusPill}</span>
        </div>
        <svg viewBox="0 0 140 82" width="160" height="92" style={{ marginTop: 10 }} aria-label={`Speed gauge ${reading.speed} km/h`}>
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
