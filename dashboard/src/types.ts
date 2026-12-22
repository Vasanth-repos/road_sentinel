export type Role = "system_administrator" | "traffic_authority_operator" | "maintenance_coordinator" | "safety_analyst" | "auditor" | "verifier" | "investigator";

export type Hazard = {
  hazard_id: string; event_id: string; hazard_type: string; segment_id: string; source_id: string;
  direction: string; road_zone: string; severity: string; detection_confidence: number;
  evidence_summary: string; observed_at: string; expires_at: string; source_health: string;
  coverage_status: string; verification_status: string; lifecycle_status: string;
  assurance: { eligible_for_publication: boolean; decision_status: string; reason_codes: string[]; explanation: string; evaluated_at: string };
};

export type Summary = { generated_at: string; data_freshness: string; synthetic_data: boolean; counts: Record<string, number>; coverage: Array<Record<string, unknown>>; recent_activity: Array<Record<string, unknown>> };
export type Task = { task_id: string; hazard_id: string; road_segment_id: string; category: string; assigned_team?: string; priority: string; state: string; target_response_minutes?: number; resolution_evidence_summary?: string | null; progress_notes: string[] };
export type Audit = { action_id: string; action_type: string; actor_role: string; record_id: string; occurred_at: string; reason: string; outcome: string };
export type SpeedAnalytics = { generated_at: string; total_measurements: number; within_limit: number; above_limit: number; uncertain: number; synthetic_data: boolean; data_freshness: string };
