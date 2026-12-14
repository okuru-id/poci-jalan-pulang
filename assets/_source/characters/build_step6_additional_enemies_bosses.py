#!/usr/bin/env python3
"""
Step 6: Builds all 9 Additional P2 Enemies (ASSET_LIST.md Section 5.5) and
all 4 Additional P2 Bosses (ASSET_LIST.md Section 6.2) with concepts, portraits,
telegraphs, 3 attack patterns per boss, phase transitions, defeat animations,
unique VFX, and arena decorations in the Hand-Drawn Chibi 2D art style.
"""

import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path("/home/kurob/code/games/poci-jalan-pulang/assets")
sys.path.insert(0, str(ROOT / "_source"))
sys.path.insert(0, str(ROOT / "_source/characters"))
from sprite_pipeline import pack_spritesheet, place_on_canvas
from anim_helpers import add_dizzy_stars, add_glow_aura, transform_sprite_anchored

OUT_ENEMIES = ROOT / "characters/enemies"
SRC_ENEMIES = ROOT / "_source/characters/enemies"
OUT_BOSSES = ROOT / "characters/bosses"
SRC_BOSSES = ROOT / "_source/characters/bosses"

OUTLINE = (57, 53, 79, 255)
EYE_DARK = (41, 38, 60, 255)
CYAN = (166, 237, 226, 255)
LAVENDER = (186, 164, 235, 255)
GOLD = (244, 206, 133, 255)
PINK = (241, 165, 182, 235)
CREAM = (247, 244, 238, 255)


