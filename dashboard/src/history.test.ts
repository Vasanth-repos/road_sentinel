import { expect, it } from "vitest";
import history from "./history/accident-history.json";

it("keeps the two historical NH 45 areas separate from district summaries", () => {
  expect(history.sites.map(s => [s.code, s.deaths])).toEqual([["TN-101",10],["TN-102",11]]);
  expect(history.sitePeriod).toContain("2014");
  expect(history.siteSource).toContain("#page=14");
  for (const site of history.sites) {
    expect(site.area).toBeTruthy();
    expect(site.point[0]).toBeGreaterThan(12);
    expect(site.point[0]).toBeLessThan(13);
    expect(site.point[1]).toBeGreaterThan(79);
    expect(site.point[1]).toBeLessThan(81);
  }
});

it("preserves provisional first-half 2025 district counts", () => {
  expect(history.districtPeriod).toContain("2025 · Provisional");
  expect(history.districts.map(d => [d.crashes,d.deaths])).toEqual([
    [2016,231],[1856,397],[1298,297],[643,158]
  ]);
});
