#!/usr/bin/env python3
"""
Step 4: Builds complete World 2 (Hutan Bambu), World 3 (Pemakaman Tua),
World 4 (Candi Terlarang), and World 5 (Alam Arwah) parallax backgrounds,
64x64 terrain tilesets, animated water/waterfalls/flames, and world props
per ASSET_LIST.md Sections 8.2–8.5.
"""

import math
import random
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path("/home/kurob/code/games/poci-jalan-pulang/assets")
sys.path.insert(0, str(ROOT / "_source"))
from sprite_pipeline import pack_spritesheet

OUTLINE = (57, 53, 79, 255)
CYAN = (166, 237, 226)
LAVENDER = (186, 164, 235)
GOLD = (244, 206, 133)
CREAM = (247, 244, 238)


def save_w(im: Image.Image, rel_path: str, rt_size: tuple[int, int] | None = None) -> Image.Image:
    out_p = ROOT / rel_path
    src_p = ROOT / "_source" / rel_path
    out_p.parent.mkdir(parents=True, exist_ok=True)
    src_p.parent.mkdir(parents=True, exist_ok=True)
    im.save(src_p, compress_level=6)
    rt = im.resize(rt_size, Image.Resampling.LANCZOS) if (rt_size and im.size != rt_size) else im
    rt.save(out_p, compress_level=6)
    return rt


def glow(size: tuple[int, int], bbox: tuple[int, int, int, int], rgb: tuple[int, int, int], alpha: int, blur: int = 24) -> Image.Image:
    gl = Image.new("RGBA", size, (*rgb, 0))
    ImageDraw.Draw(gl).ellipse(bbox, fill=(*rgb, alpha))
    return gl.filter(ImageFilter.GaussianBlur(blur))


def make_gradient_sky(top_rgb: tuple[int, int, int], mid_rgb: tuple[int, int, int], bot_rgb: tuple[int, int, int], stars_seed: int) -> Image.Image:
    W, H = 1920, 1080
    im = Image.new("RGBA", (W, H), (*top_rgb, 255))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / (H - 1)
        if t < 0.55:
            u = t / 0.55
            col = tuple(int(top_rgb[k] + (mid_rgb[k] - top_rgb[k]) * u) for k in range(3))
        else:
            u = (t - 0.55) / 0.45
            col = tuple(int(mid_rgb[k] + (bot_rgb[k] - mid_rgb[k]) * u) for k in range(3))
        d.line([(0, y), (W, y)], fill=(*col, 255))
    rng = random.Random(stars_seed)
    for _ in range(110):
        sx, sy = rng.randint(16, W - 16), rng.randint(16, int(H * 0.62))
        r = rng.choice([1, 2, 2, 3])
        c = rng.choice([CREAM, CYAN, GOLD, LAVENDER])
        d.ellipse((sx - r, sy - r, sx + r, sy + r), fill=(*c, rng.randint(110, 230)))
    return im


def build_world_tileset(
    rel_out: str,
    cap_dark: tuple[int, int, int, int],
    cap_mid: tuple[int, int, int, int],
    cap_hi: tuple[int, int, int, int],
    soil_base: tuple[int, int, int, int],
    soil_dark: tuple[int, int, int, int],
    block_mid: tuple[int, int, int, int],
    block_hi: tuple[int, int, int, int],
    accent_rgb: tuple[int, int, int],
) -> None:
    """Build a 4x3 64x64 tileset sheet (256x192 runtime from 1024x768 4x supersampled)."""
    S = 256
    sheet = Image.new("RGBA", (S * 4, S * 3), (0, 0, 0, 0))
    kinds = [
        ["top_left", "top_mid", "top_right", "single"],
        ["mid_left", "center", "mid_right", "accent_block"],
        ["bot_left", "bot_mid", "bot_right", "platform_tile"],
    ]
    for r in range(3):
        for c in range(4):
            k = kinds[r][c]
            tile = Image.new("RGBA", (S, S), (0, 0, 0, 0))
            td = ImageDraw.Draw(tile)
            if k in ("top_left", "top_mid", "top_right", "single"):
                x0 = 10 if k in ("top_left", "single") else 0
                x1 = S - 10 if k in ("top_right", "single") else S
                y1 = S - 10 if k == "single" else S
                td.rectangle((x0, 42, x1, y1), fill=soil_base)
                for px, py in [(64, 130), (168, 176), (112, 210)]:
                    td.ellipse((px - 22, py - 14, px + 22, py + 14), fill=soil_dark)
                td.rounded_rectangle((x0, 10, x1, 86), radius=24 if k != "top_mid" else 0, fill=cap_mid)
                td.rounded_rectangle((x0 + 14, 18, x1 - 14, 42), radius=10, fill=cap_hi)
                td.line([(x0, 10), (x1, 10)], fill=OUTLINE, width=12)
                if x0 > 0:
                    td.line([(x0, 20), (x0, y1)], fill=OUTLINE, width=12)
                if x1 < S:
                    td.line([(x1, 20), (x1, y1)], fill=OUTLINE, width=12)
                if k == "single":
                    td.line([(x0, y1), (x1, y1)], fill=OUTLINE, width=12)
            elif k in ("mid_left", "center", "mid_right", "bot_left", "bot_mid", "bot_right"):
                x0 = 10 if "left" in k else 0
                x1 = S - 10 if "right" in k else S
                y1 = S - 10 if "bot" in k else S
                td.rectangle((x0, 0, x1, y1), fill=soil_base)
                for px, py in [(76, 84), (178, 158)]:
                    td.ellipse((px - 24, py - 14, px + 24, py + 14), fill=soil_dark)
                if x0 > 0:
                    td.line([(x0, 0), (x0, y1)], fill=OUTLINE, width=12)
                if x1 < S:
                    td.line([(x1, 0), (x1, y1)], fill=OUTLINE, width=12)
                if y1 < S:
                    td.line([(x0, y1), (x1, y1)], fill=OUTLINE, width=12)
            elif k == "accent_block":
                td.rounded_rectangle((10, 10, S - 10, S - 10), radius=24, fill=block_mid, outline=OUTLINE, width=12)
                td.rounded_rectangle((26, 22, S - 26, 72), radius=12, fill=block_hi)
                td.ellipse((104, 104, 152, 152), fill=(*accent_rgb, 240), outline=OUTLINE, width=8)
            elif k == "platform_tile":
                td.rounded_rectangle((8, 22, S - 8, 134), radius=22, fill=block_mid, outline=OUTLINE, width=12)
                td.rounded_rectangle((22, 32, S - 22, 58), radius=10, fill=block_hi)
            sheet.alpha_composite(tile, (c * S, r * S))

    save_w(sheet, rel_out, (256, 192))


