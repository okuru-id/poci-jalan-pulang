"""Camera, rig and expressions shared by the Blender Poci sprite renders."""

from math import cos, pi, radians, sin

import bpy
from mathutils import Matrix, Vector

s = bpy.context.scene
r = s.render
r.resolution_percentage = 100
r.resolution_x = r.resolution_y = 512
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGBA"
r.image_settings.color_depth = "8"
r.image_settings.compression = 18
r.film_transparent = True
r.use_compositing = False
r.use_persistent_data = True
r.engine = "BLENDER_EEVEE"
s.eevee.taa_render_samples = 8
a = bpy.data.objects["Poci"]
angry = "Marah" in bpy.data.filepath
for o in s.objects:
    if o.type == "MESH" and o.parent != a:
        o.hide_render = True
    if o.type == "LIGHT" and o.name.startswith(("Bias", "Kabut")):
        o.hide_render = True
c = s.camera
c.data.type = "ORTHO"
c.data.ortho_scale = 1.51
c.data.dof.use_dof = False
c.constraints.clear()
c.rotation_euler = (pi / 2, 0, 0)
bones = a.pose.bones
base = {
    o.name: [v.co.copy() for v in o.data.vertices]
    for o in a.children
    if o.name.startswith(
        (
            "Mata.",
            "Iris.",
            "Pupil.",
            "Bintang kecil",
            "Kilau",
            "Pantulan",
            "Sorot",
            "Bara",
            "Senyum",
            "Ujung senyum",
            "Taring",
            "Seringai",
        )
    )
}
if not angry:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16)
    lip = bpy.context.object
    lip.data.materials.append(bpy.data.objects["Senyum"].active_material)
    for v in lip.data.vertices:
        v.co = Vector((v.co.x * 0.035, -0.249 + v.co.y * 0.012, 0.667 + v.co.z * 0.032))
    lip.parent = a
    lip.vertex_groups.new(name="Kepala").add(
        range(len(lip.data.vertices)), 1, "REPLACE"
    )
    lip.modifiers.new("Rig", "ARMATURE").object = a
    base[lip.name] = [v.co.copy() for v in lip.data.vertices]


def around(m, origin):
    return Matrix.Translation(origin) @ m @ Matrix.Translation(-origin)


def rot(deg, axis="Y"):
    return Matrix.Rotation(radians(deg), 4, axis)


def scale(x, y, z):
    return Matrix.Diagonal((x, y, z, 1))


def face(eye, mouth, phase, power):
    for name, verts in base.items():
        o = bpy.data.objects[name]
        if name.startswith("Bara"):
            for v, p in zip(o.data.vertices, verts):
                x, y, z = p
                w = max(0, y - 0.11)
                v.co = (
                    x + w * 0.07 * cos(phase + y * 10),
                    y + w * (power + 0.064 * sin(phase + z * 16)),
                    z
                    + w
                    * (
                        0.135 * sin(phase - y * 12 + z * 5)
                        + 0.04 * cos(2 * phase + z * 7)
                    ),
                )
        elif name.startswith(("Taring", "Seringai")):
            for v, p in zip(o.data.vertices, verts):
                x, y, z = p
                if name.startswith("Seringai"):
                    z = 0.665 + (z - 0.665) * (1 + 0.63 * mouth)
                else:
                    z += (0.021 if "atas" in name else -0.024) * mouth
                v.co = (x * (1 + 0.085 * mouth), y - 0.005 * mouth, z)
        elif name.startswith(("Senyum", "Ujung senyum")):
            o.hide_render = mouth > 0.15
            for v, p in zip(o.data.vertices, verts):
                x, y, z = p
                v.co = (
                    x * (1 + max(0, -mouth) * 0.15),
                    y - 0.002,
                    0.673 + (z - 0.673) * (1 + 2.4 * min(0, mouth)),
                )
        elif not angry and name == lip.name:
            o.hide_render = mouth <= 0.15
            for v, p in zip(o.data.vertices, verts):
                x, y, z = p
                v.co = (x * (0.5 + mouth * 0.55), y, 0.667 + (z - 0.667) * mouth)
        else:
            closed = eye < 0.14
            o.hide_render = closed and not name.startswith(("Mata.", "Sorot tepi"))
            for v, p in zip(o.data.vertices, verts):
                x, y, z = p
                center = 0.77 if angry else 0.756
                bow = ((abs(x) - 0.104) / 0.05) ** 2
                v.co = (
                    x,
                    y - 0.004 * (1 - eye),
                    center
                    + (z - center) * max(0.085, eye)
                    + 0.012 * (1 - eye) * (bow - 0.5),
                )
        o.data.update()


