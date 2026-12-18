#!/usr/bin/env python3
"""Generator sprite animasi Boss World 2: Raja Genderuwo (512x512 RGBA).

Desain mengikuti concept sheet Raja Genderuwo: raksasa bergaya gorila berbulu
plum-cokelat gelap, wajah cokelat berwibawa dengan mata oranye menyala dan
dua taring bawah gading, mahkota akar kayu berpermata oranye, ikat pinggang
merah dengan simpul & kain menjuntai, serta kain batik kawung cokelat-krem.
Bertarung tanpa senjata: kepalan tangan raksasa untuk slam, tebasan, dan
memanggil bala bantuan.

Rig multi-bagian: mantel bulu punggung, kaki bercakar-bulat, badan berbulu +
kepala + mahkota, lengan belakang, dan lengan depan berkepalan besar.
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "assets/characters/bosses/raja_genderuwo"
PREFIX = "boss_raja_genderuwo"

W, H = 512, 512

# Palet Raja Genderuwo (mengikuti concept sheet)
OUTLINE   = (22, 15, 18)

FUR_DD    = (46, 33, 40)
FUR_D     = (64, 46, 54)
FUR_M     = (88, 64, 72)
FUR_L     = (116, 86, 92)
FUR_HI    = (144, 110, 114)

SKIN_D    = (104, 72, 70)
SKIN_M    = (138, 98, 92)
SKIN_L    = (168, 124, 112)
SKIN_HI   = (196, 152, 136)

TUSK_D    = (186, 170, 136)
TUSK_M    = (230, 218, 186)
TUSK_L    = (250, 244, 222)

CROWN_D   = (64, 44, 36)
CROWN_M   = (104, 70, 48)
CROWN_L   = (146, 102, 64)

GEM_D     = (202, 98, 26)
GEM_M     = (255, 152, 42)
GEM_HI    = (255, 226, 142)

SASH_D    = (112, 34, 34)
SASH_M    = (160, 52, 44)
SASH_L    = (202, 78, 58)

CLOTH_D   = (44, 32, 34)
CLOTH_M   = (62, 46, 46)
BATIK_M   = (222, 184, 132)
BATIK_D   = (176, 130, 86)

RAGE_M    = (255, 78, 40)
RAGE_HI   = (255, 214, 150)

GROUND_Y = 466


def rgba(c, a=255):
    return (c[0], c[1], c[2], a)


def draw_leaf(d, x, y, ang, ln, wd, c1, c2, c3):
    ca, sa = math.cos(ang), math.sin(ang)
    nx, ny = -sa, ca
    up, lo = [], []
    for i in range(9):
        t = i / 8.0
        w = math.sin(math.pow(t, 0.72) * math.pi) * wd * 0.5
        bx, by = x + ca * ln * t, y + sa * ln * t
        up.append((bx + nx * w, by + ny * w))
        lo.append((bx - nx * w * 0.85, by - ny * w * 0.85))
    poly = up + list(reversed(lo))
    d.polygon(poly, fill=rgba(OUTLINE))
    cx = sum(p[0] for p in poly) / len(poly)
    cy = sum(p[1] for p in poly) / len(poly)
    inn = [(cx + (p[0] - cx) * 0.86, cy + (p[1] - cy) * 0.86) for p in poly]
    d.polygon(inn, fill=rgba(c1))
    lit = [(cx + (p[0] - cx) * 0.68, cy + (p[1] - cy) * 0.68) for p in up] + [(cx, cy)]
    d.polygon(lit, fill=rgba(c2))
    d.line([(x + ca * ln * 0.22 + nx * wd * 0.14, y + sa * ln * 0.22 + ny * wd * 0.14),
            (x + ca * ln * 0.72 + nx * wd * 0.10, y + sa * ln * 0.72 + ny * wd * 0.10)],
           fill=rgba(c3, 190), width=max(2, int(wd * 0.10)))


def draw_glow(canvas, cx, cy, r, col_out, col_in, strength=1.0):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov, "RGBA")
    for k, a in ((2.3, 38), (1.55, 90), (1.0, 175)):
        rr = r * k
        od.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=rgba(col_out, min(255, int(a * strength))))
    rr2 = r * 0.55
    od.ellipse((cx - rr2, cy - rr2, cx + rr2, cy + rr2), fill=rgba(col_in, min(255, int(245 * strength))))
    canvas.alpha_composite(ov.filter(ImageFilter.GaussianBlur(2.5)))


def taper_stroke(d, pts, w0, w1, col, outline=True, hi=None):
    n = len(pts) - 1
    passes = [(True, OUTLINE), (False, col)] if outline else [(False, col)]
    for is_out, c in passes:
        for i in range(n):
            t = i / float(n)
            w = w0 + (w1 - w0) * t + (8 if is_out else 0)
            d.line([pts[i], pts[i + 1]], fill=rgba(c), width=max(2, int(round(w))))
        for i, p in enumerate(pts):
            t = i / float(n)
            w = w0 + (w1 - w0) * t + (8 if is_out else 0)
            r = w * 0.5
            d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=rgba(c))
    if hi is not None and n >= 1:
        for i in range(n):
            t = i / float(n)
            w = max(2.0, (w0 + (w1 - w0) * t) * 0.28)
            d.line([pts[i], pts[i + 1]], fill=rgba(hi, 210), width=max(2, int(round(w))))


def draw_kawung(d, cx, cy, r, petal_col, gap_col):
    """Motif batik kawung: empat kelopak lonjong mengelilingi titik gelap."""
    for dx, dy, rx, ry in ((0, -r * 0.52, r * 0.42, r * 0.52), (0, r * 0.52, r * 0.42, r * 0.52),
                           (-r * 0.52, 0, r * 0.52, r * 0.42), (r * 0.52, 0, r * 0.52, r * 0.42)):
        d.ellipse((cx + dx - rx, cy + dy - ry, cx + dx + rx, cy + dy + ry), fill=rgba(petal_col))
    d.ellipse((cx - r * 0.18, cy - r * 0.18, cx + r * 0.18, cy + r * 0.18), fill=rgba(gap_col))


def build_mane_back():
    """Mantel bulu lebat di punggung (tanpa halo; mengikuti concept sheet)."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    mantle = [(176, 150), (336, 150), (404, 206), (438, 300), (430, 372),
              (398, 346), (380, 392), (344, 354), (316, 384), (292, 342),
              (256, 368), (220, 342), (196, 384), (168, 354), (132, 392),
              (114, 346), (82, 372), (74, 300), (108, 206)]
    d.polygon(mantle, fill=rgba(OUTLINE))
    cx, cy = 256, 268
    inner = [(cx + (p[0] - cx) * 0.94, cy + (p[1] - cy) * 0.94) for p in mantle]
    d.polygon(inner, fill=rgba(FUR_DD))
    shade = [(190, 164), (322, 164), (378, 216), (398, 288), (350, 312), (256, 330), (162, 312), (114, 288), (134, 216)]
    d.polygon(shade, fill=rgba(FUR_D))
    # Rumbai bulu di tepi mantel
    for x, y, a, ln, wd in [
        (104, 252, 2.42, 50, 28), (94, 316, 2.10, 54, 30), (116, 362, 1.92, 52, 28),
        (156, 372, 1.72, 52, 28), (198, 366, 1.52, 48, 26), (256, 352, 1.57, 44, 24),
        (314, 366, 1.62, 48, 26), (356, 372, 1.42, 52, 28), (396, 362, 1.22, 52, 28),
        (418, 316, 1.04, 54, 30), (408, 252, 0.72, 50, 28), (160, 190, 2.72, 42, 24),
        (352, 190, 0.42, 42, 24),
    ]:
        draw_leaf(d, x, y, a, ln, wd, FUR_D, FUR_M, FUR_HI)
    return im


