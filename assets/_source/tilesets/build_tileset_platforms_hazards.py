#!/usr/bin/env python3
"""
Generates Godot-4-ready 64x64 Kampung Sunyi terrain tileset, modular static
platforms (grass, dirt, wooden, bamboo), and P0 hazards (thorn bush, ground
spikes inactive/warning/active + sprite sheet) with 4x supersampling, clean
#39354F dark purple outlines, and soft cel shading.
"""

import math
import random
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path("/home/kurob/code/games/poci-jalan-pulang/assets")
sys.path.insert(0, str(ROOT / "_source"))
from sprite_pipeline import pack_spritesheet

TILE_DIR = ROOT / "tilesets"
PLAT_DIR = ROOT / "platforms"
HAZ_DIR = ROOT / "hazards"

OUTLINE = (57, 53, 79, 255)      # #39354F
DIRT_BASE = (66, 55, 82, 255)    # Rich nocturnal indigo-brown soil
DIRT_DARK = (50, 42, 66, 255)
DIRT_LIGHT = (86, 72, 102, 255)
GRASS_DARK = (46, 86, 78, 255)
GRASS_MID = (68, 124, 108, 255)
GRASS_HI = (104, 162, 138, 255)
STONE_DARK = (64, 68, 96, 255)
STONE_MID = (86, 92, 126, 255)
STONE_HI = (118, 124, 160, 255)
WOOD_DARK = (86, 62, 58, 255)
WOOD_MID = (118, 86, 74, 255)
WOOD_HI = (148, 112, 94, 255)
ROPE = (218, 180, 118, 255)
BAMBOO_DARK = (84, 114, 88, 255)
BAMBOO_MID = (122, 156, 114, 255)
BAMBOO_HI = (158, 190, 142, 255)

S = 256  # 4x supersampling per 64x64 tile
T = 64
LW = 12  # Outline width at 4x -> crisp 3px at 64x64


def draw_dirt_fill(d: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, seed: int = 1) -> None:
    d.rectangle((x0, y0, x1, y1), fill=DIRT_BASE)
    rng = random.Random(seed)
    # Soft strata wave & pebbles
    for _ in range(9):
        px = rng.randint(x0 + 24, x1 - 24)
        py = rng.randint(y0 + 28, y1 - 24)
        rx = rng.randint(12, 28)
        ry = rng.randint(8, 18)
        col = rng.choice([DIRT_DARK, DIRT_LIGHT])
        d.ellipse((px - rx, py - ry, px + rx, py + ry), fill=col)


