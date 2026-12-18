"""Author the Tuyul model from the project's front and profile concept sheets.

blender -b --factory-startup --python-exit-code 1 --python tools/build_tuyul_blender.py
python3 tools/stitch_turnaround.py
"""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "art" / "tuyul"
GLB = ROOT / "assets/characters/enemies/tuyul/models/char_tuyul.glb"
NUMPY_CACHE = Path.home() / ".cache/bpy-numpy"
if NUMPY_CACHE.is_dir() and str(NUMPY_CACHE) not in sys.path:
    sys.path.append(str(NUMPY_CACHE))

# Each row gives height, half-width, and the front/back profile positions.
# The model faces -Y. The feet define the ground plane at Z=0.
HEAD = (
    (1.005, .002, -.105, -.095),
    (1.025, .191, -.238, .081),
    (1.072, .315, -.353, .251),
    (1.142, .410, -.429, .373),
    (1.240, .449, -.456, .467),
    (1.365, .470, -.423, .533),
    (1.514, .485, -.442, .556),
    (1.655, .474, -.447, .542),
    (1.799, .424, -.406, .484),
    (1.920, .330, -.314, .390),
    (2.012, .216, -.192, .275),
    (2.050, .115, -.075, .172),
    (2.067, .002, .046, .052),
)
TORSO = (
    (.480, .004, .020, .026),
    (.515, .238, -.175, .181),
    (.598, .274, -.220, .215),
    (.721, .260, -.217, .203),
    (.840, .247, -.175, .163),
    (.949, .218, -.130, .145),
    (1.014, .145, -.091, .142),
    (1.096, .118, -.075, .126),
    (1.132, .004, .022, .028),
)

SIDES = ((1, "L"), (-1, "R"))


