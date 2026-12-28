from pathlib import Path
import json,math,collections,shapely as sh
from shapely.geometry import shape,box,Polygon,LineString
from pyproj import Transformer
import numpy as np,mapbox_earcut as ear
from concurrent.futures import ProcessPoolExecutor
root=Path('capital/data')
bounds=json.load(open(root/'boundaries.json'))
db=json.load(open('metro/data/terrain.json')); E,N=db['origin']
tr=Transformer.from_crs(4326,32648,always_xy=True)
core=box(-5000,-5000,5000,5000)
areas=[shape(bounds[str(14669140+i)]['geometry']).difference(core) for i in range(9)]
for g in areas:sh.prepare(g)
tree=sh.STRtree(areas)
def pieces(g):
    if g.is_empty:return
    if g.geom_type in ('Polygon','LineString'):yield g
    elif hasattr(g,'geoms'):
        for p in g.geoms:yield from pieces(p)
def num(s):
    try:return float(s.strip(' m'))
    except:return 0
widths=dict(primary=10,secondary=8,tertiary=7,trunk=11,motorway=12,residential=5,service=3.5,unclassified=5,track=3,living_street=4,pedestrian=3)
def run(file):
    handles=[open('.cache/'+file.name+str(i),'w') for i in range(9)]
    for line in open(file):
        id,t,coords=json.loads(line)
        if len(coords)<2:continue
        b=t.get('building');r=t.get('highway','').replace('_link','')
        if b and b not in ['no','roof','ruins','construction']:k='building'
        elif t.get('barrier') in ['fence','wall','retaining_wall']:k='fence'
        elif r in widths and t.get('tunnel')!='yes':k='road'
        elif t.get('railway')=='rail':k='rail'
        elif t.get('waterway') in ('river','stream','canal'):k='river'
        else:continue
        xx,yy=tr.transform(*zip(*coords))
        pts=[(round(x-E,2),round(y-N,2)) for x,y in zip(xx,yy)]
        if k=='building':
            if len(pts)<4 or pts[0]!=pts[-1]:continue
            g=Polygon(pts)
            if not g.is_valid:g=g.buffer(0)
        else:g=LineString(pts)
        for i in tree.query(g):
            area=areas[i]
            for p in pieces(g if area.covers(g) else g.intersection(area)):
                kind=k
                if k=='building':
                    if p.geom_type!='Polygon' or p.area<2:continue
                    if b in ('ger','yurt') and 9<p.area<85 and 4*math.pi*p.area/p.length**2>.69:
                        kind='ger';xy=[tuple(round(x,2) for x in p.centroid.coords[0])];extra=round(math.sqrt(p.area/math.pi),2)
                    else:
                        xy=list(p.exterior.coords)[:-1]
                        if not p.exterior.is_ccw:xy.reverse()
                        idx=ear.triangulate_float64(np.array(xy),np.array([len(xy)],dtype='uint32')).tolist()
                        if not idx:continue
                        h=num(t.get('height'));n=num(t.get('building:levels'))
                        extra=[idx,min(200,max(2.2,h or n*3.25 or (3.5 if p.area<130 else 14 if p.area>700 else 7))),'osm' if h else 'levels' if n else 'estimate',b]
                else:
                    if p.geom_type!='LineString' or p.length<.25:continue
                    xy=list(p.coords)
                    extra={'road':widths.get(r,4),'rail':2.6,'fence':1.8,'river':28 if t.get('waterway')=='river' else 4}[k]
                handles[i].write(json.dumps([kind,id,xy,extra],separators=(',',':'))+'\n')
    for h in handles:h.close()
    return file.name
if __name__=='__main__':
    import subprocess,shutil
    from tempfile import TemporaryDirectory
    temp=TemporaryDirectory(dir=".cache")
    subprocess.run(['split','-l','30000','.cache/outer.jsonl',str(Path(temp.name)/"shard-")],check=True)
    files=sorted(Path(temp.name).glob("shard-??"))
    with ProcessPoolExecutor(6) as pool:
        for k in pool.map(run,files):print(k,flush=True)
    for i in range(9):
        with open(root/f'D{i}.jsonl','wb') as dest:
            for f in files:
                with open(str(f)+str(i),'rb') as src:shutil.copyfileobj(src,dest)
