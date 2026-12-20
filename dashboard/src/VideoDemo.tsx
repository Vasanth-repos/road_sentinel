import { useEffect, useRef, useState } from "react";
import type { ApiClient } from "./api";

type Track = {kind: string; state: "candidate" | "stopped" | "moving" | "uncertain"; seconds: number; box: number[]};
type Sample = { second: number; vehicles: number; boxes: Track[]; stationary: number; traffic: string; pending: boolean };
type Point = [number, number];
type Lane = { name: string; points: Point[] };
const rate = 3;
const colors = {candidate: "#ff675c", stopped: "#ffce54", moving: "#57edbc", uncertain: "#c6d4ee"};
const presets: Record<string, Lane[]> = {
  "80f6f04f2cabc0de953f437c0a127bbd7f8f711175b55175b5477ef4d96291ef": [
    {name: "Near lane", points: [[0,1075],[0,880],[600,700],[1000,640],[1350,640],[1750,1075]]},
  ],
  "f1fb78b80c67f9185c91f7ce280e42e2c923810646172b7cf2fe90ea998e0062": [
    {name: "Towards camera", points: [[60,1080],[660,580],[935,580],[935,1080]]},
    {name: "Away from camera", points: [[975,1080],[985,580],[1330,580],[1900,1080]]},
    {name: "Overpass", points: [[0,450],[1920,440],[1920,510],[0,520]]},
  ],
};

function Overlay({track}: {track: Track}) {
  const [x,y,right,bottom] = track.box;
  const color = colors[track.state];
  const label = [track.kind, track.state, track.seconds ? track.seconds + "s" : ""].join(" ").trim();
  const width = label.length * 7 + 8;
  return <g>
    <rect x={x} y={y} width={right-x} height={bottom-y} stroke={color} strokeWidth="2" fill="none"/>
    <g transform={`translate(${Math.min(x,640-width)},${Math.max(0,y-17)})`}>
      <rect width={width} height="17" fill="#091724" opacity=".9"/>
      <text x="4" y="12" fill={color} fontSize="11" fontFamily="monospace">{label}</text>
    </g>
  </g>;
}

function draw(video: HTMLVideoElement, canvas: HTMLCanvasElement) {
  const ctx = canvas.getContext("2d")!;
  const scale = Math.min(640 / video.videoWidth, 480 / video.videoHeight);
  const w = video.videoWidth * scale, h = video.videoHeight * scale;
  ctx.fillStyle = "#111";
  ctx.fillRect(0, 0, 640, 480);
  ctx.drawImage(video, (640-w)/2, (480-h)/2, w, h);
}

async function sample(video: HTMLVideoElement, canvas: HTMLCanvasElement, second: number) {
  if (video.currentTime !== second) {
    await new Promise<void>((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error("Video seek timed out.")), 8000);
      video.onseeked = () => { clearTimeout(timer); resolve(); };
      video.currentTime = second;
    });
  }
  draw(video, canvas);
  for (const quality of [0.8, 0.6, 0.4, 0.25]) {
    const blob = await new Promise<Blob | null>(done => canvas.toBlob(done, "image/jpeg", quality));
    if (blob && blob.size <= 64000) return blob;
  }
  throw new Error("Sample frame exceeds the local API limit.");
}

