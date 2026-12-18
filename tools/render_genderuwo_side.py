#!/usr/bin/env python3
"""Build the right-facing Genderuwo rig and render game atlases with VectorCraft MCP."""

from collections import Counter
from dataclasses import dataclass
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from build_genderuwo_vector import (
    BROWN, CLOTH, EYE, EYE_L, FUR, FUR_D, FUR_GLOW, FUR_L, GOLD, GOLD_L,
    INK, IVORY, IVORY_D, MCP, MUZZLE, MUZZLE_D, ellipse, path,
)
from render_genderuwo_vector_animations import Motion, move

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "art" / "genderuwo"
GAME = ROOT / "assets" / "characters" / "enemies" / "genderuwo"
SIZE = 512
CELL = 256
GROUND = 466
Point = tuple[float, float]

# Paths use the same palette as the front artwork. The two sets of limbs use
# different values so the forward stride is readable at gameplay scale.
BODY = [
    path("M 247 231 C 215 217 182 226 167 254 L 156 252 L 161 269 L 145 278 "
         "L 158 283 L 149 300 L 163 297 C 164 324 180 344 207 358 "
         "C 227 369 266 366 280 349 C 296 329 297 305 288 284 "
         "C 286 260 269 241 247 231 Z", "Punggung dan dada", FUR),
    path("M 169 270 C 154 324 188 350 211 359 C 233 367 264 364 280 349 "
         "C 249 354 228 345 216 328 C 194 324 175 309 169 270 Z",
         "Bayangan badan", FUR_D, None),
    path("M 233 240 C 212 230 191 237 180 255 L 200 247 L 195 258 "
         "C 212 251 226 252 238 255 Z", "Cahaya punggung", FUR_L, None),
    path("M 272 268 C 283 279 288 296 287 310 L 279 305 L 283 326 "
         "C 272 314 264 295 262 279 Z", "Bulu dada", FUR_L, None),
]

HEAD = [
    path("M 252 140 C 271 126 283 99 282 76 C 297 90 306 112 299 132 "
         "L 290 150 Z", "Tanduk jauh", IVORY_D),
    path("M 174 194 L 158 176 L 179 179 L 163 156 L 184 164 C 190 137 225 126 "
         "251 135 L 264 125 L 263 139 C 290 142 310 159 320 177 "
         "L 321 193 L 332 207 L 322 229 C 307 250 284 264 254 263 "
         "L 239 275 L 237 262 L 210 269 L 214 256 L 186 254 L 196 245 "
         "L 172 233 L 186 226 L 166 211 L 183 207 Z", "Siluet kepala", FUR),
    path("M 193 183 C 211 147 250 145 281 156 L 250 159 L 262 167 "
         "L 224 166 L 234 177 L 205 178 Z", "Cahaya dahi", FUR_L, None),
    path("M 189 215 C 210 220 216 235 242 236 C 265 258 297 244 311 233 "
         "C 301 254 273 263 254 259 L 239 269 L 235 257 L 214 264 "
         "L 216 252 L 193 251 L 202 244 L 179 233 L 193 227 Z",
         "Bayangan rahang", FUR_D, None),
    path("M 212 180 C 196 160 188 144 194 131 C 214 133 233 143 243 159 "
         "C 242 175 226 186 212 180 Z", "Telinga dekat", FUR_D, width=5),
    path("M 210 174 C 202 162 199 151 200 141 C 217 148 230 156 232 165 "
         "C 227 173 218 176 210 174 Z", "Dalam telinga", MUZZLE_D, None),
    path("M 217 146 C 199 131 194 96 207 68 C 209 100 228 112 247 125 "
         "C 246 139 231 152 217 146 Z", "Tanduk dekat", IVORY),
    path("M 201 108 C 207 125 220 135 235 138 L 229 144 C 217 150 210 136 204 126 Z",
         "Bayangan tanduk", IVORY_D, None),
    path("M 205 120 C 211 121 217 120 223 117 M 211 132 C 220 132 226 129 229 125",
         "Gurat tanduk", None, IVORY_D, 3),
    path("M 277 175 C 289 169 304 173 313 181 C 319 187 314 196 319 201 "
         "L 337 200 C 353 201 355 215 349 225 L 343 232 C 348 241 337 252 319 256 "
         "C 301 261 277 252 271 237 L 266 219 C 264 202 269 184 277 175 Z",
         "Moncong", MUZZLE, width=5.5),
    path("M 274 223 C 288 236 305 244 339 235 C 333 249 316 254 302 251 "
         "C 288 247 280 241 274 223 Z", "Bayangan moncong", MUZZLE_D, None),
    path("M 288 228 C 301 242 320 243 343 232 C 327 246 299 247 288 228 Z",
         "Mulut", INK, width=3),
    path("M 314 240 C 315 231 311 223 309 219 C 320 222 326 229 325 237 Z",
         "Taring", IVORY, width=3),
    path("M 332 201 C 341 197 352 200 354 206 C 355 212 347 216 340 218 "
         "C 334 215 330 208 332 201 Z", "Hidung", INK, width=3),
    path("M 337 205 C 341 203 346 204 349 205", "Kilau hidung", None, FUR_GLOW, 2.4),
    path("M 271 184 C 282 174 300 174 313 185", "Alis", None, INK, 9),
]

