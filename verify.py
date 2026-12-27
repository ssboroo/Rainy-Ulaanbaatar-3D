"""Check GLB structure, object provenance and both detail tiers with Python 3."""
from pathlib import Path
import json,struct,collections
db=json.load(open('Central.json',encoding='utf8'))
buildings=[r for r in db['objects'] if r['kind']=='Building']
assert buildings and all(0<r['height']<300 for r in buildings)
def check(filename):
    raw=Path(filename).read_bytes()
    magic,ver,size,n,kind=struct.unpack_from('<4sIII4s',raw)
    assert (magic,ver,size,kind)==(b'glTF',2,len(raw),b'JSON')
    doc=json.loads(raw[20:20+n])
    length,tag=struct.unpack_from('<I4s',raw,20+n)
    assert tag==b'BIN\0' and length+28+n==len(raw)
    assert all(v.get('byteOffset',0)+v['byteLength']<=doc['buffers'][v['buffer']]['byteLength'] for v in doc['bufferViews'])
    objects=[node['extras'] for node in doc['nodes'] if 'osm_id' in node.get('extras',{})]
    assert collections.Counter(o['osm_id'] for o in objects)==collections.Counter(r['id'] for r in buildings)
    tris=sum(doc['accessors'][p['indices']]['count']//3 for m in doc['meshes'] for p in m['primitives'])
    print(filename,len(objects),'building meshes,',tris,'triangles,',size,'bytes')
    return tris
full=check('Central.glb')
assert full>check('Lite.glb')>0
if Path('Stream.glb').exists() and Path('.cache/check.glb').exists():
    decoded=check('.cache/check.glb')
    assert decoded==check('Stream.glb') and 0.99*full<=decoded<=full
