#!/usr/bin/env python3
"""Generator tileset tanah Hutan Bambu (World 2).

Master 1024x768 = grid 4x3 sel @256px; runtime 256x192 = @64px.
Layout sel yang dipakai game (level_world2.gd, TILE=64, GRASS_OVERHANG=10):
  (0,0),(0,1) tepi jurang kiri   (3,0),(3,1) tepi jurang kanan
  (1,0),(2,0) rumput atas        (1,1),(2,1) tanah isi (seamless H & V)
"""
import math
import random
import shutil
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "tools/tileset_forest_terrain_master.png"
RUNTIME = ROOT / "assets/worlds/world-2-bamboo_forest/tilesets/tileset_forest_terrain.png"
BACKUP = ROOT / "tools/backup_forest_tileset"

S = 256          # ukuran sel master
SS = 2           # supersampling gambar
T = S * SS       # kanvas kerja per sel (512x512)

# Palet selaras dengan shrine batu berlumut, bambu jade, akar platform, dan jamur World 2
OUTLINE = (14, 24, 28)

GRASS_DD  = (18, 52, 46)
GRASS_D   = (28, 82, 66)
GRASS_M   = (48, 126, 94)
GRASS_L   = (86, 174, 128)
GRASS_H   = (142, 222, 184)
GRASS_RIM = (186, 246, 218)

# Tanah hutan malam: deep slate-umber dengan lapisan humus hangat yang lembut
SOIL_DD = (22, 26, 34)
SOIL_D  = (32, 37, 45)
SOIL_M  = (46, 48, 54)
SOIL_W  = (62, 54, 52)    # humus cokelat-gelap lembut (selaras akar & kayu)
SOIL_L  = (68, 72, 78)

STONE_D = (36, 46, 54)
STONE_M = (56, 70, 78)
STONE_L = (84, 102, 108)
STONE_H = (122, 146, 148)

ROOT_D  = (36, 28, 26)
ROOT_M  = (68, 52, 42)
ROOT_L  = (106, 84, 66)

MOSS_D  = (30, 74, 58)
MOSS_M  = (60, 122, 84)
MOSS_L  = (108, 172, 118)

# Y permukaan tanah pada kanvas T=512 (GRASS_OVERHANG=10px @64px => 80px @512px)
SURFACE_Y = int(10.0 / 64.0 * T)  # 80


