"""Compact source records for a 10 km square in UTM zone 48N."""
import json,math,collections,re
from pathlib import Path
import numpy as np, rasterio
from rasterio.windows import from_bounds
from scipy.ndimage import gaussian_filter,percentile_filter
from pyproj import Transformer
from shapely.geometry import Polygon,LineString,box
import mapbox_earcut as ear
out=Path('metro/data');out.mkdir(exist_ok=True,parents=True)
db=json.load(open('Central.json',encoding='utf8'))
E,N=db['origin']
proj=Transformer.from_crs(4326,32648,always_xy=True)
xs,ys=np.meshgrid(np.arange(-5000,5001,50),np.arange(-5000,5001,50))
lon,lat=proj.transform(xs+E,ys+N,direction='INVERSE')
with rasterio.open('.cache/ub.tif') as src:
    win=from_bounds(106.83,47.85,107.,47.99,src.transform).round_offsets().round_lengths()
    arr=gaussian_filter(percentile_filter(src.read(1,window=win),20,size=7),3)
    a,b=rasterio.transform.rowcol(src.window_transform(win),lon,lat)
    grid=arr[a,b].reshape(xs.shape).astype(float)-db['grid'][10][10]
assert np.isfinite(grid).all() and abs(grid).max()<800
for j in range(80,121):
    for i in range(80,121):
        y,x=(j-80)/2,(i-80)/2
        g=db['grid'];u,v=int(x),int(y)
        grid[j,i]=.5*(g[v][u]+g[math.ceil(y)][math.ceil(x)])-g[10][10]
json.dump(dict(origin=db['origin'],epsg=32648,spacing=50,z0=db['grid'][10][10],grid=grid.round(3).tolist()),open(out/'terrain.json','w'))
names=[str(x)+str(y) for x in range(5) for y in range(5)]
streams={k:open(out/(k+'.jsonl'),'w') for k in names if k!='22'}
widths=dict(primary=10,trunk=11,motorway=12,secondary=8,tertiary=7,residential=5,unclassified=5,service=3.5,living_street=4,track=3,footway=1.4,pedestrian=3,cycleway=2,path=1.2)
area=box(-5000,-5000,5000,5000)
core=box(-1000,-1000,1000,1000)
def number(s):
    m=re.fullmatch(r'(\d+(?:\.\d+)?)\s*m?',s or '')
    return float(m[1]) if m else 0
counts=collections.Counter();hot=collections.Counter()
def record(k,id,pts,extra):
    x,y=map(lambda q:sum(q)/len(q),zip(*pts))
    tile=''.join(str(min(4,max(0,int((a+5000)//2000)))) for a in (x,y))
    if tile=='22':
        x,y=pts[0];tile=''.join(str(min(4,max(0,int((a+5000)//2000)))) for a in (x,y))
        if tile=='22':
            tile='32' if x>=999 else '12' if x<=-999 else '23' if y>=999 else '21'
    if k=='ger':hot[round(x/120)*120,round(y/120)*120]+=1
    counts[k]+=1
    streams[tile].write(json.dumps([k,id,pts,extra],separators=(',',':'))+'\n')
def parts(g):
    if g.is_empty:return
    if g.geom_type in ['Polygon','LineString']:yield g
    elif hasattr(g,'geoms'):
        for z in g.geoms:yield from parts(z)
for line in open('.cache/ways',encoding='utf8'):
    id,t,coords=json.loads(line)
    if len(coords)<2:continue
    b=t.get('building')
    road=t.get('highway','').replace('_link','')
    if b and b not in ('no','roof','ruins','construction'):k='building'
    elif t.get('barrier') in ('wall','fence','retaining_wall'):k='fence'
    elif road in widths and t.get('tunnel')!='yes':k='road'
    elif t.get('railway')=='rail':k='rail'
    elif t.get('waterway') in ('river','canal','stream'):k='river'
    elif t.get('natural')=='water':k='lake'
    elif t.get('leisure') in ('park','garden','pitch') or t.get('landuse') in ('forest','grass','recreation_ground') or t.get('natural') in ('wood','grassland'):k='green'
    else:continue
    xx,yy=proj.transform(*zip(*coords))
    if max(xx)<E-5000 or min(xx)>E+5000 or max(yy)<N-5000 or min(yy)>N+5000:continue
    pts=[(round(x-E,2),round(y-N,2)) for x,y in zip(xx,yy)]
    if all(max(abs(x),abs(y))<=1000 for x,y in pts):continue
    if k in ('building','lake','green'):
        if len(pts)<4 or pts[0]!=pts[-1]:continue
        g=Polygon(pts)
        if not g.is_valid:g=g.buffer(0)
    else:g=LineString(pts)
    if not area.covers(g):g=g.intersection(area)
    if core.intersects(g):g=g.difference(core)
    for p in parts(g):
        if p.geom_type=='Polygon':
            if p.area<2:continue
            if k=='building' and b in ('ger','yurt') and 9<p.area<85 and 4*math.pi*p.area/p.length**2>.69:
                record('ger',id,[(round(p.centroid.x,2),round(p.centroid.y,2))],round(math.sqrt(p.area/math.pi),2));continue
            xy=list(p.exterior.coords)[:-1]
            if not p.exterior.is_ccw:xy.reverse()
            if k=='building':
                h=number(t.get('height'));n=number(t.get('building:levels'))
                src='osm' if h else 'levels' if n else 'estimate'
                h=h or n*3.25 or (3.5 if p.area<130 else 16 if p.area>700 else 7)
                extra=[min(210,max(2.2,h)),src,b]
            else:extra=[]
            idx=ear.triangulate_float64(np.array(xy),np.array([len(xy)],dtype='uint32')).tolist()
            if idx:record(k,id,xy,[idx,*extra])
        elif k in ('fence','road','rail','river') and p.length>.25:
            width={'rail':2.6,'fence':1.85,'river':35 if t.get('waterway')=='river' else 4,'road':widths.get(road,4)}[k]
            if k=='road':width=min(28,number(t.get('width')) or number(t.get('lanes'))*3.2 or width)
            record(k,id,list(p.coords),width)
for f in streams.values():f.close()
print(counts,hot.most_common(6),grid.min(),grid.max())
json.dump(dict(counts=counts,hot=hot.most_common(6)),open(out/'counts.json','w'))
