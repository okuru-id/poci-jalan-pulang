"""Stitch the three Tuyul renders into one turnaround sheet.

Usage (system python, after tools/build_tuyul_blender.py):
  python3 tools/stitch_turnaround.py
"""

import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, "art", "tuyul")
NAMES = ["tuyul.png", "tuyul_side.png", "tuyul_back.png"]
OUT = os.path.join(ART, "turnaround_tuyul.png")


def main():
    imgs = [Image.open(os.path.join(ART, n)).convert("RGB") for n in NAMES]
    w = sum(i.width for i in imgs)
    h = max(i.height for i in imgs)
    sheet = Image.new("RGB", (w, h), (20, 28, 30))
    x = 0
    for i in imgs:
        sheet.paste(i, (x, 0))
        x += i.width
    sheet.save(OUT)
    print("STITCHED", OUT, sheet.size)


main()