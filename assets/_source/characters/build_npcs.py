#!/usr/bin/env python3
"""
Build all 9 NPCs (5 P1 + 4 P2) in assets/characters/npcs/ matching the
Hand-Drawn Chibi 2D art style (#39354F outline, soft cel shading).
Reuses Nano Banana character bases where appropriate (Kakek Pocong,
Kuntilanak Baik, Pedagang Tuyul, Spirit Guide, Arwah Anak, Penjaga Lentera)
and 4x-supersampled cel-shaded art for Nenek Arwah, Arwah Kucing, Penjaga Candi.
"""

import math
import sys
from pathlib import Path
from typing import Callable, Dict, List, Tuple
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

ROOT = Path("/home/kurob/code/games/poci-jalan-pulang")
SRC_CHARS = ROOT / "assets/_source/characters"
OUT_NPCS = ROOT / "assets/characters/npcs"

sys.path.insert(0, str(ROOT / "assets/_source"))
sys.path.insert(0, str(SRC_CHARS))

from sprite_pipeline import pack_spritesheet, place_on_canvas, remove_solid_bg_exterior
from anim_helpers import (
    add_glow_aura,
    compute_base_scale,
    save_anim_sequence,
    transform_sprite_anchored,
)

OUTLINE = (57, 53, 79, 255)


def recolor_sprite(
    img: Image.Image,
    hue_shift_fn: Callable[[int, int, int], Tuple[int, int, int]],
) -> Image.Image:
    """Pixel-wise palette transform preserving alpha."""
    rgba = img.convert("RGBA")
    w, h = rgba.size
    raw = bytearray(rgba.tobytes())
    for i in range(0, len(raw), 4):
        a = raw[i + 3]
        if a < 8:
            continue
        nr, ng, nb = hue_shift_fn(raw[i], raw[i + 1], raw[i + 2])
        raw[i] = max(0, min(255, nr))
        raw[i + 1] = max(0, min(255, ng))
        raw[i + 2] = max(0, min(255, nb))
    return Image.frombytes("RGBA", (w, h), bytes(raw))


def draw_flower(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, petal_col=(255, 246, 224, 255)) -> None:
    for k in range(5):
        ang = k * 2 * math.pi / 5 - math.pi / 2
        px = cx + math.cos(ang) * r * 0.65
        py = cy + math.sin(ang) * r * 0.65
        pr = r * 0.48
        draw.ellipse((px - pr, py - pr, px + pr, py + pr), fill=petal_col, outline=OUTLINE, width=max(2, int(r * 0.16)))
    cr = r * 0.34
    draw.ellipse((cx - cr, cy - cr, cx + cr, cy + cr), fill=(244, 201, 93, 255), outline=OUTLINE, width=max(2, int(r * 0.14)))


def load_poci_bases() -> Tuple[Image.Image, Image.Image]:
    f = Image.open(ROOT / "assets/characters/poci/concepts/char_poci_concept_front.png").convert("RGBA")
    s = Image.open(ROOT / "assets/characters/poci/concepts/char_poci_concept_side.png").convert("RGBA")
    return f.crop(f.getbbox()), s.crop(s.getbbox())


def load_tuyul_bases() -> Tuple[Image.Image, Image.Image]:
    f = Image.open(ROOT / "assets/characters/enemies/tuyul/enemy_tuyul_concept_front.png").convert("RGBA")
    s = Image.open(ROOT / "assets/characters/enemies/tuyul/enemy_tuyul_concept_side.png").convert("RGBA")
    return f.crop(f.getbbox()), s.crop(s.getbbox())


def load_kunti_bases() -> Tuple[Image.Image, Image.Image]:
    f = Image.open(ROOT / "assets/characters/enemies/kuntilanak/enemy_kuntilanak_concept_front.png").convert("RGBA")
    s = Image.open(ROOT / "assets/characters/enemies/kuntilanak/enemy_kuntilanak_concept_side.png").convert("RGBA")
    return f.crop(f.getbbox()), s.crop(s.getbbox())


