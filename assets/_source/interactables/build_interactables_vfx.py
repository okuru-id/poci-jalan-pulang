#!/usr/bin/env python3
"""
Generates P0 Interactables (Checkpoint Lantern & Exit Portal with full state
animations + sprite sheets), P0 VFX sprite sheets (hop/jump/landing dust,
hit spark, collect sparkle), and 6 Godot GPUParticles2D textures.
"""

import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path("/home/kurob/code/games/poci-jalan-pulang/assets")
sys.path.insert(0, str(ROOT / "_source"))
from sprite_pipeline import pack_spritesheet

CP_DIR = ROOT / "interactables" / "checkpoint_lantern"
PORTAL_DIR = ROOT / "interactables" / "exit_portal"
VFX_DIR = ROOT / "effects"
PART_DIR = ROOT / "particles"

OUTLINE = (57, 53, 79, 255)
WOOD_DARK = (76, 56, 56, 255)
WOOD_MID = (112, 82, 74, 255)
WOOD_HI = (146, 112, 96, 255)
STONE_DARK = (62, 66, 94, 255)
STONE_MID = (88, 94, 128, 255)
STONE_HI = (122, 128, 162, 255)
MOSS = (70, 126, 108, 255)
CYAN = (166, 237, 226)
LAVENDER = (186, 164, 235)
GOLD = (244, 206, 133)
PINK = (237, 166, 191)
CREAM = (247, 244, 238)