def build_leg(is_front=True):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    cx = 214 if is_front else 302
    if is_front:
        c_dd, c_d, c_m, c_l = FUR_D, FUR_M, FUR_L, FUR_HI
        s_d, s_m, s_l = SKIN_D, SKIN_M, SKIN_L
    else:
        c_dd, c_d, c_m, c_l = FUR_DD, FUR_D, FUR_M, FUR_L
        s_d, s_m, s_l = SKIN_D, (122, 86, 80), (148, 108, 98)

    # Kaki pendek berbulu tebal
    d.rounded_rectangle((cx - 38, 330, cx + 38, 452), radius=28, fill=rgba(OUTLINE))
    d.rounded_rectangle((cx - 33, 334, cx + 33, 448), radius=24, fill=rgba(c_dd))
    d.rounded_rectangle((cx - 26, 338, cx + 12, 444), radius=20, fill=rgba(c_d))
    d.rounded_rectangle((cx - 18, 346, cx - 2, 436), radius=8, fill=rgba(c_m, 190))
    # Rumbai bulu di sisi kaki
    for side in (-1, 1):
        for ty, tl in ((356, 28), (392, 26), (424, 22)):
            ang = 0.45 if side > 0 else (math.pi - 0.45)
            draw_leaf(d, cx + side * 29, ty, ang, tl, 18, c_dd, c_d, c_l)

    # Telapak kaki cokelat besar dengan tiga jari bulat (tanpa cakar)
    d.ellipse((cx - 46, 422, cx + 46, 464), fill=rgba(OUTLINE))
    d.ellipse((cx - 41, 426, cx + 41, 460), fill=rgba(s_d))
    d.ellipse((cx - 32, 428, cx + 28, 446), fill=rgba(s_m))
    d.ellipse((cx - 26, 430, cx + 8, 440), fill=rgba(s_l, 190))
    for tx in (cx - 27, cx, cx + 27):
        d.ellipse((tx - 14, 444, tx + 14, 464), fill=rgba(OUTLINE))
        d.ellipse((tx - 10, 446, tx + 10, 460), fill=rgba(s_m))
        d.ellipse((tx - 6, 447, tx + 2, 454), fill=rgba(s_l, 200))
    return im