def draw_chibi_eyes(d: ImageDraw.ImageDraw, lx: int, rx: int, cy: int, r: int = 20, glow_eyes: tuple[int, int, int, int] | None = None) -> None:
    for ex in (lx, rx):
        if glow_eyes:
            d.ellipse((ex - r, cy - r, ex + r, cy + r), fill=glow_eyes, outline=OUTLINE, width=6)
            d.ellipse((ex - r // 2, cy - r // 2, ex + 2, cy + 2), fill=CREAM)
        else:
            d.ellipse((ex - r, cy - r - 2, ex + r, cy + r + 2), fill=EYE_DARK)
            d.ellipse((ex - int(r * 0.55), cy - int(r * 0.55), ex + 2, cy + 2), fill=(255, 255, 255, 255))
            d.ellipse((ex + 3, cy + 4, ex + int(r * 0.48), cy + int(r * 0.48)), fill=(255, 255, 255, 220))


def save_seq(frames: list[Image.Image], out_dir: Path, src_dir: Path, prefix: str, rt_size: tuple[int, int]) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    src_dir.mkdir(parents=True, exist_ok=True)
    rt_frames = []
    for idx, fr in enumerate(frames, 1):
        rt = fr.resize(rt_size, Image.Resampling.LANCZOS) if fr.size != rt_size else fr
        rt.save(out_dir / f"{prefix}_{idx:02d}.png", compress_level=6)
        rt_frames.append(rt)
    sheet_rt = pack_spritesheet(rt_frames)
    sheet_rt.save(out_dir / f"{prefix}_sheet.png", compress_level=6)
    pack_spritesheet(frames).save(src_dir / f"{prefix}_sheet.png", compress_level=6)


# ==============================================================================
# SECTION 5.5: 9 ADDITIONAL P2 ENEMIES (512x512 master -> 256x256 runtime)
# ==============================================================================
def make_enemy_master(slug: str, is_side: bool = False) -> Image.Image:
    S = 512
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ox = 18 if is_side else 0

    if slug == "kelelawar_arwah":
        # Cute plum-lavender chibi spirit bat
        for side_s in (-1, 1):
            pts = [(256 + side_s * 50, 240), (256 + side_s * 205, 165), (256 + side_s * 175, 295), (256 + side_s * 95, 280)]
            d.polygon(pts, fill=(108, 86, 156, 255), outline=OUTLINE)
            d.line(pts + [pts[0]], fill=OUTLINE, width=10)
        for ex in (196, 316):
            d.polygon([(ex - 26, 184), (ex, 106), (ex + 26, 184)], fill=(128, 104, 178, 255), outline=OUTLINE)
            d.polygon([(ex - 12, 176), (ex, 128), (ex + 12, 176)], fill=CYAN)
        d.ellipse((172, 166, 340, 336), fill=(134, 112, 188, 255), outline=OUTLINE, width=11)
        draw_chibi_eyes(d, 220 + ox, 292 + ox, 248, 22, CYAN)
    elif slug == "api_biru":
        # Adorable floating cyan-blue flame spirit
        gl = Image.new("RGBA", (S, S), (166, 237, 226, 0))
        ImageDraw.Draw(gl).ellipse((96, 96, 416, 426), fill=(96, 206, 238, 110))
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(24)))
        d = ImageDraw.Draw(im)
        pts = [(256, 78), (356, 228), (336, 368), (256, 416), (176, 368), (156, 228)]
        d.polygon(pts, fill=(96, 198, 232, 255))
        d.line(pts + [pts[0]], fill=OUTLINE, width=11)
        d.polygon([(256, 146), (318, 250), (256, 376), (194, 250)], fill=CYAN)
        draw_chibi_eyes(d, 222 + ox, 290 + ox, 286, 21)
    elif slug == "jamur_hidup":
        # Plump bioluminescent Hutan Bambu mushroom critter
        d.rounded_rectangle((192, 266, 320, 428), radius=48, fill=CREAM, outline=OUTLINE, width=11)
        d.chord((104, 122, 408, 346), start=180, end=360, fill=(88, 176, 158, 255), outline=OUTLINE, width=11)
        for sx, sy, sr in [(184, 178, 24), (256, 154, 28), (328, 182, 22)]:
            d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=CYAN)
        draw_chibi_eyes(d, 226 + ox, 286 + ox, 336, 18)
        d.ellipse((200 + ox, 354, 224 + ox, 370), fill=PINK)
        d.ellipse((288 + ox, 354, 312 + ox, 370), fill=PINK)
    elif slug == "boneka_bambu":
        # Woven-bamboo chibi spirit doll
        d.rounded_rectangle((196, 272, 316, 430), radius=28, fill=(134, 172, 118, 255), outline=OUTLINE, width=11)
        d.line([(198, 344), (314, 344)], fill=GOLD, width=12)
        d.rounded_rectangle((164, 124, 348, 288), radius=46, fill=(158, 194, 138, 255), outline=OUTLINE, width=11)
        draw_chibi_eyes(d, 218 + ox, 294 + ox, 212, 20, GOLD)
    elif slug == "patung_candi":
        # Chibi mossy sandstone candi mini-golem
        d.rounded_rectangle((176, 274, 336, 434), radius=26, fill=(136, 108, 88, 255), outline=OUTLINE, width=11)
        d.rounded_rectangle((156, 126, 356, 294), radius=34, fill=(158, 126, 98, 255), outline=OUTLINE, width=11)
        d.ellipse((166, 114, 264, 166), fill=(76, 136, 112, 255), outline=OUTLINE, width=8)
        d.polygon([(256, 148), (274, 174), (256, 200), (238, 174)], fill=CYAN, outline=OUTLINE)
        draw_chibi_eyes(d, 214 + ox, 298 + ox, 232, 18, GOLD)
    elif slug == "wewe_gombel":
        # Whimsical cute floating shawl spirit with warm lantern charm (friendly spooky!)
        pts = [(256, 106), (372, 236), (348, 424), (256, 396), (164, 424), (140, 236)]
        d.polygon(pts, fill=(112, 86, 138, 255))
        d.line(pts + [pts[0]], fill=OUTLINE, width=11)
        d.ellipse((176, 134, 336, 286), fill=(198, 196, 216, 255), outline=OUTLINE, width=10)
        d.chord((168, 120, 344, 236), start=180, end=360, fill=(68, 56, 94, 255), outline=OUTLINE, width=10)
        draw_chibi_eyes(d, 222 + ox, 290 + ox, 220, 20)
        d.ellipse((236, 318, 276, 362), fill=GOLD, outline=OUTLINE, width=8)
    elif slug == "leak_fantasy":
        # Stylized cute chibi Balinese-inspired mystical mask spirit with golden crown & spirit mane
        for k in range(8):
            ang = k * math.pi / 4
            mx, my = 256 + math.cos(ang) * 118, 248 + math.sin(ang) * 118
            d.ellipse((mx - 46, my - 46, mx + 46, my + 46), fill=LAVENDER, outline=OUTLINE, width=8)
        d.ellipse((166, 158, 346, 338), fill=(216, 114, 124, 255), outline=OUTLINE, width=11)
        crown = [(186, 172), (196, 96), (256, 134), (316, 96), (326, 172)]
        d.polygon(crown, fill=GOLD)
        d.line(crown + [crown[0]], fill=OUTLINE, width=10)
        draw_chibi_eyes(d, 218 + ox, 294 + ox, 246, 22, GOLD)
    elif slug == "spirit_guardian":
        # Celestial chibi sentinel wisp with twin floating shield orbs
        d.polygon([(256, 118), (344, 256), (296, 422), (216, 422), (168, 256)], fill=(116, 168, 208, 255), outline=OUTLINE)
        d.ellipse((182, 136, 330, 278), fill=CREAM, outline=OUTLINE, width=11)
        draw_chibi_eyes(d, 224 + ox, 288 + ox, 212, 19, CYAN)
        for sx in (118, 394):
            d.ellipse((sx - 26, 256, sx + 26, 312), fill=GOLD, outline=OUTLINE, width=8)
    else:  # corrupted_lantern
        # Mischievous possessed purple-flame lantern mimic
        d.polygon([(164, 162), (256, 102), (348, 162)], fill=(68, 62, 96, 255), outline=OUTLINE)
        d.rounded_rectangle((176, 158, 336, 356), radius=34, fill=(142, 104, 198, 255), outline=OUTLINE, width=11)
        d.rounded_rectangle((188, 350, 324, 392), radius=12, fill=(68, 62, 96, 255), outline=OUTLINE, width=10)
        draw_chibi_eyes(d, 220 + ox, 292 + ox, 252, 21, GOLD)

    return im


