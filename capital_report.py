import json,collections,hashlib,struct
from pathlib import Path
from shapely.geometry import shape,box
from shapely.ops import unary_union
root=Path('capital')
names=json.load(open(root/'data/boundaries.json',encoding='utf8'))
city=shape(names['270090']['geometry'])
core=box(-5000,-5000,5000,5000)
parts=[];rows=[]
for i in range(9):
    a=names[str(14669140+i)]
    g=shape(a['geometry']);parts.append(g)
    c=collections.Counter()
    for line in open(root/f'data/D{i}.jsonl'):
        kind,ident,pts,extra=json.loads(line);c[kind]+=1
        if kind=='building':c[extra[2]]+=1
    rows.append(dict(id='D'+str(i),district=a['name'],area_km2=round(g.area/1e6,3),outer_km2=round(g.difference(core).area/1e6,3),**c))
assert city.covers(core) and city.symmetric_difference(unary_union(parts)).area<1
assert abs(sum(x.area for x in parts)-city.area)<1
print('OSM area',city.area/1e6)
for r in rows:print(r['district'],r['area_km2'],r.get('building'),r.get('ger',0))
print({k:sum(r.get(k,0) for r in rows) for k in ['building','ger','road','fence','estimate','levels','osm']})
json.dump(rows,open(root/'districts.json','w',encoding='utf8'),ensure_ascii=False,indent=2)
