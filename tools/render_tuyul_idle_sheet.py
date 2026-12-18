"""Render a six-frame idle loop from art/tuyul/Tuyul.blend.

Run: blender -b art/tuyul/Tuyul.blend --python tools/render_tuyul_idle_sheet.py
Then: python3 tools/stitch_tuyul_idle_sheet.py
"""
import bpy
import math
from pathlib import Path

root = Path(bpy.path.abspath('//')).resolve().parents[1]
out = root / 'assets/characters/enemies/tuyul/blender_sprites'
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
scene.camera = bpy.data.objects['Front']
scene.render.resolution_x = 256
scene.render.resolution_y = 256
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
rig = bpy.data.objects['TuyulRig']
for i in range(6):
    phase = 2 * math.pi * i / 6
    for bone in rig.pose.bones:
        bone.rotation_mode = 'XYZ'
        bone.rotation_euler = (0, 0, 0)
    rig.pose.bones['Chest'].rotation_euler[1] = math.radians(1.5) * math.sin(phase)
    rig.pose.bones['Head'].rotation_euler[1] = math.radians(-2) * math.sin(phase)
    rig.pose.bones['Arm_L'].rotation_euler[1] = math.radians(2) * math.sin(phase)
    rig.pose.bones['Arm_R'].rotation_euler[1] = math.radians(-2) * math.sin(phase)
    scene.render.filepath = str(out / f'tuyul_idle_{i + 1:02}.png')
    bpy.ops.render.render(write_still=True)