EYES = [
    path("M 274 190 C 287 184 303 184 311 192 C 307 206 289 212 280 203 Z",
         "Rongga mata", INK, width=4),
    path("M 280 191 C 292 187 303 188 308 193 C 305 202 293 207 285 202 Z",
         "Iris ambar", EYE, None),
    ellipse(298, 195.5, 7, 13, "Pupil", INK),
    ellipse(300, 192.3, 4, 4, "Kilau mata", EYE_L),
]

BATIK = [
    path("M 180 346 C 205 356 252 349 280 334 L 289 378 L 278 385 L 268 380 "
         "L 254 397 L 237 387 L 221 400 L 200 386 L 184 390 Z", "Kain batik", CLOTH),
    path("M 184 356 C 198 369 213 380 221 395 L 201 383 L 187 385 Z",
         "Lipatan batik", BROWN, None),
    path("M 188 380 L 201 376 L 220 391 L 235 378 L 253 388 L 267 373 L 279 375",
         "Tepi emas", None, GOLD, 4),
    path("M 183 345 C 217 351 253 345 280 333 L 283 346 "
         "C 254 360 215 367 184 359 Z", "Sabuk", BROWN, width=4.5),
    path("M 185 351 C 218 358 252 350 281 339", "Lis sabuk", None, GOLD, 3),
    path("M 260 351 L 273 360 L 266 376 L 251 370 Z", "Motif wajik", GOLD, BROWN, 3),
    path("M 260 357 L 267 361 L 264 368 L 257 366 Z", "Isi wajik", GOLD_L, None),
    path("M 222 372 C 217 362 208 368 218 376 C 225 382 234 376 230 370 C 228 366 224 369 222 372",
         "Motif bunga", None, GOLD, 3),
]


@dataclass(frozen=True)
class Side:
    name: str
    shoulder: Point
    hip: Point
    color: str
    light: str


FAR = Side("Jauh", (265, 258), (226, 334), FUR_D, FUR)
NEAR = Side("Dekat", (224, 266), (251, 334), FUR, FUR_L)
ARM = (88, 77)
LEG = (62, 55)
HIP = (244, 334)
NECK = (249, 247)


def plus(a: Point, b: Point) -> Point:
    return a[0] + b[0], a[1] + b[1]


def minus(a: Point, b: Point) -> Point:
    return a[0] - b[0], a[1] - b[1]


def rotate(point: Point, angle: float) -> Point:
    theta = radians(angle)
    x, y = point
    return x * cos(theta) - y * sin(theta), x * sin(theta) + y * cos(theta)


def draw_local(origin, name, color, d, stroke=INK, width=5.5):
    """Translate an absolute local path into the neutral document coordinates."""
    coordinate = 0
    translated = []
    for token in d.split():
        if token.isalpha():
            coordinate = 0
            translated.append(token)
        else:
            translated.append(f"{float(token) + origin[coordinate % 2]:g}")
            coordinate += 1
    return path(" ".join(translated), name, color, stroke, width)