def lerp(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def get_pixels(im):
    return list(im.get_flattened_data()) if hasattr(im, "get_flattened_data") else list(im.getdata())


def periodic_noise(size, cells, seed, octaves=3):
    rnd = random.Random(seed)
    out = Image.new("L", (size, size), 128)
    acc = [0.0] * (size * size)
    amp = 1.0
    total = 0.0
    c = cells
    for _ in range(octaves):
        lat = Image.new("L", (c, c))
        lat.putdata([rnd.randint(0, 255) for _ in range(c * c)])
        big = Image.new("L", (c + 1, c + 1))
        big.paste(lat, (0, 0))
        for i in range(c):
            big.putpixel((c, i), lat.getpixel((0, i)))
            big.putpixel((i, c), lat.getpixel((i, 0)))
        big.putpixel((c, c), lat.getpixel((0, 0)))
        up = big.resize((size, size), Image.Resampling.BICUBIC)
        px = get_pixels(up)
        for i, v in enumerate(px):
            acc[i] += v * amp
        total += amp
        amp *= 0.55
        c = min(c * 2, size // 2)
    out.putdata([max(0, min(255, int(v / total))) for v in acc])
    return out


_SOIL_BASE_CACHE = None


def soil_canvas(seed=900):
    """Tekstur tanah hutan periodik H & V (512x512) tanpa garis sambungan."""
    global _SOIL_BASE_CACHE
    if _SOIL_BASE_CACHE is not None and seed == 900:
        return _SOIL_BASE_CACHE.copy()
    size = T
    n1 = periodic_noise(size, 4, seed, octaves=3)
    n2 = periodic_noise(size, 9, seed + 11, octaves=2)
    n3 = periodic_noise(size, 24, seed + 23, octaves=1)
    n_warm = periodic_noise(size, 5, seed + 37, octaves=2)
    p1, p2, p3, pw = get_pixels(n1), get_pixels(n2), get_pixels(n3), get_pixels(n_warm)

    img = Image.new("RGBA", (size, size))
    data = []
    for i in range(size * size):
        v = (p1[i] * 0.50 + p2[i] * 0.34 + p3[i] * 0.16) / 255.0
        w = pw[i] / 255.0
        col = lerp(SOIL_DD, SOIL_M, (v - 0.16) * 1.48)
        if w > 0.38:
            col = lerp(col, SOIL_W, (w - 0.38) * 0.92)
        if v > 0.70:
            col = lerp(col, SOIL_L, (v - 0.70) * 1.35)
        data.append(col + (255,))
    img.putdata(data)
    if seed == 900:
        _SOIL_BASE_CACHE = img.copy()
    return img


def poly_rock(cx, cy, rx, ry, rnd, verts=9):
    pts = []
    for i in range(verts):
        a = (i / verts) * math.tau + rnd.uniform(-0.14, 0.14)
        rad = rnd.uniform(0.80, 1.12)
        pts.append((cx + math.cos(a) * rx * rad, cy + math.sin(a) * ry * rad))
    return pts


def draw_rock(layer, cx, cy, rx, ry, rnd, mossy=False, bright=1.0, embedded=False):
    """Gambar batu ke overlay RGBA yang aman untuk alpha_composite."""
    d = ImageDraw.Draw(layer, "RGBA")
    pts = poly_rock(cx, cy, rx, ry, rnd)
    sh = [(p[0] + 3, p[1] + 5) for p in pts]
    d.polygon(sh, fill=(14, 18, 24, 130 if embedded else 175))
    d.polygon(pts, fill=OUTLINE + (200 if embedded else 255,))
    inner = [(cx + (p[0] - cx) * 0.88, cy + (p[1] - cy) * 0.88) for p in pts]
    base_c = lerp(SOIL_M, STONE_M, 0.55 * bright) if embedded else lerp(STONE_D, STONE_M, 0.65 * bright)
    d.polygon(inner, fill=base_c + (255,))
    lit_c = (cx - rx * 0.16, cy - ry * 0.24)
    lit = [(lit_c[0] + (p[0] - lit_c[0]) * 0.68, lit_c[1] + (p[1] - lit_c[1]) * 0.62) for p in inner]
    lit_col = lerp(STONE_M, STONE_L, 0.50 * bright) if embedded else lerp(STONE_M, STONE_L, 0.72 * bright)
    d.polygon(lit, fill=lit_col + (225,))
    rim = [(lit_c[0] + (p[0] - lit_c[0]) * 0.36, lit_c[1] + (p[1] - lit_c[1]) * 0.32) for p in inner]
    rim_col = lerp(STONE_L, STONE_H, 0.35 * bright) if embedded else lerp(STONE_L, STONE_H, 0.62 * bright)
    d.polygon(rim, fill=rim_col + (165,))
    if mossy:
        mpts = [(cx + (p[0] - cx) * 0.72, cy - ry * 0.30 + (p[1] - cy) * 0.36) for p in inner]
        d.polygon(mpts, fill=MOSS_M + (215,))
        mhi = [(cx + (p[0] - cx) * 0.45, cy - ry * 0.40 + (p[1] - cy) * 0.20) for p in inner]
        d.polygon(mhi, fill=MOSS_L + (180,))


def draw_soil_root(layer, x, y, ang, ln, rnd, thick=5):
    d = ImageDraw.Draw(layer, "RGBA")
    pts = [(x, y)]
    cx, cy, a = x, y, ang
    steps = 10
    for _ in range(steps):
        a += rnd.uniform(-0.36, 0.36)
        cx += math.cos(a) * ln / steps
        cy += math.sin(a) * ln / steps
        pts.append((cx, cy))
    d.line(pts, fill=OUTLINE + (210,), width=thick + 4, joint="curve")
    d.line(pts, fill=ROOT_M + (245,), width=thick, joint="curve")
    d.line([(p[0] - 1, p[1] - 1.5) for p in pts], fill=ROOT_L + (170,), width=max(1, thick // 2), joint="curve")
    if len(pts) > 5:
        bx, by = pts[5]
        ba = a + rnd.choice([-0.68, 0.68])
        bpts = [(bx, by),
                (bx + math.cos(ba) * ln * 0.22, by + math.sin(ba) * ln * 0.22),
                (bx + math.cos(ba + 0.25) * ln * 0.40, by + math.sin(ba + 0.25) * ln * 0.40)]
        d.line(bpts, fill=OUTLINE + (190,), width=max(2, thick - 1), joint="curve")
        d.line(bpts, fill=ROOT_M + (230,), width=max(1, thick - 2), joint="curve")


def draw_leaf_shape(d, x, y, ang, length, width, c_dark, c_mid, c_hi=None, outline=True, outline_col=OUTLINE):
    ca, sa = math.cos(ang), math.sin(ang)
    nx, ny = -sa, ca
    upper, lower = [], []
    steps = 8
    for i in range(steps + 1):
        t = i / steps
        w = math.sin(math.pow(t, 0.72) * math.pi) * width * 0.5
        bx, by = x + ca * length * t, y + sa * length * t
        upper.append((bx + nx * w, by + ny * w))
        lower.append((bx - nx * w * 0.85, by - ny * w * 0.85))
    poly = upper + list(reversed(lower))
    if outline:
        d.polygon(poly, fill=outline_col + (255,), outline=outline_col + (255,))
    cx = sum(p[0] for p in poly) / len(poly)
    cy = sum(p[1] for p in poly) / len(poly)
    inner = [(cx + (p[0] - cx) * 0.86, cy + (p[1] - cy) * 0.86) for p in poly]
    d.polygon(inner, fill=c_dark + (255,))
    lit = [(cx + (p[0] - cx) * 0.66, cy + (p[1] - cy) * 0.66) for p in upper] + [(cx, cy)]
    d.polygon(lit, fill=c_mid + (255,))
    if c_hi is not None:
        d.line([(x + ca * length * 0.22 + nx * width * 0.14, y + sa * length * 0.22 + ny * width * 0.14),
                (x + ca * length * 0.72 + nx * width * 0.10, y + sa * length * 0.72 + ny * width * 0.10)],
               fill=c_hi + (180,), width=max(1, int(width * 0.12)))


def detail_soil(img, seed, x_min=48, x_max=None, y_min=48, y_max=None, stones=5, roots=1, pebbles=8):
    if x_max is None:
        x_max = T - 48
    if y_max is None:
        y_max = T - 48
    rnd = random.Random(seed)

    # 1. Gumpalan lapisan tanah lembut via overlay terpisah + Gaussian blur (alpha-safe!)
    strata = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    sd = ImageDraw.Draw(strata, "RGBA")
    for _ in range(9):
        rx = rnd.randint(48, 96)
        ry = rnd.randint(24, 52)
        cx = rnd.randint(x_min + 20, max(x_min + 21, x_max - 20))
        cy = rnd.randint(y_min + 20, max(y_min + 21, y_max - 20))
        col = rnd.choice([SOIL_DD + (72,), SOIL_W + (68,), SOIL_L + (42,)])
        sd.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=col)
    strata = strata.filter(ImageFilter.GaussianBlur(14))
    img.alpha_composite(strata)

    # 2. Batu & kerikil tertanam halus di tanah (layer tersendiri lalu composite)
    details = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    dd = ImageDraw.Draw(details, "RGBA")
    placed = []
    for _ in range(stones):
        rx = rnd.randint(22, 46)
        ry = int(rx * rnd.uniform(0.54, 0.76))
        for _try in range(14):
            cx = rnd.randint(x_min + rx, max(x_min + rx + 1, x_max - rx))
            cy = rnd.randint(y_min + ry, max(y_min + ry + 1, y_max - ry))
            if all(math.hypot(cx - ox, cy - oy) > (rx + orx) * 1.05 for ox, oy, orx in placed):
                placed.append((cx, cy, rx))
                draw_rock(details, cx, cy, rx, ry, rnd, mossy=False, bright=rnd.uniform(0.48, 0.85), embedded=True)
                break

    for _ in range(pebbles):
        rx = rnd.randint(6, 13)
        ry = int(rx * rnd.uniform(0.55, 0.85))
        cx = rnd.randint(x_min, x_max)
        cy = rnd.randint(y_min, y_max)
        dd.ellipse((cx - rx - 1, cy - ry - 1, cx + rx + 1, cy + ry + 1), fill=OUTLINE + (165,))
        dd.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=STONE_D + (230,))
        dd.ellipse((cx - rx * 0.6, cy - ry * 0.7, cx + rx * 0.2, cy + ry * 0.1), fill=STONE_M + (195,))

    for _ in range(roots):
        cx = rnd.randint(x_min + 30, max(x_min + 31, x_max - 30))
        cy = rnd.randint(y_min + 26, max(y_min + 27, y_max - 26))
        draw_soil_root(details, cx, cy, rnd.uniform(-0.7, 0.7), rnd.randint(68, 115), rnd, thick=rnd.randint(4, 6))

    img.alpha_composite(details)


def draw_grass_cap(img, seed, side=None, variant=0):
    """Gambar lapisan rumput berlumut + overhang daun organik dengan bagian atas TRANSPARAN."""
    rnd = random.Random(seed)
    steps = 36
    top_profile = []
    for i in range(steps + 1):
        u = i / steps
        x = u * T
        # Gelombang periodik di x=0 & x=T agar seamless antar-tile
        wave = 3.5 * math.sin(u * math.tau * 2.0) + 2.0 * math.sin(u * math.tau * 3.0)
        corner_drop = 0.0
        if side == "left" and u < 0.18:
            k = (0.18 - u) / 0.18
            corner_drop = 28.0 * (k ** 2.1)
        elif side == "right" and u > 0.82:
            k = (u - 0.82) / 0.18
            corner_drop = 28.0 * (k ** 2.1)
        top_profile.append((x, SURFACE_Y + wave + corner_drop))

    # Potong bagian tanah di atas garis permukaan menjadi transparan
    soil_mask = Image.new("L", (T, T), 0)
    ImageDraw.Draw(soil_mask).polygon([(0, T)] + [(x, y + 8) for x, y in top_profile] + [(T, T)], fill=255)
    img.putalpha(ImageChops.multiply(img.getchannel("A"), soil_mask))

    # Profil bawah overhang rumput — organik & tidak monoton, tetap periodik di u=0 & u=1!
    bot_profile = []
    for i in range(steps + 1):
        u = i / steps
        x = u * T
        # Kombinasi harmonik periodik menghasilkan kelopak besar-kecil alami
        sc = (
            18.0 * math.sin(u * math.tau * 2.0 + 0.5)
            + 14.0 * math.sin(u * math.tau * 3.0 + 1.9)
            + 11.0 * math.cos(u * math.tau * 5.0 + 0.3)
        )
        y = SURFACE_Y + 68 + sc
        if side == "left" and u < 0.16:
            y += 26 * ((0.16 - u) / 0.16)
        elif side == "right" and u > 0.84:
            y += 26 * ((u - 0.84) / 0.16)
        bot_profile.append((x, y))

    # Bayangan lembut jatuh di tanah tepat di bawah bibir rumput
    sh_layer = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    ImageDraw.Draw(sh_layer, "RGBA").polygon(
        [(x, y + 10) for x, y in top_profile] + [(x, y + 26) for x, y in reversed(bot_profile)],
        fill=(10, 14, 20, 195),
    )
    sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(10))
    sh_layer.putalpha(ImageChops.multiply(sh_layer.getchannel("A"), img.getchannel("A")))
    img.alpha_composite(sh_layer)

    # Akar/sulur kecil menggantung di bawah bibir rumput pada varian tertentu
    if side is None and variant == 1:
        r_ov = Image.new("RGBA", (T, T), (0, 0, 0, 0))
        draw_soil_root(r_ov, T * 0.44, SURFACE_Y + 72, 1.52, 86, random.Random(seed + 7), thick=5)
        draw_soil_root(r_ov, T * 0.47, SURFACE_Y + 70, 1.15, 58, random.Random(seed + 13), thick=4)
        img.alpha_composite(r_ov)

    # Layer pita rumput utama
    cap = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cap, "RGBA")

    # Helai rumput kecil menyembul ke area transparan atas
    x_s = 46 if side == "left" else 18
    x_e = T - 46 if side == "right" else T - 18
    for i in range(15):
        u = i / 14.0
        gx = x_s + u * (x_e - x_s) + rnd.uniform(-7, 7)
        gy = SURFACE_Y + 10
        ang = -math.pi * 0.5 + rnd.uniform(-0.52, 0.52)
        draw_leaf_shape(cd, gx, gy, ang, rnd.uniform(22, 44), rnd.uniform(8, 13), GRASS_D, GRASS_M, GRASS_H, outline=True)

    # 1 rumpun rumput/daun menonjol alami per tile (seperti referensi world 1)
    tuft_x = T * (0.28 if variant == 0 else 0.68)
    if side == "left":
        tuft_x = T * 0.56
    elif side == "right":
        tuft_x = T * 0.44
    for ang, ln, wd in [(-2.35, 48, 14), (-1.92, 62, 16), (-1.50, 66, 17), (-1.12, 56, 15), (-0.78, 46, 13)]:
        draw_leaf_shape(cd, tuft_x, SURFACE_Y + 14, ang, ln, wd, GRASS_D, GRASS_L, GRASS_RIM, outline=True)

    # Badan pita rumput penuh dengan gradasi & noise painterly
    cap_poly = top_profile + list(reversed(bot_profile))
    body_mask = Image.new("L", (T, T), 0)
    ImageDraw.Draw(body_mask).polygon(cap_poly, fill=255)

    grad = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    gp = grad.load()
    n_tex = periodic_noise(T, 14, seed + 41, octaves=2)
    np_ = get_pixels(n_tex)
    for y in range(max(0, SURFACE_Y - 12), min(T, SURFACE_Y + 145)):
        t = (y - (SURFACE_Y - 2)) / 104.0
        if t < 0.24:
            base_c = lerp(GRASS_H, GRASS_L, t / 0.24)
        elif t < 0.62:
            base_c = lerp(GRASS_L, GRASS_M, (t - 0.24) / 0.38)
        else:
            base_c = lerp(GRASS_M, GRASS_DD, (t - 0.62) / 0.38)
        for x in range(T):
            nv = (np_[y * T + x] - 128) / 255.0
            c = lerp(base_c, GRASS_RIM if nv > 0 else GRASS_DD, abs(nv) * 0.50)
            gp[x, y] = c + (255,)

    out_mask = body_mask.filter(ImageFilter.MaxFilter(7))
    cap_out = Image.new("RGBA", (T, T), OUTLINE + (255,))
    cap_out.putalpha(out_mask)
    cap.alpha_composite(cap_out)
    grad.putalpha(body_mask)
    cap.alpha_composite(grad)

    # Rumpun daun overhang yang bervariasi & menyatu organik (outline lembut gelap-hijau, tidak seperti renda!)
    foliage = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    fd = ImageDraw.Draw(foliage, "RGBA")
    clumps = [
        (0.11, 56, 30, 0.45), (0.26, 68, 36, 0.78), (0.43, 52, 28, 0.35),
        (0.58, 72, 38, 0.85), (0.75, 58, 32, 0.50), (0.89, 64, 34, 0.72),
    ]
    for u, ln_base, wd_base, tone in clumps:
        if (side == "left" and u < 0.14) or (side == "right" and u > 0.86):
            continue
        lx = u * T + rnd.uniform(-10, 10)
        ly = SURFACE_Y + 24 + rnd.uniform(-4, 6)
        # Daun belakang gelap
        for da in (-0.42, 0.42):
            draw_leaf_shape(fd, lx, ly + 4, math.pi * 0.5 + da, ln_base * 0.88, wd_base * 0.88,
                            GRASS_DD, GRASS_D, GRASS_M, outline=True, outline_col=OUTLINE)
        # Daun tengah terang (tanpa outline keras agar menyatu painterly)
        draw_leaf_shape(fd, lx, ly, math.pi * 0.5 + rnd.uniform(-0.14, 0.14), ln_base, wd_base,
                        GRASS_D, lerp(GRASS_M, GRASS_L, tone), GRASS_H, outline=True, outline_col=GRASS_DD)
        # Daun aksen terang kecil di atas rumpun
        draw_leaf_shape(fd, lx + rnd.uniform(-6, 6), ly - 6, math.pi * 0.5 + rnd.uniform(-0.35, 0.35),
                        ln_base * 0.58, wd_base * 0.56, GRASS_M, GRASS_L, GRASS_RIM, outline=False)

    cap.alpha_composite(foliage)

    # Garis sorotan cahaya bulan di bibir atas rumput
    cd = ImageDraw.Draw(cap, "RGBA")
    cd.line([(x, y + 6) for x, y in top_profile], fill=GRASS_RIM + (195,), width=7, joint="curve")
    cd.line([(x, y + 2) for x, y in top_profile], fill=OUTLINE + (235,), width=4, joint="curve")

    # 1 bunga malam kecil pada varian 1
    if variant == 1 and side is None:
        fx, fy = T * 0.78, SURFACE_Y + 24
        for k in range(5):
            a = k * math.tau / 5.0 - 0.3
            px, py = fx + math.cos(a) * 12, fy + math.sin(a) * 9.5
            cd.ellipse((px - 7, py - 6, px + 7, py + 6), fill=OUTLINE + (235,))
            cd.ellipse((px - 5.5, py - 4.5, px + 5.5, py + 4.5), fill=(224, 252, 244, 255))
        cd.ellipse((fx - 5, fy - 4.5, fx + 5, fy + 4.5), fill=(238, 244, 162, 255))

    img.alpha_composite(cap)