# ==============================================================================
# 8.2 WORLD 2: HUTAN BAMBU (bamboo_forest)
# ==============================================================================
def build_world2_bamboo_forest() -> None:
    W, H = 1920, 1080
    sky = make_gradient_sky((16, 28, 42), (26, 52, 66), (42, 82, 88), 202)
    sky.alpha_composite(glow((W, H), (720, -120, 1480, 560), CYAN, 55, 80))
    save_w(sky, "backgrounds/bamboo_forest/bg_forest_sky.png")

    # Distant & Dense bamboo layers
    for lname, col, stalk_w, step, y_base in [
        ("bg_forest_distant_bamboo.png", (26, 56, 66, 230), 18, 72, 920),
        ("bg_forest_dense_silhouettes.png", (18, 40, 50, 248), 32, 108, 980),
    ]:
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        rng = random.Random(step)
        d.rectangle((0, y_base, W, H), fill=col)
        for bx in range(20, W, step):
            tilt = rng.randint(-28, 28)
            d.line([(bx, y_base + 40), (bx + tilt, 40)], fill=col, width=stalk_w)
            for ny in range(140, y_base, 140):
                nx = int(bx + tilt * (1 - ny / y_base))
                d.line([(nx - stalk_w, ny), (nx + stalk_w, ny)], fill=(64, 112, 108, 150), width=4)
        save_w(im, f"backgrounds/bamboo_forest/{lname}")

    fog = Image.new("RGBA", (W, H), (*CYAN, 0))
    for cx in (280, 820, 1360, 1780):
        ImageDraw.Draw(fog).ellipse((cx - 380, 680, cx + 380, 960), fill=(*CYAN, 48))
    save_w(fog.filter(ImageFilter.GaussianBlur(48)), "backgrounds/bamboo_forest/bg_forest_fog.png")

    rays = Image.new("RGBA", (W, H), (*GOLD, 0))
    rd = ImageDraw.Draw(rays)
    for rx in (320, 780, 1240, 1620):
        rd.polygon([(rx, 0), (rx + 110, 0), (rx + 360, H), (rx + 140, H)], fill=(196, 242, 224, 38))
    save_w(rays.filter(ImageFilter.GaussianBlur(18)), "backgrounds/bamboo_forest/bg_forest_moonlight_rays.png")

    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fg)
    for lx, side in [(0, 1), (W, -1)]:
        for ky in (30, 110, 190):
            fd.polygon([(lx, ky), (lx + side * 260, ky + 36), (lx + side * 140, ky + 78)], fill=(14, 28, 36, 235))
    save_w(fg, "backgrounds/bamboo_forest/bg_forest_foreground_leaves.png")

    # Tileset & Water/Platforms
    build_world_tileset(
        "tilesets/tileset_forest_terrain.png",
        (46, 98, 84, 255), (76, 144, 116, 255), (118, 188, 146, 255),
        (56, 52, 74, 255), (42, 38, 58, 255),
        (122, 156, 114, 255), (158, 190, 142, 255), CYAN,
    )

    # Shallow water & Waterfall sheets + Root platform
    sw_f, wf_f = [], []
    for i in range(4):
        ph = i * math.pi * 0.5
        sw = Image.new("RGBA", (128, 64), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sw)
        pts = [(x, 18 + int(4 * math.sin(2 * math.pi * x / 128 + ph))) for x in range(0, 132, 8)]
        sd.polygon(pts + [(128, 64), (0, 64)], fill=(54, 132, 142, 180))
        sd.line(pts, fill=(*CYAN, 235), width=4)
        sw_f.append(sw)

        wf = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        wfd = ImageDraw.Draw(wf)
        wfd.rounded_rectangle((20, 0, 108, 256), radius=16, fill=(76, 168, 184, 210))
        for sy in range((i * 16) % 64, 256, 64):
            wfd.rounded_rectangle((36, sy, 92, sy + 28), radius=8, fill=(*CREAM, 210))
        wf_f.append(wf)
    save_w(pack_spritesheet(sw_f), "environments/bamboo_forest/env_forest_shallow_water_sheet.png")
    save_w(pack_spritesheet(wf_f), "environments/bamboo_forest/env_forest_waterfall_sheet.png")

    rp = Image.new("RGBA", (384, 128), (0, 0, 0, 0))
    rpd = ImageDraw.Draw(rp)
    rpd.rounded_rectangle((18, 24, 366, 86), radius=26, fill=(104, 78, 68, 255), outline=OUTLINE, width=10)
    rpd.ellipse((46, 14, 186, 48), fill=(76, 144, 116, 255), outline=OUTLINE, width=8)
    save_w(rp, "environments/bamboo_forest/env_forest_root_platform.png", (192, 64))

    # Forest Props
    def mk_fp(rel: str, w: int, h: int, fn) -> None:
        im = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
        fn(im, ImageDraw.Draw(im), w * 2, h * 2)
        save_w(im, rel, (w, h))

    for idx, stalks in enumerate([[(108, -12), (156, 8)], [(86, -16), (128, 4), (174, 18)]], 1):
        def _bam(im, d, W, H, st=stalks):
            for sx, tilt in st:
                d.line([(sx, H - 18), (sx + tilt, 36)], fill=OUTLINE, width=42)
                d.line([(sx, H - 18), (sx + tilt, 36)], fill=(134, 174, 122, 255), width=26)
                for ny in range(120, H - 60, 120):
                    d.rounded_rectangle((sx - 22, ny - 6, sx + 22, ny + 6), radius=4, fill=(172, 206, 152, 255), outline=OUTLINE, width=5)
        mk_fp(f"environments/bamboo_forest/env_forest_bamboo_0{idx}.png", 128, 384, _bam)

    mk_fp("props/bamboo_forest/env_forest_fallen_bamboo.png", 256, 96, lambda im, d, W, H: (
        d.rounded_rectangle((24, 78, W - 24, 146), radius=24, fill=(122, 158, 112, 255), outline=OUTLINE, width=10),
        d.ellipse((110, 66, 220, 108), fill=(76, 144, 116, 255), outline=OUTLINE, width=7),
    ))
    mk_fp("props/bamboo_forest/env_forest_glowing_mushrooms.png", 128, 128, lambda im, d, W, H: (
        im.alpha_composite(glow((W, H), (24, 24, W - 24, H - 24), CYAN, 125, 18)),
        [ImageDraw.Draw(im).rounded_rectangle((cx - 12, 128, cx + 12, 224), radius=8, fill=(*CREAM, 255), outline=OUTLINE, width=7) for cx in (88, 158)],
        [ImageDraw.Draw(im).chord((cx - 48, 76, cx + 48, 168), start=180, end=360, fill=(*CYAN, 255), outline=OUTLINE, width=8) for cx in (88, 158)],
    ))
    mk_fp("props/bamboo_forest/env_forest_ancient_stones.png", 160, 192, lambda im, d, W, H: (
        d.rounded_rectangle((56, 48, W - 56, H - 20), radius=48, fill=(84, 92, 124, 255), outline=OUTLINE, width=10),
        d.ellipse((116, 128, 204, 216), outline=(*CYAN, 230), width=10),
    ))
    mk_fp("props/bamboo_forest/env_forest_hanging_vines.png", 128, 256, lambda im, d, W, H: [
        (d.line([(vx, 0), (vx + 12, H - 40 - k * 48)], fill=(68, 128, 104, 255), width=10),
         d.ellipse((vx - 14, 180 + k * 54, vx + 26, 212 + k * 54), fill=(104, 166, 134, 255), outline=OUTLINE, width=5))
        for k, vx in enumerate((64, 128, 192))
    ])
    mk_fp("props/bamboo_forest/env_forest_tree_roots.png", 256, 128, lambda im, d, W, H: (
        d.polygon([(20, 228), (168, 96), (344, 96), (492, 228)], fill=(98, 74, 68, 255), outline=OUTLINE),
        d.line([(20, 228), (168, 96), (344, 96), (492, 228)], fill=OUTLINE, width=11),
    ))
    mk_fp("props/bamboo_forest/env_forest_firefly_cluster.png", 128, 128, lambda im, d, W, H: [
        (im.alpha_composite(glow((W, H), (fx - 28, fy - 28, fx + 28, fy + 28), GOLD, 150, 10)),
         ImageDraw.Draw(im).ellipse((fx - 7, fy - 7, fx + 7, fy + 7), fill=(*CREAM, 255)))
        for fx, fy in [(68, 84), (146, 62), (188, 138), (96, 172)]
    ])
    mk_fp("props/bamboo_forest/env_forest_small_flowers.png", 128, 96, lambda im, d, W, H: [
        d.ellipse((fx - 20, 88, fx + 20, 128), fill=(*CYAN, 255), outline=OUTLINE, width=7) for fx in (76, 128, 180)
    ])
    mk_fp("environments/bamboo_forest/env_forest_shrine.png", 224, 256, lambda im, d, W, H: (
        im.alpha_composite(glow((W, H), (96, 140, W - 96, 390), CYAN, 110, 22)),
        ImageDraw.Draw(im).rounded_rectangle((96, 390, W - 96, H - 20), radius=16, fill=(84, 92, 124, 255), outline=OUTLINE, width=10),
        ImageDraw.Draw(im).rounded_rectangle((132, 196, W - 132, 394), radius=14, fill=(108, 82, 74, 255), outline=OUTLINE, width=10),
        ImageDraw.Draw(im).ellipse((196, 260, 252, 336), fill=(*CYAN, 255), outline=OUTLINE, width=8),
        ImageDraw.Draw(im).polygon([(76, 212), (224, 96), (W - 76, 212)], fill=(122, 156, 114, 255), outline=OUTLINE),
    ))
    print("Built World 2 — Hutan Bambu.")


