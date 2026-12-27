"""Original illustrative ger kit at local metre scale, separate from mapped batches."""
import bpy as b, math
from mathutils import Vector
from pathlib import Path
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
out=Path('metro').resolve()
mats={}
for name,h in dict(Felt='F8EBD1',Wood='9B4A25',Door='D56720',Blue='15527C',Gold='FFC34B',Pine='A6734C',Dark='473936',Iron='525F69',Ground='C3A781',Glass='386A84').items():
    m=b.data.materials.new(name);m.use_nodes=True
    m.diffuse_color=tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.77
    mats[name]=m
def finish(name,mat):
    o=b.context.object;o.name=name;o.data.materials.append(mats[mat]);return o
def block(name,x,y,z,a,c,h,mat,angle=0):
    b.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
    o=finish(name,mat);o.scale=(a,c,h);o.rotation_euler.y=angle;return o
def cyl(name,z,r,R,h,mat,x=0,y=0):
    b.ops.mesh.primitive_cone_add(vertices=72,radius1=r,radius2=R,depth=h,location=(x,y,z))
    return finish(name,mat)
cyl('Platform',.09,3.22,3.22,.18,'Dark')
cyl('White felt',1.02,3.04,3.04,1.7,'Felt')
cyl('Roof',2.42,3.14,.76,1.14,'Felt')
for z in [.35,1.03,1.74]:cyl('Blue belt',z,3.063,3.063,.066,'Blue')
cyl('Eave',1.88,3.17,3.07,.085,'Blue')
cyl('Crown',3.03,.81,.76,.18,'Door')
cyl('Skylight',3.125,.72,.69,.025,'Glass')
for i in range(8):
    a=i*math.pi/4
    o=block('Crown spoke',.35*math.cos(a),.35*math.sin(a),3.15,.71,.04,.045,'Wood')
    o.rotation_euler.z=a
    start=Vector((.8*math.cos(a),.8*math.sin(a),3.012))
    end=Vector((3.16*math.cos(a),3.16*math.sin(a),1.88))
    center=(start+end)/2
    b.ops.mesh.primitive_cylinder_add(vertices=10,radius=.018,depth=(start-end).length,location=center)
    finish('Tie','Wood').rotation_euler=(start-end).to_track_quat('Z','Y').to_euler()
cyl('Stove pipe',3.68,.085,.085,1.96,'Iron',-.72,.54)
cyl('Rain hood',4.69,.16,.02,.14,'Iron',-.72,.54)
block('Entry',0,-3.04,1,1.48,.34,1.9,'Wood')
for sign in (-1,1):
    block('Jamb',sign*.683,-3.235,1,.105,.09,1.81,'Gold')
    block('Painted door',sign*.308,-3.23,1,.59,.072,1.62,'Door')
    for z in [.58,1.4]:
        block('Panel',sign*.308,-3.275,z,.46,.024,.665,'Blue')
        for width,color,dy in [(.29,'Gold',.30),(.21,'Door',.315),(.11,'Gold',.33)]:
            block('Diamond',sign*.308,-3-dy,z,width,.016,width,color,math.pi/4)
    block('Latch',sign*.09,-3.31,.995,.085,.08,.067,'Iron')
block('Lintel',0,-3.25,1.89,1.66,.24,.155,'Door')
for i in range(-5,6):block('Border',i*.133,-3.38,1.89,.076,.028,.076,'Gold',math.pi/4)
block('Threshold',0,-3.45,.085,1.65,.54,.17,'Pine')
def export(name):
    b.ops.export_scene.gltf(filepath=str(out/name),use_selection=True,export_animations=False)
b.ops.object.select_all(action='SELECT');export('Ger.glb')
ger=set(s.objects)
for x in [-7,-4,-1,2,5,8]:block('Post',x,4.5,1,.15,.19,2.1,'Dark')
for i in range(75):
    x=-6.9+i*.2
    if -4<x<-1:continue
    block('Board',x,4.5,.93,.192,.1,1.86+(.035 if i%3 else 0),'Wood' if i%7==0 else 'Pine')
for x in [-3.25,-1.75]:
    block('Gate',x,4.5,.97,1.46,.15,1.92,'Blue')
    for z in [.15,1.78]:block('Gate strap',x,4.406,z,1.46,.045,.09,'Gold')
    block('Gate brace',x,4.395,.96,1.86,.06,.11,'Pine',.86 if x<-2 else -.86)
block('Header',-2.5,4.5,2.08,3.4,.36,.13,'Dark')
for o in s.objects:o.select_set(o not in ger)
export('FenceGate.glb')
block('Display base',0,0,-.125,17,13,.25,'Ground')
b.ops.object.light_add(type='SUN')
sun=b.context.object;sun.rotation_euler=(.53,-.46,-.21);sun.data.energy=3.4;sun.data.angle=.145
s.world=b.data.worlds.new('Sky');s.world.color=(.54,.66,.87)
b.ops.object.camera_add(location=(7,-15,8))
cam=s.camera=b.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=10.8
cam.rotation_euler=(Vector((0,0,1.3))-cam.location).to_track_quat('-Z','Y').to_euler()
s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False
s.render.resolution_x=1200;s.render.resolution_y=850;s.render.resolution_percentage=100
s.render.filepath=str(out/'GerKit.png')
b.ops.wm.save_as_mainfile(filepath=str(out/'GerKit.blend'),compress=True)
b.ops.render.render(write_still=True)
