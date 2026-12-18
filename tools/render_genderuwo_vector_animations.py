#!/usr/bin/env python3
"""Render animasi Genderuwo dari dokumen VectorCraft melalui MCP lokal."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass
from math import cos, pi, sin
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from build_genderuwo_vector import INK, MCP

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "art" / "genderuwo"
SIZE = 512
GROUND = 484.1  # Batas geometri telapak; garis tepi mencapai y=488.


@dataclass(frozen=True)
class Motion:
    x: float = 0
    y: float = 0
    angle: float = 0
    width: float = 100
    height: float = 100


@dataclass(frozen=True)
class Pose:
    head: Motion = Motion()
    body: Motion = Motion()
    cloth: Motion = Motion()
    left_arm: Motion = Motion()
    right_arm: Motion = Motion()
    left_foot: Motion = Motion()
    right_foot: Motion = Motion()
    whole: Motion = Motion()
    eyes: tuple[float, float] = (1, 1)
    gaze: float = 0
    ground_align: bool = False


def locomotion(index, charging):
    phase = index * pi / 4
    stride = cos(phase)
    step = sin(phase)
    lift = 43 if charging else 26
    reach = 34 if charging else 20
    swing = 28 if charging else 15
    bob = abs(step) * (11 if charging else 6)
    lean = 1 if charging else 0

    return Pose(
        head=Motion(6 + 17 * lean + 3 * stride, 15 * lean - bob, -3 - 7 * lean + 3 * step, 95 - 2 * lean),
        body=Motion(5 + 8 * lean, 7 * lean - bob / 2, -2 - 5 * lean, 102 + 3 * lean, 100 - lean * 3),
        cloth=Motion(3 + 5 * lean, -bob / 3, -2 - 3 * lean + step * 3),
        left_arm=Motion(4 + lean * 6, -bob / 2, -4 + swing * stride, 94 - 4 * lean, 99 - 4 * stride),
        right_arm=Motion(2 + lean * 7, -bob / 2, -2 - swing * stride, 102, 101 + 4 * stride),
        left_foot=Motion(reach * stride, -lift * max(0, step), -stride * (14 + 8 * lean), 96, 100),
        right_foot=Motion(-reach * stride, lift * min(0, step), stride * (14 + 8 * lean), 103, 100),
        eyes=(0.64, 0.78) if charging else (0.91, 1),
        gaze=4 + 2 * lean,
    )


def attack_pose(angle, crouch=0, impact=0):
    # Pendekkan proyeksi lengan saat melintang; telapak tetap di dalam sel.
    arm_depth = 100 - 37 * sin(angle * pi / 180) + impact * 5
    arm_y = crouch / 3 + impact * 17
    return Pose(
        head=Motion(0, crouch + 17 * impact, 0, 100 + 9 * impact, 100 - 9 * impact),
        body=Motion(0, crouch / 2 + 8 * impact, 0, 100 + 9 * impact, 100 - 10 * impact),
        cloth=Motion(0, impact * 4, 0, 100 + 3 * impact, 100 - 4 * impact),
        left_arm=Motion(6 * sin(angle * pi / 180), arm_y, -angle, 100 + 3 * impact, arm_depth),
        right_arm=Motion(-6 * sin(angle * pi / 180), arm_y, angle, 100 + 3 * impact, arm_depth),
        left_foot=Motion(-4 * impact),
        right_foot=Motion(4 * impact),
        eyes=(1 - 0.6 * impact, 1 - 0.6 * impact),
    )


WINDUP = [attack_pose(a, y) for a, y in [(0, 0), (28, 8), (63, 7), (98, 2), (124, -6), (145, -12)]]
SLAM = [WINDUP[-1]] + [
    attack_pose(a, y, force)
    for a, y, force in [(112, -5, 0), (48, 5, 0.14), (0, 13, 1),
                        (11, 15, 0.62), (19, 11, 0.35), (12, 7, 0.14), (4, 4, 0)]
]


def hurt_pose(recoil, tilt, eye):
    return Pose(
        head=Motion(-recoil, 8 + recoil / 3, tilt, 100 + recoil / 5, 100 - recoil / 3),
        body=Motion(-recoil / 3, 4 + recoil / 4, tilt / 3, 100 + recoil / 5, 100 - recoil / 4),
        cloth=Motion(-recoil / 3, 2, tilt / 2),
        left_arm=Motion(-recoil / 4, -recoil / 3, -tilt * 1.4),
        right_arm=Motion(-recoil / 2, -recoil / 3, 1.5 * tilt),
        left_foot=Motion(-recoil / 4, 0, tilt / 5),
        eyes=(eye, min(1, eye + 0.18)),
    )


def stun_pose(index):
    rhythm = index * pi / 3
    shift = sin(rhythm)
    nod = cos(rhythm)
    return Pose(
        head=Motion(shift * 10, 17 + nod * 5, shift * 8, 102, 98),
        body=Motion(shift * 4, 6 + nod * 3, shift * 2, 103, 97),
        cloth=Motion(shift * 3, 2, shift * 2),
        left_arm=Motion(0, 5, -6 + shift * 5),
        right_arm=Motion(0, 5, 6 + shift * 5),
        eyes=(0.42 + nod * 0.16, 0.56 - nod * 0.14),
        gaze=shift * 4,
    )


def death_pose(angle, slump, collapse):
    return Pose(
        head=Motion(8 * collapse, 16 * slump, -8 * slump, 100, 100 - slump * 3),
        body=Motion(0, 7 * slump, 0, 103, 100 - 6 * slump),
        cloth=Motion(3 * collapse, 5 * slump, -8 * collapse),
        left_arm=Motion(-5 * slump, 4 * slump, -24 * slump + 37 * collapse),
        right_arm=Motion(7 * slump, -6 * slump, 31 * slump - 52 * collapse),
        left_foot=Motion(-5 * slump, -4 * collapse, -18 * collapse),
        right_foot=Motion(8 * slump, -8 * collapse, 21 * collapse),
        whole=Motion(angle=angle, width=100 - 6 * collapse, height=100 - 7 * collapse),
        eyes=(1 - slump * 0.95, 1 - slump * 0.95),
        ground_align=True,
    )


# Kolom membagi jumlah frame agar tiap sel dalam atlas terisi.
ANIMATIONS = {
    "walk": (9, 4, [locomotion(i, False) for i in range(8)]),
    "charge": (13, 4, [locomotion(i, True) for i in range(8)]),
    "attack_anticipation": (10, 3, WINDUP),
    "slam_attack": (13, 4, SLAM),
    "hurt": (12, 4, [hurt_pose(x, a, eye) for x, a, eye in
                     [(9, 6, 0.48), (27, 12, 0.05), (15, 5, 0.36), (5, 1, 0.74)]]),
    "stunned": (9, 3, [stun_pose(i) for i in range(6)]),
    "death": (11, 5, [death_pose(a, s, c) for a, s, c in
                       [(0, 0, 0), (7, 0.42, 0), (3, 0.79, 0), (-9, 1, 0.1), (-25, 1, 0.32),
                        (-48, 1, 0.65), (-75, 1, 0.89), (-86, 1, 1), (-79, 1, 0.96), (-82, 1, 0.99)]]),
}


def rig_parts(document):
    layers = {layer["name"]: layer["children"] for layer in document["layers"]}
    body = {node["name"]: node["id"] for node in layers["1 Bulu & Tubuh"]}
    face = {node["name"]: node["id"] for node in layers["2 Wajah"]}
    cloth = [node["id"] for node in layers["3 Kain Batik"]]
    arms = {}
    feet = {}
    eyes = {}
    pupils = {}
    for side in ("Kiri", "Kanan"):
        arms[side] = [
            ident for name, ident in body.items()
            if name.endswith(side) and name.startswith(("Lengan", "Bayangan Lengan", "Cahaya Bahu",
                                                         "Cahaya Lengan", "Lipatan Jari", "Cakar Tangan"))
        ]
        feet[side] = [
            ident for name, ident in body.items()
            if name.endswith(side) and name.startswith(("Kaki", "Cahaya Telapak", "Cakar Kaki"))
        ]
        eye_names = ("Rongga Mata", "Mata Ambar", "Cahaya Ambar", "Pupil", "Kilau Mata")
        eyes[side] = [face[f"{name} {side}"] for name in eye_names]
        pupils[side] = [face[f"Pupil {side}"], face[f"Kilau Mata {side}"]]

    torso = [body[name] for name in ("Badan", "Bulu Dada", "Bulu Di Bawah Dagu")]
    used = set(torso + arms["Kiri"] + arms["Kanan"] + feet["Kiri"] + feet["Kanan"])
    head = [ident for ident in body.values() if ident not in used] + list(face.values())
    return head, torso, cloth, arms, feet, eyes, pupils


def move(call, ids, pivot, motion):
    if motion.width != 100 or motion.height != 100 or motion.angle:
        call("transform", {"ids": ids, "origin": list(pivot), "scaleX": motion.width,
                           "scaleY": motion.height, "rotate": motion.angle})
    if motion.x or motion.y:
        call("transform", {"ids": ids, "dx": motion.x, "dy": motion.y})


def align_fall(call, ids):
    layers = call("doc_inspect", {"depth": 0})["layers"]
    boxes = [layer["bounds"] for layer in layers]
    left = min(box["x"] for box in boxes)
    right = max(box["x"] + box["width"] for box in boxes)
    bottom = max(box["y"] + box["height"] for box in boxes)
    x = max(12 - left, 0) - max(right - 500, 0)
    move(call, ids, (256, GROUND), Motion(x, GROUND - bottom))


def align_steps(call, feet, pose):
    nodes = call("doc_inspect", {"ids": feet["Kiri"] + feet["Kanan"]})["nodes"]
    bounds = {node["id"]: node["bounds"] for node in nodes}
    for side, foot in (("Kiri", pose.left_foot), ("Kanan", pose.right_foot)):
        bottom = max(bounds[ident]["y"] + bounds[ident]["height"] for ident in feet[side])
        call("transform", {"ids": feet[side], "dy": GROUND + foot.y - bottom})


def apply_pose(call, document, pose, locomotion_state):
    head, torso, cloth, arms, feet, eyes, pupils = rig_parts(document)
    all_ids = head + torso + cloth + arms["Kiri"] + arms["Kanan"] + feet["Kiri"] + feet["Kanan"]
    for side, eye_x, openness in zip(("Kiri", "Kanan"), (205, 307), pose.eyes):
        if pose.gaze and openness > 0.3:
            move(call, pupils[side], (eye_x, 204), Motion(pose.gaze))
        if openness < 1:
            move(call, eyes[side], (eye_x, 204), Motion(height=openness * 100))
        if openness < 0.18:
            call("set_paint", {"ids": eyes[side], "fill": INK})

    move(call, feet["Kiri"], (201, 410), pose.left_foot)
    move(call, feet["Kanan"], (311, 410), pose.right_foot)
    if locomotion_state:
        align_steps(call, feet, pose)
    move(call, torso, (256, 405), pose.body)
    move(call, arms["Kiri"], (152, 276), pose.left_arm)
    move(call, arms["Kanan"], (360, 276), pose.right_arm)
    move(call, head, (256, 275), pose.head)
    move(call, cloth, (256, 395), pose.cloth)
    move(call, all_ids, (256, 263), pose.whole)
    if pose.ground_align:
        align_fall(call, all_ids)


def mark(call, d, name, fill, stroke, width):
    return call("draw_path", {"d": d, "name": name, "fill": fill,
                              "stroke": stroke, "strokeWidth": width, "join": "round", "cap": "round"})


def effects(call, animation, index):
    if animation == "stunned":
        call("command_run", {"id": "layer.new", "params": {"name": "Bintang Stun"}})
        phase = index * pi / 3
        for i in range(3):
            angle = phase + (i * 2 * pi / 3)
            x = 256 + 91 * cos(angle)
            y = 45 + 14 * sin(angle)
            size = 10 + 3 * sin(angle)
            points = [(x, y - size), (x + size * 0.26, y - size * 0.27),
                      (x + size, y), (x + size * 0.26, y + size * 0.27),
                      (x, y + size), (x - size * 0.26, y + size * 0.27),
                      (x - size, y), (x - size * 0.26, y - size * 0.27)]
            d = "M " + " L ".join(f"{px:.2f} {py:.2f}" for px, py in points) + " Z"
            mark(call, d, f"Bintang {i + 1}", "#ffe796", "#76563c", 2)
    elif animation == "slam_attack" and index in (3, 4):
        call("command_run", {"id": "layer.new", "params": {"name": "Aksen Benturan"}})
        size = 25 if index == 3 else 14
        for x, direction in ((63, -1), (449, 1)):
            tip = x + direction * size
            d = f"M {x} 479 L {tip} {479 - size * 0.52} L {x + direction * 9} 483 Z"
            mark(call, d, "Semburat Debu", "#dca865", "#613e38", 2.5)


def render_frame(source, temporary, animation, index, pose, calls):
    mcp = MCP()

    def call(tool, args):
        calls[tool] += 1
        return mcp.call_json(tool, args)

    try:
        call("open_file", {"path": str(source)})
        document = call("doc_inspect", {})
        apply_pose(call, document, pose, animation in {"walk", "charge"})
        effects(call, animation, index)
        output = temporary / "frame.png"
        call("export", {"path": str(output), "scale": 1})
        with Image.open(output) as opened:
            frame = opened.convert("RGBA")
    finally:
        mcp.p.stdin.close()
        mcp.p.wait(timeout=10)

    bounds = frame.getbbox()
    if frame.size != (SIZE, SIZE) or not bounds or min(bounds[:2]) < 3 or max(bounds[2:]) > SIZE - 3:
        raise RuntimeError(f"Frame keluar dari area aman: {animation} #{index + 1}, {bounds}")
    return frame


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ASSETS)
    parser.add_argument("--state", choices=ANIMATIONS, action="append")
    args = parser.parse_args()
    output = args.output_dir.resolve()
    output.mkdir(parents=True, exist_ok=True)
    source = ASSETS / "genderuwo_karakter.vectorcraft"
    with TemporaryDirectory(prefix="genderuwo-vc-") as staging:
        temporary = Path(staging)
        for animation in args.state or ANIMATIONS:
            fps, columns, poses = ANIMATIONS[animation]
            rows = len(poses) // columns
            sheet = Image.new("RGBA", (SIZE * columns, SIZE * rows))
            calls = Counter()
            unique = set()
            for index, pose in enumerate(poses):
                frame = render_frame(source, temporary, animation, index, pose, calls)
                unique.add(frame.tobytes())
                sheet.paste(frame, (SIZE * (index % columns), SIZE * (index // columns)))
            if len(unique) != len(poses):
                raise RuntimeError(f"Frame duplikat: {animation}")
            destination = output / f"genderuwo_{animation}_vector_sheet.png"
            sheet.save(destination, optimize=True)
            summary = ", ".join(f"{tool} ×{count}" for tool, count in sorted(calls.items()))
            print(f"{destination.name} | {len(poses)} frame, {columns}×{rows}, {fps} FPS | MCP {summary}", flush=True)


if __name__ == "__main__":
    main()
