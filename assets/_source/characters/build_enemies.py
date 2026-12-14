#!/usr/bin/env python3
"""
Process Nano Banana concept & animation sheets for Kuntilanak, Shadow Spirit,
and Genderuwo into consistent RGBA frames, sprite sheets, and _source archives.
"""

import math
import sys
from pathlib import Path
from typing import List, Tuple
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path("/home/kurob/code/games/poci-jalan-pulang")
SRC_CHARS = ROOT / "assets/_source/characters"
OUT_ENEMIES = ROOT / "assets/characters/enemies"
BRAIN_DIR = Path(
    "/home/kurob/.local/share/id.okuru.vanta/agy-accounts/sobirin/.gemini/antigravity-cli/brain/1228cbea-8e74-451f-91b6-4cb82c780a88"
)

sys.path.insert(0, str(ROOT / "assets/_source"))
sys.path.insert(0, str(SRC_CHARS))

from sprite_pipeline import place_on_canvas, remove_solid_bg_exterior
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


def add_claw_slash_arc(
    frame: Image.Image,
    progress: float,
    color: Tuple[int, int, int] = (166, 237, 226),
) -> Image.Image:
    """Add cute spooky glowing cel-shaded spirit slash arcs on attack frames."""
    w, h = frame.size
    out = frame.copy()
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    alpha = int(round(235 * math.sin(progress * math.pi)))
    if alpha <= 8:
        return out
    cx = int(w * (0.64 + 0.14 * progress))
    cy = int(h * 0.52)
    rx = int(w * 0.18)
    ry = int(h * 0.24)
    for off in (-int(h * 0.04), 0, int(h * 0.04)):
        d.arc(
            (cx - rx, cy - ry + off, cx + rx, cy + ry + off),
            start=-55,
            end=55,
            fill=color + (alpha,),
            width=max(3, w // 70),
        )
    out.alpha_composite(ov)
    return out


def add_ground_shockwave(
    frame: Image.Image,
    progress: float,
    color: Tuple[int, int, int] = (255, 209, 102),
) -> Image.Image:
    """Add ground impact shockwave ring and pebbles at bottom center."""
    w, h = frame.size
    out = frame.copy()
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    alpha = int(round(220 * (1.0 - progress)))
    if alpha <= 8:
        return out
    cx = w * 0.52
    cy = h * 0.90
    rx = w * (0.14 + 0.28 * progress)
    ry = h * (0.03 + 0.04 * progress)
    d.ellipse(
        (cx - rx, cy - ry, cx + rx, cy + ry),
        outline=color + (alpha,),
        width=max(3, w // 80),
    )
    for k in (-2, -1, 1, 2):
        px = cx + k * w * (0.06 + 0.10 * progress)
        py = cy - math.sin(progress * math.pi) * h * 0.08 - abs(k) * 4
        r = max(3, int(w * 0.016))
        d.ellipse((px - r, py - r, px + r, py + r), fill=(115, 96, 112, alpha), outline=(57, 53, 79, alpha))
    out.alpha_composite(ov)
    return out


def build_kuntilanak() -> None:
    print("Building Kuntilanak...")
    src_img = BRAIN_DIR / "kuntilanak_master_front_side_1797270729801.jpg"
    src_dir = SRC_CHARS / "enemies/kuntilanak"
    out_dir = OUT_ENEMIES / "kuntilanak"
    src_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    full_rgba, front, side = extract_front_side(src_img)
    full_rgba.save(src_dir / "kuntilanak_master_front_side.png")
    save_concept_trio(front, side, out_dir, src_dir, "enemy_kuntilanak", (512, 512), (1024, 512), 0.80)

    S = (512, 512)
    R = (256, 256)
    base_scale = compute_base_scale(side, S, 0.72)

    # 1. Floating Idle (8f)
    idle_frames: List[Image.Image] = []
    for i in range(8):
        ph = i / 8.0 * 2 * math.pi
        dy = -14 + math.sin(ph) * 14
        f = transform_sprite_anchored(
            side, S,
            scale_x=1.0 + 0.02 * math.cos(ph),
            scale_y=1.0 - 0.02 * math.cos(ph),
            angle_deg=math.sin(ph) * 2.5,
            dy=dy,
            base_scale=base_scale,
            shear_wave_amp=10.0,
            shear_wave_phase=ph,
            shear_start_frac=0.45,
        )
        idle_frames.append(add_glow_aura(f, (166, 237, 226), 0.16 + 0.06 * math.sin(ph), 8))
    save_anim_sequence(idle_frames, out_dir, src_dir / "animations", "enemy_kuntilanak_floating_idle", R)

    # 2. Floating Movement (8f)
    move_frames: List[Image.Image] = []
    for i in range(8):
        ph = i / 8.0 * 2 * math.pi
        dy = -16 + math.sin(ph) * 12
        f = transform_sprite_anchored(
            side, S,
            scale_x=1.03,
            scale_y=0.98,
            angle_deg=8.0 + math.sin(ph) * 2.5,
            dx=math.sin(ph) * 8,
            dy=dy,
            base_scale=base_scale,
            shear_wave_amp=16.0,
            shear_wave_phase=ph * 1.2,
            shear_start_frac=0.40,
        )
        move_frames.append(add_glow_aura(f, (166, 237, 226), 0.22, 9))
    save_anim_sequence(move_frames, out_dir, src_dir / "animations", "enemy_kuntilanak_floating_movement", R)

    # 3. Chase (6f)
    chase_frames: List[Image.Image] = []
    for i in range(6):
        ph = i / 6.0 * 2 * math.pi
        f = transform_sprite_anchored(
            side, S,
            scale_x=1.06,
            scale_y=0.95,
            angle_deg=15.0 + math.sin(ph) * 3.0,
            dx=6 + math.sin(ph) * 10,
            dy=-18 + math.cos(ph) * 10,
            base_scale=base_scale,
            shear_wave_amp=22.0,
            shear_wave_phase=ph * 1.5,
            shear_start_frac=0.35,
        )
        chase_frames.append(add_glow_aura(f, (166, 237, 226), 0.34, 12))
    save_anim_sequence(chase_frames, out_dir, src_dir / "animations", "enemy_kuntilanak_chase", R)

    # 4. Attack Anticipation (6f)
    ant_frames: List[Image.Image] = []
    for i in range(6):
        t = i / 5.0
        f = transform_sprite_anchored(
            side, S,
            scale_x=1.0 - 0.08 * t,
            scale_y=1.0 + 0.08 * t,
            angle_deg=-14.0 * t,
            dx=-18 * t,
            dy=-10 - 14 * t,
            base_scale=base_scale,
            shear_wave_amp=14.0,
            shear_wave_phase=t * math.pi,
            tint_rgb=(166, 237, 226),
            tint_strength=0.18 * t,
        )
        ant_frames.append(add_glow_aura(f, (166, 237, 226), 0.25 + 0.35 * t, 14))
    save_anim_sequence(ant_frames, out_dir, src_dir / "animations", "enemy_kuntilanak_attack_anticipation", R)

    # 5. Attack (8f)
    atk_frames: List[Image.Image] = []
    for i in range(8):
        t = i / 7.0
        lunge = math.sin(min(1.0, t * 1.3) * math.pi)
        f = transform_sprite_anchored(
            side, S,
            scale_x=1.0 + 0.12 * lunge,
            scale_y=1.0 - 0.06 * lunge,
            angle_deg=-10 + 30 * lunge,
            dx=-12 + 46 * lunge,
            dy=-14,
            base_scale=base_scale,
            shear_wave_amp=22.0,
            shear_wave_phase=t * 2 * math.pi,
        )
        f = add_glow_aura(f, (166, 237, 226), 0.45, 14)
        if 0.15 <= t <= 0.85:
            f = add_claw_slash_arc(f, (t - 0.15) / 0.70, (166, 237, 226))
        atk_frames.append(f)
    save_anim_sequence(atk_frames, out_dir, src_dir / "animations", "enemy_kuntilanak_attack", R)

    # 6. Hurt (4f)
    hurt_frames: List[Image.Image] = []
    for i in range(4):
        t = i / 3.0
        flash = math.sin(t * math.pi)
        f = transform_sprite_anchored(
            side, S,
            scale_x=0.92 + 0.08 * t,
            scale_y=1.08 - 0.08 * t,
            angle_deg=-16 * (1 - t),
            dx=-24 * (1 - t),
            dy=-14,
            base_scale=base_scale,
            tint_rgb=(255, 150, 175),
            tint_strength=0.45 * flash,
        )
        hurt_frames.append(f)
    save_anim_sequence(hurt_frames, out_dir, src_dir / "animations", "enemy_kuntilanak_hurt", R)

    # 7. Death (8f)
    death_frames: List[Image.Image] = []
    for i in range(8):
        t = i / 7.0
        f = transform_sprite_anchored(
            side, S,
            scale_x=1.0 - 0.35 * t,
            scale_y=1.0 + 0.18 * t,
            angle_deg=-18 * t,
            dy=-16 - 40 * t,
            base_scale=base_scale,
            alpha_mul=max(0.0, 1.0 - t ** 1.25),
            shear_wave_amp=26.0 * t + 8.0,
            shear_wave_phase=t * 3 * math.pi,
            tint_rgb=(205, 200, 235),
            tint_strength=0.5 * t,
        )
        if t > 0.15:
            f = add_dust_puff(f, (t - 0.15) / 0.85, (216, 212, 240), y_frac=0.65)
        death_frames.append(f)
    save_anim_sequence(death_frames, out_dir, src_dir / "animations", "enemy_kuntilanak_death", R)


def build_shadow_spirit() -> None:
    print("Building Shadow Spirit...")
    src_concept = BRAIN_DIR / "shadow_spirit_master_front_side_1797270765903.jpg"
    src_sheet = BRAIN_DIR / "shadow_spirit_move_sheet_1797270898739.jpg"
    src_dir = SRC_CHARS / "enemies/shadow_spirit"
    out_dir = OUT_ENEMIES / "shadow_spirit"
    src_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    full_rgba, front, side = extract_front_side(src_concept)
    full_rgba.save(src_dir / "shadow_spirit_master_front_side.png")
    save_concept_trio(front, side, out_dir, src_dir, "enemy_shadow_spirit", (512, 512), (1024, 512), 0.78)

    sheet_rgba = remove_solid_bg_exterior(Image.open(src_sheet), bg_tol=32)
    sheet_rgba.save(src_dir / "shadow_spirit_move_sheet_clean.png")
    w, h = sheet_rgba.size
    cw, ch = w // 4, h // 2
    poses: List[Image.Image] = []
    for r in range(2):
        for c in range(4):
            cell = sheet_rgba.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch))
            bb = cell.getbbox()
            poses.append(cell.crop(bb) if bb else cell)

    # Poses: 0=mist blob, 1=emerging eyes, 2=idle A, 3=idle B, 4=idle C/transition, 5=crawl low, 6=chase glide, 7=chase lunge
    S = (256, 256)
    R = (128, 128)
    base_scale = compute_base_scale(poses[2], S, 0.70)

    # 1. Spawn (8f)
    spawn_frames: List[Image.Image] = []
    spawn_seq = [
        (poses[0], 0.45, 0.65, 1.25, 0.70),
        (poses[0], 0.75, 0.85, 1.15, 0.90),
        (poses[0], 1.00, 1.05, 0.95, 1.00),
        (poses[1], 0.70, 0.95, 1.05, 0.95),
        (poses[1], 0.95, 1.04, 0.96, 1.00),
        (poses[2], 0.90, 1.06, 0.94, 1.00),
        (poses[2], 1.00, 1.00, 1.00, 1.00),
        (poses[3], 1.00, 0.98, 1.02, 1.00),
    ]
    for p, am, sx, sy, sc_mul in spawn_seq:
        f = transform_sprite_anchored(p, S, scale_x=sx, scale_y=sy, base_scale=base_scale * sc_mul, alpha_mul=am)
        spawn_frames.append(add_glow_aura(f, (166, 237, 226), 0.28 * am, 6))
    save_anim_sequence(spawn_frames, out_dir, src_dir / "animations", "enemy_shadow_spirit_spawn", R)

    # 2. Idle (6f)
    idle_poses = [poses[2], poses[2], poses[3], poses[3], poses[4], poses[2]]
    idle_frames: List[Image.Image] = []
    for i, p in enumerate(idle_poses):
        ph = i / 6.0 * 2 * math.pi
        f = transform_sprite_anchored(
            p, S,
            scale_x=1.0 + 0.03 * math.sin(ph),
            scale_y=1.0 - 0.03 * math.sin(ph),
            dy=-6 + math.sin(ph) * 6,
            base_scale=base_scale,
        )
        idle_frames.append(add_glow_aura(f, (166, 237, 226), 0.20 + 0.08 * math.sin(ph), 5))
    save_anim_sequence(idle_frames, out_dir, src_dir / "animations", "enemy_shadow_spirit_idle", R)

    # 3. Crawl (8f)
    crawl_frames: List[Image.Image] = []
    for i in range(8):
        ph = i / 8.0 * 2 * math.pi
        p = poses[5] if i % 4 != 3 else poses[4]
        f = transform_sprite_anchored(
            p, S,
            scale_x=1.04 + 0.05 * math.sin(ph),
            scale_y=0.96 - 0.04 * math.sin(ph),
            dx=math.sin(ph) * 6,
            dy=-2,
            base_scale=base_scale,
        )
        crawl_frames.append(add_glow_aura(f, (166, 237, 226), 0.22, 5))
    save_anim_sequence(crawl_frames, out_dir, src_dir / "animations", "enemy_shadow_spirit_crawl", R)

    # 4. Chase (8f)
    chase_frames: List[Image.Image] = []
    for i in range(8):
        ph = i / 8.0 * 2 * math.pi
        p = poses[6] if i % 2 == 0 else poses[7]
        f = transform_sprite_anchored(
            p, S,
            scale_x=1.06 + 0.03 * math.cos(ph),
            scale_y=0.95,
            angle_deg=4.0 * math.sin(ph),
            dx=4 + math.sin(ph) * 7,
            dy=-8 + math.cos(ph) * 6,
            base_scale=base_scale,
        )
        chase_frames.append(add_glow_aura(f, (166, 237, 226), 0.34, 7))
    save_anim_sequence(chase_frames, out_dir, src_dir / "animations", "enemy_shadow_spirit_chase", R)

    # 5. Attack (6f)
    atk_frames: List[Image.Image] = []
    for i in range(6):
        t = i / 5.0
        p = poses[4] if i < 2 else poses[7]
        lunge = math.sin(t * math.pi)
        f = transform_sprite_anchored(
            p, S,
            scale_x=0.90 + 0.22 * lunge,
            scale_y=1.08 - 0.10 * lunge,
            angle_deg=-10 + 18 * lunge,
            dx=-8 + 24 * lunge,
            dy=-8,
            base_scale=base_scale,
        )
        f = add_glow_aura(f, (166, 237, 226), 0.45, 8)
        if 0.2 <= t <= 0.85:
            f = add_claw_slash_arc(f, (t - 0.2) / 0.65, (166, 237, 226))
        atk_frames.append(f)
    save_anim_sequence(atk_frames, out_dir, src_dir / "animations", "enemy_shadow_spirit_attack", R)

    # 6. Hurt (4f)
    hurt_frames: List[Image.Image] = []
    for i in range(4):
        t = i / 3.0
        f = transform_sprite_anchored(
            poses[3], S,
            scale_x=0.88 + 0.12 * t,
            scale_y=1.10 - 0.10 * t,
            angle_deg=-15 * (1 - t),
            dx=-12 * (1 - t),
            dy=-6,
            base_scale=base_scale,
            tint_rgb=(255, 160, 185),
            tint_strength=0.45 * math.sin(t * math.pi),
        )
        hurt_frames.append(f)
    save_anim_sequence(hurt_frames, out_dir, src_dir / "animations", "enemy_shadow_spirit_hurt", R)

    # 7. Dissolve (8f)
    dissolve_frames: List[Image.Image] = []
    for i in range(8):
        t = i / 7.0
        p = poses[1] if i < 3 else poses[0]
        f = transform_sprite_anchored(
            p, S,
            scale_x=1.0 + 0.20 * t,
            scale_y=1.0 - 0.40 * t,
            dy=-4 - 16 * t,
            base_scale=base_scale,
            alpha_mul=max(0.0, 1.0 - t ** 1.2),
            shear_wave_amp=12.0 * t,
            shear_wave_phase=t * 3 * math.pi,
        )
        if t > 0.2:
            f = add_dust_puff(f, (t - 0.2) / 0.8, (130, 118, 168), y_frac=0.72)
        dissolve_frames.append(f)
    save_anim_sequence(dissolve_frames, out_dir, src_dir / "animations", "enemy_shadow_spirit_dissolve", R)