def limbs(side, arm):
    root = side.shoulder if arm else side.hip
    first, second = ARM if arm else LEG
    joint = plus(root, (0, first))
    tip = plus(joint, (0, second))
    if arm:
        return {
            "Bahu": [
                draw_local(root, "Bahu", side.color, "M -25 0 C -23 -25 10 -31 29 -9 "
                           "C 40 3 32 29 22 43 L 19 67 L 24 79 C 28 98 4 109 -15 97 "
                           "C -33 91 -34 72 -32 64 L -40 67 L -34 52 L -40 45 "
                           "L -30 43 C -33 23 -33 9 -25 0 Z"),
                draw_local(root, "Cahaya bahu", side.light, "M -28 10 C -26 -11 -5 -20 13 -16 "
                           "C 3 -4 -2 12 -6 30 L -18 38 L -16 24 L -26 32 Z", None),
            ],
            "Lengan": [
                draw_local(joint, "Lengan bawah", side.color, "M -20 -10 C -11 -23 13 -22 24 -7 "
                           "C 35 12 20 38 19 57 L 21 78 C 13 96 -10 96 -22 78 "
                           "L -29 59 L -23 60 L -32 42 L -24 44 C -34 23 -31 2 -20 -10 Z"),
                draw_local(joint, "Bayangan lengan", FUR_D, "M 20 -9 C 31 7 26 28 18 44 "
                           "L 17 69 L -1 72 C 12 43 11 22 20 -9 Z", None),
                draw_local(joint, "Garis bulu", None, "M -19 13 C -23 28 -18 40 -17 47",
                           side.light, 4),
            ],
            "Tangan": [
                draw_local(tip, "Kepalan", side.color, "M -22 -8 C -14 -20 3 -16 12 -13 "
                           "L 21 -3 L 20 2 C 32 4 33 17 21 23 C 5 26 -15 24 -23 15 Z"),
                draw_local(tip, "Lipatan jari", None, "M 19 3 C 12 5 5 3 4 10 M 21 12 "
                           "C 16 14 9 13 7 18", INK, 3),
                draw_local(tip, "Cakar tangan", IVORY, "M -7 16 L 1 18 L -1 23 "
                           "C -5 22 -7 20 -7 16 Z", INK, 2),
            ],
        }

    return {
        "Paha": [
            draw_local(root, "Paha", side.color, "M -27 -10 C -22 -31 20 -31 31 -10 "
                       "C 42 8 28 26 25 43 L 24 68 C 18 83 -12 80 -21 68 "
                       "C -34 58 -37 33 -29 16 Z"),
        ],
        "Betis": [
            draw_local(joint, "Betis", side.color, "M -21 -11 C -14 -19 17 -18 23 -7 "
                       "C 26 10 16 26 16 42 L 17 54 C 8 65 -13 67 -23 53 "
                       "L -28 39 L -23 42 L -29 22 L -23 23 C -28 5 -25 -5 -21 -11 Z"),
            draw_local(joint, "Cahaya betis", side.light, "M -17 2 C -7 -4 9 -3 13 3 "
                       "C 11 13 5 19 6 27 L -3 19 L -11 30 C -17 19 -18 12 -17 2 Z", None),
        ],
        "Kaki": [
            draw_local(tip, "Telapak", side.color, "M -19 -8 C -15 -20 10 -22 19 -9 "
                       "L 25 -3 C 34 -4 47 0 47 8 C 46 15 27 14 13 14 L -12 14 "
                       "C -25 11 -24 0 -19 -8 Z"),
            draw_local(tip, "Cakar kaki", IVORY_D if side is FAR else IVORY,
                       "M 30 2 C 36 0 44 4 45 8 L 42 11 L 31 11 Z", INK, 2.5),
        ],
    }


def limb_layers(side, arm):
    return [(f"{side.name} {part}", paths) for part, paths in limbs(side, arm).items()]


