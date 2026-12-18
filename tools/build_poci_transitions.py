"""Run with python3, Pillow and Blender 5.0 to rebuild both Poci transitions."""

import base64
import io
import json
import os
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
ART = HERE.parent / "assets/characters/poci/source"
ROOT = ART / "spritesheets"
RATES = {"henshin": 16, "revert": 24}


def render(folder):
    for model in ("Poci.blend", "Poci_Marah.blend"):
        subprocess.run(
            [
                "blender",
                "-b",
                "--factory-startup",
                "--disable-autoexec",
                ART / model,
                "--python-exit-code",
                "1",
                "-P",
                HERE / "render_poci_transitions.py",
                "--",
                folder,
            ],
            check=True,
        )


def validate(img, size):
    if img.size != (size, size) or img.mode != "RGBA":
        raise ValueError(f"Unexpected frame {img.size} {img.mode}")
    alpha = img.getchannel("A")
    if alpha.getextrema() != (0, 255):
        raise ValueError("Missing transparency or opaque center")
    x, y, right, bottom = alpha.getbbox()
    if min(x, y, size - right, size - bottom) < 2:
        raise ValueError(f"Insufficient margin at {size}px, bounds {alpha.getbbox()}")


def sheet_path(clip, size):
    source = clip.get("sources", {}).get(str(size))
    return (ROOT / (source or f"{size}/{clip['file']}")).resolve()


def pack(folder):
    metadata = ROOT / "manifest.json"
    manifest = json.loads(metadata.read_text())
    preview = ROOT / "preview.html"
    html = preview.read_text()
    listing = re.search(r"const animations = (\[.*\]);", html)
    groups = json.loads(listing[1])
    # Use the same forest backdrop as the local gallery for the continuous loop.
    jpeg = re.search(r"data:image/jpeg;base64,([^)]+)", html)[1]
    forest = ImageOps.fit(Image.open(io.BytesIO(base64.b64decode(jpeg))), (512, 384))
    loop, durations = [], []
    outputs = {}
    for name, fps in RATES.items():
        info = next(a for a in manifest["animations"] if a["action"] == name)
        spec = {"frames": 16, "columns": 4, "rows": 4, "fps": fps}
        info.update(spec)
        info["generator"] = os.path.relpath(__file__, ROOT)
        info["effects"] = (
            "Layered flame meshes, reflected light and embers"
            if name == "henshin"
            else "Spiraling shroud mesh with woven edges and floating fibers"
        )
        item = next(g for g in groups if g["action"] == name)
        item["variants"][0].update(spec)
        frames = []
        for i in range(16):
            with Image.open(folder / f"{name}_{i:02d}.png") as frame:
                validate(frame, 512)
                frames.append(frame.copy())
                view = forest.copy()
                sprite = frame.resize((384, 384), Image.Resampling.LANCZOS)
                view.paste(sprite, (64, 0), sprite)
                loop.append(view)
                durations.append(round(1000 * (i + 1) / fps) - round(1000 * i / fps))
        durations[-1] += 750
        for size in (512, 256):
            sheet = Image.new("RGBA", (size * 4, size * 4))
            for i, frame in enumerate(frames):
                tile = frame.resize((size, size), Image.Resampling.LANCZOS)
                validate(tile, size)
                sheet.paste(tile, (i % 4 * size, i // 4 * size))
            dest = folder / str(size) / info["file"]
            dest.parent.mkdir(exist_ok=True, parents=True)
            sheet.save(dest, compress_level=5)
            outputs[dest] = sheet_path(info, size)
        info["technical_checks_passed"] = True
    loop[0].save(
        folder / "transisi.webp",
        save_all=True,
        append_images=loop[1:],
        duration=durations,
        loop=0,
        quality=91,
        method=5,
    )
    html = (
        html[: listing.start(1)]
        + json.dumps(groups, ensure_ascii=False)
        + html[listing.end(1) :]
    )
    (folder / "preview.html").write_text(html)
    (folder / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
    )
    for name in ("transisi.webp", "manifest.json", "preview.html"):
        outputs[folder / name] = ROOT / name
    for file, destination in outputs.items():
        destination.write_bytes(file.read_bytes())


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        render(Path(folder))
        pack(Path(folder))
