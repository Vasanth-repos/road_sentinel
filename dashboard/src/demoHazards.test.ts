import { describe, expect, it } from "vitest";
import { districts, interval, scenario, sites, stages } from "./demoHazards";

const at = (time: string) => Date.parse(`2026-12-16T${time}:00+05:30`) / interval;

describe("offline demo hazards", () => {
  it("keeps 12 distinct locations in each district", () => {
    expect(new Set(sites.map(site => site.point.join(","))).size).toBe(48);
    for (const district of districts) {
      expect(sites.filter(site => site.district === district)).toHaveLength(12);
    }
  });

  it("rotates one incident per district each tick, without treating age as resolution", () => {
    for (let tick = at("07:59"); tick < at("08:12"); tick++) {
      for (const district of districts) {
        const local = sites.filter(site => site.district === district);
        const reports = local.map(site => scenario(site, tick));
        expect(reports.filter(report => report.age === 0)).toHaveLength(1);
        for (const stage of stages) expect(reports.filter(report => report.stage === stage)).toHaveLength(4);
        expect(local.filter(site => scenario(site, tick - 1).issue !== scenario(site, tick).issue)).toHaveLength(1);
      }
    }
  });

  it("uses Indian local time at creation and keeps the same issue through a stage change", () => {
    const issues = (time: string) => sites.map(site => scenario(site, at(time)).issue);
    expect(issues("08:30")).toContain("Traffic queue");
    expect(issues("13:00")).toContain("Surface damage");
    expect(issues("21:00")).toContain("Poor visibility");
    expect(issues("00:00")).toContain("Poor visibility");
    const site = sites[0];
    const start = at("08:00");
    expect(scenario(site, start + 4)).toMatchObject({
      issue: scenario(site, start).issue, time: "08:00:00", stage: "Under review",
    });
  });
});
