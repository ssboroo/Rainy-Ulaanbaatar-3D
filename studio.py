"""Blender 4.3 headless scene builder. Run from project root."""
import bpy as b, math, json, random
from mathutils import Vector
from pathlib import Path
from collections import defaultdict
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
scene.unit_settings.system='METRIC'
data=json.load(open('Central.json',encoding='utf8'))
scene['credit']=data['credit']
scene['origin_utm48n']=data['origin']
rng=random.Random(48)
def material(name,color):
    m=b.data.materials.new(name)
    rgb=tuple((int(color[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
    m.diffuse_color=rgb
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=rgb
    p.inputs['Roughness'].default_value=.24 if name=='Glass' else .74
    return m
colors=dict(Ground='D3C9B6',Garden='8FA985',Road='495461',Plaza='B5AC9B',Walk='EFE4CF',Stripe='F3D8A1',Water='438B98',Limestone='F3E9D9',Sand='D9BE9D',Terra='BF785F',Snow='FAFAF5',Steel='859AA7',Glass='30586C',Roof='BBB7AF',Copper='AD674D',Pine='396A55',Leaf='62915F',Bark='805838',Base='233543')
mats={k:material(k,c) for k,c in colors.items()}
cols={}
def col(k):
    if k not in cols:
        cols[k]=b.data.collections.new(k)
        scene.collection.children.link(cols[k])
    return cols[k]
def mesh(group,label,v,f,materials,indices=None,origin=(0,0,0)):
    me=b.data.meshes.new(label)
    me.from_pydata(v,[],f)
    for m in materials: me.materials.append(mats[m])
    if indices: me.polygons.foreach_set('material_index',indices)
    me.update()
    ob=b.data.objects.new(label,me)
    col(group).objects.link(ob)
    ob.location=origin
    return ob
def quad(batch,corners):
    v,f=batch
    f.append(tuple(range(len(v),len(v)+4)))
    v.extend(corners)
def tile(x,y):
    return 'T%d%d'%(min(3,int((x+1000)//500)),min(3,int((y+1000)//500)))
batches=defaultdict(lambda:([],[]))
zmap=dict(Garden=.02,Plaza=.04,Water=.06,Walk=.08,Road=.1,Stripe=.12)
import sys,os
sys.path.insert(0,str(Path('.cache/addons').absolute()))
import procedural_building_grammar as grammar
import importlib.util
spec=importlib.util.spec_from_file_location('mosaiq_core','.cache/addons/mosaiq/src/addon_core.py')
roads=importlib.util.module_from_spec(spec)
spec.loader.exec_module(roads)
grid=data['grid']
def ground(x,y):
    u,v=[max(0,min(20,(a+1000)/100)) for a in (x,y)]
    i,j=min(19,int(u)),min(19,int(v))
    u-=i; v-=j
    return ((1-max(u,v))*grid[j][i]+min(u,v)*grid[j+1][i+1]+
            max(u-v,0)*grid[j][i+1]+max(v-u,0)*grid[j+1][i]-grid[10][10])
scene['elevation_origin_m']=grid[10][10]
vertices=[]; faces=[]
for j in range(21):
    for i in range(21):
        x,y=i*100-1000,j*100-1000
        vertices.append((x,y,ground(x,y)))
        n=j*21+i
        if i<20 and j<20: faces.extend([(n,n+1,n+22),(n,n+22,n+21)])
mesh('Terrain','GLO-30 • filtered',vertices,faces,['Ground'])
for start,step in [(0,1),(20,21),(440,-1),(420,-21)]:
    for n in range(20):
        a=vertices[start+n*step];c=vertices[start+(n+1)*step]
        quad(batches['Edge','Base'],[(*a[:2],-18),(*c[:2],-18),c,a])
for i,(x,y,dx,dy,w) in enumerate(data['crossings']):
    ob=roads.create_crosswalk_mesh('Crossing %03d'%i,(x,y),(dx,dy),w,z=.16,mat=mats['Walk'])
    col('MOSAIQ • crossings').objects.link(ob)
    for pt in ob.data.vertices: pt.co.z+=ground(pt.co.x,pt.co.y)
for x,y in data['lamps']:
    z=ground(x,y)
    for a,c,h,l,k in [(0,.1,0,6,'Steel'),(.32,.22,6,6.25,'Snow')]:
        ring=[(x+a+u*c,y+v*c) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        for p,q in zip(ring,ring[1:]+ring[:1]):
            quad(batches['Lamp',k],[(*p,z+h),(*q,z+h),(*q,z+l),(*p,z+l)])
        quad(batches['Lamp',k],[(*p,z+l) for p in ring])
def center(r):
    return tuple(sum(q)/len(q) for q in zip(*r['xy']))
def eligible(r):
    return (r['kind']=='Building' and len(r['xy'])==4 and 7<r['height']<26 and
            min(math.dist(p,q) for p,q in zip(r['xy'],r['xy'][1:]+r['xy'][:1]))>8)
targets=sorted(filter(eligible,data['objects']),key=lambda r:math.dist(center(r),(0,-250)))[:int(os.getenv('DETAIL_COUNT','32'))]
originals={}; sources=[]
for r in data['objects']:
    k=r['kind']; xy=r['xy']
    x,y=map(lambda a:sum(a)/len(a),zip(*xy))
    t=tile(x,y)
    z0=ground(x,y)
    if k=='Tree':
        h=rng.uniform(4,10)
        for mat,profile in [('Bark',[(0,.18),(.48,.15)]),(rng.choice(['Leaf','Pine']),[(.31,.12),(.52,.29),(.81,.235),(1,.03)])]:
            v,f=batches[t,mat]; start=len(v)
            for j,(z,rad) in enumerate(profile):
                for i in range(7):
                    a=i*math.tau/7
                    v.append((x+math.cos(a)*rad*h,y+math.sin(a)*rad*h,h*z+z0))
                    if j:
                        u=start+(j-1)*7+i; w=start+(j-1)*7+(i+1)%7
                        f.append((u,w,w+7,u+7))
            f.append(tuple(range(len(v)-7,len(v))))
        continue
    idx=r['tri']
    if k!='Building':
        v,f=batches[t,k]; offset=len(v)
        v.extend((a,c,zmap[k]+ground(a,c)) for a,c in xy)
        f.extend(tuple(j+offset for j in idx[i:i+3]) for i in range(0,len(idx),3))
        continue
    h=r['height']; n=len(xy)
    tower='скай товер' in r['name'].lower() and h>90
    wall='Glass' if tower else rng.choice(['Limestone','Snow','Steel'] if h>30 else ['Sand','Terra','Limestone','Snow','Limestone'])
    roof='Copper' if rng.random()<.18 and h<24 else 'Roof'
    if r['id']=='r4432623': wall='Snow'; roof='Steel'
    v=[(a-x,c-y,z) for z in [0,h] for a,c in xy]
    f=[]; mi=[]
    for i in range(0,len(idx),3):
        face=idx[i:i+3]
        f.extend([face[::-1],[j+n for j in face]]); mi.extend([0,1])
    first=0
    for end in r['ends']:
        for i in range(first,end):
            j=i+1 if i+1<end else first
            f.append((i,j,j+n,i+n)); mi.append(0)
            a,c=xy[i]; dx,dy=xy[j][0]-a,xy[j][1]-c
            d=math.hypot(dx,dy)
            if d<2.4 or h<5 or r in targets: continue
            levels=max(1,round(h/3.4)); count=max(1,int(d/3.8))
            for floor in range(levels):
                for bay in range(count):
                    gap=.035 if h>30 else .19
                    quad(batches[t,'Steel' if tower else 'Glass'],[(a+dx*u+.045*dy/d,c+dy*u-.045*dx/d,z0+z*h/levels) for u,z in [((bay+gap)/count,floor+.28),((bay+1-gap)/count,floor+.28),((bay+1-gap)/count,floor+.79),((bay+gap)/count,floor+.79)]])
        first=end
    ob=mesh('Buildings '+t,r['id']+' '+r['name'][:32],v,f,[wall,roof],mi,(x,y,z0))
    for key in ('name','height','source','id'): ob['osm_'+key]=r[key]
    if r in targets:
        src=mesh('Footprints',r['id'],[(a,c,0) for a,c in xy],[(0,1,2,3)],['Ground'])
        src['osm_tag:building']='apartments'
        src['osm_tag:height']=str(h)
        src['osm_tag:roof:shape']='flat'
        sources.append(src)
        originals[src.name]=ob
full=[]; simplified=[]
if sources:
    result=grammar.generate_buildings_from_scene(source_objects=sources)
    tagged=set()
    for role,objects in result.objects_by_role.items():
        for obj in objects:
            key=obj['grammar_source']
            if 'grammar_export_parts_json' in obj: del obj['grammar_export_parts_json']
            base=originals[key]
            obj.location.z+=base.location.z
            full.append(obj)
            if key not in tagged and role=='facade':
                for prop in ('osm_id','osm_name','osm_source','osm_height'): obj[prop]=base[prop]
                tagged.add(key)
    print('Grammar:',len(tagged),len(full),result.skipped)
    assert tagged==set(originals)
    for src in sources:b.data.objects.remove(src,do_unlink=True)
    simplified=list(originals.values())
    for obj in simplified:obj.hide_set(True);obj.hide_render=True
for (t,k),(v,f) in batches.items():
    group='Street furniture' if t=='Lamp' else 'Facade detail' if k in ['Steel','Glass'] else 'Canopy' if k in ['Bark','Pine','Leaf'] else 'Land • '+k
    mesh(group,t+' '+k,v,f,[k])
#INSERT
# Stylized palace entrance, aligned to the mapped south frontage.
def block(label,x,y,z,w,d,h,mat):
    v=[(a*w/2,c*d/2,l*h/2) for l in (-1,1) for a,c in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    faces=[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
    piece=mesh('Palace • artistic',label,v,faces,[mat],[0]*6,(-7.5+x*.989-y*.148,99+x*.148+y*.989,z))
    piece.location.z+=ground(-7,99)
    piece.rotation_euler.z=.149
for i in range(9):
    block('Granite stair',0,-10+i*.9,.18+i*.36,38-i*.6,1.4,.36,'Limestone')
block('Terrace',0,1,1.6,34,7,3.2,'Sand')
for i in [-15,-12,-9,-6,6,9,12,15]:
    block('Pillar',i,-1,10.1,1.35,1.35,13.8,'Snow')
block('Lintel',0,1,17.6,35,8,1.6,'Limestone')
for i in range(6):
    block('Roof',0,5,19+i*.9,39-i*4,20-i*2,.95,'Glass')
block('Crown',0,5,24,18,9,.65,'Copper')
scene.world=b.data.worlds.new('Sky')
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.68,.8,1,1);bg.inputs[1].default_value=.68
b.ops.object.light_add(type='SUN',location=(0,0,600))
sun=b.context.object
sun.rotation_euler=(.69,-.58,-.35)
sun.data.energy=4;sun.data.angle=.09;sun.data.color=(1,.87,.68)
b.ops.object.camera_add()
cam=scene.camera=b.context.object
cam.data.type='ORTHO';cam.data.clip_end=12000
def view(target,scale):
    cam.location=Vector(target)+Vector((800,-1600,1450))
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale
view((0,-40,20),1130)
scene.render.engine='CYCLES'
scene.cycles.samples=40;scene.cycles.max_bounces=2;scene.cycles.use_denoising=False
scene.render.resolution_x=1600;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
scene.view_settings.look='AgX - Medium High Contrast'
for area in b.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active;sp.clip_end=12000;sp.region_3d.view_distance=1420
        sp.shading.color_type='MATERIAL';sp.overlay.show_overlays=False
b.ops.object.select_all(action='DESELECT')
def render(name):
    scene.render.filepath='//'+name+'.png'
    b.ops.render.render(write_still=True)
b.ops.wm.save_as_mainfile(filepath=str(Path('Central.blend').absolute()),compress=True)

view((0,0,0),3250)

for name in ['Central','Lite']:
    if name=='Lite':
        for ob in full: ob.hide_set(True)
        for ob in simplified: ob.hide_set(False)
        for group in ['Facade detail','Canopy','Street furniture']:
            for ob in cols[group].objects: ob.hide_set(True)
    b.ops.export_scene.gltf(filepath=str(Path(name+'.glb').absolute()),export_format='GLB',use_visible=True,export_extras=True,export_cameras=False,export_lights=False)
for ob in scene.objects: ob.hide_set(False)
for ob in simplified: ob.hide_set(True)
view((0,-40,20),1130)
render('District')
view((0,0,0),3250)
render('Overview')
if targets:
    x,y=center(targets[0])
    view((x,y,ground(x,y)+10),130)
    render('Facade')