# ==============================================================================
# 8.3 WORLD 3: PEMAKAMAN TUA (cemetery — respectful cute fantasy aesthetic)
# ==============================================================================
def build_world3_cemetery() -> None:
    W, H = 1920, 1080
    sky = make_gradient_sky((28, 20, 48), (52, 38, 84), (82, 62, 118), 303)
    sky.alpha_composite(glow((W, H), (1050, -60, 1780, 580), LAVENDER, 75, 75))
    save_w(sky, "backgrounds/cemetery/bg_cemetery_purple_sky.png")

    dist = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dist)
    pts = [(x, 820 - 34 * math.sin(2 * math.pi * x / W * 2)) for x in range(0, W + 8, 8)]
    dd.polygon(pts + [(W, H), (0, H)], fill=(36, 28, 62, 255))
    for gx in range(120, W, 220):
        dd.rounded_rectangle((gx - 24, 720, gx + 24, 835), radius=20, fill=(48, 38, 78, 255))
    save_w(dist, "backgrounds/cemetery/bg_cemetery_distant.png")

    fog = Image.new("RGBA", (W, H), (*LAVENDER, 0))
    for cx in (320, 960, 1580):
        ImageDraw.Draw(fog).ellipse((cx - 460, 720, cx + 460, 990), fill=(*LAVENDER, 58))
    save_w(fog.filter(ImageFilter.GaussianBlur(44)), "backgrounds/cemetery/bg_cemetery_fog_silhouettes.png")

    clouds = Image.new("RGBA", (W, H), (*LAVENDER, 0))
    for cx, cy in [(360, 210), (980, 160), (1560, 230)]:
        ImageDraw.Draw(clouds).rounded_rectangle((cx - 220, cy - 38, cx + 220, cy + 38), radius=36, fill=(98, 78, 146, 130))
    save_w(clouds.filter(ImageFilter.GaussianBlur(4)), "backgrounds/cemetery/bg_cemetery_moonlight_clouds.png")

    br = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    brd = ImageDraw.Draw(br)
    brd.polygon([(0, 0), (360, 68), (220, 112), (0, 74)], fill=(20, 16, 36, 240))
    brd.polygon([(W, 0), (W - 380, 74), (W - 230, 118), (W, 82)], fill=(20, 16, 36, 240))
    save_w(br, "backgrounds/cemetery/bg_cemetery_foreground_branches.png")

    build_world_tileset(
        "tilesets/tileset_cemetery_terrain.png",
        (68, 56, 98, 255), (96, 82, 134, 255), (134, 118, 174, 255),
        (52, 42, 74, 255), (38, 30, 56, 255),
        (94, 92, 124, 255), (128, 124, 160, 255), LAVENDER,
    )

    def mk_cp(rel: str, w: int, h: int, fn) -> None:
        im = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
        fn(im, ImageDraw.Draw(im), w * 2, h * 2)
        save_w(im, rel, (w, h))

    mk_cp("environments/cemetery/env_cemetery_brick_platform.png", 192, 64, lambda im, d, W, H: d.rounded_rectangle((16, 22, W - 16, 92), radius=18, fill=(98, 88, 128, 255), outline=OUTLINE, width=10))
    mk_cp("environments/cemetery/env_cemetery_underground_arch.png", 256, 224, lambda im, d, W, H: (
        d.rounded_rectangle((46, 46, W - 46, H - 16), radius=160, fill=(22, 18, 38, 245), outline=OUTLINE, width=12),
        d.arc((36, 36, W - 36, H - 8), start=180, end=360, fill=(118, 114, 152, 255), width=28),
    ))
    # Respectful stylized carved stone markers with frangipani flower offering (no real religious text/symbols)
    mk_cp("props/cemetery/env_cemetery_gravestone_01.png", 96, 128, lambda im, d, W, H: (
        d.rounded_rectangle((42, 44, W - 42, H - 18), radius=46, fill=(104, 102, 138, 255), outline=OUTLINE, width=10),
        d.ellipse((78, 92, 114, 128), fill=(*LAVENDER, 235), outline=OUTLINE, width=6),
    ))
    mk_cp("props/cemetery/env_cemetery_gravestone_02.png", 96, 128, lambda im, d, W, H: (
        d.polygon([(96, 32), (144, 76), (144, H - 18), (48, H - 18), (48, 76)], fill=(92, 94, 126, 255), outline=OUTLINE),
        d.line([(96, 32), (144, 76), (144, H - 18), (48, H - 18), (48, 76), (96, 32)], fill=OUTLINE, width=10),
    ))
    save_w(Image.open(ROOT / "environments/village/env_village_frangipani_tree_01.png").convert("RGBA"), "environments/cemetery/env_cemetery_frangipani_tree.png")
    save_w(Image.open(ROOT / "props/village/env_village_wild_flowers_01.png").convert("RGBA"), "props/cemetery/env_cemetery_wild_flowers.png")
    mk_cp("environments/cemetery/env_cemetery_stone_gate.png", 256, 256, lambda im, d, W, H: [
        d.rounded_rectangle((px, 96, px + 76, H - 18), radius=14, fill=(96, 94, 128, 255), outline=OUTLINE, width=10) for px in (64, W - 140)
    ] + [d.rounded_rectangle((46, 62, W - 46, 106), radius=16, fill=(122, 118, 158, 255), outline=OUTLINE, width=10)])
    save_w(Image.open(ROOT / "props/village/env_village_hanging_lantern_01.png").convert("RGBA"), "props/cemetery/env_cemetery_hanging_lantern.png")
    mk_cp("props/cemetery/env_cemetery_fallen_branches.png", 192, 96, lambda im, d, W, H: d.line([(36, 148), (220, 116), (344, 152)], fill=(92, 72, 82, 255), width=22))
    mk_cp("props/cemetery/env_cemetery_iron_fence.png", 256, 128, lambda im, d, W, H: (
        [d.line([(20, ry), (W - 20, ry)], fill=OUTLINE, width=12) for ry in (84, 188)],
        [d.line([(px, 34), (px, 236)], fill=(76, 76, 106, 255), width=14) for px in range(56, W - 36, 56)],
    ))
    mk_cp("props/cemetery/env_cemetery_stone_pillar.png", 96, 224, lambda im, d, W, H: d.rounded_rectangle((44, 36, W - 44, H - 16), radius=16, fill=(96, 94, 128, 255), outline=OUTLINE, width=10))
    mk_cp("props/cemetery/env_cemetery_broken_wall.png", 224, 128, lambda im, d, W, H: d.polygon([(28, 232), (28, 96), (176, 96), (256, 158), (420, 144), (420, 232)], fill=(88, 86, 118, 255), outline=OUTLINE))

    sf_list = [Image.open(ROOT / f"effects/vfx_spirit_flame_0{i+1}.png").convert("RGBA") for i in range(6)]
    save_w(pack_spritesheet(sf_list), "props/cemetery/env_cemetery_spirit_flames_sheet.png")
    print("Built World 3 — Pemakaman Tua.")


