import bpy as b
s=b.context.scene
tiles=[c for c in s.collection.children if c.name.startswith('UB •')]
assert len(tiles)==24
assert sum('osm_id' in o and not o.hide_render for o in s.objects)==1558
assert len(b.data.collections['Landmark • Blue Sky'].objects)==2
assert len(b.data.collections['Landmark • Shangri-La'].objects)==5
assert len([i for i in b.data.images if i.packed_file])>=9
print('MASTER OK',len(tiles),'outer collections',len(s.objects),'scene objects')
