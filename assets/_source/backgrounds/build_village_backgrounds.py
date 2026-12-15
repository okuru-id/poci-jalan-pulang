#!/usr/bin/env python3
"""Export Kampung Sunyi parallax layers and build the village props."""

import shutil
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
BG_DIR = ROOT / "backgrounds" / "village"
ENV_DIR = ROOT / "environments" / "village"
PROP_DIR = ROOT / "props" / "village"
OUTLINE = (57, 53, 79, 255)


def export_village_backgrounds() -> None:
    # The illustrated masters are already aligned to the game's camera.
    # Preserve the transparent margins and the wrap at the horizontal edges.
    BG_DIR.mkdir(parents=True, exist_ok=True)
    source = ROOT / "_source/backgrounds/village"
    for name in (
        "sky", "moon", "clouds", "mountains", "distant_trees", "far_houses",
        "rice_fields", "midground", "fog", "foreground", "foreground_leaves",
    ):
        filename = f"bg_village_{name}.png"
        shutil.copyfile(source / filename, BG_DIR / filename)


def make_village_props() -> None:
    ENV_DIR.mkdir(parents=True, exist_ok=True)
    PROP_DIR.mkdir(parents=True, exist_ok=True)

    # The house and banana tree use the illustrated 2x masters.
    for name in ("env_village_house_01.png", "env_village_banana_tree_01.png"):
        with Image.open(ROOT / "_source/environments/village" / name) as art:
            size = (art.width // 2, art.height // 2)
            art.resize(size, Image.Resampling.LANCZOS).save(ENV_DIR / name)

    # 3. Bamboo Fence (256x128)
    im = Image.new("RGBA", (512, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Horizontal bamboo rails
    for ry in (86, 176):
        d.rounded_rectangle((24, ry, 488, ry + 26), radius=12, fill=(116, 146, 108, 255), outline=OUTLINE, width=6)
    # Vertical bamboo posts
    for px in (66, 162, 256, 350, 446):
        d.rounded_rectangle((px - 18, 36, px + 18, 236), radius=14, fill=(140, 172, 124, 255), outline=OUTLINE, width=6)
        # Bamboo segment rings & rattan rope ties
        for ry in (98, 188):
            d.rounded_rectangle((px - 22, ry - 8, px + 22, ry + 8), radius=6, fill=(217, 177, 118, 255), outline=OUTLINE, width=4)
    im.resize((256, 128), Image.Resampling.LANCZOS).save(PROP_DIR / "env_village_bamboo_fence_01.png")

    # 4. Nocturnal Bush with glowing cyan buds (192x128)
    im = Image.new("RGBA", (384, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    blobs = [(110, 176, 86, 62), (274, 176, 86, 62), (192, 148, 104, 82)]
    for cx, cy, rx, ry in blobs:
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(48, 88, 82, 255), outline=OUTLINE, width=8)
    for cx, cy, rx, ry in [(116, 166, 70, 48), (268, 166, 70, 48), (192, 136, 84, 62)]:
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(68, 122, 108, 255))
    for bx, by in [(120, 152), (186, 106), (254, 148), (212, 168)]:
        d.ellipse((bx - 10, by - 10, bx + 10, by + 10), fill=(166, 237, 226, 255), outline=OUTLINE, width=4)
    im.resize((192, 128), Image.Resampling.LANCZOS).save(PROP_DIR / "env_village_bush_01.png")

    # 5. Mossy Rocks (192x128)
    im = Image.new("RGBA", (384, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((62, 118, 258, 232), radius=54, fill=(78, 82, 112, 255), outline=OUTLINE, width=8)
    d.rounded_rectangle((84, 128, 232, 166), radius=24, fill=(104, 108, 142, 255))
    d.rounded_rectangle((212, 154, 336, 232), radius=38, fill=(64, 68, 96, 255), outline=OUTLINE, width=8)
    # Moss cap
    d.ellipse((98, 106, 224, 156), fill=(72, 126, 108, 255), outline=OUTLINE, width=6)
    im.resize((192, 128), Image.Resampling.LANCZOS).save(PROP_DIR / "env_village_rocks_01.png")

    # 6. Wooden Hint Sign with small oil lamp (160x192)
    im = Image.new("RGBA", (320, 384), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((144, 104, 178, 356), radius=10, fill=(96, 72, 66, 255), outline=OUTLINE, width=8)
    d.rounded_rectangle((56, 124, 266, 226), radius=20, fill=(124, 94, 82, 255), outline=OUTLINE, width=8)
    d.line([(76, 160), (244, 160)], fill=(96, 72, 66, 200), width=5)
    d.line([(84, 192), (222, 192)], fill=(96, 72, 66, 200), width=5)
    # Tiny hanging warm lantern on right edge
    d.line([(250, 226), (250, 252)], fill=OUTLINE, width=5)
    d.ellipse((230, 248, 270, 294), fill=(244, 206, 133, 255), outline=OUTLINE, width=6)
    im.resize((160, 192), Image.Resampling.LANCZOS).save(PROP_DIR / "env_village_sign_01.png")

    print("Saved 6 Kampung Sunyi environment props.")


if __name__ == "__main__":
    export_village_backgrounds()
    make_village_props()