def build_torso_and_head(rage=False):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    glow_m = RAGE_M if rage else GEM_M
    glow_hi = RAGE_HI if rage else GEM_HI

    # --- TORSO GORILA RAKSASA ---
    d.rounded_rectangle((148, 142, 364, 300), radius=56, fill=rgba(OUTLINE))
    d.rounded_rectangle((176, 250, 336, 372), radius=40, fill=rgba(OUTLINE))
    d.rounded_rectangle((154, 148, 358, 294), radius=52, fill=rgba(FUR_DD))
    d.rounded_rectangle((182, 256, 330, 366), radius=36, fill=rgba(FUR_DD))
    d.rounded_rectangle((160, 154, 352, 288), radius=48, fill=rgba(FUR_D))
    # Dada bidang bergaya gorila
    for ex0, ex1 in ((164, 258), (254, 348)):
        d.ellipse((ex0, 164, ex1, 262), fill=rgba(FUR_D))
        d.ellipse((ex0 + 8, 172, ex1 - 8, 228), fill=rgba(FUR_M, 220))
        d.ellipse((ex0 + 16, 178, ex1 - 18, 208), fill=rgba(FUR_L, 140))
        d.arc((ex0, 164, ex1, 262), 15, 165, fill=rgba(FUR_DD, 230), width=6)
    d.line([(256, 170), (256, 256)], fill=rgba(FUR_DD, 230), width=6)
    # Perut
    d.ellipse((198, 244, 314, 356), fill=rgba(FUR_D))
    d.ellipse((216, 262, 296, 338), fill=rgba(FUR_M, 210))
    d.ellipse((232, 276, 280, 322), fill=rgba(FUR_L, 130))
    # Rumbai bulu di sisi tubuh & dada
    for x, y, a, ln, wd in [
        (154, 214, 2.35, 44, 24), (358, 214, 0.79, 44, 24),
        (162, 276, 2.15, 44, 24), (350, 276, 0.99, 44, 24),
        (184, 322, 1.95, 38, 22), (328, 322, 1.19, 38, 22),
        (196, 158, -2.55, 38, 22), (316, 158, -0.59, 38, 22),
    ]:
        draw_leaf(d, x, y, a, ln, wd, FUR_DD, FUR_D, FUR_HI)

    # --- KAIN BATIK KAWUNG (di bawah ikat pinggang) ---
    cloth = [(200, 348), (312, 348), (326, 430), (292, 442), (256, 448), (220, 442), (186, 430)]
    d.polygon(cloth, fill=rgba(OUTLINE))
    cx, cy = 256, 398
    inner = [(cx + (p[0] - cx) * 0.94, cy + (p[1] - cy) * 0.94) for p in cloth]
    d.polygon(inner, fill=rgba(CLOTH_M))
    d.polygon([(212, 356), (300, 356), (306, 420), (284, 430), (256, 436), (228, 430), (206, 420)], fill=rgba(CLOTH_D))
    for kx, ky, kr in ((226, 374, 11), (252, 370, 12), (280, 374, 11), (304, 382, 10),
                       (240, 398, 12), (268, 398, 12), (292, 404, 10),
                       (256, 422, 12), (280, 424, 10), (232, 420, 10)):
        draw_kawung(d, kx, ky, kr, BATIK_M, CLOTH_D)
    # Tepi kain gelap
    d.line([(202, 352), (190, 428)], fill=rgba(OUTLINE), width=5)
    d.line([(310, 352), (322, 428)], fill=rgba(OUTLINE), width=5)

    # --- IKAT PINGGANG MERAH + SIMPUL & KAIN MENJUNTAI ---
    for tx0, ty0, tx1, ty1, w in (
        (332, 356, 356, 402, 20), (352, 352, 384, 392, 18), (344, 360, 336, 432, 16),
    ):
        taper_stroke(d, [(tx0, ty0), (tx1, ty1)], w, w * 0.8, SASH_M, hi=SASH_L)
    d.rounded_rectangle((178, 310, 334, 354), radius=14, fill=rgba(OUTLINE))
    d.rounded_rectangle((183, 315, 329, 349), radius=10, fill=rgba(SASH_M))
    d.rounded_rectangle((186, 318, 326, 328), radius=5, fill=rgba(SASH_L, 190))
    d.line([(190, 338), (322, 336)], fill=rgba(SASH_D, 220), width=4)
    d.line([(192, 345), (318, 344)], fill=rgba(SASH_D, 160), width=3)
    # Simpul di sisi kanan
    d.ellipse((318, 322, 372, 372), fill=rgba(OUTLINE))
    d.ellipse((324, 327, 366, 367), fill=rgba(SASH_M))
    d.ellipse((330, 331, 356, 352), fill=rgba(SASH_L, 190))
    d.arc((336, 336, 360, 362), 20, 250, fill=rgba(SASH_D, 220), width=5)
    d.line([(330, 344), (360, 356)], fill=rgba(SASH_D, 200), width=4)

    # --- KEPALA GENDERUWO ---
    # Mane/rambut lebat di belakang kepala
    d.ellipse((184, 56, 328, 188), fill=rgba(OUTLINE))
    d.ellipse((190, 62, 322, 182), fill=rgba(FUR_DD))
    d.ellipse((198, 68, 314, 174), fill=rgba(FUR_D))
    for x, y, a, ln, wd in ((190, 120, 2.60, 36, 22), (194, 150, 2.30, 34, 22),
                            (322, 120, 0.54, 36, 22), (318, 150, 0.84, 34, 22),
                            (212, 68, -2.05, 30, 20), (300, 68, -1.09, 30, 20),
                            (224, 60, -1.75, 30, 20), (288, 60, -1.39, 30, 20)):
        draw_leaf(d, x, y, a, ln, wd, FUR_D, FUR_M, FUR_HI)
    # Telinga bulat di kiri-kanan
    for ex in (194, 318):
        d.ellipse((ex - 16, 104, ex + 16, 138), fill=rgba(OUTLINE))
        d.ellipse((ex - 12, 108, ex + 12, 134), fill=rgba(SKIN_D))
        d.ellipse((ex - 7, 113, ex + 7, 129), fill=rgba(SKIN_M))
    # Wajah cokelat
    d.ellipse((210, 82, 302, 168), fill=rgba(OUTLINE))
    d.ellipse((214, 86, 298, 164), fill=rgba(SKIN_M))
    d.ellipse((224, 90, 288, 116), fill=rgba(SKIN_L, 200))
    d.ellipse((230, 126, 282, 162), fill=rgba(SKIN_L, 170))
    # Alis tebal garang
    d.polygon([(214, 106), (250, 116), (248, 130), (210, 122)], fill=rgba(OUTLINE))
    d.polygon([(298, 106), (262, 116), (264, 130), (302, 122)], fill=rgba(OUTLINE))
    d.line([(218, 110), (246, 118)], fill=rgba(FUR_M, 200), width=3)
    d.line([(294, 110), (266, 118)], fill=rgba(FUR_M, 200), width=3)
    # Mata oranye menyala (sedikit menyipit)
    for ex, ey in ((235, 128), (277, 128)):
        d.ellipse((ex - 14, ey - 11, ex + 14, ey + 11), fill=rgba(OUTLINE))
        d.ellipse((ex - 10, ey - 8, ex + 10, ey + 8), fill=rgba(glow_m))
        d.ellipse((ex - 5, ey - 4, ex + 4, ey + 3), fill=rgba(glow_hi))
        d.ellipse((ex - 2, ey - 5, ex + 1, ey - 2), fill=rgba((255, 255, 255), 210))
    # Hidung gorila lebar
    d.ellipse((242, 134, 270, 150), fill=rgba(OUTLINE))
    d.ellipse((246, 136, 266, 148), fill=rgba(SKIN_D))
    d.ellipse((249, 141, 255, 146), fill=rgba(OUTLINE))
    d.ellipse((257, 141, 263, 146), fill=rgba(OUTLINE))
    d.ellipse((249, 137, 263, 140), fill=rgba(SKIN_L, 200))
    # Mulut + dua taring bawah gading besar
    d.rounded_rectangle((230, 150, 282, 163), radius=6, fill=rgba(OUTLINE))
    d.rounded_rectangle((235, 153, 277, 160), radius=4, fill=rgba((58, 22, 26)))
    for tx, lean in ((231, -2), (281, 2)):
        pts = [(tx - 8, 165), (tx + 8, 165), (tx + 4 + lean, 132), (tx - 1 + lean, 124)]
        d.polygon(pts, fill=rgba(OUTLINE))
        d.polygon([(tx - 4, 160), (tx + 4, 160), (tx + 2 + lean, 134), (tx + lean, 128)], fill=rgba(TUSK_M))
        d.line([(tx - 1, 158), (tx + lean, 132)], fill=rgba(TUSK_L, 230), width=2)
    # Jenggot & kumis bulu di dagu/pipi
    for x, y, a, ln, wd in ((256, 164, 1.57, 44, 30), (224, 156, 2.05, 34, 22),
                            (288, 156, 1.09, 34, 22), (206, 138, 2.45, 26, 18),
                            (306, 138, 0.69, 26, 18)):
        draw_leaf(d, x, y, a, ln, wd, FUR_D, FUR_M, FUR_HI)

    # --- MAHKOTA AKAR KAYU BERPERMATA ORANYE ---
    # Cabang akar melengkung kiri-kanan
    for pts in ([(244, 86), (218, 76), (200, 58), (196, 40), (206, 30)],
                [(232, 92), (208, 84), (188, 70), (180, 56)],
                [(268, 86), (294, 76), (312, 58), (316, 40), (306, 30)],
                [(280, 92), (304, 84), (324, 70), (332, 56)]):
        taper_stroke(d, pts, 16, 6, CROWN_M, hi=CROWN_L)
    for bx, by in ((206, 30), (180, 56), (306, 30), (332, 56)):
        d.ellipse((bx - 8, by - 8, bx + 8, by + 8), fill=rgba(OUTLINE))
        d.ellipse((bx - 5, by - 5, bx + 5, by + 5), fill=rgba(GEM_M))
        d.ellipse((bx - 2, by - 2, bx + 2, by + 2), fill=rgba(GEM_HI))
    # Spire daun/api di puncak mahkota
    spire = [(256, 12), (280, 46), (274, 82), (256, 96), (238, 82), (232, 46)]
    d.polygon(spire, fill=rgba(OUTLINE))
    inner_spire = [(256, 22), (273, 48), (268, 78), (256, 88), (244, 78), (239, 48)]
    d.polygon(inner_spire, fill=rgba(CROWN_M))
    d.polygon([(256, 26), (250, 52), (248, 74), (256, 84), (256, 26)], fill=rgba(CROWN_L, 200))
    # Pita akar melintang dahi
    d.rounded_rectangle((210, 80, 302, 100), radius=9, fill=rgba(OUTLINE))
    d.rounded_rectangle((214, 84, 298, 96), radius=6, fill=rgba(CROWN_M))
    d.line([(218, 88), (250, 94)], fill=rgba(CROWN_L, 210), width=3)
    d.line([(294, 88), (262, 94)], fill=rgba(CROWN_L, 210), width=3)
    d.line([(236, 89), (244, 96)], fill=rgba(CROWN_D, 220), width=3)
    d.line([(276, 89), (268, 96)], fill=rgba(CROWN_D, 220), width=3)
    # Permata oranye di tengah mahkota
    d.ellipse((241, 44, 271, 74), fill=rgba(OUTLINE))
    d.ellipse((246, 49, 266, 69), fill=rgba(GEM_D))
    d.ellipse((249, 52, 263, 66), fill=rgba(glow_m))
    d.ellipse((253, 55, 259, 61), fill=rgba(glow_hi))

    draw_glow(im, 256, 59, 16, glow_m, glow_hi, 0.55)
    draw_glow(im, 235, 128, 11, glow_m, glow_hi, 0.5)
    draw_glow(im, 277, 128, 11, glow_m, glow_hi, 0.5)
    return im


