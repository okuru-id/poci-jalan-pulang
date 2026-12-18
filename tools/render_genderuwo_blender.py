"""Render all 8 side-profile (3/4 right-facing) Genderuwo sprite sheets via Blender.

Run after tools/build_genderuwo_blender.py:
  blender -b --factory-startup art/genderuwo/Genderuwo.blend --python-exit-code 1 --python tools/render_genderuwo_blender.py
Outputs:
  assets/characters/enemies/genderuwo/enemy_genderuwo_side_{state}.png
"""

from dataclasses import dataclass
from math import cos, pi, radians, sin
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from mathutils import Matrix, Vector
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "assets" / "characters" / "enemies" / "genderuwo"
RENDER_SIZE = 512
CELL_SIZE = 256
ORTHO_SCALE = 2.86
CAM_Z = 1.17  # Z=0.0 maps to y = (1.17 + 1.43) / 2.86 * 256 = 232.7 px (matches SPRITE_GROUND_Y=233)


@dataclass(frozen=True)
class Pose:
    yaw: float = 54.0
    fall: float = 0.0
    crouch: float = 0.0
    hip_lean: float = 4.0
    chest_lean: float = 4.0
    twist: float = 0.0
    nod: float = 0.0
    # Arms: (swing_fwd_deg, flare_out_deg, elbow_fwd_deg)
    arm_l: tuple[float, float, float] = (8.0, 10.0, 16.0)
    arm_r: tuple[float, float, float] = (12.0, 10.0, 18.0)
    # Legs: (thigh_fwd_deg, knee_back_deg, foot_pitch_deg)
    leg_l: tuple[float, float, float] = (4.0, 6.0, -4.0)
    leg_r: tuple[float, float, float] = (-4.0, 6.0, 4.0)
    # Face expressions
    eye_l: float = 1.0
    eye_r: float = 1.0
    brow_angry: float = 0.0  # >0 fiercer scowl, <0 pained/startled
    jaw_drop: float = 0.0    # >0 open roar
    stun_phase: float = -1.0


def rot(deg, axis="X"):
    return Matrix.Rotation(radians(deg), 4, axis)


def around(m, origin):
    return Matrix.Translation(origin) @ m @ Matrix.Translation(-origin)


def gait(index, total, charging):
    phase = 2.0 * pi * index / total
    s = sin(phase)
    c = cos(phase)
    stride = 38.0 if charging else 24.0
    arm_sw = 48.0 if charging else 26.0
    knee_max = 36.0 if charging else 24.0
    bob = abs(s) * (0.045 if charging else 0.025)

    # Planted leg has less knee bend; swinging leg lifts knee & bends shin back
    knee_l = max(4.0, -s * knee_max + 8.0)
    knee_r = max(4.0, s * knee_max + 8.0)
    return Pose(
        yaw=56.0 if charging else 54.0,
        crouch=(0.06 if charging else 0.02) + bob,
        hip_lean=14.0 if charging else 5.0,
        chest_lean=(14.0 if charging else 5.0) + 2.5 * c,
        twist=s * (11.0 if charging else 6.0),
        nod=(-10.0 if charging else -2.0) + 3.0 * c,
        arm_l=(-s * arm_sw + (18.0 if charging else 8.0), 14.0 if charging else 10.0, 38.0 if charging else 18.0),
        arm_r=(s * arm_sw + (18.0 if charging else 8.0), 14.0 if charging else 10.0, 38.0 if charging else 18.0),
        leg_l=(s * stride, knee_l, -s * 12.0),
        leg_r=(-s * stride, knee_r, s * 12.0),
        eye_l=0.72 if charging else 0.96,
        eye_r=0.72 if charging else 0.96,
        brow_angry=1.0 if charging else 0.25,
        jaw_drop=0.45 if charging else 0.0,
    )