def linear_color(hex_color):
    channels = [int(hex_color[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(
        c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
        for c in channels
    ) + (1.0,)


def material(name, hex_color, roughness=.76, painted=False):
    mat = bpy.data.materials.new(name)
    color = linear_color(hex_color)
    mat.diffuse_color = color
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = color
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Specular IOR Level"].default_value = .24
    if painted:
        vertex_color = mat.node_tree.nodes.new("ShaderNodeVertexColor")
        vertex_color.layer_name = "Paint"
        mat.node_tree.links.new(vertex_color.outputs["Color"], shader.inputs["Base Color"])
    return mat


def materials():
    return {
        "skin": material("Mint Skin", "BCDBD1"),
        "face": material("Mint Skin • Cheeks", "BCDBD1", painted=True),
        "ear": material("Mint Skin • Ear", "BCDBD1", painted=True),
        "tuft": material("Mint Tuft", "B1D5C8"),
        "fold": material("Mint Fold", "7FAE9F"),
        "ink": material("Plum Line", "28243D"),
        "white": material("Eye White", "FAF9F4"),
        "iris": material("Indigo Iris", "4D4269", .57),
        "pupil": material("Indigo Pupil", "241D35", .55),
        "iris_glow": material("Iris Glint", "73658D"),
        "spec": material("White Glint", "FFFFFF"),
        "mouth": material("Mouth Interior", "412C43"),
        "teeth": material("Ivory Teeth", "FAF6E8"),
        "shorts": material("Teal Cloth", "3D9285"),
        "leaf": material("Teal Leaf", "4CA795", painted=True),
        "vein": material("Leaf Vein", "2F776C"),
        "rope": material("Golden Cord", "E9AD62"),
    }


def mesh_object(name, verts, faces, mat, paint=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    mesh.materials.append(mat)
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    if paint is not None:
        colors = mesh.color_attributes.new(name="Paint", type="FLOAT_COLOR", domain="POINT")
        for item, color in zip(colors.data, paint):
            item.color = color
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def catmull(p0, p1, p2, p3, t):
    return .5 * (
        2 * p1 + (p2 - p0) * t
        + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
        + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t
    )


def sample_rows(rows, steps, cyclic=False):
    points = [Vector(row) for row in rows]
    padded = ([points[-1]] + points + points[:2]) if cyclic else (
        [points[0]] + points + [points[-1]]
    )
    return [
        catmull(*padded[i:i + 4], j / steps)
        for i in range(len(padded) - 3)
        for j in range(steps)
    ] + ([] if cyclic else [points[-1]])


def ring_faces(row_count, sides, caps=True):
    faces = [
        (i * sides + j, i * sides + (j + 1) % sides,
         (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j)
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
            previous = profile[max(0, i - 1)]
            following = profile[min(i + 2, len(profile) - 1)]
            step = high[0] - low[0]
            t = max(0.0, (z - low[0]) / step)
            a, b = Vector(low[1:]), Vector(high[1:])
            da = (b - Vector(previous[1:])) * (step / (high[0] - previous[0]))
            db = (Vector(following[1:]) - a) * (step / (following[0] - low[0]))
            return (1 - t) ** 2 * ((1 + 2 * t) * a + t * da) + t ** 2 * (
                (3 - 2 * t) * b + (t - 1) * db
            )
    return Vector(profile[-1][1:])


def head_front(x, z):
    width, front, back = profile_at(HEAD, z)
    mid = (front + back) / 2
    across = min(abs(x) / width, 1.0)
    return mid + (front - mid) * (1 - across * across) ** .39


def mix(color_a, color_b, weight):
    return tuple(a + (b - a) * weight for a, b in zip(color_a, color_b))


def loft(name, profile, mat, *, sides=64, paint=None, face_shape=False):
    verts = []
    subs = 6 if face_shape else 4
    heights = [
        low[0] + (high[0] - low[0]) * j / subs
        for low, high in zip(profile, profile[1:])
        for j in range(subs)
    ] + [profile[-1][0]]
    for z in heights:
        width, front, back = profile_at(profile, z)
        mid = (front + back) / 2
        for j in range(sides):
            theta = math.tau * j / sides
            sin_a = math.sin(theta)
            if face_shape and sin_a < 0:
                sin_a = -(-sin_a) ** .78
            verts.append((width * math.cos(theta), mid + (back - mid) * sin_a, z))
    colors = [paint(*v) for v in verts] if paint else None
    return mesh_object(name, verts, ring_faces(len(heights), sides), mat, colors)


def sweep(name, rows, mat, *, sides=16, steps=6, reference=(0, 1, 0), cyclic=False):
    """Sweep elliptical cross sections along a spatial curve."""
    positions = sample_rows([row[:3] for row in rows], steps, cyclic)
    # mathutils.Vector accepts up to four components, so interpolate radii separately.
    radii = sample_rows([row[3:] for row in rows], steps, cyclic)
    verts = []
    count = len(positions)
    ref = Vector(reference)
    for i, (pos, radius) in enumerate(zip(positions, radii)):
        before = positions[(i - 1) % count if cyclic else max(0, i - 1)]
        after = positions[(i + 1) % count if cyclic else min(count - 1, i + 1)]
        tangent = (after - before).normalized()
        side = ref.cross(tangent).normalized()
        up = tangent.cross(side)
        for j in range(sides):
            theta = math.tau * j / sides
            verts.append(
                pos + side * (max(.0008, radius.x) * math.cos(theta))
                + up * (max(.0008, radius.y) * math.sin(theta))
            )
    faces = ring_faces(count, sides, caps=not cyclic)
    if cyclic:
        last = (count - 1) * sides
        faces.extend(
            (last + j, last + (j + 1) % sides, (j + 1) % sides, j)
            for j in range(sides)
        )
    return mesh_object(name, verts, faces, mat)


def outline(points):
    return sample_rows(points, 5, cyclic=True)


def ellipse(cx, cz, rx, rz, tilt=0, segments=48):
    return [
        (cx + rx * math.cos(t) + tilt * math.sin(t), cz + rz * math.sin(t))
        for t in (math.tau * i / segments for i in range(segments))
    ]


def face_patch(name, boundary, center, depth, mat, *, rings=7, embed=False):
    """Lay a thin, curved feature flush to the head in the front projection."""
    cx, cz = center
    verts = [(cx, head_front(cx, cz) - depth(cx, cz, 0), cz)]
    for i in range(1, rings + 1):
        radius = i / rings
        for bx, bz in boundary:
            x = cx + radius * (bx - cx)
            z = cz + radius * (bz - cz)
            verts.append((x, head_front(x, z) - depth(x, z, radius), z))
    count = len(boundary)
    faces = [(0, 1 + j, 1 + (j + 1) % count) for j in range(count)]
    faces.extend(tuple(index + 1 for index in reversed(face))
                 for face in ring_faces(rings, count, caps=False))
    if embed:
        first = 1 + (rings - 1) * count
        for x, z in boundary:
            verts.append((x, head_front(x, z) + .002, z))
        for j in range(count):
            a, b = first + j, first + (j + 1) % count
            faces.append((a, a + count, b + count, b))
    area = sum(a[0] * b[1] - a[1] * b[0] for a, b in
               zip(boundary, (*boundary[1:], boundary[0])))
    if area < 0:
        faces = [tuple(reversed(face)) for face in faces]
    return mesh_object(name, verts, faces, mat)


def face(name, xz, mat, depth, *, embed=False):
    return face_patch(name, outline(xz), (
        sum(x for x, _ in xz) / len(xz), sum(z for _, z in xz) / len(xz),
    ), depth, mat, embed=embed)


def face_details(palette):
    parts = []
    for side, suffix in SIDES:
        cx, cz = .251 * side, 1.383

        def eye_depth(x, z):
            u = (x - cx - .014 * side * (z - cz) / .109) / .119
            v = (z - cz) / .109
            return .008 + .024 * max(0.0, 1 - u * u - v * v) ** .72

        def eye_layer(label, center, size, color, offset, tilt=0):
            return face_patch(
                f"{label}_{suffix}", ellipse(*center, *size, tilt), center,
                lambda x, z, _r: eye_depth(x, z) + offset, palette[color],
            )

        parts.extend((
            eye_layer("UpperLid", (cx, cz + .005), (.121, .108), "ink", 0, .015 * side),
            eye_layer("Sclera", (cx - .003 * side, cz - .006), (.111, .096), "white", .003, .012 * side),
            eye_layer("Iris", (cx - .013 * side, cz - .011), (.080, .088), "iris", .006, .008 * side),
            eye_layer("Pupil", (cx - .015 * side, cz + .002), (.060, .067), "pupil", .009, .006 * side),
            eye_layer("IrisGlint", (cx - .011 * side, cz - .061), (.034, .017), "iris_glow", .012),
            eye_layer("Catchlight", (cx - .036, cz + .037), (.024, .028), "spec", .014, -.005),
            eye_layer("CatchlightSmall", (cx - .008, cz + .002), (.009, .009), "spec", .015),
        ))
        parts.append(face(
            f"Brow_{suffix}",
            [(side * x, z) for x, z in (
                (.117, 1.548), (.126, 1.568), (.169, 1.591),
                (.226, 1.592), (.203, 1.572), (.157, 1.548), (.128, 1.540),
            )],
            palette["ink"], lambda _x, _z, r: .004 + .008 * (1 - r * r),
        ))

    parts.append(face(
        "Nose", [(-.021, 1.270), (-.009, 1.283), (.009, 1.284), (.021, 1.271), (0, 1.262)],
        palette["skin"], lambda _x, _z, r: .002 + .012 * (1 - r * r),
        embed=True,
    ))
    parts.append(face(
        "NoseCrease", [(-.014, 1.268), (-.007, 1.273), (.008, 1.273), (.015, 1.267), (0, 1.269)],
        palette["fold"], lambda _x, _z, _r: .015,
    ))
    smile = [
        (-.112, 1.195), (-.086, 1.201), (-.037, 1.191), (.004, 1.188),
        (.067, 1.194), (.104, 1.207), (.114, 1.192), (.093, 1.150),
        (.051, 1.126), (-.005, 1.121), (-.065, 1.135), (-.105, 1.165),
    ]
    parts.append(face("Smile", smile, palette["mouth"], lambda _x, _z, _r: .010, embed=True))
    parts.append(face(
        "Teeth",
        [(-.094, 1.187), (-.059, 1.186), (-.018, 1.178), (.020, 1.179),
         (.072, 1.187), (.099, 1.194), (.088, 1.163), (.049, 1.139),
         (-.002, 1.134), (-.056, 1.144), (-.088, 1.167)],
        palette["teeth"], lambda _x, _z, r: .013 + .003 * (1 - r * r),
    ))
    for side, suffix in SIDES:
        parts.append(face(
            f"SmileCrease_{suffix}",
            [(side * x, z) for x, z in ((.077, 1.169), (.092, 1.174), (.088, 1.165), (.070, 1.165))],
            palette["mouth"], lambda _x, _z, _r: .018,
        ))
    return parts


def ear(side, suffix, palette):
    rim = outline((
        (.417, -.216, 1.408), (.472, -.171, 1.457),
        (.536, -.061, 1.491), (.583, .030, 1.503),
        (.602, .096, 1.515), (.597, .093, 1.482),
        (.583, .074, 1.436), (.552, .058, 1.362),
        (.515, .030, 1.302), (.443, -.060, 1.244),
        (.410, -.165, 1.275),
    ))
    center = Vector((.492, -.094, 1.369))
    normal = Vector((.66, -.75, .015)).normalized()
    back = Vector((-.023, .050, -.007))
    rim_skin = linear_color("BCDBD1")
    recess = linear_color("6A9D92")
    verts = []
    paint = []
    sections = ((.018, -.031), (.27, -.027), (.52, -.020), (.70, -.002),
                (.84, .027), (1, .001), (.77, -.054), (.43, -.067), (.015, -.069))
    for radius, depth in sections:
        for edge in rim:
            point = center.lerp(edge, radius) + normal * depth
            if depth < -.044:
                point += back * (1 - radius)
            verts.append((side * point.x, point.y, point.z))
            shade = max(0, (1 - radius / .86)) ** .69 if depth >= -.031 else 0
            paint.append(mix(rim_skin, recess, shade * .93))
    faces = ring_faces(len(sections), len(rim))
    # The front rings go from the center outward in clockwise order.
    if side < 0:
        faces = [tuple(reversed(f)) for f in faces]
    return mesh_object(f"Ear_{suffix}", verts, faces, palette["ear"], paint)


def merge_sculpt(parts, name, voxel=.009):
    """Blend overlapping forms into a continuous skin or cloth surface."""
    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        obj.select_set(True)
    target = parts[0]
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.join()
    target.name = name
    target.data.remesh_voxel_size = voxel
    bpy.ops.object.voxel_remesh()
    smooth = target.modifiers.new("Soften joins", "SMOOTH")
    smooth.factor = .9
    smooth.iterations = 4
    bpy.ops.object.modifier_apply(modifier=smooth.name)
    for polygon in target.data.polygons:
        polygon.use_smooth = True
    decimate = target.modifiers.new("Reduce sculpt", "DECIMATE")
    decimate.ratio = .38
    return target


def arm_parts(side, suffix, skin):
    rows = (
        (.162, .009, .949, .026, .032), (.227, .006, .904, .075, .077),
        (.289, -.009, .818, .068, .067), (.350, -.031, .729, .057, .057),
        (.442, -.061, .642, .046, .046), (.511, -.076, .588, .047, .039),
        (.548, -.078, .575, .044, .034), (.574, -.080, .569, .012, .012),
    )
    def mirrored(path):
        return [(x * side, y, z, a, b) for x, y, z, a, b in path]

    parts = [sweep(f"ArmBase_{suffix}", mirrored(rows), skin)]
    fingers = (
        ((.530, -.090, .574, .031, .027), (.534, -.103, .539, .024, .022),
         (.546, -.105, .514, .016, .017), (.561, -.106, .512, .004, .005)),
        ((.543, -.085, .581, .027, .023), (.590, -.092, .554, .023, .022),
         (.617, -.087, .549, .015, .015), (.623, -.083, .554, .005, .007)),
        ((.550, -.080, .593, .025, .021), (.594, -.080, .574, .022, .020),
         (.624, -.075, .571, .013, .015), (.629, -.075, .578, .004, .007)),
        ((.552, -.060, .601, .021, .019), (.592, -.059, .590, .018, .018),
         (.609, -.058, .582, .010, .013), (.618, -.060, .588, .005, .007)),
    )
    for i, path in enumerate(fingers):
        parts.append(sweep(f"Finger{i}_{suffix}", mirrored(path), skin, sides=12))
    return parts


def leg(side, suffix, skin):
    sx = side * .174
    rows = (
        (sx, .021, .356, .035, .036), (sx, .019, .305, .089, .089),
        (sx, .020, .216, .079, .080), (sx * 1.04, .013, .121, .072, .074),
        (sx * 1.08, -.023, .070, .076, .083), (sx * 1.09, -.042, .031, .075, .090),
        (sx * 1.09, -.047, .018, .045, .063),
    )
    parts = [sweep(f"LegBase_{suffix}", rows, skin)]
    toe_ends = ((-.052, -.163), (-.016, -.178), (.021, -.172), (.059, -.149))
    for i, (offset, y_end) in enumerate(toe_ends):
        x = sx * 1.09 + offset * side
        parts.append(sweep(
            f"Toe{i}_{suffix}",
            ((x, -.050, .037, .032, .030), (x, y_end + .039, .034, .027, .029),
             (x, y_end + .015, .026, .024, .019), (x, y_end, .024, .006, .007)),
            skin, sides=12, reference=(0, 0, 1),
        ))
    obj = merge_sculpt(parts, f"Leg_{suffix}", voxel=.007)
    for vert in obj.data.vertices:
        vert.co.z = max(.002, vert.co.z - .009)
    return obj


def shorts(mat):
    hip = loft("ShortsWaist", (
        (.311, .005, -.012, .012), (.334, .223, -.189, .186),
        (.427, .285, -.236, .222), (.545, .282, -.232, .222),
        (.605, .248, -.187, .192), (.627, .005, -.001, .014),
    ), mat, sides=48)
    parts = [hip]
    for side, suffix in SIDES:
        cuff = loft(f"Cuff_{suffix}", (
            (.255, .080, -.108, .117), (.266, .126, -.148, .149),
            (.293, .146, -.158, .165), (.363, .139, -.165, .179),
            (.435, .130, -.155, .166), (.500, .075, -.070, .079),
        ), mat, sides=44)
        for vert in cuff.data.vertices:
            x, y, z = vert.co
            hem = max(0.0, min(1.0, (.333 - z) / .067))
            angle = math.atan2(y, x)
            vert.co.x += side * .151
            vert.co.z += hem * (.010 * math.cos(3 * angle + .7 * side)
                                + .009 * math.sin(5 * angle))
        parts.append(cuff)
    return merge_sculpt(parts, "Shorts", voxel=.0075)


def leaf(index, theta, length, width, sweep_angle, palette):
    """Shape broad overlapping leaves, with a folded center and curved veins."""
    def surface(t, u):
        angle = theta + sweep_angle * t
        span = width * math.sin(math.pi * t) ** .68 * (1.13 - .23 * t)
        z = .643 + .025 * abs(math.cos(theta)) - length * t
        waist = .571 + .044 * math.sin(angle)
        push = .005 + .039 * math.sin(math.pi * t) + .033 * t
        push -= .035 * math.exp(-((z - waist) / .048) ** 2)
        x = (.266 + push) * math.cos(angle) - span * u * math.sin(angle)
        y = (.215 + push) * math.sin(angle) + span * u * math.cos(angle)
        z += .013 * u * u * math.sin(math.pi * t)
        return Vector((x, y, z))

    n, across = 16, 10
    verts = []
    paint = []
    base = linear_color(("428F81", "4EA795", "56AA96")[index % 3])
    dark = linear_color("286E64")
    for layer in (1, -1):
        for i in range(n + 1):
            t = .005 + .990 * i / n
            for j in range(across + 1):
                u = 2 * j / across - 1
                point = surface(t, u)
                radial = Vector((math.cos(theta + sweep_angle * t),
                                 math.sin(theta + sweep_angle * t), 0))
                point += radial * layer * (.003 + .015 * (1 - u * u) * math.sin(math.pi * t))
                verts.append(point)
                paint.append(mix(base, dark, .27 * abs(u) ** 2 + (.29 if layer < 0 else 0)))
    stride = across + 1
    count = (n + 1) * stride
    faces = []
    for i in range(n):
        for j in range(across):
            a = i * stride + j
            quad = (a, a + stride, a + stride + 1, a + 1)
            faces.extend((quad, tuple(k + count for k in reversed(quad))))
    border = (
        list(range(stride)) + [i * stride + across for i in range(1, n + 1)]
        + list(range(count - 2, n * stride - 1, -1)) + [i * stride for i in range(n - 1, 0, -1)]
    )
    faces.extend((a, b, b + count, a + count) for a, b in
                 zip(border, (*border[1:], border[0])))
    objects = [mesh_object(f"Leaf_{index:02d}", verts, faces, palette["leaf"], paint)]

    def vein_row(t, u, radius):
        point = surface(t, u)
        radial = Vector((math.cos(theta + sweep_angle * t), math.sin(theta + sweep_angle * t), 0))
        point += radial * (.004 + .015 * (1 - u * u) * math.sin(math.pi * t))
        return (*point, radius, radius)

    vein_reference = (math.cos(theta), math.sin(theta), 0)
    for j, points in enumerate((
        ((.29, 0, .001), (.47, 0, .004), (.69, 0, .003), (.91, 0, .001)),
        ((.48, 0, .003), (.56, -.30, .0028), (.65, -.72, .001)),
        ((.64, 0, .002), (.72, .34, .0028), (.79, .72, .001)),
    )):
        objects.append(sweep(
            f"LeafVein_{index:02d}_{j}", [vein_row(*p) for p in points],
            palette["vein"], sides=7, steps=3, reference=vein_reference,
        ))
    return objects


def belt(mat):
    rows = []
    for i in range(32):
        theta = math.tau * i / 32
        sin_a = math.sin(theta)
        rows.append((.300 * math.cos(theta), (.257 - .011 * sin_a) * sin_a,
                     .571 + .044 * sin_a, .017, .017))
    parts = [sweep("Cord", rows, mat, sides=12, steps=3, cyclic=True, reference=(0, 0, 1))]
    parts.append(sweep(
        "Knot", ((-.031, -.274, .535, .009, .009), (-.016, -.288, .526, .022, .021),
                 (.014, -.290, .524, .022, .024), (.034, -.277, .527, .007, .009)),
        mat, sides=14,
    ))
    for side, suffix in SIDES:
        parts.append(sweep(
            f"CordEnd_{suffix}",
            ((.013 * side, -.286, .526, .013, .014), (.031 * side, -.296, .492, .015, .016),
             (.050 * side, -.311, .453, .015, .017), (.064 * side, -.317, .414, .015, .020),
             (.067 * side, -.315, .411, .005, .012)),
            mat,
        ))
    return parts


def build_character(palette):
    base_skin = linear_color("BCDBD1")
    rose = linear_color("EAA999")

    def cheek_paint(x, y, z):
        dx = (abs(x) - .344) / .093
        dz = (z - 1.237) / .061
        front = max(0., min(1., (-y - .105) / .12))
        weight = front * .77 * math.exp(-1.42 * (dx * dx + dz * dz))
        return mix(base_skin, rose, weight)

    groups = {}
    groups["Head"] = [loft("Head", HEAD, palette["face"], sides=112, paint=cheek_paint, face_shape=True)]
    groups["Head"].append(sweep(
        "Tuft", ((-.003, .035, 2.032, .038, .038), (-.062, .003, 2.073, .059, .056),
                 (-.076, -.026, 2.134, .064, .066), (-.048, -.039, 2.187, .059, .071),
                 (.026, .010, 2.233, .045, .048), (.061, .068, 2.268, .028, .030),
                 (.055, .104, 2.304, .015, .017), (.036, .110, 2.326, .002, .003)),
        palette["tuft"], sides=24, steps=8,
    ))
    groups["Head"].extend(ear(side, suffix, palette) for side, suffix in SIDES)
    groups["Head"].extend(face_details(palette))
    upper_body = [loft("TorsoBase", TORSO, palette["skin"])]
    for side, suffix in SIDES:
        upper_body.extend(arm_parts(side, suffix, palette["skin"]))
    torso = merge_sculpt(upper_body, "Torso", voxel=.007)
    navel = sweep(
        "Navel", ((-.010, -.221, .684, .003, .003), (-.008, -.226, .672, .007, .006),
                  (.000, -.227, .667, .007, .006), (.011, -.225, .670, .003, .003)),
        palette["fold"], sides=10,
    )
    groups["Chest"] = [torso, navel]
    groups["Hips"] = [shorts(palette["shorts"])]
    leaves = (
        (-math.pi / 2, .189, .079, -.24),
        (-1.19, .269, .093, .19), (-1.95, .271, .094, -.18),
        (-.57, .318, .093, .29), (-2.58, .323, .096, -.30),
        (.10, .276, .099, .18), (3.04, .279, .106, -.18),
        (.70, .263, .099, .19), (2.45, .257, .101, -.21),
        (1.22, .267, .108, .18), (1.87, .259, .100, -.18),
    )
    for i, (angle, length, width, bend) in enumerate(leaves):
        groups["Hips"].extend(leaf(i, angle, length, width, bend, palette))
    groups["Hips"].extend(belt(palette["rope"]))
    for side, suffix in SIDES:
        groups[f"Leg_{suffix}"] = [leg(side, suffix, palette["skin"])]
    return groups


def rig(groups):
    data = bpy.data.armatures.new("TuyulRig")
    armature = bpy.data.objects.new("TuyulRig", data)
    bpy.context.collection.objects.link(armature)
    bpy.ops.object.select_all(action="DESELECT")
    armature.select_set(True)
    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.mode_set(mode="EDIT")

    def bone(name, head, tail, parent=None):
        item = data.edit_bones.new(name)
        item.head = head
        item.tail = tail
        if parent:
            item.parent = data.edit_bones[parent]

    bone("Hips", (0, 0, .53), (0, 0, .70))
    bone("Chest", (0, 0, .70), (0, 0, 1.027), "Hips")
    bone("Head", (0, 0, 1.027), (0, .035, 1.84), "Chest")
    for side, suffix in SIDES:
        bone(f"Arm_{suffix}", (.22 * side, .006, .91), (.49 * side, -.07, .61), "Chest")
        bone(f"Leg_{suffix}", (.16 * side, .016, .37), (.18 * side, -.02, .074), "Hips")

    bpy.ops.object.mode_set(mode="OBJECT")
    for bone_name, parts in groups.items():
        for obj in parts:
            obj.parent = armature
            group = obj.vertex_groups.new(name=bone_name)
            group.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
            if obj.name in ("Torso", "Shorts"):
                is_torso = obj.name == "Torso"
                limb = "Arm" if is_torso else "Leg"
                limb_groups = {side: obj.vertex_groups.new(name=f"{limb}_{name}") for side, name in SIDES}
                for vert in obj.data.vertices:
                    x, _, z = vert.co
                    if is_torso:
                        shoulder = .177 + max(0., .93 - z) * .43
                        t = min(1., max(0., (abs(x) - shoulder) / .095))
                        weight = t * t * (3 - 2 * t)
                    else:
                        weight = min(.86, max(0.0, (.399 - z) / .151))
                    if weight:
                        group.add([vert.index], 1 - weight, "REPLACE")
                        limb_groups[1 if x >= 0 else -1].add([vert.index], weight, "REPLACE")
            modifier = obj.modifiers.new("Tuyul Rig", "ARMATURE")
            modifier.object = armature
    armature.show_in_front = True
    return armature


def point_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def studio(scene):
    scene.render.engine = "BLENDER_EEVEE" if bpy.app.version >= (5, 0) else "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("Tuyul Studio")
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = linear_color("626B7D")
    background.inputs["Strength"].default_value = 1.0

    studio_collection = bpy.data.collections.new("Preview Studio")
    scene.collection.children.link(studio_collection)
    for name, position, energy, size in (
        ("Key", (-3.1, -4.0, 4.1), 223, 4.8),
        ("Face Fill", (3.0, -4.0, 2.45), 140, 4.1),
        ("Front Bounce", (0, -3.35, .55), 60, 3.6),
        ("Back Softbox", (-2.3, 3.0, 3.3), 214, 4.8),
        ("Side Softbox", (3.4, 2.0, 1.85), 150, 4.3),
        ("Back Bounce", (0, 3.4, .72), 44, 3.4),
    ):
        data = bpy.data.lights.new(name, "AREA")
        data.energy, data.size = energy, size
        light = bpy.data.objects.new(name, data)
        studio_collection.objects.link(light)
        light.location = position
        point_at(light, (0, 0, 1.16))

    views = {}
    for name, loc in (
        ("Front", (0, -7, 1.16)), ("Side", (-7, 0, 1.16)), ("Back", (0, 7, 1.16)),
    ):
        data = bpy.data.cameras.new(name)
        data.type = "ORTHO"
        data.ortho_scale = 2.81
        camera = bpy.data.objects.new(name, data)
        studio_collection.objects.link(camera)
        camera.location = loc
        point_at(camera, (0, 0, 1.16))
        views[name] = camera
    return views


def main():
    ART.mkdir(parents=True, exist_ok=True)
    GLB.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    groups = build_character(materials())
    armature = rig(groups)
    bpy.ops.object.select_all(action="DESELECT")
    armature.select_set(True)
    for obj in (obj for group in groups.values() for obj in group):
        obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=str(GLB), export_format="GLB", use_selection=True, export_apply=True,
    )
    bpy.ops.object.select_all(action="DESELECT")

    scene = bpy.context.scene
    cameras = studio(scene)
    for view, filename in (("Front", "tuyul.png"), ("Side", "tuyul_side.png"), ("Back", "tuyul_back.png")):
        scene.camera = cameras[view]
        scene.render.filepath = str(ART / filename)
        bpy.ops.render.render(write_still=True)

    scene.camera = cameras["Front"]
    scene.render.filepath = "//tuyul.png"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_perspective = "CAMERA"
                view.overlay.show_overlays = False
                view.shading.color_type = "MATERIAL"
    bpy.ops.wm.save_as_mainfile(filepath=str(ART / "Tuyul.blend"))


if __name__ == "__main__":
    main()
