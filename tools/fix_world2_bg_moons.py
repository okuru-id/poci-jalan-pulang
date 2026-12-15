#!/usr/bin/env python3
"""Hapus bulan ganda dari layer background World 2 (sisakan bulan di layer sky)."""
import math, shutil, sys
from pathlib import Path
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets/_source/worlds/world-2-bamboo_forest/backgrounds"
RT = ROOT / "assets/worlds/world-2-bamboo_forest/backgrounds"
BACKUP = ROOT / "tools/backup_bg_moons"

def lum(r, g, b):
    return 0.299 * r + 0.587 * g + 0.114 * b

def clamp(v):
    return 0 if v < 0 else (255 if v > 255 else int(v))

def ring_base_color(px, w, h, cx, cy, r0):
    """Warna latar dominan (median) dari cincin di sekitar bulan."""
    cols = []
    band = range(r0 - 6, r0 + 14, 4)
    for i in range(180):
        th = 2 * math.pi * i / 180
        for r in band:
            x = int(round(cx + r * math.cos(th)))
            y = int(round(cy + r * math.sin(th)))
            if 0 <= x < w and 0 <= y < h:
                R, G, B, A = px[x, y]
                if A > 150:
                    cols.append((R, G, B))
    cols.sort(key=lambda c: lum(*c))
    mid = cols[len(cols) // 2]
    lo = max(0, len(cols) // 2 - len(cols) // 10)
    hi = min(len(cols), len(cols) // 2 + len(cols) // 10 + 1)
    pick = cols[lo:hi] or [mid]
    return (sum(c[0] for c in pick) // len(pick),
            sum(c[1] for c in pick) // len(pick),
            sum(c[2] for c in pick) // len(pick))

def erase_disc_fog(img, cx, cy, r, feather=6):
    px = img.load(); w, h = img.size
    for y in range(max(0, cy - r - feather), min(h, cy + r + feather)):
        for x in range(max(0, cx - r - feather), min(w, cx + r + feather)):
            d = math.hypot(x - cx, y - cy)
            if d < r:
                f = 1.0
            elif d < r + feather:
                f = 1.0 - (d - r) / feather
            else:
                continue
            R, G, B, A = px[x, y]
            px[x, y] = (R, G, B, clamp(A * (1.0 - f)))

def erase_moon_overlay(img, cx, cy, r, r_soft=14, keep_lum=95, clear_lum=125):
    """Layer overlay: buat piksel bulan transparan, siluet bambu gelap dipertahankan."""
    px = img.load(); w, h = img.size
    for y in range(max(0, cy - r - r_soft), min(h, cy + r + r_soft)):
        for x in range(max(0, cx - r - r_soft), min(w, cx + r + r_soft)):
            d = math.hypot(x - cx, y - cy)
            if d > r + r_soft:
                continue
            edge = 1.0 if d < r - r_soft else max(0.0, (r + r_soft - d) / (2 * r_soft))
            # only affect bright moon pixels; dark silhouettes stay
            R, G, B, A = px[x, y]
            L = lum(R, G, B)
            if L <= keep_lum:
                continue
            t = min(1.0, (L - keep_lum) / (clear_lum - keep_lum))
            px[x, y] = (R, G, B, clamp(A * (1.0 - edge * t)))

def replace_moon_with_fill(img, cx, cy, r, r_soft=12, ring_r=160, keep_lum=120, clear_lum=150, region_r=None):
    """Layer opaque: ganti piksel terang (bulan + glow) di sekitar bulan dengan warna latar dominan."""
    px = img.load(); w, h = img.size
    FR, FG, FB = ring_base_color(px, w, h, cx, cy, ring_r)
    print("  fill color", (FR, FG, FB), "at", (cx, cy))
    R0 = region_r if region_r else r + 60
    x0, y0 = max(0, cx - R0), max(0, cy - R0)
    x1, y1 = min(w, cx + R0 + 1), min(h, cy + R0 + 1)
    orig = img.crop((x0, y0, x1, y1)).load()
    ow, oh = x1 - x0, y1 - y0
    for yy in range(oh):
        y = y0 + yy
        for xx in range(ow):
            x = x0 + xx
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            if d > R0:
                continue
            R, G, B, A = orig[xx, yy]
            L = lum(R, G, B)
            if L <= keep_lum:
                continue
            t = min(1.0, (L - keep_lum) / (clear_lum - keep_lum))
            edge = 1.0 if d < R0 - r_soft else max(0.0, (R0 - d) / r_soft)
            m = t * edge
            px[x, y] = (clamp(R + (FR - R) * m), clamp(G + (FG - G) * m), clamp(B + (FB - B) * m), A)


def radial_fill_moon(img, cx, cy, r, r_soft=14, ring_r=210, region_r=230,
                      keep_lum=None, keep_red=None, replace_lum=None):
    """Isi area bulan dengan warna dari cincin sekitar (median per sudut, dihaluskan)."""
    px = img.load(); w, h = img.size
    n = 360
    raw = []
    for i in range(n):
        th = 2 * math.pi * i / n
        cols = []
        for rr in range(ring_r - 16, ring_r + 20, 4):
            x = int(round(cx + rr * math.cos(th)))
            y = int(round(cy + rr * math.sin(th)))
            if 0 <= x < w and 0 <= y < h:
                R, G, B, A = px[x, y]
                if A > 120:
                    cols.append((R, G, B))
        if cols:
            cols.sort(key=lambda c: lum(*c))
            raw.append(cols[len(cols) // 2])
        else:
            raw.append(raw[-1] if raw else (20, 60, 55))
    k = 40
    ring = []
    for i in range(n):
        acc = [0, 0, 0]
        for j in range(-k, k + 1):
            c = raw[(i + j) % n]
            acc[0] += c[0]; acc[1] += c[1]; acc[2] += c[2]
        m = 2 * k + 1
        ring.append((acc[0] // m, acc[1] // m, acc[2] // m))
    x0, y0 = max(0, cx - region_r), max(0, cy - region_r)
    x1, y1 = min(w, cx + region_r + 1), min(h, cy + region_r + 1)
    orig = img.crop((x0, y0, x1, y1)).load()
    ow, oh = x1 - x0, y1 - y0
    for yy in range(oh):
        y = y0 + yy
        for xx in range(ow):
            x = x0 + xx
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            if d > region_r:
                continue
            R, G, B, A = orig[xx, yy]
            L = lum(R, G, B)
            if keep_lum is not None and keep_red is not None:
                keep = (L <= keep_lum and R >= keep_red)
            elif keep_lum is not None:
                keep = L <= keep_lum
            elif keep_red is not None:
                keep = R >= keep_red
            else:
                keep = False
            if keep:
                continue
            edge = 1.0 if d < r else max(0.0, (region_r - d) / (region_r - r)) if region_r > r else 1.0
            th = math.atan2(dy, dx)
            sidx = int(round((th % (2 * math.pi)) / (2 * math.pi) * n)) % n
            FR, FG, FB = ring[sidx]
            m = edge
            px[x, y] = (clamp(R + (FR - R) * m), clamp(G + (FG - G) * m), clamp(B + (FB - B) * m), A)


def process(name, fn):
    for base in (SRC, RT):
        p = base / name
        bk = BACKUP / base.relative_to(ROOT) / name
        bk.parent.mkdir(parents=True, exist_ok=True)
        if not bk.exists():
            shutil.copy2(p, bk)
        im = Image.open(p).convert("RGBA")
        fn(im)
        im.save(p)
        print("updated", p)

if __name__ == "__main__":
    process("bg_forest_fog.png", lambda im: erase_disc_fog(im, 893, 300, 30, 6))
    process("bg_forest_moonlight_rays.png", lambda im: radial_fill_moon(im, 1445, 560, 170, ring_r=215, region_r=230, keep_lum=95, keep_red=24))
    process("bg_forest_distant_bamboo.png", lambda im: radial_fill_moon(im, 1145, 185, 118, ring_r=175, region_r=180, keep_lum=68, keep_red=20))
    process("bg_forest_foreground_leaves.png", lambda im: replace_moon_with_fill(im, 1028, 440, 172, 24, 240, keep_lum=70, clear_lum=105, region_r=280))
