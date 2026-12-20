import type { LatLngTuple } from "leaflet";

export const districts = ["Chennai", "Chengalpattu", "Thiruvallur", "Kanchipuram"] as const;
export type District = typeof districts[number];
type Road = [name: string, latitude: number, longitude: number];
const roads: Record<District, Road[]> = {
  Chennai: [
    ["Nelson Manickam Road", 13.064663, 80.234775],
    ["Purasawalkam High Road", 13.085895, 80.250452],
    ["1st Avenue", 13.088293, 80.223485],
    ["Anna Salai (Mount Road)", 13.059879, 80.260419],
    ["vekatanarayana road", 13.039027, 80.234538],
    ["Jawaharlal Nehru Road (100 Feet Road)", 13.054133, 80.211442],
    ["Cathedral Garden Road", 13.052057, 80.245649],
    ["MMDA Colony Main Road", 13.071573, 80.215606],
    ["Halls Road", 13.08022, 80.236258],
    ["Mayor Ramanathan Road (Spur Tank Road)", 13.071279, 80.24814],
    ["Nagerkoyil Sudalaimuthu Krishnan Salai", 13.053886, 80.226488],
    ["EVR Periyar Salai", 13.073812, 80.22634],
  ],
  Chengalpattu: [
    ["Chennai - Trichy - Dindugal Road (Old NH45)", 12.684469, 79.983434],
    ["Chengalapattu - P.V. Kalathur - Thirukalukundram Road", 12.659733, 79.974574],
    ["Anjur - Pattravakkam - Thenur Road", 12.696688, 80.006312],
    ["Grand Southern Trunk Road", 12.679283, 79.958542],
    ["Chengalpattu - Sogandi - Veerakuppam Road", 12.673517, 80.005625],
    ["Chengalpattu - Kancheepuram Highway", 12.700256, 79.966984],
    ["Alan Salai", 12.665351, 79.99041],
    ["Anna Salai High Road", 12.673888, 79.976655],
    ["Sadras - Chengalpattu - Kancheepuram - Arakkonam - Tiruthani Road", 12.678854, 79.994952],
    ["Gandhi Salai Road", 12.691598, 79.975061],
    ["Ammanambakkam - Kollamedu Road", 12.690736, 79.995493],
    ["Gundur Salai", 12.682519, 79.97503],
  ],
  Thiruvallur: [
    ["J.N. Road", 13.140217, 79.907939],
    ["Chennai - Tirupati Highway", 13.134869, 79.935296],
    ["Singaperumalkoil - Sriperumbudur - Thiruvallur - Red Hills Road", 13.160583, 79.923998],
    ["Railway Station Road", 13.114411, 79.911739],
    ["NH 716 Service Road", 13.145195, 79.88782],
    ["Tiruvallur - Selai -Egattur Road", 13.125493, 79.899294],
    ["Chennai - Tiruthani - Renigunta Road", 13.140597, 79.921057],
    ["Thirumazhisai - Thiruvallur - Uthukottai Road", 13.127535, 79.910454],
    ["Chennai Tirupati Highway", 13.144437, 79.898423],
    ["Singaperumalkoil - Sriperumbudur - Thiruvallur - Red Hills Road", 13.150446, 79.91544],
    ["Thanthai Periyar Salai", 13.121967, 79.917462],
    ["Chennai - Tirupati Highway", 13.151745, 79.905611],
  ],
  Kanchipuram: [
    ["Nellukara Street", 12.836548, 79.706028],
    ["Thiruparuthikundram Road", 12.832926, 79.679857],
    ["Ammankulam Road", 12.857929, 79.691104],
    ["Kanchipuram  - Enathur Road", 12.853825, 79.724419],
    ["Uthiramerur - Kancheepuram Road", 12.81369, 79.705717],
    ["Chennai - Ponnerikarai - Kanchipuram Road", 12.852286, 79.706229],
    ["s v n Pillai street", 12.841292, 79.692929],
    ["Kancheepuram - Rajakulam Road", 12.838741, 79.720584],
    ["Chengalpattu - Kancheepuram Highway", 12.820485, 79.721423],
    ["Kancheepuram - Vandavasi Road", 12.825951, 79.701852],
    ["Raja Street", 12.843515, 79.701214],
    ["Pallavar Medu", 12.83304, 79.698304],
  ],
};

export const sites = districts.flatMap((district, region) =>
  roads[district].map(([road, lat, lng], index) => ({
    district, region, index, road, point: [lat, lng] as LatLngTuple,
  }))
);
export type Site = typeof sites[number];

const scenarios = [
  ["Stopped truck", "A stationary truck occupies the left lane. Traffic is queuing behind it."],
  ["Pothole", "A section of pavement has broken away near the lane edge."],
  ["Waterlogging", "Standing water obscures the lane markings."],
  ["Roadworks", "Barricades narrow the road during resurfacing."],
  ["Fallen branch", "A branch extends from the shoulder into the travel lane."],
  ["Scattered gravel", "Loose gravel covers part of the carriageway."],
  ["Disabled bus", "A bus has stopped across part of the travel lane."],
  ["Damaged shoulder", "The shoulder has eroded beside the paved edge."],
  ["Debris on road", "A fallen load partially obstructs the carriageway."],
  ["Broken drain cover", "A displaced cover leaves a gap near the curb."],
  ["Temporary diversion", "Temporary barriers redirect traffic around utility works."],
  ["Surface damage", "A raised section of pavement affects the left lane."],
] as const;
const rushHour = ["Traffic queue", "Slow traffic extends beyond the junction during the commute."];
const night = ["Poor visibility", "A section of the road has no working street lighting."];
export const interval = 30_000;
export const stages = ["Reported", "Under review", "Inspection requested"] as const;
const clock = new Intl.DateTimeFormat("en-GB", {
  timeZone: "Asia/Kolkata", hour: "2-digit", minute: "2-digit", second: "2-digit",
});

export function scenario(site: Site, tick: number) {
  const count = roads[site.district].length;
  const age = (tick - site.index + count) % count;
  const start = tick - age;
  const hour = new Date(start * interval + 330 * 60000).getUTCHours();
  const id = (site.index + site.region * 3 + Math.floor(start / count)) % scenarios.length;
  const peak = (hour >= 8 && hour < 11) || (hour >= 17 && hour < 20);
  const [issue, detail] = id === 11 && (hour < 6 || hour >= 20) ? night
    : id === 11 && peak ? rushHour : scenarios[id];
  const stage = stages[Math.floor(age / 4)];
  return { issue, detail, stage, time: clock.format(start * interval), age };
}