LAYERS = [
    *limb_layers(FAR, True), *limb_layers(FAR, False), *limb_layers(NEAR, False),
    ("Badan", BODY), ("Batik", BATIK), ("Kepala", HEAD), ("Mata", EYES),
    *limb_layers(NEAR, True),
]


@dataclass(frozen=True)
class Pose:
    hip: Point = (0, 0)
    lean: float = 0
    nod: float = 0
    near_hand: Point = (224, 421)
    far_hand: Point = (280, 415)
    near_foot: Point = (240, 449)
    far_foot: Point = (273, 449)
    eye: float = 1
    fall: float = 0


def gait(index, charging):
    phase = index / 8
    reach = 57 if charging else 39
    lift = 32 if charging else 22

    def foot(t, center):
        if t < 0.5:
            return center + reach * (1 - 4 * t), 449
        swing = 2 * (t - 0.5)
        return center + reach * (-1 + 2 * swing), 449 - lift * sin(pi * swing)

    swing = cos(2 * pi * phase)
    near = foot(phase, 247)
    far = foot((phase + 0.5) % 1, 247)
    return Pose(
        hip=(5 if charging else 0, (12 if charging else 7) + 5 * cos(4 * pi * phase)),
        lean=17 if charging else 6, nod=2 * sin(2 * pi * phase),
        near_hand=(251 - swing * (61 if charging else 42), (382 if charging else 408) - 12 * abs(swing)),
        far_hand=(275 + swing * (63 if charging else 42), (376 if charging else 408) - 12 * abs(swing)),
        near_foot=near, far_foot=far, eye=0.69 if charging else 0.94,
    )


READY = [(0, 0, 3, (224, 421), (280, 415)), (-6, 7, 5, (267, 402), (310, 387)),
         (-8, 5, 2, (318, 337), (349, 314)), (-9, 1, -3, (338, 251), (351, 222)),
         (-10, 1, -8, (286, 135), (335, 150)), (-10, 0, -12, (247, 104), (307, 112))]
STRIKE = [(2, 3, -1, (317, 159), (356, 168)), (13, 8, 15, (396, 261), (403, 296)),
          (23, 33, 32, (378, 441), (401, 433)), (19, 36, 31, (371, 437), (395, 429)),
          (12, 29, 23, (351, 421), (370, 419)), (4, 20, 13, (308, 415), (339, 414)),
          (0, 11, 6, (267, 415), (302, 417))]


def attack(values, eye=1):
    x, y, lean, near, far = values
    return Pose((x, y), lean, 0, near, far, (270, 449), (219, 449), eye)


WINDUP = [attack(values) for values in READY]
ANIMATIONS = {
    "idle": (4, [Pose(hip=(0, y), nod=a, eye=eye)
                 for y, a, eye in [(4, 0, 1), (2, -1, 1), (0, -1.5, 1), (1, -0.5, 0.5),
                                   (3, 0, 0.07), (5, 1, 0.65), (6, 1.6, 1), (5, 0.7, 1)]]),
    "walk": (4, [gait(i, False) for i in range(8)]),
    "charge": (4, [gait(i, True) for i in range(8)]),
    "attack_anticipation": (3, WINDUP),
    "slam_attack": (4, [WINDUP[-1]] + [attack(values, eye) for values, eye in
                                      zip(STRIKE, (1, 0.86, 0.52, 0.62, 0.74, 0.85, 0.92))]),
    "hurt": (4, [Pose(hip=(-x, y), lean=-a, nod=-a / 3, near_hand=(225 - x, 403 - x),
                      far_hand=(279 - x, 393 - x), eye=eye)
                 for x, y, a, eye in [(8, 7, 8, 0.55), (20, 12, 18, 0.07),
                                      (12, 9, 12, 0.36), (5, 7, 5, 0.84)]]),
    "stunned": (3, [Pose(hip=(x, 14 + y), lean=8, nod=x * 1.4,
                         near_hand=(237 + x, 430), far_hand=(288 + x, 426), eye=0.43 + y / 45)
                    for x, y in [(0, 0), (4, 2), (5, 5), (0, 7), (-5, 5), (-4, 2)]]),
    "death": (5, [Pose(hip=(-x, y), lean=-5 + y / 4, nod=y / 4,
                       near_hand=(220 + y * 1.4, 410 - y / 2), far_hand=(278 + y, 402 - y / 2),
                       eye=eye, fall=fall)
                  for x, y, eye, fall in [(4, 6, 0.64, 0), (12, 10, 0.38, 4), (16, 15, 0.08, 11),
                                           (13, 22, 0.05, 22), (10, 26, 0.05, 38), (8, 29, 0.05, 56),
                                           (6, 33, 0.05, 75), (5, 37, 0.05, 88), (5, 39, 0.05, 84),
                                           (5, 40, 0.05, 86)]]),
}


