"""Replace seven massing shells and their old window strips. Artistic, map-aligned landmark geometry."""
import bpy as b,bmesh,math,json,random
from pathlib import Path
from mathutils import Vector
scene=b.context.scene
scene.frame_set(1)
rng=random.Random(17)
db=json.load(open('Central.json',encoding='utf8'))
spec={'w242033144':('Blue Sky • Sail',25,105),'w323780637':('Blue Sky • Lobby',4,13),
      'w579679535':('Shangri-La • Gallery',5,21),'w662434543':('Shangri-La • Arcade',5,20),
      'w662430186':('Shangri-La • Hotel',21,76),'w831281691':('Shangri-La • South',35,135),
      'w831282281':('Shangri-La • North',27,108)}
foot={r['id']:r['xy'] for r in db['objects'] if r.get('id') in spec}
cur={o.get('osm_id'):o for o in scene.objects if o.get('osm_id') in spec}
assert set(foot)==set(cur)==set(spec)
segments=[]
for path in foot.values():
    for (x,y),(u,v) in zip(path,path[1:]+path[:1]):
        segments.append((min(x,u)-.12,max(x,u)+.12,min(y,v)-.12,max(y,v)+.12,x,y,u-x,v-y,math.hypot(u-x,v-y)))
for ob in b.data.collections['Facade detail'].objects:
    if not ob.name.startswith(('T20','T21')):continue
    bm=bmesh.new();bm.from_mesh(ob.data);delete=[]
    for f in bm.faces:
        p=f.calc_center_median();a,c=p.x,p.y
        if not (75<a<392 and -750<c<-232):continue
        if any(x0<a<x1 and y0<c<y1 and abs(abs((a-x)*dy-(c-y)*dx)-.045*d)<.004*d for x0,x1,y0,y1,x,y,dx,dy,d in segments):delete.append(f)
    bmesh.ops.delete(bm,geom=delete,context='FACES')
    bm.to_mesh(ob.data);bm.free()
def finish(name,color,metal=0,rough=.36):
    m=b.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=(*color,1)
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    return m
mats=[finish('Cerulean',(.022,.19,.38),.35,.2),finish('Azure',(.046,.31,.53),.32,.17),finish('Spandrel',(.018,.07,.13),.34),finish('Aluminium',(.62,.72,.79),.55),finish('Limestone ivory',(.81,.69,.51)),finish('Curtain glass',(.044,.129,.16),.28,.23),finish('Bronze frames',(.43,.22,.064),.55),finish('Coping',(.23,.27,.29)),b.data.materials['Dusk • Amber']]
def surface(points,m):
    i=len(vs);vs.extend(points);faces.append(tuple(range(i,len(vs))));slots.append(m)
def strip(a,c,m):
    for j in range(len(a)):surface([a[j-1],a[j],c[j],c[j-1]],m)