WINDUP = [
    Pose(crouch=0.02, hip_lean=2.0, chest_lean=2.0, nod=-2.0, arm_l=(18, 12, 22), arm_r=(18, 12, 22), brow_angry=0.4),
    Pose(crouch=0.07, hip_lean=-4.0, chest_lean=-6.0, nod=-8.0, arm_l=(55, 18, 35), arm_r=(55, 18, 35), brow_angry=0.7, jaw_drop=0.25),
    Pose(crouch=0.04, hip_lean=-8.0, chest_lean=-10.0, nod=-12.0, arm_l=(105, 22, 28), arm_r=(105, 22, 28), brow_angry=0.9, jaw_drop=0.55),
    Pose(crouch=0.00, hip_lean=-12.0, chest_lean=-13.0, nod=-16.0, arm_l=(138, 22, 20), arm_r=(138, 22, 20), brow_angry=1.0, jaw_drop=0.80),
    Pose(crouch=-0.02, hip_lean=-15.0, chest_lean=-16.0, nod=-19.0, arm_l=(156, 20, 14), arm_r=(156, 20, 14), brow_angry=1.0, jaw_drop=0.95),
    Pose(crouch=-0.03, hip_lean=-17.0, chest_lean=-18.0, nod=-22.0, arm_l=(164, 18, 12), arm_r=(164, 18, 12), brow_angry=1.1, jaw_drop=1.0),
]

SLAM = [
    WINDUP[-1],
    Pose(crouch=0.04, hip_lean=6.0, chest_lean=10.0, nod=-5.0, arm_l=(108, 16, 18), arm_r=(108, 16, 18), eye_l=0.85, eye_r=0.85, brow_angry=1.1, jaw_drop=0.9),
    Pose(crouch=0.14, hip_lean=24.0, chest_lean=26.0, nod=8.0, arm_l=(58, 12, 14), arm_r=(58, 12, 14), leg_l=(18, 28, -10), leg_r=(-14, 24, 10), eye_l=0.65, eye_r=0.65, brow_angry=1.2, jaw_drop=0.8),
    Pose(crouch=0.22, hip_lean=32.0, chest_lean=30.0, nod=14.0, arm_l=(38, 10, 8), arm_r=(38, 10, 8), leg_l=(24, 38, -14), leg_r=(-18, 32, 12), eye_l=0.50, eye_r=0.50, brow_angry=1.2, jaw_drop=0.5),
    Pose(crouch=0.20, hip_lean=28.0, chest_lean=26.0, nod=12.0, arm_l=(40, 10, 10), arm_r=(40, 10, 10), leg_l=(22, 34, -12), leg_r=(-16, 28, 10), eye_l=0.60, eye_r=0.60, brow_angry=1.0, jaw_drop=0.3),
    Pose(crouch=0.14, hip_lean=20.0, chest_lean=18.0, nod=8.0, arm_l=(34, 10, 14), arm_r=(34, 10, 14), leg_l=(14, 24, -8), leg_r=(-10, 20, 6), eye_l=0.78, eye_r=0.78, brow_angry=0.7, jaw_drop=0.1),
    Pose(crouch=0.07, hip_lean=10.0, chest_lean=10.0, nod=3.0, arm_l=(22, 10, 16), arm_r=(22, 10, 16), leg_l=(8, 14, -4), leg_r=(-6, 12, 4), eye_l=0.90, eye_r=0.90, brow_angry=0.4),
    Pose(crouch=0.02, hip_lean=5.0, chest_lean=5.0, nod=0.0, arm_l=(12, 10, 16), arm_r=(12, 10, 16), brow_angry=0.2),
]

