#!/usr/bin/env python3
"""Generator sprite animasi Boss World 2: Penjaga Hutan Bambu (512x512 RGBA).

Gaya hand-painted chibi-spooky selaras dengan kuil candi Jawa, bambu jade,
jamur bercahaya, dan Genderuwo. Semua 9 animasi memakai rig multi-bagian
(kaki akar, jubah lumut, badan ruas bambu & inti jade, topeng Kala hutan + tanduk,
lengan kiri cakar akar, lengan kanan + gada bambu bercahaya).
"""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "assets/characters/bosses/penjaga_hutan_bambu"

W, H = 512, 512

# Palet Hutan Bambu (selaras shrine, bamboo_01/02, glowing_mushrooms, tileset)
OUTLINE   = (14, 26, 30)
BAMBOO_DD = (22, 54, 52)
BAMBOO_D  = (34, 78, 68)
BAMBOO_M  = (54, 114, 90)
BAMBOO_L  = (92, 162, 124)
BAMBOO_HI = (146, 214, 174)

STONE_D   = (42, 56, 62)
STONE_M   = (70, 88, 94)
STONE_L   = (106, 128, 130)
STONE_H   = (148, 172, 170)

WOOD_D    = (46, 36, 32)
WOOD_M    = (78, 60, 48)
WOOD_L    = (118, 92, 72)

GOLD_D    = (132, 98, 42)
GOLD_M    = (196, 154, 68)
GOLD_L    = (244, 214, 124)

MOSS_D    = (32, 82, 60)
MOSS_M    = (64, 132, 88)
MOSS_L    = (118, 188, 126)

JADE_D    = (48, 168, 152)
JADE_M    = (114, 234, 210)
JADE_HI   = (224, 255, 246)

RAGE_M    = (255, 165, 68)
RAGE_HI   = (255, 244, 200)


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
    d.polygon(poly, fill=OUTLINE + (255,))
    cx = sum(p[0] for p in poly) / len(poly)
    cy = sum(p[1] for p in poly) / len(poly)
    inn = [(cx + (p[0] - cx) * 0.85, cy + (p[1] - cy) * 0.85) for p in poly]
    d.polygon(inn, fill=c1 + (255,))
    lit = [(cx + (p[0] - cx) * 0.68, cy + (p[1] - cy) * 0.68) for p in up] + [(cx, cy)]
    d.polygon(lit, fill=c2 + (255,))
    d.line([(x + ca * ln * 0.22 + nx * wd * 0.14, y + sa * ln * 0.22 + ny * wd * 0.14),
            (x + ca * ln * 0.72 + nx * wd * 0.10, y + sa * ln * 0.72 + ny * wd * 0.10)],
           fill=c3 + (190,), width=max(2, int(wd * 0.11)))


def draw_glow(canvas, cx, cy, r, col_out, col_in, strength=1.0):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov, "RGBA")
    for k, a in ((2.3, 38), (1.55, 90), (1.0, 175)):
        rr = r * k
        od.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=col_out + (min(255, int(a * strength)),))
    rr2 = r * 0.55
    od.ellipse((cx - rr2, cy - rr2, cx + rr2, cy + rr2), fill=col_in + (min(255, int(245 * strength)),))
    canvas.alpha_composite(ov.filter(ImageFilter.GaussianBlur(2.5)))