def load_spirit_bases() -> Tuple[Image.Image, Image.Image]:
    f = Image.open(ROOT / "assets/characters/enemies/shadow_spirit/enemy_shadow_spirit_concept_front.png").convert("RGBA")
    s = Image.open(ROOT / "assets/characters/enemies/shadow_spirit/enemy_shadow_spirit_concept_side.png").convert("RGBA")
    return f.crop(f.getbbox()), s.crop(s.getbbox())


def make_kakek_pocong() -> Tuple[Image.Image, Image.Image]:
    pf, ps = load_poci_bases()

    def warm_aged(r, g, b):
        # Slightly warmer cream shroud while keeping dark outlines
        if r > 170 and g > 170 and b > 160 and abs(r - b) < 30:
            return int(r * 0.96), int(g * 0.93), int(b * 0.84)
        return r, g, b

    def decorate(base: Image.Image, is_side: bool) -> Image.Image:
        c = Image.new("RGBA", (640, 640), (0, 0, 0, 0))
        scaled, _ = place_on_canvas(recolor_sprite(base, warm_aged), (640, 640), 0.78, "bottom_center", 0.08)
        c.alpha_composite(scaled)
        d = ImageDraw.Draw(c)
        if not is_side:
            # Bushy white eyebrows & kind cel-shaded mustache + batik scarf + bamboo cane
            for ex in (270, 370):
                d.ellipse((ex - 24, 224, ex + 24, 244), fill=(246, 244, 240, 255), outline=OUTLINE, width=4)
            d.ellipse((274, 296, 322, 322), fill=(246, 244, 240, 255), outline=OUTLINE, width=4)
            d.ellipse((318, 296, 366, 322), fill=(246, 244, 240, 255), outline=OUTLINE, width=4)
            # Warm batik collar scarf
            d.rounded_rectangle((242, 356, 398, 392), radius=16, fill=(156, 108, 72, 255), outline=OUTLINE, width=5)
            d.line((258, 374, 382, 374), fill=(244, 201, 93, 255), width=4)
            # Bamboo cane on right (outline first, then inner fill)
            d.arc((412, 358, 466, 418), start=180, end=20, fill=OUTLINE, width=22)
            d.arc((416, 362, 462, 414), start=180, end=20, fill=(176, 134, 80, 255), width=12)
            d.line((438, 388, 424, 586), fill=OUTLINE, width=22)
            d.line((438, 388, 424, 586), fill=(176, 134, 80, 255), width=12)
        else:
            # Follow the arch above the visible eye inside the face opening.
            d.polygon(
                [
                    (371, 247), (377, 240), (384, 235), (392, 232), (400, 232),
                    (406, 235), (409, 239), (406, 243), (398, 243), (390, 244),
                    (382, 248), (375, 251), (371, 250),
                ],
                fill=(246, 244, 240, 255),
                outline=OUTLINE,
                width=4,
            )
            # The visible half curls back across the cheek from under the nose.
            d.polygon(
                [
                    (376, 306), (383, 307), (391, 304), (399, 299), (405, 296),
                    (412, 295), (417, 297), (420, 301), (418, 306), (413, 310),
                    (406, 312), (398, 313), (389, 312), (382, 310),
                ],
                fill=(246, 244, 240, 255),
                outline=OUTLINE,
                width=4,
            )
            d.rounded_rectangle((256, 358, 384, 392), radius=14, fill=(156, 108, 72, 255), outline=OUTLINE, width=5)
            d.line((268, 374, 372, 374), fill=(244, 201, 93, 255), width=4)
            d.arc((392, 374, 444, 430), start=180, end=20, fill=OUTLINE, width=20)
            d.arc((396, 378, 440, 426), start=180, end=20, fill=(176, 134, 80, 255), width=10)
            d.line((416, 404, 412, 586), fill=OUTLINE, width=20)
            d.line((416, 404, 412, 586), fill=(176, 134, 80, 255), width=10)
        return c.crop(c.getbbox())

    return decorate(pf, False), decorate(ps, True)


