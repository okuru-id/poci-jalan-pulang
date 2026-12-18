"""Render side-view Tuyul frames (existing temporary frames are reused). Run with:
blender -b art/tuyul/Tuyul.blend --python tools/render_tuyul_side_2d.py
python3 tools/stitch_tuyul_side_2d.py
"""
import bpy
import math
import os
from pathlib import Path

ROOT = Path(bpy.path.abspath('//')).resolve().parents[1]
OUT = Path('/tmp/poci_tuyul_side_2d_raw')
OUT.mkdir(parents=True, exist_ok=True)
COUNTS = {'idle': 6, 'walk': 8, 'run': 8, 'attack_anticipation': 4,
          'attack': 6, 'steal_spirit': 6, 'hurt': 4, 'stunned': 6, 'death': 8}
s = bpy.context.scene
s.camera = bpy.data.objects['Side']
s.render.resolution_x = s.render.resolution_y = 256
s.render.resolution_percentage = 100
s.render.film_transparent = True
s.render.image_settings.file_format = 'PNG'
s.render.image_settings.color_mode = 'RGBA'
s.eevee.taa_render_samples = 24
rig = bpy.data.objects['TuyulRig']
bones = rig.pose.bones

def turn(name, axis, degrees):
    bones[name].rotation_euler[axis] = math.radians(degrees)

def pose(anim, i, n):
    rig.rotation_euler = (0, 0, 0)
    rig.location = (0, 0, 0)
    for b in bones:
        b.rotation_mode = 'XYZ'
        b.rotation_euler = (0, 0, 0)
        b.location = (0, 0, 0)
    t = i / (n - 1)
    phase = 2 * math.pi * i / n
    wave = math.sin(phase)
    if anim == 'idle':
        turn('Chest', 1, 1.5 * wave); turn('Head', 1, -2 * wave)
        turn('Arm_L', 1, 2 * wave); turn('Arm_R', 1, -2 * wave)
    elif anim in ('walk', 'run'):
        strength = 24 if anim == 'walk' else 42
        turn('Leg_L', 0, strength * wave); turn('Leg_R', 0, -strength * wave)
        turn('Arm_L', 0, -strength * .7 * wave); turn('Arm_R', 0, strength * .7 * wave)
        turn('Chest', 1, 4 * wave); turn('Head', 1, -3 * wave)
        bones['Hips'].location.z = (0.012 if anim == 'walk' else 0.035) * (1 - math.cos(phase * 2))
    elif anim == 'attack_anticipation':
        turn('Chest', 0, -16 * t); turn('Head', 0, 9 * t)
        turn('Arm_L', 0, -55 * t); turn('Arm_R', 0, -55 * t)
        turn('Leg_L', 0, 12 * t); turn('Leg_R', 0, -12 * t)
    elif anim == 'attack':
        power = [0, .4, 1, .8, .4, 0][i]
        turn('Chest', 0, -16 + 38 * power); turn('Head', 0, 9 - 15 * power)
        turn('Arm_L', 0, -55 + 120 * power); turn('Arm_R', 0, -55 + 120 * power)
        turn('Leg_L', 0, 12 + 15 * power); turn('Leg_R', 0, -12 - 15 * power)
    elif anim == 'steal_spirit':
        power = math.sin(math.pi * t)
        turn('Chest', 0, 18 * power); turn('Head', 1, 8 * power)
        turn('Arm_L', 0, 75 * power); turn('Arm_R', 0, 50 * power)
        turn('Arm_L', 1, -20 * power); turn('Arm_R', 1, 20 * power)
    elif anim == 'hurt':
        power = [0, 1, .65, 0][i]
        turn('Chest', 1, -20 * power); turn('Head', 1, 13 * power)
        turn('Arm_L', 0, -45 * power); turn('Arm_R', 0, -45 * power)
    elif anim == 'stunned':
        turn('Chest', 1, 12 * wave); turn('Head', 1, -20 * wave)
        turn('Arm_L', 0, 18); turn('Arm_R', 0, 18)
        turn('Leg_L', 0, 8 * wave); turn('Leg_R', 0, -8 * wave)
    elif anim == 'death':
        rig.rotation_euler[0] = math.radians(-65 * t)
        rig.location.y = -0.8 * t
        turn('Head', 1, 10 * t); turn('Arm_L', 0, -50 * t); turn('Arm_R', 0, -50 * t)
        turn('Leg_L', 0, 20 * t); turn('Leg_R', 0, -20 * t)
        rig.location.z = 0.2 * t

for anim, n in COUNTS.items():
    if os.environ.get('TUYUL_ANIM') and anim != os.environ['TUYUL_ANIM']:
        continue
    for i in range(n):
        target = OUT / f'tuyul_{anim}_{i + 1:02}.png'
        if target.exists():
            continue
        pose(anim, i, n)
        s.render.filepath = str(target)
        bpy.ops.render.render(write_still=True)
