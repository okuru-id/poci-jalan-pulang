"""Rebuild the bite sheets using the original four-frame, 18 FPS layout."""

import json
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from build_poci_transitions import ART, HERE, ROOT, sheet_path, validate
from PIL import Image


def build(folder):
    metadata = ROOT / "manifest.json"
    doc = json.loads(metadata.read_text())
    clip = next(a for a in doc["animations"] if a["action"] == "bite")
    assert (clip["frames"], clip["columns"], clip["rows"], clip["fps"]) == (4, 4, 1, 18)
    subprocess.run(
        [
            "blender",
            "-b",
            "--factory-startup",
            "--disable-autoexec",
            ART / "Poci_Marah.blend",
            "--python-exit-code",
            "1",
            "-P",
            HERE / "render_poci_bite.py",
            "--",
            folder,
        ],
        check=True,
    )
    sheets = {}
    for size in (512, 256):
        sheet = Image.new("RGBA", (4 * size, size))
        for i in range(4):
            with Image.open(folder / f"bite_{i:02d}.png") as frame:
                validate(frame, 512)
                tile = frame.resize((size, size), Image.Resampling.LANCZOS)
                validate(tile, size)
                sheet.paste(tile, (i * size, 0))
        sheets[size] = sheet
    for size, sheet in sheets.items():
        sheet.save(sheet_path(clip, size), compress_level=5)
    clip["generator"] = os.path.relpath(__file__, ROOT)
    clip["technical_checks_passed"] = True
    metadata.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        build(Path(tmp))
