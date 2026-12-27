"""Frame a sample block of modeled facades in the Central 02 snapshot."""
import bpy
from mathutils import Vector
scene=bpy.context.scene
camera=scene.camera
target=Vector((-85,-561,7))
offset=Vector((15,-55,30))
camera.location=target+offset
camera.rotation_euler=(-offset).to_track_quat('-Z','Y').to_euler()
camera.data.ortho_scale=48
camera.data.clip_start=0.2
scene.cycles.samples=24
scene.render.filepath='//Detail.png'
bpy.ops.render.render(write_still=True)