def bone_angle(a, b):
    dx, dy = minus(b, a)
    return degrees(atan2(-dx, dy))


def solve_limb(start, target, lengths, bend):
    """Find the elbow or knee for a fixed-length pair of bones."""
    first, second = lengths
    dx, dy = minus(target, start)
    distance = hypot(dx, dy)
    ux, uy = dx / distance, dy / distance
    reach = min(distance, first + second - 0.25)
    along = (first**2 - second**2 + reach**2) / (2 * reach)
    offset = sqrt(max(0, first**2 - along**2)) * bend
    joint = plus(start, (ux * along + uy * offset, uy * along - ux * offset))
    end = plus(start, (ux * reach, uy * reach))
    return joint, end


def place(call, ids, source, dest, angle=0):
    dx, dy = minus(dest, source)
    # Pose angles follow the image axes. VectorCraft uses counterclockwise angles.
    move(call, ids, source, Motion(dx, dy, -angle))


def apply_pose(call, parts, pose):
    def body_point(point):
        return plus(plus(HIP, pose.hip), rotate(minus(point, HIP), pose.lean))

    for part in ("Badan", "Batik"):
        place(call, parts[part], HIP, body_point(HIP), pose.lean)

    if pose.eye < 1:
        move(call, parts["Mata"], (295, 195), Motion(height=100 * pose.eye))
        if pose.eye < 0.15:
            call("set_paint", {"ids": parts["Mata"], "fill": INK})
    place(call, parts["Kepala"] + parts["Mata"], NECK, body_point(NECK), pose.lean + pose.nod)

    for side, foot, hand in ((FAR, pose.far_foot, pose.far_hand), (NEAR, pose.near_foot, pose.near_hand)):
        for rest, target, lengths, bend, names in (
            (side.hip, foot, LEG, 1, ("Paha", "Betis", "Kaki")),
            (side.shoulder, hand, ARM, -1, ("Bahu", "Lengan", "Tangan")),
        ):
            start = body_point(rest)
            joint, end = solve_limb(start, target, lengths, bend)
            place(call, parts[f"{side.name} {names[0]}"], rest, start, bone_angle(start, joint))
            place(call, parts[f"{side.name} {names[1]}"], plus(rest, (0, lengths[0])), joint, bone_angle(joint, end))
            hand_angle = bone_angle(joint, end) * 0.42 if bend == -1 and end[1] < 428 else 0
            place(call, parts[f"{side.name} {names[2]}"], plus(rest, (0, sum(lengths))), end, hand_angle)

    if pose.fall:
        ids = [ident for layer in parts.values() for ident in layer]
        place(call, ids, (256, 277), (256, 277), pose.fall)
        boxes = [layer["bounds"] for layer in call("doc_inspect", {"depth": 0})["layers"]]
        left = min(box["x"] for box in boxes)
        right = max(box["x"] + box["width"] for box in boxes)
        bottom = max(box["y"] + box["height"] for box in boxes)
        move(call, ids, (256, 277), Motion(max(13 - left, 0) - max(right - 499, 0), 463 - bottom))