def make_penjaga_lentera() -> Tuple[Image.Image, Image.Image]:
    pf, ps = load_poci_bases()

    def keeper_palette(r, g, b):
        # Soft indigo-slate shroud tint for lantern keeper
        if r > 205 and g > 205 and b > 195:
            return int(r * 0.85), int(g * 0.87), int(b * 0.96)
        return r, g, b

    lantern = Image.open(ROOT / "assets/interactables/checkpoint_lantern/interact_checkpoint_active_01.png").convert("RGBA")
    lantern = lantern.crop(lantern.getbbox()).resize((120, 150), Image.Resampling.LANCZOS)

    def decorate(base: Image.Image, is_side: bool) -> Image.Image:
        c = Image.new("RGBA", (640, 640), (0, 0, 0, 0))
        scaled, _ = place_on_canvas(recolor_sprite(base, keeper_palette), (640, 640), 0.78, "bottom_center", 0.08)
        c.alpha_composite(scaled)
        d = ImageDraw.Draw(c)
        # Golden keeper sash
        d.rounded_rectangle((242, 356, 398, 394), radius=14, fill=(78, 86, 134, 255), outline=OUTLINE, width=5)
        d.ellipse((302, 358, 338, 394), fill=(244, 201, 93, 255), outline=OUTLINE, width=4)
        # Floating spirit lantern beside keeper
        lx = 435 if not is_side else 415
        c.alpha_composite(lantern, (lx, 315))
        return c.crop(c.getbbox())

    return decorate(pf, False), decorate(ps, True)


def make_kuntilanak_baik() -> Tuple[Image.Image, Image.Image]:
    kf, ks = load_kunti_bases()

    def pastel_friendly(r, g, b):
        # Transform ghostly grey-lavender gown into warm sakura-cream & mint
        if r > 180 and g > 180 and b > 195 and r < 245:
            return min(255, int(r * 1.04)), min(255, int(g * 0.93)), min(255, int(b * 0.98))
        return r, g, b

    def decorate(base: Image.Image, is_side: bool) -> Image.Image:
        c = Image.new("RGBA", (640, 640), (0, 0, 0, 0))
        scaled, _ = place_on_canvas(recolor_sprite(base, pastel_friendly), (640, 640), 0.80, "bottom_center", 0.08)
        c.alpha_composite(scaled)
        d = ImageDraw.Draw(c)
        if not is_side:
            draw_flower(d, 224, 152, 28, (255, 228, 236, 255))
        else:
            draw_flower(d, 294, 156, 26, (255, 228, 236, 255))
        return c.crop(c.getbbox())

    return decorate(kf, False), decorate(ks, True)


def make_pedagang_tuyul() -> Tuple[Image.Image, Image.Image]:
    tf, ts = load_tuyul_bases()

    def decorate(base: Image.Image, is_side: bool) -> Image.Image:
        c = Image.new("RGBA", (640, 640), (0, 0, 0, 0))
        scaled, _ = place_on_canvas(base, (640, 640), 0.76, "bottom_center", 0.08)
        c.alpha_composite(scaled)
        d = ImageDraw.Draw(c)
        if not is_side:
            # Cute Javanese blangkon cap & merchant coin medallion
            d.chord((224, 128, 416, 238), start=180, end=360, fill=(138, 92, 60, 255), outline=OUTLINE, width=6)
            d.rounded_rectangle((222, 174, 418, 200), radius=10, fill=(244, 201, 93, 255), outline=OUTLINE, width=5)
            d.ellipse((298, 424, 342, 468), fill=(244, 201, 93, 255), outline=OUTLINE, width=5)
            d.rectangle((314, 440, 326, 452), fill=OUTLINE)
        else:
            d.chord((212, 128, 404, 238), start=180, end=360, fill=(138, 92, 60, 255), outline=OUTLINE, width=6)
            d.rounded_rectangle((210, 174, 406, 200), radius=10, fill=(244, 201, 93, 255), outline=OUTLINE, width=5)
            d.rounded_rectangle((176, 356, 268, 464), radius=24, fill=(156, 108, 72, 255), outline=OUTLINE, width=5)
            d.line((184, 396, 260, 396), fill=(244, 201, 93, 255), width=6)
        return c.crop(c.getbbox())

    return decorate(tf, False), decorate(ts, True)