ANIMATIONS = {
    "idle": (4, [
        Pose(crouch=c, chest_lean=4 + c * 40, nod=n, arm_l=(8 + c * 40, 10 + c * 30, 16),
             arm_r=(12 + c * 40, 10 + c * 30, 18), eye_l=e, eye_r=e, brow_angry=0.15)
        for c, n, e in [
            (0.00, 0.0, 1.0), (0.012, 1.5, 1.0), (0.025, 2.5, 1.0), (0.018, 1.0, 0.48),
            (0.005, 0.0, 0.08), (0.00, -1.0, 0.65), (0.010, -0.5, 1.0), (0.006, 0.0, 1.0),
        ]
    ]),
    "walk": (4, [gait(i, 8, False) for i in range(8)]),
    "charge": (4, [gait(i, 8, True) for i in range(8)]),
    "attack_anticipation": (3, WINDUP),
    "slam_attack": (4, SLAM),
    "hurt": (4, [
        Pose(crouch=0.04, hip_lean=-8, chest_lean=-10, nod=-10, arm_l=(-18, 22, 30), arm_r=(-14, 22, 30),
             leg_l=(10, 14, 0), leg_r=(-12, 14, 0), eye_l=0.45, eye_r=0.45, brow_angry=-0.8, jaw_drop=0.6),
        Pose(crouch=0.08, hip_lean=-16, chest_lean=-18, nod=-18, arm_l=(-30, 28, 42), arm_r=(-25, 28, 42),
             leg_l=(14, 22, 0), leg_r=(-18, 18, 0), eye_l=0.08, eye_r=0.08, brow_angry=-1.0, jaw_drop=0.8),
        Pose(crouch=0.06, hip_lean=-11, chest_lean=-12, nod=-12, arm_l=(-20, 22, 34), arm_r=(-16, 22, 34),
             leg_l=(10, 16, 0), leg_r=(-12, 14, 0), eye_l=0.35, eye_r=0.35, brow_angry=-0.7, jaw_drop=0.4),
        Pose(crouch=0.02, hip_lean=-3, chest_lean=-4, nod=-4, arm_l=(-4, 14, 22), arm_r=(0, 14, 22),
             eye_l=0.82, eye_r=0.82, brow_angry=-0.2),
    ]),
    "stunned": (3, [
        Pose(
            crouch=0.09 + 0.02 * cos(i * pi / 3),
            hip_lean=10.0,
            chest_lean=10.0 + 3.0 * cos(i * pi / 3),
            twist=7.0 * sin(i * pi / 3),
            nod=6.0 + 5.0 * sin(i * pi / 3),
            arm_l=(-6 + 8 * sin(i * pi / 3), 12, 24),
            arm_r=(-6 - 8 * sin(i * pi / 3), 12, 24),
            leg_l=(6, 18, 0),
            leg_r=(-6, 18, 0),
            eye_l=0.45 + 0.14 * cos(i * pi / 3),
            eye_r=0.58 - 0.14 * cos(i * pi / 3),
            brow_angry=-0.85,
            stun_phase=i * pi / 3,
        )
        for i in range(6)
    ]),
    "death": (5, [
        Pose(fall=f, crouch=c, hip_lean=hl, chest_lean=hl, nod=nd,
             arm_l=(al, 18 + f * 0.25, 22), arm_r=(ar, 18 + f * 0.25, 22),
             leg_l=(8, 12 + f * 0.2, 0), leg_r=(-8, 12 + f * 0.2, 0),
             eye_l=e, eye_r=e, brow_angry=-0.9, jaw_drop=0.4 if f < 30 else 0.1)
        for f, c, hl, nd, al, ar, e in [
            (0.0, 0.04, -6, -8, -12, -8, 0.65),
            (6.0, 0.08, -10, -10, -24, -18, 0.35),
            (15.0, 0.10, -4, 4, -18, -10, 0.10),
            (28.0, 0.10, 6, 10, 10, 16, 0.07),
            (46.0, 0.08, 10, 12, 28, 34, 0.07),
            (65.0, 0.06, 12, 14, 42, 46, 0.07),
            (82.0, 0.04, 10, 12, 50, 54, 0.07),
            (92.0, 0.02, 8, 10, 54, 58, 0.07),
            (88.0, 0.02, 8, 10, 52, 56, 0.07),
            (90.0, 0.02, 8, 10, 54, 58, 0.07),
        ]
    ]),
}


