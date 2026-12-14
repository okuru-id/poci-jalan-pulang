#!/usr/bin/env python3
"""
Complete remaining Poci concepts, 10 expressions, 11 skins, and 8 animations
using the existing Nano Banana Poci masters so art style & proportions stay 100% consistent.
"""

import math
import sys
from pathlib import Path
from typing import Dict, List, Tuple
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path("/home/kurob/code/games/poci-jalan-pulang")
SRC_POCI = ROOT / "assets/_source/characters/poci"
OUT_POCI = ROOT / "assets/characters/poci"

sys.path.insert(0, str(ROOT / "assets/_source"))
sys.path.insert(0, str(ROOT / "assets/_source/characters"))

from sprite_pipeline import place_on_canvas
from anim_helpers import (
    add_dust_puff,
    add_glow_aura,
    save_anim_sequence,
    transform_sprite_anchored,
)

EYE_DARK = (41, 38, 60, 255)
OUTLINE = (57, 53, 79, 255)
FACE_BASE = (197, 200, 216, 255)
BLUSH = (241, 165, 182, 220)


def build_poci_concepts() -> None:
    print("Building Poci missing concept guides...")
    out_c = OUT_POCI / "concepts"
    src_c = SRC_POCI / "concepts"
    out_c.mkdir(parents=True, exist_ok=True)
    src_c.mkdir(parents=True, exist_ok=True)

    # 1. Scale comparison across Poci, Tuyul, Shadow Spirit, Kuntilanak, Genderuwo, Raja Tuyul
    comp = Image.new("RGBA", (2048, 1024), (0, 0, 0, 0))
    d = ImageDraw.Draw(comp)
    # Subtle reference height lines
    for gy in (880, 720, 560, 400, 240):
        d.line((60, gy, 1988, gy), fill=(180, 184, 204, 140), width=3)

    lineup = [
        (OUT_POCI / "concepts/char_poci_concept_front.png", 360, 180),
        (ROOT / "assets/characters/enemies/tuyul/enemy_tuyul_concept_front.png", 300, 470),
        (ROOT / "assets/characters/enemies/shadow_spirit/enemy_shadow_spirit_concept_front.png", 260, 740),
        (ROOT / "assets/characters/enemies/kuntilanak/enemy_kuntilanak_concept_front.png", 420, 1000),
        (ROOT / "assets/characters/enemies/genderuwo/enemy_genderuwo_concept_front.png", 540, 1340),
        (ROOT / "assets/characters/bosses/raja_tuyul/boss_raja_tuyul_concept_front.png", 660, 1730),
    ]
    for path, target_h, cx in lineup:
        im = Image.open(path).convert("RGBA")
        bb = im.getbbox()
        if not bb:
            continue
        cr = im.crop(bb)
        sc = target_h / cr.size[1]
        nw = max(1, int(round(cr.size[0] * sc)))
        nh = max(1, int(round(cr.size[1] * sc)))
        rs = cr.resize((nw, nh), Image.Resampling.LANCZOS)
        comp.alpha_composite(rs, (cx - nw // 2, 880 - nh))

    comp.save(out_c / "char_poci_scale_comparison.png")
    comp.save(src_c / "char_poci_scale_comparison.png")

    # 2. Cloth details breakdown sheet (1024x1024)
    poci_f = Image.open(OUT_POCI / "concepts/char_poci_concept_front.png").convert("RGBA")
    bb = poci_f.getbbox()
    cr = poci_f.crop(bb)
    cloth = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    main_fig, _ = place_on_canvas(cr, (640, 880), 0.92, "center")
    cloth.alpha_composite(main_fig, (32, 72))

    # Zoomed crops of head knot, torso wrap folds, bottom knot
    cw, ch = cr.size
    head_knot = cr.crop((int(cw * 0.28), 0, int(cw * 0.72), int(ch * 0.24))).resize((260, 260), Image.Resampling.LANCZOS)
    wrap_fold = cr.crop((int(cw * 0.18), int(ch * 0.50), int(cw * 0.82), int(ch * 0.82))).resize((260, 260), Image.Resampling.LANCZOS)
    bot_knot = cr.crop((int(cw * 0.28), int(ch * 0.80), int(cw * 0.72), ch)).resize((260, 260), Image.Resampling.LANCZOS)

    cd = ImageDraw.Draw(cloth)
    for idx, (box_img, by) in enumerate([(head_knot, 88), (wrap_fold, 382), (bot_knot, 676)]):
        cd.rounded_rectangle((680, by, 960, by + 260), radius=24, fill=(248, 246, 252, 220), outline=OUTLINE, width=6)
        cloth.alpha_composite(box_img, (690, by))
    cloth.save(out_c / "char_poci_cloth_details.png")
    cloth.save(src_c / "char_poci_cloth_details.png")


def build_poci_expressions() -> None:
    print("Building 10 missing Poci expressions...")
    out_e = OUT_POCI / "expressions"
    src_e = SRC_POCI / "expressions"
    out_e.mkdir(parents=True, exist_ok=True)
    src_e.mkdir(parents=True, exist_ok=True)

    neutral = Image.open(out_e / "char_poci_expression_neutral.png").convert("RGBA")
    # Build clean blank face base by clearing interior eyes & mouth inside the face oval
    # Neutral expression has face centered around (256, 326), eyes at ~x=204/308, y=322, mouth at ~256, 355
    base = neutral.copy()
    bd = ImageDraw.Draw(base)
    # Sample actual face color near forehead center (256, 286)
    fc = neutral.getpixel((256, 282))
    face_fill = (fc[0], fc[1], fc[2], 255)
    # Clean entire interior face area while keeping hood rim, then redraw soft blush
    bd.ellipse((166, 238, 346, 376), fill=face_fill)
    bd.ellipse((166, 328, 206, 348), fill=BLUSH)
    bd.ellipse((306, 328, 346, 348), fill=BLUSH)

    def draw_std_eye(d: ImageDraw.ImageDraw, ex: int, ey: int, r: int = 23, look_dx: int = 0, look_dy: int = 0) -> None:
        d.ellipse((ex - r, ey - r - 2, ex + r, ey + r + 2), fill=EYE_DARK)
        d.ellipse((ex - r * 0.55 + look_dx, ey - r * 0.55 + look_dy, ex + r * 0.05 + look_dx, ey + r * 0.05 + look_dy), fill=(255, 255, 255, 255))
        d.ellipse((ex + r * 0.12 + look_dx, ey + r * 0.15 + look_dy, ex + r * 0.42 + look_dx, ey + r * 0.45 + look_dy), fill=(255, 255, 255, 225))

    specs = [
        "sad", "angry", "confused", "curious", "crying",
        "laughing", "determined", "exhausted", "embarrassed", "excited",
    ]
    lx, rx, ey = 205, 307, 322

    for name in specs:
        im = base.copy()
        d = ImageDraw.Draw(im)

        if name == "sad":
            draw_std_eye(d, lx, ey + 4, 21, 0, 4)
            draw_std_eye(d, rx, ey + 4, 21, 0, 4)
            d.line((lx - 18, ey - 20, lx + 14, ey - 30), fill=EYE_DARK, width=6)
            d.line((rx + 18, ey - 20, rx - 14, ey - 30), fill=EYE_DARK, width=6)
            d.arc((240, 352, 272, 372), start=200, end=340, fill=EYE_DARK, width=6)

        elif name == "angry":
            draw_std_eye(d, lx, ey + 2, 21)
            draw_std_eye(d, rx, ey + 2, 21)
            # Slanted brow cut
            d.polygon([(lx - 26, ey - 26), (lx + 24, ey - 10), (lx + 24, ey - 26)], fill=face_fill)
            d.polygon([(rx + 26, ey - 26), (rx - 24, ey - 10), (rx - 24, ey - 26)], fill=face_fill)
            d.line((lx - 22, ey - 24, lx + 20, ey - 10), fill=EYE_DARK, width=7)
            d.line((rx + 22, ey - 24, rx - 20, ey - 10), fill=EYE_DARK, width=7)
            d.arc((242, 354, 270, 370), start=195, end=345, fill=EYE_DARK, width=6)

        elif name == "confused":
            draw_std_eye(d, lx, ey + 4, 19)
            draw_std_eye(d, rx, ey - 2, 23)
            d.line((lx - 18, ey - 22, lx + 16, ey - 22), fill=EYE_DARK, width=6)
            d.arc((rx - 18, ey - 38, rx + 18, ey - 20), start=190, end=350, fill=EYE_DARK, width=6)
            d.line((242, 360, 252, 354, 262, 362, 272, 355), fill=EYE_DARK, width=5)

        elif name == "curious":
            draw_std_eye(d, lx, ey, 23, 6, -4)
            draw_std_eye(d, rx, ey, 24, 6, -4)
            d.arc((rx - 18, ey - 38, rx + 18, ey - 22), start=190, end=350, fill=EYE_DARK, width=5)
            d.ellipse((249, 352, 263, 366), fill=(224, 128, 146, 255), outline=EYE_DARK, width=4)

        elif name == "crying":
            # Tightly shut >< eyes with cute streaming cyan tears
            d.line((lx - 18, ey - 10, lx + 12, ey), fill=EYE_DARK, width=7)
            d.line((lx - 18, ey + 10, lx + 12, ey), fill=EYE_DARK, width=7)
            d.line((rx + 18, ey - 10, rx - 12, ey), fill=EYE_DARK, width=7)
            d.line((rx + 18, ey + 10, rx - 12, ey), fill=EYE_DARK, width=7)
            for tx in (lx - 8, rx + 8):
                d.rounded_rectangle((tx - 8, ey + 8, tx + 8, ey + 52), radius=8, fill=(142, 218, 244, 225), outline=EYE_DARK, width=3)
            d.ellipse((238, 348, 274, 372), fill=(116, 76, 98, 255), outline=EYE_DARK, width=5)

        elif name == "laughing":
            d.arc((lx - 22, ey - 14, lx + 22, ey + 18), start=190, end=350, fill=EYE_DARK, width=8)
            d.arc((rx - 22, ey - 14, rx + 22, ey + 18), start=190, end=350, fill=EYE_DARK, width=8)
            d.chord((232, 336, 280, 374), start=0, end=180, fill=(112, 74, 96, 255), outline=EYE_DARK, width=5)
            d.chord((240, 354, 272, 372), start=0, end=180, fill=(241, 148, 168, 255))

        elif name == "determined":
            draw_std_eye(d, lx, ey, 22)
            draw_std_eye(d, rx, ey, 22)
            d.line((lx - 20, ey - 24, lx + 18, ey - 14), fill=EYE_DARK, width=6)
            d.line((rx + 20, ey - 24, rx - 18, ey - 14), fill=EYE_DARK, width=6)
            d.arc((240, 344, 272, 362), start=10, end=170, fill=EYE_DARK, width=6)

        elif name == "exhausted":
            d.line((lx - 20, ey + 4, lx + 20, ey + 4), fill=EYE_DARK, width=7)
            d.line((rx - 20, ey + 4, rx + 20, ey + 4), fill=EYE_DARK, width=7)
            d.line((lx - 18, ey - 14, lx + 16, ey - 20), fill=EYE_DARK, width=5)
            d.line((rx + 18, ey - 14, rx - 16, ey - 20), fill=EYE_DARK, width=5)
            d.ellipse((247, 350, 265, 368), fill=(180, 128, 144, 255), outline=EYE_DARK, width=4)
            # Sweat drop
            d.polygon([(332, 274), (324, 294), (340, 294)], fill=(154, 224, 246, 255), outline=EYE_DARK)
            d.ellipse((324, 288, 340, 304), fill=(154, 224, 246, 255), outline=EYE_DARK, width=3)

        elif name == "embarrassed":
            draw_std_eye(d, lx, ey + 2, 20, 6, 2)
            draw_std_eye(d, rx, ey + 2, 20, 6, 2)
            # Extra rosy blush + hash lines
            d.ellipse((158, 330, 206, 356), fill=(244, 142, 166, 230))
            d.ellipse((306, 330, 354, 356), fill=(244, 142, 166, 230))
            d.line((244, 356, 252, 352, 260, 356, 268, 352), fill=EYE_DARK, width=5)

        elif name == "excited":
            draw_std_eye(d, lx, ey, 24)
            draw_std_eye(d, rx, ey, 24)
            # Starry sparkle inside eyes
            for ex in (lx, rx):
                d.polygon([(ex, ey - 10), (ex + 4, ey - 3), (ex + 10, ey), (ex + 4, ey + 3),
                           (ex, ey + 10), (ex - 4, ey + 3), (ex - 10, ey), (ex - 4, ey - 3)], fill=(255, 236, 140, 255))
            d.chord((234, 340, 278, 372), start=0, end=180, fill=(241, 148, 168, 255), outline=EYE_DARK, width=5)

        im.save(out_e / f"char_poci_expression_{name}.png")
        im.save(src_e / f"char_poci_expression_{name}.png")


def build_poci_skins() -> None:
    print("Building 11 Poci skins via palette & motif mapping...")
    out_s = OUT_POCI / "skins"
    src_s = SRC_POCI / "skins"
    out_s.mkdir(parents=True, exist_ok=True)
    src_s.mkdir(parents=True, exist_ok=True)

    classic = Image.open(out_s / "char_poci_skin_classic.png").convert("RGBA")
    w, h = classic.size
    raw0 = classic.tobytes()

    # Map classic warm cream cloth (#F5F2E8 / #D5D5DF) while preserving #39354F outlines, #C5C8D8 face, #F1A5B6 blush
    skin_palettes: Dict[str, Tuple[Tuple[int, int, int], Tuple[int, int, int]]] = {
        "moonlight": ((214, 232, 252), (166, 188, 224)),
        "pastel": ((248, 222, 238), (218, 184, 212)),
        "batik": ((228, 198, 152), (176, 136, 94)),
        "sakura": ((252, 216, 226), (226, 174, 194)),
        "golden": ((252, 232, 162), (218, 184, 96)),
        "shadow": ((96, 90, 124), (68, 62, 92)),
        "pumpkin": ((248, 178, 112), (212, 132, 74)),
        "cloud": ((240, 250, 255), (200, 226, 244)),
        "galaxy": ((124, 108, 184), (86, 72, 142)),
        "cyber": ((118, 236, 228), (74, 186, 192)),
        "bamboo": ((206, 236, 186), (154, 196, 136)),
    }

    for sname, (hi_col, sh_col) in skin_palettes.items():
        buf = bytearray(raw0)
        for idx in range(w * h):
            off = idx * 4
            a = buf[off + 3]
            if a < 10:
                continue
            r, g, b = buf[off], buf[off + 1], buf[off + 2]
            # Preserve dark outlines/eyes (< 90 lum) & rosy pink blush (r > b + 20 & r > 200)
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            if lum < 95 or (r > b + 22 and r > 185 and g < 185):
                continue
            # Detect face oval region (cool grey-blue ~ (197, 200, 216) in center-upper area)
            y = idx // w
            x = idx % w
            in_face_box = (w * 0.30 < x < w * 0.70) and (h * 0.24 < y < h * 0.56)
            if in_face_box and b >= r - 2 and lum < 224:
                continue
            # Cloth pixel: map brightness t in [0.65..1.0] to shadow..highlight
            t = max(0.0, min(1.0, (lum - 185.0) / 65.0))
            nr = int(round(sh_col[0] + (hi_col[0] - sh_col[0]) * t))
            ng = int(round(sh_col[1] + (hi_col[1] - sh_col[1]) * t))
            nb = int(round(sh_col[2] + (hi_col[2] - sh_col[2]) * t))
            buf[off], buf[off + 1], buf[off + 2] = nr, ng, nb

        skin_im = Image.frombytes("RGBA", (w, h), bytes(buf))
        # Subtle motif accents on torso for patterned skins
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        if sname == "galaxy":
            for sx, sy in [(w * 0.46, h * 0.62), (w * 0.54, h * 0.68), (w * 0.48, h * 0.74)]:
                od.ellipse((sx - 3, sy - 3, sx + 3, sy + 3), fill=(255, 244, 180, 220))
        elif sname == "sakura":
            for sx, sy in [(w * 0.46, h * 0.63), (w * 0.54, h * 0.71)]:
                od.ellipse((sx - 5, sy - 4, sx + 5, sy + 4), fill=(255, 168, 196, 200))
        elif sname == "batik":
            for sx, sy in [(w * 0.47, h * 0.62), (w * 0.53, h * 0.68), (w * 0.48, h * 0.74)]:
                od.ellipse((sx - 6, sy - 6, sx + 6, sy + 6), outline=(128, 86, 52, 180), width=2)
        elif sname == "cyber":
            od.line((w * 0.43, h * 0.64, w * 0.57, h * 0.64), fill=(240, 255, 255, 200), width=2)
            od.line((w * 0.45, h * 0.72, w * 0.55, h * 0.72), fill=(240, 255, 255, 200), width=2)
        skin_im = Image.alpha_composite(skin_im, Image.composite(ov, Image.new("RGBA", (w, h), (0, 0, 0, 0)), skin_im.getchannel("A")))
        skin_im.save(out_s / f"char_poci_skin_{sname}.png")
        skin_im.save(src_s / f"char_poci_skin_{sname}.png")


def build_poci_animations() -> None:
    print("Building 8 missing Poci animations...")
    out_a = OUT_POCI / "animations"
    src_a = SRC_POCI / "animations"

    def load_src_frame(name: str) -> Image.Image:
        p = src_a / f"char_poci_{name}.png"
        im = Image.open(p).convert("RGBA")
        bb = im.getbbox()
        return im.crop(bb) if bb else im

    idle1 = load_src_frame("idle_01")
    hop3 = load_src_frame("hop_03")
    ant2 = load_src_frame("jump_anticipation_02")
    rise2 = load_src_frame("jump_rise_02")
    apex1 = load_src_frame("jump_apex_01")
    fall2 = load_src_frame("fall_02")
    land2 = load_src_frame("land_02")
    vic4 = load_src_frame("victory_04")
    vic8 = load_src_frame("victory_08")

    S = (512, 512)
    R = (256, 256)
    base_scale = 0.96  # Poci _source frames are already scaled ~512px

    # 1. Double Jump (6f) - tucked spirit spin flip + cyan ring
    dj_frames: List[Image.Image] = []
    for i in range(6):
        t = i / 5.0
        f = transform_sprite_anchored(
            rise2, S,
            scale_x=0.95, scale_y=1.05,
            angle_deg=360.0 * t,
            dy=-45 * math.sin(t * math.pi),
            target_height_ratio=0.68,
        )
        f = add_glow_aura(f, (166, 237, 226), 0.35, 10)
        dj_frames.append(f)
    save_anim_sequence(dj_frames, out_a, src_a, "char_poci_double_jump", R)

    # 2. Charged Jump (8f) - glowing crouch charge -> spring launch
    cj_frames: List[Image.Image] = []
    for i in range(8):
        t = i / 7.0
        if i < 5:
            p = i / 4.0
            f = transform_sprite_anchored(
                ant2, S,
                scale_x=1.06 + 0.10 * p,
                scale_y=0.92 - 0.12 * p,
                dx=math.sin(i * 4.0) * 4,
                target_height_ratio=0.64,
                tint_rgb=(166, 237, 226),
                tint_strength=0.25 * p,
            )
            f = add_glow_aura(f, (166, 237, 226), 0.25 + 0.45 * p, 14)
        else:
            p = (i - 4) / 3.0
            f = transform_sprite_anchored(
                rise2, S,
                scale_x=0.88, scale_y=1.16,
                dy=-65 * p,
                target_height_ratio=0.72,
            )
            f = add_glow_aura(f, (166, 237, 226), 0.50, 12)
        cj_frames.append(f)
    save_anim_sequence(cj_frames, out_a, src_a, "char_poci_charged_jump", R)

    # 3. Ghost Dash (6f) - forward dash + translucent cyan afterimages
    gd_frames: List[Image.Image] = []
    for i in range(6):
        t = i / 5.0
        main_f = transform_sprite_anchored(
            hop3, S,
            scale_x=1.14, scale_y=0.88,
            angle_deg=24.0,
            dx=26,
            dy=-24,
            target_height_ratio=0.66,
            tint_rgb=(166, 237, 226),
            tint_strength=0.22,
        )
        trail = transform_sprite_anchored(
            hop3, S,
            scale_x=1.10, scale_y=0.90,
            angle_deg=20.0,
            dx=-28,
            dy=-24,
            target_height_ratio=0.66,
            alpha_mul=0.38,
            tint_rgb=(166, 237, 226),
            tint_strength=0.65,
        )
        trail.alpha_composite(add_glow_aura(main_f, (166, 237, 226), 0.38, 10))
        gd_frames.append(trail)
    save_anim_sequence(gd_frames, out_a, src_a, "char_poci_ghost_dash", R)

    # 4. Ground Slam (6f)
    gs_frames: List[Image.Image] = []
    for i in range(6):
        if i < 2:
            f = transform_sprite_anchored(fall2, S, scale_x=0.92, scale_y=1.12, dy=-40 * (1 - i), target_height_ratio=0.68)
        else:
            p = (i - 2) / 3.0
            f = transform_sprite_anchored(land2, S, scale_x=1.22 - 0.16 * p, scale_y=0.78 + 0.16 * p, target_height_ratio=0.64)
            f = add_dust_puff(f, p, (166, 237, 226), y_frac=0.90)
        gs_frames.append(f)
    save_anim_sequence(gs_frames, out_a, src_a, "char_poci_ground_slam", R)

    # 5. Spirit Phase (8f)
    sp_frames: List[Image.Image] = []
    for i in range(8):
        ph = i / 8.0 * 2 * math.pi
        f = transform_sprite_anchored(
            idle1, S,
            dy=-14 + math.sin(ph) * 8,
            target_height_ratio=0.68,
            alpha_mul=0.62 + 0.14 * math.sin(ph),
            tint_rgb=(166, 237, 226),
            tint_strength=0.45,
        )
        sp_frames.append(add_glow_aura(f, (166, 237, 226), 0.45, 14))
    save_anim_sequence(sp_frames, out_a, src_a, "char_poci_spirit_phase", R)

    # 6. Interact (6f)
    int_frames: List[Image.Image] = []
    for i in range(6):
        ph = i / 5.0 * math.pi
        f = transform_sprite_anchored(
            idle1, S,
            scale_x=1.0 - 0.04 * math.sin(ph),
            scale_y=1.0 + 0.04 * math.sin(ph),
            angle_deg=8.0 * math.sin(ph),
            dy=-10 * math.sin(ph),
            target_height_ratio=0.68,
        )
        int_frames.append(f)
    save_anim_sequence(int_frames, out_a, src_a, "char_poci_interact", R)

    # 7. Celebrate (12f)
    cel_frames: List[Image.Image] = []
    for i in range(12):
        ph = i / 12.0 * 4 * math.pi
        p_src = vic4 if i % 4 < 2 else vic8
        f = transform_sprite_anchored(
            p_src, S,
            scale_x=1.0 + 0.05 * math.cos(ph),
            scale_y=1.0 - 0.05 * math.cos(ph),
            angle_deg=math.sin(ph) * 8.0,
            dy=-28 * abs(math.sin(ph * 0.5)),
            target_height_ratio=0.70,
        )
        # Cute golden-cyan confetti sparkles
        ov = Image.new("RGBA", S, (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for k in range(4):
            sx = 120 + k * 90 + math.sin(ph + k) * 18
            sy = 90 + ((i * 28 + k * 60) % 240)
            col = [(244, 201, 93, 240), (166, 237, 226, 240), (241, 165, 182, 240), (255, 255, 255, 240)][k]
            od.ellipse((sx - 6, sy - 6, sx + 6, sy + 6), fill=col, outline=OUTLINE, width=2)
        f.alpha_composite(ov)
        cel_frames.append(f)
    save_anim_sequence(cel_frames, out_a, src_a, "char_poci_celebrate", R)

    # 8. Portal Enter (8f)
    pe_frames: List[Image.Image] = []
    for i in range(8):
        t = i / 7.0
        f = transform_sprite_anchored(
            apex1, S,
            scale_x=max(0.15, 1.0 - 0.85 * t),
            scale_y=max(0.15, 1.0 - 0.70 * t),
            angle_deg=180 * t,
            dy=-45 - 60 * t,
            target_height_ratio=0.68,
            alpha_mul=max(0.0, 1.0 - t ** 1.4),
            tint_rgb=(166, 237, 226),
            tint_strength=0.6 * t,
        )
        f = add_glow_aura(f, (166, 237, 226), 0.45 * (1 - 0.5 * t), 12)
        pe_frames.append(f)
    save_anim_sequence(pe_frames, out_a, src_a, "char_poci_portal_enter", R)


if __name__ == "__main__":
    build_poci_concepts()
    build_poci_expressions()
    build_poci_skins()
    build_poci_animations()
    print("Done building all missing Poci assets!")