def make_spirit_guide() -> Tuple[Image.Image, Image.Image]:
    sf, ss = load_spirit_bases()

    def friendly_glow(r, g, b):
        # Smoothly transform dark violet shadow body into bright friendly pastel cyan-mint
        # while keeping glowing cyan eyes & pure dark outlines (#39354F) intact
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        # Already bright cyan/white (eyes/wisps)
        if g > 180 and b > 180:
            return r, g, b
        # Dark outline
        if lum < 45:
            return r, g, b
        t = max(0.0, min(1.0, (lum - 45.0) / 75.0))
        nr = int(round(92 + (178 - 92) * t))
        ng = int(round(188 + (246 - 188) * t))
        nb = int(round(206 + (244 - 206) * t))
        return nr, ng, nb

    def decorate(base: Image.Image) -> Image.Image:
        c = Image.new("RGBA", (640, 640), (0, 0, 0, 0))
        rec = recolor_sprite(base, friendly_glow)
        scaled, _ = place_on_canvas(rec, (640, 640), 0.76, "bottom_center", 0.08)
        c.alpha_composite(scaled)
        d = ImageDraw.Draw(c)
        # Golden spirit halo above head
        d.ellipse((240, 72, 400, 108), outline=(244, 201, 93, 240), width=7)
        return add_glow_aura(c, (166, 237, 226), 0.35, 10).crop(c.getbbox())

    return decorate(sf), decorate(ss)


def make_arwah_anak() -> Tuple[Image.Image, Image.Image]:
    tf, ts = load_tuyul_bases()

    def spirit_child(r, g, b):
        # Soft pastel lavender-mint ghostly child tint
        if g > r and b > 140:
            return min(255, int(r * 1.08)), min(255, int(g * 0.97)), min(255, int(b * 1.08))
        return r, g, b

    def decorate(base: Image.Image, is_side: bool) -> Image.Image:
        c = Image.new("RGBA", (640, 640), (0, 0, 0, 0))
        scaled, _ = place_on_canvas(recolor_sprite(base, spirit_child), (640, 640), 0.72, "bottom_center", 0.08)
        c.alpha_composite(scaled)
        d = ImageDraw.Draw(c)
        # Little cyan spirit ribbon / headband
        if not is_side:
            d.rounded_rectangle((246, 178, 394, 198), radius=8, fill=(166, 237, 226, 255), outline=OUTLINE, width=4)
        else:
            d.rounded_rectangle((230, 178, 386, 198), radius=8, fill=(166, 237, 226, 255), outline=OUTLINE, width=4)
        return add_glow_aura(c, (166, 237, 226), 0.22, 8).crop(c.getbbox())

    return decorate(tf, False), decorate(ts, True)


def draw_chibi_face(d: ImageDraw.ImageDraw, cx: int, cy: int, side: bool = False, eye_col=(41, 38, 60, 255), blush=True) -> None:
    if not side:
        for ex in (cx - 52, cx + 52):
            d.ellipse((ex - 26, cy - 28, ex + 26, cy + 28), fill=eye_col, outline=OUTLINE, width=4)
            d.ellipse((ex - 14, cy - 18, ex - 2, cy - 6), fill=(255, 255, 255, 255))
            d.ellipse((ex + 4, cy + 6, ex + 12, cy + 14), fill=(255, 255, 255, 230))
        if blush:
            d.ellipse((cx - 98, cy + 18, cx - 56, cy + 40), fill=(241, 165, 182, 200))
            d.ellipse((cx + 56, cy + 18, cx + 98, cy + 40), fill=(241, 165, 182, 200))
        d.arc((cx - 18, cy + 24, cx + 18, cy + 46), start=15, end=165, fill=OUTLINE, width=5)
    else:
        ex = cx + 48
        d.ellipse((ex - 22, cy - 28, ex + 22, cy + 28), fill=eye_col, outline=OUTLINE, width=4)
        d.ellipse((ex - 8, cy - 18, ex + 4, cy - 6), fill=(255, 255, 255, 255))
        if blush:
            d.ellipse((cx + 10, cy + 18, cx + 50, cy + 40), fill=(241, 165, 182, 200))
        d.arc((cx + 56, cy + 24, cx + 88, cy + 44), start=15, end=165, fill=OUTLINE, width=5)


