"""Merge the 24 geometry-only outer GLBs into the textured core without re-encoding."""
import struct,json
from pathlib import Path
root=Path('capital')
def load(path):
    data=path.read_bytes()
    magic,version,size,n,kind=struct.unpack_from('<4sIII4s',data)
    assert (magic,version,size,kind)==(b'glTF',2,len(data),b'JSON')
    return json.loads(data[20:20+n]),bytearray(data[n+28:])
main,binary=load(Path('metro/Rainy-UB-100.glb'))
scene=main['scenes'][main['scene']]
def group(name,children):
    i=len(main['nodes'])
    main['nodes'].append(dict(name='Tile '+name,children=children))
    return i
scene['nodes']=[group('Central 100 km2',scene['nodes'])]
files=sorted((root/'tiles').glob('*.glb'))
assert len(files)==9
for path in files:
    if path.stem=='22':continue
    tile,buf=load(path)
    offsets={name:len(main[name]) for name in ['meshes','materials','accessors','bufferViews','nodes']}
    for view in tile['bufferViews']:view['byteOffset']+=len(binary)
    for item in tile['accessors']:item['bufferView']+=offsets['bufferViews']
    for mesh in tile['meshes']:
        for prim in mesh['primitives']:
            prim['indices']+=offsets['accessors']
            prim['attributes']['POSITION']+=offsets['accessors']
            prim['material']+=offsets['materials']
    for node in tile['nodes']:node['mesh']+=offsets['meshes']
    for name in offsets:main[name].extend(tile[name])
    scene['nodes'].append(group(path.stem,[offsets['nodes']+v for v in tile['scenes'][0]['nodes']]))
    binary.extend(buf)
main['asset']['copyright']='© OpenStreetMap contributors, ODbL. Modified Copernicus DEM. See ATTRIBUTION.md.'
main['buffers'][0]['byteLength']=len(binary)
h=json.dumps(main,separators=(',',':')).encode();h+=b' '*(-len(h)%4)
with open(root/'Rainy-UB-All.glb','wb') as f:
    f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(h)+len(binary),len(h),b'JSON')+h+struct.pack('<I4s',len(binary),b'BIN\0'));f.write(binary)
print('tile groups',len(scene['nodes']),'meshes',len(main['meshes']))
