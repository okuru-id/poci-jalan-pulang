"""Convert side renders to 128px, outlined sprite frames and horizontal sheets."""
from pathlib import Path
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
RAW = Path('/tmp/poci_tuyul_side_2d_raw')
OUT = ROOT / 'assets/characters/enemies/tuyul/blender_sprites_2d'
OUT.mkdir(parents=True, exist_ok=True)
COUNTS = {'idle': 6, 'walk': 8, 'run': 8, 'attack_anticipation': 4,
          'attack': 6, 'steal_spirit': 6, 'hurt': 4, 'stunned': 6, 'death': 8}

def convert(path):
    source = Image.open(path).convert('RGBA').resize((118, 118), Image.Resampling.LANCZOS)
    # Fixed color bands reduce the soft 3D shading while retaining material colors.
    lut = [min(255, round(i / 24) * 24) for i in range(256)]
    r, g, b, a = source.split()
    source = Image.merge('RGBA', (r.point(lut), g.point(lut), b.point(lut), a))
    canvas = Image.new('RGBA', (128, 128))
    canvas.alpha_composite(source, (5, 13))
    alpha = canvas.getchannel('A')
    outline = alpha.filter(ImageFilter.MaxFilter(3))
    result = Image.new('RGBA', canvas.size, (39, 39, 55, 0))
    result.putalpha(outline)
    result.alpha_composite(canvas)
    return result

for anim, count in COUNTS.items():
    paths = [RAW / f'tuyul_{anim}_{i:02}.png' for i in range(1, count + 1)]
    if not all(p.exists() for p in paths):
        continue
    sheet = Image.new('RGBA', (128 * count, 128))
    for i, p in enumerate(paths):
        frame = convert(p)
        frame.save(OUT / p.name)
        sheet.paste(frame, (i * 128, 0))
    sheet.save(OUT / f'tuyul_{anim}_sheet.png')
