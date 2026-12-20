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
  }
  useEffect(() => {
    if (step === null || !result) return;
    const timer = setTimeout(()=>step+1 < scenes.length ? play(step+1) : setStep(null),3500);
    return ()=>clearTimeout(timer);
  },[step,result]);

  function edit(change: Partial<typeof initial>) {
    setStep(null);
    setReading({...reading,...change});
    retry(v=>v+1);
  }
  const display = current?.expired ? "" : result?.board.message;
  return <div className="rural">
    <div className="panel">
      <div className="panel-head">
        <div><h2>Village approach · Eastbound</h2><small>Synthetic replay only · No physical sign or enforcement</small></div>
        <button className="primary" onClick={()=>step === null ? play(0) : setStep(null)}>{step === null ? "Play 9 scenes" : "Stop replay"}</button>
      </div>
      <div className="scenes">{scenes.map(([name,change],i)=>
        <button key={name} aria-pressed={step === i} onClick={()=>edit({...initial,...change})}>{name}</button>)}</div>
    </div>
    <div className="sim-grid">
      <section className={"roadside-sign"+(night?" night":"")}>
        <span className="sim-label">B · SIMULATED SPEED FEEDBACK</span>
        <div className="led-display" role="status">{display}</div>
        <small>{current?.error || (current?.expired ? "Display expired" : result ? result.board.mode.replaceAll("_"," ") : "Checking sample…")}</small>
        <p>{result?.board.reason_codes.join(" · ").replaceAll("_"," ").toLowerCase()}</p>
        <button className="ghost" onClick={()=>edit({})}>Resample</button>
      </section>
      <section className="control-panel">
        <h2>Single measurement</h2>
        <div className="inputs">{sliders.map(([field,label,min,max])=>
          <label key={field}>{label}<div className="control-row">
            <input type="range" min={min} max={max} value={reading[field]} onChange={e=>edit({[field]:Number(e.target.value)})}/>
            <output>{reading[field]}{field==="age"?" s":field==="targets"?"":" km/h"}</output>
          </div></label>)}
          {Object.entries(choices).map(([field,values])=>
            <label key={field}>{field}<select value={String(reading[field as keyof typeof reading])} onChange={e=>edit({[field]:e.target.value})}>
              {values.map(v=><option key={v} value={v}>{v.replaceAll("_"," ")}</option>)}
            </select></label>)}
        </div>
        <div className="scenes">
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