def stun_stars(call, index):
    call("command_run", {"id": "layer.new", "params": {"name": "Bintang stun"}})
    for i in range(3):
        angle = index * pi / 3 + i * 2 * pi / 3
        x, y = 272 + 77 * cos(angle), 62 + 12 * sin(angle)
        size = 10 + 2 * sin(angle)
        mark = draw_local((x, y), "Bintang", EYE_L,
                          f"M 0 {-size} L 3 -3 L {size} 0 L 3 3 L 0 {size} L -3 3 L {-size} 0 L -3 -3 Z",
                          BROWN, 2.4)
        call(mark["id"], mark["params"])


def build_rig(call, native):
    call("command_run", {"id": "file.new", "params": {
        "name": "Genderuwo · Profil Kanan", "width": SIZE, "height": SIZE, "units": "Pixels",
    }})
    for index, (name, steps) in enumerate(LAYERS):
        call("command_run", {"id": "layer.setProps" if index == 0 else "layer.new", "params": {"name": name}})
        call("command_batch", {"atomic": True, "label": name, "steps": steps})
    document = call("doc_inspect", {})
    parts = {layer["name"]: [node["id"] for node in layer["children"]] for layer in document["layers"]}
    expected = {name: len(steps) for name, steps in LAYERS}
    if {name: len(ids) for name, ids in parts.items()} != expected:
        raise RuntimeError("Bagian rig profil Genderuwo tidak lengkap")
    call("save_file", {"path": str(native)})


def render_frame(call, native, png, state, index, pose):
    call("open_file", {"path": str(native)})
    document = call("doc_inspect", {})
    parts = {layer["name"]: [node["id"] for node in layer["children"]] for layer in document["layers"]}
    apply_pose(call, parts, pose)
    if state == "stunned":
        stun_stars(call, index)
    call("export", {"path": str(png), "scale": 1})
    with Image.open(png) as opened:
        frame = opened.convert("RGBA")
    bounds = frame.getchannel("A").getbbox()
    if frame.size != (SIZE, SIZE) or not bounds or min(bounds[:2]) < 6 or max(bounds[2:]) > SIZE - 6:
        raise RuntimeError(f"Frame terpotong: {state} #{index + 1}, {bounds}")
    if abs(bounds[3] - GROUND) > 1:
        raise RuntimeError(f"Pijakan meleset: {state} #{index + 1}, {bounds[3]} vs {GROUND}")
    return frame.resize((CELL, CELL), Image.Resampling.LANCZOS)


def main():
    mcp = MCP()
    calls = Counter()

    def call(tool, args):
        calls[tool] += 1
        return mcp.call_json(tool, args)

    try:
        with TemporaryDirectory(prefix="genderuwo-side-") as staging:
            directory = Path(staging)
            native = directory / "genderuwo_profil.vectorcraft"
            build_rig(call, native)
            windup_end = None
            for state, (columns, poses) in ANIMATIONS.items():
                sheet = Image.new("RGBA", (CELL * columns, CELL * (len(poses) // columns)))
                unique = set()
                calls.clear()
                for index, pose in enumerate(poses):
                    frame = render_frame(call, native, directory / "frame.png", state, index, pose)
                    pixels = frame.tobytes()
                    if state == "attack_anticipation" and index == len(poses) - 1:
                        windup_end = pixels
                    if state == "slam_attack" and index == 0 and pixels != windup_end:
                        raise RuntimeError("Pose akhir ancang-ancang dan awal slam berbeda")
                    unique.add(pixels)
                    sheet.paste(frame, (index % columns * CELL, index // columns * CELL))
                if len(unique) != len(poses):
                    raise RuntimeError(f"Frame duplikat: {state}")
                sheet.save(directory / f"enemy_genderuwo_side_{state}.png", optimize=True)
                print(f"{state}: {len(poses)} frame | MCP {dict(calls)}", flush=True)

            ART.mkdir(parents=True, exist_ok=True)
            (ART / native.name).write_bytes(native.read_bytes())
            for sheet in directory.glob("enemy_genderuwo_side_*.png"):
                (GAME / sheet.name).write_bytes(sheet.read_bytes())
    finally:
        mcp.p.stdin.close()
        mcp.p.wait(timeout=10)


if __name__ == "__main__":
    main()
