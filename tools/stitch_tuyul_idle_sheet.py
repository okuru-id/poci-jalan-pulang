"""Combine rendered idle frames into a single horizontal RGBA sprite sheet."""
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[1]
out = root / 'assets/characters/enemies/tuyul/blender_sprites'
frames = [Image.open(out / f'tuyul_idle_{i:02}.png').convert('RGBA') for i in range(1, 7)]
w, h = frames[0].size
sheet = Image.new('RGBA', (w * len(frames), h))
for i, frame in enumerate(frames):
    if frame.size != (w, h):
        raise ValueError('Frame dimensions differ')
    sheet.paste(frame, (i * w, 0))
sheet.save(out / 'tuyul_idle_sheet.png')
