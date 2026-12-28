import bpy as b
from mathutils import Vector
s=b.context.scene
assert sum(1 for o in s.objects if o.get('osm_id') and not o.hide_render)==1558
assert len([c for c in s.collection.children if c.name.startswith('D') and c.name[1].isdigit()])==9
assert len([i for i in b.data.images if i.packed_file])>=9
print('MASTER VERIFIED',len(s.objects),flush=True)
s.cycles.samples=3
s.cycles.max_bounces=0
s.render.resolution_percentage=85
s.render.filepath='//All.png'
b.ops.render.render(write_still=True)
s.camera.location=(11000,-36000,31500)
s.camera.rotation_euler=(Vector((0,1000,0))-s.camera.location).to_track_quat('-Z','Y').to_euler()
s.camera.data.ortho_scale=41400
s.render.filepath='//Urban.png'
b.ops.render.render(write_still=True)
