"""Import the 24 validated city tiles into named Blender collections."""
import bpy as b,json,struct
from pathlib import Path
import numpy as np
names=json.load(open("capital/data/boundaries.json",encoding="utf8"))
scene=b.context.scene
for path in sorted(Path('capital/tiles').glob('*.glb')):
    if path.stem=='22':continue
    raw=path.read_bytes()
    n=struct.unpack_from('<I',raw,12)[0]
    d=json.loads(raw[20:20+n])
    col=b.data.collections.new(path.stem+' • '+names[str(14669140+int(path.stem[1:]))]['name'])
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
from mathutils import Vector
assert len([c for c in scene.collection.children if c.name.startswith('D') and ' • ' in c.name and c.name[1].isdigit()])==9
scene['coverage']='Ulaanbaatar 9 districts | OSM 270090 | UTM 48N'
scene.camera.data.clip_end=500000
scene.camera.data.clip_start=2
scene.camera.data.ortho_scale=180000
scene.camera.location=(36000,-119000,184000)
scene.camera.rotation_euler=(Vector((36000,-9000,0))-scene.camera.location).to_track_quat('-Z','Y').to_euler()
scene.render.filepath='//Capital.png'
scene.render.use_persistent_data=False
scene.cycles.samples=3
scene.render.resolution_x=1920
scene.render.resolution_y=1200
for ar in b.context.screen.areas:
    if ar.type=='VIEW_3D':
        a=ar.spaces.active;a.clip_end=500000;a.clip_start=1;a.region_3d.view_distance=40000
b.ops.wm.save_as_mainfile(filepath=str(Path('capital/Rainy-UB-All.blend').resolve()),compress=True)