export function VideoDemo({ client }: { client: ApiClient }) {
  const video = useRef<HTMLVideoElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const session = useRef("");
  const job = useRef<AbortController>();
  const [url, setUrl] = useState("");
  const [points, setPoints] = useState<Point[]>([]);
  const [lanes, setLanes] = useState<Lane[]>([]);
  const [ready, setReady] = useState(false);
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState<Sample>();
  const [message, setMessage] = useState("Select an authorized, anonymized fixed-camera clip.");
  const [expires, setExpires] = useState(0);

  function stop() {
    job.current?.abort();
    if (session.current) void client.videoDemo("/" + session.current + "/stop").catch(() => {});
    session.current = "";
  }

  useEffect(() => () => { stop(); if (url) URL.revokeObjectURL(url); }, [url, client]);
  useEffect(() => {
    if (!expires) return;
    const timer = setTimeout(() => { setExpires(0); setMessage("Demo alert expired."); }, Math.max(0, expires - Date.now()));
    return () => clearTimeout(timer);
  }, [expires]);

  async function run(verify: boolean) {
    const request = new AbortController();
    job.current = request;
    setBusy(true);
    try {
      if (verify) {
        const alert = await client.videoDemo<{event: string | null; expires: number}>("/" + session.current + "/verify", undefined, request.signal);
        setResult(undefined);
        if (alert.event) setExpires(alert.expires * 1000);
        setMessage(alert.event ? "Verified demo available to connected phones in Driving Mode." : "Alert suppressed by safety checks.");
        return;
      }
      setResult(undefined);
      setMessage("Starting local YOLOX-S and ByteTrack…");
      const start = await client.videoDemo<{session: string}>("", JSON.stringify({points, samples_per_second: rate}), request.signal);
      session.current = start.session;
      const player = video.current!;
      const buffer = document.createElement("canvas");
      buffer.width = 640;
      buffer.height = 480;
      for (let index = 0; index < Math.min(60, player.duration) * rate; index++) {
        const blob = await sample(player, buffer, index / rate);
        if (request.signal.aborted) return;
        const frame = await client.videoDemo<Sample>("/" + start.session + "/frames/" + index, blob, request.signal);
        if (request.signal.aborted) return;
        canvas.current!.getContext("2d")!.drawImage(buffer, 0, 0);
        setResult(frame);
        if (frame.pending) {
          setMessage("Possible stationary obstruction. Check the footage and lane before verifying.");
          return;
        }
        setMessage("Tracking vehicles · 3 samples per video second");
      }
      void client.videoDemo("/" + start.session + "/stop").catch(() => {});
      session.current = "";
      setMessage("No qualifying obstruction detected. Road conditions remain unknown.");
    } catch (error) {
      if (!request.signal.aborted) setMessage(error instanceof Error ? error.message : "Demo failed.");
    } finally {
      if (!request.signal.aborted) setBusy(false);
    }
  }

  return <section className="panel video-panel">
    <div className="panel-head">
      <div><h2>Vehicle tracking</h2><small>YOLOX-S + ByteTrack &middot; Local processing</small></div>
      <span className="badge amber">Simulation only</span>
    </div>
    <label className="clip-input">Video source<input id="clip" type="file" accept="video/mp4,video/webm" disabled={busy || !!expires} onChange={async e => {
      const file = e.target.files?.[0];
      if (!file) return;
      const input = e.currentTarget;
      setReady(false); setResult(undefined); setPoints([]); setLanes([]);
      setMessage("Loading preview…");
      if ([27031139,29782444].includes(file.size) && crypto.subtle) {
        const digest = await crypto.subtle.digest("SHA-256", await file.arrayBuffer());
        if (!input.isConnected || input.files?.[0] !== file) return;
        const hash = Array.from(new Uint8Array(digest), n => n.toString(16).padStart(2,"0")).join("");
        setLanes(presets[hash] ?? []);
      }
      setUrl(URL.createObjectURL(file));
    }}/></label>
    <div className="review-grid">
      <div className="preview">
        {!ready && <label className="preview-prompt" htmlFor="clip">
          <svg width="44" height="44" viewBox="0 0 48 48" fill="none" stroke="currentColor" strokeWidth="2">
            <rect x="4" y="8" width="40" height="32" rx="6"/><path d="M20 17l11 7-11 7z"/>
          </svg>
          <strong>Select a fixed-camera clip</strong>
          <span>MP4 or WebM &middot; 12 to 60 seconds</span>
        </label>}
        {url && <video ref={video} hidden muted playsInline preload="auto" src={url}
          onError={() => setMessage("Cannot decode this clip. Try MP4 or WebM.")}
          onLoadedData={e => {
            const player = e.currentTarget;
            if (!(player.duration >= 12 && player.duration <= 60.1)) return setMessage("Choose a clip between 12 and 60 seconds.");
            draw(player, canvas.current!); setReady(true); setMessage("Mark four corners of the active lane in order.");
          }}/>}
        <canvas width="640" height="480" ref={canvas} style={{width:"100%",display:"block"}}/>
        <svg viewBox="0 0 640 480" style={{position:"absolute",inset:0,width:"100%",cursor:"crosshair"}}
          onClick={e => {
            if (!ready || busy || points.length >= 4) return;
            const rect = e.currentTarget.getBoundingClientRect();
            setPoints([...points, [Math.round((e.clientX-rect.left)*640/rect.width),Math.round((e.clientY-rect.top)*480/rect.height)]]);
          }}>
          <polygon points={points.map(p=>p.join(",")).join(" ")} fill="#00dac524" stroke="#00dac5" strokeWidth="3"/>
          {points.map(([x,y],i)=><circle key={i} cx={x} cy={y} r="6" fill="white" stroke="#007874"/>)}
          {result?.boxes.map((track,i) => <Overlay key={i} track={track}/>)}
        </svg>
      </div>
      <div className="review-controls">
        <strong>Active lane · {points.length} corners</strong>
        {ready && !busy && !expires && !result?.pending && <div className="row-actions">
          {lanes.map(lane => <button key={lane.name} onClick={() => {
            setResult(undefined);
            setPoints(lane.points.map(([x,y]) => [Math.round(x/3),60+Math.round(y/3)] as Point));
            setMessage("Check the shaded lane against the video before analysis.");
          }}>{lane.name}</button>)}
        </div>}
        <p>Exclude shoulders, parking and traffic lights. Keep the vehicle’s ground contact inside the marked area.</p>
        <p>Anna Salai eastbound is simulated. Sampled frames stay on this computer.</p><p role="status">{message}</p>
        {result && <p>Frame at {result.second}s · {result.vehicles} vehicles · Longest stop {result.stationary}s · {result.traffic.replaceAll("_"," ")}</p>}
        <div className="row-actions">
          {!busy && !expires && (result?.pending
            ? <button onClick={() => run(true)}>Verify obstruction for demo</button>
            : <button disabled={!ready || points.length < 4} onClick={() => run(false)}>Analyze video</button>)}
          <button className="reset" onClick={() => {
            stop(); setExpires(0); setBusy(false); setResult(undefined); setPoints([]);
            setMessage("Replay reset. Mark the lane to start again.");
          }}>Stop and reset</button>
        </div>
        <p className="muted">Phone connection · USB reverse port 8000. Open Driving Mode → Video demo. Keep the app visible.</p>
      </div>
    </div>
  </section>;
}