def build_additional_enemies() -> None:
    slugs = [
        "kelelawar_arwah", "api_biru", "jamur_hidup", "boneka_bambu",
        "patung_candi", "wewe_gombel", "leak_fantasy", "spirit_guardian", "corrupted_lantern",
    ]
    S = (512, 512)
    R = (256, 256)
    for slug in slugs:
        out_d = OUT_ENEMIES / slug
        src_d = SRC_ENEMIES / slug
        out_d.mkdir(parents=True, exist_ok=True)
        src_d.mkdir(parents=True, exist_ok=True)

        front = make_enemy_master(slug, is_side=False)
        side = make_enemy_master(slug, is_side=True)
        combo = Image.new("RGBA", (1024, 512), (0, 0, 0, 0))
        combo.alpha_composite(front, (0, 0))
        combo.alpha_composite(side, (512, 0))
        combo.save(out_d / f"enemy_{slug}_concept.png", compress_level=6)
        combo.save(src_d / f"enemy_{slug}_concept.png", compress_level=6)
        front.save(out_d / f"enemy_{slug}_concept_front.png", compress_level=6)
        side.save(out_d / f"enemy_{slug}_concept_side.png", compress_level=6)

        # Idle (6f), Move (6f), Attack (6f), Hurt (4f), Death (6f)
        idle_f = [
            transform_sprite_anchored(side, S, scale_x=1 + 0.03 * math.sin(i * math.pi / 3), scale_y=1 - 0.03 * math.sin(i * math.pi / 3), dy=-10 * abs(math.sin(i * math.pi / 3)))
            for i in range(6)
        ]
        move_f = [
            transform_sprite_anchored(side, S, angle_deg=6 * math.sin(i * math.pi / 3), dx=10 * math.sin(i * math.pi / 3), dy=-14 * abs(math.cos(i * math.pi / 3)))
            for i in range(6)
        ]
        atk_f = [
            add_glow_aura(transform_sprite_anchored(side, S, scale_x=1.08 if i in (2, 3) else 0.95, angle_deg=12 if i in (2, 3) else -8, dx=22 if i in (2, 3) else -10), (166, 237, 226), 0.22 if i in (2, 3) else 0.0, 8)
            for i in range(6)
        ]
        hurt_f = [
            transform_sprite_anchored(side, S, angle_deg=-12 + i * 3, dx=-14 + i * 4, tint_rgb=(255, 190, 190), tint_strength=0.45 * (1 - i / 4))
            for i in range(4)
        ]
        death_f = [
            transform_sprite_anchored(side, S, scale_x=1 + 0.08 * (i / 5), scale_y=max(0.25, 1 - 0.65 * (i / 5)), dy=20 * (i / 5), alpha_mul=max(0.08, 1 - i / 5.4))
            for i in range(6)
        ]

        save_seq(idle_f, out_d, src_d, f"enemy_{slug}_idle", R)
        save_seq(move_f, out_d, src_d, f"enemy_{slug}_move", R)
        save_seq(atk_f, out_d, src_d, f"enemy_{slug}_attack", R)
        save_seq(hurt_f, out_d, src_d, f"enemy_{slug}_hurt", R)
        save_seq(death_f, out_d, src_d, f"enemy_{slug}_death", R)

    print("Built all 9 Additional P2 Enemies.")


