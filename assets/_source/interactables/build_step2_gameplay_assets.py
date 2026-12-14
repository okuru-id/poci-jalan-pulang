#!/usr/bin/env python3
"""
Step 2: Builds all remaining Gameplay Platforms (Static + Interactive states),
Hazards (with visual warning telegraphs), Collectibles (distinct shapes, 128->64px),
Other Interactables (with required states), and VFX / Particle textures
per ASSET_LIST.md Sections 9, 10, 11, 12, and 13.
"""

import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path("/home/kurob/code/games/poci-jalan-pulang/assets")
sys.path.insert(0, str(ROOT / "_source"))
from sprite_pipeline import pack_spritesheet

PLAT_DIR = ROOT / "platforms"
SRC_PLAT = ROOT / "_source/platforms"
HAZ_DIR = ROOT / "hazards"
SRC_HAZ = ROOT / "_source/hazards"
COL_DIR = ROOT / "collectibles"
SRC_COL = ROOT / "_source/collectibles"
OBJ_DIR = ROOT / "interactables/objects"
SRC_OBJ = ROOT / "_source/interactables/objects"
CP_DIR = ROOT / "interactables/checkpoint_lantern"
PORTAL_DIR = ROOT / "interactables/exit_portal"
VFX_DIR = ROOT / "effects"
SRC_VFX = ROOT / "_source/effects"
PART_DIR = ROOT / "particles"
SRC_PART = ROOT / "_source/particles"

OUTLINE = (57, 53, 79, 255)      # #39354F
STONE_DARK = (62, 66, 94, 255)
STONE_MID = (88, 94, 128, 255)
STONE_HI = (122, 128, 162, 255)
WOOD_DARK = (74, 54, 54, 255)
WOOD_MID = (112, 82, 74, 255)
WOOD_HI = (146, 112, 96, 255)
BAMBOO_MID = (122, 156, 114, 255)
BAMBOO_HI = (158, 190, 142, 255)
MOSS_MID = (70, 126, 108, 255)
MOSS_HI = (104, 162, 138, 255)
CYAN = (166, 237, 226)
LAVENDER = (186, 164, 235)
GOLD = (244, 206, 133)
PINK = (241, 165, 182)
CORAL_WARN = (242, 126, 126)
CREAM = (247, 244, 238)


def save_pair(im: Image.Image, out_p: Path, src_p: Path, rt_size: tuple[int, int] | None = None) -> Image.Image:
    out_p.parent.mkdir(parents=True, exist_ok=True)
    src_p.parent.mkdir(parents=True, exist_ok=True)
    im.save(src_p, optimize=True)
    if rt_size and im.size != rt_size:
        rt = im.resize(rt_size, Image.Resampling.LANCZOS)
    else:
        rt = im
    rt.save(out_p, optimize=True)
    return rt


def soft_glow(size: tuple[int, int], bbox: tuple[int, int, int, int], rgb: tuple[int, int, int], alpha: int, blur: int = 16) -> Image.Image:
    gl = Image.new("RGBA", size, (*rgb, 0))
    ImageDraw.Draw(gl).ellipse(bbox, fill=(*rgb, alpha))
    return gl.filter(ImageFilter.GaussianBlur(blur))