def build_leg(is_front=True):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    cx = 232 if is_front else 284
    c_d = BAMBOO_D if is_front else BAMBOO_DD
    c_m = BAMBOO_M if is_front else BAMBOO_D
    c_l = BAMBOO_L if is_front else BAMBOO_M
    # Batang kaki bambu beruas + akar mencengkeram di telapak (y=390..466)
    d.rounded_rectangle((cx - 26, 386, cx + 26, 456), radius=14, fill=OUTLINE + (255,))
    d.rounded_rectangle((cx - 21, 390, cx + 21, 452), radius=11, fill=c_d + (255,))
    d.rounded_rectangle((cx - 12, 392, cx + 16, 450), radius=9, fill=c_m + (255,))
    d.rounded_rectangle((cx + 2, 394, cx + 13, 448), radius=5, fill=c_l + (185,))
    # Ruas bambu tengah
    d.rounded_rectangle((cx - 24, 418, cx + 24, 428), radius=4, fill=OUTLINE + (255,))
    d.rounded_rectangle((cx - 21, 420, cx + 21, 426), radius=3, fill=GOLD_D + (255,))
    # Telapak cakar akar (rata di y=466)
    for dx, rw in [(-18, 12), (-2, 13), (16, 14)]:
        d.ellipse((cx + dx - rw, 444, cx + dx + rw + 6, 466), fill=OUTLINE + (255,))
        d.ellipse((cx + dx - rw + 3, 447, cx + dx + rw + 3, 463), fill=WOOD_M + (255,))
        d.ellipse((cx + dx - rw + 6, 448, cx + dx + rw, 457), fill=WOOD_L + (210,))
    return im


def build_back_cape():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    # Jubah sulur & daun bambu lebar menjuntai di punggung
    pts = [(220, 236), (138, 286), (104, 378), (126, 424), (168, 404), (196, 428), (230, 396)]
    d.polygon(pts, fill=OUTLINE + (255,))
    inn = [(216, 242), (144, 290), (112, 375), (130, 416), (168, 396), (196, 418), (226, 390)]
    d.polygon(inn, fill=MOSS_D + (255,))
    hi = [(214, 246), (150, 294), (124, 368), (156, 376), (208, 344)]
    d.polygon(hi, fill=MOSS_M + (235,))
    # Helai daun bambu mencuat di tepi jubah
    draw_leaf(d, 136, 346, 2.5, 48, 18, BAMBOO_D, BAMBOO_M, BAMBOO_HI)
    draw_leaf(d, 152, 392, 2.1, 44, 16, MOSS_D, MOSS_L, BAMBOO_HI)
    return im