def make_nenek_arwah() -> Tuple[Image.Image, Image.Image]:
    # Build on Kuntilanak's real Nano Banana base with silver-white grandma hair, glasses & sage-lavender kebaya!
    kf, ks = load_kunti_bases()

    def grandma_palette(r, g, b):
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        # Dark purple-black hair (preserve outline < 48) -> warm silver-white hair!
        if 48 <= lum <= 96 and b >= r:
            t = (lum - 48.0) / 48.0
            v = int(round(178 + t * 64))
            return v, v + 2, min(255, v + 10)
        # Lavender-white dress -> soft sage-mint kebaya
        if lum > 192 and abs(r - g) < 18:
            return int(r * 0.88), min(255, int(g * 0.96)), int(b * 0.90)
        return r, g, b

    def decorate(base: Image.Image, is_side: bool) -> Image.Image:
        c = Image.new("RGBA", (640, 640), (0, 0, 0, 0))
        scaled, _ = place_on_canvas(recolor_sprite(base, grandma_palette), (640, 640), 0.78, "bottom_center", 0.10)
        c.alpha_composite(scaled)
        d = ImageDraw.Draw(c)
        # Cute grandma konde hair bun + round gold glasses
        if not is_side:
            d.ellipse((282, 42, 358, 114), fill=(216, 218, 232, 255), outline=OUTLINE, width=6)
            d.ellipse((248, 178, 304, 234), outline=(218, 174, 88, 255), width=5)
            d.ellipse((336, 178, 392, 234), outline=(218, 174, 88, 255), width=5)
            d.line((304, 206, 336, 206), fill=(218, 174, 88, 255), width=5)
        else:
            d.ellipse((196, 134, 268, 206), fill=(216, 218, 232, 255), outline=OUTLINE, width=6)
            glasses_gold = (218, 174, 88, 255)
            # The temple disappears behind the lock of hair in front of the ear.
            d.line((380, 205, 393, 209), fill=glasses_gold, width=5)
            d.ellipse((390, 186, 440, 239), outline=glasses_gold, width=5)
        return c.crop(c.getbbox())

    return decorate(kf, False), decorate(ks, True)


def make_arwah_kucing() -> Tuple[Image.Image, Image.Image]:
    def draw_one(is_side: bool) -> Image.Image:
        W = 1024
        c = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        d = ImageDraw.Draw(c)
        cx = 512
        # Curled spirit tail
        if is_side:
            d.arc((180, 480, 410, 740), start=90, end=290, fill=(166, 237, 226, 255), width=38)
            d.arc((180, 480, 410, 740), start=90, end=290, fill=OUTLINE, width=10)
        else:
            d.arc((590, 480, 810, 730), start=250, end=90, fill=(166, 237, 226, 255), width=36)
            d.arc((590, 480, 810, 730), start=250, end=90, fill=OUTLINE, width=10)
        # Floating wispy cat body
        d.ellipse((386, 520, 638, 792), fill=(242, 240, 232, 255), outline=OUTLINE, width=14)
        # Collar & gold bell
        d.rounded_rectangle((406, 524, 618, 562), radius=14, fill=(224, 112, 134, 255), outline=OUTLINE, width=10)
        d.ellipse((492, 550, 532, 590), fill=(244, 201, 93, 255), outline=OUTLINE, width=8)
        # Ears
        d.polygon([(334, 330), (358, 178), (464, 268)], fill=(242, 240, 232, 255), outline=OUTLINE)
        d.polygon([(690, 330), (666, 178), (560, 268)], fill=(242, 240, 232, 255), outline=OUTLINE)
        d.line([(334, 330), (358, 178), (464, 268)], fill=OUTLINE, width=14)
        d.line([(690, 330), (666, 178), (560, 268)], fill=OUTLINE, width=14)
        # Head
        d.ellipse((318, 242, 706, 556), fill=(245, 242, 232, 255), outline=OUTLINE, width=14)
        draw_chibi_face(d, cx, 404, is_side, eye_col=(41, 38, 60, 255))
        # Tiny pink cat nose
        nx = cx if not is_side else cx + 76
        d.polygon([(nx - 12, 418), (nx + 12, 418), (nx, 434)], fill=(241, 165, 182, 255), outline=OUTLINE)
        out = add_glow_aura(c.resize((512, 512), Image.Resampling.LANCZOS), (166, 237, 226), 0.25, 8)
        return out.crop(out.getbbox())

    return draw_one(False), draw_one(True)


