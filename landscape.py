"""Central 03. Apply a procedural landscape to a clean Central 02 blend."""
import bpy as b, json, math, random, bmesh
from mathutils import Vector
from pathlib import Path
out=Path('v3').resolve()
out.mkdir(exist_ok=True)
s=b.context.scene
db=json.load(open('Central.json',encoding='utf8'))
grid=db['grid']
def ground(x,y):
    u,v=[max(0,min(20,(a+1000)/100)) for a in (x,y)]
    i,j=min(19,int(u)),min(19,int(v))
    u-=i; v-=j
    return ((1-max(u,v))*grid[j][i]+min(u,v)*grid[j+1][i+1]+
            max(u-v,0)*grid[j][i+1]+max(v-u,0)*grid[j+1][i]-grid[10][10])
rng=random.Random(3317)
for key,name,period in [('Road','asphalt_01',2.08),('Garden','grass_ground',2.51),('Plaza','cobblestone_square',1.)]:
    mat=b.data.materials[key]
    tree=mat.node_tree
    shader=tree.nodes.get('Principled BSDF')
    for i,(suffix,socket) in enumerate([('diff','Base Color'),('rough','Roughness'),('nor_gl','Normal')]):
        tex=tree.nodes.new('ShaderNodeTexImage')
        tex.location=(-820,300-340*i)
        tex.image=b.data.images.load(str(Path(f'.cache/pbr/{name}/{name}_{suffix}_512.png').resolve()))
        if i:tex.image.colorspace_settings.name='Non-Color'
        tex.image.pack()
        link=tex.outputs[0]
        if i==2:
            normal=tree.nodes.new('ShaderNodeNormalMap')
            normal.location=(-470,-400)
            normal.inputs['Strength'].default_value=.62
            tree.links.new(link,normal.inputs['Color'])
            link=normal.outputs[0]
        tree.links.new(link,shader.inputs[socket])
    for ob in b.data.collections['Land • '+key].objects:
        me=ob.data
        uv=me.uv_layers.new(name='Metres')
        for loop in me.loops:
            pos=me.vertices[loop.vertex_index].co
            uv.data[loop.index].uv=(pos.x/period,pos.y/period)
canopy=b.data.collections['Canopy']
for ob in list(canopy.objects):b.data.objects.remove(ob,do_unlink=True)
def tint(label,rgb):
    m=b.data.materials.new(label)
    m.use_nodes=True
    m.diffuse_color=(*rgb,1)
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Roughness'].default_value=.81
    return m
sphere=bmesh.new()
bmesh.ops.create_icosphere(sphere,subdivisions=1,radius=1)
sphere.verts.index_update()
verts=[tuple(v.co) for v in sphere.verts]
tris=[tuple(v.index for v in f.verts) for f in sphere.faces]
sphere.free()
models=[]
for i,model in enumerate(json.load(open('.cache/trees.json'))):
    name=model['species']
    vs=model['vertices']; fs=model['faces']; slots=[0]*len(fs)
    for x,y,z,r in model['clusters']:
        offset=len(vs)
        vs.extend((x+r*a,y+r*c,z+r*d*(1.2 if i>1 else .95)) for a,c,d in verts)
        fs.extend(tuple(offset+j for j in tri) for tri in tris)
        slots.extend([rng.choice([1,1,2,3])]*len(tris))
    me=b.data.meshes.new(name)
    me.from_pydata(vs,[],fs)
    me.materials.append(b.data.materials['Bark'])
    rgb=[(.095,.224,.041),(.24,.34,.061),(.033,.14,.077),(.038,.105,.064)][i]
    for j,factor in enumerate((1,.64,1.32)):
        me.materials.append(tint(name+str(j),[v*factor for v in rgb]))
    me.polygons.foreach_set('material_index',slots)
    me.validate()
    me.update()
    models.append(me)
for r in db['objects']:
    if r['kind']!='Tree':continue
    x,y=r['xy'][0]
    m=rng.choice(models)
    ob=b.data.objects.new('Tree • '+m.name,m)
    ob.location=(x,y,ground(x,y)-.12)
    ob.rotation_euler.z=rng.random()*math.tau
    size=rng.uniform(.65,1.27)
    ob.scale=(size,size,size)
    canopy.objects.link(ob)
assert len(canopy.objects)==len([r for r in db['objects'] if r['kind']=='Tree'])
# Named lighting presets on the timeline. Only daylight is exported to GLB.
s.frame_start=1;s.frame_end=2
s.timeline_markers.new('DAY',frame=1)
s.timeline_markers.new('BLUE HOUR',frame=2)
def switch(target,key,day,night):
    for frame,value in enumerate([day,night],1):
        setattr(target,key,value)
        target.keyframe_insert(data_path=key,frame=frame)
def glow(mat,rgb,power):
    p=mat.node_tree.nodes.get('Principled BSDF')
    p.inputs['Emission Color'].default_value=(*rgb,1)
    switch(p.inputs['Emission Strength'],'default_value',0.,power)
lights=[]
for name,rgb,power in [('Amber',(1,.49,.145),2.25),('Ivory',(1,.79,.55),1.45),('Cool',(.42,.68,1),.92)]:
    m=b.data.materials['Glass'].copy()
    m.name='Dusk • '+name
    glow(m,rgb,power)
    lights.append(m)
for ob in b.data.collections['Facade detail'].objects:
    for m in lights:ob.data.materials.append(m)
    ob.data.polygons.foreach_set('material_index',rng.choices([0,1,2,3],[66,14,12,8],k=len(ob.data.polygons)))
for ob in b.data.collections['Street furniture'].objects:
    if ob.name.startswith('Lamp Snow'):
        mat=ob.data.materials[0].copy()
        ob.data.materials[0]=mat
        glow(mat,(1,.57,.23),12.)
sun=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN')
switch(sun.data,'energy',3.4,.24)
switch(sun.data,'color',(1,.885,.71),(.58,.68,1))
bg=s.world.node_tree.nodes.get('Background')
switch(bg.inputs[0],'default_value',(.73,.84,1,1),(.15,.29,.67,1))
switch(bg.inputs[1],'default_value',.65,.32)
s.frame_set(1)
s.cycles.samples=24
s.render.resolution_x=1440;s.render.resolution_y=900
s.camera.data.ortho_scale=1040
s.render.filepath='//District.png'
s['landscape']='ProcThreeTree 2.30 + MapSynth • Central 03'
b.ops.wm.save_as_mainfile(filepath=str(out/'Central.blend'),compress=True)
b.ops.export_scene.gltf(filepath=str(out/'Central.glb'),export_format='GLB',use_visible=True,export_extras=True,export_animations=False,export_cameras=False,export_lights=False)
for frame,label in [(1,'District'),(2,'Dusk')]:
    s.frame_set(frame)
    s.render.filepath=str(out/(label+'.png'))
    b.ops.render.render(write_still=True)
s.frame_set(1)
target=Vector((330,-110,ground(330,-110)+6))
offset=Vector((36,-80,82))
s.camera.location=target+offset
s.camera.rotation_euler=(-offset).to_track_quat('-Z','Y').to_euler()
s.camera.data.ortho_scale=136
s.render.filepath=str(out/'Grove.png')
b.ops.render.render(write_still=True)
