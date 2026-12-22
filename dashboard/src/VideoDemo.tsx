import { useEffect, useRef, useState } from "react";
import type { ApiClient } from "./api";

type Track = {kind: string; state: "candidate" | "stopped" | "moving" | "uncertain"; seconds: number; box: number[]};
type Sample = { second: number; vehicles: number; boxes: Track[]; stationary: number; traffic: string; pending: boolean };
type HazardSummary = {
  framesAnalyzed: number;
  durationSeconds: number;
  maxStationary: number;
  stoppedKinds: string[];
  movingKinds: string[];
  pendingCandidate: boolean;
};
type Point = [number, number];
type Lane = { name: string; points: Point[] };
const rate = 3;
const DEFAULT_VIDEO_URL = import.meta.env.BASE_URL + "demo/pexels_hazard_car_night.mp4";
const DEFAULT_LANES: Lane[] = [
  {name: "Full roadway", points: [[0,1080],[0,680],[520,600],[1460,600],[1920,740],[1920,1080]]},
];
const toCanvasPoints = (pts: Point[]): Point[] => pts.map(([x, y]) => [Math.round(x / 3), 60 + Math.round(y / 3)] as Point);
const colors = {candidate: "#ff675c", stopped: "#ffce54", moving: "#57edbc", uncertain: "#c6d4ee"};
const presets: Record<string, Lane[]> = {
  "80f6f04f2cabc0de953f437c0a127bbd7f8f711175b55175b5477ef4d96291ef": DEFAULT_LANES,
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
  const targetTime = second <= 0 ? 0.05 : second;
  if (Math.abs(video.currentTime - targetTime) > 0.01) {
    await new Promise<void>((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error("Video seek timed out.")), 8000);
      video.addEventListener("seeked", () => { clearTimeout(timer); resolve(); }, { once: true });
      video.currentTime = targetTime;
    });
  }
  await new Promise<void>(resolve => requestAnimationFrame(() => resolve()));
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
  const [url, setUrl] = useState(DEFAULT_VIDEO_URL);
  const [isObjectUrl, setIsObjectUrl] = useState(false);
  const [points, setPoints] = useState<Point[]>(() => toCanvasPoints(DEFAULT_LANES[0].points));
  const [lanes, setLanes] = useState<Lane[]>(DEFAULT_LANES);
  const [ready, setReady] = useState(false);
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState<Sample>();
  const [summary, setSummary] = useState<HazardSummary>();
  const [message, setMessage] = useState("Loading default hazard detection clip…");
  const [expires, setExpires] = useState(0);

  function stop() {
    job.current?.abort();
    if (session.current) void client.videoDemo("/" + session.current + "/stop").catch(() => {});
    session.current = "";
  }

  useEffect(() => () => { stop(); if (isObjectUrl && url) URL.revokeObjectURL(url); }, [url, isObjectUrl, client]);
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
      setSummary(undefined);
      setMessage("Starting local YOLOX-S and ByteTrack…");
      const start = await client.videoDemo<{session: string}>("", JSON.stringify({points, samples_per_second: rate}), request.signal);
      session.current = start.session;
      const player = video.current!;
      const buffer = document.createElement("canvas");
      buffer.width = 640;
      buffer.height = 480;
      const totalFrames = Math.floor(Math.min(60, player.duration) * rate);
      let maxStationary = 0;
      let pendingCandidate = false;
      const stoppedSet = new Set<string>();
      const movingSet = new Set<string>();
      for (let index = 0; index < totalFrames; index++) {
        const blob = await sample(player, buffer, index / rate);
        if (request.signal.aborted) return;
        const frame = await client.videoDemo<Sample>("/" + start.session + "/frames/" + index, blob, request.signal);
        if (request.signal.aborted) return;
        canvas.current!.getContext("2d")!.drawImage(buffer, 0, 0);
        setResult(frame);
        maxStationary = Math.max(maxStationary, frame.stationary);
        if (frame.pending) pendingCandidate = true;
        for (const box of frame.boxes) {
          if (box.state === "stopped" || box.state === "candidate") stoppedSet.add(box.kind);
          if (box.state === "moving") movingSet.add(box.kind);
        }
        setMessage(`Analyzing full clip · frame ${index + 1}/${totalFrames} (${Math.round((index + 1) / totalFrames * 100)}%)`);
      }
      if (!pendingCandidate) {
        void client.videoDemo("/" + start.session + "/stop").catch(() => {});
        session.current = "";
      }
      const completed: HazardSummary = {
        framesAnalyzed: totalFrames,
        durationSeconds: Math.round(Math.min(60, player.duration) * 10) / 10,
        maxStationary: Math.round(maxStationary * 10) / 10,
        stoppedKinds: Array.from(stoppedSet),
        movingKinds: Array.from(movingSet),
        pendingCandidate,
      };
      setSummary(completed);
      if (completed.pendingCandidate || completed.stoppedKinds.length > 0) {
        const kinds = completed.stoppedKinds.length ? completed.stoppedKinds.join(", ") : "vehicle";
        setMessage(`Analysis complete: Stationary ${kinds} obstruction detected in active lane (max continuous stop ${completed.maxStationary}s).`);
      } else {
        setMessage("Analysis complete: No qualifying stationary hazard detected in the active lane.");
      }
    } catch (error) {
      if (!request.signal.aborted) setMessage(error instanceof Error ? error.message : "Demo failed.");
    } finally {
      if (!request.signal.aborted) setBusy(false);
    }
  }

  return <section className="panel video-panel">
    <div className="panel-head">
      <div><h2>Hazard detection demo</h2><small>YOLOX-S + ByteTrack &middot; Default clip: pexels_hazard_car_night.mp4</small></div>
      <span className="badge amber">Simulation only</span>
    </div>
    <div className="review-grid">
      <div className="preview">
        {!ready && <div className="preview-prompt">
          <svg width="44" height="44" viewBox="0 0 48 48" fill="none" stroke="currentColor" strokeWidth="2">
            <rect x="4" y="8" width="40" height="32" rx="6"/><path d="M20 17l11 7-11 7z"/>
          </svg>
          <strong>Loading fixed-camera clip</strong>
          <span>pexels_hazard_car_night.mp4</span>
        </div>}
        {url && <video ref={video} muted playsInline preload="auto" src={url}
          style={{ position: "absolute", width: 1, height: 1, opacity: 0, pointerEvents: "none" }}
          onError={() => setMessage("Cannot decode this clip. Try MP4 or WebM.")}
          onLoadedData={e => {
            const player = e.currentTarget;
            if (!(player.duration >= 12 && player.duration <= 60.1)) return setMessage("Choose a clip between 12 and 60 seconds.");
            const paintPreview = () => {
              draw(player, canvas.current!);
              setReady(true);
              setMessage(points.length >= 4 ? "Default clip & active lane ready. Click Analyze video to run full hazard detection." : "Mark four corners of the active lane in order.");
            };
            if (player.currentTime < 0.05) {
              player.addEventListener("seeked", () => requestAnimationFrame(paintPreview), { once: true });
              player.currentTime = 0.05;
            } else {
              requestAnimationFrame(paintPreview);
            }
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
        {summary && <div style={{padding:"10px 12px",borderRadius:8,border:"1px solid #d8e3eb",background: summary.stoppedKinds.length || summary.pendingCandidate ? "#fff6ed" : "#f3f7fa"}}>
          <strong>{summary.stoppedKinds.length || summary.pendingCandidate ? `Hazard detected: Stationary ${summary.stoppedKinds.join(", ") || "vehicle"} in active lane` : "No stationary hazard detected"}</strong>
          <small style={{display:"block",marginTop:4}}>
            Analyzed {summary.framesAnalyzed} frames ({summary.durationSeconds}s) · Longest continuous stop: {summary.maxStationary}s
            {summary.movingKinds.length ? ` · Moving traffic observed: ${summary.movingKinds.join(", ")}` : ""}
            {summary.pendingCandidate ? " · Pending operator verification" : ""}
          </small>
        </div>}
        <div className="row-actions">
          {!busy && !expires && (summary?.pendingCandidate || result?.pending
            ? <button onClick={() => run(true)}>Verify obstruction for demo</button>
            : <button disabled={!ready || points.length < 4} onClick={() => run(false)}>Analyze video</button>)}
          <button className="reset" onClick={() => {
            stop(); setExpires(0); setBusy(false); setResult(undefined); setSummary(undefined); setPoints([]);
            setMessage("Replay reset. Mark the lane or select a preset to start again.");
          }}>Stop and reset</button>
        </div>
        <p className="muted">Phone connection · USB reverse port 8000. Open Driving Mode → Hazard detection demo. Keep the app visible.</p>
      </div>
    </div>
  </section>;
}