def make_penjaga_candi() -> Tuple[Image.Image, Image.Image]:
    def draw_one(is_side: bool) -> Image.Image:
        W = 1024
        c = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        d = ImageDraw.Draw(c)
        cx = 512
        # Cute blocky-rounded mossy stone guardian body
        d.rounded_rectangle((330, 500, 694, 830), radius=76, fill=(138, 144, 156, 255), outline=OUTLINE, width=14)
        # Glowing cyan temple rune on chest
        rx = cx if not is_side else cx + 64
        d.polygon([(rx, 584), (rx + 42, 650), (rx, 716), (rx - 42, 650)], fill=(166, 237, 226, 255), outline=OUTLINE)
        d.line([(rx, 584), (rx + 42, 650), (rx, 716), (rx - 42, 650), (rx, 584)], fill=OUTLINE, width=10)
        # Temple crown / stupa cap
        d.polygon([(380, 248), (644, 248), (576, 150), (448, 150)], fill=(116, 122, 134, 255), outline=OUTLINE)
        d.line([(380, 248), (644, 248), (576, 150), (448, 150), (380, 248)], fill=OUTLINE, width=14)
        # Rounded stone head
        d.rounded_rectangle((316, 234, 708, 536), radius=108, fill=(154, 160, 172, 255), outline=OUTLINE, width=14)
        # Cute moss tuft
        d.ellipse((352, 224, 494, 286), fill=(114, 166, 118, 255), outline=OUTLINE, width=10)
        draw_chibi_face(d, cx, 392, is_side, eye_col=(104, 224, 212, 255), blush=False)
        out = c.resize((512, 512), Image.Resampling.LANCZOS)
        return out.crop(out.getbbox())

    return draw_one(False), draw_one(True)


def make_npc_expression(front: Image.Image, expr: str) -> Image.Image:
    """Create 512x512 NPC expression portrait with subtle mood overlay/spark."""
    canvas, _ = place_on_canvas(front, (512, 512), 0.84, "center")
    d = ImageDraw.Draw(canvas)
    if expr == "happy":
        for sx, sy in [(116, 118), (404, 132)]:
            d.polygon([(sx, sy - 18), (sx + 6, sy - 6), (sx + 18, sy), (sx + 6, sy + 6),
                       (sx, sy + 18), (sx - 6, sy + 6), (sx - 18, sy), (sx - 6, sy - 6)],
                      fill=(248, 214, 102, 255), outline=OUTLINE)
    elif expr == "sad":
        # Soft blue mood tint + sweat/tear drop
        r, g, b, a = canvas.split()
        rgb = Image.blend(canvas.convert("RGB"), Image.new("RGB", (512, 512), (165, 185, 225)), 0.18)
        canvas = Image.merge("RGBA", (*rgb.split(), a))
        d = ImageDraw.Draw(canvas)
        d.ellipse((388, 178, 408, 210), fill=(150, 218, 245, 255), outline=OUTLINE, width=3)
    elif expr == "surprised":
        d.rounded_rectangle((394, 96, 414, 148), radius=8, fill=(248, 214, 102, 255), outline=OUTLINE, width=4)
        d.ellipse((394, 158, 414, 178), fill=(248, 214, 102, 255), outline=OUTLINE, width=4)
    return canvas