def pose(
    tilt=0,
    nod=0,
    knot=0,
    stretch=1,
    lift=0,
    yaw=54,
    eye=1,
    mouth=0,
    foot=0,
    spin=0,
    zoom=1,
    x=0,
    phase=0,
    power=0,
    roll=0,
):
    face(eye, mouth, phase, power)

    # Local geometry is oriented towards -Y. Pivots are in the rest pose of the rig.
    def joint(key):
        return bones[key].bone.head_local.copy()

    def set_bone(name, m):
        b = bones[name]
        b.matrix = m @ b.bone.matrix_local
        bpy.context.view_layer.update()

    root = rot(spin) @ rot(yaw, "Z")
    axis = rot(-yaw, "Z")

    def bend(deg):
        return axis @ rot(deg) @ axis.inverted()

    hip = joint("Badan")
    neck = joint("Kepala")
    top = joint("Simpul.Atas")
    set_bone("Akar", root)
    body = root @ around(bend(tilt), hip)
    body_stretch = 1 + (stretch - 1) * 1.45
    set_bone(
        "Badan",
        body
        @ around(scale(body_stretch**-0.45, body_stretch**-0.45, body_stretch), hip),
    )
    head = (
        body
        @ Matrix.Translation((neck - hip) * (body_stretch - 1))
        @ around(bend(nod) @ rot(roll, "X"), neck)
    )
    head_stretch = 1 + (stretch - 1) * 0.63
    set_bone(
        "Kepala",
        head
        @ around(scale(head_stretch**-0.42, head_stretch**-0.42, head_stretch), neck),
    )
    set_bone(
        "Simpul.Atas",
        head
        @ Matrix.Translation((top - neck) * (head_stretch - 1))
        @ around(bend(knot), top),
    )
    set_bone("Simpul.Bawah", root @ around(bend(foot), hip))
    # Follow the actual deformed outline, maintaining a common vertical origin.
    graph = bpy.context.evaluated_depsgraph_get()
    left = bottom = 10
    right = high = -10
    for o in a.children:
        if o.hide_render:
            continue
        obj = o.evaluated_get(graph)
        for v in obj.data.vertices:
            px, _py, pz = v.co
            left = min(left, px)
            right = max(right, px)
            bottom = min(bottom, pz)
            high = max(high, pz)
    available = 1.51
    unit = available / 512
    half = available * 0.5
    safe = unit * 9
    if max(right - left, high - bottom) * zoom > available - 2 * safe:
        raise RuntimeError((left, right, bottom, high, zoom))
    c.data.ortho_scale = available / zoom
    # Keep a stable pivot through hops and a centered pivot through somersaults.
    center = (left + right) * 0.5
    shift = min(1, abs(spin) / 55)
    center_x = shift * center + (1 - shift) * tilt * 0.004 - x
    center_x = max(
        right - (half - safe) / zoom, min(left + (half - safe) / zoom, center_x)
    )
    if zoom < 1:
        lift += (1 - zoom) * 0.58
    lift = min(lift, 467 * unit - (high - bottom) * zoom)
    c.location = (center_x, -5, bottom + (220 * unit - lift) / zoom)
