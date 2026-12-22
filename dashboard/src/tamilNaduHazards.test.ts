import { describe, expect, it } from "vitest";
import { TAMIL_NADU_HAZARDS } from "./tamilNaduHazards";

describe("Tamil Nadu simulated hazards", () => {
  it("covers distinct locations and varied hazard categories across Tamil Nadu", () => {
    expect(TAMIL_NADU_HAZARDS.length).toBeGreaterThanOrEqual(10);
    expect(new Set(TAMIL_NADU_HAZARDS.map(h => h.code)).size).toBe(TAMIL_NADU_HAZARDS.length);
    expect(new Set(TAMIL_NADU_HAZARDS.map(h => h.category)).size).toBeGreaterThanOrEqual(5);
    for (const h of TAMIL_NADU_HAZARDS) {
      expect(h.point[0]).toBeGreaterThan(8);
      expect(h.point[0]).toBeLessThan(14);
      expect(h.point[1]).toBeGreaterThan(76);
      expect(h.point[1]).toBeLessThan(81);
    }
  });
});