def draw_checkpoint_frame(lit_amount: float, phase: float, burst: float = 0.0) -> Image.Image:
    """Render a 128x192 checkpoint lantern frame (2x supersampled at 256x384)."""
    W, H = 256, 384
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # Glow behind lantern when lit
    if lit_amount > 0.01:
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(gl)
        lx, ly = 166, 184
        r1 = int(78 + 18 * math.sin(phase) + 40 * burst)
        r2 = int(46 + 10 * math.sin(phase) + 22 * burst)
        gd.ellipse((lx - r1, ly - r1, lx + r1, ly + r1), fill=(*CYAN, int(115 * lit_amount)))
        gd.ellipse((lx - r2, ly - r2, lx + r2, ly + r2), fill=(*GOLD, int(165 * lit_amount)))
        gl = gl.filter(ImageFilter.GaussianBlur(22))
        im.alpha_composite(gl)

    d = ImageDraw.Draw(im)
    # Stone base pedestal
    d.rounded_rectangle((48, 326, 152, 368), radius=16, fill=STONE_MID, outline=OUTLINE, width=8)
    d.rounded_rectangle((62, 334, 138, 348), radius=6, fill=STONE_HI)

    # Traditional wooden/bamboo post with curved top hook arm
    d.rounded_rectangle((84, 72, 114, 336), radius=12, fill=WOOD_MID, outline=OUTLINE, width=8)
    d.rectangle((90, 84, 98, 326), fill=WOOD_HI)
    # Horizontal top arm
    d.rounded_rectangle((70, 74, 196, 102), radius=12, fill=WOOD_MID, outline=OUTLINE, width=8)
    d.rounded_rectangle((78, 70, 118, 108), radius=10, fill=(217, 177, 118, 255), outline=OUTLINE, width=6)

    # Hanging lantern sway slightly when lit
    sway = int(round(math.sin(phase) * 4.0 * lit_amount))
    lx, ly = 166 + sway, 184
    d.line([(166, 102), (lx, 128)], fill=OUTLINE, width=7)

    # Lantern metal cap & bottom
    d.polygon([(lx - 38, 146), (lx, 120), (lx + 38, 146)], fill=STONE_DARK, outline=OUTLINE)
    d.line([(lx - 38, 146), (lx, 120), (lx + 38, 146), (lx - 38, 146)], fill=OUTLINE, width=7)
    d.rounded_rectangle((lx - 30, 214, lx + 30, 232), radius=8, fill=STONE_DARK, outline=OUTLINE, width=7)

    # Lantern glass body
    glass_col = (54, 60, 88, 235) if lit_amount < 0.05 else (
        int(54 + (244 - 54) * lit_amount),
        int(60 + (226 - 60) * lit_amount),
        int(88 + (165 - 88) * lit_amount),
        245,
    )
    d.rounded_rectangle((lx - 28, 144, lx + 28, 218), radius=16, fill=glass_col, outline=OUTLINE, width=7)

    # Mystical spirit flame inside glass when active/activating
    if lit_amount > 0.05:
        fh = int(26 * lit_amount * (1.0 + 0.14 * math.sin(phase * 2.0)))
        fw = int(15 * lit_amount)
        flame_pts = [(lx, ly - fh), (lx + fw, ly + 8), (lx, ly + 22), (lx - fw, ly + 8)]
        d.polygon(flame_pts, fill=(*CYAN, 255))
        inner_pts = [(lx, ly - int(fh * 0.65)), (lx + fw // 2, ly + 6), (lx, ly + 16), (lx - fw // 2, ly + 6)]
        d.polygon(inner_pts, fill=(*CREAM, 255))

        # Orbiting tiny spirit motes
        for m in range(3):
            ma = phase + m * 2.1
            mx = lx + int(math.cos(ma) * (46 + 18 * burst))
            my = ly + int(math.sin(ma * 1.5) * 34 - 14 * burst)
            mr = 5 if m % 2 == 0 else 4
            d.ellipse((mx - mr, my - mr, mx + mr, my + mr), fill=(*CYAN, int(230 * lit_amount)))

    # Glass specular glint
    d.line([(lx - 16, 158), (lx - 16, 198)], fill=(255, 255, 255, 135), width=5)

    return im.resize((128, 192), Image.Resampling.LANCZOS)


def build_checkpoint_lantern() -> None:
    CP_DIR.mkdir(parents=True, exist_ok=True)

    # Inactive
    draw_checkpoint_frame(0.0, 0.0).save(CP_DIR / "interact_checkpoint_inactive.png")

    # Activation animation (6 frames)
    act_frames = []
    for i in range(6):
        t = (i + 1) / 6.0
        burst = math.sin(t * math.pi)
        f = draw_checkpoint_frame(lit_amount=t, phase=i * 0.7, burst=burst)
        f.save(CP_DIR / f"interact_checkpoint_activate_0{i+1}.png")
        act_frames.append(f)
    pack_spritesheet(act_frames).save(CP_DIR / "interact_checkpoint_activate_sheet.png")

    # Active looping animation (6 frames)
    loop_frames = []
    for i in range(6):
        ph = 2.0 * math.pi * i / 6.0
        f = draw_checkpoint_frame(lit_amount=1.0, phase=ph, burst=0.0)
        f.save(CP_DIR / f"interact_checkpoint_active_0{i+1}.png")
        loop_frames.append(f)
    pack_spritesheet(loop_frames).save(CP_DIR / "interact_checkpoint_active_sheet.png")

    # Isolated spiritual flame (64x64)
    fl = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fl)
    fd.ellipse((24, 24, 104, 104), fill=(*CYAN, 90))
    fl = fl.filter(ImageFilter.GaussianBlur(12))
    fd = ImageDraw.Draw(fl)
    fd.polygon([(64, 18), (94, 68), (64, 108), (34, 68)], fill=(*CYAN, 255), outline=OUTLINE)
    fd.polygon([(64, 38), (80, 72), (64, 96), (48, 72)], fill=(*GOLD, 255))
    fd.ellipse((54, 62, 74, 84), fill=(*CREAM, 255))
    fl.resize((64, 64), Image.Resampling.LANCZOS).save(CP_DIR / "interact_checkpoint_flame.png")
    print("Generated Checkpoint Lantern assets.")


def draw_portal_frame(open_amount: float, phase: float) -> Image.Image:
    """Render a 192x224 Indonesian fantasy stone gapura exit portal (2x supersampled)."""
    W, H = 384, 448
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cx, cy = W // 2, 260

    # Swirling portal interior when opening/active
    if open_amount > 0.02:
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(gl)
        rx = int(96 * open_amount)
        ry = int(142 * open_amount)
        gd.ellipse((cx - rx - 28, cy - ry - 28, cx + rx + 28, cy + ry + 28), fill=(*LAVENDER, int(110 * open_amount)))
        gd.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(*CYAN, int(180 * open_amount)))
        gl = gl.filter(ImageFilter.GaussianBlur(20))
        im.alpha_composite(gl)

        vd = ImageDraw.Draw(im)
        vd.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(116, 134, 212, int(235 * open_amount)))
        # Animated concentric spiral arcs
        for ring_i, (sc, col) in enumerate([(0.82, LAVENDER), (0.62, CYAN), (0.40, CREAM)]):
            rrx, rry = max(4, int(rx * sc)), max(4, int(ry * sc))
            st = int(math.degrees(phase) + ring_i * 75) % 360
            vd.arc((cx - rrx, cy - rry, cx + rrx, cy + rry), start=st, end=st + 240, fill=(*col, 240), width=12)
        vd.ellipse((cx - int(22 * open_amount), cy - int(32 * open_amount), cx + int(22 * open_amount), cy + int(32 * open_amount)), fill=(*CREAM, 245))
    else:
        # Dormant dark stone doorway
        dd = ImageDraw.Draw(im)
        dd.rounded_rectangle((cx - 86, 128, cx + 86, 404), radius=76, fill=(32, 34, 56, 255))

    # Carved Indonesian fantasy stone gapura archway frame
    d = ImageDraw.Draw(im)
    # Left & right stone pillars
    for px0, px1 in [(56, 118), (W - 118, W - 56)]:
        d.rounded_rectangle((px0, 148, px1, 412), radius=16, fill=STONE_MID, outline=OUTLINE, width=10)
        d.rectangle((px0 + 10, 160, px0 + 24, 398), fill=STONE_HI)
        # Carved horizontal temple bands
        for by in (200, 275, 350):
            d.rounded_rectangle((px0 - 8, by, px1 + 8, by + 22), radius=8, fill=STONE_DARK, outline=OUTLINE, width=7)

    # Stepped gapura temple arch crown
    tiers = [
        (44, 116, W - 44, 156, STONE_MID),
        (74, 80, W - 74, 122, STONE_MID),
        (114, 46, W - 114, 86, STONE_HI),
        (156, 22, W - 156, 52, STONE_HI),
    ]
    for x0, y0, x1, y1, col in tiers:
        d.rounded_rectangle((x0, y0, x1, y1), radius=14, fill=col, outline=OUTLINE, width=9)

    # Stone base steps
    d.rounded_rectangle((36, 392, W - 36, 432), radius=14, fill=STONE_DARK, outline=OUTLINE, width=10)
    d.rounded_rectangle((56, 398, W - 56, 410), radius=6, fill=STONE_MID)

    # Moss & glowing crystal jewel at apex
    d.ellipse((54, 108, 128, 142), fill=MOSS, outline=OUTLINE, width=6)
    d.ellipse((W - 126, 112, W - 58, 144), fill=MOSS, outline=OUTLINE, width=6)
    gem_col = (*CYAN, 255) if open_amount > 0.2 else (78, 86, 118, 255)
    d.polygon([(cx, 54), (cx + 22, 86), (cx, 116), (cx - 22, 86)], fill=gem_col, outline=OUTLINE)
    d.line([(cx, 54), (cx + 22, 86), (cx, 116), (cx - 22, 86), (cx, 54)], fill=OUTLINE, width=6)

    # Floating spirit sparks around active portal
    if open_amount > 0.3:
        for k in range(5):
            a = phase + k * (2.0 * math.pi / 5.0)
            sx = cx + int(math.cos(a) * 116)
            sy = cy + int(math.sin(a) * 140)
            sr = 6 if k % 2 == 0 else 4
            d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(*CYAN, 230))

    return im.resize((192, 224), Image.Resampling.LANCZOS)