def build_front_arm(rage=False):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    glow_m = RAGE_M if rage else GEM_M
    glow_hi = RAGE_HI if rage else GEM_HI

    # Lengan depan raksasa menggantung: bahu (176,176) -> siku (124,296) -> pergelangan (164,378)
    arm = [(176, 176), (124, 296), (164, 378)]
    taper_stroke(d, arm, 82, 62, FUR_D)
    taper_stroke(d, [(176, 182), (130, 296), (164, 370)], 58, 42, FUR_M, outline=False)
    taper_stroke(d, [(172, 194), (140, 292), (162, 358)], 18, 12, FUR_L, outline=False)
    # Rumbai bulu di lengan
    for x, y, a, ln, wd in (
        (168, 200, 2.85, 36, 24), (118, 244, 2.75, 40, 26), (96, 304, 2.60, 40, 26),
        (124, 346, 2.35, 34, 22), (186, 250, -0.35, 34, 22), (198, 292, 0.25, 30, 20),
        (196, 350, 0.65, 30, 20),
    ):
        draw_leaf(d, x, y, a, ln, wd, FUR_D, FUR_M, FUR_HI)
    # Bulu pergelangan menutupi pangkal kepalan
    for x, y, a, ln in ((146, 368, 2.15, 30), (166, 374, 1.57, 28), (186, 368, 1.0, 30)):
        draw_leaf(d, x, y, a, ln, 22, FUR_DD, FUR_D, FUR_M)

    # Kepalan tangan cokelat raksasa
    d.ellipse((124, 368, 216, 454), fill=rgba(OUTLINE))
    d.ellipse((129, 373, 211, 449), fill=rgba(SKIN_D))
    d.ellipse((135, 377, 205, 430), fill=rgba(SKIN_M))
    d.ellipse((143, 381, 190, 406), fill=rgba(SKIN_L, 190))
    # Buku jari (empat tonjolan)
    for kx, ky, kr in ((141, 428, 14), (160, 436, 15), (181, 434, 14), (200, 424, 12)):
        d.ellipse((kx - kr - 3, ky - kr - 3, kx + kr + 3, ky + kr + 3), fill=rgba(OUTLINE))
        d.ellipse((kx - kr, ky - kr, kx + kr, ky + kr), fill=rgba(SKIN_M))
        d.ellipse((kx - kr + 4, ky - kr + 2, kx + 2, ky - 2), fill=rgba(SKIN_L, 180))
    # Ibu jari di sisi dalam
    d.ellipse((184, 398, 214, 432), fill=rgba(OUTLINE))
    d.ellipse((188, 402, 210, 428), fill=rgba(SKIN_M))
    d.ellipse((193, 406, 204, 418), fill=rgba(SKIN_L, 180))
    # Punggung tangan berbulu tipis
    for x, y, a, ln in ((140, 386, 2.4, 18), (154, 380, 2.0, 16)):
        draw_leaf(d, x, y, a, ln, 14, FUR_D, FUR_D, FUR_M)
    return im


