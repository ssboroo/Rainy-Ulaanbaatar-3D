import osmium as o,collections,json
f=open('.cache/ways','w')
for w in o.FileProcessor('.cache/mn.pbf').with_locations().with_filter(o.filter.EntityFilter(o.osm.WAY)).with_filter(o.filter.KeyFilter('building','barrier','highway','landuse','natural','waterway','leisure','railway','residential','building:part')):
 if not w.nodes or not w.nodes[0].location.valid(): continue
 a=w.nodes[0]
 if 106.826<a.lon<107.005 and 47.85<a.lat<47.98:
  t=dict(w.tags)
  f.write(json.dumps([w.id,t,[(p.lon,p.lat) for p in w.nodes if p.location.valid()]],ensure_ascii=False)+'\n')