# ==============================================================================
# SECTION 9: PLATFORMS (384x128 2x supersampled -> 192x64 runtime)
# ==============================================================================
def draw_platform_base(style: str, state: str = "default") -> Image.Image:
    W, H = 384, 128
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    alpha_mul = 0.42 if state in ("respawning", "spirit_idle") else (0.65 if state == "disappear_warn" else 1.0)
    if state in ("activated", "warning") or style in ("crystal", "spirit_phase", "floating_island"):
        g_col = CORAL_WARN if state == "warning" else (GOLD if state == "activated" else CYAN)
        im.alpha_composite(soft_glow((W, H), (24, 16, W - 24, H - 12), g_col, 95, 14))

    d = ImageDraw.Draw(im)

    if state == "broken":
        # Falling separated fragments with gap in middle
        for bx0, bx1, dy in [(28, 132, 18), (252, 356, 22)]:
            d.rounded_rectangle((bx0, 26 + dy, bx1, 86 + dy), radius=16, fill=WOOD_MID if style == "breakable" else STONE_MID, outline=OUTLINE, width=9)
        return im

    if style == "stone":
        d.rounded_rectangle((16, 20, W - 16, 98), radius=22, fill=STONE_MID, outline=OUTLINE, width=10)
        d.rounded_rectangle((32, 28, W - 32, 52), radius=10, fill=STONE_HI)
        for sx in (132, 252):
            d.line([(sx, 24), (sx, 94)], fill=STONE_DARK, width=7)
        d.ellipse((36, 14, 134, 46), fill=MOSS_MID, outline=OUTLINE, width=7)
    elif style == "floating_island":
        # Mystical tapered floating earth/stone island with cyan spirit crystal underneath
        pts = [(20, 34), (W - 20, 34), (W - 68, 92), (W // 2, 118), (68, 92)]
        d.polygon(pts, fill=STONE_DARK)
        d.line(pts + [pts[0]], fill=OUTLINE, width=10)
        d.rounded_rectangle((14, 16, W - 14, 54), radius=18, fill=MOSS_MID, outline=OUTLINE, width=9)
        d.rounded_rectangle((30, 22, W - 30, 38), radius=8, fill=MOSS_HI)
        d.polygon([(W // 2 - 18, 82), (W // 2, 114), (W // 2 + 18, 82)], fill=(*CYAN, 255), outline=OUTLINE)
    elif style == "crystal":
        pts = [(18, 44), (48, 20), (W - 48, 20), (W - 18, 44), (W - 42, 92), (42, 92)]
        d.polygon(pts, fill=(134, 198, 214, 245))
        d.polygon([(48, 26), (W - 48, 26), (W - 28, 46), (28, 46)], fill=(*CYAN, 255))
        d.line(pts + [pts[0]], fill=OUTLINE, width=10)
    elif style == "moving":
        d.rounded_rectangle((18, 24, W - 18, 92), radius=20, fill=STONE_MID, outline=OUTLINE, width=10)
        gem_col = (*GOLD, 255) if state == "activated" else (*CYAN, 220)
        # End gear-wheels & glowing center rune
        for gx in (52, W - 52):
            d.ellipse((gx - 22, 36, gx + 22, 80), fill=WOOD_HI, outline=OUTLINE, width=8)
        d.polygon([(W // 2, 34), (W // 2 + 24, 58), (W // 2, 82), (W // 2 - 24, 58)], fill=gem_col, outline=OUTLINE)
    elif style in ("falling", "breakable"):
        base_c = WOOD_MID if style == "breakable" else STONE_MID
        hi_c = WOOD_HI if style == "breakable" else STONE_HI
        if state == "warning":
            base_c = (168, 102, 98, 255)
        d.rounded_rectangle((18, 22, W - 18, 92), radius=18, fill=base_c, outline=OUTLINE, width=10)
        d.rounded_rectangle((32, 30, W - 32, 48), radius=8, fill=hi_c)
        if state in ("warning", "damaged"):
            # Crisp fracture cracks
            d.line([(120, 24), (144, 58), (128, 90)], fill=OUTLINE, width=8)
            d.line([(256, 24), (234, 60), (258, 90)], fill=OUTLINE, width=8)
    elif style == "bounce":
        # Plump glowing bounce mushroom cap pad
        squash = -10 if state == "activated" else 0
        d.rounded_rectangle((74, 68, W - 74, 108), radius=14, fill=(*CREAM, 255), outline=OUTLINE, width=9)
        cap_col = (*CYAN, 255) if state == "activated" else (*LAVENDER, 255)
        d.chord((22, 14 + squash, W - 22, 128 + squash), start=180, end=360, fill=cap_col, outline=OUTLINE, width=10)
        for sx in (98, W // 2, W - 98):
            d.ellipse((sx - 18, 30 + squash, sx + 18, 54 + squash), fill=(*CREAM, 245))
    elif style == "rotating":
        d.rounded_rectangle((22, 28, W - 22, 88), radius=16, fill=WOOD_MID, outline=OUTLINE, width=10)
        hub_col = (*GOLD, 255) if state == "activated" else STONE_HI
        d.ellipse((W // 2 - 34, 24, W // 2 + 34, 92), fill=hub_col, outline=OUTLINE, width=10)
        d.ellipse((W // 2 - 12, 46, W // 2 + 12, 70), fill=OUTLINE)
    elif style in ("disappearing", "spirit_phase"):
        fill_c = (*CYAN, 175 if state == "activated" else 95) if style == "spirit_phase" else (*LAVENDER, 220 if state == "default" else 130)
        if state == "warning":
            fill_c = (*CORAL_WARN, 185)
        d.rounded_rectangle((20, 24, W - 20, 90), radius=22, fill=fill_c, outline=OUTLINE, width=9)
        for rx in (96, W // 2, W - 96):
            d.ellipse((rx - 10, 48, rx + 10, 68), fill=(*CREAM, 220))
    elif style in ("timed", "switch"):
        ind_col = (*GOLD, 255) if state == "activated" else ((*CORAL_WARN, 255) if state == "warning" else (82, 88, 118, 255))
        d.rounded_rectangle((18, 24, W - 18, 92), radius=18, fill=STONE_DARK, outline=OUTLINE, width=10)
        for ix in (84, W // 2, W - 84):
            d.rounded_rectangle((ix - 26, 42, ix + 26, 74), radius=10, fill=ind_col, outline=OUTLINE, width=7)

    if alpha_mul < 0.99:
        r, g, b, a = im.split()
        a = a.point(lambda v: int(v * alpha_mul))
        im = Image.merge("RGBA", (r, g, b, a))
    return im


def build_platforms() -> None:
    for st in ("stone", "floating_island", "crystal"):
        im = draw_platform_base(st)
        save_pair(im, PLAT_DIR / f"platform_{st}.png", SRC_PLAT / f"platform_{st}.png", (192, 64))

    interactive_specs = {
        "moving": ["default", "activated"],
        "falling": ["default", "warning", "broken", "respawning"],
        "breakable": ["default", "warning", "damaged", "broken", "respawning"],
        "bounce": ["default", "activated"],
        "rotating": ["default", "activated"],
        "disappearing": ["default", "warning", "broken", "respawning"],
        "spirit_phase": ["spirit_idle", "activated"],
        "timed": ["default", "warning", "activated"],
        "switch": ["default", "activated"],
    }
    for kind, states in interactive_specs.items():
        rt_frames, src_frames = [], []
        for st in states:
            state_name = "default" if st == "spirit_idle" else st
            src_im = draw_platform_base(kind, st)
            rt_im = save_pair(
                src_im,
                PLAT_DIR / f"platform_{kind}_{state_name}.png",
                SRC_PLAT / f"platform_{kind}_{state_name}.png",
                (192, 64),
            )
            src_frames.append(src_im)
            rt_frames.append(rt_im)
        save_pair(
            pack_spritesheet(src_frames),
            PLAT_DIR / f"platform_{kind}_sheet.png",
            SRC_PLAT / f"platform_{kind}_sheet.png",
            pack_spritesheet(rt_frames).size,
        )
    print("Built all static & interactive platforms.")


# ==============================================================================
# SECTION 10: HAZARDS (with inactive / warning / active / cooldown telegraphs)
# ==============================================================================
def build_hazards() -> None:
    # 1. Deep water (4 looping frames, 128x64 runtime)
    dw_src, dw_rt = [], []
    for i in range(4):
        ph = i * math.pi * 0.5
        im = Image.new("RGBA", (256, 128), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        pts = [(x, 34 + int(8 * math.sin(2 * math.pi * x / 256 + ph))) for x in range(0, 260, 8)]
        d.polygon(pts + [(256, 128), (0, 128)], fill=(28, 44, 78, 235))
        d.line(pts, fill=(*CYAN, 220), width=8)
        for wx in (64, 184):
            sx = (wx + i * 16) % 220 + 18
            d.line([(sx - 18, 76), (sx + 18, 76)], fill=(120, 184, 204, 180), width=6)
        rt = save_pair(im, HAZ_DIR / f"hazard_deep_water_0{i+1}.png", SRC_HAZ / f"hazard_deep_water_0{i+1}.png", (128, 64))
        dw_src.append(im); dw_rt.append(rt)
    save_pair(pack_spritesheet(dw_src), HAZ_DIR / "hazard_deep_water_sheet.png", SRC_HAZ / "hazard_deep_water_sheet.png", pack_spritesheet(dw_rt).size)

    # Helper for 4-state hazards (128x128 runtime from 256x256)
    state_hazards = [
        "falling_rocks", "ghost_flame", "poison_mist",
        "falling_bamboo", "spiritual_laser", "corrupted_ground", "energy_barrier",
    ]
    for hz in state_hazards:
        s_frames, r_frames = [], []
        for st in ("inactive", "warning", "active", "cooldown"):
            im = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
            if st == "warning":
                im.alpha_composite(soft_glow((256, 256), (36, 36, 220, 220), CORAL_WARN, 110, 16))
            elif st == "active":
                g_rgb = CYAN if hz in ("ghost_flame", "spiritual_laser", "energy_barrier") else LAVENDER
                im.alpha_composite(soft_glow((256, 256), (24, 24, 232, 232), g_rgb, 135, 18))
            d = ImageDraw.Draw(im)

            if hz == "falling_rocks":
                # Ceiling rock cluster: dormant -> glowing crack warning -> falling boulder -> dust cooldown
                y_off = 0 if st in ("inactive", "warning") else (84 if st == "active" else 148)
                if st != "cooldown":
                    d.rounded_rectangle((68, 26 + y_off, 188, 118 + y_off), radius=34, fill=STONE_MID, outline=OUTLINE, width=10)
                    d.rounded_rectangle((88, 36 + y_off, 164, 62 + y_off), radius=12, fill=STONE_HI)
                if st == "warning":
                    d.line([(128, 126), (128, 210)], fill=(*CORAL_WARN, 220), width=8)
                elif st == "cooldown":
                    for px in (86, 128, 170):
                        d.ellipse((px - 18, 200, px + 18, 236), fill=(180, 176, 198, 150))
            elif hz == "ghost_flame":
                # Stone spirit brazier + flame state
                d.rounded_rectangle((72, 184, 184, 236), radius=16, fill=STONE_DARK, outline=OUTLINE, width=10)
                if st == "warning":
                    d.ellipse((104, 146, 152, 188), fill=(*CORAL_WARN, 235), outline=OUTLINE, width=7)
                elif st == "active":
                    pts = [(128, 36), (178, 128), (156, 186), (100, 186), (78, 128)]
                    d.polygon(pts, fill=(*CYAN, 255), outline=OUTLINE)
                    d.polygon([(128, 76), (154, 136), (128, 176), (102, 136)], fill=(*CREAM, 255))
                elif st == "cooldown":
                    d.ellipse((112, 160, 144, 186), fill=(*CYAN, 130))
            elif hz == "poison_mist":
                d.rounded_rectangle((56, 204, 200, 238), radius=14, fill=STONE_DARK, outline=OUTLINE, width=9)
                if st in ("warning", "active"):
                    rad = 32 if st == "warning" else 62
                    al = 140 if st == "warning" else 225
                    for cx, cy in [(92, 154), (162, 150), (128, 114)]:
                        d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=(156, 118, 216, al), outline=OUTLINE if st == "active" else None, width=7)
            elif hz == "falling_bamboo":
                y_off = 0 if st in ("inactive", "warning") else (76 if st == "active" else 140)
                if st != "cooldown":
                    for bx in (96, 128, 160):
                        pts = [(bx - 12, 20 + y_off), (bx + 12, 20 + y_off), (bx + 12, 110 + y_off), (bx, 142 + y_off), (bx - 12, 110 + y_off)]
                        d.polygon(pts, fill=BAMBOO_MID)
                        d.line(pts + [pts[0]], fill=OUTLINE, width=8)
                if st == "warning":
                    d.line([(128, 152), (128, 224)], fill=(*CORAL_WARN, 220), width=7)
            elif hz in ("spiritual_laser", "energy_barrier"):
                # Twin emitter nodes top & bottom + beam
                for ey in (20, 204):
                    d.rounded_rectangle((88, ey, 168, ey + 34), radius=12, fill=STONE_MID, outline=OUTLINE, width=9)
                if st == "warning":
                    d.line([(128, 54), (128, 204)], fill=(*CORAL_WARN, 225), width=8)
                elif st == "active":
                    bw = 22 if hz == "spiritual_laser" else 44
                    col = (*CYAN, 235) if hz == "spiritual_laser" else (*LAVENDER, 220)
                    d.rounded_rectangle((128 - bw, 54, 128 + bw, 204), radius=10, fill=col, outline=OUTLINE, width=7)
                    d.line([(128, 56), (128, 202)], fill=(*CREAM, 250), width=10)
            elif hz == "corrupted_ground":
                d.rounded_rectangle((16, 176, 240, 238), radius=18, fill=(58, 42, 76, 255), outline=OUTLINE, width=10)
                if st == "warning":
                    d.line([(36, 176), (220, 176)], fill=(*CORAL_WARN, 240), width=10)
                elif st == "active":
                    for sx in (64, 128, 192):
                        d.polygon([(sx - 20, 178), (sx, 108), (sx + 20, 178)], fill=(*LAVENDER, 245), outline=OUTLINE)

            rt = save_pair(im, HAZ_DIR / f"hazard_{hz}_{st}.png", SRC_HAZ / f"hazard_{hz}_{st}.png", (128, 128))
            s_frames.append(im); r_frames.append(rt)
        save_pair(pack_spritesheet(s_frames), HAZ_DIR / f"hazard_{hz}_sheet.png", SRC_HAZ / f"hazard_{hz}_sheet.png", pack_spritesheet(r_frames).size)

    # Rolling stone & Fantasy saw (4 rotation frames each, 128x128) + Swinging log (128x192)
    for rot_hz in ("rolling_stone", "fantasy_saw"):
        s_f, r_f = [], []
        base = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        bd = ImageDraw.Draw(base)
        if rot_hz == "rolling_stone":
            bd.ellipse((32, 32, 224, 224), fill=STONE_MID, outline=OUTLINE, width=11)
            bd.arc((64, 64, 192, 192), start=30, end=260, fill=(*CYAN, 230), width=12)
        else:
            # Cute carved temple chakram gear (non-gory fantasy trap!)
            for k in range(8):
                ang = k * math.pi / 4
                tx, ty = 128 + math.cos(ang) * 98, 128 + math.sin(ang) * 98
                bd.ellipse((tx - 24, ty - 24, tx + 24, ty + 24), fill=(*GOLD, 255), outline=OUTLINE, width=9)
            bd.ellipse((48, 48, 208, 208), fill=STONE_MID, outline=OUTLINE, width=10)
            bd.ellipse((96, 96, 160, 160), fill=(*CYAN, 255), outline=OUTLINE, width=9)
        for i in range(4):
            rot = base.rotate(-i * 22.5, resample=Image.Resampling.BICUBIC)
            rt = save_pair(rot, HAZ_DIR / f"hazard_{rot_hz}_0{i+1}.png", SRC_HAZ / f"hazard_{rot_hz}_0{i+1}.png", (128, 128))
            s_f.append(rot); r_f.append(rt)
        save_pair(pack_spritesheet(s_f), HAZ_DIR / f"hazard_{rot_hz}_sheet.png", SRC_HAZ / f"hazard_{rot_hz}_sheet.png", pack_spritesheet(r_f).size)

    # Swinging log (128x192)
    slog = Image.new("RGBA", (256, 384), (0, 0, 0, 0))
    sd = ImageDraw.Draw(slog)
    sd.line([(128, 12), (128, 240)], fill=OUTLINE, width=16)
    sd.line([(128, 12), (128, 240)], fill=(217, 177, 118, 255), width=8)
    sd.rounded_rectangle((36, 224, 220, 326), radius=36, fill=WOOD_MID, outline=OUTLINE, width=11)
    for rx in (76, 180):
        sd.rounded_rectangle((rx - 10, 220, rx + 10, 330), radius=6, fill=(217, 177, 118, 255), outline=OUTLINE, width=7)
    save_pair(slog, HAZ_DIR / "hazard_swinging_log.png", SRC_HAZ / "hazard_swinging_log.png", (128, 192))
    print("Built all hazards with visual warning states.")


# ==============================================================================
# SECTION 11: COLLECTIBLES (128x128 source -> 64x64 runtime, distinct shapes!)
# ==============================================================================
def build_collectibles() -> None:
    specs = [
        ("spirit_large", 8, CYAN),
        ("lantern_fragment", 8, GOLD),
        ("memory_fragment", 8, PINK),
        ("secret_soul", 8, LAVENDER),
        ("golden_soul", 8, GOLD),
        ("ancient_key", 6, GOLD),
        ("cosmetic_token", 6, LAVENDER),
    ]
    for name, n_frames, glow_rgb in specs:
        s_frames, r_frames = [], []
        for i in range(n_frames):
            ph = 2.0 * math.pi * i / n_frames
            dy = int(round(math.sin(ph) * 8))
            im = Image.new("RGBA", (256, 256), (0, 0, 0, 0))  # 2x supersampled -> 128 source -> 64 runtime
            im.alpha_composite(soft_glow((256, 256), (36, 36 + dy, 220, 220 + dy), glow_rgb, int(115 + 35 * math.sin(ph)), 18))
            d = ImageDraw.Draw(im)
            cy = 128 + dy

            if name == "spirit_large":
                # Radiant 4-point star-diamond spirit core with twin orbiting wisps
                pts = [(128, cy - 78), (186, cy), (128, cy + 78), (70, cy)]
                d.polygon(pts, fill=(*CYAN, 255))
                d.line(pts + [pts[0]], fill=OUTLINE, width=10)
                d.polygon([(128, cy - 42), (156, cy), (128, cy + 42), (100, cy)], fill=(*CREAM, 255))
            elif name == "lantern_fragment":
                # Curved sacred lantern glass crescent/pane shard with golden filigree rim
                pts = [(94, cy - 72), (168, cy - 48), (182, cy + 46), (110, cy + 74), (76, cy + 12)]
                d.polygon(pts, fill=(*GOLD, 255))
                d.polygon([(104, cy - 52), (154, cy - 34), (162, cy + 32), (114, cy + 52)], fill=(*CYAN, 245))
                d.line(pts + [pts[0]], fill=OUTLINE, width=10)
            elif name == "memory_fragment":
                # Crystalline 6-petal lotus memory prism (distinct silhouette!)
                for k in range(6):
                    ang = k * math.pi / 3
                    px, py = 128 + math.cos(ang) * 40, cy + math.sin(ang) * 40
                    d.ellipse((px - 28, py - 28, px + 28, py + 28), fill=(*PINK, 240), outline=OUTLINE, width=8)
                d.ellipse((100, cy - 28, 156, cy + 28), fill=(*CREAM, 255), outline=OUTLINE, width=8)
            elif name == "secret_soul":
                # Cute winged round soul wisp with tiny floating halo
                d.ellipse((52, cy - 18, 102, cy + 22), fill=(*CREAM, 240), outline=OUTLINE, width=8)
                d.ellipse((154, cy - 18, 204, cy + 22), fill=(*CREAM, 240), outline=OUTLINE, width=8)
                d.ellipse((84, cy - 44, 172, cy + 48), fill=(*LAVENDER, 255), outline=OUTLINE, width=10)
                d.ellipse((108, cy - 12, 120, cy + 4), fill=OUTLINE)
                d.ellipse((136, cy - 12, 148, cy + 4), fill=OUTLINE)
                d.ellipse((98, cy - 72, 158, cy - 52), outline=(*GOLD, 255), width=8)
            elif name == "golden_soul":
                # Crowned golden flame soul
                pts = [(128, cy - 54), (178, cy + 12), (154, cy + 68), (102, cy + 68), (78, cy + 12)]
                d.polygon(pts, fill=(*GOLD, 255))
                d.line(pts + [pts[0]], fill=OUTLINE, width=10)
                crown = [(94, cy - 50), (98, cy - 82), (128, cy - 64), (158, cy - 82), (162, cy - 50)]
                d.polygon(crown, fill=(255, 232, 150, 255))
                d.line(crown + [crown[0]], fill=OUTLINE, width=8)
            elif name == "ancient_key":
                # Ornate temple bow + shaft + ward teeth
                d.ellipse((86, cy - 78, 170, cy + 6), fill=(*GOLD, 255), outline=OUTLINE, width=10)
                d.ellipse((110, cy - 54, 146, cy - 18), fill=(*CYAN, 255), outline=OUTLINE, width=8)
                d.rounded_rectangle((116, cy, 140, cy + 80), radius=8, fill=(*GOLD, 255), outline=OUTLINE, width=9)
                d.rounded_rectangle((136, cy + 38, 168, cy + 74), radius=6, fill=(*GOLD, 255), outline=OUTLINE, width=8)
            elif name == "cosmetic_token":
                # Hexagonal/round batik medallion with cute Poci knot silhouette inside
                d.ellipse((58, cy - 70, 198, cy + 70), fill=(*GOLD, 255), outline=OUTLINE, width=10)
                d.ellipse((76, cy - 52, 180, cy + 52), fill=(*LAVENDER, 255), outline=OUTLINE, width=8)
                d.ellipse((104, cy - 20, 152, cy + 30), fill=(*CREAM, 255), outline=OUTLINE, width=7)
                d.polygon([(128, cy - 18), (114, cy - 38), (142, cy - 38)], fill=(*CREAM, 255), outline=OUTLINE)

            src_128 = im.resize((128, 128), Image.Resampling.LANCZOS)
            rt_64 = save_pair(src_128, COL_DIR / f"collectible_{name}_0{i+1}.png", SRC_COL / f"collectible_{name}_0{i+1}.png", (64, 64))
            s_frames.append(src_128); r_frames.append(rt_64)

        save_pair(pack_spritesheet(s_frames), COL_DIR / f"collectible_{name}_sheet.png", SRC_COL / f"collectible_{name}_sheet.png", pack_spritesheet(r_frames).size)
    print("Built all 7 remaining animated collectibles.")


# ==============================================================================
# SECTION 12: OTHER INTERACTABLES
# ==============================================================================
def build_other_interactables() -> None:
    def make_obj(name: str, w: int, h: int, draw_fn) -> Image.Image:
        im = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
        draw_fn(im, ImageDraw.Draw(im), w * 2, h * 2)
        return save_pair(im, OBJ_DIR / f"interact_{name}.png", SRC_OBJ / f"interact_{name}.png", (w, h))

    # 1. Wooden door (closed / locked / open, 128x192)
    for st in ("closed", "locked", "open"):
        def _door(im, d, W, H, s=st):
            d.rounded_rectangle((36, 28, W - 36, H - 16), radius=90, fill=STONE_DARK if s == "open" else WOOD_MID, outline=OUTLINE, width=11)
            if s != "open":
                for vx in (96, 128, 160):
                    d.line([(vx, 46), (vx, H - 24)], fill=WOOD_DARK, width=6)
                d.ellipse((166, 200, 192, 226), fill=(*GOLD, 255), outline=OUTLINE, width=7)
            if s == "locked":
                d.rounded_rectangle((102, 188, 154, 240), radius=10, fill=(*GOLD, 255), outline=OUTLINE, width=8)
        make_obj(f"wooden_door_{st}", 128, 192, _door)

    # 2. Locked gate (locked / open, 160x192)
    for st in ("locked", "open"):
        def _gate(im, d, W, H, s=st):
            for px in ((28, 66), (W - 66, W - 28)):
                d.rounded_rectangle((px[0], 32, px[1], H - 16), radius=12, fill=STONE_MID, outline=OUTLINE, width=10)
            d.rounded_rectangle((20, 20, W - 20, 58), radius=14, fill=STONE_HI, outline=OUTLINE, width=10)
            if s == "locked":
                for bx in range(96, W - 80, 34):
                    d.line([(bx, 58), (bx, H - 18)], fill=OUTLINE, width=10)
                d.rounded_rectangle((W // 2 - 26, 176, W // 2 + 26, 232), radius=12, fill=(*GOLD, 255), outline=OUTLINE, width=9)
        make_obj(f"locked_gate_{st}", 160, 192, _gate)

    # 3. Treasure chest (closed / opening / open, 128x128)
    for st in ("closed", "opening", "open"):
        def _chest(im, d, W, H, s=st):
            if s != "closed":
                im.alpha_composite(soft_glow((W, H), (36, 40, W - 36, 190), GOLD, 130, 18))
            d = ImageDraw.Draw(im)
            d.rounded_rectangle((36, 124, W - 36, 224), radius=16, fill=WOOD_MID, outline=OUTLINE, width=10)
            lid_y = 74 if s == "closed" else (52 if s == "opening" else 30)
            d.rounded_rectangle((32, lid_y, W - 32, lid_y + 58), radius=24, fill=WOOD_HI, outline=OUTLINE, width=10)
            d.rounded_rectangle((108, 112, 148, 156), radius=10, fill=(*GOLD, 255), outline=OUTLINE, width=8)
        make_obj(f"treasure_chest_{st}", 128, 128, _chest)

    # 4-7. Switches, Pressure plate, Spiritual switch, Ancient lever (96x96)
    for sw_name in ("wooden_switch", "stone_pressure_plate", "spiritual_switch", "ancient_lever"):
        for st in ("default", "activated"):
            def _sw(im, d, W, H, kind=sw_name, s=st):
                act = (s == "activated")
                if act:
                    im.alpha_composite(soft_glow((W, H), (24, 24, W - 24, H - 24), CYAN if "spirit" in kind else GOLD, 110, 14))
                d = ImageDraw.Draw(im)
                d.rounded_rectangle((28, 138, W - 28, 176), radius=12, fill=STONE_DARK, outline=OUTLINE, width=9)
                if kind == "stone_pressure_plate":
                    py = 124 if act else 108
                    d.rounded_rectangle((44, py, W - 44, 142), radius=10, fill=(*CYAN, 255) if act else STONE_HI, outline=OUTLINE, width=8)
                elif kind == "spiritual_switch":
                    col = (*CYAN, 255) if act else (86, 94, 126, 255)
                    d.polygon([(W // 2, 42), (W // 2 + 40, 92), (W // 2, 138), (W // 2 - 40, 92)], fill=col, outline=OUTLINE)
                else:
                    tx = W // 2 + (36 if act else -36)
                    d.line([(W // 2, 140), (tx, 58)], fill=OUTLINE, width=16)
                    d.line([(W // 2, 140), (tx, 58)], fill=WOOD_HI, width=8)
                    d.ellipse((tx - 18, 42, tx + 18, 78), fill=(*GOLD, 255) if act else WOOD_MID, outline=OUTLINE, width=8)
            make_obj(f"{sw_name}_{st}", 96, 96, _sw)

    # 8-9. Dialogue marker & Quest marker (4 frames + sheet, 64x64)
    for mk in ("dialogue_marker", "quest_marker"):
        sf, rf = [], []
        for i in range(4):
            dy = int(round(math.sin(i * math.pi * 0.5) * 8))
            im = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            if mk == "dialogue_marker":
                d.rounded_rectangle((18, 22 + dy, 110, 88 + dy), radius=28, fill=(*CREAM, 255), outline=OUTLINE, width=7)
                d.polygon([(46, 86 + dy), (68, 86 + dy), (42, 108 + dy)], fill=(*CREAM, 255), outline=OUTLINE)
                for dx in (44, 64, 84):
                    d.ellipse((dx - 6, 49 + dy, dx + 6, 61 + dy), fill=OUTLINE)
            else:
                d.ellipse((24, 18 + dy, 104, 98 + dy), fill=(*GOLD, 255), outline=OUTLINE, width=7)
                d.rounded_rectangle((57, 34 + dy, 71, 66 + dy), radius=6, fill=OUTLINE)
                d.ellipse((57, 74 + dy, 71, 88 + dy), fill=OUTLINE)
            rt = save_pair(im, OBJ_DIR / f"interact_{mk}_0{i+1}.png", SRC_OBJ / f"interact_{mk}_0{i+1}.png", (64, 64))
            sf.append(im); rf.append(rt)
        save_pair(pack_spritesheet(sf), OBJ_DIR / f"interact_{mk}_sheet.png", SRC_OBJ / f"interact_{mk}_sheet.png", pack_spritesheet(rf).size)

    # 10-14. Hidden passage, Breakable crate, Pushable stone, Teleport stone, Hint sign
    make_obj("hidden_passage_closed", 128, 192, lambda im, d, W, H: d.rounded_rectangle((24, 24, W - 24, H - 12), radius=36, fill=STONE_MID, outline=OUTLINE, width=11))
    make_obj("hidden_passage_revealed", 128, 192, lambda im, d, W, H: d.rounded_rectangle((24, 24, W - 24, H - 12), radius=36, fill=(28, 32, 56, 220), outline=OUTLINE, width=11))

    for st in ("default", "damaged", "destroyed"):
        def _crate(im, d, W, H, s=st):
            if s == "destroyed":
                for bx, ang in [(58, 200), (146, 212), (104, 188)]:
                    d.rounded_rectangle((bx - 36, ang, bx + 36, ang + 26), radius=8, fill=WOOD_MID, outline=OUTLINE, width=8)
            else:
                d.rounded_rectangle((32, 36, W - 32, H - 20), radius=16, fill=WOOD_MID, outline=OUTLINE, width=10)
                d.line([(42, 46), (W - 42, H - 30)], fill=WOOD_HI, width=14)
                if s == "damaged":
                    d.line([(128, 40), (106, 128), (148, 220)], fill=OUTLINE, width=9)
        make_obj(f"breakable_crate_{st}", 128, 128, _crate)

    def _pstone(im, d, W, H):
        d.rounded_rectangle((28, 32, W - 28, H - 18), radius=28, fill=STONE_MID, outline=OUTLINE, width=11)
        d.ellipse((88, 92, 168, 172), outline=(*CYAN, 200), width=8)
    make_obj("pushable_stone", 128, 128, _pstone)

    for st in ("inactive", "active"):
        def _tpstone(im, d, W, H, s=st):
            if s == "active":
                im.alpha_composite(soft_glow((W, H), (24, 24, W - 24, H - 24), CYAN, 130, 18))
            d = ImageDraw.Draw(im)
            pts = [(W // 2, 24), (W - 48, 108), (W - 58, H - 20), (58, H - 20), (48, 108)]
            d.polygon(pts, fill=STONE_MID)
            d.line(pts + [pts[0]], fill=OUTLINE, width=11)
            rc = (*CYAN, 255) if s == "active" else STONE_DARK
            d.ellipse((W // 2 - 28, 140, W // 2 + 28, 220), fill=rc, outline=OUTLINE, width=8)
        make_obj(f"teleport_stone_{st}", 128, 192, _tpstone)

    for st in ("default", "available"):
        def _hsign(im, d, W, H, s=st):
            if s == "available":
                im.alpha_composite(soft_glow((W, H), (24, 24, W - 24, 210), GOLD, 105, 16))
            d = ImageDraw.Draw(im)
            d.rounded_rectangle((112, 92, 144, H - 16), radius=10, fill=WOOD_DARK, outline=OUTLINE, width=9)
            d.rounded_rectangle((36, 56, W - 36, 158), radius=18, fill=WOOD_MID, outline=OUTLINE, width=10)
            col = (*GOLD, 255) if s == "available" else WOOD_HI
            d.ellipse((112, 88, 144, 126), fill=col, outline=OUTLINE, width=6)
        make_obj(f"hint_sign_{st}", 128, 160, _hsign)

    print("Built all 14 Other Interactables with required states.")


# ==============================================================================
# SECTION 13: VISUAL EFFECTS & PARTICLE TEXTURES
# ==============================================================================
def build_vfx_and_particles() -> None:
    vfx_specs = [
        ("double_jump_ring", 6, CYAN, "ring"),
        ("charged_jump_aura", 6, GOLD, "pillar"),
        ("ghost_dash_trail", 6, CYAN, "streak"),
        ("ground_slam_shockwave", 6, GOLD, "shockwave"),
        ("spirit_phase_aura", 6, LAVENDER, "aura"),
        ("enemy_defeat", 6, LAVENDER, "burst"),
        ("knockback_streak", 4, CREAM, "streak"),
        ("stun_stars", 6, GOLD, "stars"),
        ("ground_impact", 6, CREAM, "shockwave"),
        ("attack_warning_ring", 6, CORAL_WARN, "ring"),
        ("boss_energy_wave", 6, GOLD, "wave"),
        ("spirit_flame", 6, CYAN, "flame"),
        ("respawn_particles", 6, CYAN, "pillar"),
        ("death_dissolve", 6, LAVENDER, "burst"),
        ("teleport_burst", 6, CYAN, "burst"),
        ("reward_burst", 6, GOLD, "burst"),
        ("star_reveal", 6, GOLD, "star_pop"),
        ("unlock_effect", 6, CYAN, "star_pop"),
    ]
    for name, nf, rgb, mode in vfx_specs:
        sf, rf = [], []
        for i in range(nf):
            t = i / max(1, nf - 1)
            al = int(round(240 * (1.0 - t * 0.72)))
            im = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)

            if mode == "ring":
                rx = int(34 + 82 * t)
                ry = int(16 + 34 * t)
                d.ellipse((128 - rx, 148 - ry, 128 + rx, 148 + ry), outline=(*rgb, al), width=max(4, int(14 * (1 - t * 0.6))))
            elif mode == "shockwave":
                rx = int(36 + 84 * t)
                d.arc((128 - rx, 140 - int(rx * 0.45), 128 + rx, 210), start=180, end=360, fill=(*rgb, al), width=12)
            elif mode == "pillar":
                ph = int(60 + 130 * math.sin(math.pi * (i + 1) / (nf + 1)))
                im.alpha_composite(soft_glow((256, 256), (68, 220 - ph, 188, 224), rgb, al, 16))
            elif mode == "streak":
                x0 = int(28 + 70 * t)
                for oy in (-28, 0, 28):
                    d.rounded_rectangle((x0, 122 + oy, 224, 136 + oy), radius=7, fill=(*rgb, al))
            elif mode == "aura":
                r = int(66 + 12 * math.sin(t * 2 * math.pi))
                im.alpha_composite(soft_glow((256, 256), (128 - r, 128 - r, 128 + r, 128 + r), rgb, 165, 18))
            elif mode == "burst":
                for k in range(8):
                    ang = k * math.pi / 4 + t * 0.4
                    dist = 22 + 78 * t
                    px, py = 128 + math.cos(ang) * dist, 128 + math.sin(ang) * dist
                    pr = max(4, int(18 * (1 - t * 0.65)))
                    d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=(*rgb, al))
            elif mode == "stars":
                for k in range(3):
                    ang = t * 2 * math.pi + k * 2 * math.pi / 3
                    px, py = 128 + math.cos(ang) * 58, 96 + math.sin(ang) * 20
                    d.polygon([(px, py - 16), (px + 6, py - 5), (px + 16, py), (px + 6, py + 5), (px, py + 16), (px - 6, py + 5), (px - 16, py), (px - 6, py - 5)], fill=(*rgb, 245), outline=OUTLINE)
            elif mode == "wave":
                wx = int(56 + 130 * t)
                d.arc((wx - 68, 44, wx + 44, 212), start=-68, end=68, fill=(*rgb, al), width=16)
            elif mode == "flame":
                ph = t * 2 * math.pi
                fh = int(68 + 14 * math.sin(ph))
                d.polygon([(128, 196 - fh * 2), (166, 150), (128, 206), (90, 150)], fill=(*rgb, 235))
                d.polygon([(128, 196 - int(fh * 1.2)), (148, 160), (128, 196), (108, 160)], fill=(*CREAM, 245))
            elif mode == "star_pop":
                sc = 0.35 + 0.75 * math.sin(math.pi * (i + 1) / (nf + 0.5))
                r = int(76 * sc)
                pts = []
                for k in range(10):
                    ang = k * math.pi / 5 - math.pi / 2
                    rr = r if k % 2 == 0 else int(r * 0.44)
                    pts.append((128 + math.cos(ang) * rr, 128 + math.sin(ang) * rr))
                d.polygon(pts, fill=(*rgb, al), outline=OUTLINE)

            rt = save_pair(im, VFX_DIR / f"vfx_{name}_0{i+1}.png", SRC_VFX / f"vfx_{name}_0{i+1}.png", (128, 128))
            sf.append(im); rf.append(rt)
        save_pair(pack_spritesheet(sf), VFX_DIR / f"vfx_{name}_sheet.png", SRC_VFX / f"vfx_{name}_sheet.png", pack_spritesheet(rf).size)

    # Single VFX textures: damage_flash_mask & magical_circle (256x256)
    mask = Image.new("RGBA", (256, 256), (255, 255, 255, 0))
    ImageDraw.Draw(mask).ellipse((48, 28, 208, 228), fill=(255, 255, 255, 235))
    save_pair(mask, VFX_DIR / "vfx_damage_flash_mask.png", SRC_VFX / "vfx_damage_flash_mask.png", (256, 256))

    mcirc = Image.new("RGBA", (512, 512), (166, 237, 226, 0))
    md = ImageDraw.Draw(mcirc)
    md.ellipse((36, 36, 476, 476), outline=(*CYAN, 225), width=10)
    md.ellipse((84, 84, 428, 428), outline=(*LAVENDER, 210), width=7)
    for k in range(8):
        ang = k * math.pi / 4
        rx, ry = 256 + math.cos(ang) * 196, 256 + math.sin(ang) * 196
        md.ellipse((rx - 14, ry - 14, rx + 14, ry + 14), fill=(*GOLD, 235))
    save_pair(mcirc, VFX_DIR / "vfx_magical_circle.png", SRC_VFX / "vfx_magical_circle.png", (256, 256))

    # 10 Procedural Godot GPUParticles2D textures (128x128)
    particles = {
        "rain_drop": lambda im, d: d.rounded_rectangle((58, 20, 70, 108), radius=6, fill=(166, 220, 238, 215)),
        "water_ripple": lambda im, d: d.ellipse((18, 40, 110, 88), outline=(*CYAN, 210), width=6),
        "water_splash": lambda im, d: d.polygon([(64, 22), (88, 78), (64, 104), (40, 78)], fill=(186, 238, 242, 225)),
        "fog_puff": lambda im, d: im.alpha_composite(soft_glow((128, 128), (14, 24, 114, 104), LAVENDER, 125, 16)),
        "smoke_wisp": lambda im, d: im.alpha_composite(soft_glow((128, 128), (22, 18, 106, 110), (190, 186, 212), 145, 14)),
        "wind_streak": lambda im, d: d.arc((12, 34, 116, 94), start=195, end=345, fill=(*CREAM, 195), width=6),
        "light_ray": lambda im, d: d.polygon([(52, 0), (76, 0), (112, 128), (16, 128)], fill=(244, 226, 165, 85)),
        "soul_wisp": lambda im, d: (im.alpha_composite(soft_glow((128, 128), (24, 24, 104, 104), CYAN, 165, 12)), ImageDraw.Draw(im).ellipse((46, 46, 82, 82), fill=(*CREAM, 245))),
        "button_sparkle": lambda im, d: d.polygon([(64, 14), (76, 52), (114, 64), (76, 76), (64, 114), (52, 76), (14, 64), (52, 52)], fill=(*GOLD, 245)),
        "energy_trail": lambda im, d: im.alpha_composite(soft_glow((128, 128), (16, 40, 112, 88), CYAN, 190, 10)),
    }
    for pname, fn in particles.items():
        pim = Image.new("RGBA", (128, 128), (255, 255, 255, 0))
        fn(pim, ImageDraw.Draw(pim))
        save_pair(pim, PART_DIR / f"particle_{pname}.png", SRC_PART / f"particle_{pname}.png", (128, 128))

    print("Built all 18 VFX animations, 2 VFX masks, and 10 particle textures.")


if __name__ == "__main__":
    build_platforms()
    build_hazards()
    build_collectibles()
    build_other_interactables()
    build_vfx_and_particles()