# ==============================================================================
# SECTION 6.2: 4 ADDITIONAL P2 BOSSES (512x512 runtime + portrait + 3 attacks)
# ==============================================================================
def make_boss_master(slug: str, is_side: bool = False) -> Image.Image:
    S = 768
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ox = 26 if is_side else 0

    if slug == "penjaga_hutan_bambu":
        # Elder Mystical Bamboo Forest Guardian with glowing emerald-cyan antlers & bamboo armor
        for side_s in (-1, 1):
            d.line([(384 + side_s * 68, 220), (384 + side_s * 170, 96), (384 + side_s * 220, 148)], fill=CYAN, width=22)
        d.rounded_rectangle((226, 370, 542, 660), radius=76, fill=(84, 134, 102, 255), outline=OUTLINE, width=14)
        for bx in (276, 384, 492):
            d.rounded_rectangle((bx - 28, 396, bx + 28, 636), radius=14, fill=(142, 184, 126, 255), outline=OUTLINE, width=10)
        d.ellipse((232, 180, 536, 430), fill=(116, 166, 124, 255), outline=OUTLINE, width=14)
        draw_chibi_eyes(d, 324 + ox, 444 + ox, 312, 30, CYAN)
    elif slug == "ratu_kuntilanak":
        # Regal Chibi Ghost Queen reusing Kuntilanak base + golden jasmine crown & royal lavender aura
        k_base = Image.open(ROOT / "characters/enemies/kuntilanak/enemy_kuntilanak_concept_side.png" if is_side else ROOT / "characters/enemies/kuntilanak/enemy_kuntilanak_concept_front.png").convert("RGBA")
        kc, _ = place_on_canvas(k_base.crop(k_base.getbbox()), (S, S), 0.78, "bottom_center", 0.06)
        im.alpha_composite(add_glow_aura(kc, (186, 164, 235), 0.25, 14))
        d = ImageDraw.Draw(im)
        crown = [(296, 176), (312, 98), (384, 138), (456, 98), (472, 176)]
        d.polygon(crown, fill=GOLD)
        d.line(crown + [crown[0]], fill=OUTLINE, width=11)
        d.ellipse((368, 124, 400, 156), fill=CYAN, outline=OUTLINE, width=6)
    elif slug == "penjaga_candi_boss":
        # Colossal Chibi Ancient Candi Stone Guardian with golden stupa crown & floating rune hands
        d.rounded_rectangle((204, 340, 564, 666), radius=64, fill=(138, 108, 86, 255), outline=OUTLINE, width=14)
        d.ellipse((324, 440, 444, 560), fill=GOLD, outline=OUTLINE, width=11)
        d.rounded_rectangle((216, 168, 552, 386), radius=56, fill=(164, 132, 102, 255), outline=OUTLINE, width=14)
        stupa = [(276, 178), (330, 104), (384, 68), (438, 104), (492, 178)]
        d.polygon(stupa, fill=GOLD)
        d.line(stupa + [stupa[0]], fill=OUTLINE, width=12)
        draw_chibi_eyes(d, 318 + ox, 450 + ox, 286, 28, CYAN)
        for hx in (124, 644):
            d.rounded_rectangle((hx - 48, 396, hx + 48, 512), radius=28, fill=(154, 122, 94, 255), outline=OUTLINE, width=12)
    else:  # raja_arwah
        # Celestial Sovereign of Alam Arwah with aurora cloak, golden spirit halo & twin soul lanterns
        d.ellipse((236, 56, 532, 126), outline=GOLD, width=16)
        cloak = [(384, 152), (576, 360), (532, 668), (384, 624), (236, 668), (192, 360)]
        d.polygon(cloak, fill=(84, 96, 168, 255))
        d.line(cloak + [cloak[0]], fill=OUTLINE, width=14)
        d.ellipse((254, 162, 514, 398), fill=CREAM, outline=OUTLINE, width=14)
        draw_chibi_eyes(d, 330 + ox, 438 + ox, 286, 30, CYAN)
        for lx in (132, 636):
            d.ellipse((lx - 34, 276, lx + 34, 364), fill=CYAN, outline=OUTLINE, width=10)

    return im


