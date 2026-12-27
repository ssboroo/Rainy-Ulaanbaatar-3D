"""Import the 24 validated city tiles into named Blender collections."""
import bpy as b,json,struct
from pathlib import Path
import numpy as np
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
for path in sorted(Path('metro/tiles').glob('*.glb')):
    if path.stem=='22':continue
    raw=path.read_bytes()
    n=struct.unpack_from('<I',raw,12)[0]
    d=json.loads(raw[20:20+n])
    col=b.data.collections.new('UB • '+path.stem)
    scene.collection.children.link(col)
    def arr(idx):
        ac=d['accessors'][idx];v=d['bufferViews'][ac['bufferView']]
        return np.frombuffer(raw,'<f4' if ac['type']=='VEC3' else '<i4',v['byteLength']//4,28+n+v['byteOffset'])
    for item in d['meshes']:
        p=item['primitives'][0]
        points=arr(p['attributes']['POSITION']).reshape(-1,3)[:,[0,2,1]]
        points[:,1]*=-1
        ids=arr(p['indices'])
        me=b.data.meshes.new(item['name'])
        me.vertices.add(len(points));me.vertices.foreach_set('co',points.ravel())
        me.loops.add(len(ids));me.loops.foreach_set('vertex_index',ids)
        me.polygons.add(len(ids)//3);me.polygons.foreach_set('loop_start',np.arange(0,len(ids),3,dtype='i4'))
        me.update(calc_edges=True)
        m=d['materials'][p['material']]
        mat=b.data.materials.get(m['name'])
        if mat is None:
            mat=b.data.materials.new(m['name']);mat.diffuse_color=m['pbrMetallicRoughness']['baseColorFactor']
            mat.use_nodes=True
            shader=mat.node_tree.nodes.get('Principled BSDF')
            shader.inputs['Base Color'].default_value=mat.diffuse_color;shader.inputs['Roughness'].default_value=.85
        me.materials.append(mat)
        ob=b.data.objects.new(item['name'],me);col.objects.link(ob)
    print('TILE',path.stem,flush=True)
b.ops.wm.save_as_mainfile(filepath=str(Path('.cache/Ring.blend').resolve()),compress=True)
