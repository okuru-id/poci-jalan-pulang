"""Stitch the three Genderuwo renders into one turnaround sheet.

Usage (system python, after tools/build_genderuwo_blender.py):
  python3 tools/stitch_genderuwo_turnaround.py
"""

import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, "art", "genderuwo")
NAMES = ["genderuwo.png", "genderuwo_side.png", "genderuwo_back.png"]
OUT = os.path.join(ART, "turnaround_genderuwo.png")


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
