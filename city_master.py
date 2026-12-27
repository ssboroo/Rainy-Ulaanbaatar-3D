"""Assemble the outer tiles and detailed core into an editable Blender project."""
import bpy as b, json,sys
from pathlib import Path
from mathutils import Vector
s=b.context.scene
out=Path('metro').resolve()
with b.data.libraries.load(str(Path('.cache/Ring.blend').resolve()),link=False) as (src,dst):
    dst.collections=[c for c in src.collections if c.startswith('UB •')]
assert len(dst.collections)==24
for col in dst.collections:s.collection.children.link(col)
s['coverage_m']=10000
s['coverage_crs']='EPSG:32648'
s['attribution']='© OpenStreetMap contributors | modified Copernicus DEM, see ATTRIBUTION.md'
s.unit_settings.system='METRIC'
s.render.resolution_x=1440;s.render.resolution_y=960;s.render.resolution_percentage=100
s.cycles.samples=9;s.cycles.max_bounces=1
s.render.use_persistent_data=True
s.camera.data.clip_end=60000
s.camera.data.clip_start=.25
for area in b.context.screen.areas:
    if area.type=='VIEW_3D':
        a=area.spaces.active;a.clip_end=60000;a.region_3d.view_distance=8400;a.clip_start=.25
def look(target,offset,width):
    s.camera.location=Vector(target)+Vector(offset)
    s.camera.rotation_euler=(-Vector(offset)).to_track_quat('-Z','Y').to_euler()
    s.camera.data.ortho_scale=width
data=json.load(open('metro/data/terrain.json'))
def height(x,y):return data['grid'][round((y+5000)/50)][round((x+5000)/50)]
x,y=120,3000
shots={'City':((0,0,20),(850,-12000,19000),14400),
       'Ger':((x,y,height(x,y)+1),(60,-150,102),148),
       'BlueSky':((94,-265,49),(-190,-96,78),182),
       'ShangriLa':((284,-642,47),(160,-295,176),337)}
look(*shots['City'])
s.render.filepath='//City.png'
b.ops.wm.save_as_mainfile(filepath=str(out/'Rainy-UB-100.blend'),compress=True)
for label in ['Ger','BlueSky','ShangriLa','City']:
    look(*shots[label]);s.render.filepath=str(out/(label+'.png'))
    b.ops.render.render(write_still=True)
