#!/usr/bin/env python3
"""
Process Nano Banana concept & portrait for Boss Raja Tuyul into consistent
RGBA frames, sprite sheets, VFX, and _source archives.
"""

import math
import sys
from pathlib import Path
from typing import List, Tuple
from PIL import Image, ImageDraw

ROOT = Path("/home/kurob/code/games/poci-jalan-pulang")
SRC_CHARS = ROOT / "assets/_source/characters"
OUT_BOSSES = ROOT / "assets/characters/bosses"
BRAIN_DIR = Path(
    "/home/kurob/.local/share/id.okuru.vanta/agy-accounts/sobirin/.gemini/antigravity-cli/brain/1228cbea-8e74-451f-91b6-4cb82c780a88"
)

sys.path.insert(0, str(ROOT / "assets/_source"))
sys.path.insert(0, str(SRC_CHARS))

from sprite_pipeline import pack_spritesheet, place_on_canvas, remove_solid_bg_exterior
from anim_helpers import (
    add_dizzy_stars,
    add_dust_puff,
    add_glow_aura,
    compute_base_scale,
    extract_front_side,
    save_anim_sequence,
    save_concept_trio,
    transform_sprite_anchored,
)


def add_gold_sparkles(frame: Image.Image, phase: float, count: int = 6) -> Image.Image:
    """Draw cute orbiting golden spirit sparkles around the boss."""
    w, h = frame.size
    out = frame.copy()
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    cx, cy = w * 0.5, h * 0.45
    for i in range(count):
        ang = phase + i * (2 * math.pi / count)
        rad = w * (0.28 + 0.05 * math.sin(phase * 2 + i))
        sx = cx + math.cos(ang) * rad
        sy = cy + math.sin(ang * 1.2) * rad * 0.75
        r = max(4, int(w * (0.018 + 0.008 * math.sin(phase + i))))
        pts = [
            (sx, sy - r), (sx + r * 0.32, sy - r * 0.32),
            (sx + r, sy), (sx + r * 0.32, sy + r * 0.32),
            (sx, sy + r), (sx - r * 0.32, sy + r * 0.32),
            (sx - r, sy), (sx - r * 0.32, sy - r * 0.32),
        ]
        d.polygon(pts, fill=(248, 214, 102, 235), outline=(57, 53, 79, 220))
    out.alpha_composite(ov)
    return out


