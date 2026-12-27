"""Build an attributed surface, mapped crossing tangents and optional height audit."""
from pathlib import Path
import json,math
from shapely import STRtree
from shapely.geometry import Polygon
import rasterio
from dem_stitcher.stitcher import merge_and_transform_dem_tiles
from rasterio.transform import rowcol
from pyproj import Transformer
import numpy as np
from scipy.ndimage import gaussian_filter, percentile_filter
from prepare import records, read, widths, E, N, add
with rasterio.open('.cache/ub.tif') as ds:
    dem,p=merge_and_transform_dem_tiles([ds],[106.895,47.9,106.94,47.938],'glo_30',False)
dem=dem.squeeze()
assert np.isfinite(dem).all()
dem=gaussian_filter(percentile_filter(dem,20,size=7),3)
to_geo=Transformer.from_crs(32648,4326,always_xy=True)
def sample(x,y):
    row,col=rowcol(p['transform'],*to_geo.transform(E+x,N+y))
    return round(float(dem[row,col]),3)
grid=[[sample(x,y) for x in range(-1000,1001,100)] for y in range(-1000,1001,100)]
print('DEM',np.min(grid),np.max(grid))
# Split flat areas at the same triangle edges used by the terrain mesh.
cells=[]
for a in range(-1000,1000,100):
    for c in range(-1000,1000,100):
        for point in [(a+100,c),(a,c+100)]:
            cells.append(Polygon([(a,c),point,(a+100,c+100)]))
tree=STRtree(cells)
old=records.copy()
records.clear()
for r in old:
    if r['kind'] in ('Building','Tree'):
        records.append(r)
        continue
    rings=[]; start=0
    for end in r['ends']:
        rings.append(r['xy'][start:end]);start=end
    geom=Polygon(rings[0],rings[1:]).buffer(0)
    for j in sorted(tree.query(geom)):
        add(r['kind'],geom.intersection(cells[j]))
roads=[]; sizes=[]
for attrs,g in read('lines'):
    k=(attrs.get('highway') or '').replace('_link','')
    if k not in widths or widths[k]<3.5 or k=='pedestrian' or attrs.get('tunnel')=='yes':continue
    from prepare import number
    roads.append(g);sizes.append(min(26,number(attrs.get('width')) or number(attrs.get('lanes'))*3.2 or widths[k]))
index=STRtree(roads)
crossings=[]; lamps=[]
for attrs,g in read('points'):
    if attrs.get('highway')=='street_lamp': lamps.append([g.x,g.y])
    if attrs.get('highway')!='crossing' or attrs.get('crossing') in ('no','unmarked'):continue
    i=index.nearest(g); line=roads[i]
    if line.distance(g)>2: continue
    s=line.project(g); u=line.interpolate(max(s-1,0));v=line.interpolate(s+1)
    crossings.append([g.x,g.y,v.x-u.x,v.y-u.y,sizes[i]])
print('Crossings',len(crossings),'Lamps',len(lamps))
db=json.load(open('Central.json',encoding='utf8'))
db.update(objects=records,grid=grid,crossings=crossings,lamps=lamps,dem='Modified Copernicus DEM GLO-30, orthometric m, filtered, 100 m spacing')
json.dump(db,open('Central.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
