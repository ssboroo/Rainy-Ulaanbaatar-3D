from pathlib import Path
import json,struct,hashlib
root=Path('capital')
def read(path):
    with open(path,'rb') as f:
        magic,version,size,n,kind=struct.unpack('<4sIII4s',f.read(20))
        assert magic==b'glTF' and version==2 and size==path.stat().st_size
        doc=json.loads(f.read(n))
        m,tag=struct.unpack('<I4s',f.read(8))
        assert tag==b'BIN\0' and f.tell()+m==size
        return doc,f.tell(),m
target=root/'Rainy-UB-All.glb'
doc,offset,sz=read(target)
assert len(doc['scenes'][doc['scene']]['nodes'])==10
assert all(v.get('byteOffset',0)+v['byteLength']<=sz for v in doc['bufferViews'])
assert sum('osm_id' in o.get('extras',{}) for o in doc['nodes'])==1558
inputs=[Path('metro/Rainy-UB-100.glb')]+sorted((root/'tiles').glob('D?.glb'))
assert len(inputs)==10
with open(target,'rb') as combined:
    combined.seek(offset)
    for path in inputs:
        _,start,n=read(path)
        with open(path,'rb') as f:
            f.seek(start)
            while n:
                length=min(n,1024**2)
                assert combined.read(length)==f.read(length)
                n-=length
    assert combined.tell()==target.stat().st_size
print('Verified ten groups, original binary payloads, views and all 1558 central building records')