def draw_grass_cap(d: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, left_round: bool, right_round: bool, variant: int = 0) -> None:
    # Overhanging scalloped grass cap at top of tile
    w = x1 - x0
    cap_h = 84
    # Rounded top bar
    d.rectangle((x0 + (22 if left_round else 0), y0 + 8, x1 - (22 if right_round else 0), y0 + cap_h - 14), fill=GRASS_MID)
    if left_round:
        d.ellipse((x0 + 8, y0 + 8, x0 + 78, y0 + cap_h), fill=GRASS_MID)
    if right_round:
        d.ellipse((x1 - 78, y0 + 8, x1 - 8, y0 + cap_h), fill=GRASS_MID)

    # Scalloped grass drips hanging over dirt
    drips = [(0.16, 28, 36), (0.42, 34, 44), (0.70, 30, 38), (0.88, 24, 30)]
    if variant == 1:
        drips = [(0.12, 26, 32), (0.36, 32, 48), (0.62, 34, 36), (0.84, 28, 42)]
    for frac, rx, ry in drips:
        cx = int(x0 + w * frac)
        cy = y0 + cap_h - 18
        d.ellipse((cx - rx, cy - ry // 2, cx + rx, cy + ry), fill=GRASS_DARK)
        d.ellipse((cx - rx + 6, cy - ry // 2, cx + rx - 6, cy + ry - 12), fill=GRASS_MID)

    # Soft moonlight top highlight strip
    hx0 = x0 + (30 if left_round else 0)
    hx1 = x1 - (30 if right_round else 0)
    d.rounded_rectangle((hx0, y0 + 14, hx1, y0 + 38), radius=12, fill=GRASS_HI)

    # Tiny cute grass blades / cyan flower on variations
    if variant == 1:
        for bx in (x0 + 64, x0 + 180):
            d.polygon([(bx - 12, y0 + 14), (bx, y0 - 2), (bx + 10, y0 + 14)], fill=GRASS_HI)
    elif variant == 2:
        # Tiny glowing cyan wildflower bud
        fx, fy = x0 + w // 2, y0 + 22
        d.ellipse((fx - 14, fy - 14, fx + 14, fy + 14), fill=(166, 237, 226, 255), outline=OUTLINE, width=6)

    # Top outline
    d.line([(x0 + (28 if left_round else 0), y0 + 8), (x1 - (28 if right_round else 0), y0 + 8)], fill=OUTLINE, width=LW)
    if left_round:
        d.arc((x0 + 8, y0 + 8, x0 + 78, y0 + 78), start=180, end=270, fill=OUTLINE, width=LW)
    if right_round:
        d.arc((x1 - 78, y0 + 8, x1 - 8, y0 + 78), start=270, end=360, fill=OUTLINE, width=LW)


def make_tile(kind: str, seed: int = 1) -> Image.Image:
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    if kind == "grass_top":
        draw_dirt_fill(d, 0, 40, S, S, seed)
        draw_grass_cap(d, 0, 0, S, False, False, variant=0)
    elif kind == "grass_top_v1":
        draw_dirt_fill(d, 0, 40, S, S, seed + 10)
        draw_grass_cap(d, 0, 0, S, False, False, variant=1)
    elif kind == "grass_top_v2":
        draw_dirt_fill(d, 0, 40, S, S, seed + 20)
        draw_grass_cap(d, 0, 0, S, False, False, variant=2)
    elif kind == "grass_left":
        draw_dirt_fill(d, 10, 40, S, S, seed + 1)
        d.line([(10, 40), (10, S)], fill=OUTLINE, width=LW)
        draw_grass_cap(d, 0, 0, S, True, False)
    elif kind == "grass_right":
        draw_dirt_fill(d, 0, 40, S - 10, S, seed + 2)
        d.line([(S - 10, 40), (S - 10, S)], fill=OUTLINE, width=LW)
        draw_grass_cap(d, 0, 0, S, False, True)
    elif kind == "grass_single":
        draw_dirt_fill(d, 10, 40, S - 10, S - 10, seed + 3)
        d.line([(10, 40), (10, S - 10), (S - 10, S - 10), (S - 10, 40)], fill=OUTLINE, width=LW)
        draw_grass_cap(d, 0, 0, S, True, True)
    elif kind == "dirt_center":
        draw_dirt_fill(d, 0, 0, S, S, seed + 4)
    elif kind == "dirt_left":
        draw_dirt_fill(d, 10, 0, S, S, seed + 5)
        d.rectangle((10, 0, 34, S), fill=DIRT_DARK)
        d.line([(10, 0), (10, S)], fill=OUTLINE, width=LW)
    elif kind == "dirt_right":
        draw_dirt_fill(d, 0, 0, S - 10, S, seed + 6)
        d.rectangle((S - 34, 0, S - 10, S), fill=DIRT_DARK)
        d.line([(S - 10, 0), (S - 10, S)], fill=OUTLINE, width=LW)
    elif kind == "dirt_bottom":
        draw_dirt_fill(d, 0, 0, S, S - 10, seed + 7)
        d.rectangle((0, S - 36, S, S - 10), fill=DIRT_DARK)
        d.line([(0, S - 10), (S, S - 10)], fill=OUTLINE, width=LW)
    elif kind == "dirt_bl":
        draw_dirt_fill(d, 10, 0, S, S - 10, seed + 8)
        d.line([(10, 0), (10, S - 10), (S, S - 10)], fill=OUTLINE, width=LW)
    elif kind == "dirt_br":
        draw_dirt_fill(d, 0, 0, S - 10, S - 10, seed + 9)
        d.line([(0, S - 10), (S - 10, S - 10), (S - 10, 0)], fill=OUTLINE, width=LW)
    elif kind == "inner_left":
        draw_dirt_fill(d, 0, 0, S, S, seed + 11)
        d.ellipse((-40, -40, 86, 86), fill=GRASS_MID, outline=OUTLINE, width=LW)
    elif kind == "inner_right":
        draw_dirt_fill(d, 0, 0, S, S, seed + 12)
        d.ellipse((S - 86, -40, S + 40, 86), fill=GRASS_MID, outline=OUTLINE, width=LW)
    elif kind == "stone_block":
        d.rounded_rectangle((8, 8, S - 8, S - 8), radius=24, fill=STONE_MID, outline=OUTLINE, width=LW)
        d.rounded_rectangle((22, 20, S - 22, 76), radius=14, fill=STONE_HI)
        d.rounded_rectangle((22, S - 70, S - 22, S - 20), radius=14, fill=STONE_DARK)
        # Moss patch on top-left
        d.ellipse((18, 10, 128, 56), fill=GRASS_MID, outline=OUTLINE, width=8)
    elif kind == "mud_block":
        d.rectangle((0, 0, S, S), fill=(52, 42, 62, 255))
        d.rectangle((0, 8, S, 44), fill=(72, 56, 84, 255))
        d.line([(0, 8), (S, 8)], fill=OUTLINE, width=LW)
        for mx, my, rx, ry in [(64, 120, 34, 18), (180, 180, 42, 20), (110, 220, 28, 14)]:
            d.ellipse((mx - rx, my - ry, mx + rx, my + ry), fill=(38, 30, 48, 255))
    elif kind in ("wood_left", "wood_mid", "wood_right"):
        x0 = 10 if kind == "wood_left" else 0
        x1 = S - 10 if kind == "wood_right" else S
        if kind == "wood_mid":
            d.rectangle((0, 24, S, 138), fill=WOOD_MID)
            d.rectangle((0, 34, S, 62), fill=WOOD_HI)
            d.rectangle((0, 106, S, 128), fill=WOOD_DARK)
            d.line([(0, 82), (S, 82)], fill=WOOD_DARK, width=6)
            d.line([(0, 24), (S, 24)], fill=OUTLINE, width=LW)
            d.line([(0, 138), (S, 138)], fill=OUTLINE, width=LW)
        else:
            d.rounded_rectangle((x0, 24, x1, 138), radius=18, fill=WOOD_MID)
            # Fill flush on connecting side
            if kind == "wood_left":
                d.rectangle((S - 28, 24, S, 138), fill=WOOD_MID)
            else:
                d.rectangle((0, 24, 28, 138), fill=WOOD_MID)
            d.rectangle((x0 + 8, 34, x1 - 8, 62), fill=WOOD_HI)
            d.rectangle((x0 + 8, 106, x1 - 8, 128), fill=WOOD_DARK)
            d.line([(x0 + 12, 82), (x1 - 12, 82)], fill=WOOD_DARK, width=6)
            d.line([(x0 + (14 if kind == "wood_left" else 0), 24), (x1 - (14 if kind == "wood_right" else 0), 24)], fill=OUTLINE, width=LW)
            d.line([(x0 + (14 if kind == "wood_left" else 0), 138), (x1 - (14 if kind == "wood_right" else 0), 138)], fill=OUTLINE, width=LW)
            if kind == "wood_left":
                d.line([(x0, 38), (x0, 124)], fill=OUTLINE, width=LW)
            else:
                d.line([(x1, 38), (x1, 124)], fill=OUTLINE, width=LW)
            rx = 46 if kind == "wood_left" else S - 46
            d.rounded_rectangle((rx - 14, 18, rx + 14, 144), radius=10, fill=ROPE, outline=OUTLINE, width=8)
    elif kind in ("bamboo_left", "bamboo_mid", "bamboo_right"):
        x0 = 10 if kind == "bamboo_left" else 0
        x1 = S - 10 if kind == "bamboo_right" else S
        for py, h_b in [(24, 52), (76, 52)]:
            if kind == "bamboo_mid":
                d.rectangle((0, py, S, py + h_b), fill=BAMBOO_MID)
                d.rectangle((0, py + 10, S, py + 22), fill=BAMBOO_HI)
                d.rectangle((0, py + h_b - 18, S, py + h_b - 8), fill=BAMBOO_DARK)
                d.line([(0, py), (S, py)], fill=OUTLINE, width=LW)
                d.line([(0, py + h_b), (S, py + h_b)], fill=OUTLINE, width=LW)
            else:
                d.rounded_rectangle((x0, py, x1, py + h_b), radius=20, fill=BAMBOO_MID)
                if kind == "bamboo_left":
                    d.rectangle((S - 28, py, S, py + h_b), fill=BAMBOO_MID)
                else:
                    d.rectangle((0, py, 28, py + h_b), fill=BAMBOO_MID)
                d.rectangle((x0 + 8, py + 10, x1 - 8, py + 22), fill=BAMBOO_HI)
                d.rectangle((x0 + 8, py + h_b - 18, x1 - 8, py + h_b - 8), fill=BAMBOO_DARK)
                d.line([(x0 + (14 if kind == "bamboo_left" else 0), py), (x1 - (14 if kind == "bamboo_right" else 0), py)], fill=OUTLINE, width=LW)
                d.line([(x0 + (14 if kind == "bamboo_left" else 0), py + h_b), (x1 - (14 if kind == "bamboo_right" else 0), py + h_b)], fill=OUTLINE, width=LW)
                if kind == "bamboo_left":
                    d.line([(x0, py + 14), (x0, py + h_b - 14)], fill=OUTLINE, width=LW)
                else:
                    d.line([(x1, py + 14), (x1, py + h_b - 14)], fill=OUTLINE, width=LW)
            d.line([(S // 2, py + 4), (S // 2, py + h_b - 4)], fill=OUTLINE, width=8)
        if kind != "bamboo_mid":
            rx = 48 if kind == "bamboo_left" else S - 48
            d.rounded_rectangle((rx - 14, 16, rx + 14, 136), radius=10, fill=ROPE, outline=OUTLINE, width=8)

    return im.resize((T, T), Image.Resampling.LANCZOS)


def build_tileset_and_platforms() -> None:
    TILE_DIR.mkdir(parents=True, exist_ok=True)
    PLAT_DIR.mkdir(parents=True, exist_ok=True)

    # 6x4 clean Godot TileSet atlas (384x256, exact 64x64 cells)
    layout = [
        ["grass_left", "grass_top", "grass_right", "grass_single", "grass_top_v1", "grass_top_v2"],
        ["dirt_left", "dirt_center", "dirt_right", "inner_left", "inner_right", "stone_block"],
        ["dirt_bl", "dirt_bottom", "dirt_br", "mud_block", "dirt_center", "dirt_center"],
        ["wood_left", "wood_mid", "wood_right", "bamboo_left", "bamboo_mid", "bamboo_right"],
    ]
    atlas = Image.new("RGBA", (6 * T, 4 * T), (0, 0, 0, 0))
    for r, row in enumerate(layout):
        for c, kind in enumerate(row):
            tile = make_tile(kind, seed=r * 13 + c * 7 + 1)
            atlas.alpha_composite(tile, (c * T, r * T))
    atlas.save(TILE_DIR / "tileset_village_terrain.png")
    print("Saved tileset_village_terrain.png (384x256, 64x64 grid).")

    # Standalone 3-tile modular static platforms (192x64 each)
    def save_plat(name: str, kinds: tuple[str, str, str]) -> None:
        plat = Image.new("RGBA", (3 * T, T), (0, 0, 0, 0))
        for idx, k in enumerate(kinds):
            plat.alpha_composite(make_tile(k, seed=idx + 31), (idx * T, 0))
        plat.save(PLAT_DIR / name)
        print("Saved platform:", name)

    save_plat("platform_grass.png", ("grass_left", "grass_top", "grass_right"))
    save_plat("platform_dirt.png", ("dirt_left", "dirt_center", "dirt_right"))
    save_plat("platform_wooden.png", ("wood_left", "wood_mid", "wood_right"))
    save_plat("platform_bamboo.png", ("bamboo_left", "bamboo_mid", "bamboo_right"))


def build_hazards() -> None:
    HAZ_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Thorn Bush (128x64 runtime, 512x256 supersampled)
    im = Image.new("RGBA", (512, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Tangled dark purple bramble base
    bramble_blobs = [(110, 185, 92, 62), (256, 165, 118, 82), (402, 185, 92, 62), (184, 150, 74, 58), (328, 150, 74, 58)]
    for cx, cy, rx, ry in bramble_blobs:
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(58, 44, 80, 255), outline=OUTLINE, width=10)
    for cx, cy, rx, ry in [(120, 174, 68, 44), (256, 152, 92, 62), (392, 174, 68, 44)]:
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(76, 56, 102, 255))
    # Sharp danger-pink/crimson thorns (#EF8D9D / #D45876) clearly readable!
    thorns = [
        ((74, 140), (38, 82), (108, 122)),
        ((152, 106), (138, 34), (192, 98)),
        ((232, 90), (256, 18), (280, 90)),
        ((320, 98), (374, 34), (360, 106)),
        ((404, 122), (474, 82), (438, 140)),
        ((198, 178), (218, 128), (240, 178)),
        ((290, 178), (312, 128), (334, 178)),
    ]
    for p1, tip, p2 in thorns:
        d.polygon([p1, tip, p2], fill=(239, 141, 157, 255))
        d.polygon([((p1[0] + p2[0]) // 2, (p1[1] + p2[1]) // 2), tip, p2], fill=(210, 88, 116, 255))
        d.line([p1, tip, p2], fill=OUTLINE, width=10)
    im.resize((128, 64), Image.Resampling.LANCZOS).save(HAZ_DIR / "hazard_thorn_bush.png")
    print("Saved hazard_thorn_bush.png")

    # 2. Ground Spikes (3 states: inactive, warning, active — 64x64 each + sheet)
    spike_frames = []
    for state, tip_h, glow_col in [
        ("inactive", 22, None),
        ("warning", 92, (244, 206, 133)),
        ("active", 168, (239, 141, 157)),
    ]:
        im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)

        # Optional warning/active soft glow behind spikes
        if glow_col:
            gl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
            gd = ImageDraw.Draw(gl)
            gd.ellipse((28, S - 64 - tip_h, S - 28, S - 24), fill=(*glow_col, 130 if state == "warning" else 95))
            gl = gl.filter(ImageFilter.GaussianBlur(18))
            im.alpha_composite(gl)
            d = ImageDraw.Draw(im)

        # Three stylized sharp spikes emerging from stone base
        base_y = S - 46
        for cx, sw, mult in [(64, 34, 0.86), (128, 42, 1.0), (192, 34, 0.86)]:
            sh = int(tip_h * mult)
            pts = [(cx - sw, base_y), (cx, base_y - sh), (cx + sw, base_y)]
            tip_fill = (239, 141, 157, 255) if state == "active" else ((244, 206, 133, 255) if state == "warning" else (154, 158, 184, 255))
            d.polygon(pts, fill=(188, 192, 214, 255))
            # Colored danger tip
            t_cut = 0.52
            tip_pts = [
                (cx - int(sw * t_cut), base_y - int(sh * (1.0 - t_cut))),
                (cx, base_y - sh),
                (cx + int(sw * t_cut), base_y - int(sh * (1.0 - t_cut))),
            ]
            d.polygon(tip_pts, fill=tip_fill)
            # Shadow half
            d.polygon([(cx, base_y), (cx, base_y - sh), (cx + sw, base_y)], fill=(57, 53, 79, 55))
            d.line([pts[0], pts[1], pts[2]], fill=OUTLINE, width=10)

        # Mossy carved stone base plate
        d.rounded_rectangle((12, base_y - 6, S - 12, S - 8), radius=18, fill=STONE_MID, outline=OUTLINE, width=12)
        d.rounded_rectangle((28, base_y + 2, S - 28, base_y + 20), radius=8, fill=STONE_HI)

        rt = im.resize((T, T), Image.Resampling.LANCZOS)
        rt.save(HAZ_DIR / f"hazard_ground_spikes_{state}.png")
        spike_frames.append(rt)

    pack_spritesheet(spike_frames).save(HAZ_DIR / "hazard_ground_spikes_sheet.png")
    print("Saved hazard_ground_spikes (inactive/warning/active + sheet).")


if __name__ == "__main__":
    build_tileset_and_platforms()
    build_hazards()
