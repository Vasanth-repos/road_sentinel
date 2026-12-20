const fs = require("node:fs");
const dir = "../dashboard/public/districts/";
const order = "land residential industrial commercial campus green beach water river rail street tertiary secondary primary express city town suburb neighbourhood".split(" ");
const groups = order.map(() => []);
const read = name => JSON.parse(fs.readFileSync(dir + name + ".json", "utf8"));

function collect(features) {
  for (const [kind, name, geometry] of features) {
    const index = order.indexOf(kind);
    if (index < 0) continue;
    const {coordinates, type} = geometry;
    const rings = type === "Point" ? [[coordinates]] : type === "Polygon" ? coordinates : [coordinates];
    if (!rings[0].some(([x,y]) => x >= 79.99 && x <= 80.39 && y >= 12.79 && y <= 13.32)) continue;
    if (index < 8 && type !== "Polygon") continue;
    groups[index].push([name, rings]);
  }
}
collect(read("overview").features);
for (const file of fs.readdirSync(dir)) {
  const [x,y] = file.split("-").map(v => parseInt(v,10));
  if (x >= 1599 && x <= 1607 && y >= 255 && y <= 266) collect(read(file.slice(0,-5)));
}
const output = Buffer.alloc(32000000);
let pos = 0;
function int(v) { pos = output.writeInt32BE(v,pos); }
for (const group of groups) {
  int(group.length);
  for (const [name, rings] of group) {
    const label = Buffer.from(name || "");
    pos = output.writeUInt16BE(label.length,pos);
    pos += label.copy(output,pos);
    int(rings.length);
    for (const ring of rings) {
      int(ring.length);
      for (const [lon,lat] of ring) {
        int(Math.round((lon-80.24)*97400));
        int(Math.round((13.06-lat)*100000));
      }
    }
  }
}
console.log(pos, groups.map((g,i)=>[order[i],g.length]));
fs.writeFileSync("app/src/main/assets/chennai_map.bin", output.subarray(0,pos));

const graph = new Map();
function vertex([lon, lat]) {
  const x = Math.round((lon-80.24)*97400), y = Math.round((13.06-lat)*100000);
  const key = x + "," + y;
  if (!graph.has(key)) graph.set(key, { x, y, links: [], distance: Infinity });
  return graph.get(key);
}
const meters = (a,b) => Math.hypot(a.x-b.x,a.y-b.y)*1.112;
for (const [, [line]] of groups.slice(11,15).flat()) {
  let previous;
  for (const point of line) {
    const node = vertex(point);
    if (previous && node !== previous) {
      previous.links.push(node);
      node.links.push(previous);
    }
    previous = node;
  }
}
const start = vertex([80.245991,13.035596]);
start.distance = 0;
const pending = new Set([start]);
while (pending.size) {
  let current;
  for (const node of pending) if (!current || node.distance < current.distance) current = node;
  pending.delete(current);
  for (const next of current.links) {
    const d = current.distance + meters(current, next);
    if (d < next.distance) {
      next.distance = d;
      next.parent = current;
      pending.add(next);
    }
  }
}
const routes = [];
const connected = [...graph.values()].filter(v => Number.isFinite(v.distance));
for (const [name, [[location]]] of groups.slice(15,18).flat()) {
  if (!name || routes.some(r => r.name === name)) continue;
  const place = vertex(location);
  let closest = 650, end;
  for (const v of connected) {
    const d = meters(place,v);
    if (d < closest) { closest = d; end = v; }
  }
  if (!end || end.distance < 600 || end.distance > 18000) continue;
  const points = [];
  for (let v = end; v; v = v.parent) points.push([v.x,v.y,Math.round(v.distance)]);
  routes.push({ name, points: points.reverse() });
}
if (!routes.length) throw Error("No connected demo routes");
console.log(routes.length, routes.slice(0,15).map(r=>r.name));
fs.writeFileSync("app/src/main/assets/chennai_routes.json", JSON.stringify(routes));
