import json,shapely as sh
from shapely.ops import polygonize,unary_union
from shapely.geometry import LineString,mapping
from pyproj import Transformer
import numpy as np
tr=Transformer.from_crs(4326,32648,always_xy=True)
db=json.load(open('metro/data/terrain.json'))
E,N=db['origin']
rels,w=json.load(open('.cache/bounds.json'))
areas={}
for rid,(name,ids) in sorted(rels.items()):
    geom=unary_union(list(polygonize([LineString(w[str(i)]) for i in ids])))
    g=sh.transform(geom,lambda a:np.column_stack(tr.transform(a[:,0],a[:,1]))-[E,N])
    print(rid,name,geom.bounds,round(g.area/1e6,3),g.geom_type)
    areas[rid]=dict(name=name,geometry=mapping(g))
    if rid=='270090':city=g
diff=city.symmetric_difference(unary_union([sh.geometry.shape(a['geometry']) for k,a in areas.items() if k!='270090']))
print('Delta m²',diff.area)
json.dump(areas,open('capital/data/boundaries.json','w'),ensure_ascii=False)
