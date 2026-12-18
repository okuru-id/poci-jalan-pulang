"""Blender EEVEE transition poses and effects. Run via build_poci_transitions.py."""

import sys
from math import cos, pi, sin, tau
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from poci_pose import angry, c, pose, r, s

folder = Path(sys.argv[sys.argv.index("--") + 1])
clips = {}


def keys(name, fps, **channels):
    clips[name] = channels


keys(
    "henshin",
    8,
    tilt=[2, 7, 10, 4, -4, -8, 0, 1],
    yaw=[54, 39, 20, 5, 5, 16, 34, 54],
    stretch=[0.97, 0.88, 0.80, 0.88, 1.06, 1.04, 0.93, 1],
    nod=[3, 9, 13, 7, -11, -15, -5, 0],
    eye=[0.82, 0.48, 0.06, 0.03, 0.19, 0.9, 1.17, 1],
    mouth=[0, 0, -1, -1, 0.35, 1.22, 0.49, 0],
    knot=[3, 14, 24, 11, -8, -28, 18, 0],
    lift=[0, 0, 0, 0.01, 0.056, 0.074, 0, 0],
    power=[0, 0, 0, 0, -0.25, 0.04, 0.19, 0],
)
keys(
    "revert",
    12,
    yaw=[54, 56, 44, 31, 31, 36, 46, 54],
    tilt=[1, -4, -6, 1, 3, 9, 6, 1],
    nod=[0, -4, -6, 3, 9, 9, 0, -1],
    stretch=[1, 1.03, 1.01, 0.95, 0.9, 0.83, 0.98, 1],
    eye=[1, 0.9, 0.58, 0.11, 0.03, 0.05, 0.63, 1],
    knot=[0, -7, -14, -4, 18, 24, 9, -4],
    power=[0, -0.1, -0.24, -0.42, 0, 0, 0, 0],
    lift=[0, 0.02, 0.054, 0.048, 0.017, 0, 0, 0],
)