def build_genderuwo() -> None:
    print("Building Genderuwo...")
    src_img = BRAIN_DIR / "genderuwo_master_front_side_v2_1797270786252.jpg"
    src_dir = SRC_CHARS / "enemies/genderuwo"
    out_dir = OUT_ENEMIES / "genderuwo"
    src_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    full_rgba, front, side = extract_front_side(src_img)
    full_rgba.save(src_dir / "genderuwo_master_front_side.png")
    save_concept_trio(front, side, out_dir, src_dir, "enemy_genderuwo", (512, 512), (1024, 512), 0.80)

    S = (512, 512)
    R = (256, 256)
    base_scale = compute_base_scale(side, S, 0.74)

    # 1. Idle (8f) - heavy chest breath
    idle_frames: List[Image.Image] = []
    for i in range(8):
        ph = i / 8.0 * 2 * math.pi
        f = transform_sprite_anchored(
            side, S,
            scale_x=1.0 + 0.03 * math.sin(ph),
            scale_y=1.0 - 0.03 * math.sin(ph),
            base_scale=base_scale,
        )
        idle_frames.append(f)
    save_anim_sequence(idle_frames, out_dir, src_dir / "animations", "enemy_genderuwo_idle", R)

    # 2. Walk (8f) - heavy stomp cycle
    walk_frames: List[Image.Image] = []
    for i in range(8):
        ph = i / 8.0 * 2 * math.pi
        stomp = abs(math.sin(ph))
        f = transform_sprite_anchored(
            side, S,
            scale_x=1.0 + 0.04 * (1 - stomp),
            scale_y=1.0 - 0.04 * (1 - stomp),
            angle_deg=5.0 + math.sin(ph) * 4.0,
            dx=math.sin(ph) * 6,
            dy=-12 * stomp,
            base_scale=base_scale,
        )
        walk_frames.append(f)
    save_anim_sequence(walk_frames, out_dir, src_dir / "animations", "enemy_genderuwo_walk", R)

    # 3. Charge (8f) - fast aggressive lean
    charge_frames: List[Image.Image] = []
    for i in range(8):
        ph = i / 8.0 * 2 * math.pi
        hop = abs(math.sin(ph * 1.0))
        f = transform_sprite_anchored(
            side, S,
            scale_x=1.08,
            scale_y=0.94,
            angle_deg=15.0 + math.sin(ph) * 5.0,
            dx=10 + math.sin(ph) * 10,
            dy=-18 * hop,
            base_scale=base_scale,
        )
        if i in (0, 4):
            f = add_dust_puff(f, 0.35, (190, 175, 195), y_frac=0.92)
        charge_frames.append(f)
    save_anim_sequence(charge_frames, out_dir, src_dir / "animations", "enemy_genderuwo_charge", R)

    # 4. Attack Anticipation (6f)
    ant_frames: List[Image.Image] = []
    for i in range(6):
        t = i / 5.0
        f = transform_sprite_anchored(
            side, S,
            scale_x=1.0 - 0.08 * t,
            scale_y=1.0 + 0.12 * t,
            angle_deg=-16.0 * t,
            dx=-14 * t,
            dy=-16 * t,
            base_scale=base_scale,
            tint_rgb=(255, 209, 102),
            tint_strength=0.18 * t,
        )
        ant_frames.append(f)
    save_anim_sequence(ant_frames, out_dir, src_dir / "animations", "enemy_genderuwo_attack_anticipation", R)

    # 5. Slam Attack (8f)
    slam_frames: List[Image.Image] = []
    for i in range(8):
        t = i / 7.0
        if t < 0.35:
            p = t / 0.35
            f = transform_sprite_anchored(
                side, S,
                scale_x=0.94 + 0.22 * p,
                scale_y=1.08 - 0.24 * p,
                angle_deg=-12 + 30 * p,
                dx=20 * p,
                dy=-12 * (1 - p),
                base_scale=base_scale,
            )
        else:
            p = (t - 0.35) / 0.65
            rec = math.sin(p * math.pi * 0.5)
            f = transform_sprite_anchored(
                side, S,
                scale_x=1.16 - 0.16 * rec,
                scale_y=0.84 + 0.16 * rec,
                angle_deg=18 * (1 - rec),
                dx=20 * (1 - rec),
                base_scale=base_scale,
            )
            f = add_ground_shockwave(f, p, (255, 209, 102))
        slam_frames.append(f)
    save_anim_sequence(slam_frames, out_dir, src_dir / "animations", "enemy_genderuwo_slam_attack", R)

    # 6. Hurt (4f)
    hurt_frames: List[Image.Image] = []
    for i in range(4):
        t = i / 3.0
        f = transform_sprite_anchored(
            side, S,
            scale_x=0.92 + 0.08 * t,
            scale_y=1.06 - 0.06 * t,
            angle_deg=-14 * (1 - t),
            dx=-18 * (1 - t),
            base_scale=base_scale,
            tint_rgb=(255, 145, 165),
            tint_strength=0.45 * math.sin(t * math.pi),
        )
        hurt_frames.append(f)
    save_anim_sequence(hurt_frames, out_dir, src_dir / "animations", "enemy_genderuwo_hurt", R)

    # 7. Stunned (6f)
    stun_frames: List[Image.Image] = []
    for i in range(6):
        ph = i / 6.0 * 2 * math.pi
        f = transform_sprite_anchored(
            front, S,
            scale_x=1.0 + 0.04 * math.sin(ph),
            scale_y=0.95,
            angle_deg=math.sin(ph) * 8.0,
            dx=math.sin(ph) * 8,
            base_scale=base_scale,
        )
        f = add_dizzy_stars(f, ph)
        stun_frames.append(f)
    save_anim_sequence(stun_frames, out_dir, src_dir / "animations", "enemy_genderuwo_stunned", R)

    # 8. Death (10f)
    death_frames: List[Image.Image] = []
    for i in range(10):
        t = i / 9.0
        if t < 0.6:
            p = t / 0.6
            f = transform_sprite_anchored(
                side, S,
                scale_x=1.0 + 0.15 * p,
                scale_y=1.0 - 0.35 * p,
                angle_deg=-75 * p,
                dy=8 * p,
                base_scale=base_scale,
                alpha_mul=1.0,
            )
        else:
            p = (t - 0.6) / 0.4
            f = transform_sprite_anchored(
                side, S,
                scale_x=1.15,
                scale_y=0.65,
                angle_deg=-75,
                dy=8,
                base_scale=base_scale,
                alpha_mul=max(0.0, 1.0 - p),
            )
            f = add_dust_puff(f, p, (210, 200, 220), y_frac=0.84)
        death_frames.append(f)
    save_anim_sequence(death_frames, out_dir, src_dir / "animations", "enemy_genderuwo_death", R)


if __name__ == "__main__":
    build_kuntilanak()
    build_shadow_spirit()
    build_genderuwo()
    print("Done building Kuntilanak, Shadow Spirit, and Genderuwo!")
