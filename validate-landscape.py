import bpy
from collections import Counter
s=bpy.context.scene
trees=bpy.data.collections['Canopy'].objects
assert len(trees)==963
counts=Counter(t.data.name for t in trees)
assert len(counts)==4
for m in counts: assert not bpy.data.meshes[m].validate()
images=[n.image for k in ['Garden','Plaza','Road'] for n in bpy.data.materials[k].node_tree.nodes if n.type=='TEX_IMAGE']
assert len(images)==9 and all(i.packed_file and i.size[0]==512 for i in images)
assert s.frame_current==1
em=bpy.data.materials['Dusk • Amber'].node_tree.nodes.get('Principled BSDF').inputs['Emission Strength']
assert em.default_value==0
s.frame_set(2)
assert em.default_value>1
print('LANDSCAPE OK',counts,'packed maps',len(images))