def build_back_arm():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    # Lengan belakang: bahu (340,176) -> siku (390,292) -> pergelangan (356,376)
    arm = [(340, 176), (390, 292), (356, 376)]
    taper_stroke(d, arm, 76, 58, FUR_DD)
    taper_stroke(d, [(340, 182), (384, 292), (356, 368)], 52, 38, FUR_D, outline=False)
    for x, y, a, ln, wd in (
        (356, 200, 0.30, 36, 24), (404, 244, 0.42, 38, 26), (418, 300, 0.55, 36, 24),
        (392, 344, 0.80, 32, 22), (330, 252, 2.85, 30, 20),
    ):
        draw_leaf(d, x, y, a, ln, wd, FUR_DD, FUR_D, FUR_M)
    for x, y, a, ln in ((372, 366, 0.95, 28), (354, 374, 1.57, 26), (334, 368, 2.15, 28)):
        draw_leaf(d, x, y, a, ln, 20, FUR_DD, FUR_D, FUR_D)
    # Kepalan belakang (lebih gelap)
    d.ellipse((314, 368, 404, 450), fill=rgba(OUTLINE))
    d.ellipse((319, 373, 399, 445), fill=rgba(SKIN_D))
    d.ellipse((325, 377, 393, 428), fill=rgba((122, 86, 80)))
    d.ellipse((333, 381, 378, 404), fill=rgba((148, 108, 98), 170))
    for kx, ky, kr in ((329, 426, 13), (348, 434, 14), (368, 432, 13), (387, 422, 12)):
        d.ellipse((kx - kr - 3, ky - kr - 3, kx + kr + 3, ky + kr + 3), fill=rgba(OUTLINE))
        d.ellipse((kx - kr, ky - kr, kx + kr, ky + kr), fill=rgba((122, 86, 80)))
        d.ellipse((kx - kr + 4, ky - kr + 2, kx + 2, ky - 2), fill=rgba((148, 108, 98), 170))
    d.ellipse((322, 396, 352, 430), fill=rgba(OUTLINE))
    d.ellipse((326, 400, 348, 426), fill=rgba((122, 86, 80)))
    return im