def edge_canvas(seed, side, top_corner=False):
    """Tile tepi jurang: batu tebing bertumpuk berlumut, periodik vertikal."""
    soil = soil_canvas(900)
    margin_l = 136 if side == "left" else 48
    margin_r = T - (136 if side == "right" else 48)
    detail_soil(soil, seed + 50, x_min=margin_l, x_max=margin_r, y_min=52, y_max=T - 52, stones=4, roots=1, pebbles=6)

    wall_mask = Image.new("L", (T, T), 255)
    wd = ImageDraw.Draw(wall_mask)
    edge_pts = []
    steps = 32
    for i in range(steps + 1):
        u = i / steps
        y = u * T
        indent = 6.0 + 5.0 * math.sin(u * math.tau * 2.0 + (0.4 if side == "left" else 1.7)) + 3.0 * math.sin(u * math.tau * 4.0)
        if top_corner and u < 0.22:
            indent += 18.0 * ((0.22 - u) / 0.22) ** 2
        x = indent if side == "left" else T - indent
        edge_pts.append((x, y))

    if side == "left":
        wd.polygon([(0, 0)] + edge_pts + [(0, T)], fill=0)
    else:
        wd.polygon([(T, 0)] + edge_pts + [(T, T)], fill=0)
    soil.putalpha(wall_mask)

    sh = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh, "RGBA")
    band_w = 112
    if side == "left":
        sd.rectangle((0, 0, band_w, T), fill=(12, 18, 24, 155))
    else:
        sd.rectangle((T - band_w, 0, T, T), fill=(12, 18, 24, 155))
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    sh.putalpha(ImageChops.multiply(sh.getchannel("A"), wall_mask))
    soil.alpha_composite(sh)

    boulders = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    bd = ImageDraw.Draw(boulders, "RGBA")
    rnd = random.Random(seed + 19)
    n_stack = 5
    for i in range(n_stack):
        cy = (i + 0.5) * (T / n_stack) + rnd.uniform(-14, 14)
        rx = rnd.randint(38, 52)
        ry = rnd.randint(48, 62)
        cx = (46 + rnd.uniform(-6, 8)) if side == "left" else (T - 46 + rnd.uniform(-8, 6))
        r_seed = rnd.randint(0, 99999)
        for dy in (-T, 0, T):
            if -ry * 2 < cy + dy < T + ry * 2:
                draw_rock(boulders, cx, cy + dy, rx, ry, random.Random(r_seed), mossy=True, bright=rnd.uniform(0.72, 1.05))
        cx2 = (86 + rnd.uniform(-8, 10)) if side == "left" else (T - 86 + rnd.uniform(-10, 8))
        cy2 = cy + rnd.uniform(-24, 24)
        r2_seed = rnd.randint(0, 99999)
        for dy in (-T, 0, T):
            if -64 < cy2 + dy < T + 64:
                draw_rock(boulders, cx2, cy2 + dy, rnd.randint(18, 28), rnd.randint(22, 32),
                          random.Random(r2_seed), mossy=(i % 2 == 0), bright=0.65)

    for _ in range(4):
        my = rnd.uniform(60, T - 60)
        mx = rnd.uniform(22, 68) if side == "left" else T - rnd.uniform(22, 68)
        for _ in range(3):
            draw_leaf_shape(bd, mx + rnd.uniform(-8, 8), my, math.pi * 0.5 + rnd.uniform(-0.35, 0.35),
                            rnd.uniform(24, 38), rnd.uniform(10, 14), MOSS_D, MOSS_M, MOSS_L, outline=True)

    boulders.putalpha(ImageChops.multiply(boulders.getchannel("A"), wall_mask))
    soil.alpha_composite(boulders)

    ed = ImageDraw.Draw(soil, "RGBA")
    ed.line(edge_pts, fill=OUTLINE + (255,), width=7, joint="curve")
    return soil