# ==============================================================================
# 8.4 WORLD 4: CANDI TERLARANG (ancient_temple)
# ==============================================================================
def build_world4_ancient_temple() -> None:
    W, H = 1920, 1080
    sky = make_gradient_sky((24, 22, 42), (48, 42, 72), (92, 68, 86), 404)
    save_w(sky, "backgrounds/ancient_temple/bg_temple_mountains.png")

    clouds = Image.new("RGBA", (W, H), (*GOLD, 0))
    for cx, cy in [(420, 190), (1080, 150), (1640, 220)]:
        ImageDraw.Draw(clouds).rounded_rectangle((cx - 240, cy - 36, cx + 240, cy + 36), radius=34, fill=(134, 108, 128, 125))
    save_w(clouds.filter(ImageFilter.GaussianBlur(4)), "backgrounds/ancient_temple/bg_temple_moonlit_clouds.png")

    sil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sil)
    sd.rectangle((0, 830, W, H), fill=(36, 30, 54, 255))
    # Stepped candi stupa silhouettes
    for tx in (360, 960, 1560):
        for tier, hw in enumerate((160, 116, 76, 36)):
            y0 = 830 - (tier + 1) * 62
            sd.rounded_rectangle((tx - hw, y0, tx + hw, y0 + 66), radius=8, fill=(36, 30, 54, 255))
        sd.polygon([(tx - 32, 584), (tx, 498), (tx + 32, 584)], fill=(36, 30, 54, 255))
    save_w(sil, "backgrounds/ancient_temple/bg_temple_silhouettes.png")

    cy_im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(cy_im).rectangle((0, 910, W, H), fill=(28, 24, 44, 255))
    save_w(cy_im, "backgrounds/ancient_temple/bg_temple_courtyard.png")

    fog = Image.new("RGBA", (W, H), (*GOLD, 0))
    for cx in (420, 1120, 1680):
        ImageDraw.Draw(fog).ellipse((cx - 440, 740, cx + 440, 990), fill=(*GOLD, 44))
    save_w(fog.filter(ImageFilter.GaussianBlur(46)), "backgrounds/ancient_temple/bg_temple_mystical_fog.png")

    build_world_tileset(
        "tilesets/tileset_temple_terrain.png",
        (114, 88, 72, 255), (154, 120, 92, 255), (192, 156, 118, 255),
        (86, 68, 66, 255), (64, 50, 52, 255),
        (136, 106, 86, 255), (176, 142, 112, 255), GOLD,
    )

    def mk_tp(rel: str, w: int, h: int, fn) -> None:
        im = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
        fn(im, ImageDraw.Draw(im), w * 2, h * 2)
        save_w(im, rel, (w, h))

    mk_tp("environments/ancient_temple/env_temple_ancient_stairs.png", 192, 128, lambda im, d, W, H: [
        d.rounded_rectangle((k * 88 + 16, H - (k + 1) * 58, W - 16, H - 12), radius=10, fill=(146, 114, 88, 255), outline=OUTLINE, width=9) for k in range(4)
    ])
    mk_tp("environments/ancient_temple/env_temple_ruined_platform.png", 192, 64, lambda im, d, W, H: d.rounded_rectangle((18, 22, W - 18, 92), radius=16, fill=(136, 106, 86, 255), outline=OUTLINE, width=10))
    mk_tp("environments/ancient_temple/env_temple_mechanical_platform.png", 192, 64, lambda im, d, W, H: (
        d.rounded_rectangle((18, 22, W - 18, 92), radius=16, fill=(104, 84, 76, 255), outline=OUTLINE, width=10),
        d.ellipse((162, 34, 222, 80), fill=(*GOLD, 255), outline=OUTLINE, width=8),
    ))
    mk_tp("props/ancient_temple/env_temple_stone_pillar.png", 96, 256, lambda im, d, W, H: d.rounded_rectangle((38, 24, W - 38, H - 16), radius=14, fill=(146, 114, 88, 255), outline=OUTLINE, width=10))
    mk_tp("props/ancient_temple/env_temple_decorative_relief.png", 192, 128, lambda im, d, W, H: (
        d.rounded_rectangle((20, 20, W - 20, H - 20), radius=18, fill=(136, 106, 86, 255), outline=OUTLINE, width=10),
        d.ellipse((136, 72, 248, 184), outline=(*GOLD, 235), width=10),
    ))
    mk_tp("environments/ancient_temple/env_temple_guardian_statue.png", 160, 224, lambda im, d, W, H: (
        d.rounded_rectangle((56, 360, W - 56, H - 16), radius=14, fill=(116, 92, 78, 255), outline=OUTLINE, width=10),
        d.rounded_rectangle((76, 168, W - 76, 364), radius=36, fill=(146, 116, 92, 255), outline=OUTLINE, width=10),
        d.ellipse((84, 58, W - 84, 192), fill=(164, 132, 104, 255), outline=OUTLINE, width=10),
        d.ellipse((116, 108, 142, 134), fill=(*GOLD, 255), outline=OUTLINE, width=6),
        d.ellipse((178, 108, 204, 134), fill=(*GOLD, 255), outline=OUTLINE, width=6),
    ))
    mk_tp("props/ancient_temple/env_temple_ancient_mechanism.png", 128, 128, lambda im, d, W, H: (
        d.ellipse((34, 34, W - 34, H - 34), fill=(136, 106, 86, 255), outline=OUTLINE, width=10),
        d.ellipse((88, 88, W - 88, H - 88), fill=(*CYAN, 255), outline=OUTLINE, width=8),
    ))
    mk_tp("environments/ancient_temple/env_temple_stone_gate.png", 256, 256, lambda im, d, W, H: [
        d.rounded_rectangle((px, 104, px + 84, H - 16), radius=14, fill=(146, 114, 88, 255), outline=OUTLINE, width=10) for px in (54, W - 138)
    ] + [d.polygon([(36, 114), (160, 32), (W - 160, 32), (W - 36, 114)], fill=(172, 138, 106, 255), outline=OUTLINE)])
    mk_tp("props/ancient_temple/env_temple_glowing_crystal.png", 96, 128, lambda im, d, W, H: (
        im.alpha_composite(glow((W, H), (16, 16, W - 16, H - 16), CYAN, 135, 18)),
        ImageDraw.Draw(im).polygon([(96, 24), (148, 118), (124, 232), (68, 232), (44, 118)], fill=(*CYAN, 255), outline=OUTLINE),
    ))
    save_w(Image.open(ROOT / "props/bamboo_forest/env_forest_hanging_vines.png").convert("RGBA"), "props/ancient_temple/env_temple_hanging_roots.png")
    mk_tp("props/ancient_temple/env_temple_stone_lantern.png", 96, 160, lambda im, d, W, H: (
        im.alpha_composite(glow((W, H), (18, 48, W - 18, 210), GOLD, 120, 16)),
        ImageDraw.Draw(im).rounded_rectangle((68, 196, 124, 304), radius=10, fill=(136, 106, 86, 255), outline=OUTLINE, width=9),
        ImageDraw.Draw(im).rounded_rectangle((54, 104, 138, 198), radius=14, fill=(*GOLD, 255), outline=OUTLINE, width=9),
        ImageDraw.Draw(im).polygon([(36, 108), (96, 52), (156, 108)], fill=(154, 120, 92, 255), outline=OUTLINE),
    ))
    mk_tp("props/ancient_temple/env_temple_broken_statue.png", 128, 128, lambda im, d, W, H: d.rounded_rectangle((46, 98, W - 46, 234), radius=36, fill=(136, 106, 86, 255), outline=OUTLINE, width=10))
    mk_tp("environments/ancient_temple/env_temple_decorative_arch.png", 256, 224, lambda im, d, W, H: d.arc((36, 36, W - 36, H * 2 - 64), start=180, end=360, fill=(154, 120, 92, 255), width=42))
    print("Built World 4 — Candi Terlarang.")