def build_torso_and_head(rage=False):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    glow_m = RAGE_M if rage else JADE_M
    glow_hi = RAGE_HI if rage else JADE_HI

    # --- BADAN: zirah 3 batang bambu purba + sabuk rotan emas ---
    d.rounded_rectangle((176, 232, 338, 404), radius=46, fill=OUTLINE + (255,))
    d.rounded_rectangle((182, 238, 332, 398), radius=42, fill=BAMBOO_DD + (255,))
    # Tiga ruas bambu vertikal di dada/perut
    for bx, bw, col1, col2 in [
        (206, 34, BAMBOO_D, BAMBOO_M),
        (257, 42, BAMBOO_M, BAMBOO_L),
        (308, 34, BAMBOO_D, BAMBOO_L),
    ]:
        d.rounded_rectangle((bx - bw//2 - 2, 244, bx + bw//2 + 2, 392), radius=14, fill=OUTLINE + (230,))
        d.rounded_rectangle((bx - bw//2, 246, bx + bw//2, 390), radius=12, fill=col1 + (255,))
        d.rounded_rectangle((bx - bw//4, 248, bx + bw//2 - 3, 388), radius=8, fill=col2 + (220,))
        # Garis ruas horizontal
        for ny in (296, 348):
            d.line([(bx - bw//2, ny), (bx + bw//2, ny)], fill=OUTLINE + (220,), width=5)
            d.line([(bx - bw//2 + 2, ny - 3), (bx + bw//2 - 2, ny - 3)], fill=BAMBOO_HI + (160,), width=2)

    # Sabuk rotan & medali emas kuno
    d.rounded_rectangle((178, 356, 336, 384), radius=10, fill=OUTLINE + (255,))
    d.rounded_rectangle((182, 360, 332, 380), radius=8, fill=WOOD_M + (255,))
    d.rounded_rectangle((184, 361, 330, 370), radius=5, fill=GOLD_D + (220,))
    # Medali tengah
    d.ellipse((240, 352, 278, 390), fill=OUTLINE + (255,))
    d.ellipse((244, 356, 274, 386), fill=GOLD_M + (255,))
    d.ellipse((250, 362, 268, 380), fill=glow_m + (255,))
    d.ellipse((254, 366, 264, 376), fill=glow_hi + (255,))

    # Rok daun pakis & lumut di bawah sabuk (menutupi pangkal kaki!)
    for lx, ang, ln, wd in [
        (194, 1.85, 52, 26), (222, 1.68, 56, 28), (254, 1.57, 58, 30),
        (286, 1.46, 56, 28), (314, 1.32, 50, 26),
    ]:
        draw_leaf(d, lx, 374, ang, ln, wd, MOSS_D, MOSS_M, MOSS_L)

    # Inti roh jade bercahaya di dada
    d.polygon([(260, 264), (284, 294), (260, 326), (236, 294)], fill=OUTLINE + (255,))
    d.polygon([(260, 270), (278, 294), (260, 320), (242, 294)], fill=JADE_D + (255,))
    d.polygon([(260, 276), (272, 294), (260, 314), (248, 294)], fill=glow_m + (255,))
    d.polygon([(260, 284), (266, 294), (260, 304), (254, 294)], fill=glow_hi + (255,))

    # Bahu batu candi berlumut
    for sx, sy, rx, ry in [(194, 246, 36, 26), (316, 246, 34, 24)]:
        d.ellipse((sx - rx - 4, sy - ry - 4, sx + rx + 4, sy + ry + 4), fill=OUTLINE + (255,))
        d.ellipse((sx - rx, sy - ry, sx + rx, sy + ry), fill=STONE_D + (255,))
        d.ellipse((sx - rx + 4, sy - ry + 2, sx + rx - 4, sy + ry - 8), fill=STONE_M + (255,))
        d.ellipse((sx - rx + 8, sy - ry + 2, sx + rx - 10, sy - 2), fill=MOSS_M + (235,))

    # --- KEPALA: Topeng Kala/Barong Hutan berbatu & berlumut + tanduk ranting bambu ---
    # Tanduk ranting bambu bercabang di atas kepala
    # Tanduk kiri
    horn_l = [(210, 148), (176, 102), (144, 84), (154, 114), (190, 156)]
    d.polygon(horn_l, fill=OUTLINE + (255,))
    d.line([(204, 148), (174, 108), (152, 92)], fill=WOOD_L + (255,), width=11, joint="curve")
    draw_leaf(d, 168, 104, -2.5, 44, 16, BAMBOO_D, BAMBOO_L, BAMBOO_HI)
    draw_leaf(d, 178, 116, -1.9, 38, 14, MOSS_D, MOSS_L, BAMBOO_HI)
    # Tanduk kanan
    horn_r = [(302, 148), (336, 100), (368, 82), (356, 114), (318, 156)]
    d.polygon(horn_r, fill=OUTLINE + (255,))
    d.line([(308, 148), (336, 106), (358, 90)], fill=WOOD_L + (255,), width=11, joint="curve")
    draw_leaf(d, 340, 102, -0.5, 44, 16, BAMBOO_D, BAMBOO_L, BAMBOO_HI)
    draw_leaf(d, 330, 116, -1.1, 38, 14, MOSS_D, MOSS_L, BAMBOO_HI)

    # Kepala batu candi membulat (chibi-intimidating)
    d.ellipse((178, 126, 342, 260), fill=OUTLINE + (255,))
    d.ellipse((184, 132, 336, 254), fill=STONE_D + (255,))
    d.ellipse((190, 136, 330, 246), fill=STONE_M + (255,))
    d.ellipse((202, 140, 322, 214), fill=STONE_L + (225,))
    # Ukiran mahkota emas Kala di dahi
    crown = [(222, 144), (242, 122), (264, 134), (286, 118), (304, 144), (288, 158), (236, 158)]
    d.polygon(crown, fill=OUTLINE + (255,))
    d.polygon([(228, 144), (244, 128), (264, 138), (284, 124), (298, 144), (286, 153), (240, 153)], fill=GOLD_M + (255,))
    d.polygon([(242, 134), (264, 140), (284, 130), (282, 144), (244, 144)], fill=GOLD_L + (220,))
    # Permata dahi
    d.ellipse((254, 134, 274, 154), fill=OUTLINE + (255,))
    d.ellipse((257, 137, 271, 151), fill=glow_m + (255,))
    d.ellipse((260, 140, 267, 147), fill=glow_hi + (255,))
    # Tambalan lumut di sisi kiri kepala
    d.ellipse((190, 142, 232, 172), fill=MOSS_M + (220,))
    draw_leaf(d, 206, 152, -2.2, 30, 12, MOSS_D, MOSS_L, BAMBOO_HI)

    # Alis batu tajam (garang tapi chibi!)
    d.polygon([(226, 174), (272, 186), (268, 198), (222, 186)], fill=OUTLINE + (255,))
    d.polygon([(228, 176), (268, 187), (265, 194), (226, 184)], fill=STONE_H + (255,))
    d.polygon([(288, 186), (328, 174), (330, 186), (292, 198)], fill=OUTLINE + (255,))
    d.polygon([(291, 187), (324, 176), (326, 184), (294, 194)], fill=STONE_H + (255,))

    # Mata menyala (menghadap ke KANAN!)
    for ex, ey, rx, ry in [(254, 204, 16, 15), (308, 202, 15, 14)]:
        d.ellipse((ex - rx - 4, ey - ry - 4, ex + rx + 4, ey + ry + 4), fill=OUTLINE + (255,))
        d.ellipse((ex - rx, ey - ry, ex + rx, ey + ry), fill=glow_m + (255,))
        d.ellipse((ex - rx*0.6, ey - ry*0.6, ex + rx*0.5, ey + ry*0.45), fill=glow_hi + (255,))

    # Rahang taring chibi khas Kala/Barong
    d.arc((244, 218, 316, 246), 10, 170, fill=OUTLINE + (255,), width=5)
    for tx in (260, 302):
        d.polygon([(tx - 6, 232), (tx + 6, 232), (tx, 218)], fill=OUTLINE + (255,))
        d.polygon([(tx - 3, 231), (tx + 3, 231), (tx, 222)], fill=(238, 242, 224, 255))

    # Pendaran lembut mata & inti dada
    draw_glow(im, 260, 294, 24, glow_m, glow_hi, 0.75)
    draw_glow(im, 254, 204, 14, glow_m, glow_hi, 0.55)
    draw_glow(im, 308, 202, 13, glow_m, glow_hi, 0.55)
    return im


def build_front_arm_with_club(rage=False):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    glow_m = RAGE_M if rage else JADE_M
    glow_hi = RAGE_HI if rage else JADE_HI

    # Lengan besar dari bahu (196, 256) ke kepalan (216, 356)
    d.line([(194, 258), (190, 316), (218, 354)], fill=OUTLINE + (255,), width=52, joint="curve")
    d.line([(194, 258), (190, 316), (218, 354)], fill=BAMBOO_D + (255,), width=42, joint="curve")
    d.line([(198, 260), (196, 314), (220, 350)], fill=BAMBOO_M + (255,), width=26, joint="curve")
    # Gelang rotan emas di pergelangan
    d.ellipse((196, 330, 240, 368), fill=OUTLINE + (255,))
    d.ellipse((201, 335, 235, 363), fill=GOLD_M + (255,))

    # Gada Bambu Kuno di tangan kanan (mengarah ke kanan-bawah dari kepalan (220, 352) ke (350, 320))
    p0, p1 = (214, 354), (366, 316)
    d.line([p0, p1], fill=OUTLINE + (255,), width=32)
    d.line([p0, p1], fill=BAMBOO_D + (255,), width=24)
    d.line([(216, 349), (364, 311)], fill=BAMBOO_L + (220,), width=10)
    # Kepala gada besar berbatu + rune jade bercahaya di ujung (364, 316)
    cx, cy = 368, 314
    d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), fill=OUTLINE + (255,))
    d.ellipse((cx - 29, cy - 29, cx + 29, cy + 29), fill=STONE_D + (255,))
    d.ellipse((cx - 24, cy - 24, cx + 24, cy + 20), fill=STONE_M + (255,))
    # Cincin emas + inti bercahaya gada
    d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=OUTLINE + (255,))
    d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=glow_m + (255,))
    d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=glow_hi + (255,))
    # Kepalan tangan menggenggam gagang
    d.ellipse((202, 338, 244, 376), fill=OUTLINE + (255,))
    d.ellipse((207, 343, 239, 371), fill=STONE_L + (255,))

    draw_glow(im, cx, cy, 24, glow_m, glow_hi, 0.85)
    return im


def build_back_arm():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    # Lengan belakang (di sisi kanan tubuh, bahu (316, 256) ke tangan cakar (346, 348))
    d.line([(316, 256), (344, 304), (352, 346)], fill=OUTLINE + (255,), width=44, joint="curve")
    d.line([(316, 256), (344, 304), (352, 346)], fill=BAMBOO_DD + (255,), width=34, joint="curve")
    d.line([(320, 260), (346, 304), (354, 342)], fill=BAMBOO_M + (200,), width=18, joint="curve")
    d.ellipse((332, 330, 370, 366), fill=OUTLINE + (255,))
    d.ellipse((336, 334, 366, 362), fill=STONE_M + (255,))
    return im


def rot(img, deg, pivot, dx=0.0, dy=0.0):
    r = img.rotate(deg, resample=Image.Resampling.BICUBIC, center=pivot)
    if dx != 0 or dy != 0:
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        out.alpha_composite(r, (int(round(dx)), int(round(dy))))
        return out
    return r


LEG_F = build_leg(True)
LEG_B = build_leg(False)
CAPE  = build_back_cape()
BODY_N = build_torso_and_head(False)
BODY_R = build_torso_and_head(True)
ARM_F_N = build_front_arm_with_club(False)
ARM_F_R = build_front_arm_with_club(True)
ARM_B = build_back_arm()


def compose(body_deg, body_dy, cape_deg, fl_deg, fl_dx, fl_dy, bl_deg, bl_dx, bl_dy,
            arm_f_deg, arm_f_dx, arm_f_dy, arm_b_deg, arm_b_dy, rage=False):
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    frame.alpha_composite(rot(CAPE, cape_deg, (216, 244), dy=body_dy))
    frame.alpha_composite(rot(ARM_B, arm_b_deg, (316, 256), dy=arm_b_dy))
    frame.alpha_composite(rot(LEG_B, bl_deg, (284, 392), dx=bl_dx, dy=bl_dy))
    frame.alpha_composite(rot(LEG_F, fl_deg, (232, 392), dx=fl_dx, dy=fl_dy))
    frame.alpha_composite(rot(BODY_R if rage else BODY_N, body_deg, (256, 320), dy=body_dy))
    frame.alpha_composite(rot(ARM_F_R if rage else ARM_F_N, arm_f_deg, (196, 258), dx=arm_f_dx, dy=arm_f_dy))
    return frame


def save_anim(name, frames):
    for i, f in enumerate(frames, 1):
        f.save(OUT_DIR / f"boss_penjaga_hutan_bambu_{name}_{i:02d}.png")
    sheet = Image.new("RGBA", (W * len(frames), H), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, (i * W, 0))
    sheet.save(OUT_DIR / f"boss_penjaga_hutan_bambu_{name}_sheet.png")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. idle (6 frames)
    idle = []
    for i in range(6):
        ph = (i / 6.0) * math.tau
        bob = math.sin(ph) * 6.0
        idle.append(compose(math.sin(ph)*1.5, bob, math.sin(ph-0.5)*5.0,
                            0, 0, 0, 0, 0, 0,
                            math.sin(ph-0.4)*6.0, 0, bob*1.1,
                            -math.sin(ph)*5.0, bob))
    save_anim("idle", idle)

    # 2. move (6 frames): langkah berat bergantian + ayunan gada & jubah lumut!
    move = []
    for i in range(6):
        ph = (i / 6.0) * math.tau
        st = math.sin(ph)
        lf, lb = max(0.0, math.cos(ph)), max(0.0, -math.cos(ph))
        bob = -abs(math.sin(ph)) * 10.0
        move.append(compose(
            -3.5 + math.sin(ph*2)*2.4, bob, -6.0 + math.sin(ph-0.7)*10.0,
            st*22.0, st*18.0, bob*0.3 - lf*14.0,
            -st*20.0, -st*16.0, bob*0.3 - lb*12.0,
            -6.0 - st*18.0, st*4.0, bob,
            st*18.0, bob
        ))
    save_anim("move", move)

    # 3. telegraph (4 frames): jongkok ancang-ancang, angkat gada tinggi + cahaya berkumpul
    tele = []
    for i in range(4):
        t = i / 3.0
        f = compose(
            12.0*t, 16.0*t, -18.0*t,
            -12.0*t, -10.0*t, 0, 12.0*t, 10.0*t, 0,
            78.0*t, -10.0*t, -16.0*t,
            52.0*t, -6.0*t
        )
        draw_glow(f, 260, 294, 28 + 18*t, JADE_M, JADE_HI, 0.9)
        tele.append(f)
    save_anim("telegraph", tele)

    # 4. attack_slam (6 frames): gada bambu diangkat tinggi -> BANTING KE TANAH + smear jade & shockwave!
    slam_specs = [
        ( 12, -16,  18,  16,  10, -14, -10,  86, -12, -24,  55, 0),
        ( -4,   0,   6,   4,   2,  -4,  -2,  26,   4,  -6,  15, 0),
        (-18,  20, -34, -18, -16,  18,  16, -42,  18,  24, -22, 95),
        (-20,  24, -38, -20, -18,  20,  18, -48,  20,  28, -26, 155),
        (-12,  14, -22, -12, -10,  12,  10, -30,  12,  16, -16, 205),
        ( -3,   4,  -6,  -3,  -2,   3,   2,  -8,   3,   4,  -4, 0),
    ]
    slam = []
    for i, (bd, bdy, cd, fld, flx, bld, blx, afd, afx, afy, abd, rr) in enumerate(slam_specs):
        f = compose(bd, bdy, cd, fld, flx, 0, bld, blx, 0, afd, afx, afy, abd, bdy)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov, "RGBA")
        if i in (2, 3):
            od.arc((210, 120, 468, 445), -70, 38, fill=JADE_M + (215,), width=16)
            od.arc((224, 134, 458, 434), -60, 30, fill=JADE_HI + (225,), width=7)
        if rr > 0:
            a = max(45, int(235 - rr * 0.85))
            od.ellipse((310 - rr, 456 - rr*0.16, 310 + rr, 456 + rr*0.16), outline=JADE_M + (a,), width=7)
            od.ellipse((310 - rr*0.68, 456 - rr*0.11, 310 + rr*0.68, 456 + rr*0.11), outline=GOLD_L + (a,), width=4)
        f.alpha_composite(ov)
        slam.append(f)
    save_anim("attack_slam", slam)

    # 5. attack_wave (6 frames): tebas gada horizontal meluncurkan gelombang roh jade!
    wave = []
    for i in range(6):
        t = i / 5.0
        if t < 0.35:
            u = t / 0.35
            f = compose(10*u, -6*u, -10*u, -6*u, -4*u, 0, 6*u, 4*u, 0, 64*u, -8*u, -12*u, 36*u, -6*u)
        else:
            u = (t - 0.35) / 0.65
            s = math.sin(u * math.pi)
            f = compose(-14*s, 8*s, -26*s, -10*s, -8*s, 0, 12*s, 10*s, 0, 64*(1-u) - 36*s, 22*s, 14*s, -24*s, 6*s)
            if s > 0.35:
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                od = ImageDraw.Draw(ov, "RGBA")
                od.arc((295, 195, 475, 405), -68, 68, fill=JADE_M + (int(225*s),), width=14)
                od.arc((310, 210, 464, 392), -56, 56, fill=JADE_HI + (int(235*s),), width=6)
                f.alpha_composite(ov.filter(ImageFilter.GaussianBlur(1)))
        wave.append(f)
    save_anim("attack_wave", wave)

    # 6. attack_summon (6 frames): mengangkat kedua lengan + lingkaran rune jade
    summon = []
    for i in range(6):
        ph = (i / 5.0) * math.pi
        lift = math.sin(ph)
        f = compose(-4*lift, -18*lift, -22*lift, 10*lift, 6*lift, -14*lift, -10*lift, -6*lift, -12*lift,
                    72*lift, -6*lift, -24*lift, 82*lift, -22*lift)
        draw_glow(f, 260, 294, 40*lift + 14, JADE_M, JADE_HI, 0.95)
        summon.append(f)
    save_anim("attack_summon", summon)

    # 7. phase_transition (6 frames): murka -> cahaya inti berubah oranye-emas menyala!
    phase = []
    for i in range(6):
        t = i / 5.0
        rage = i >= 2
        pulse = math.sin(t * math.pi)
        f = compose(-8*pulse, -20*pulse, -30*pulse, 12*pulse, 8*pulse, -14*pulse, -12*pulse, -8*pulse, -14*pulse,
                    82*pulse, -8*pulse, -26*pulse, 86*pulse, -24*pulse, rage=rage)
        draw_glow(f, 260, 286, 68*pulse + 18, RAGE_M if rage else JADE_M, RAGE_HI if rage else JADE_HI, 1.0)
        phase.append(f)
    save_anim("phase_transition", phase)

    # 8. hurt (4 frames)
    hurt = []
    for i in range(4):
        s = math.sin((i / 3.0) * math.pi)
        hurt.append(compose(16*s, -6*s, 18*s, 8*s, -6*s, 0, -6*s, -4*s, 0, -24*s, -12*s, 6*s, -20*s, 4*s))
    save_anim("hurt", hurt)

    # 9. defeated (8 frames): miring roboh & meredup menjadi cahaya roh hutan
    defeated = []
    for i in range(8):
        t = i / 7.0
        f = compose(38*t, 44*t, 28*t, -14*t, -10*t, 12*t, 14*t, 12*t, 12*t, -36*t, -16*t, 38*t, -30*t, 36*t)
        a = f.getchannel("A").point(lambda v: int(v * max(0.08, 1.0 - t * 0.85)))
        f.putalpha(a)
        draw_glow(f, 260, 320 - 30*t, 32 + 38*t, JADE_M, JADE_HI, max(0.2, 1.0 - t * 0.6))
        defeated.append(f)
    save_anim("defeated", defeated)

    # Simpan preview lembar gerak & slam
    for tag, fs in [("move", move), ("slam", slam)]:
        c = Image.new("RGBA", (128 * 3, 128 * 2), (20, 36, 48, 255))
        for idx, im in enumerate(fs):
            c.alpha_composite(im.resize((128, 128), Image.Resampling.LANCZOS), ((idx % 3) * 128, (idx // 3) * 128))
        c.save(f"/tmp/boss_w2_{tag}.png")
    print("Built all 9 animations for Penjaga Hutan Bambu!")


if __name__ == "__main__":
    main()
