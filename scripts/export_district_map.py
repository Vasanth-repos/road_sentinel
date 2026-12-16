import json, sqlite3, math
import re
from pathlib import Path
from collections import defaultdict, Counter
import shapely as s
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import polygonize

root = Path(__file__).resolve().parents[1]
data = root / 'data/chennai'
out = root / 'dashboard/public/districts'
out.mkdir(exist_ok=True)
db = sqlite3.connect((data/'chennai_region_2026.gpkg').as_uri()+'?immutable=1', uri=True)

def read(blob):
    return s.from_wkb(blob[8 + (0,32,48,48,64)[(blob[3] >> 1) & 7]:])

def elements(name):
    source = json.loads((data/f'chengalpattu-{name}.json').read_text(encoding='utf8'))
    assert not source.get('remark')
    return source['elements']

boundary = elements('boundary')
nodes = {e['id']:(e['lon'], e['lat']) for e in boundary if e['type']=='node'}
ways = {e['id']:e['nodes'] for e in boundary if e['type']=='way'}
relation = next(e for e in boundary if e['type']=='relation' and e['id']==10329991)
outer = [LineString([nodes[i] for i in ways[m['ref']]]) for m in relation['members'] if m['role']=='outer']
districts = {'Chengalpattu':s.union_all(list(polygonize(outer)))}
for name,b in db.execute("select name,geom from multipolygons where admin_level='5' and name in ('Chennai District','Thiruvallur','Kanchipuram')"):
    districts[name.split()[0]] = read(b)
assert len(districts)==4 and all(g.is_valid and g.area>0.01 for g in districts.values())
mask = s.union_all(list(districts.values()))
s.prepare(mask)
overview = []
cells = defaultdict(list)
counts = Counter()

def add(g,kind,name='',detail=False):
    if g.is_empty or not mask.intersects(g):
        return
    if not mask.covers(g):
        g = mask.intersection(g)
    if g.is_empty:
        return
    if g.geom_type.startswith('Multi') or g.geom_type=='GeometryCollection':
        for part in g.geoms:
            add(part,kind,name,detail)
        return
    if g.geom_type=='Point' and kind not in ('city','town','village','suburb','neighbourhood','lake','shield','station','park','landmark'):
        return
    if kind in ('water','green','land') and g.geom_type!='Polygon':
        return
    if g.geom_type!='Point':
        g = g.simplify(0.00001 if detail else 0.00006)
    geometry = json.loads(s.to_geojson(s.set_precision(g,0.000001)))
    if not geometry['coordinates']:
        return
    feature = [kind,name or '',geometry]
    counts[kind]+=1
    if not detail:
        overview.append(feature)
        return
    a,b,c,d = [math.floor(v*20) for v in g.bounds]
    for x in range(a,c+1):
        for y in range(b,d+1):
            cells[f'{x}-{y}'].append(feature)

coast = s.line_merge(s.union_all([read(b) for b, in db.execute(
    """select geom from lines where other_tags like '%"natural"=>"coastline"%'"""
)]))
shore = max(s.get_parts(coast), key=lambda line: line.length)
edge = list(shore.simplify(0.00004).coords)
east = mask.bounds[2] + 3
sea = Polygon(edge + [(east,edge[-1][1]),(east,edge[0][1])])
if sea.is_valid and sea.contains(Point(80.45,13.08)):
    overview.append(['sea','',json.loads(s.to_geojson(s.set_precision(sea,0.000001)))])
for name,g in districts.items():
    add(g,'land',name)
for b,name,kind in db.execute("""
    select geom, name, case
        when "natural" in ('water','wetland') or landuse in ('reservoir','basin','salt_pond') then 'water'
        when "natural" in ('wood','grassland','scrub') or leisure in ('park','garden','golf_course')
            or landuse in ('forest','grass','recreation_ground','orchard') then 'green'
        when "natural"='beach' then 'beach'
        when landuse in ('residential','commercial','industrial','retail','farmland') then landuse
        when aeroway='aerodrome' or amenity in ('college','university','hospital','bus_station') then 'campus'
    end as category from multipolygons where category is not null and building is null
    order by category in ('water','green','beach')
"""):
    g=read(b)
    if g.area>0.000001 and mask.intersects(g):
        if not g.is_valid:
            g=s.make_valid(g)
        detail=g.area<0.000015
        add(g,kind,name,detail)
        if name and kind in ('water','green','campus'):
            label={'water':'lake','green':'park','campus':'landmark'}[kind]
            add(g.representative_point(),label,name,detail)

for b,n,rail in db.execute("""select geom,name,railway='rail' from lines
        where railway='rail' or waterway in ('river','canal')"""):
    add(read(b),'rail' if rail else 'river',n)
for b,n in db.execute("""select geom,name from points where name is not null
        and other_tags like '%"railway"=>"station"%'"""):
    add(read(b),'station',n)

def road(g,h,name):
    h=h.removesuffix('_link')
    if h in ('motorway','trunk','primary','secondary','tertiary'):
        add(g,'express' if h in ('motorway','trunk') else h,name)
    elif h in ('unclassified','residential','living_street','service','road','pedestrian'):
        add(g,'street',name,True)

def place(g,p,name):
    if name and p in ('city','town','village','suburb','neighbourhood'):
        add(g,p,name,p not in ('city','town','suburb'))

for b,h,n,tags in db.execute("select geom,highway,name,other_tags from lines where highway is not null"):
    line=read(b)
    road(line,h,n)
    if h in ('motorway','trunk','primary','secondary') and line.length>0.002:
        ref=re.search(r'"ref"=>"((?:NH|SH|AH)\s*[A-Z]*\d+[A-Z]*)[;"]',tags or '')
        if ref:
            add(line.interpolate(0.5,normalized=True),'shield',ref[1])
for b,p,n in db.execute("select geom,place,name from points where place is not null"):
    place(read(b),p,n)
for e in elements('south'):
    t=e.get('tags',{})
    if e['type']=='node':
        place(Point(e['lon'],e['lat']),t.get('place'),t.get('name'))
    elif e.get('geometry'):
        pts=[(v['lon'],v['lat']) for v in e['geometry']]
        if 'highway' in t:
            road(LineString(pts),t['highway'],t.get('name'))
        elif t.get('natural')=='water' and pts[0]==pts[-1]:
            add(s.make_valid(Polygon(pts)),'water')
def save(key,values):
    path=out/f'{key}.json'
    encoded=json.dumps(values,separators=(',',':'),ensure_ascii=False).encode()
    if not path.exists() or path.read_bytes()!=encoded:
        path.write_bytes(encoded)
for key,values in cells.items():
    save(key,values)
save('overview',{'features':overview,'cells':sorted(cells),'bounds':mask.bounds,'source':'© OpenStreetMap contributors, ODbL 1.0 https://www.openstreetmap.org/copyright'})
print(counts,len(cells),mask.bounds)
