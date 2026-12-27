"""Convert projected OSM layers to a portable, attributed scene database."""
import json, re, math, collections
from shapely.geometry import shape, box
from shapely.affinity import translate
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
import numpy as np
import mapbox_earcut as ear

E,N = 643258.227,5309065.864
bounds = box(-1000,-1000,1000,1000)
records=[]
def read(layer):
    for f in json.load(open(layer+'.json',encoding='utf8'))['features']:
        p=f['properties']
        p.update(re.findall(r'"([^"]+)"=>"([^"]*)"',p.get('other_tags') or ''))
        try: g=translate(shape(f['geometry']),-E,-N)
        except ValueError:
            print('Invalid geometry skipped',p.get('osm_id')); continue
        if not g.is_valid: g=g.buffer(0)
        if not bounds.intersects(g): continue
        yield p,g

def parts(g):
    if g.is_empty: return
    if g.geom_type=='Polygon':
        if g.area>0.1: yield orient(g)
    elif hasattr(g,'geoms'):
        for part in g.geoms: yield from parts(part)

def add(kind,g,**props):
    for poly in parts(g.intersection(bounds).simplify(.07)):
        points=[]; ends=[]
        for ring in [poly.exterior,*poly.interiors]:
            points.extend([[round(x,4),round(y,4)] for x,y in list(ring.coords)[:-1]])
            ends.append(len(points))
        idx=ear.triangulate_float64(np.array(points),np.array(ends,dtype=np.uint32)).tolist()
        if idx: records.append(dict(kind=kind,xy=points,ends=ends,tri=idx,**props))

def number(s):
    m=re.fullmatch(r'\s*(\d+(?:\.\d+)?)\s*m?\s*',s or '')
    return float(m[1]) if m else 0

zones=collections.defaultdict(list)
for p,g in read('multipolygons'):
    b=p['building']
    if b and b not in ['no','construction','roof','ruins']:
        h=number(p.get('height')); n=number(p.get('building:levels'))
        source='height' if h else 'levels' if n else 'estimate'
        h=h or n*3.25 or (3.6 if g.area<130 or b in ['garage','garages','kiosk'] else 16 if g.area>700 else 9.6)
        if not 1<h<300: h=9.6; source='estimate'
        key='w'+p['osm_way_id'] if p['osm_way_id'] else 'r'+p['osm_id']
        if key=='r4432623': h=19.5; source='artistic'  # stylized palace massing
        add('Building',g,id=key,name=p['name'] or '',height=round(h,2),source=source)
    elif p['natural']=='water' or p.get('water'): zones['Water'].append(g)
    elif p['leisure'] in ['garden','park','pitch'] or p['landuse'] in ['grass','forest','recreation_ground'] or p['natural'] in ['wood','grassland']: zones['Garden'].append(g)
    elif p['amenity']=='parking' or p['place']=='square' or p.get('highway')=='pedestrian' or p['name']=='Сүхбаатарын талбай': zones['Plaza'].append(g)
widths=dict(primary=10,secondary=8,tertiary=7,trunk=11,residential=5,unclassified=5,service=3.6,living_street=4,footway=1.5,steps=1.8,path=1.2,cycleway=2,pedestrian=4)
for p,g in read('lines'):
    k=(p['highway'] or '').replace('_link','')
    if k not in widths or p.get('tunnel')=='yes': continue
    w=number(p.get('width')) or number(p.get('lanes'))*3.2 or widths[k]
    w=min(26,max(1,w))
    path=k in ['footway','steps','path','cycleway','pedestrian']
    zones['Walk' if path else 'Road'].append(g.buffer(w/2,quad_segs=3))
    if not path and w>=6: zones['Stripe'].append(g.buffer(.085,quad_segs=1))
for k,gs in zones.items():
    merged=unary_union(gs)
    for x in range(-1000,1000,500):
        for y in range(-1000,1000,500):
            add(k,merged.intersection(box(x,y,x+500,y+500)))
for p,g in read('points'):
    if p.get('natural')=='tree':
        records.append(dict(kind='Tree',xy=[[round(g.x,2),round(g.y,2)]]))
json.dump(dict(origin=[E,N],epsg=32648,credit='© OpenStreetMap contributors • https://www.openstreetmap.org/copyright • ODbL 1.0',objects=records),open('Central.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
print(collections.Counter(r['kind'] for r in records),collections.Counter(r.get('source') for r in records))
