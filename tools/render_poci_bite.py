"""Render four bite poses from Poci_Marah.blend, without saving the scene."""

import sys
from math import pi
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from poci_pose import a, base, pose, r

folder = Path(sys.argv[sys.argv.index("--") + 1])
# Extend the lower half of the hood along with the jaw.
shell = {
    obj.name: [v.co.copy() for v in obj.data.vertices]
    for obj in a.children
    if obj.name in ("Kerudung", "Jahitan wajah", "Wajah", "Bayangan wajah")
}
sections = {}
for x, _, z in base["Seringai"]:
    sections.setdefault(x, []).append(z)


throat = bpy.data.objects["Seringai"].active_material.copy()
bpy.data.objects["Seringai"].active_material = throat
shader = throat.node_tree.nodes.get("Principled BSDF")
shader.inputs["Specular IOR Level"].default_value = 0.08
color = shader.inputs["Base Color"]
rest_color = tuple(color.default_value)


def bite(opening):
    color.default_value = (0.052, 0.001, 0.009, 1) if opening else rest_color
    for name, verts in shell.items():
        obj = bpy.data.objects[name]
        for v, (x, y, z) in zip(obj.data.vertices, verts):
            jaw = max(0, min(1, (0.835 - z) / 0.26))
            v.co = (
                x * (1 + 0.37 * jaw * opening),
                y - 0.09 * jaw * opening,
                z - 0.148 * jaw * opening,
            )
        obj.data.update()
    if not opening:
        return
    width = 0.1242 + 0.108 * opening

    def edges(u):
        top = 0.699 + 0.069 * opening + 0.009 * u * u
        bottom = 0.626 - 0.188 * opening + (0.074 + 0.152 * opening) * u * u
        return bottom, top

    for name, verts in base.items():
        if not name.startswith(("Sorot", "Seringai", "Taring")):
            continue
        obj = bpy.data.objects[name]
        if name.startswith("Taring"):
            upper = "atas" in name
            center = (
                sum(p.x for p in verts) / len(verts) / 0.1242 * (1 + 0.065 * opening)
            )
            # Longer outer canines frame the opening.
            length = 1.85 if abs(center) > 0.59 else 1.04
            root = (max if upper else min)(p.z for p in verts)
            height = max(abs(p.z - root) for p in verts)
        for v, (x, y, z) in zip(obj.data.vertices, verts):
            u = x / 0.1242
            if name.startswith("Taring bawah"):
                u *= 1 + 0.065 * opening
            if name.startswith("Taring"):
                along = abs(z - root) / height
                u -= (u - center) * 0.74 * along * opening
                u -= center * 0.048 * opening * along**2
            low, high = edges(u)
            if name.startswith("Sorot"):
                v.co.z += (0.087 - 0.029 * (x / 0.18) ** 2) * opening
                v.co.x *= 1 - 0.12 * opening
                v.co.y -= 0.032 * opening
            elif name == "Seringai":
                row = sections[x]
                t = (z - min(row)) / (max(row) - min(row))
                v.co = (
                    u * width,
                    y - opening * (0.057 + 0.048 * (1 - t) - 0.079 * u**4),
                    low + t * (high - low),
                )
            else:
                # Keep the roots seated on the curve, even at full extension.
                anchor = (
                    high + 0.002
                    if upper
                    else low * 0.68 + edges(center)[0] * 0.32 - 0.002
                )
                v.co = (
                    u * width,
                    y - ((0.068 if upper else 0.124) - 0.079 * u**4) * opening,
                    anchor + (z - root) * (1 + length * opening),
                )
        obj.data.update()


for i, (tilt, nod, stretch, knot, eye, yaw, power, opening, mouth) in enumerate(
    [
        (-7, -5, 0.93, 14, 0.78, 44, -0.04, 0.69, 0),
        (8, -10, 1.03, -19, 1.02, 32, 0.07, 1, 0),
        (20, 0, 0.89, -24, 0.51, 48, 0.19, 0, -0.57),
        (7, -4, 0.978, 12, 0.89, 54, 0.07, 0, 0.08),
    ]
):
    pose(
        tilt=tilt,
        nod=nod,
        stretch=stretch,
        knot=knot,
        eye=eye,
        yaw=yaw,
        power=power,
        phase=i * pi / 2,
        mouth=mouth,
    )
    bite(opening)
    if i == 2:
        for name in base:
            if name.startswith(("Seringai", "Taring")):
                obj = bpy.data.objects[name]
                for v in obj.data.vertices:
                    v.co.x *= 1.58
                obj.data.update()
    r.filepath = str(folder / f"bite_{i:02d}.png")
    bpy.ops.render.render(write_still=True)
