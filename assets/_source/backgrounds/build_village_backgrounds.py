#!/usr/bin/env python3
"""
Generates World 1: Kampung Sunyi layered seamless parallax backgrounds (1920x1080)
and stylized hand-drawn-feel Indonesian village props matching the cute spooky
fantasy palette (#171A2C, #252940, #39354F, #A6EDE2, #BAA4EB, #F4CE85).
"""

import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path("/home/kurob/code/games/poci-jalan-pulang/assets")
BG_DIR = ROOT / "backgrounds" / "village"
ENV_DIR = ROOT / "environments" / "village"
PROP_DIR = ROOT / "props" / "village"

W, H = 1920, 1080
OUTLINE = (57, 53, 79, 255)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp_rgb(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return (int(lerp(c1[0], c2[0], t)), int(lerp(c1[1], c2[1], t)), int(lerp(c1[2], c2[2], t)))


def draw_seamless(canvas: Image.Image, draw_fn, x: float, *args, **kwargs) -> None:
    """Draw an element at x, x-W, and x+W so horizontal parallax tiles seamlessly."""
    for shift in (-W, 0, W):
        draw_fn(canvas, x + shift, *args, **kwargs)


def make_sky() -> None:
    img = Image.new("RGBA", (W, H), (23, 26, 44, 255))
    d = ImageDraw.Draw(img)
    stops = [
        (0.0, (19, 22, 39)),
        (0.42, (31, 36, 62)),
        (0.75, (48, 52, 86)),
        (1.0, (66, 66, 104)),
    ]
    for y in range(H):
        t = y / (H - 1)
        for i in range(len(stops) - 1):
            t0, c0 = stops[i]
            t1, c1 = stops[i + 1]
            if t0 <= t <= t1:
                col = lerp_rgb(c0, c1, (t - t0) / (t1 - t0))
                d.line([(0, y), (W, y)], fill=(*col, 255))
                break

    # Subtle radial horizon glow behind moon area
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((1120, -140, 1980, 680), fill=(186, 164, 235, 36))
    gd.ellipse((1280, -20, 1820, 520), fill=(166, 237, 226, 30))
    glow = glow.filter(ImageFilter.GaussianBlur(85))
    img.alpha_composite(glow)

    # Soft twinkling stars
    rng = random.Random(77)
    d = ImageDraw.Draw(img)
    star_colors = [(247, 244, 238), (166, 237, 226), (244, 206, 133), (218, 210, 248)]
    for _ in range(135):
        sx = rng.randint(16, W - 16)
        sy = rng.randint(18, int(H * 0.68))
        r = rng.choice([1, 1, 2, 2, 3])
        col = rng.choice(star_colors)
        alpha = rng.randint(110, 235)
        if r >= 3:
            d.line([(sx - 6, sy), (sx + 6, sy)], fill=(*col, alpha), width=2)
            d.line([(sx, sy - 6), (sx, sy + 6)], fill=(*col, alpha), width=2)
            d.ellipse((sx - 2, sy - 2, sx + 2, sy + 2), fill=(255, 255, 255, alpha))
        else:
            d.ellipse((sx - r, sy - r, sx + r, sy + r), fill=(*col, alpha))

    img.save(BG_DIR / "bg_village_sky.png")
    print("Saved bg_village_sky.png")


def make_moon() -> None:
    S = 512
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    # Soft mystical outer halo
    halo = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse((58, 58, S - 58, S - 58), fill=(244, 206, 133, 65))
    hd.ellipse((98, 98, S - 98, S - 98), fill=(166, 237, 226, 70))
    halo = halo.filter(ImageFilter.GaussianBlur(38))
    img.alpha_composite(halo)

    # Supersampled moon body
    hi = Image.new("RGBA", (S * 2, S * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(hi)
    d.ellipse((240, 240, 784, 784), fill=(247, 242, 226, 255), outline=(228, 212, 182, 255), width=8)
    # Soft lavender crescent shading on lower-left
    shade = Image.new("RGBA", (S * 2, S * 2), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.ellipse((240, 240, 784, 784), fill=(214, 204, 232, 95))
    sd.ellipse((292, 212, 820, 740), fill=(0, 0, 0, 0))
    # Soft craters
    craters = [(390, 420, 54), (560, 360, 38), (610, 560, 62), (440, 620, 32), (510, 480, 26)]
    for cx, cy, cr in craters:
        d.ellipse((cx - cr, cy - cr, cx + cr, cy + cr), fill=(230, 222, 208, 175))
        d.ellipse((cx - cr + 8, cy - cr + 6, cx + cr, cy + cr), fill=(242, 236, 222, 145))
    hi.alpha_composite(shade)
    img.alpha_composite(hi.resize((S, S), Image.Resampling.LANCZOS))
    img.save(BG_DIR / "bg_village_moon.png")
    print("Saved bg_village_moon.png")


def make_clouds() -> None:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    clouds = [
        (220, 210, 340, 66, (64, 68, 108, 115)),
        (680, 150, 420, 72, (74, 76, 120, 105)),
        (1180, 260, 380, 64, (68, 72, 114, 110)),
        (1650, 180, 440, 78, (80, 82, 126, 98)),
        (940, 360, 300, 50, (78, 82, 124, 85)),
    ]

    def draw_cloud(canvas: Image.Image, cx: float, cy: float, cw: float, ch: float, col: tuple[int, int, int, int]):
        d = ImageDraw.Draw(canvas)
        # Main soft horizontal base + rounded puffs
        d.rounded_rectangle((cx - cw * 0.5, cy - ch * 0.25, cx + cw * 0.5, cy + ch * 0.45), radius=ch * 0.35, fill=col)
        puffs = [(-0.28, -0.15, 0.36, 0.9), (-0.04, -0.42, 0.44, 1.15), (0.24, -0.18, 0.34, 0.85)]
        for px, py, pw, ph in puffs:
            rx, ry = cw * pw * 0.5, ch * ph * 0.5
            x0, y0 = cx + cw * px - rx, cy + ch * py - ry
            d.ellipse((x0, y0, x0 + rx * 2, y0 + ry * 2), fill=col)
        # Subtle moonlight top rim
        rim = (186, 164, 235, 45)
        d.arc((cx - cw * 0.26, cy - ch * 0.92, cx + cw * 0.20, cy + ch * 0.12), start=200, end=340, fill=rim, width=4)

    for cx, cy, cw, ch, col in clouds:
        draw_seamless(img, draw_cloud, cx, cy, cw, ch, col)

    img = img.filter(ImageFilter.GaussianBlur(2.5))
    img.save(BG_DIR / "bg_village_clouds.png")
    print("Saved bg_village_clouds.png")


def make_mountains() -> None:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Far volcanic mountain ridge (periodic in W for seamless tiling!)
    far_pts = []
    for x in range(0, W + 4, 4):
        th = 2.0 * math.pi * x / W
        y = (
            650
            - 170 * math.exp(-((x - 420) / 260) ** 2)
            - 215 * math.exp(-((x - 1340) / 310) ** 2)
            - 95 * math.exp(-((x - 900) / 180) ** 2)
            - 42 * math.sin(th * 2.0 + 0.4)
            - 18 * math.sin(th * 5.0)
        )
        far_pts.append((x, y))
    far_pts += [(W, H), (0, H)]
    d.polygon(far_pts, fill=(38, 42, 74, 255))

    # Subtle lavender moonlight rim on mountain ridge
    d.line(far_pts[:-2], fill=(92, 94, 140, 150), width=4)

    # Closer rolling hills & rice terrace contour
    near_pts = []
    for x in range(0, W + 4, 4):
        th = 2.0 * math.pi * x / W
        y = (
            745
            - 68 * math.sin(th + 1.1)
            - 36 * math.sin(th * 3.0 - 0.5)
            - 14 * math.cos(th * 6.0)
        )
        near_pts.append((x, y))
    near_pts += [(W, H), (0, H)]
    d.polygon(near_pts, fill=(30, 35, 62, 255))
    d.line(near_pts[:-2], fill=(74, 84, 118, 120), width=3)

    img.save(BG_DIR / "bg_village_mountains.png")
    print("Saved bg_village_mountains.png")


def draw_javanese_house(d: ImageDraw.ImageDraw, x: float, base_y: float, scale: float, silhouette: bool = False) -> None:
    """Draw a cute stylized Indonesian traditional village house (limasan/joglo roof)."""
    s = scale
    wall_col = (26, 31, 56, 255) if silhouette else (92, 71, 66, 255)
    wall_sh = (22, 26, 48, 255) if silhouette else (70, 54, 54, 255)
    roof_col = (34, 38, 68, 255) if silhouette else (104, 62, 68, 255)
    roof_hi = (56, 62, 98, 255) if silhouette else (138, 84, 86, 255)
    out = None if silhouette else OUTLINE
    lw = max(2, int(4 * s))

    # Wooden stilts
    if not silhouette:
        for sx in (-66, -24, 24, 66):
            d.rectangle((x + sx * s - 6 * s, base_y - 26 * s, x + sx * s + 6 * s, base_y), fill=(62, 46, 48, 255), outline=out, width=max(1, lw // 2))

    # Main wall body
    wy0 = base_y - 110 * s
    wy1 = base_y - (22 * s if not silhouette else 0)
    d.rounded_rectangle((x - 76 * s, wy0, x + 76 * s, wy1), radius=8 * s, fill=wall_col, outline=out, width=lw)
    if not silhouette:
        # Subtle lower shade + plank lines
        d.rectangle((x - 74 * s, wy1 - 24 * s, x + 74 * s, wy1 - 2 * s), fill=wall_sh)
        for px in (-44, -14, 16, 46):
            d.line([(x + px * s, wy0 + 4 * s), (x + px * s, wy1 - 4 * s)], fill=wall_sh, width=max(1, int(2 * s)))

    # Curved limasan clay-tile roof
    roof_pts = [
        (x - 108 * s, wy0 + 12 * s),
        (x - 64 * s, wy0 - 62 * s),
        (x - 26 * s, wy0 - 82 * s),
        (x + 26 * s, wy0 - 82 * s),
        (x + 64 * s, wy0 - 62 * s),
        (x + 108 * s, wy0 + 12 * s),
    ]
    d.polygon(roof_pts, fill=roof_col)
    # Soft top highlight
    d.polygon([(x - 60 * s, wy0 - 58 * s), (x - 24 * s, wy0 - 78 * s), (x + 24 * s, wy0 - 78 * s), (x + 60 * s, wy0 - 58 * s)], fill=roof_hi)
    if not silhouette:
        for i in range(len(roof_pts)):
            d.line([roof_pts[i], roof_pts[(i + 1) % len(roof_pts)]], fill=OUTLINE, width=lw)

    # Warm glowing cozy amber windows (#F4CE85)
    win_col = (244, 206, 133, 245) if not silhouette else (244, 206, 133, 195)
    for wx in (-34, 34):
        wx0, wy_w0 = x + wx * s - 14 * s, wy0 + 24 * s
        wx1, wy_w1 = x + wx * s + 14 * s, wy0 + 54 * s
        d.rounded_rectangle((wx0, wy_w0, wx1, wy_w1), radius=4 * s, fill=win_col, outline=OUTLINE if not silhouette else None, width=max(1, int(3 * s)))
        if not silhouette:
            d.line([(x + wx * s, wy_w0), (x + wx * s, wy_w1)], fill=OUTLINE, width=max(1, int(2 * s)))
            d.line([(wx0, (wy_w0 + wy_w1) * 0.5), (wx1, (wy_w0 + wy_w1) * 0.5)], fill=OUTLINE, width=max(1, int(2 * s)))


def draw_banana_tree(d: ImageDraw.ImageDraw, x: float, base_y: float, scale: float, silhouette: bool = False) -> None:
    s = scale
    trunk_col = (24, 31, 52, 255) if silhouette else (74, 92, 82, 255)
    leaf_dark = (22, 34, 54, 255) if silhouette else (47, 86, 78, 255)
    leaf_mid = (30, 44, 68, 255) if silhouette else (70, 122, 106, 255)
    leaf_hi = (42, 60, 88, 255) if silhouette else (96, 152, 130, 255)
    lw = max(2, int(4 * s))

    # Slightly curved trunk
    pts = [
        (x - 14 * s, base_y), (x - 8 * s, base_y - 115 * s),
        (x + 12 * s, base_y - 115 * s), (x + 18 * s, base_y),
    ]
    d.polygon(pts, fill=trunk_col)
    if not silhouette:
        d.line([pts[0], pts[1], pts[2], pts[3]], fill=OUTLINE, width=lw)

    # Broad drooping banana fronds
    top_x, top_y = x + 2 * s, base_y - 118 * s
    fronds = [
        (-1.0, -0.35, 112, 34, leaf_dark),
        (1.0, -0.30, 114, 34, leaf_dark),
        (-0.85, -0.78, 98, 30, leaf_mid),
        (0.85, -0.74, 100, 30, leaf_mid),
        (-0.32, -1.02, 86, 26, leaf_hi),
        (0.35, -0.98, 86, 26, leaf_hi),
    ]
    for dx, dy, flen, fw, col in fronds:
        ex = top_x + dx * flen * s
        ey = top_y + dy * flen * s + 26 * s
        mx = (top_x + ex) * 0.5
        my = (top_y + ey) * 0.5 - 24 * s
        nx, ny = -dy, dx
        poly = [
            (top_x, top_y),
            (mx + nx * fw * 0.55 * s, my + ny * fw * 0.55 * s),
            (ex, ey),
            (mx - nx * fw * 0.35 * s, my - ny * fw * 0.35 * s),
        ]
        d.polygon(poly, fill=col)
        if not silhouette:
            for i in range(len(poly)):
                d.line([poly[i], poly[(i + 1) % len(poly)]], fill=OUTLINE, width=max(2, int(3.5 * s)))
            d.line([(top_x, top_y), (mx, my), (ex, ey)], fill=OUTLINE, width=max(1, int(2 * s)))


def make_far_houses() -> None:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Continuous low treeline/ground band
    pts = []
    for x in range(0, W + 8, 8):
        th = 2.0 * math.pi * x / W
        y = 835 - 22 * math.sin(th * 2.0) - 12 * math.cos(th * 5.0)
        pts.append((x, y))
    pts += [(W, H), (0, H)]
    d.polygon(pts, fill=(24, 29, 53, 255))

    # Distant village houses & palm silhouettes
    house_xs = [(210, 0.72), (560, 0.62), (980, 0.78), (1380, 0.66), (1710, 0.74)]
    for hx, sc in house_xs:
        draw_seamless(img, lambda c, x, s=sc: draw_javanese_house(ImageDraw.Draw(c), x, 845, s, silhouette=True), hx)
    for tx, sc in [(100, 0.7), (390, 0.8), (770, 0.75), (1180, 0.85), (1540, 0.72)]:
        draw_seamless(img, lambda c, x, s=sc: draw_banana_tree(ImageDraw.Draw(c), x, 850, s, silhouette=True), tx)

    img.save(BG_DIR / "bg_village_far_houses.png")
    print("Saved bg_village_far_houses.png")


def make_midground() -> None:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Soft rolling village earth base
    pts = [(x, 912 - 16 * math.sin(2.0 * math.pi * x / W * 3.0)) for x in range(0, W + 8, 8)]
    pts += [(W, H), (0, H)]
    d.polygon(pts, fill=(20, 25, 44, 255))

    # Midground stylized trees, bamboo clumps, and cozy village rooftops
    def draw_bamboo_clump(canvas: Image.Image, x: float) -> None:
        dd = ImageDraw.Draw(canvas)
        for ox, tilt, bh in [(-24, -18, 290), (-4, 8, 340), (18, 22, 265)]:
            x0, y0 = x + ox, 920
            x1, y1 = x0 + tilt, y0 - bh
            dd.line([(x0, y0), (x1, y1)], fill=(28, 44, 62, 255), width=11)
            # Bamboo nodes
            for k in range(1, 5):
                t = k / 5.0
                nx, ny = lerp(x0, x1, t), lerp(y0, y1, t)
                dd.line([(nx - 7, ny), (nx + 7, ny)], fill=(54, 78, 96, 210), width=3)
            # Top feathery leaves
            for lx, ly in [(-32, -10), (28, -14), (-22, 18), (34, 14)]:
                dd.ellipse((x1 + lx - 22, y1 + ly - 8, x1 + lx + 22, y1 + ly + 8), fill=(32, 54, 72, 235))

    for bx in (150, 620, 1140, 1620):
        draw_seamless(img, draw_bamboo_clump, bx)

    for hx, sc in [(370, 1.05), (920, 0.92), (1440, 1.1)]:
        draw_seamless(img, lambda c, x, s=sc: draw_javanese_house(ImageDraw.Draw(c), x, 922, s, silhouette=True), hx)
    for tx, sc in [(520, 1.15), (760, 0.95), (1280, 1.18), (1810, 1.05)]:
        draw_seamless(img, lambda c, x, s=sc: draw_banana_tree(ImageDraw.Draw(c), x, 925, s, silhouette=True), tx)

    # Warm distant floating fireflies / lantern dots
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    rng = random.Random(19)
    for _ in range(28):
        fx = rng.randint(40, W - 40)
        fy = rng.randint(680, 900)
        col = rng.choice([(166, 237, 226, 170), (244, 206, 133, 180)])
        gd.ellipse((fx - 10, fy - 10, fx + 10, fy + 10), fill=col)
    glow = glow.filter(ImageFilter.GaussianBlur(7))
    img.alpha_composite(glow)

    img.save(BG_DIR / "bg_village_midground.png")
    print("Saved bg_village_midground.png")


def make_foreground_and_fog() -> None:
    # Foreground subtle bottom silhouettes (never blocks gameplay!)
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def draw_tuft(canvas: Image.Image, x: float, h: float):
        d = ImageDraw.Draw(canvas)
        for ox, tilt, bh in [(-24, -22, h * 0.85), (0, -6, h), (22, 24, h * 0.78)]:
            pts = [(x + ox - 12, H), (x + ox + tilt, H - bh), (x + ox + 12, H)]
            d.polygon(pts, fill=(14, 16, 30, 235))

    rng = random.Random(55)
    for gx in range(40, W, 115):
        draw_seamless(fg, draw_tuft, gx + rng.randint(-20, 20), rng.randint(65, 115))
    fg = fg.filter(ImageFilter.GaussianBlur(1.5))
    fg.save(BG_DIR / "bg_village_foreground.png")

    # Soft seamless nocturnal fog band
    fog = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fog)
    for cx, cy, rx, ry, a in [
        (240, 820, 420, 95, 42), (760, 860, 480, 110, 38),
        (1280, 810, 440, 100, 44), (1740, 870, 460, 105, 36),
    ]:
        draw_seamless(fog, lambda c, x, y=cy, w=rx, h=ry, al=a: ImageDraw.Draw(c).ellipse((x - w, y - h, x + w, y + h), fill=(186, 164, 235, al)), cx)
    fog = fog.filter(ImageFilter.GaussianBlur(42))
    fog.save(BG_DIR / "bg_village_fog.png")
    print("Saved bg_village_foreground.png and bg_village_fog.png")


def make_village_props() -> None:
    ENV_DIR.mkdir(parents=True, exist_ok=True)
    PROP_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Traditional Wooden House 01 (512x512, 2x supersampled)
    im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    draw_javanese_house(ImageDraw.Draw(im), 512, 920, 3.6, silhouette=False)
    im.resize((512, 512), Image.Resampling.LANCZOS).save(ENV_DIR / "env_village_house_01.png")

    # 2. Banana Tree 01 (384x512)
    im = Image.new("RGBA", (768, 1024), (0, 0, 0, 0))
    draw_banana_tree(ImageDraw.Draw(im), 384, 940, 3.3, silhouette=False)
    im.resize((384, 512), Image.Resampling.LANCZOS).save(ENV_DIR / "env_village_banana_tree_01.png")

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
    BG_DIR.mkdir(parents=True, exist_ok=True)
    make_sky()
    make_moon()
    make_clouds()
    make_mountains()
    make_far_houses()
    make_midground()
    make_foreground_and_fog()
    make_village_props()
