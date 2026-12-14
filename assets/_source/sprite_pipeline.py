#!/usr/bin/env python3
"""
Reusable 2D sprite & asset post-processing pipeline for Poci: Jalan Pulang.
Handles:
- Exterior flood-fill background removal to clean RGBA transparency
- Anti-aliased dark-outline edge alpha unmixing (no white halo)
- Connected-component sprite segmentation (for multi-view & sprite sheets)
- Consistent bottom-center (or center) pivot normalization without cropping
- Source + runtime resizing and horizontal sprite-sheet packing
"""

from collections import deque
import math
import os
from pathlib import Path
from typing import List, Optional, Tuple
from PIL import Image, ImageChops, ImageDraw, ImageFilter


def detect_bg_color(img: Image.Image) -> Tuple[int, int, int]:
    """Estimate solid background color from the four corner patches."""
    rgb = img.convert("RGB")
    w, h = rgb.size
    samples = []
    patch = max(2, min(12, w // 40, h // 40))
    for cx, cy in [(0, 0), (w - patch, 0), (0, h - patch), (w - patch, h - patch)]:
        for y in range(cy, cy + patch):
            for x in range(cx, cx + patch):
                samples.append(rgb.getpixel((x, y)))
    samples.sort(key=lambda c: c[0] + c[1] + c[2])
    mid = samples[len(samples) // 2]
    return mid


def remove_solid_bg_exterior(
    img: Image.Image,
    bg_tol: int = 34,
    aa_band: int = 2,
    outline_rgb: Tuple[int, int, int] = (57, 53, 79),
) -> Image.Image:
    """
    Remove exterior-connected uniform background via BFS from image borders,
    then smoothly unmix anti-aliased edge pixels so there is zero white halo
    while preserving 100% of interior white/cream colors (like Poci's shroud).
    """
    rgba = img.convert("RGBA")
    w, h = rgba.size
    raw = rgba.tobytes()

    # Check if image already has real transparency on corners
    corner_alphas = [
        raw[(0 * w + 0) * 4 + 3],
        raw[(0 * w + (w - 1)) * 4 + 3],
        raw[((h - 1) * w + 0) * 4 + 3],
        raw[((h - 1) * w + (w - 1)) * 4 + 3],
    ]
    if max(corner_alphas) == 0:
        return rgba

    bg_r, bg_g, bg_b = detect_bg_color(rgba)
    tol_sq = bg_tol * bg_tol * 3

    # state: 0 = unvisited, 1 = exterior background
    bg_mask = bytearray(w * h)
    q = deque()

    def is_bg(idx: int) -> bool:
        off = idx * 4
        a = raw[off + 3]
        if a < 16:
            return True
        dr = raw[off] - bg_r
        dg = raw[off + 1] - bg_g
        db = raw[off + 2] - bg_b
        return (dr * dr + dg * dg + db * db) <= tol_sq

    # Seed from all 4 borders
    for x in range(w):
        top = x
        bot = (h - 1) * w + x
        if not bg_mask[top] and is_bg(top):
            bg_mask[top] = 1
            q.append(top)
        if not bg_mask[bot] and is_bg(bot):
            bg_mask[bot] = 1
            q.append(bot)
    for y in range(h):
        left = y * w
        right = y * w + (w - 1)
        if not bg_mask[left] and is_bg(left):
            bg_mask[left] = 1
            q.append(left)
        if not bg_mask[right] and is_bg(right):
            bg_mask[right] = 1
            q.append(right)

    while q:
        curr = q.popleft()
        cx = curr % w
        cy = curr // w
        if cx > 0:
            nxt = curr - 1
            if not bg_mask[nxt] and is_bg(nxt):
                bg_mask[nxt] = 1
                q.append(nxt)
        if cx + 1 < w:
            nxt = curr + 1
            if not bg_mask[nxt] and is_bg(nxt):
                bg_mask[nxt] = 1
                q.append(nxt)
        if cy > 0:
            nxt = curr - w
            if not bg_mask[nxt] and is_bg(nxt):
                bg_mask[nxt] = 1
                q.append(nxt)
        if cy + 1 < h:
            nxt = curr + w
            if not bg_mask[nxt] and is_bg(nxt):
                bg_mask[nxt] = 1
                q.append(nxt)

    # Build output buffer and unmix AA boundary band adjacent to bg_mask == 1
    out = bytearray(raw)
    for idx in range(w * h):
        if bg_mask[idx]:
            off = idx * 4
            out[off] = 0
            out[off + 1] = 0
            out[off + 2] = 0
            out[off + 3] = 0

    # Multi-ring AA unmixing for boundary pixels touching exterior bg
    bg_lum = 0.299 * bg_r + 0.587 * bg_g + 0.114 * bg_b
    out_lum = 0.299 * outline_rgb[0] + 0.587 * outline_rgb[1] + 0.114 * outline_rgb[2]
    denom = max(30.0, abs(bg_lum - out_lum))

    frontier = bytearray(bg_mask)
    for _ring in range(aa_band):
        next_frontier = bytearray(frontier)
        for y in range(h):
            row = y * w
            for x in range(w):
                idx = row + x
                if frontier[idx]:
                    continue
                # Check 8-neighborhood for exterior bg
                touches = False
                for dy in (-1, 0, 1):
                    ny = y + dy
                    if ny < 0 or ny >= h:
                        continue
                    nrow = ny * w
                    for dx in (-1, 0, 1):
                        nx = x + dx
                        if nx < 0 or nx >= w:
                            continue
                        if frontier[nrow + nx]:
                            touches = True
                            break
                    if touches:
                        break
                if not touches:
                    continue

                next_frontier[idx] = 1
                off = idx * 4
                r, g, b, a = out[off], out[off + 1], out[off + 2], out[off + 3]
                if a == 0:
                    continue
                # Distance from background color
                dist_bg = math.sqrt((r - bg_r) ** 2 + (g - bg_g) ** 2 + (b - bg_b) ** 2)
                max_dist = math.sqrt(
                    (outline_rgb[0] - bg_r) ** 2
                    + (outline_rgb[1] - bg_g) ** 2
                    + (outline_rgb[2] - bg_b) ** 2
                )
                if max_dist < 40.0:
                    max_dist = denom
                alpha_f = min(1.0, max(0.0, dist_bg / max(45.0, max_dist * 0.85)))
                if alpha_f < 0.98:
                    new_a = int(round(a * alpha_f))
                    if new_a < 10:
                        out[off] = 0
                        out[off + 1] = 0
                        out[off + 2] = 0
                        out[off + 3] = 0
                    else:
                        # De-spill background color from edge RGB
                        inv = 1.0 - alpha_f
                        nr = int(round((r - inv * bg_r) / max(0.15, alpha_f)))
                        ng = int(round((g - inv * bg_g) / max(0.15, alpha_f)))
                        nb = int(round((b - inv * bg_b) / max(0.15, alpha_f)))
                        out[off] = max(0, min(255, nr))
                        out[off + 1] = max(0, min(255, ng))
                        out[off + 2] = max(0, min(255, nb))
                        out[off + 3] = new_a
        frontier = next_frontier

    return Image.frombytes("RGBA", (w, h), bytes(out))


def find_sprite_bboxes(
    rgba: Image.Image,
    alpha_thresh: int = 20,
    min_area: int = 400,
    merge_gap: int = 8,
) -> List[Tuple[int, int, int, int]]:
    """
    Find connected foreground sprite bounding boxes (x0, y0, x1, y1),
    sorted left-to-right (or row-by-row if multi-row).
    """
    w, h = rgba.size
    alpha = rgba.getchannel("A").tobytes()
    visited = bytearray(w * h)
    boxes: List[Tuple[int, int, int, int]] = []

    for y in range(h):
        row = y * w
        for x in range(w):
            idx = row + x
            if visited[idx] or alpha[idx] < alpha_thresh:
                continue
            q = deque([idx])
            visited[idx] = 1
            min_x = max_x = x
            min_y = max_y = y
            count = 0
            while q:
                curr = q.popleft()
                count += 1
                cx = curr % w
                cy = curr // w
                if cx < min_x:
                    min_x = cx
                if cx > max_x:
                    max_x = cx
                if cy < min_y:
                    min_y = cy
                if cy > max_y:
                    max_y = cy
                for dy in (-1, 0, 1):
                    ny = cy + dy
                    if ny < 0 or ny >= h:
                        continue
                    nrow = ny * w
                    for dx in (-1, 0, 1):
                        nx = cx + dx
                        if nx < 0 or nx >= w:
                            continue
                        nidx = nrow + nx
                        if not visited[nidx] and alpha[nidx] >= alpha_thresh:
                            visited[nidx] = 1
                            q.append(nidx)
            if count >= min_area:
                boxes.append((min_x, min_y, max_x + 1, max_y + 1))

    # Merge nearby boxes (e.g. detached small particle or eyebrow) within merge_gap
    merged = True
    while merged:
        merged = False
        new_boxes = []
        used = [False] * len(boxes)
        for i in range(len(boxes)):
            if used[i]:
                continue
            ax0, ay0, ax1, ay1 = boxes[i]
            for j in range(i + 1, len(boxes)):
                if used[j]:
                    continue
                bx0, by0, bx1, by1 = boxes[j]
                if (
                    ax0 - merge_gap <= bx1
                    and bx0 - merge_gap <= ax1
                    and ay0 - merge_gap <= by1
                    and by0 - merge_gap <= ay1
                ):
                    ax0 = min(ax0, bx0)
                    ay0 = min(ay0, by0)
                    ax1 = max(ax1, bx1)
                    ay1 = max(ay1, by1)
                    used[j] = True
                    merged = True
            new_boxes.append((ax0, ay0, ax1, ay1))
        boxes = new_boxes

    # Sort row-major with row tolerance
    if boxes:
        avg_h = sum(b[3] - b[1] for b in boxes) / len(boxes)
        row_tol = max(24.0, avg_h * 0.45)
        boxes.sort(key=lambda b: (int((b[1] + b[3]) * 0.5 // row_tol), b[0]))
    return boxes


def place_on_canvas(
    sprite: Image.Image,
    canvas_size: Tuple[int, int],
    target_height_ratio: float = 0.74,
    pivot: str = "bottom_center",
    bottom_padding_ratio: float = 0.08,
    reference_scale: Optional[float] = None,
) -> Tuple[Image.Image, float]:
    """
    Place a trimmed RGBA sprite onto a fixed-size transparent canvas with
    consistent bottom-center (or center) pivot and zero clipping.
    Returns (canvas_image, applied_scale).
    """
    bbox = sprite.getbbox()
    cw, ch = canvas_size
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    if not bbox:
        return canvas, 1.0

    cropped = sprite.crop(bbox)
    sw, sh = cropped.size

    if reference_scale is not None:
        scale = reference_scale
    else:
        max_h = ch * target_height_ratio
        max_w = cw * target_height_ratio
        scale = min(max_h / sh, max_w / sw)

    # Ensure never clipped inside canvas with safe margin
    safe_max_w = cw - 16
    safe_max_h = ch - 16
    if sw * scale > safe_max_w or sh * scale > safe_max_h:
        scale = min(safe_max_w / sw, safe_max_h / sh)

    nw = max(1, int(round(sw * scale)))
    nh = max(1, int(round(sh * scale)))
    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)

    if pivot == "bottom_center":
        px = (cw - nw) // 2
        bottom_y = ch - int(round(ch * bottom_padding_ratio))
        py = max(4, bottom_y - nh)
    else:
        px = (cw - nw) // 2
        py = (ch - nh) // 2

    canvas.alpha_composite(resized, (px, py))
    return canvas, scale


def pack_spritesheet(
    frames: List[Image.Image],
    columns: Optional[int] = None,
    padding: int = 4,
) -> Image.Image:
    """Pack fixed-size frames into an evenly spaced transparent PNG sprite sheet."""
    if not frames:
        raise ValueError("No frames to pack")
    fw, fh = frames[0].size
    cols = columns or len(frames)
    rows = math.ceil(len(frames) / cols)
    sheet_w = cols * fw + (cols + 1) * padding
    sheet_h = rows * fh + (rows + 1) * padding
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (0, 0, 0, 0))
    for idx, frame in enumerate(frames):
        r = idx // cols
        c = idx % cols
        x = padding + c * (fw + padding)
        y = padding + r * (fh + padding)
        sheet.alpha_composite(frame, (x, y))
    return sheet


if __name__ == "__main__":
    # Quick self-test
    test = Image.new("RGB", (256, 256), (255, 255, 255))
    d = ImageDraw.Draw(test)
    d.ellipse((64, 48, 192, 220), fill=(245, 242, 232), outline=(57, 53, 79), width=6)
    cleaned = remove_solid_bg_exterior(test)
    boxes = find_sprite_bboxes(cleaned)
    framed, sc = place_on_canvas(cleaned, (256, 256))
    assert cleaned.getpixel((0, 0))[3] == 0, "Corner must be transparent"
    assert cleaned.getpixel((128, 128))[3] == 255, "Interior white shroud must remain opaque!"
    assert len(boxes) == 1, f"Expected 1 bbox, got {len(boxes)}"
    print("sprite_pipeline.py self-test OK:", boxes, f"scale={sc:.3f}")