def build_all_npcs() -> None:
    npcs: Dict[str, Callable[[], Tuple[Image.Image, Image.Image]]] = {
        "kakek_pocong": make_kakek_pocong,
        "nenek_arwah": make_nenek_arwah,
        "kuntilanak_baik": make_kuntilanak_baik,
        "pedagang_tuyul": make_pedagang_tuyul,
        "penjaga_lentera": make_penjaga_lentera,
        "arwah_kucing": make_arwah_kucing,
        "arwah_anak": make_arwah_anak,
        "penjaga_candi": make_penjaga_candi,
        "spirit_guide": make_spirit_guide,
    }

    S = (512, 512)
    R = (256, 256)

    for name, builder in npcs.items():
        print(f"Building NPC: {name}...")
        out_dir = OUT_NPCS / name
        src_dir = SRC_CHARS / "npcs" / name
        out_dir.mkdir(parents=True, exist_ok=True)
        src_dir.mkdir(parents=True, exist_ok=True)

        front, side = builder()

        # Concept (front+side)
        fc, _ = place_on_canvas(front, (512, 512), 0.78, "bottom_center", 0.08)
        sc, _ = place_on_canvas(side, (512, 512), 0.78, "bottom_center", 0.08)
        combo = Image.new("RGBA", (1024, 512), (0, 0, 0, 0))
        combo.alpha_composite(fc, (0, 0))
        combo.alpha_composite(sc, (512, 0))
        combo.save(out_dir / f"npc_{name}_concept.png")
        combo.save(src_dir / f"npc_{name}_concept.png")

        # Dialogue portrait & expressions
        portrait, _ = place_on_canvas(front, (512, 512), 0.84, "center")
        portrait.save(out_dir / f"npc_{name}_portrait.png")
        portrait.save(src_dir / f"npc_{name}_portrait.png")
        for expr in ("happy", "sad", "surprised"):
            ef = make_npc_expression(front, expr)
            ef.save(out_dir / f"npc_{name}_expression_{expr}.png")
            ef.save(src_dir / f"npc_{name}_expression_{expr}.png")

        base_scale = compute_base_scale(side, S, 0.74)

        # Idle (6f)
        idle_frames: List[Image.Image] = []
        for i in range(6):
            ph = i / 6.0 * 2 * math.pi
            f = transform_sprite_anchored(
                side, S,
                scale_x=1.0 + 0.025 * math.sin(ph),
                scale_y=1.0 - 0.025 * math.sin(ph),
                dy=-6 * abs(math.sin(ph)) if "kuntilanak" in name or "spirit" in name or "nenek" in name or "kucing" in name else 0,
                base_scale=base_scale,
            )
            idle_frames.append(f)
        save_anim_sequence(idle_frames, out_dir, src_dir, f"npc_{name}_idle", R)

        # Talking (6f)
        talk_frames: List[Image.Image] = []
        for i in range(6):
            ph = i / 6.0 * 2 * math.pi
            nod = math.sin(ph * 2)
            f = transform_sprite_anchored(
                front, S,
                scale_x=1.0 - 0.03 * nod,
                scale_y=1.0 + 0.04 * nod,
                angle_deg=nod * 3.0,
                dy=-8 * max(0.0, nod),
                base_scale=base_scale,
            )
            talk_frames.append(f)
        save_anim_sequence(talk_frames, out_dir, src_dir, f"npc_{name}_talk", R)

    # Shared NPC Interaction Indicator (4f bobbing spirit chat bubble)
    ind_frames: List[Image.Image] = []
    for i in range(4):
        ph = i / 4.0 * 2 * math.pi
        dy = int(round(math.sin(ph) * 6))
        f = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        d = ImageDraw.Draw(f)
        d.rounded_rectangle((22, 22 + dy, 106, 86 + dy), radius=22, fill=(248, 245, 236, 255), outline=OUTLINE, width=5)
        d.polygon([(52, 84 + dy), (64, 104 + dy), (76, 84 + dy)], fill=(248, 245, 236, 255), outline=OUTLINE)
        d.line([(52, 84 + dy), (64, 104 + dy), (76, 84 + dy)], fill=OUTLINE, width=5)
        for dx in (42, 64, 86):
            d.ellipse((dx - 6, 48 + dy, dx + 6, 60 + dy), fill=(116, 206, 196, 255), outline=OUTLINE, width=2)
        ind_frames.append(f)
    pack_spritesheet(ind_frames, columns=4, padding=4).save(OUT_NPCS / "npc_interaction_indicator_sheet.png")


if __name__ == "__main__":
    build_all_npcs()
    print("Done building all 9 NPCs!")