def box(x,y,z,w,d,h,m):
    a=[(x+u*w/2,y+v*d/2,z) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    c=[(u,v,z+h) for u,v,_ in a];strip(a,c,m);surface(c,m);surface(a[::-1],m)
def wall(p,q,t0,t1,a,c,depth,m):
    x,y=p;dx,dy=q[0]-x,q[1]-y;d=math.hypot(dx,dy)
    if d<.01:return
    surface([(x+dx*t+depth*dy/d,y+dy*t-depth*dx/d,z) for t,z in [(t0,a),(t1,a),(t1,c),(t0,c)]],m)
for key,(label,n,h) in spec.items():
    old=cur[key];vs=[];faces=[];slots=[]
    xy=foot[key];x,y,z=old.location
    poly=[(a-x,c-y) for a,c in xy]
    if key=='w242033144':
        # Glass sail, slanted crown, curved southern and northern ends.
        def loop(u,expand=0):
            ring=[]
            for j in range(56):
                t=j*math.tau/56
                a=(10.9+expand)*math.cos(t)*(1-.25*u**4)
                d=(25+expand)*math.sin(t)*(1-.48*u**3)+6*u**3
                ring.append((a*.974-d*.227,d*.974+a*.227,u*h-10*u**8*(1-math.sin(t))))
            return ring
        for level in range(n):
            u=level/n;v=(level+1)/n
            a=loop(u);c=loop(v)
            for j in range(56):
                surface([a[j-1],a[j],c[j],c[j-1]],rng.choice([0,0,0,1,1,2,8]))
            strip(loop(u,.08),loop(u+.004,.08),3)
            strip(loop(v-.009,.04),loop(v,.04),2)
            for j in range(0,56,2):
                q=loop(u,.13);r=loop(v,.13)
                surface([q[j],Vector(q[j]).lerp(Vector(q[(j+1)%56]),.065),Vector(r[j]).lerp(Vector(r[(j+1)%56]),.065),r[j]],3)
        surface(loop(1),3)
        strip(loop(.986,.23),loop(1,.23),3)
    else:
        blue=key=='w323780637';mall=n<=5
        for p,q in zip(poly,poly[1:]+poly[:1]):
            length=math.dist(p,q);bays=max(1,round(length/(3.9 if mall else 3.2)))
            wall(p,q,0,1,0,h,0,0 if blue else 4)
            for level in range(n):
                base=h*level/n;step=h/n
                wall(p,q,0,1,base,base+.22,.085,6 if mall else 3)
                for j in range(bays):
                    gap=.045 if mall else .125
                    a,c=(j+gap)/bays,(j+1-gap)/bays
                    wall(p,q,a,c,base+.35,base+step-.36,.055,rng.choice([0,1,2]) if blue else rng.choice([5,5,5,2,8]))
                    wall(p,q,(a+c)/2-.012/bays,(a+c)/2+.012/bays,base+.35,base+step-.36,.115,6 if mall else 3)
            for j in range(0,bays,3):
                wall(p,q,j/bays,(j+.08)/bays,0,h,.17,6 if mall else 4)
            wall(p,q,0,1,h-.7,h+.48,.21,3 if blue else 6)
            if length>18 and q[0]>p[0]:
                a,c=map(Vector,[p,q]);normal=Vector(((c-a).y,-(c-a).x)).normalized()
                left=a.lerp(c,.24);right=a.lerp(c,.76)
                surface([(*pt,3.85) for pt in [left+normal*3,right+normal*3,right,left]],6)
                for pt in [left,right]:box(*(pt+normal*2.75),0,.34,.34,3.87,6)
        surface([(a,c,h) for a,c in poly],7)
        if not mall:
            box(0,0,h,10,7,2.2,4)
            for a in [-3,0,3]:box(a,0,h+2.2,2,3,.75,7)
            box(0,0,h+2.95,.16,.16,4.8,3)
    me=b.data.meshes.new(label);me.from_pydata(vs,[],faces)
    for m in mats:me.materials.append(m)
    me.polygons.foreach_set('material_index',slots);me.validate();me.update()
    colname='Landmark • '+label.split(' •')[0]
    if colname not in b.data.collections:scene.collection.children.link(b.data.collections.new(colname))
    for collection in list(old.users_collection):collection.objects.unlink(old)
    b.data.collections[colname].objects.link(old)
    old.data=me;old.name=label
    old['base_height_before_design']=old['osm_height'];old['osm_height']=h;old['osm_source']='artistic profile';old['design_floors']=n
b.ops.wm.save_as_mainfile(filepath=str(Path(".cache/Core04.blend").resolve()),compress=True)
import os
if os.getenv("ASSEMBLE_ONLY")=="1":raise SystemExit(0)
for name in ['Blue Sky','Shangri-La']:
    b.ops.object.select_all(action='DESELECT')
    for obj in b.data.collections['Landmark • '+name].objects:obj.select_set(True)
    b.ops.export_scene.gltf(filepath=str(Path('metro',name.replace(' ','')+'.glb').resolve()),use_selection=True,export_extras=True,export_animations=False)
b.ops.object.select_all(action='DESELECT')
b.ops.export_scene.gltf(filepath=str(Path('metro/tiles/22.glb').resolve()),use_visible=True,export_extras=True,export_animations=False)
