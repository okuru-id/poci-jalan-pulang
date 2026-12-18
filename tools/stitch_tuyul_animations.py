"""Create horizontal sprite sheets from the rendered Tuyul animation frames."""
from pathlib import Path
from PIL import Image

OUT = Path(__file__).resolve().parents[1] / 'assets/characters/enemies/tuyul/blender_sprites'
COUNTS = {'idle': 6, 'walk': 8, 'run': 8, 'attack_anticipation': 4,
          'attack': 6, 'steal_spirit': 6, 'hurt': 4, 'stunned': 6, 'death': 8}
for anim, count in COUNTS.items():
    frames = [Image.open(OUT / f'tuyul_{anim}_{i:02}.png').convert('RGBA') for i in range(1, count + 1)]
    w, h = frames[0].size
    sheet = Image.new('RGBA', (w * count, h))
    for i, frame in enumerate(frames):
        if frame.size != (w, h):
            raise ValueError(f'Inconsistent size: {anim} frame {i + 1}')
        sheet.paste(frame, (w * i, 0))
    sheet.save(OUT / f'tuyul_{anim}_sheet.png')
