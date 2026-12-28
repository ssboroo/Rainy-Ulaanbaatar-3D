import osmium as o,json
from pathlib import Path
root=Path('capital/data');root.mkdir(parents=True,exist_ok=True)
rels={};ids=set()
for r in o.FileProcessor('.cache/mn.pbf',o.osm.RELATION):
    if r.id==270090 or 14669140<=r.id<=14669148:
        members=[m.ref for m in r.members if m.type=='w']
        ids.update(members)
        rels[r.id]=[r.tags['name'].split()[0],members]
ways={}
with open('.cache/outer.jsonl','w') as f:
    for w in o.FileProcessor('.cache/mn.pbf').with_locations().with_filter(o.filter.EntityFilter(o.osm.WAY)):
        if not w.nodes or not w.nodes[0].location.valid():continue
        p=w.nodes[0]
        if w.id in ids:ways[w.id]=[(n.lon,n.lat) for n in w.nodes]
        if not (105.8<p.lon<108.8 and 47.1<p.lat<48.6):continue
        if 106.86<p.lon<106.975 and 47.879<p.lat<47.958 and len(w.nodes)<10: 
            if all(106.86<n.lon<106.975 and 47.879<n.lat<47.958 for n in w.nodes):continue
        t={k:v for k,v in w.tags if k in ('building','building:levels','height','barrier','highway','railway','waterway','width','natural','landuse','leisure','tunnel')}
        if not t:continue
        f.write(json.dumps([w.id,t,[(n.lon,n.lat) for n in w.nodes if n.location.valid()]],separators=(',',':'))+'\n')
json.dump([rels,ways],open('.cache/bounds.json','w'))
print(ids-set(ways))
