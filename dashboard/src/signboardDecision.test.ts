import { describe, expect, it } from "vitest";
import { decideSignboard } from "./signboardDecision";

const base = { speed: 58, limit: 50, uncertainty: 2, targets: 1, calibration: "valid", sensor: "healthy", network: "online", age: 1 };

describe("signboard decision", () => {
  it("warns only when the uncertainty interval is above the limit", () => expect(decideSignboard(base).display).toBe("SLOW DOWN"));
  it("does not attribute speed with multiple targets", () => expect(decideSignboard({ ...base, targets: 2 }).mode).toBe("generic reminder"));
  it("blanks stale measurements", () => expect(decideSignboard({ ...base, age: 11 }).display).toBe(""));
  it("uses verified static fallback while offline", () => expect(decideSignboard({ ...base, network: "offline" }).display).toBe("SPEED LIMIT 50"));
});