def build_exit_portal() -> None:
    PORTAL_DIR.mkdir(parents=True, exist_ok=True)

    draw_portal_frame(0.0, 0.0).save(PORTAL_DIR / "interact_portal_closed.png")

    open_frames = []
    for i in range(6):
        t = (i + 1) / 6.0
        f = draw_portal_frame(t, i * 0.65)
        f.save(PORTAL_DIR / f"interact_portal_open_0{i+1}.png")
        open_frames.append(f)
    pack_spritesheet(open_frames).save(PORTAL_DIR / "interact_portal_open_sheet.png")

    active_frames = []
    for i in range(8):
        ph = 2.0 * math.pi * i / 8.0
        f = draw_portal_frame(1.0, ph)
        f.save(PORTAL_DIR / f"interact_portal_active_0{i+1}.png")
        active_frames.append(f)
    pack_spritesheet(active_frames).save(PORTAL_DIR / "interact_portal_active_sheet.png")

    # Isolated rotating vortex texture (128x128)
    v = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    vd = ImageDraw.Draw(v)
    vd.ellipse((28, 28, 228, 228), fill=(*LAVENDER, 85))
    v = v.filter(ImageFilter.GaussianBlur(14))
    vd = ImageDraw.Draw(v)
    for k in range(3):
        st = k * 120
        vd.arc((36, 36, 220, 220), start=st, end=st + 90, fill=(*CYAN, 225), width=16)
        vd.arc((64, 64, 192, 192), start=st + 35, end=st + 115, fill=(*LAVENDER, 220), width=14)
        vd.arc((92, 92, 164, 164), start=st + 70, end=st + 140, fill=(*CREAM, 235), width=10)
    v.resize((128, 128), Image.Resampling.LANCZOS).save(PORTAL_DIR / "interact_portal_vortex.png")
    print("Generated Exit Portal assets.")


