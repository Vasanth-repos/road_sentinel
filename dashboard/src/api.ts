import { z } from "zod";
import type { Audit, Hazard, Role, Summary, Task, SpeedAnalytics } from "./types";

const hazardSchema = z.object({ hazard_id: z.string(), event_id: z.string(), hazard_type: z.string(), segment_id: z.string(), source_id: z.string(), direction: z.string(), road_zone: z.string(), severity: z.string(), detection_confidence: z.number(), evidence_summary: z.string(), observed_at: z.string(), expires_at: z.string(), source_health: z.string(), coverage_status: z.string(), verification_status: z.string(), lifecycle_status: z.string(), assurance: z.object({ eligible_for_publication: z.boolean(), decision_status: z.string(), reason_codes: z.array(z.string()), explanation: z.string(), evaluated_at: z.string() }) });

export class ApiClient {
  constructor(private readonly baseUrl: string, private readonly token: string, private readonly role: Role) {}
  private async get<T>(path: string, signal?: AbortSignal): Promise<T> { const response = await fetch(`${this.baseUrl}${path}`, { signal, headers: { "X-Admin-Token": this.token, "X-Role": this.role } }); if (!response.ok) throw new Error(`API ${response.status}: ${await response.text()}`); return response.json() as Promise<T>; }
  summary(signal?: AbortSignal) { return this.get<Summary>("/api/v1/dashboard/summary", signal); }
  async videoDemo<T>(path: string, body?: Blob | string, signal?: AbortSignal): Promise<T> {
    return this.localDemo<T>("/api/v1/video-demo" + path, body, signal);
  }
  async localDemo<T>(path: string, body?: Blob | string, signal?: AbortSignal): Promise<T> {
    const url = new URL(path, this.baseUrl);
    if (!["127.0.0.1", "localhost"].includes(url.hostname) || !["127.0.0.1", "localhost"].includes(location.hostname))
      throw new Error("Demo requires a local console and API.");
    const response = await fetch(url, {
      method: "POST", redirect: "error", signal, body,
      headers: { "Content-Type": body instanceof Blob ? "image/jpeg" : "application/json",
        "X-Admin-Token": this.token, "X-Role": this.role },
    });
    if (!response.ok) {
      const error = await response.json().catch(() => null);
      throw new Error(typeof error?.detail === "string" ? error.detail : "Demo unavailable. Check the API and operator role.");
    }
    return response.json();
  }
  queue() { return this.get<Hazard[]>("/api/v1/dashboard/verification-queue").then((items) => items.map((item) => hazardSchema.parse(item))); }
  tasks() { return this.get<Task[]>("/api/v1/dashboard/tasks"); }
  audit() { return this.get<Audit[]>("/api/v1/dashboard/audit"); }
  speedAnalytics() { return this.get<SpeedAnalytics>("/api/v1/dashboard/speed-analytics"); }
  async verify(hazardId: string, reason: string) { const response = await fetch(`${this.baseUrl}/api/v1/hazards/${hazardId}/verify`, { method: "POST", headers: { "Content-Type": "application/json", "X-Admin-Token": this.token, "X-Role": this.role }, body: JSON.stringify({ reason }) }); if (!response.ok) throw new Error(`Verification failed: ${response.status}`); return response.json(); }
  async createTask(hazardId: string, segmentId: string) { const response = await fetch(`${this.baseUrl}/api/v1/dashboard/tasks`, { method: "POST", headers: { "Content-Type": "application/json", "X-Admin-Token": this.token, "X-Role": this.role }, body: JSON.stringify({ hazard_id: hazardId, road_segment_id: segmentId, category: "field_inspection", priority: "medium" }) }); if (!response.ok) throw new Error(`Task creation failed: ${response.status}`); return response.json(); }
}