def setup_base_verts():
    objs = {}
    for name in ("Eye_L", "Eye_R", "Brow_L", "Brow_R", "Mouth"):
        o = bpy.data.objects[name]
        objs[name] = [v.co.copy() for v in o.data.vertices]
    return objs


def apply_face_expressions(base_verts, pose):
    for s, open_amt in (("L", pose.eye_l), ("R", pose.eye_r)):
        o = bpy.data.objects[f"Eye_{s}"]
        verts = base_verts[f"Eye_{s}"]
        ez = 1.448
        ey = -0.452
        scale_z = max(0.08, open_amt)
        for v, p in zip(o.data.vertices, verts):
            v.co = (p.x, ey + (p.y - ey) * (0.4 + 0.6 * scale_z), ez + (p.z - ez) * scale_z)
        o.data.update()

    for sx, s in ((1, "L"), (-1, "R")):
        o = bpy.data.objects[f"Brow_{s}"]
        verts = base_verts[f"Brow_{s}"]
        cx = sx * 0.155
        cz = 1.540
        tilt = radians(-sx * pose.brow_angry * 14.0)
        dz = -0.015 * pose.brow_angry
        ct, st = cos(tilt), sin(tilt)
        for v, p in zip(o.data.vertices, verts):
            dx, pz = p.x - cx, p.z - cz
            v.co = (cx + dx * ct - pz * st, p.y, cz + dx * st + pz * ct + dz)
        o.data.update()

    mouth = bpy.data.objects["Mouth"]
    for v, p in zip(mouth.data.vertices, base_verts["Mouth"]):
        # Open roar lowers lip/chin slit slightly while tusks rise slightly
        if p.z < 1.275:
            z_off = -0.028 * pose.jaw_drop if p.z < 1.25 else 0.010 * pose.jaw_drop
            v.co = (p.x * (1.0 + 0.08 * pose.jaw_drop), p.y, p.z + z_off)
        else:
            v.co = (p.x, p.y, p.z + 0.008 * pose.jaw_drop)
    mouth.data.update()


