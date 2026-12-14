#!/usr/bin/env python3
"""
Shared character sprite extraction, deformation, VFX compositing, and
2x source -> runtime saving helpers for Poci: Jalan Pulang.
"""

import math
from pathlib import Path
from typing import Callable, List, Optional, Tuple
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

from sprite_pipeline import (
    find_sprite_bboxes,
    pack_spritesheet,
    place_on_canvas,
    remove_solid_bg_exterior,
)


def extract_front_side(
    src_path: Path,
    bg_tol: int = 32,
    merge_gap: int = 45,
) -> Tuple[Image.Image, Image.Image, Image.Image]:
    """Load a front+side concept sheet, remove white background, and return (full_rgba, front_rgba, side_rgba)."""
    im = Image.open(src_path)
    rgba = remove_solid_bg_exterior(im, bg_tol=bg_tol)
    boxes = find_sprite_bboxes(rgba, alpha_thresh=20, min_area=300, merge_gap=merge_gap)
    if len(boxes) < 2:
        w, h = rgba.size
        left = rgba.crop((0, 0, w // 2, h))
        right = rgba.crop((w // 2, 0, w, h))
        lb = left.getbbox()
        rb = right.getbbox()
        front = left.crop(lb) if lb else left
        side = right.crop(rb) if rb else right
    else:
        front = rgba.crop(boxes[0])
        side = rgba.crop(boxes[1])
    return rgba, front, side


def save_concept_trio(
    front: Image.Image,
    side: Image.Image,
    out_dir: Path,
    src_dir: Path,
    prefix: str,
    single_size: Tuple[int, int] = (512, 512),
    combo_size: Tuple[int, int] = (1024, 512),
    target_ratio: float = 0.80,
) -> None:
    """Save concept (front+side), concept_front, and concept_side to both runtime and _source."""
    out_dir.mkdir(parents=True, exist_ok=True)
    src_dir.mkdir(parents=True, exist_ok=True)

    f_canvas, scale = place_on_canvas(
        front, single_size, target_height_ratio=target_ratio, pivot="bottom_center", bottom_padding_ratio=0.07
    )
    # Use consistent height ratio so front and side share matching scale
    s_canvas, _ = place_on_canvas(
        side, single_size, target_height_ratio=target_ratio, pivot="bottom_center", bottom_padding_ratio=0.07
    )

    combo = Image.new("RGBA", combo_size, (0, 0, 0, 0))
    combo.alpha_composite(f_canvas, (0, 0))
    combo.alpha_composite(s_canvas, (single_size[0], 0))

    combo.save(out_dir / f"{prefix}_concept.png")
    f_canvas.save(out_dir / f"{prefix}_concept_front.png")
    s_canvas.save(out_dir / f"{prefix}_concept_side.png")

    # Save 2x or original masters in _source
    combo.save(src_dir / f"{prefix}_concept.png")
    f_canvas.save(src_dir / f"{prefix}_concept_front.png")
    s_canvas.save(src_dir / f"{prefix}_concept_side.png")


def transform_sprite_anchored(
    sprite: Image.Image,
    canvas_size: Tuple[int, int],
    scale_x: float = 1.0,
    scale_y: float = 1.0,
    angle_deg: float = 0.0,
    dx: float = 0.0,
    dy: float = 0.0,
    base_scale: Optional[float] = None,
    target_height_ratio: float = 0.72,
    bottom_padding_ratio: float = 0.08,
    alpha_mul: float = 1.0,
    tint_rgb: Optional[Tuple[int, int, int]] = None,
    tint_strength: float = 0.0,
    shear_wave_amp: float = 0.0,
    shear_wave_phase: float = 0.0,
    shear_start_frac: float = 0.45,
) -> Image.Image:
    """
    Place and smoothly deform a trimmed RGBA sprite onto a fixed canvas anchored at bottom-center.
    Supports squash & stretch, rotation, translation, bottom-hem wave flutter, tinting, and fade.
    """
    cw, ch = canvas_size
    out = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    bbox = sprite.getbbox()
    if not bbox or alpha_mul <= 0.01:
        return out

    cropped = sprite.crop(bbox)
    sw, sh = cropped.size
    if base_scale is None:
        base_scale = min((ch * target_height_ratio) / sh, (cw * target_height_ratio) / sw)

    nw = max(2, int(round(sw * base_scale * scale_x)))
    nh = max(2, int(round(sh * base_scale * scale_y)))
    # Clamp so sprite never clips
    max_w = cw - 12
    max_h = ch - 12
    if nw > max_w or nh > max_h:
        clamp = min(max_w / nw, max_h / nh)
        nw = max(2, int(round(nw * clamp)))
        nh = max(2, int(round(nh * clamp)))

    img = cropped.resize((nw, nh), Image.Resampling.LANCZOS)

    # Optional horizontal wave shear on lower body / hair / dress hem
    if abs(shear_wave_amp) > 0.05:
        pad_x = int(math.ceil(abs(shear_wave_amp))) + 2
        waved = Image.new("RGBA", (nw + 2 * pad_x, nh), (0, 0, 0, 0))
        start_y = int(nh * shear_start_frac)
        for y in range(nh):
            row_img = img.crop((0, y, nw, y + 1))
            if y >= start_y:
                t = (y - start_y) / max(1, nh - start_y)
                shift = int(round(math.sin(shear_wave_phase + t * math.pi * 1.4) * shear_wave_amp * (t ** 1.1)))
            else:
                shift = 0
            waved.alpha_composite(row_img, (pad_x + shift, y))
        img = waved
        nw, nh = img.size

    if abs(angle_deg) > 0.1:
        img = img.rotate(-angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
        nw, nh = img.size

    if tint_rgb is not None and tint_strength > 0.0:
        r, g, b, a = img.split()
        solid = Image.new("RGB", img.size, tint_rgb)
        rgb = img.convert("RGB")
        blended = Image.blend(rgb, solid, max(0.0, min(1.0, tint_strength)))
        br, bg, bb = blended.split()
        img = Image.merge("RGBA", (br, bg, bb, a))

    if alpha_mul < 0.999:
        r, g, b, a = img.split()
        a = a.point(lambda v: int(round(v * max(0.0, min(1.0, alpha_mul)))))
        img = Image.merge("RGBA", (r, g, b, a))

    px = int(round((cw - nw) / 2.0 + dx))
    bottom_y = ch - int(round(ch * bottom_padding_ratio)) + int(round(dy))
    py = bottom_y - nh

    # Safe clamp inside canvas
    px = max(2, min(cw - nw - 2, px))
    py = max(2, min(ch - nh - 2, py))

    out.alpha_composite(img, (px, py))
    return out


def compute_base_scale(
    sprite: Image.Image,
    canvas_size: Tuple[int, int],
    target_height_ratio: float = 0.72,
) -> float:
    """Compute uniform scale to fit sprite inside canvas_size at target_height_ratio."""
    bbox = sprite.getbbox()
    if not bbox:
        return 1.0
    cropped = sprite.crop(bbox)
    sw, sh = cropped.size
    cw, ch = canvas_size
    return min((ch * target_height_ratio) / sh, (cw * target_height_ratio) / sw)


def add_glow_aura(
    frame: Image.Image,
    glow_color: Tuple[int, int, int],
    intensity: float = 0.45,
    radius: int = 8,
) -> Image.Image:
    """Add a soft outer spirit aura behind the sprite silhouette."""
    alpha = frame.getchannel("A")
    blurred = alpha.filter(ImageFilter.GaussianBlur(radius))
    glow = Image.new("RGBA", frame.size, glow_color + (0,))
    glow_a = blurred.point(lambda v: int(round(min(255, v * intensity * 1.6))))
    glow.putalpha(glow_a)
    glow.alpha_composite(frame)
    return glow


def add_dizzy_stars(frame: Image.Image, phase: float, color: Tuple[int, int, int] = (255, 221, 102)) -> Image.Image:
    """Draw 3 orbiting chibi stars near the top of the character."""
    w, h = frame.size
    out = frame.copy()
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    cx = w * 0.5
    cy = h * 0.16
    rx = w * 0.17
    ry = h * 0.045
    r_star = max(3, int(round(w * 0.025)))
    for i in range(3):
        ang = phase + i * (2 * math.pi / 3)
        sx = cx + math.cos(ang) * rx
        sy = cy + math.sin(ang) * ry
        pts = []
        for k in range(8):
            a = k * math.pi / 4
            rad = r_star if k % 2 == 0 else r_star * 0.45
            pts.append((sx + math.cos(a) * rad, sy + math.sin(a) * rad))
        draw.polygon(pts, fill=color + (235,), outline=(57, 53, 79, 255))
    out.alpha_composite(overlay)
    return out


def add_dust_puff(
    frame: Image.Image,
    progress: float,
    color: Tuple[int, int, int] = (232, 228, 240),
    y_frac: float = 0.88,
) -> Image.Image:
    """Draw expanding cute cel-shaded smoke/dust puffs near bottom center."""
    w, h = frame.size
    out = frame.copy()
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    cx = w * 0.5
    cy = h * y_frac
    alpha = int(round(230 * (1.0 - progress * 0.7)))
    if alpha <= 5:
        return out
    for i in range(5):
        ang = (i / 5.0) * math.pi * 2 + progress * 0.6
        dist = w * (0.04 + 0.18 * progress)
        bx = cx + math.cos(ang) * dist
        by = cy + math.sin(ang) * dist * 0.45 - progress * h * 0.08
        rad = w * (0.06 + 0.05 * math.sin(progress * math.pi)) * (1.0 - 0.3 * progress)
        draw.ellipse(
            (bx - rad, by - rad, bx + rad, by + rad),
            fill=color + (alpha,),
            outline=(57, 53, 79, alpha),
            width=max(1, int(w / 128)),
        )
    out.alpha_composite(overlay)
    return out


def save_anim_sequence(
    src_frames: List[Image.Image],
    out_dir: Path,
    src_dir: Path,
    prefix: str,
    runtime_size: Tuple[int, int],
) -> None:
    """Save 2x source frames & sheet to src_dir, and downsampled runtime frames & sheet to out_dir."""
    out_dir.mkdir(parents=True, exist_ok=True)
    src_dir.mkdir(parents=True, exist_ok=True)

    rt_frames: List[Image.Image] = []
    for idx, sf in enumerate(src_frames, start=1):
        sf.save(src_dir / f"{prefix}_{idx:02d}.png")
        rf = sf.resize(runtime_size, Image.Resampling.LANCZOS) if sf.size != runtime_size else sf
        rf.save(out_dir / f"{prefix}_{idx:02d}.png")
        rt_frames.append(rf)

    src_sheet = pack_spritesheet(src_frames, columns=len(src_frames), padding=4)
    rt_sheet = pack_spritesheet(rt_frames, columns=len(rt_frames), padding=4)
    src_sheet.save(src_dir / f"{prefix}_sheet.png")
    rt_sheet.save(out_dir / f"{prefix}_sheet.png")