def inner_corner_canvas(seed, side):
    """Sel sudut dalam: tanah isi penuh dengan lekuk rumput-lumut di pojok atas kiri/kanan
    supaya teras bawah menyatu mulus ke dinding tebing yang lebih tinggi."""
    soil = soil_canvas(900)
    detail_soil(soil, seed + 77, stones=4, roots=1, pebbles=7)

    # Batu sudut kecil di tepi lekuk agar transisi dinding tebing terasa alami
    boulders = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    rnd = random.Random(seed + 83)
    if side == "left":
        draw_rock(boulders, 44, 24, 40, 34, rnd, mossy=True, bright=0.85)
    else:
        draw_rock(boulders, T - 44, 24, 40, 34, rnd, mossy=True, bright=0.85)
    soil.alpha_composite(boulders)

    # Kelopak rumput-lumut melengkung masuk dari tepi kiri (atau kanan) pada y=SURFACE_Y
    cap = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cap, "RGBA")
    span = int(T * 0.44)
    pts_top = []
    pts_bot = []
    steps = 16
    for i in range(steps + 1):
        u = i / steps
        x = u * span if side == "left" else T - u * span
        # Di u=0 menyambung tepat di SURFACE_Y, lalu melengkung naik/meruncing ke dinding tebing
        y_top = SURFACE_Y * (1.0 - (u ** 1.4) * 0.85)
        y_bot = (SURFACE_Y + 68.0) * (1.0 - (u ** 1.25) * 0.65) + 10.0 * math.sin(u * math.pi * 2.0)
        pts_top.append((x, y_top))
        pts_bot.append((x, y_bot))

    poly = pts_top + list(reversed(pts_bot))
    # Bayangan lembut di bawah kelopak sudut
    sh = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    ImageDraw.Draw(sh, "RGBA").polygon([(x, y + 18) for x, y in poly], fill=(10, 14, 20, 185))
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    soil.alpha_composite(sh)

    # Outline & badan kelopak rumput
    mask = Image.new("L", (T, T), 0)
    ImageDraw.Draw(mask).polygon(poly, fill=255)
    out_m = mask.filter(ImageFilter.MaxFilter(7))
    cap_out = Image.new("RGBA", (T, T), OUTLINE + (255,))
    cap_out.putalpha(out_m)
    cap.alpha_composite(cap_out)

    grad = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    gp = grad.load()
    for y in range(0, min(T, SURFACE_Y + 110)):
        t = max(0.0, min(1.0, (y - 12.0) / float(SURFACE_Y + 68)))
        c = lerp(GRASS_H, GRASS_D, t)
        for x in range(T):
            gp[x, y] = c + (255,)
    grad.putalpha(mask)
    cap.alpha_composite(grad)

    # Beberapa helai daun menjuntai di sudut dalam
    for idx, (u, ln, wd) in enumerate([(0.16, 48, 22), (0.38, 44, 20), (0.62, 36, 18)]):
        lx = u * span if side == "left" else T - u * span
        ly = SURFACE_Y * (1.0 - u * 0.65) + 18
        ang = math.pi * 0.5 + (0.25 if side == "left" else -0.25)
        draw_leaf_shape(cd, lx, ly, ang, ln, wd, GRASS_D, GRASS_L, GRASS_H, outline=True, outline_col=GRASS_DD)

    cd.line([(x, y + 5) for x, y in pts_top], fill=GRASS_RIM + (185,), width=6, joint="curve")
    cd.line([(x, y + 2) for x, y in pts_top], fill=OUTLINE + (230,), width=4, joint="curve")
    soil.alpha_composite(cap)
    return soil


