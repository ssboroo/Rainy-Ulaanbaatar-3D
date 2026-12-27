"""Write analytic tangents for the three planar XY-projected PBR materials only."""
import json,struct,math
from pathlib import Path
import sys
file=Path(sys.argv[1] if len(sys.argv)>1 else 'Central.glb')
raw=file.read_bytes()
n=struct.unpack_from('<I',raw,12)[0]
doc=json.loads(raw[20:20+n])
binary=bytearray(raw[28+n:])
views,accessors=doc['bufferViews'],doc['accessors']
for mesh in doc['meshes']:
    for prim in mesh['primitives']:
        mat=doc['materials'][prim['material']]
        attrs=prim['attributes']
        if mat['name'] not in ('Road','Garden','Plaza') or 'TANGENT' in attrs:continue
        a=accessors[attrs['NORMAL']]
        view=views[a['bufferView']]
        assert a['componentType']==5126 and a['type']=='VEC3'
        start=len(binary)
        for i in range(a['count']):
            x,y,z=struct.unpack_from('<fff',binary,view.get('byteOffset',0)+a.get('byteOffset',0)+i*view.get('byteStride',12))
            # In glTF coordinates U follows east (+X), V follows south (+Z).
            norm=math.hypot(y,x)
            sign=1 if y>=0 else -1
            t=(sign*y/norm,-sign*x/norm,0,-sign) if norm>1e-7 else (1,0,0,-1)
            binary.extend(struct.pack('<4f',*t))
        attrs['TANGENT']=len(accessors)
        accessors.append(dict(bufferView=len(views),count=a['count'],componentType=5126,type='VEC4'))
        views.append(dict(buffer=0,byteOffset=start,byteLength=len(binary)-start,target=34962))
doc['buffers'][0]['byteLength']=len(binary)
header=json.dumps(doc,separators=(',',':')).encode()
header+=b' '*(-len(header)%4)
file.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(binary),len(header),b'JSON')+header+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