def add_gold_shockwave(frame: Image.Image, progress: float) -> Image.Image:
    """Draw golden-purple royal shockwave ring at feet."""
    w, h = frame.size
    out = frame.copy()
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    alpha = int(round(230 * (1.0 - progress)))
    if alpha <= 8:
        return out
    cx, cy = w * 0.5, h * 0.90
    rx = w * (0.16 + 0.30 * progress)
    ry = h * (0.03 + 0.045 * progress)
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=(244, 201, 93, alpha), width=max(4, w // 90))
    d.ellipse((cx - rx * 0.75, cy - ry * 0.75, cx + rx * 0.75, cy + ry * 0.75), outline=(146, 104, 198, alpha), width=max(3, w // 120))
    out.alpha_composite(ov)
    return out


def build_raja_tuyul() -> None:
    print("Building Raja Tuyul Boss...")
    src_concept = BRAIN_DIR / "raja_tuyul_master_front_side_1797270793872.jpg"
    src_portrait = BRAIN_DIR / "raja_tuyul_portrait_1797270905994.jpg"
    src_dir = SRC_CHARS / "bosses/raja_tuyul"
    out_dir = OUT_BOSSES / "raja_tuyul"
    src_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    full_rgba, front, side = extract_front_side(src_concept)
    full_rgba.save(src_dir / "raja_tuyul_master_front_side.png")
    save_concept_trio(front, side, out_dir, src_dir, "boss_raja_tuyul", (1024, 1024), (2048, 1024), 0.80)

    # Portrait (keep soft golden halo by using bg_tol=22 on exterior white)
    portrait_rgba = remove_solid_bg_exterior(Image.open(src_portrait), bg_tol=22)
    portrait_canvas, _ = place_on_canvas(portrait_rgba, (1024, 1024), target_height_ratio=0.86, pivot="center")
    portrait_canvas.save(src_dir / "boss_raja_tuyul_portrait.png")
    portrait_canvas.resize((512, 512), Image.Resampling.LANCZOS).save(out_dir / "boss_raja_tuyul_portrait.png")

    S = (1024, 1024)
    R = (512, 512)
    base_scale = compute_base_scale(side, S, 0.74)

    # 1. Idle (8f)
    idle_frames: List[Image.Image] = []
    for i in range(8):
        ph = i / 8.0 * 2 * math.pi
        f = transform_sprite_anchored(
            side, S,
            scale_x=1.0 + 0.03 * math.sin(ph),
            scale_y=1.0 - 0.03 * math.sin(ph),
            dy=-6 * abs(math.sin(ph)),
            base_scale=base_scale,
            shear_wave_amp=6.0,
            shear_wave_phase=ph,
            shear_start_frac=0.55,
        )
        idle_frames.append(add_glow_aura(f, (244, 201, 93), 0.14 + 0.05 * math.sin(ph), 10))
    save_anim_sequence(idle_frames, out_dir, src_dir / "animations", "boss_raja_tuyul_idle", R)

    # 2. Walk (8f)
    walk_frames: List[Image.Image] = []
    for i in range(8):
        ph = i / 8.0 * 2 * math.pi
        step = abs(math.sin(ph))
        f = transform_sprite_anchored(
            side, S,
            scale_x=1.0 + 0.04 * (1 - step),
            scale_y=1.0 - 0.04 * (1 - step),
            angle_deg=4.0 + math.sin(ph) * 4.5,
            dx=math.sin(ph) * 14,
            dy=-24 * step,
            base_scale=base_scale,
            shear_wave_amp=10.0,
            shear_wave_phase=ph,
            shear_start_frac=0.5,
        )
        walk_frames.append(f)
    save_anim_sequence(walk_frames, out_dir, src_dir / "animations", "boss_raja_tuyul_walk", R)

    # 3. Jump (6f)
    jump_frames: List[Image.Image] = []
    jump_cfg = [
        (1.12, 0.86, 4.0, 0),
        (0.92, 1.12, 8.0, -45),
        (0.95, 1.08, 6.0, -90),
        (0.98, 1.03, 2.0, -110),
        (1.01, 0.99, -2.0, -100),
        (1.03, 0.96, -5.0, -70),
    ]
    for sx, sy, ang, dy in jump_cfg:
        f = transform_sprite_anchored(side, S, scale_x=sx, scale_y=sy, angle_deg=ang, dy=dy, base_scale=base_scale)
        jump_frames.append(f)
    save_anim_sequence(jump_frames, out_dir, src_dir / "animations", "boss_raja_tuyul_jump", R)

    # 4. Landing (4f)
    land_frames: List[Image.Image] = []
    for i, (sx, sy) in enumerate([(1.18, 0.82), (1.10, 0.90), (1.03, 0.97), (1.00, 1.00)]):
        f = transform_sprite_anchored(side, S, scale_x=sx, scale_y=sy, base_scale=base_scale)
        if i < 3:
            f = add_dust_puff(f, i / 3.0, (225, 215, 240), y_frac=0.90)
        land_frames.append(f)
    save_anim_sequence(land_frames, out_dir, src_dir / "animations", "boss_raja_tuyul_landing", R)

    # 5. Attack Anticipation (6f)
    ant_frames: List[Image.Image] = []
    for i in range(6):
        t = i / 5.0
        f = transform_sprite_anchored(
            side, S,
            scale_x=1.0 - 0.08 * t,
            scale_y=1.0 + 0.10 * t,
            angle_deg=-15 * t,
            dx=-24 * t,
            dy=-30 * t,
            base_scale=base_scale,
            tint_rgb=(248, 214, 102),
            tint_strength=0.20 * t,
        )
        f = add_glow_aura(f, (244, 201, 93), 0.25 + 0.35 * t, 14)
        ant_frames.append(f)
    save_anim_sequence(ant_frames, out_dir, src_dir / "animations", "boss_raja_tuyul_attack_anticipation", R)

    # 6. Ground Slam (8f)
    slam_frames: List[Image.Image] = []
    for i in range(8):
        t = i / 7.0
        if t < 0.35:
            p = t / 0.35
            f = transform_sprite_anchored(
                side, S,
                scale_x=0.94 + 0.24 * p,
                scale_y=1.08 - 0.24 * p,
                angle_deg=-10 + 28 * p,
                dx=30 * p,
                dy=-30 * (1 - p),
                base_scale=base_scale,
            )
        else:
            p = (t - 0.35) / 0.65
            rec = math.sin(p * math.pi * 0.5)
            f = transform_sprite_anchored(
                side, S,
                scale_x=1.18 - 0.18 * rec,
                scale_y=0.84 + 0.16 * rec,
                angle_deg=18 * (1 - rec),
                dx=30 * (1 - rec),
                base_scale=base_scale,
            )
            f = add_gold_shockwave(f, p)
        slam_frames.append(f)
    save_anim_sequence(slam_frames, out_dir, src_dir / "animations", "boss_raja_tuyul_ground_slam", R)

    # 7. Summon Minions (10f)
    sum_frames: List[Image.Image] = []
    for i in range(10):
        t = i / 9.0
        ph = t * 2 * math.pi
        f = transform_sprite_anchored(
            front, S,
            scale_x=1.0 - 0.04 * math.sin(ph),
            scale_y=1.0 + 0.06 * math.sin(ph),
            dy=-20 * math.sin(t * math.pi),
            base_scale=base_scale,
            tint_rgb=(166, 237, 226),
            tint_strength=0.18 * math.sin(t * math.pi),
        )
        f = add_glow_aura(f, (166, 237, 226), 0.38 * math.sin(t * math.pi) + 0.12, 16)
        f = add_gold_sparkles(f, ph * 1.5, 6)
        sum_frames.append(f)
    save_anim_sequence(sum_frames, out_dir, src_dir / "animations", "boss_raja_tuyul_summon_minions", R)

    # 8. Phase Transition (12f)
    phase_frames: List[Image.Image] = []
    for i in range(12):
        t = i / 11.0
        ph = t * 4 * math.pi
        shake = math.sin(ph * 3) * 10 * math.sin(t * math.pi)
        f = transform_sprite_anchored(
            front, S,
            scale_x=1.0 + 0.08 * math.sin(t * math.pi),
            scale_y=1.0 + 0.08 * math.sin(t * math.pi),
            dx=shake,
            dy=-36 * math.sin(t * math.pi),
            base_scale=base_scale,
            tint_rgb=(180, 120, 235),
            tint_strength=0.35 * math.sin(t * math.pi),
        )
        f = add_glow_aura(f, (244, 201, 93), 0.55 * math.sin(t * math.pi) + 0.15, 20)
        f = add_gold_sparkles(f, ph, 8)
        phase_frames.append(f)
    save_anim_sequence(phase_frames, out_dir, src_dir / "animations", "boss_raja_tuyul_phase_transition", R)

    # 9. Stunned (6f)
    stun_frames: List[Image.Image] = []
    for i in range(6):
        ph = i / 6.0 * 2 * math.pi
        f = transform_sprite_anchored(
            front, S,
            scale_x=1.04,
            scale_y=0.94,
            angle_deg=math.sin(ph) * 8.0,
            dx=math.sin(ph) * 14,
            base_scale=base_scale,
        )
        f = add_dizzy_stars(f, ph)
        stun_frames.append(f)
    save_anim_sequence(stun_frames, out_dir, src_dir / "animations", "boss_raja_tuyul_stunned", R)

    # 10. Hurt (4f)
    hurt_frames: List[Image.Image] = []
    for i in range(4):
        t = i / 3.0
        f = transform_sprite_anchored(
            side, S,
            scale_x=0.92 + 0.08 * t,
            scale_y=1.08 - 0.08 * t,
            angle_deg=-15 * (1 - t),
            dx=-28 * (1 - t),
            base_scale=base_scale,
            tint_rgb=(255, 145, 175),
            tint_strength=0.45 * math.sin(t * math.pi),
        )
        hurt_frames.append(f)
    save_anim_sequence(hurt_frames, out_dir, src_dir / "animations", "boss_raja_tuyul_hurt", R)

    # 11. Defeated (12f)
    def_frames: List[Image.Image] = []
    for i in range(12):
        t = i / 11.0
        if t < 0.65:
            p = t / 0.65
            f = transform_sprite_anchored(
                front, S,
                scale_x=1.0 + 0.16 * p,
                scale_y=1.0 - 0.35 * p,
                angle_deg=18 * math.sin(p * math.pi * 2) - 40 * p,
                dy=16 * p,
                base_scale=base_scale,
            )
            f = add_dizzy_stars(f, t * 4 * math.pi)
        else:
            p = (t - 0.65) / 0.35
            f = transform_sprite_anchored(
                front, S,
                scale_x=1.16 * (1 - 0.4 * p),
                scale_y=0.65 * (1 - 0.4 * p),
                angle_deg=-40,
                dy=16,
                base_scale=base_scale,
                alpha_mul=max(0.0, 1.0 - p),
            )
            f = add_dust_puff(f, p, (240, 225, 250), y_frac=0.84)
        def_frames.append(f)
    save_anim_sequence(def_frames, out_dir, src_dir / "animations", "boss_raja_tuyul_defeated", R)

    # Extra Boss VFX & Arena Banner
    aura_img = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    ad = ImageDraw.Draw(aura_img)
    for r_step, col in [(220, (146, 104, 198, 45)), (170, (244, 201, 93, 75)), (120, (166, 237, 226, 95))]:
        ad.ellipse((256 - r_step, 256 - r_step, 256 + r_step, 256 + r_step), fill=col)
    aura_img = add_gold_sparkles(aura_img, 0.4, 10)
    aura_img.save(out_dir / "boss_raja_tuyul_aura.png")

    # Attack particles (coin + spirit orb + star + spark)
    p_frames = []
    for k in range(4):
        pf = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        pd = ImageDraw.Draw(pf)
        if k == 0:  # Gold coin
            pd.ellipse((24, 24, 104, 104), fill=(244, 201, 93, 255), outline=(57, 53, 79, 255), width=5)
            pd.rectangle((54, 54, 74, 74), fill=(57, 53, 79, 255))
        elif k == 1:  # Royal purple spirit orb
            pd.ellipse((20, 20, 108, 108), fill=(154, 114, 208, 120))
            pd.ellipse((34, 34, 94, 94), fill=(196, 166, 240, 255), outline=(57, 53, 79, 255), width=4)
        elif k == 2:  # Gold spark star
            pf = add_gold_sparkles(pf, 0.2, 1)
            pd = ImageDraw.Draw(pf)
            pd.ellipse((48, 48, 80, 80), fill=(255, 242, 178, 255), outline=(57, 53, 79, 255), width=4)
        else:  # Shockwave puff
            pd.ellipse((28, 40, 100, 98), fill=(235, 226, 248, 220), outline=(57, 53, 79, 255), width=4)
        p_frames.append(pf)
    pack_spritesheet(p_frames, columns=4, padding=4).save(out_dir / "boss_raja_tuyul_attack_particles.png")

    # Arena royal banner decoration
    banner = Image.new("RGBA", (256, 512), (0, 0, 0, 0))
    bd = ImageDraw.Draw(banner)
    bd.rounded_rectangle((32, 24, 224, 48), radius=12, fill=(138, 98, 66, 255), outline=(57, 53, 79, 255), width=5)
    bd.polygon([(52, 48), (204, 48), (204, 410), (128, 478), (52, 410)], fill=(92, 68, 120, 255), outline=(57, 53, 79, 255))
    bd.polygon([(66, 62), (190, 62), (190, 398), (128, 456), (66, 398)], outline=(244, 201, 93, 255), width=6)
    bd.ellipse((88, 160, 168, 240), fill=(244, 201, 93, 255), outline=(57, 53, 79, 255), width=5)
    bd.rectangle((116, 188, 140, 212), fill=(92, 68, 120, 255))
    banner.save(out_dir / "boss_raja_tuyul_arena_banner.png")


if __name__ == "__main__":
    build_raja_tuyul()
    print("Done building Raja Tuyul Boss!")