def make_cell(kind, variant, seed):
    if kind == "soil":
        img = soil_canvas(900)
        detail_soil(img, seed + variant * 13, stones=5, roots=1, pebbles=9)
        return img
    if kind == "grass":
        img = soil_canvas(900)
        detail_soil(img, seed + variant * 17, y_min=SURFACE_Y + 110, stones=4, roots=1, pebbles=7)
        draw_grass_cap(img, seed + variant * 29, side=None, variant=variant)
        return img
    if kind == "edge":
        side = "left" if variant == 0 else "right"
        img = edge_canvas(seed, side, top_corner=True)
        draw_grass_cap(img, seed + 5, side=side, variant=variant)
        return img
    if kind == "edgesoil":
        side = "left" if variant == 0 else "right"
        return edge_canvas(seed, side, top_corner=False)
    if kind == "inner":
        side = "left" if variant == 0 else "right"
        return inner_corner_canvas(seed, side)
    raise ValueError(kind)


def main():
    BACKUP.mkdir(parents=True, exist_ok=True)
    for p in (MASTER, RUNTIME):
        if p.exists():
            bk = BACKUP / p.relative_to(ROOT)
            bk.parent.mkdir(parents=True, exist_ok=True)
            if not bk.exists():
                shutil.copy2(p, bk)

    seeds = {
        ("edge", 0): 101, ("edge", 1): 211,
        ("edgesoil", 0): 101, ("edgesoil", 1): 211,
        ("inner", 0): 709, ("inner", 1): 811,
        ("grass", 0): 311, ("grass", 1): 419,
        ("soil", 0): 523, ("soil", 1): 631,
    }
    cells = {k: make_cell(k[0], k[1], s) for k, s in seeds.items()}

    master = Image.new("RGBA", (4 * S, 3 * S), (0, 0, 0, 0))
    layout = {
        (0, 0): ("edge", 0), (0, 1): ("edgesoil", 0), (0, 2): ("inner", 0),
        (3, 0): ("edge", 1), (3, 1): ("edgesoil", 1), (3, 2): ("inner", 1),
        (1, 0): ("grass", 0), (2, 0): ("grass", 1),
        (1, 1): ("soil", 0), (2, 1): ("soil", 1),
        (1, 2): ("soil", 1), (2, 2): ("soil", 0),
    }
    for (cx, cy), key in layout.items():
        master.paste(cells[key].resize((S, S), Image.Resampling.LANCZOS), (cx * S, cy * S))

    master.save(MASTER)

    runtime = Image.new("RGBA", (4 * 64, 3 * 64), (0, 0, 0, 0))
    for cy in range(3):
        for cx in range(4):
            cell = master.crop((cx * S, cy * S, (cx + 1) * S, (cy + 1) * S))
            runtime.paste(cell.resize((64, 64), Image.Resampling.LANCZOS), (cx * 64, cy * 64))
    runtime.save(RUNTIME)
    print("saved", MASTER, master.size)
    print("saved", RUNTIME, runtime.size)


if __name__ == "__main__":
    main()
