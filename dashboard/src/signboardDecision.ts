export type SignboardDecision = { mode: string; display: string; reason: string };

export function decideSignboard(input: { speed: number; limit: number; uncertainty: number; targets: number; calibration: string; sensor: string; network: string; age: number }): SignboardDecision {
  if (input.sensor !== "healthy" || input.calibration !== "valid" || input.age > 10) return { mode: "blank", display: "", reason: "Measurement unavailable or stale" };
  if (input.network === "offline") return { mode: "static fallback", display: `SPEED LIMIT ${input.limit}`, reason: "Backend unavailable; verified local configuration only" };
  if (input.targets !== 1) return { mode: "generic reminder", display: `SPEED LIMIT ${input.limit}`, reason: "Target attribution uncertain" };
  if (input.speed + input.uncertainty <= input.limit) return { mode: "individual feedback", display: `${Math.round(input.speed)}  |  LIMIT ${input.limit}`, reason: "Measurement interval within verified limit" };
  if (input.speed - input.uncertainty > input.limit) return { mode: "warning", display: "SLOW DOWN", reason: "Measurement interval above verified limit" };
  return { mode: "blank", display: "", reason: "Measurement overlaps threshold; no overspeed claim" };
}
