"""Build the redesigned 3D chibi Genderuwo model and rig in Blender.

Combines the stout, rounded chibi proportions and Javanese batik folklore motifs
of the original concept sheet with Poci's smooth 3D EEVEE AgX aesthetic.

Run:
  blender -b --factory-startup --python-exit-code 1 --python tools/build_genderuwo_blender.py
Outputs:
  art/genderuwo/Genderuwo.blend
  art/genderuwo/{genderuwo,genderuwo_side,genderuwo_back}.png
  assets/characters/enemies/genderuwo/models/char_genderuwo.{obj,mtl}
"""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "art" / "genderuwo"
OBJ = ROOT / "assets" / "characters" / "enemies" / "genderuwo" / "models" / "char_genderuwo.obj"
SIDES = ((1, "L"), (-1, "R"))
RAD = math.radians


def linear_color(hex_color):
    ch = [int(hex_color[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in ch) + (1.0,)


def mix_col(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(ca + (cb - ca) * t for ca, cb in zip(a, b))


def material(name, hex_color, roughness=0.76, painted=False, emission=0.0, spec=0.26):
    mat = bpy.data.materials.new(name)
    col = linear_color(hex_color)
    mat.diffuse_color = col
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular IOR Level"].default_value = spec
    if painted:
        vc = mat.node_tree.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "Paint"
        mat.node_tree.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
    if emission > 0.0:
        bsdf.inputs["Emission Color"].default_value = col
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def make_materials():
    return {
        "fur": material("Fur", "4A3951", roughness=0.84, painted=True, spec=0.18),
        "fur_dark": material("Fur Dark", "322539", roughness=0.88, spec=0.15),
        "fur_light": material("Fur Light", "5F4A65", roughness=0.82, spec=0.20),
        "skin": material("Face Skin", "A68592", roughness=0.68, painted=True, spec=0.22),
        "paw": material("Paw Skin", "9B7A88", roughness=0.70, spec=0.22),
        "nose": material("Nose", "6B4A5D", roughness=0.52, spec=0.35),
        "brow": material("Brow", "2A1E33", roughness=0.85, spec=0.15),
        "eye_socket": material("Eye Socket", "22182B", roughness=0.65, spec=0.15),
        "iris": material("Amber Iris", "FFB938", roughness=0.22, painted=True, emission=0.32, spec=0.65),
        "pupil": material("Pupil", "191124", roughness=0.18, spec=0.70),
        "spec": material("Eye Spec", "FFFFFF", roughness=0.08, emission=1.15, spec=0.90),
        "mouth": material("Mouth Interior", "331D2D", roughness=0.72, spec=0.12),
        "lip": material("Lower Lip", "8B6878", roughness=0.68, spec=0.20),
        "horn": material("Horn Ivory", "F3E4C2", roughness=0.48, painted=True, spec=0.35),
        "claw": material("Claw Ivory", "F1E2BF", roughness=0.46, spec=0.35),
        "batik": material("Batik Cloth", "8F5436", roughness=0.82, painted=True, spec=0.14),
        "batik_sash": material("Batik Sash", "C78B46", roughness=0.76, painted=True, spec=0.18),
        "star": material("Stun Star", "FFE678", roughness=0.25, emission=0.85, spec=0.50),
    }


def mesh_object(name, verts, faces, mat, paint=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    mesh.materials.append(mat)
    for poly in mesh.polygons:
        poly.use_smooth = True
    if paint is not None:
        colors = mesh.color_attributes.new(name="Paint", type="FLOAT_COLOR", domain="POINT")
        for item, color in zip(colors.data, paint):
            item.color = color
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def catmull(p0, p1, p2, p3, t):
    return 0.5 * (
        2 * p1
        + (p2 - p0) * t
        + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
        + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t
    )


def sample_rows(rows, steps, cyclic=False):
    pts = [Vector(r) for r in rows]
    padded = ([pts[-1]] + pts + pts[:2]) if cyclic else ([pts[0]] + pts + [pts[-1]])
    out = [
        catmull(*padded[i:i + 4], j / steps)
        for i in range(len(padded) - 3)
        for j in range(steps)
    ]
    return out if cyclic else out + [pts[-1]]


def ring_faces(row_count, sides, caps=True):
    faces = [
        (i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j)
        for i in range(row_count - 1)
        for j in range(sides)
    ]
    if caps:
        last = (row_count - 1) * sides
        faces.extend((tuple(reversed(range(sides))), tuple(range(last, last + sides))))
    return faces


def profile_at(profile, z):
    for i, high in enumerate(profile[1:]):
        low = profile[i]
        if z <= high[0]:
            prev_r = profile[max(0, i - 1)]
            next_r = profile[min(i + 2, len(profile) - 1)]
            step = high[0] - low[0]
            t = max(0.0, (z - low[0]) / step)
            a, b = Vector(low[1:]), Vector(high[1:])
            da = (b - Vector(prev_r[1:])) * (step / (high[0] - prev_r[0]))
            db = (Vector(next_r[1:]) - a) * (step / (next_r[0] - low[0]))
            return (1 - t) ** 2 * ((1 + 2 * t) * a + t * da) + t ** 2 * ((3 - 2 * t) * b + (t - 1) * db)
    return Vector(profile[-1][1:])


def loft(name, profile, mat, *, sides=48, subs=5, paint=None, front_pow=1.0):
    verts = []
    heights = [
        low[0] + (high[0] - low[0]) * j / subs
        for low, high in zip(profile, profile[1:])
        for j in range(subs)
    ] + [profile[-1][0]]
    for z in heights:
        width, front, back = profile_at(profile, z)
        mid = 0.5 * (front + back)
        for j in range(sides):
            theta = math.tau * j / sides
            sin_a = math.sin(theta)
            if front_pow != 1.0 and sin_a < 0.0:
                sin_a = -((-sin_a) ** front_pow)
            verts.append((width * math.cos(theta), mid + (back - mid) * sin_a, z))
    colors = [paint(*v) for v in verts] if paint else None
    return mesh_object(name, verts, ring_faces(len(heights), sides), mat, colors)


def sweep(name, rows, mat, *, sides=14, steps=5, reference=(0, 1, 0), cyclic=False, paint=None):
    positions = sample_rows([r[:3] for r in rows], steps, cyclic)
    radii = sample_rows([r[3:] for r in rows], steps, cyclic)
    verts = []
    count = len(positions)
    ref = Vector(reference)
    for i, (pos, rad) in enumerate(zip(positions, radii)):
        before = positions[(i - 1) % count if cyclic else max(0, i - 1)]
        after = positions[(i + 1) % count if cyclic else min(count - 1, i + 1)]
        tangent = (after - before).normalized()
        side = ref.cross(tangent)
        if side.length < 1e-4:
            side = Vector((1, 0, 0)).cross(tangent)
        side.normalize()
        up = tangent.cross(side).normalized()
        for j in range(sides):
            theta = math.tau * j / sides
            verts.append(
                pos + side * (max(0.001, rad.x) * math.cos(theta)) + up * (max(0.001, rad.y) * math.sin(theta))
            )
    faces = ring_faces(count, sides, caps=not cyclic)
    if cyclic:
        last = (count - 1) * sides
        faces.extend((last + j, last + (j + 1) % sides, (j + 1) % sides, j) for j in range(sides))
    colors = [paint(*v) for v in verts] if paint else None
    return mesh_object(name, verts, faces, mat, colors)


def uv_ball(name, loc, scale, mat, rot=(0, 0, 0), segs=28, rings=16, paint=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=1.0, location=(0, 0, 0))
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    obj.location = loc
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
    obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    if paint is not None:
        colors = obj.data.color_attributes.new(name="Paint", type="FLOAT_COLOR", domain="POINT")
        for v, item in zip(obj.data.vertices, colors.data):
            item.color = paint(*v.co)
    return obj


def fur_tuft(name, base, tip, r_base, mat, sides=12, bend=(0, 0, 0), flat=(1.0, 0.72), paint=None):
    b = Vector(base)
    t = Vector(tip)
    mid = b.lerp(t, 0.52) + Vector(bend)
    rows = [
        (b.x, b.y, b.z, r_base * flat[0], r_base * flat[1]),
        (mid.x, mid.y, mid.z, r_base * 0.68 * flat[0], r_base * 0.62 * flat[1]),
        (t.x, t.y, t.z, 0.005, 0.004),
    ]
    ref = (1, 0, 0) if abs((t - b).normalized().y) > 0.85 else (0, 1, 0)
    return sweep(name, rows, mat, sides=sides, steps=5, reference=ref, paint=paint)


def join_objects(objs, name):
    if len(objs) == 1:
        objs[0].name = name
        return objs[0]
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    joined = bpy.context.object
    joined.name = name
    return joined


def fur_painter(x, y, z):
    base = linear_color("4D3B55")
    dark = linear_color("35273D")
    light = linear_color("6B5472")
    front_w = max(0.0, min(1.0, (-y + 0.16) / 0.55))
    top_w = max(0.0, min(1.0, (z - 0.55) / 1.25))
    col = mix_col(dark, base, 0.45 + 0.55 * top_w)
    col = mix_col(col, light, 0.46 * front_w * (0.4 + 0.6 * top_w))
    return col


def build_torso(mats):
    # Heavy barrel torso + pot belly + broad rounded shoulders
    TORSO_PROF = (
        (0.42, 0.02, -0.02, 0.02),
        (0.46, 0.37, -0.27, 0.25),
        (0.58, 0.45, -0.37, 0.33),
        (0.74, 0.48, -0.41, 0.36),
        (0.92, 0.47, -0.38, 0.35),
        (1.06, 0.44, -0.32, 0.34),
        (1.16, 0.35, -0.22, 0.28),
        (1.22, 0.02, -0.02, 0.02),
    )
    parts = [loft("TorsoCore", TORSO_PROF, mats["fur"], sides=48, subs=5, paint=fur_painter, front_pow=0.90)]
    # Swept chest fur V-ruff under chin
    parts.append(uv_ball("ChestRuff", (0, -0.32, 1.07), (0.27, 0.13, 0.13), mats["fur"], paint=fur_painter))
    for sx in (-1, 1):
        parts.append(fur_tuft(
            f"ChestTuft_{sx}", (sx * 0.11, -0.35, 1.06), (sx * 0.14, -0.39, 0.90),
            0.09, mats["fur"], bend=(0, -0.03, 0), paint=fur_painter
        ))
    parts.append(fur_tuft(
        "ChestTuft_C", (0.0, -0.38, 1.05), (0.0, -0.41, 0.86),
        0.105, mats["fur"], bend=(0, -0.04, 0), paint=fur_painter
    ))
    # Broad swept shoulder/nape fur mantle (flowing downward, not spiky porcupine pins)
    for i, (b, t, r, bend) in enumerate([
        ((0.0, 0.28, 1.16), (0.0, 0.42, 0.95), 0.17, (0, 0.06, 0)),
        ((0.0, 0.30, 0.98), (0.0, 0.41, 0.78), 0.15, (0, 0.05, 0)),
        ((0.26, 0.20, 1.12), (0.38, 0.32, 0.90), 0.14, (0.03, 0.04, 0)),
        ((-0.26, 0.20, 1.12), (-0.38, 0.32, 0.90), 0.14, (-0.03, 0.04, 0)),
    ]):
        parts.append(fur_tuft(f"BackLock_{i}", b, t, r, mats["fur"], bend=bend, flat=(1.1, 0.65), paint=fur_painter))
    return join_objects(parts, "Torso")


def build_batik_skirt(mats):
    cloth_base = linear_color("8E5132")
    cloth_dark = linear_color("592E1C")
    gold = linear_color("E4AA54")
    gold_hi = linear_color("F8D58A")

    # Sculpted flaring wrap skirt with crisp jagged hem & higher resolution for sharp batik bands
    rows, sides = 24, 64
    verts = []
    paint = []
    for i in range(rows):
        v = i / (rows - 1)
        z_top = 0.73 - 0.02 * v
        for j in range(sides):
            theta = math.tau * j / sides
            ca, sa = math.cos(theta), math.sin(theta)
            zig = 0.048 * abs(math.sin(theta * 4.0))
            z_bot = 0.42 + zig
            z = z_top * (1.0 - v) + z_bot * v
            rx = 0.465 + 0.075 * v
            ry_f = 0.425 + 0.068 * v
            ry_b = 0.365 + 0.068 * v
            ry = ry_f if sa < 0 else ry_b
            ripple = 0.014 * math.sin(theta * 6.0) * v
            x = (rx + ripple) * ca
            y = (ry + ripple) * sa
            verts.append((x, y, z))

            # Crisp diagonal parang batik bands + golden border
            diag = abs(((theta * 2.0 + v * 2.6) % 1.0) - 0.5) * 2.0
            c = mix_col(cloth_base, cloth_dark, 0.35 if v < 0.22 else 0.0)
            if v > 0.87:
                c = gold_hi
            elif v > 0.80 or diag < 0.19:
                c = gold
            elif abs(diag - 0.45) < 0.07 and math.sin(theta * 14.0) > 0.2:
                c = cloth_dark
            paint.append(c)

    skirt = mesh_object("BatikSkirtMesh", verts, ring_faces(rows, sides, caps=False), mats["batik"], paint)
    mod = skirt.modifiers.new("Thick", "SOLIDIFY")
    mod.thickness = 0.026
    mod.offset = 0.5
    bpy.context.view_layer.objects.active = skirt
    bpy.ops.object.modifier_apply(modifier=mod.name)

    # Dark leather waistband with golden center trim so the sash knot pops cleanly
    belt_rows = []
    for j in range(40):
        theta = math.tau * j / 40
        ca, sa = math.cos(theta), math.sin(theta)
        rx, ry = 0.472, (0.432 if sa < 0 else 0.372)
        belt_rows.append((rx * ca, ry * sa, 0.728 - 0.025 * (-sa), 0.048, 0.044))
    belt = sweep(
        "BatikBelt", belt_rows, mats["batik_sash"], sides=12, steps=2, cyclic=True,
        paint=lambda x, y, z: gold if abs(z - 0.715) < 0.012 else cloth_dark,
    )

    knot = uv_ball("BatikKnot", (0, -0.452, 0.70), (0.095, 0.068, 0.078), mats["batik_sash"],
                   paint=lambda x, y, z: mix_col(cloth_base, gold_hi, 0.65))

    flaps = []
    for sx, tilt, length in ((-1, -0.09, 0.32), (1, 0.11, 0.29)):
        f_verts = [
            (sx * 0.01, -0.460, 0.69),
            (sx * 0.09, -0.450, 0.68),
            (sx * 0.13 + tilt * 0.35, -0.475, 0.68 - length * 0.72),
            (sx * 0.05 + tilt * 0.35, -0.486, 0.68 - length),
            (sx * 0.00 + tilt * 0.25, -0.475, 0.68 - length * 0.75),
        ]
        f_faces = [(0, 1, 2, 3), (0, 3, 4)]
        f_paint = [gold_hi if idx in (2, 3) else mix_col(cloth_base, gold, 0.45) for idx in range(5)]
        fl = mesh_object(f"BatikFlap_{sx}", f_verts, f_faces, mats["batik"], f_paint)
        m = fl.modifiers.new("Thick", "SOLIDIFY")
        m.thickness = 0.024
        m.offset = 0.0
        bpy.context.view_layer.objects.active = fl
        bpy.ops.object.modifier_apply(modifier=m.name)
        flaps.append(fl)

    return join_objects([skirt, belt, knot] + flaps, "BatikSkirt")


def build_head_and_face(mats):
    # Big round chibi head & flowing shaggy mane (no spiky porcupine pins)
    HEAD_PROF = (
        (1.06, 0.02, -0.02, 0.02),
        (1.12, 0.43, -0.32, 0.31),
        (1.24, 0.52, -0.38, 0.40),
        (1.40, 0.55, -0.39, 0.44),
        (1.56, 0.52, -0.37, 0.43),
        (1.70, 0.42, -0.31, 0.36),
        (1.80, 0.27, -0.18, 0.23),
        (1.85, 0.02, -0.02, 0.02),
    )
    mane_parts = [loft("HeadBase", HEAD_PROF, mats["fur"], sides=48, subs=5, paint=fur_painter)]

    # Soft swept fur locks framing the silhouette (swept upward/back at crown, downward at cheeks/nape)
    tuft_specs = [
        # Crown locks swept slightly backward
        ((0.0, -0.08, 1.78), (0.0, 0.06, 1.97), 0.14, (0, -0.03, 0.03)),
        ((-0.14, -0.02, 1.75), (-0.21, 0.10, 1.90), 0.12, (0, -0.02, 0.03)),
        ((0.14, -0.02, 1.75), (0.21, 0.10, 1.90), 0.12, (0, -0.02, 0.03)),
        # Layered nape/back mane flowing downward
        ((0.0, 0.34, 1.66), (0.0, 0.51, 1.50), 0.17, (0, 0.06, 0.02)),
        ((0.0, 0.38, 1.48), (0.0, 0.54, 1.28), 0.18, (0, 0.06, 0.0)),
        ((0.0, 0.34, 1.28), (0.0, 0.48, 1.09), 0.16, (0, 0.05, 0.0)),
    ]
    for sx in (-1, 1):
        tuft_specs.extend([
            # Cheek / temple locks sweeping outward & down like shaggy sideburns
            ((sx * 0.42, 0.06, 1.55), (sx * 0.61, 0.14, 1.45), 0.13, (sx * 0.03, 0.02, 0.02)),
            ((sx * 0.46, -0.02, 1.38), (sx * 0.64, 0.08, 1.24), 0.14, (sx * 0.03, 0.02, 0.01)),
            ((sx * 0.42, -0.10, 1.22), (sx * 0.56, -0.02, 1.06), 0.13, (sx * 0.02, 0.02, 0.0)),
            ((sx * 0.30, -0.18, 1.13), (sx * 0.40, -0.18, 0.99), 0.11, (0, -0.01, 0.0)),
            # Back-side flowing hair locks
            ((sx * 0.28, 0.26, 1.60), (sx * 0.42, 0.43, 1.42), 0.14, (sx * 0.02, 0.04, 0.02)),
            ((sx * 0.30, 0.28, 1.36), (sx * 0.44, 0.44, 1.17), 0.15, (sx * 0.02, 0.04, 0.0)),
        ])
    for idx, (b, t, r, bend) in enumerate(tuft_specs):
        mane_parts.append(fur_tuft(f"ManeTuft_{idx}", b, t, r, mats["fur"], bend=bend, flat=(1.05, 0.72), paint=fur_painter))

    # Swept-back pointed beast ears
    for sx, s in SIDES:
        mane_parts.append(fur_tuft(
            f"EarOuter_{s}", (sx * 0.40, 0.00, 1.54), (sx * 0.64, 0.18, 1.64),
            0.105, mats["fur"], bend=(0, 0.01, 0.04), flat=(1.0, 0.65), paint=fur_painter
        ))
        mane_parts.append(uv_ball(
            f"EarInner_{s}", (sx * 0.48, 0.015, 1.56), (0.085, 0.032, 0.050),
            mats["paw"], rot=(RAD(8), RAD(-sx * 18), RAD(sx * 32))
        ))

    head_mane = join_objects(mane_parts, "HeadMane")

    def face_paint(x, y, z):
        skin = linear_color("AA8895")
        shadow = linear_color("8C6B79")
        blush = linear_color("E07A87")
        cheek_dist = math.hypot((abs(x) - 0.225) / 0.088, (z - 1.305) / 0.055)
        b_w = max(0.0, 1.0 - cheek_dist * cheek_dist) * 0.76
        low_w = max(0.0, min(1.0, (1.28 - z) / 0.16)) * 0.35
        col = mix_col(skin, shadow, low_w)
        return mix_col(col, blush, b_w)

    face_parts = [
        uv_ball("FaceMask", (0, -0.30, 1.37), (0.355, 0.22, 0.275), mats["skin"], segs=36, rings=20, paint=face_paint),
        uv_ball("ChinPad", (0, -0.355, 1.22), (0.285, 0.18, 0.13), mats["skin"], segs=28, rings=14, paint=face_paint),
        uv_ball("ForeheadMask", (0, -0.295, 1.52), (0.285, 0.18, 0.145), mats["skin"], segs=28, rings=14, paint=face_paint),
    ]
    face_parts.append(uv_ball("Nose", (0, -0.525, 1.355), (0.095, 0.052, 0.050), mats["nose"]))
    for sx, s in SIDES:
        face_parts.append(uv_ball(f"Nostril_{s}", (sx * 0.044, -0.558, 1.342), (0.023, 0.017, 0.017), mats["eye_socket"]))
    face = join_objects(face_parts, "Face")

    def horn_paint(x, y, z):
        return mix_col(linear_color("C7A477"), linear_color("F7ECCE"), max(0.0, min(1.0, (z - 1.66) / 0.34)))

    horn_parts = []
    for sx, s in SIDES:
        horn_parts.append(sweep(
            f"Horn_{s}",
            [
                (sx * 0.25, -0.06, 1.68, 0.092, 0.092),
                (sx * 0.34, -0.03, 1.82, 0.070, 0.070),
                (sx * 0.36, -0.01, 1.97, 0.043, 0.043),
                (sx * 0.29, -0.02, 2.09, 0.012, 0.012),
            ],
            mats["horn"], sides=16, steps=5, reference=(0, 1, 0), paint=horn_paint,
        ))
    horns = join_objects(horn_parts, "Horns")

    # Grumpy scowling mouth + larger curved ivory tusks
    mouth_parts = [
        sweep(
            "MouthSlit",
            [
                (-0.175, -0.452, 1.235, 0.016, 0.016),
                (-0.085, -0.495, 1.262, 0.018, 0.018),
                (0.00, -0.506, 1.268, 0.019, 0.019),
                (0.085, -0.495, 1.262, 0.018, 0.018),
                (0.175, -0.452, 1.235, 0.016, 0.016),
            ],
            mats["mouth"], sides=10, steps=4, reference=(0, 0, 1),
        ),
        uv_ball("LowerLip", (0, -0.486, 1.222), (0.145, 0.04, 0.03), mats["lip"]),
    ]
    for sx, s in SIDES:
        mouth_parts.append(sweep(
            f"Tusk_{s}",
            [
                (sx * 0.142, -0.472, 1.238, 0.040, 0.038),
                (sx * 0.156, -0.498, 1.305, 0.027, 0.027),
                (sx * 0.138, -0.496, 1.365, 0.007, 0.007),
            ],
            mats["claw"], sides=12, steps=4, reference=(0, 1, 0),
        ))
    mouth = join_objects(mouth_parts, "Mouth")

    # Larger expressive glossy amber eyes + angled grumpy monster brows
    eye_objs = {}
    brow_objs = {}
    for sx, s in SIDES:
        ex, ey, ez = sx * 0.158, -0.452, 1.448
        socket = uv_ball(f"Socket_{s}", (ex, ey + 0.012, ez), (0.106, 0.050, 0.098), mats["eye_socket"],
                         rot=(0, RAD(-sx * 10), RAD(sx * 16)))
        iris = uv_ball(
            f"Iris_{s}", (ex, ey - 0.005, ez), (0.088, 0.044, 0.084), mats["iris"],
            rot=(0, RAD(-sx * 10), RAD(sx * 16)),
            paint=lambda x, y, z, _ez=ez: mix_col(linear_color("E4861C"), linear_color("FFE36B"), max(0.0, min(1.0, (_ez - z + 0.055) / 0.11))),
        )
        pupil = uv_ball(f"Pupil_{s}", (ex + sx * 0.006, ey - 0.034, ez), (0.048, 0.024, 0.055), mats["pupil"],
                        rot=(0, 0, RAD(sx * 14)))
        spec1 = uv_ball(f"SpecA_{s}", (ex - sx * 0.020, ey - 0.052, ez + 0.025), (0.019, 0.010, 0.019), mats["spec"])
        spec2 = uv_ball(f"SpecB_{s}", (ex + sx * 0.022, ey - 0.050, ez - 0.022), (0.010, 0.008, 0.010), mats["spec"])
        eye_objs[s] = join_objects([socket, iris, pupil, spec1, spec2], f"Eye_{s}")

        brow_objs[s] = sweep(
            f"Brow_{s}",
            [
                (sx * 0.035, -0.495, 1.505, 0.030, 0.028),
                (sx * 0.155, -0.492, 1.545, 0.040, 0.034),
                (sx * 0.275, -0.432, 1.568, 0.032, 0.026),
            ],
            mats["brow"], sides=12, steps=4, reference=(0, 0, 1),
        )

    return head_mane, face, horns, mouth, eye_objs, brow_objs


def build_limbs(mats):
    arms = {}
    legs = {}
    for sx, s in SIDES:
        # Smooth continuous swept Upper Arm + soft shoulder mantle fur (with rounded elbow overlap)
        up = join_objects([
            sweep(
                f"UpperArmSweep_{s}",
                [
                    (sx * 0.42, -0.02, 1.02, 0.165, 0.165),
                    (sx * 0.50, -0.03, 0.85, 0.150, 0.155),
                    (sx * 0.55, -0.05, 0.67, 0.140, 0.145),
                ],
                mats["fur"], sides=20, steps=5, reference=(0, 1, 0), paint=fur_painter,
            ),
            fur_tuft(
                f"ShoulderLock_{s}", (sx * 0.46, 0.00, 1.05), (sx * 0.62, 0.04, 0.88),
                0.105, mats["fur"], bend=(sx * 0.03, 0, 0), paint=fur_painter
            ),
        ], f"UpperArm_{s}")

        # Smooth continuous swept Forearm + Elbow sphere cap + Chunky Curved Paw
        fa_parts = [
            uv_ball(f"ElbowCap_{s}", (sx * 0.55, -0.05, 0.70), (0.144, 0.148, 0.144), mats["fur"], paint=fur_painter),
            sweep(
                f"ForearmSweep_{s}",
                [
                    (sx * 0.55, -0.05, 0.71, 0.146, 0.150),
                    (sx * 0.56, -0.09, 0.56, 0.162, 0.168),
                    (sx * 0.54, -0.14, 0.41, 0.135, 0.140),
                ],
                mats["fur"], sides=20, steps=5, reference=(0, 1, 0), paint=fur_painter,
            ),
            fur_tuft(
                f"ElbowLock_{s}", (sx * 0.58, 0.03, 0.68), (sx * 0.66, 0.13, 0.53),
                0.088, mats["fur"], bend=(sx * 0.02, 0.02, 0), paint=fur_painter
            ),
            uv_ball(f"Palm_{s}", (sx * 0.53, -0.15, 0.34), (0.125, 0.135, 0.100), mats["paw"]),
        ]
        # Curled monster fingers + forward/inward-curving ivory claws
        for k, off in enumerate((-0.072, 0.0, 0.072)):
            fx = sx * 0.53 + off
            fa_parts.append(sweep(
                f"Finger_{s}{k}",
                [(fx, -0.21, 0.32, 0.042, 0.042), (fx, -0.24, 0.25, 0.035, 0.035)],
                mats["paw"], sides=10, steps=3,
            ))
            fa_parts.append(fur_tuft(
                f"HandClaw_{s}{k}", (fx, -0.23, 0.25), (fx * 0.99, -0.16, 0.20), 0.022, mats["claw"], sides=8,
                bend=(0, -0.025, -0.01)
            ))
        tx = sx * 0.53 - sx * 0.10
        fa_parts.append(sweep(
            f"Thumb_{s}",
            [(tx, -0.16, 0.34, 0.038, 0.038), (tx - sx * 0.03, -0.21, 0.27, 0.030, 0.030)],
            mats["paw"], sides=10, steps=3,
        ))
        fa_parts.append(fur_tuft(
            f"ThumbClaw_{s}", (tx - sx * 0.03, -0.21, 0.27), (tx - sx * 0.01, -0.17, 0.23), 0.018, mats["claw"], sides=8
        ))
        forearm = join_objects(fa_parts, f"Forearm_{s}")
        arms[s] = (up, forearm)

        # Smooth stout tapered legs + knee overlap cap + clawed feet resting at Z=0
        thigh = sweep(
            f"Thigh_{s}",
            [
                (sx * 0.22, 0.0, 0.50, 0.165, 0.165),
                (sx * 0.22, 0.0, 0.36, 0.155, 0.155),
                (sx * 0.22, 0.0, 0.23, 0.142, 0.142),
            ],
            mats["fur"], sides=18, steps=4, reference=(0, 1, 0), paint=fur_painter,
        )
        shin = join_objects([
            uv_ball(f"KneeCap_{s}", (sx * 0.22, 0.0, 0.25), (0.143, 0.143, 0.140), mats["fur"], paint=fur_painter),
            sweep(
                f"Shin_{s}",
                [
                    (sx * 0.22, 0.0, 0.26, 0.145, 0.145),
                    (sx * 0.22, 0.0, 0.13, 0.135, 0.135),
                ],
                mats["fur"], sides=18, steps=4, reference=(0, 1, 0), paint=fur_painter,
            ),
            fur_tuft(f"AnkleTuft_{s}", (sx * 0.22, 0.08, 0.20), (sx * 0.23, 0.18, 0.11), 0.075, mats["fur"], paint=fur_painter),
        ], f"Shin_{s}")
        foot_parts = [
            uv_ball(f"FootPad_{s}", (sx * 0.22, -0.05, 0.068), (0.145, 0.175, 0.068), mats["paw"]),
        ]
        for k, off in enumerate((-0.078, 0.0, 0.078)):
            fx = sx * 0.22 + off
            foot_parts.append(uv_ball(f"Toe_{s}{k}", (fx, -0.18, 0.052), (0.045, 0.062, 0.045), mats["paw"]))
            foot_parts.append(fur_tuft(
                f"ToeClaw_{s}{k}", (fx, -0.22, 0.048), (fx, -0.31, 0.024), 0.026, mats["claw"], sides=8
            ))
        foot = join_objects(foot_parts, f"Foot_{s}")
        legs[s] = (thigh, shin, foot)
    return arms, legs


def build_stun_stars(mats):
    stars = []
    for idx in range(3):
        verts = [
            (0.0, 0.0, 0.09), (0.025, 0.0, 0.025), (0.09, 0.0, 0.0), (0.025, 0.0, -0.025),
            (0.0, 0.0, -0.09), (-0.025, 0.0, -0.025), (-0.09, 0.0, 0.0), (-0.025, 0.0, 0.025),
            (0.0, -0.028, 0.0), (0.0, 0.028, 0.0),
        ]
        faces = []
        for k in range(8):
            nxt = (k + 1) % 8
            faces.append((8, k, nxt))
            faces.append((9, nxt, k))
        star = mesh_object(f"StunStar_{idx}", verts, faces, mats["star"])
        star.location = (0.0, 0.0, 2.25)
        star.hide_render = True
        stars.append(star)
    return stars


def build_rig():
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.object.armature_add(enter_editmode=True, location=(0, 0, 0))
    rig = bpy.context.object
    rig.name = "GenderuwoRig"
    eb = rig.data.edit_bones
    eb.remove(eb[0])

    specs = [
        ("root", None, (0, 0, 0.0), (0, 0, 0.35)),
        ("hips", "root", (0, 0, 0.48), (0, 0, 0.72)),
        ("spine", "hips", (0, 0, 0.72), (0, 0, 1.12)),
        ("head", "spine", (0, -0.02, 1.12), (0, -0.02, 1.78)),
    ]
    for sx, s in SIDES:
        specs.extend([
            (f"upper_arm.{s}", "spine", (sx * 0.46, -0.02, 1.00), (sx * 0.54, -0.06, 0.70)),
            (f"forearm.{s}", f"upper_arm.{s}", (sx * 0.54, -0.06, 0.70), (sx * 0.53, -0.16, 0.30)),
            (f"thigh.{s}", "hips", (sx * 0.22, 0.0, 0.46), (sx * 0.22, 0.0, 0.25)),
            (f"shin.{s}", f"thigh.{s}", (sx * 0.22, 0.0, 0.25), (sx * 0.22, 0.0, 0.08)),
            (f"foot.{s}", f"shin.{s}", (sx * 0.22, 0.0, 0.08), (sx * 0.22, -0.18, 0.04)),
        ])

    for name, parent, h, t in specs:
        bone = eb.new(name)
        bone.head, bone.tail = h, t
        if parent:
            bone.parent = eb[parent]

    bpy.ops.object.mode_set(mode="OBJECT")
    rig.show_in_front = True
    return rig


def bind_rigid(obj, rig, bone_name):
    obj.parent = rig
    vg = obj.vertex_groups.new(name=bone_name)
    vg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
    obj.modifiers.new("Rig", "ARMATURE").object = rig


def bind_torso(obj, rig):
    obj.parent = rig
    vg_hips = obj.vertex_groups.new(name="hips")
    vg_spine = obj.vertex_groups.new(name="spine")
    for v in obj.data.vertices:
        z = v.co.z
        w_spine = max(0.0, min(1.0, (z - 0.52) / 0.32))
        vg_hips.add([v.index], 1.0 - w_spine, "REPLACE")
        vg_spine.add([v.index], w_spine, "REPLACE")
    obj.modifiers.new("Rig", "ARMATURE").object = rig


def point_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def setup_studio(scene):
    scene.render.engine = "BLENDER_EEVEE" if bpy.app.version >= (5, 0) else "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = 16
    scene.render.resolution_x = scene.render.resolution_y = 768
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.15

    scene.world = bpy.data.worlds.new("Genderuwo World")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.095, 0.088, 0.18, 1.0)
    bg.inputs["Strength"].default_value = 1.0

    col = bpy.data.collections.new("Studio")
    scene.collection.children.link(col)
    # Match Poci's warm lantern + cool sky + cyan moon + warm twilight rim
    lights = [
        ("Lentera", (1.8, -3.2, 3.2), 180, 3.2, (1.0, 0.80, 0.62)),
        ("Langit", (-2.6, -2.8, 2.0), 110, 3.6, (0.64, 0.58, 1.0)),
        ("Bulan", (-1.8, 2.4, 2.8), 210, 3.4, (0.34, 0.92, 1.0)),
        ("SinarSenja", (2.4, 1.6, 2.2), 120, 3.2, (1.0, 0.54, 0.34)),
        ("Pantulan", (0.0, -2.2, 0.25), 35, 3.0, (1.0, 0.78, 0.88)),
    ]
    for name, loc, energy, size, color in lights:
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        col.objects.link(lo)
        lo.location = loc
        point_at(lo, (0, 0, 1.05))

    cams = {}
    for name, loc in (
        ("Front", (0.0, -6.5, 1.05)),
        ("Side", (-6.5, 0.0, 1.05)),
        ("Back", (0.0, 6.5, 1.05)),
        ("Sprite", (0.0, -6.5, 1.08)),
    ):
        cd = bpy.data.cameras.new(name)
        cd.type = "ORTHO"
        cd.ortho_scale = 2.65 if name == "Sprite" else 2.45
        co = bpy.data.objects.new(name, cd)
        col.objects.link(co)
        co.location = loc
        point_at(co, (0, 0, 1.08 if name == "Sprite" else 1.05))
        cams[name] = co
    return cams


def main():
    ART.mkdir(parents=True, exist_ok=True)
    OBJ.parent.mkdir(parents=True, exist_ok=True)

    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()

    mats = make_materials()
    torso = build_torso(mats)
    skirt = build_batik_skirt(mats)
    head_mane, face, horns, mouth, eyes, brows = build_head_and_face(mats)
    arms, legs = build_limbs(mats)
    stars = build_stun_stars(mats)

    rig = build_rig()
    bind_torso(torso, rig)
    bind_rigid(skirt, rig, "hips")
    for obj in (head_mane, face, horns, mouth, eyes["L"], eyes["R"], brows["L"], brows["R"]):
        bind_rigid(obj, rig, "head")
    for _, s in SIDES:
        up, fa = arms[s]
        bind_rigid(up, rig, f"upper_arm.{s}")
        bind_rigid(fa, rig, f"forearm.{s}")
        th, sh, ft = legs[s]
        bind_rigid(th, rig, f"thigh.{s}")
        bind_rigid(sh, rig, f"shin.{s}")
        bind_rigid(ft, rig, f"foot.{s}")
    for st in stars:
        st.parent = rig

    # Export static OBJ/MTL for Godot reference
    bpy.ops.object.select_all(action="DESELECT")
    for obj in bpy.data.objects:
        if obj.type == "MESH" and not obj.name.startswith("StunStar"):
            obj.select_set(True)
    bpy.ops.wm.obj_export(filepath=str(OBJ), export_selected_objects=True, export_materials=True)

    scene = bpy.context.scene
    cams = setup_studio(scene)
    for view, fname in (("Front", "genderuwo.png"), ("Side", "genderuwo_side.png"), ("Back", "genderuwo_back.png")):
        scene.camera = cams[view]
        scene.render.filepath = str(ART / fname)
        bpy.ops.render.render(write_still=True)

    scene.camera = cams["Sprite"]
    bpy.ops.wm.save_as_mainfile(filepath=str(ART / "Genderuwo.blend"))
    print("GENDERUWO_REBUILD_DONE")


if __name__ == "__main__":
    main()