# ==============================================================================
# 8.5 WORLD 5: ALAM ARWAH (spirit_world)
# ==============================================================================
def build_world5_spirit_world() -> None:
    W, H = 1920, 1080
    sky = make_gradient_sky((18, 22, 56), (44, 48, 104), (78, 114, 152), 505)
    save_w(sky, "backgrounds/spirit_world/bg_spirit_celestial_sky.png")

    aur = Image.new("RGBA", (W, H), (*CYAN, 0))
    ad = ImageDraw.Draw(aur)
    for ay, rgb in [(210, CYAN), (290, LAVENDER), (360, GOLD)]:
        pts = [(x, ay + int(42 * math.sin(2 * math.pi * x / W * 2 + ay))) for x in range(0, W + 16, 16)]
        ad.line(pts, fill=(*rgb, 95), width=56)
    save_w(aur.filter(ImageFilter.GaussianBlur(28)), "backgrounds/spirit_world/bg_spirit_aurora.png")

    isl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    idraw = ImageDraw.Draw(isl)
    for ix, iy, iw in [(340, 520, 180), (960, 420, 240), (1540, 560, 200)]:
        idraw.polygon([(ix - iw, iy), (ix + iw, iy), (ix + iw // 2, iy + 90), (ix, iy + 135), (ix - iw // 2, iy + 90)], fill=(54, 68, 118, 235))
        idraw.ellipse((ix - iw, iy - 28, ix + iw, iy + 28), fill=(112, 188, 196, 245))
    save_w(isl, "backgrounds/spirit_world/bg_spirit_floating_islands.png")

    wf_bg = Image.new("RGBA", (W, H), (*CYAN, 0))
    for ix, iy in [(340, 540), (960, 440), (1540, 580)]:
        ImageDraw.Draw(wf_bg).rounded_rectangle((ix - 24, iy, ix + 24, H), radius=12, fill=(*CYAN, 110))
    save_w(wf_bg.filter(ImageFilter.GaussianBlur(6)), "backgrounds/spirit_world/bg_spirit_magical_waterfalls.png")

    scl = Image.new("RGBA", (W, H), (*LAVENDER, 0))
    for cx, cy in [(280, 720), (880, 780), (1480, 730)]:
        ImageDraw.Draw(scl).rounded_rectangle((cx - 280, cy - 48, cx + 280, cy + 48), radius=46, fill=(*LAVENDER, 95))
    save_w(scl.filter(ImageFilter.GaussianBlur(8)), "backgrounds/spirit_world/bg_spirit_clouds.png")

    sp_p = Image.new("RGBA", (W, H), (*CYAN, 0))
    rng = random.Random(555)
    for _ in range(45):
        px, py = rng.randint(40, W - 40), rng.randint(80, H - 120)
        ImageDraw.Draw(sp_p).ellipse((px - 8, py - 8, px + 8, py + 8), fill=(*CYAN, 165))
    save_w(sp_p.filter(ImageFilter.GaussianBlur(3)), "backgrounds/spirit_world/bg_spirit_floating_particles.png")

    mist = Image.new("RGBA", (W, H), (*CYAN, 0))
    for cx in (360, 1020, 1640):
        ImageDraw.Draw(mist).ellipse((cx - 480, 820, cx + 480, 1080), fill=(*CYAN, 62))
    save_w(mist.filter(ImageFilter.GaussianBlur(42)), "backgrounds/spirit_world/bg_spirit_foreground_mist.png")

    build_world_tileset(
        "tilesets/tileset_spirit_terrain.png",
        (78, 148, 168, 255), (124, 204, 214, 255), (186, 246, 242, 255),
        (68, 66, 114, 255), (50, 48, 88, 255),
        (134, 178, 224, 255), (186, 224, 248, 255), GOLD,
    )

    def mk_sp(rel: str, w: int, h: int, fn) -> None:
        im = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
        fn(im, ImageDraw.Draw(im), w * 2, h * 2)
        save_w(im, rel, (w, h))

    mk_sp("environments/spirit_world/env_spirit_cloud_platform.png", 192, 64, lambda im, d, W, H: (
        [d.ellipse((cx - 58, 22, cx + 58, 104), fill=(*CREAM, 235), outline=OUTLINE, width=9) for cx in (96, 192, 288)],
        d.rounded_rectangle((48, 36, W - 48, 96), radius=28, fill=(*CREAM, 245)),
    ))
    mk_sp("environments/spirit_world/env_spirit_energy_bridge.png", 256, 64, lambda im, d, W, H: (
        im.alpha_composite(glow((W, H), (16, 20, W - 16, 108), CYAN, 135, 14)),
        ImageDraw.Draw(im).rounded_rectangle((18, 42, W - 18, 86), radius=18, fill=(*CYAN, 220), outline=OUTLINE, width=8),
    ))
    mk_sp("environments/spirit_world/env_spirit_tree.png", 256, 320, lambda im, d, W, H: (
        im.alpha_composite(glow((W, H), (60, 40, W - 60, 380), CYAN, 115, 28)),
        ImageDraw.Draw(im).polygon([(220, 610), (242, 310), (270, 310), (292, 610)], fill=(*CREAM, 255), outline=OUTLINE),
        [ImageDraw.Draw(im).ellipse((cx - 118, cy - 86, cx + 118, cy + 86), fill=col, outline=OUTLINE, width=9) for cx, cy, col in [(166, 240, (*LAVENDER, 245)), (346, 240, (*LAVENDER, 245)), (256, 168, (*CYAN, 255))]],
    ))
    mk_sp("props/spirit_world/env_spirit_floating_crystal.png", 96, 128, lambda im, d, W, H: (
        im.alpha_composite(glow((W, H), (20, 20, W - 20, H - 20), GOLD, 130, 16)),
        ImageDraw.Draw(im).polygon([(96, 20), (150, 128), (96, 236), (42, 128)], fill=(*GOLD, 255), outline=OUTLINE),
    ))
    mk_sp("props/spirit_world/env_spirit_magical_lantern.png", 96, 160, lambda im, d, W, H: (
        im.alpha_composite(glow((W, H), (16, 40, W - 16, 240), CYAN, 135, 18)),
        ImageDraw.Draw(im).ellipse((42, 72, 150, 212), fill=(*CYAN, 245), outline=OUTLINE, width=9),
        ImageDraw.Draw(im).ellipse((70, 110, 122, 174), fill=(*CREAM, 255)),
    ))
    mk_sp("props/spirit_world/env_spirit_soul_flower.png", 96, 96, lambda im, d, W, H: (
        [d.ellipse((96 + math.cos(k * math.pi / 3) * 32 - 22, 86 + math.sin(k * math.pi / 3) * 32 - 22,
                    96 + math.cos(k * math.pi / 3) * 32 + 22, 86 + math.sin(k * math.pi / 3) * 32 + 22),
                   fill=(*CYAN, 245), outline=OUTLINE, width=7) for k in range(6)],
        d.ellipse((76, 66, 116, 106), fill=(*GOLD, 255), outline=OUTLINE, width=6),
    ))
    save_w(Image.open(ROOT / "interactables/exit_portal/interact_portal_active_01.png").convert("RGBA"), "environments/spirit_world/env_spirit_ancient_portal.png")
    mk_sp("props/spirit_world/env_spirit_floating_stone.png", 128, 128, lambda im, d, W, H: d.polygon([(40, 96), (216, 96), (174, 188), (128, 224), (82, 188)], fill=(104, 114, 168, 255), outline=OUTLINE))
    mk_sp("environments/spirit_world/env_spirit_celestial_arch.png", 256, 224, lambda im, d, W, H: d.arc((36, 36, W - 36, H * 2 - 56), start=180, end=360, fill=(*GOLD, 255), width=36))
    save_w(Image.open(ROOT / "environments/bamboo_forest/env_forest_waterfall_sheet.png").convert("RGBA"), "props/spirit_world/env_spirit_waterfall_sheet.png")
    print("Built World 5 — Alam Arwah.")


if __name__ == "__main__":
    build_world2_bamboo_forest()
    build_world3_cemetery()
    build_world4_ancient_temple()
    build_world5_spirit_world()