# Kanvas kerja ber-padding agar pose ekstrem tidak terpotong, lalu dipaskan
# ke 512x512 dengan skala 0.82 berporos di telapak (256, 466).
PAD = 150
S_FIT = 0.82
WK, HK = W + PAD * 2, H + PAD * 2


def _pad(img):
    out = Image.new("RGBA", (WK, HK), (0, 0, 0, 0))
    out.alpha_composite(img, (PAD, PAD))
    return out


def fit_image(work):
    tx = PAD + 256.0 - 256.0 / S_FIT
    ty = PAD + 466.0 - 466.0 / S_FIT
    inv = 1.0 / S_FIT
    return work.transform((W, H), Image.Transform.AFFINE, (inv, 0.0, tx, 0.0, inv, ty),
                          resample=Image.Resampling.BICUBIC)


def draw_glow_fit(canvas, cx, cy, r, col_out, col_in, strength=1.0):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_glow(ov, cx, cy, r, col_out, col_in, strength)
    canvas.alpha_composite(fit_image(_pad(ov)))


def rot_work(img_work, deg, pivot, dx=0.0, dy=0.0):
    px, py = pivot[0] + PAD, pivot[1] + PAD
    r = img_work.rotate(deg, resample=Image.Resampling.BICUBIC, center=(px, py))
    if dx != 0 or dy != 0:
        out = Image.new("RGBA", (WK, HK), (0, 0, 0, 0))
        out.alpha_composite(r, (int(round(dx)), int(round(dy))))
        return out
    return r


MANE = _pad(build_mane_back())
LEG_F = _pad(build_leg(True))
LEG_B = _pad(build_leg(False))
BODY_N = _pad(build_torso_and_head(False))
BODY_R = _pad(build_torso_and_head(True))
ARM_F_N = _pad(build_front_arm(False))
ARM_F_R = _pad(build_front_arm(True))
ARM_B = _pad(build_back_arm())


def compose(body_deg, body_dy, cape_deg, fl_deg, fl_dx, fl_dy, bl_deg, bl_dx, bl_dy,
            arm_f_deg, arm_f_dx, arm_f_dy, arm_b_deg, arm_b_dy, rage=False):
    frame = Image.new("RGBA", (WK, HK), (0, 0, 0, 0))
    frame.alpha_composite(rot_work(MANE, cape_deg, (256, 190), dy=body_dy))
    frame.alpha_composite(rot_work(ARM_B, arm_b_deg, (340, 176), dy=arm_b_dy))
    frame.alpha_composite(rot_work(LEG_B, bl_deg, (302, 352), dx=bl_dx, dy=bl_dy))
    frame.alpha_composite(rot_work(LEG_F, fl_deg, (214, 352), dx=fl_dx, dy=fl_dy))
    frame.alpha_composite(rot_work(BODY_R if rage else BODY_N, body_deg, (256, 348), dy=body_dy))
    frame.alpha_composite(rot_work(ARM_F_R if rage else ARM_F_N, arm_f_deg, (176, 176), dx=arm_f_dx, dy=arm_f_dy))
    return fit_image(frame)


def save_anim(name, frames):
    for i, f in enumerate(frames, 1):
        f.save(OUT_DIR / f"{PREFIX}_{name}_{i:02d}.png")
    sheet = Image.new("RGBA", (W * len(frames), H), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, (i * W, 0))
    sheet.save(OUT_DIR / f"{PREFIX}_{name}_sheet.png")