def build_vfx_and_particles() -> None:
    VFX_DIR.mkdir(parents=True, exist_ok=True)
    PART_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Hop dust (5 frames, 64x64)
    hop_frames = []
    for i in range(5):
        t = i / 4.0
        im = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        alpha = int(235 * (1.0 - t * 0.85))
        r = int(14 + 26 * t)
        for ox, oy, sc in [(-18 * t, -8 * t, 0.85), (14 * t, -14 * t, 0.72), (0, -4 * t, 1.0)]:
            cx, cy = int(64 + ox), int(92 + oy)
            rr = max(4, int(r * sc))
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(238, 235, 246, alpha), outline=(57, 53, 79, int(alpha * 0.75)), width=4)
        rt = im.resize((64, 64), Image.Resampling.LANCZOS)
        rt.save(VFX_DIR / f"vfx_hop_dust_0{i+1}.png")
        hop_frames.append(rt)
    pack_spritesheet(hop_frames).save(VFX_DIR / "vfx_hop_dust_sheet.png")

    # 2. Jump dust (5 frames, 96x64)
    jump_frames = []
    for i in range(5):
        t = i / 4.0
        im = Image.new("RGBA", (192, 128), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        alpha = int(240 * (1.0 - t * 0.82))
        spread = int(16 + 52 * t)
        r = int(18 + 20 * (1.0 - t * 0.4))
        for side in (-1, 1):
            cx = 96 + side * spread
            cy = int(96 - 18 * t)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(242, 240, 250, alpha), outline=(57, 53, 79, int(alpha * 0.75)), width=4)
        # Cyan jump whoosh arc in center
        d.arc((54, int(52 - 22 * t), 138, int(112 - 14 * t)), start=200, end=340, fill=(*CYAN, alpha), width=8)
        rt = im.resize((96, 64), Image.Resampling.LANCZOS)
        rt.save(VFX_DIR / f"vfx_jump_dust_0{i+1}.png")
        jump_frames.append(rt)
    pack_spritesheet(jump_frames).save(VFX_DIR / "vfx_jump_dust_sheet.png")

    # 3. Landing dust (6 frames, 128x64)
    land_frames = []
    for i in range(6):
        t = i / 5.0
        im = Image.new("RGBA", (256, 128), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        alpha = int(240 * (1.0 - t * 0.85))
        for side in (-1, 1):
            for k, (dist_m, r_m, y_m) in enumerate([(1.0, 1.0, 0.0), (0.62, 0.78, -14.0)]):
                cx = int(128 + side * (22 + 82 * t) * dist_m)
                cy = int(96 - 24 * t + y_m * t)
                r = max(5, int((26 - 8 * t) * r_m))
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(236, 232, 246, alpha), outline=(57, 53, 79, int(alpha * 0.7)), width=4)
        rt = im.resize((128, 64), Image.Resampling.LANCZOS)
        rt.save(VFX_DIR / f"vfx_land_dust_0{i+1}.png")
        land_frames.append(rt)
    pack_spritesheet(land_frames).save(VFX_DIR / "vfx_land_dust_sheet.png")

    # 4. Hit spark (4 frames, 96x96)
    hit_frames = []
    for i in range(4):
        t = i / 3.0
        im = Image.new("RGBA", (192, 192), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        alpha = int(250 * (1.0 - t * 0.75))
        cx, cy = 96, 96
        r_out = int(34 + 54 * t)
        r_in = int(14 + 20 * t)
        pts = []
        for k in range(12):
            a = k * math.pi / 6.0 + t * 0.4
            rr = r_out if k % 2 == 0 else r_in
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
        d.polygon(pts, fill=(*GOLD, alpha), outline=(*PINK, alpha))
        d.ellipse((cx - r_in, cy - r_in, cx + r_in, cy + r_in), fill=(*CREAM, alpha))
        rt = im.resize((96, 96), Image.Resampling.LANCZOS)
        rt.save(VFX_DIR / f"vfx_hit_spark_0{i+1}.png")
        hit_frames.append(rt)
    pack_spritesheet(hit_frames).save(VFX_DIR / "vfx_hit_spark_sheet.png")

    # 5. Collect sparkle (6 frames, 96x96)
    col_frames = []
    for i in range(6):
        t = i / 5.0
        im = Image.new("RGBA", (192, 192), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        alpha = int(245 * (1.0 - t * 0.8))
        cx, cy = 96, 96
        rr = int(18 + 64 * t)
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(*CYAN, alpha), width=max(2, int(10 * (1.0 - t))))
        for k in range(6):
            a = k * math.pi / 3.0 + t * 0.5
            sx = cx + math.cos(a) * (20 + 58 * t)
            sy = cy + math.sin(a) * (20 + 58 * t)
            sr = max(3, int(14 * (1.0 - t * 0.55)))
            star = [(sx, sy - sr), (sx + sr * 0.35, sy - sr * 0.35), (sx + sr, sy), (sx + sr * 0.35, sy + sr * 0.35),
                    (sx, sy + sr), (sx - sr * 0.35, sy + sr * 0.35), (sx - sr, sy), (sx - sr * 0.35, sy - sr * 0.35)]
            d.polygon(star, fill=(*(CYAN if k % 2 == 0 else GOLD), alpha))
        rt = im.resize((96, 96), Image.Resampling.LANCZOS)
        rt.save(VFX_DIR / f"vfx_collect_sparkle_0{i+1}.png")
        col_frames.append(rt)
    pack_spritesheet(col_frames).save(VFX_DIR / "vfx_collect_sparkle_sheet.png")

    # 6. Reusable Godot GPUParticles2D textures (128x128)
    # Soft glow circle
    p = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    ImageDraw.Draw(p).ellipse((30, 30, 98, 98), fill=(255, 255, 255, 255))
    p = p.filter(ImageFilter.GaussianBlur(20))
    p.save(PART_DIR / "particle_soft_glow.png")

    # Spirit orb particle
    p = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    ImageDraw.Draw(p).ellipse((26, 26, 102, 102), fill=(*CYAN, 170))
    p = p.filter(ImageFilter.GaussianBlur(12))
    ImageDraw.Draw(p).ellipse((44, 44, 84, 84), fill=(*CREAM, 255))
    p.save(PART_DIR / "particle_spirit_orb.png")

    # Firefly glow particle
    p = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    ImageDraw.Draw(p).ellipse((26, 26, 102, 102), fill=(*GOLD, 185))
    p = p.filter(ImageFilter.GaussianBlur(14))
    ImageDraw.Draw(p).ellipse((48, 48, 80, 80), fill=(255, 252, 232, 255))
    p.save(PART_DIR / "particle_firefly.png")

    # Dust puff particle
    p = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    for cx, cy, r in [(46, 68, 28), (82, 68, 26), (64, 52, 32)]:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(242, 238, 248, 240))
    p = p.filter(ImageFilter.GaussianBlur(3))
    p.save(PART_DIR / "particle_dust_puff.png")

    # 4-point star sparkle particle
    p = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    pts = [(128, 24), (156, 100), (232, 128), (156, 156), (128, 232), (100, 156), (24, 128), (100, 100)]
    d.polygon(pts, fill=(255, 255, 255, 255))
    p.resize((128, 128), Image.Resampling.LANCZOS).save(PART_DIR / "particle_star_sparkle.png")

    # Falling leaf particle
    p = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    leaf = [(44, 178), (84, 72), (212, 68), (172, 180)]
    d.polygon(leaf, fill=(84, 146, 124, 255))
    d.line([(44, 178), (212, 68)], fill=OUTLINE, width=10)
    for i in range(4):
        d.line([leaf[i], leaf[(i + 1) % 4]], fill=OUTLINE, width=10)
    p.resize((128, 128), Image.Resampling.LANCZOS).save(PART_DIR / "particle_leaf.png")

    print("Generated all VFX sheets and 6 particle textures.")


if __name__ == "__main__":
    build_checkpoint_lantern()
    build_exit_portal()
    build_vfx_and_particles()