def material(name, rgb, glow=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nodes = m.node_tree.nodes
    if glow:
        shader = nodes.new("ShaderNodeEmission")
        shader.inputs["Color"].default_value = (*rgb, 1)
        shader.inputs["Strength"].default_value = glow
        m.node_tree.links.new(shader.outputs[0], nodes.get("Material Output").inputs[0])
    else:
        bs = nodes.get("Principled BSDF")
        bs.inputs["Base Color"].default_value = (*rgb, 1)
        bs.inputs["Roughness"].default_value = 0.76
        bs.inputs["Sheen Weight"].default_value = 0.36
    return m


fire = [
    material("Bara", (1, 0.0004, 0.018), 0.83),
    material("Nyala", (1, 0.031, 0.001), 2.2),
    material("Pijar", (1, 0.24, 0.008), 3.8),
    material("Inti", (1, 0.69, 0.16), 6),
]
linen = material("Kafan", (0.98, 0.89, 0.79))
selvage = material("Tepi", (0.65, 0.57, 0.61))
thread = material("Benang", (1, 0.97, 0.89))
fleck = material("Serat", (0.69, 0.91, 1), 3)
effects = []
unit = 1.51 / 512


# Camera-space units, y up, depth positive away from the viewer.
def point(x, y, d):
    return (c.location.x + (x - 256) * unit, d * unit, c.location.z + (y - 256) * unit)


def mesh(name, verts, faces, mats, indices=None):
    m = bpy.data.meshes.new(name)
    m.from_pydata(verts, [], faces)
    for ma in mats:
        m.materials.append(ma)
    if indices is not None:
        m.polygons.foreach_set("material_index", indices)
    m.polygons.foreach_set("use_smooth", [True] * len(faces))
    m.update()
    obj = bpy.data.objects.new(name, m)
    s.collection.objects.link(obj)
    effects.append(obj)
    return obj


def light(x, y, d, color, energy):
    data = bpy.data.lights.new("Pantul", "POINT")
    data.color = color
    data.energy = energy
    data.shadow_soft_size = 0.32
    obj = bpy.data.objects.new("Pantul", data)
    s.collection.objects.link(obj)
    obj.location = point(x, y, d)
    effects.append(obj)


def clamp(n):
    return min(1, max(0, n))


def smooth(n):
    n = clamp(n)
    return n * n * (3 - 2 * n)


def sparks(f, amount, hot):
    verts = []
    faces = []
    colors = []
    for i in range(29 if hot else 15):
        u = (i * 0.618034 + f * 0.075) % 1
        sign = (-1) ** i
        v = sin(i * 71.9)
        x = 256 + sign * (85 + u * (86 + 47 * v) + 24 * sin(u * 6 + i))
        y = 47 + 425 * u
        size = (5.6 + 2.5 * v) * sin(pi * u) ** 0.6 * amount
        tilt = 0.62 * cos(i * 4 + u * 6)
        if not hot:
            size *= 0.76
            tilt += u * 4
        first = len(verts)
        for a1, b1 in [(0, 1.8), (0.63, 0), (0, -1.4), (-0.63, 0)]:
            verts.append(
                point(
                    x + size * (a1 * cos(tilt) - b1 * sin(tilt)),
                    y + size * (a1 * sin(tilt) + b1 * cos(tilt)),
                    -180,
                )
            )
        faces.append(tuple(range(first, first + 4)))
        colors.append(1 + i % 3 if hot else 0)
    mesh("Percik", verts, faces, fire if hot else [fleck], colors)


def ignite(f):
    # A back wave rises first, then the foreground wave sweeps over the swap.
    intensity = [
        0,
        0.075,
        0.18,
        0.34,
        0.53,
        0.72,
        0.9,
        1,
        1,
        0.95,
        0.86,
        0.72,
        0.53,
        0.32,
        0.13,
        0,
    ][f]
    light(250, 175, -118, (1, 0.088, 0.009), intensity * 31)
    light(190, 300, 122, (1, 0.011, 0.003), intensity * 30)
    verts = []
    faces = []
    colors = []

    def tongue(x, y, depth, w, h, bend, curl, phase):
        for layer, (length, width) in enumerate(
            [(1, 1), (0.82, 0.81), (0.55, 0.53), (0.29, 0.29)]
        ):
            for j in range(35):
                u = j / 34
                t = u * length
                # Wind bends the tips, with a rolling wave travelling upwards.
                drift = bend * t**1.45 + curl * (
                    sin(9 * t - phase) - 0.3 * sin(-phase)
                ) * (0.16 + t * 0.84)
                half = (
                    w
                    * width
                    * (sin(pi * u) ** 0.62)
                    * (1.64 - 1.59 * u)
                    * (0.98 + 0.15 * sin(13 * t - phase))
                )
                cx = x + drift
                cy = y + t * h + layer * 2 + 12 * sin(t * 4 + phase) * t
                k = len(verts)
                for side in [-1, 1]:
                    verts.append(point(cx + side * half, cy, depth - layer * 11))
                if j:
                    faces.append((k - 2, k - 1, k + 1, k))
                    colors.append(layer)

    front = [
        0,
        0,
        0.04,
        0.18,
        0.35,
        0.53,
        0.81,
        1,
        1,
        0.61,
        0.42,
        0.29,
        0.19,
        0.12,
        0.04,
        0,
    ][f]
    for side, amp in enumerate([intensity, front]):
        if amp == 0:
            continue
        for i in range(-2, 3):
            offset = i / 2
            wave = f * 0.91 + i * 2.05 + side * 2.8
            spread = amp**0.58
            x = 256 + offset * (56 + 75 * spread) + 10 * sin(wave)
            y = 34 + 26 * offset**2 + (1 - amp) * max(0, f - 8) * (23 + 7 * sin(i * 41))
            h = (382 - 54 * abs(offset) + 87 * sin(wave * 0.73)) * amp**0.83
            if f in (7, 8):
                h = max(h, 453 - 116 * abs(offset))
            h = min(h, 486 - y)
            tongue(
                x,
                y,
                (-135 if side else 150) + i * 1.6,
                (86 - 29 * abs(offset)) * spread,
                h,
                (-79 + offset**2 * 43) * spread,
                (48 - abs(offset) * 17) * spread,
                wave,
            )
        # A lick of fire arcs off each side and breaks away from the core.
        for i in [-1, 1]:
            wave = f * 0.83 + i * 2.11 + side * 1.93
            y = 54 + amp * (62 + 46 * cos(wave)) + (1 - amp) * max(0, f - 8) * 32
            tongue(
                256 + i * (52 + 100 * spread),
                y,
                -158 if side else 161,
                (32 + 10 * sin(wave)) * spread,
                (199 + 76 * sin(wave)) * spread,
                i * 42 * spread,
                28 * spread,
                wave,
            )
    # A flare crosses the face at the peak of the transformation.
    if 6 <= f <= 8:
        sweep = f - 7
        tongue(
            242 - 16 * sweep,
            41 + 6 * sweep,
            -199,
            [67, 134, 132][f - 6],
            [198, 438, 431][f - 6],
            99,
            31,
            1.2 * sweep,
        )
    mesh("Lidah api", verts, faces, fire, colors)
    sparks(f, min(1, intensity * 2.5), True)


def shroud(f):
    # The loose end makes one last pass around the waist as the helix tightens.
    amp = sin(f * pi / 15)
    top = [0, 95, 137, 189, 249, 329, 394, 446, 443, 415, 363, 310, 261, 222, 190, 0][f]
    bottom = [0, 63, 51, 44, 38, 40, 40, 41, 46, 60, 73, 91, 108, 123, 139, 0][f]
    width = [0, 17, 34, 43, 55, 70, 88, 110, 111, 86, 67, 51, 44, 33, 18, 0][f]
    turns = [
        0,
        0.48,
        0.92,
        1.4,
        1.98,
        2.53,
        3.12,
        3.73,
        3.92,
        3.51,
        3.07,
        2.62,
        2.19,
        1.55,
        0.84,
        0,
    ][f]
    light(314, 250, -170, (0.48, 0.72, 1), amp * 9)
    verts = []
    faces = []
    colors = []
    steps = 320
    cross = [
        -0.5,
        -0.47,
        -0.45,
        -0.43,
        -0.40,
        -0.34,
        -0.26,
        -0.18,
        -0.09,
        0,
        0.09,
        0.18,
        0.26,
        0.34,
        0.4,
        0.43,
        0.45,
        0.47,
        0.5,
    ]
    stride = len(cross)
    for j in range(steps + 1):
        u = j / steps
        t = u * turns
        a = t * tau + f * 0.44 - 2.2
        y = bottom + (top - bottom) * u
        loose = smooth((u - 0.79) / 0.21)
        flying = loose * amp
        radius = (
            78 + amp * (34 + 28 * sin(u * pi)) + 53 * flying + 9 * sin(a * 2 + u * 4)
        )
        radius += 17 * sin(pi * u) + 9 * cos(t * 4 - f * 0.58)
        if f > 10:
            radius -= min(25, (f - 10) * 6)
        if f == 1:
            radius = 100 + 35 * u
        cx = 256 + 15 * sin(u * pi + f * 0.29)
        dy = 10 * sin(a + 0.4) + 7 * cos(a * 2 + f * 0.44) + flying * 15 * sin(a * 3)
        w = width * (0.45 + 0.55 * smooth(u * 8)) * (1 - 0.45 * loose)
        twist = 0.17 * sin(2 * a + f * 0.53) + flying * 0.99 * sin(3 * a + f * 0.84)
        for k, v in enumerate(cross):
            fray = (sin(k * 34) + cos(k * 13)) * 2.2 * loose * smooth((u - 0.97) / 0.03)
            theta = a + (v * 16 + fray) / radius
            fold = (
                2.7 * sin(10 * v + t * 2)
                + 1.6 * cos(22 * v + t * 5)
                + 1.1 * cos(35 * v - t * 2)
            )
            r1 = radius + v * w * sin(twist) + amp * fold
            verts.append(
                point(
                    cx + r1 * sin(theta), y + dy + v * w * cos(twist), -r1 * cos(theta)
                )
            )
            if j and k:
                n = len(verts) - 1
                faces.append((n - stride - 1, n - 1, n, n - stride))
                colors.append(
                    1 if k in (2, stride - 2) else 2 if k in (1, stride - 1) else 0
                )
    ribbon = mesh("Lilitan kain kafan", verts, faces, [linen, selvage, thread], colors)
    solid = ribbon.modifiers.new("Tebal", "SOLIDIFY")
    solid.thickness = unit * 1.6
    sparks(f, amp, False)


def interpolate(values, time):
    i = min(6, int(time))
    u = time - i
    a, b, c, d = [values[max(0, min(i + k, 7))] for k in (-1, 0, 1, 2)]
    return b + 0.5 * u * (
        c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a))
    )


for name, channels in clips.items():
    for f in range(16):
        if (f >= 8) != (angry == (name == "henshin")):
            continue
        for obj in effects:
            bpy.data.objects.remove(obj, do_unlink=True)
        effects.clear()
        time = f * 7 / 15
        params = {k: interpolate(values, time) for k, values in channels.items()}
        pose(**params, phase=tau * time / 8)
        if 0 < f < 15:
            if name == "henshin":
                ignite(f)
            else:
                shroud(f)
        r.filepath = str(folder / f"{name}_{f:02d}.png")
        bpy.ops.render.render(write_still=True)