def build_additional_bosses() -> None:
    boss_specs = [
        ("penjaga_hutan_bambu", (166, 237, 226)),
        ("ratu_kuntilanak", (186, 164, 235)),
        ("penjaga_candi_boss", (244, 206, 133)),
        ("raja_arwah", (166, 237, 226)),
    ]
    S = (512, 512)
    R = (512, 512)
    for slug, aura_rgb in boss_specs:
        out_d = OUT_BOSSES / slug
        src_d = SRC_BOSSES / slug
        out_d.mkdir(parents=True, exist_ok=True)
        src_d.mkdir(parents=True, exist_ok=True)

        front = make_boss_master(slug, False).resize(S, Image.Resampling.LANCZOS)
        side = make_boss_master(slug, True).resize(S, Image.Resampling.LANCZOS)
        combo = Image.new("RGBA", (1024, 512), (0, 0, 0, 0))
        combo.alpha_composite(front, (0, 0))
        combo.alpha_composite(side, (512, 0))
        combo.save(out_d / f"boss_{slug}_concept.png", compress_level=6)
        combo.save(src_d / f"boss_{slug}_concept.png", compress_level=6)

        # Portrait (512x512)
        port = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
        ImageDraw.Draw(port).ellipse((36, 36, 476, 476), fill=(34, 38, 68, 245), outline=(*aura_rgb, 255), width=10)
        port.alpha_composite(front)
        port.save(out_d / f"boss_{slug}_portrait.png", compress_level=6)
        port.save(src_d / f"boss_{slug}_portrait.png", compress_level=6)

        # Unique VFX & Arena decoration
        vfx = Image.new("RGBA", (256, 256), (*aura_rgb, 0))
        vd = ImageDraw.Draw(vfx)
        vd.ellipse((24, 24, 232, 232), outline=(*aura_rgb, 235), width=12)
        vd.polygon([(128, 44), (186, 128), (128, 212), (70, 128)], fill=(*aura_rgb, 185), outline=OUTLINE)
        vfx.save(out_d / f"boss_{slug}_vfx.png", compress_level=6)
        vfx.save(src_d / f"boss_{slug}_vfx.png", compress_level=6)

        arena = Image.new("RGBA", (256, 384), (0, 0, 0, 0))
        ad = ImageDraw.Draw(arena)
        ad.rounded_rectangle((68, 48, 188, 364), radius=18, fill=(58, 62, 96, 255), outline=OUTLINE, width=10)
        ad.ellipse((88, 120, 168, 200), fill=(*aura_rgb, 245), outline=OUTLINE, width=8)
        arena.save(out_d / f"boss_{slug}_arena_deco.png", compress_level=6)
        arena.save(src_d / f"boss_{slug}_arena_deco.png", compress_level=6)

        # Animation set: idle(6), move(6), telegraph(4), 3 attack patterns(6 each), phase_transition(6), hurt(4), defeated(8)
        anims = {
            "idle": [add_glow_aura(transform_sprite_anchored(side, S, scale_x=1 + 0.03 * math.sin(i * math.pi / 3), scale_y=1 - 0.03 * math.sin(i * math.pi / 3), dy=-8 * abs(math.sin(i * math.pi / 3))), aura_rgb, 0.16, 10) for i in range(6)],
            "move": [transform_sprite_anchored(side, S, angle_deg=5 * math.sin(i * math.pi / 3), dx=12 * math.sin(i * math.pi / 3), dy=-12 * abs(math.cos(i * math.pi / 3))) for i in range(6)],
            "telegraph": [add_glow_aura(transform_sprite_anchored(side, S, scale_x=1.06, scale_y=0.92, angle_deg=-8 - i * 2), (242, 126, 126), 0.28 + 0.06 * i, 12) for i in range(4)],
            "attack_slam": [add_glow_aura(transform_sprite_anchored(side, S, scale_y=1.12 if i < 2 else 0.90, dy=-36 if i < 2 else 8), aura_rgb, 0.28, 12) for i in range(6)],
            "attack_wave": [add_glow_aura(transform_sprite_anchored(side, S, angle_deg=12 if i in (2, 3) else -6, dx=24 if i in (2, 3) else -8), aura_rgb, 0.30, 12) for i in range(6)],
            "attack_summon": [add_glow_aura(transform_sprite_anchored(front, S, dy=-22 * math.sin(math.pi * i / 5)), (244, 206, 133), 0.34, 14) for i in range(6)],
            "phase_transition": [add_glow_aura(transform_sprite_anchored(front, S, scale_x=1 + 0.08 * math.sin(math.pi * i / 5), scale_y=1 + 0.08 * math.sin(math.pi * i / 5), dy=-24 * math.sin(math.pi * i / 5)), (244, 206, 133), 0.40, 16) for i in range(6)],
            "hurt": [transform_sprite_anchored(side, S, angle_deg=-10 + i * 3, dx=-14 + i * 4, tint_rgb=(255, 190, 190), tint_strength=0.45 * (1 - i / 4)) for i in range(4)],
            "defeated": [add_dizzy_stars(transform_sprite_anchored(side, S, scale_y=max(0.55, 1 - 0.35 * (i / 7)), angle_deg=18 * (i / 7), dy=16 * (i / 7), alpha_mul=max(0.25, 1 - 0.55 * (i / 7))), i * 0.8) for i in range(8)],
        }
        for aname, frames in anims.items():
            save_seq(frames, out_d, src_d, f"boss_{slug}_{aname}", R)

    print("Built all 4 Additional P2 Bosses with portraits, telegraphs, and 3 attack patterns each.")


if __name__ == "__main__":
    build_additional_enemies()
    build_additional_bosses()