def apply_pose(rig, base_verts, pose):
    apply_face_expressions(base_verts, pose)
    bones = rig.pose.bones

    def joint(name):
        return bones[name].bone.head_local.copy()

    def set_bone(name, m):
        b = bones[name]
        b.matrix = m @ b.bone.matrix_local
        bpy.context.view_layer.update()

    # Reset all bones first
    for b in bones:
        b.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()

    yaw_m = rot(pose.yaw, "Z")
    fall_m = yaw_m @ around(rot(pose.fall, "X"), Vector((0, 0, 0.25)))
    set_bone("root", fall_m)

    hip_p = joint("hips")
    hip_m = fall_m @ Matrix.Translation((0, 0, -pose.crouch)) @ around(rot(pose.hip_lean, "X"), hip_p)
    set_bone("hips", hip_m)

    spine_p = joint("spine")
    spine_m = hip_m @ around(rot(pose.chest_lean, "X") @ rot(pose.twist, "Z"), spine_p)
    set_bone("spine", spine_m)

    head_p = joint("head")
    head_m = spine_m @ around(rot(pose.nod, "X") @ rot(-pose.twist * 0.5, "Z"), head_p)
    set_bone("head", head_m)

    for sx, s, (sw, fl, el), (th_f, kn_b, ft_p) in (
        (1, "L", pose.arm_l, pose.leg_l),
        (-1, "R", pose.arm_r, pose.leg_r),
    ):
        ua_p = joint(f"upper_arm.{s}")
        ua_m = spine_m @ around(rot(-sw, "X") @ rot(-sx * fl, "Y"), ua_p)
        set_bone(f"upper_arm.{s}", ua_m)

        fa_p = joint(f"forearm.{s}")
        fa_m = ua_m @ around(rot(-el, "X"), fa_p)
        set_bone(f"forearm.{s}", fa_m)

        th_p = joint(f"thigh.{s}")
        th_m = hip_m @ around(rot(-th_f, "X"), th_p)
        set_bone(f"thigh.{s}", th_m)

        sh_p = joint(f"shin.{s}")
        sh_m = th_m @ around(rot(kn_b, "X"), sh_p)
        set_bone(f"shin.{s}", sh_m)

        ft_p_pt = joint(f"foot.{s}")
        ft_m = sh_m @ around(rot(ft_p, "X"), ft_p_pt)
        set_bone(f"foot.{s}", ft_m)

    # Auto-ground: compute lowest evaluated vertex of character meshes (excluding StunStars)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    min_z = 999.0
    for obj in bpy.data.objects:
        if obj.type != "MESH" or obj.name.startswith("StunStar") or obj.hide_render:
            continue
        ev = obj.evaluated_get(deps)
        mesh = ev.to_mesh()
        mw = ev.matrix_world
        for v in mesh.vertices:
            wz = (mw @ v.co).z
            if wz < min_z:
                min_z = wz
        ev.to_mesh_clear()

    if pose.fall != 0.0:
        rig.location.x = -0.72 * sin(radians(pose.fall))
    if min_z < 900.0:
        rig.location.z = -min_z
    if pose.fall != 0.0 or min_z < 900.0:
        bpy.context.view_layer.update()

    # Stun stars orbit above head (after rig grounding)
    for idx in range(3):
        star = bpy.data.objects[f"StunStar_{idx}"]
        if pose.stun_phase >= 0.0:
            star.hide_render = False
            ang = pose.stun_phase + idx * 2.0 * pi / 3.0
            head_top = rig.matrix_world @ head_m @ Vector((0.36 * cos(ang), 0.36 * sin(ang), 2.15 + 0.05 * sin(ang * 2.0)))
            star.matrix_world = Matrix.Translation(head_top) @ rot(ang * 57.3, "Z")
        else:
            star.hide_render = True


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE" if bpy.app.version >= (5, 0) else "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = 16
    scene.render.resolution_x = scene.render.resolution_y = RENDER_SIZE
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.use_persistent_data = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"

    cam = bpy.data.objects["Sprite"]
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = ORTHO_SCALE
    cam.location = (0.0, -6.5, CAM_Z)
    cam.rotation_euler = (pi / 2.0, 0.0, 0.0)
    scene.camera = cam

    rig = bpy.data.objects["GenderuwoRig"]
    base_verts = setup_base_verts()

    states_filter = {s.strip() for s in os.environ.get("GENDERUWO_STATES", "").split(",") if s.strip()}
    with TemporaryDirectory(prefix="genderuwo-anim-") as tmp:
        tmp_dir = Path(tmp)
        for state, (cols, poses) in ANIMATIONS.items():
            if states_filter and state not in states_filter:
                continue
            rows = (len(poses) + cols - 1) // cols
            sheet = Image.new("RGBA", (CELL_SIZE * cols, CELL_SIZE * rows))
            for idx, pose in enumerate(poses):
                rig.location = (0.0, 0.0, 0.0)
                apply_pose(rig, base_verts, pose)
                frame_path = tmp_dir / f"{state}_{idx:02d}.png"
                scene.render.filepath = str(frame_path)
                bpy.ops.render.render(write_still=True)
                with Image.open(frame_path) as raw:
                    tile = raw.convert("RGBA").resize((CELL_SIZE, CELL_SIZE), Image.Resampling.LANCZOS)
                bbox = tile.getchannel("A").getbbox()
                if not bbox or min(bbox[:2]) < 2 or max(bbox[2:]) > CELL_SIZE - 2:
                    raise RuntimeError(f"Frame margin tight/clipped on {state} #{idx}: {bbox}")
                sheet.paste(tile, ((idx % cols) * CELL_SIZE, (idx // cols) * CELL_SIZE))
            out_path = OUT_DIR / f"enemy_genderuwo_side_{state}.png"
            sheet.save(out_path, optimize=True)
            print(f"SAVED {out_path.name} ({len(poses)} frames, {sheet.size})", flush=True)


if __name__ == "__main__":
    main()