def draw_arena_deco():
    """Panji batik kawung kerajaan Raja Genderuwo (dekorasi arena, 256x384)."""
    im = Image.new("RGBA", (256, 384), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((116, 30, 140, 372), radius=8, fill=rgba(OUTLINE))
    d.rounded_rectangle((121, 34, 135, 368), radius=6, fill=rgba(CROWN_M))
    d.rectangle((124, 40, 128, 360), fill=rgba(CROWN_L, 190))
    # Ujung tombak akar berpermata oranye
    d.polygon([(128, 6), (150, 34), (128, 52), (106, 34)], fill=rgba(OUTLINE))
    d.polygon([(128, 12), (144, 34), (128, 46), (112, 34)], fill=rgba(CROWN_M))
    d.polygon([(128, 18), (136, 34), (128, 40), (120, 34)], fill=rgba(GEM_M))
    # Kain panji kawung
    flag = [(52, 62), (204, 62), (204, 300), (176, 326), (128, 340), (80, 326), (52, 300)]
    d.polygon(flag, fill=rgba(OUTLINE))
    inner = [(128 + (p[0] - 128) * 0.93, 200 + (p[1] - 200) * 0.94) for p in flag]
    d.polygon(inner, fill=rgba(SASH_D))
    d.rounded_rectangle((58, 72, 198, 90), radius=6, fill=rgba(SASH_M))
    for ky, cols in ((128, (88, 116, 144, 172)), (176, (102, 130, 158)), (224, (88, 116, 144, 172)), (272, (102, 130, 158))):
        for kx in cols:
            draw_kawung(d, kx, ky, 15, BATIK_M, SASH_D)
    # Atap simpul merah di atas panji
    d.ellipse((102, 56, 154, 100), fill=rgba(OUTLINE))
    d.ellipse((108, 62, 148, 94), fill=rgba(SASH_M))
    d.ellipse((116, 68, 136, 84), fill=rgba(SASH_L, 190))
    return im


def draw_vfx():
    """Rune berlian putih (256x256); diwarnai lewat modulate di skrip bos."""
    im = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    cx, cy = 128, 128
    R = 96
    d.polygon([(cx, cy - R), (cx + R, cy), (cx, cy + R), (cx - R, cy)], outline=(255, 255, 255, 235))
    d.line([(cx, cy - R), (cx + R, cy), (cx, cy + R), (cx - R, cy), (cx, cy - R)], fill=(255, 255, 255, 235), width=5)
    inner = [(cx, cy - 72), (cx + 72, cy), (cx, cy + 72), (cx - 72, cy)]
    d.polygon(inner, fill=(255, 255, 255, 46))
    d.line(inner + [inner[0]], fill=(255, 255, 255, 180), width=3)
    for ang in (0, 90, 180, 270):
        rad = math.radians(ang)
        px, py = cx + math.cos(rad) * 72, cy + math.sin(rad) * 72
        d.polygon([(px, py - 9), (px + 9, py), (px, py + 9), (px - 9, py)], fill=(255, 255, 255, 235))
    return im


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. idle (6 frames)
    idle = []
    for i in range(6):
        ph = (i / 6.0) * math.tau
        bob = math.sin(ph) * 6.0
        idle.append(compose(math.sin(ph) * 1.3, bob, math.sin(ph - 0.5) * 3.5,
                            0, 0, 0, 0, 0, 0,
                            math.sin(ph - 0.4) * 4.5, 0, bob * 0.6,
                            -math.sin(ph) * 3.5, bob * 0.7))
    save_anim("idle", idle)

    # 2. move (6 frames): langkah berat bergantian + ayunan lengan
    move = []
    for i in range(6):
        ph = (i / 6.0) * math.tau
        st = math.sin(ph)
        lf, lb = max(0.0, math.cos(ph)), max(0.0, -math.cos(ph))
        bob = -abs(math.sin(ph)) * 12.0
        move.append(compose(
            -3.0 + math.sin(ph * 2) * 2.0, bob, -4.0 + math.sin(ph - 0.7) * 7.0,
            st * 18.0, st * 16.0, bob * 0.3 - lf * 12.0,
            -st * 16.0, -st * 14.0, bob * 0.3 - lb * 12.0,
            -st * 12.0, st * 4.0, bob * 0.4,
            st * 10.0, bob * 0.4
        ))
    save_anim("move", move)

    # 3. telegraph (4 frames): tubuh merunduk, kepalan ditarik ke belakang + mustika menyala
    tele = []
    for i in range(4):
        t = i / 3.0
        f = compose(
            9.0 * t, 14.0 * t, -10.0 * t,
            -10.0 * t, -8.0 * t, 0, 10.0 * t, 8.0 * t, 0,
            -34.0 * t, -8.0 * t, -6.0 * t,
            26.0 * t, -6.0 * t
        )
        draw_glow_fit(f, 256, 252, 32 + 18 * t, GEM_M, GEM_HI, 0.9)
        tele.append(f)
    save_anim("telegraph", tele)

    # 4. attack_slam (6 frames): angkat kepalan -> hANTAM tanah + shockwave
    slam_specs = [
        # body_deg, body_dy, cape_deg, fl_deg, fl_dx, bl_deg, bl_dx, arm_f_deg, arm_f_dy, arm_b_deg, ring_r
        (8, -12, -12, 10, 8, -8, -6, -34, -8, 24, 0),
        (-2, 0, 4, 4, 2, -2, -2, 6, 0, 6, 0),
        (-14, 18, -26, -14, -12, 12, 10, 46, 12, 34, 95),
        (-16, 22, -30, -16, -14, 14, 12, 50, 16, 38, 155),
        (-9, 12, -18, -9, -8, 9, 8, 30, 8, 24, 205),
        (-3, 4, -6, -3, -2, 3, 2, 8, 3, 8, 0),
    ]
    slam = []
    for i, (bd, bdy, cd, fld, flx, bld, blx, afd, afy, abd, rr) in enumerate(slam_specs):
        f = compose(bd, bdy, cd, fld, flx, 0, bld, blx, 0, afd, 0, afy, abd, 0)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov, "RGBA")
        if i in (2, 3):
            od.arc((250, 150, 520, 450), -55, 50, fill=rgba(GEM_M, 215), width=16)
            od.arc((266, 166, 506, 436), -45, 42, fill=rgba(GEM_HI, 225), width=7)
        if rr > 0:
            a = max(45, int(235 - rr * 0.85))
            od.ellipse((326 - rr, 456 - rr * 0.16, 326 + rr, 456 + rr * 0.16), outline=rgba(GEM_M, a), width=7)
            od.ellipse((326 - rr * 0.68, 456 - rr * 0.11, 326 + rr * 0.68, 456 + rr * 0.11), outline=rgba(GEM_HI, a), width=4)
        f.alpha_composite(fit_image(_pad(ov)))
        slam.append(f)
    save_anim("attack_slam", slam)

    # 5. attack_wave (6 frames): tebasan lengan raksasa meluncurkan gelombang roh
    wave = []
    for i in range(6):
        t = i / 5.0
        if t < 0.35:
            u = t / 0.35
            f = compose(7 * u, -6 * u, -7 * u, -6 * u, -4 * u, 0, 6 * u, 4 * u, 0, -36 * u, -6 * u, -4 * u, 22 * u, -4 * u)
        else:
            u = (t - 0.35) / 0.65
            s = math.sin(u * math.pi)
            f = compose(-11 * s, 8 * s, -18 * s, -10 * s, -8 * s, 0, 12 * s, 10 * s, 0, -36 * (1 - u) + 60 * s, 14 * s, 4 * s, 22 * (1 - u) + 12 * s, 4 * s)
            if s > 0.35:
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                od = ImageDraw.Draw(ov, "RGBA")
                od.arc((330, 180, 540, 430), -62, 62, fill=rgba(GEM_M, int(225 * s)), width=14)
                od.arc((348, 198, 524, 414), -52, 52, fill=rgba(GEM_HI, int(235 * s)), width=6)
                f.alpha_composite(fit_image(_pad(ov.filter(ImageFilter.GaussianBlur(1)))))
        wave.append(f)
    save_anim("attack_wave", wave)

    # 6. attack_summon (6 frames): kedua lengan direntangkan tinggi + mustika menyala (pose mengaum)
    summon = []
    for i in range(6):
        ph = (i / 5.0) * math.pi
        lift = math.sin(ph)
        f = compose(-4 * lift, -16 * lift, -16 * lift, 10 * lift, 6 * lift, -14 * lift, -10 * lift, -6 * lift, -12 * lift,
                    -42 * lift, -4 * lift, -10 * lift, 36 * lift, -12 * lift)
        draw_glow_fit(f, 256, 252, 42 * lift + 14, GEM_M, GEM_HI, 0.95)
        summon.append(f)
    save_anim("attack_summon", summon)

    # 7. phase_transition (6 frames): murka -> mustika berubah merah-oranye menyala
    phase = []
    for i in range(6):
        t = i / 5.0
        rage = i >= 2
        pulse = math.sin(t * math.pi)
        f = compose(-8 * pulse, -18 * pulse, -22 * pulse, 12 * pulse, 8 * pulse, -14 * pulse, -12 * pulse, -8 * pulse, -14 * pulse,
                    -38 * pulse, -4 * pulse, -12 * pulse, 32 * pulse, -14 * pulse, rage=rage)
        draw_glow_fit(f, 256, 252, 72 * pulse + 18, RAGE_M if rage else GEM_M, RAGE_HI if rage else GEM_HI, 1.0)
        phase.append(f)
    save_anim("phase_transition", phase)

    # 8. hurt (4 frames)
    hurt = []
    for i in range(4):
        s = math.sin((i / 3.0) * math.pi)
        hurt.append(compose(14 * s, -6 * s, 16 * s, 8 * s, -6 * s, 0, -6 * s, -4 * s, 0, -18 * s, -8 * s, 4 * s, 14 * s, 4 * s))
    save_anim("hurt", hurt)

    # 9. defeated (8 frames): tumbang & memudar menjadi cahaya roh
    defeated = []
    for i in range(8):
        t = i / 7.0
        f = compose(22 * t, 28 * t, 15 * t, -11 * t, -7 * t, 9 * t, 11 * t, 9 * t, 9 * t, -18 * t, -8 * t, 18 * t, 14 * t, 14 * t)
        a = f.getchannel("A").point(lambda v: int(v * max(0.08, 1.0 - t * 0.85)))
        f.putalpha(a)
        draw_glow_fit(f, 256, 320 - 30 * t, 34 + 40 * t, GEM_M, GEM_HI, max(0.2, 1.0 - t * 0.6))
        defeated.append(f)
    save_anim("defeated", defeated)

    # Aset statis pendukung
    idle[1].save(OUT_DIR / f"{PREFIX}_portrait.png")
    concept = Image.new("RGBA", (W * 2, H), (0, 0, 0, 0))
    concept.alpha_composite(idle[0], (0, 0))
    concept.alpha_composite(summon[2], (W, 0))
    concept.save(OUT_DIR / f"{PREFIX}_concept.png")
    draw_arena_deco().save(OUT_DIR / f"{PREFIX}_arena_deco.png")
    draw_vfx().save(OUT_DIR / f"{PREFIX}_vfx.png")

    for tag, fs in [("move", move), ("slam", slam)]:
        c = Image.new("RGBA", (128 * 3, 128 * 2), (20, 36, 48, 255))
        for idx, im in enumerate(fs):
            c.alpha_composite(im.resize((128, 128), Image.Resampling.LANCZOS), ((idx % 3) * 128, (idx // 3) * 128))
        c.save(f"/tmp/boss_w2_{tag}.png")
    print("Built all 9 animations for Raja Genderuwo (reference redesign)!")


if __name__ == "__main__":
    main()
