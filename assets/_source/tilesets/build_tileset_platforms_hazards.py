#!/usr/bin/env python3
"""Export Kampung Sunyi terrain and platforms, and draw the P0 hazards."""

import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "_source"))
from sprite_pipeline import pack_spritesheet

TILE_DIR = ROOT / "tilesets"
PLAT_DIR = ROOT / "platforms"
HAZ_DIR = ROOT / "hazards"

OUTLINE = (57, 53, 79, 255)
STONE_MID = (86, 92, 126, 255)
STONE_HI = (118, 124, 160, 255)

T = 64
S = 4 * T  # Hazard supersampling.


def build_tileset_and_platforms() -> None:
    TILE_DIR.mkdir(parents=True, exist_ok=True)
    PLAT_DIR.mkdir(parents=True, exist_ok=True)

    # The 3x masters preserve the 6x4 atlas layout. Resize cells separately
    # so filtering never pulls pixels from a neighbouring terrain tile.
    name = "tileset_village_terrain.png"
    atlas = Image.new("RGBA", (6 * T, 4 * T))
    with Image.open(ROOT / "_source/tilesets" / name) as master:
        cell = 3 * T
        for row in range(3):
            for col in range(6):
                x, y = col * cell, row * cell
                tile = master.crop((x, y, x + cell, y + cell))
                atlas.paste(tile.resize((T, T), Image.Resampling.LANCZOS), (col * T, row * T))

    # The last row shares the exact same images as the standalone ledges.
    for kind in ("grass", "dirt", "wooden", "bamboo"):
        filename = f"platform_{kind}.png"
        with Image.open(ROOT / "_source/platforms" / filename) as master:
            platform = master.resize((3 * T, T), Image.Resampling.LANCZOS)
        platform.save(PLAT_DIR / filename)
        if kind in ("wooden", "bamboo"):
            atlas.paste(platform, (0 if kind == "wooden" else 3 * T, 3 * T))
    atlas.save(TILE_DIR / name)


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
