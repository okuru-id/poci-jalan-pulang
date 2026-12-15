#!/usr/bin/env python3
"""Post-process hasil txt2img World 2 (Colab) menjadi layer RGBA siap pakai.

Input : tools/colab/out_world2_bg/*.png (1920x1080)
Output: tools/colab/out_world2_bg/final/*.png (1920x1080 RGBA)
"""
from pathlib import Path
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "tools/colab/out_world2_bg"
OUT = RAW / "final"
OUT.mkdir(exist_ok=True)


def lum(r, g, b):
    return 0.299 * r + 0.587 * g + 0.114 * b


def key_white(path, lum_lo=175, lum_hi=222, sat_max=75):
    """Latar putih polos -> alpha; warna tepi di-decontaminate dari putih."""
    im = Image.open(path).convert("RGB")
    w, h = im.size
    px = im.load()
    out = Image.new("RGBA", (w, h))
    op = out.load()
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            mx, mn = max(r, g, b), min(r, g, b)
            sat = mx - mn
            L = lum(r, g, b)
            if sat < sat_max and L > lum_lo:
                a = 1.0 - min(1.0, (L - lum_lo) / (lum_hi - lum_lo))
                if a <= 0.02:
                    op[x, y] = (0, 0, 0, 0)
                else:
                    fr = int(max(0, min(255, (r - 255 * (1 - a)) / a)))
                    fg = int(max(0, min(255, (g - 255 * (1 - a)) / a)))
                    fb = int(max(0, min(255, (b - 255 * (1 - a)) / a)))
                    op[x, y] = (fr, fg, fb, int(255 * a))
            else:
                op[x, y] = (r, g, b, 255)
    return out


def lum_alpha(path, lo, hi):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    px = im.load()
    out = Image.new("RGBA", (w, h))
    op = out.load()
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            L = lum(r, g, b)
            a = max(0, min(255, int((L - lo) / (hi - lo) * 255)))
            op[x, y] = (r, g, b, a)
    return out


def fade_top(img, start=0.10, end=0.52):
    """Buat bagian atas layer lebih transparan agar langit/bulan tetap terbuka."""
    w, h = img.size
    al = img.getchannel("A").load()
    for y in range(h):
        t = (y / h - start) / (end - start)
        t = max(0.0, min(1.0, t))
        f = t * t * (3 - 2 * t)
        for x in range(w):
            al[x, y] = int(al[x, y] * f)
    return img


def soften(im, blur=2, darken=0.88):
    """Bikin layer siluet lebih lembut & menyatu dengan langit (tidak ramai)."""
    im = im.filter(ImageFilter.GaussianBlur(blur))
    r, g, b, a = im.split()
    r = r.point(lambda v: int(v * darken))
    g = g.point(lambda v: int(v * darken))
    b = b.point(lambda v: int(v * darken))
    return Image.merge("RGBA", (r, g, b, a))


def main():
    jobs = {
        "bg_forest_sky.png": lambda: Image.open(RAW / "bg_forest_sky_n2.png").convert("RGBA"),
        "bg_forest_moonlight_rays.png": lambda: lum_alpha(RAW / "bg_forest_moonlight_rays.png", 12, 95),
        "bg_forest_distant_bamboo.png": lambda: fade_top(key_white(RAW / "bg_forest_distant_bamboo_v2.png")),
        "bg_forest_dense_silhouettes.png": lambda: soften(key_white(RAW / "bg_forest_dense_silhouettes_v2.png")),
        "bg_forest_fog.png": lambda: lum_alpha(RAW / "bg_forest_fog.png", 12, 85),
        "bg_forest_foreground_leaves.png": lambda: key_white(RAW / "bg_forest_foreground_leaves_v2.png"),
    }
    for name, fn in jobs.items():
        img = fn()
        img.save(OUT / name)
        # coverage statistik alpha
        al = img.getchannel("A")
        hist = al.histogram()
        total = sum(hist)
        cov = sum(hist[1:]) / total * 100
        print(f"{name}: {img.size}, alpha coverage {cov:.1f}%")


if __name__ == "__main__":
    main()
