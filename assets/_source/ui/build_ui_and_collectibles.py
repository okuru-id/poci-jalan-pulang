#!/usr/bin/env python3
"""
Extracts the Nano Banana UI HUD component sheet into crisp transparent PNGs,
creates button pressed/disabled states, crafts matching mobile touch controls
and UI icons, and builds smooth multi-frame animated P0 collectibles
(Spirit Energy, Small Spirit Energy, Healing Heart) from the same master art.
"""

import math
import shutil
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ROOT = Path("/home/kurob/code/games/poci-jalan-pulang/assets")
sys.path.insert(0, str(ROOT / "_source"))
from sprite_pipeline import (
    find_sprite_bboxes,
    pack_spritesheet,
    place_on_canvas,
    remove_solid_bg_exterior,
)

RAW_ARTIFACT = Path(
    "/home/kurob/.local/share/id.okuru.vanta/agy-accounts/orbitmodems771/"
    ".gemini/antigravity-cli/brain/d3cdc33b-5fa6-4479-a2da-d02a54d56e93/"
    "ui_hud_pack_raw_v2_1797260116629.jpg"
)
SRC_UI = ROOT / "_source" / "ui" / "ui_hud_pack_raw.png"

OUTLINE = (57, 53, 79, 255)       # #39354F
NAVY_BG = (23, 26, 44, 195)       # #171A2C semi-transparent
NAVY_SURFACE = (48, 53, 76, 210)  # #30354C
CYAN = (166, 237, 226, 255)       # #A6EDE2
LAVENDER = (186, 164, 235, 255)   # #BAA4EB
GOLD = (244, 206, 133, 255)       # #F4CE85
CREAM = (247, 244, 238, 255)      # #F7F4EE


def add_soft_glow(img: Image.Image, color: tuple[int, int, int], radius: int = 12, strength: float = 0.55) -> Image.Image:
    w, h = img.size
    alpha = img.getchannel("A")
    glow_layer = Image.new("RGBA", (w, h), (*color, 0))
    glow_alpha = alpha.filter(ImageFilter.GaussianBlur(radius))
    glow_alpha = glow_alpha.point(lambda p: min(255, int(p * strength)))
    glow_layer.putalpha(glow_alpha)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(glow_layer)
    out.alpha_composite(img)
    return out


def make_pressed_variant(img: Image.Image) -> Image.Image:
    # Slightly darker, shifted down 3px, subtle vertical compression
    w, h = img.size
    dark = ImageEnhance.Brightness(img).enhance(0.84)
    nh = max(1, int(round(h * 0.94)))
    nw = max(1, int(round(w * 0.97)))
    shrunk = dark.resize((nw, nh), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(shrunk, ((w - nw) // 2, (h - nh) // 2 + 2))
    return out


def make_disabled_variant(img: Image.Image) -> Image.Image:
    desat = ImageEnhance.Color(img).enhance(0.25)
    dim = ImageEnhance.Brightness(desat).enhance(0.72)
    r, g, b, a = dim.split()
    a = a.point(lambda p: int(p * 0.72))
    return Image.merge("RGBA", (r, g, b, a))


def process_ui_sheet() -> tuple[Image.Image, Image.Image]:
    SRC_UI.parent.mkdir(parents=True, exist_ok=True)
    raw = Image.open(RAW_ARTIFACT).convert("RGB")
    raw.save(SRC_UI)

    cleaned = remove_solid_bg_exterior(raw, bg_tol=30, aa_band=2)
    boxes = find_sprite_bboxes(cleaned, alpha_thresh=20, min_area=1000, merge_gap=14)
    print(f"Detected {len(boxes)} UI components:", boxes)
    assert len(boxes) == 8, f"Expected 8 UI components, got {len(boxes)}"

    sprites = [cleaned.crop(b) for b in boxes]
    # Top row: 0=heart_full, 1=heart_empty, 2=spirit_orb, 3=counter_frame
    # Bottom row: 4=btn_primary, 5=btn_secondary, 6=btn_icon_circle, 7=panel_standard
    heart_full, heart_empty, spirit_orb, counter_frame, btn_pri, btn_sec, btn_circle, panel_std = sprites

    # Save HUD assets
    hud_dir = ROOT / "ui" / "hud"
    hud_dir.mkdir(parents=True, exist_ok=True)
    hf_128, _ = place_on_canvas(heart_full, (128, 128), target_height_ratio=0.84, pivot="center")
    he_128, _ = place_on_canvas(heart_empty, (128, 128), target_height_ratio=0.84, pivot="center")
    sp_128, _ = place_on_canvas(spirit_orb, (128, 128), target_height_ratio=0.86, pivot="center")
    cf_320, _ = place_on_canvas(counter_frame, (320, 112), target_height_ratio=0.88, pivot="center")

    hf_128.save(hud_dir / "ui_icon_heart_full.png")
    he_128.save(hud_dir / "ui_icon_heart_empty.png")
    sp_128.save(hud_dir / "ui_icon_spirit_energy.png")
    cf_320.save(hud_dir / "ui_hud_counter_bg.png")

    # Also place gameplay icons in assets/ui/icons/
    icons_dir = ROOT / "ui" / "icons"
    icons_dir.mkdir(parents=True, exist_ok=True)
    hf_128.save(icons_dir / "ui_icon_heart_full.png")
    he_128.save(icons_dir / "ui_icon_heart_empty.png")
    sp_128.save(icons_dir / "ui_icon_spirit_energy.png")

    # Save buttons (default, pressed, disabled)
    btn_dir = ROOT / "ui" / "buttons"
    btn_dir.mkdir(parents=True, exist_ok=True)
    bp, _ = place_on_canvas(btn_pri, (320, 112), target_height_ratio=0.86, pivot="center")
    bs, _ = place_on_canvas(btn_sec, (320, 112), target_height_ratio=0.86, pivot="center")
    bc, _ = place_on_canvas(btn_circle, (128, 128), target_height_ratio=0.88, pivot="center")

    bp.save(btn_dir / "ui_btn_primary_default.png")
    make_pressed_variant(bp).save(btn_dir / "ui_btn_primary_pressed.png")
    make_disabled_variant(bp).save(btn_dir / "ui_btn_primary_disabled.png")

    bs.save(btn_dir / "ui_btn_secondary_default.png")
    make_pressed_variant(bs).save(btn_dir / "ui_btn_secondary_pressed.png")
    make_disabled_variant(bs).save(btn_dir / "ui_btn_secondary_disabled.png")

    bc.save(btn_dir / "ui_btn_icon_circle_default.png")
    make_pressed_variant(bc).save(btn_dir / "ui_btn_icon_circle_pressed.png")

    # Save panel
    panel_dir = ROOT / "ui" / "panels"
    panel_dir.mkdir(parents=True, exist_ok=True)
    pn, _ = place_on_canvas(panel_std, (640, 440), target_height_ratio=0.92, pivot="center")
    pn.save(panel_dir / "ui_panel_standard.png")

    print("Saved HUD, buttons, and panel from Nano Banana master sheet.")
    return heart_full, spirit_orb


def build_animated_collectibles(heart_src: Image.Image, spirit_src: Image.Image) -> None:
    col_dir = ROOT / "collectibles"
    src_col = ROOT / "_source" / "collectibles"
    col_dir.mkdir(parents=True, exist_ok=True)
    src_col.mkdir(parents=True, exist_ok=True)

    # 1. Spirit Energy (8 frames: 128x128 source, 64x64 runtime)
    spirit_frames_src = []
    spirit_frames_rt = []
    for i in range(8):
        ang = 2.0 * math.pi * i / 8.0
        dy = int(round(math.sin(ang) * 7.0))
        sx = 1.0 + 0.055 * math.sin(ang + 0.5)
        sy = 1.0 - 0.055 * math.sin(ang + 0.5)
        glow_str = 0.45 + 0.28 * (0.5 + 0.5 * math.sin(ang))

        base, _ = place_on_canvas(spirit_src, (128, 128), target_height_ratio=0.68, pivot="center")
        nw = max(1, int(round(128 * sx)))
        nh = max(1, int(round(128 * sy)))
        warped = base.resize((nw, nh), Image.Resampling.LANCZOS)
        frame = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        frame.alpha_composite(warped, ((128 - nw) // 2, (128 - nh) // 2 + dy))
        frame = add_soft_glow(frame, (166, 237, 226), radius=10, strength=glow_str)

        # Add tiny orbiting spirit sparkle mote
        d = ImageDraw.Draw(frame)
        mx = int(64 + math.cos(ang) * 38)
        my = int(64 + math.sin(ang * 2.0) * 18 + dy)
        r = 3 if i % 2 == 0 else 4
        d.ellipse((mx - r, my - r, mx + r, my + r), fill=(247, 244, 238, 220))

        frame.save(src_col / f"collectible_spirit_0{i+1}.png")
        rt = frame.resize((64, 64), Image.Resampling.LANCZOS)
        rt.save(col_dir / f"collectible_spirit_0{i+1}.png")
        spirit_frames_src.append(frame)
        spirit_frames_rt.append(rt)

    pack_spritesheet(spirit_frames_src).save(src_col / "collectible_spirit_sheet.png")
    pack_spritesheet(spirit_frames_rt).save(col_dir / "collectible_spirit_sheet.png")

    # 2. Small Spirit Energy (6 frames: 128x128 source, 64x64 runtime)
    small_frames_src = []
    small_frames_rt = []
    for i in range(6):
        ang = 2.0 * math.pi * i / 6.0
        dy = int(round(math.sin(ang) * 6.0))
        sc = 0.50 + 0.05 * math.sin(ang)
        base, _ = place_on_canvas(spirit_src, (128, 128), target_height_ratio=sc, pivot="center")
        frame = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        frame.alpha_composite(base, (0, dy))
        frame = add_soft_glow(frame, (186, 164, 235), radius=9, strength=0.45 + 0.2 * math.sin(ang))
        frame.save(src_col / f"collectible_spirit_small_0{i+1}.png")
        rt = frame.resize((64, 64), Image.Resampling.LANCZOS)
        rt.save(col_dir / f"collectible_spirit_small_0{i+1}.png")
        small_frames_src.append(frame)
        small_frames_rt.append(rt)

    pack_spritesheet(small_frames_src).save(src_col / "collectible_spirit_small_sheet.png")
    pack_spritesheet(small_frames_rt).save(col_dir / "collectible_spirit_small_sheet.png")

    # 3. Healing Heart (6 frames: 128x128 source, 64x64 runtime — plump heartbeat bounce)
    heart_frames_src = []
    heart_frames_rt = []
    pulse_scales = [1.00, 1.09, 1.02, 1.12, 1.00, 0.96]
    for i, sc in enumerate(pulse_scales):
        ang = 2.0 * math.pi * i / 6.0
        dy = int(round(math.sin(ang) * 5.0))
        base, _ = place_on_canvas(heart_src, (128, 128), target_height_ratio=0.66 * sc, pivot="center")
        frame = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        frame.alpha_composite(base, (0, dy))
        frame = add_soft_glow(frame, (237, 166, 191), radius=10, strength=0.35 + 0.25 * (sc - 0.95) * 4.0)
        frame.save(src_col / f"collectible_heart_0{i+1}.png")
        rt = frame.resize((64, 64), Image.Resampling.LANCZOS)
        rt.save(col_dir / f"collectible_heart_0{i+1}.png")
        heart_frames_src.append(frame)
        heart_frames_rt.append(rt)

    pack_spritesheet(heart_frames_src).save(src_col / "collectible_heart_sheet.png")
    pack_spritesheet(heart_frames_rt).save(col_dir / "collectible_heart_sheet.png")
    print("Generated animated P0 collectibles (Spirit, Small Spirit, Healing Heart).")


def build_mobile_controls_and_icons() -> None:
    """Create crisp 4x supersampled rounded organic mobile touch controls & UI icons."""
    ctrl_dir = ROOT / "ui" / "controls"
    icons_dir = ROOT / "ui" / "icons"
    ctrl_dir.mkdir(parents=True, exist_ok=True)
    icons_dir.mkdir(parents=True, exist_ok=True)

    S = 512  # 4x supersampling -> 128x128 (or 160x160 for controls)

    def draw_control_base(accent: tuple[int, int, int, int]) -> Image.Image:
        img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        # Soft outer shadow
        d.ellipse((28, 36, S - 28, S - 20), fill=(15, 17, 30, 95))
        # Outer border ring
        d.ellipse((32, 32, S - 32, S - 32), fill=(57, 53, 79, 220))
        # Accent rim
        d.ellipse((46, 46, S - 46, S - 46), fill=(accent[0], accent[1], accent[2], 175))
        # Translucent navy center
        d.ellipse((62, 62, S - 62, S - 62), fill=(37, 41, 64, 185))
        # Subtle top crescent highlight
        d.arc((74, 74, S - 74, S - 74), start=210, end=330, fill=(247, 244, 238, 120), width=10)
        return img

    def draw_rounded_arrow(d: ImageDraw.ImageDraw, direction: str, color: tuple[int, int, int, int]) -> None:
        cx, cy = S // 2, S // 2
        if direction == "left":
            pts = [(cx - 72, cy), (cx + 38, cy - 72), (cx + 16, cy), (cx + 38, cy + 72)]
        elif direction == "right":
            pts = [(cx + 72, cy), (cx - 38, cy - 72), (cx - 16, cy), (cx - 38, cy + 72)]
        else:  # up / jump
            pts = [(cx, cy - 82), (cx - 74, cy + 28), (cx, cy + 4), (cx + 74, cy + 28)]
        d.polygon(pts, fill=color, outline=OUTLINE)
        # Soft rounded vertex caps via thick line
        for i in range(len(pts)):
            p1, p2 = pts[i], pts[(i + 1) % len(pts)]
            d.line([p1, p2], fill=OUTLINE, width=12, joint="curve")
        d.polygon(pts, fill=color)

    # Move Left & Move Right
    for name, dir_str in [("ui_ctrl_left.png", "left"), ("ui_ctrl_right.png", "right")]:
        img = draw_control_base(LAVENDER)
        d = ImageDraw.Draw(img)
        draw_rounded_arrow(d, dir_str, CREAM)
        img.resize((160, 160), Image.Resampling.LANCZOS).save(ctrl_dir / name)

    # Jump button (Spirit Cyan accent, larger feel)
    img = draw_control_base(CYAN)
    d = ImageDraw.Draw(img)
    draw_rounded_arrow(d, "up", CYAN)
    # Little bounce arc underneath arrow
    d.arc((184, 300, 328, 368), start=195, end=345, fill=CREAM, width=16)
    img.resize((176, 176), Image.Resampling.LANCZOS).save(ctrl_dir / "ui_ctrl_jump.png")

    # Ability button (Lavender/Cyan spirit sparkle)
    img = draw_control_base(LAVENDER)
    d = ImageDraw.Draw(img)
    cx, cy = S // 2, S // 2
    star = [
        (cx, cy - 86), (cx + 26, cy - 26), (cx + 86, cy), (cx + 26, cy + 26),
        (cx, cy + 86), (cx - 26, cy + 26), (cx - 86, cy), (cx - 26, cy - 26),
    ]
    d.polygon(star, fill=CYAN)
    for i in range(len(star)):
        d.line([star[i], star[(i + 1) % len(star)]], fill=OUTLINE, width=10)
    d.polygon(star, fill=CYAN)
    img.resize((160, 160), Image.Resampling.LANCZOS).save(ctrl_dir / "ui_ctrl_ability.png")

    # Interact button (Warm Gold lantern diamond)
    img = draw_control_base(GOLD)
    d = ImageDraw.Draw(img)
    cx, cy = S // 2, S // 2
    d.rounded_rectangle((cx - 42, cy - 56, cx + 42, cy + 48), radius=24, fill=GOLD, outline=OUTLINE, width=12)
    d.ellipse((cx - 18, cy - 22, cx + 18, cy + 18), fill=CREAM)
    d.arc((cx - 28, cy - 86, cx + 28, cy - 36), start=180, end=360, fill=CREAM, width=12)
    img.resize((160, 160), Image.Resampling.LANCZOS).save(ctrl_dir / "ui_ctrl_interact.png")

    # Pressed highlight ring
    ring = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(ring)
    d.ellipse((24, 24, S - 24, S - 24), outline=(166, 237, 226, 235), width=22)
    ring = add_soft_glow(ring, (166, 237, 226), radius=14, strength=0.7)
    ring.resize((176, 176), Image.Resampling.LANCZOS).save(ctrl_dir / "ui_ctrl_pressed_ring.png")

    # Clean matching UI navigation icons (128x128)
    def save_icon(name: str, draw_fn) -> None:
        im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        draw_fn(d)
        im.resize((128, 128), Image.Resampling.LANCZOS).save(icons_dir / name)

    # Play icon
    def ic_play(d):
        pts = [(160, 112), (384, 256), (160, 400)]
        d.polygon(pts, fill=CREAM, outline=OUTLINE)
        for i in range(3):
            d.line([pts[i], pts[(i + 1) % 3]], fill=OUTLINE, width=24)
        d.polygon(pts, fill=CREAM)

    # Pause icon
    def ic_pause(d):
        d.rounded_rectangle((136, 112, 224, 400), radius=32, fill=CREAM, outline=OUTLINE, width=18)
        d.rounded_rectangle((288, 112, 376, 400), radius=32, fill=CREAM, outline=OUTLINE, width=18)

    # Restart icon
    def ic_restart(d):
        d.arc((112, 112, 400, 400), start=35, end=315, fill=OUTLINE, width=64)
        d.arc((122, 122, 390, 390), start=40, end=310, fill=CREAM, width=38)
        pts = [(336, 92), (424, 172), (316, 198)]
        d.polygon(pts, fill=CREAM, outline=OUTLINE)

    # Home icon
    def ic_home(d):
        roof = [(96, 248), (256, 108), (416, 248)]
        d.rounded_rectangle((146, 224, 366, 400), radius=24, fill=CREAM, outline=OUTLINE, width=18)
        d.polygon(roof, fill=GOLD, outline=OUTLINE)
        for i in range(3):
            d.line([roof[i], roof[(i + 1) % 3]], fill=OUTLINE, width=18)
        d.polygon(roof, fill=GOLD)
        d.rounded_rectangle((222, 296, 290, 400), radius=16, fill=(57, 53, 79, 255))

    # Settings gear icon
    def ic_settings(d):
        cx, cy = 256, 256
        for k in range(8):
            a = k * math.pi / 4.0
            tx = cx + math.cos(a) * 144
            ty = cy + math.sin(a) * 144
            d.ellipse((tx - 42, ty - 42, tx + 42, ty + 42), fill=CREAM, outline=OUTLINE, width=14)
        d.ellipse((136, 136, 376, 376), fill=CREAM, outline=OUTLINE, width=16)
        d.ellipse((202, 202, 310, 310), fill=(48, 53, 76, 255), outline=OUTLINE, width=14)

    # Back arrow & Close X
    def ic_back(d):
        pts = [(112, 256), (252, 132), (252, 206), (396, 206), (396, 306), (252, 306), (252, 380)]
        d.polygon(pts, fill=CREAM, outline=OUTLINE)
        for i in range(len(pts)):
            d.line([pts[i], pts[(i + 1) % len(pts)]], fill=OUTLINE, width=16)
        d.polygon(pts, fill=CREAM)

    def ic_close(d):
        for p1, p2 in [((140, 140), (372, 372)), ((372, 140), (140, 372))]:
            d.line([p1, p2], fill=OUTLINE, width=68)
            d.line([p1, p2], fill=CREAM, width=40)

    save_icon("ui_icon_play.png", ic_play)
    save_icon("ui_icon_pause.png", ic_pause)
    save_icon("ui_icon_restart.png", ic_restart)
    save_icon("ui_icon_home.png", ic_home)
    save_icon("ui_icon_settings.png", ic_settings)
    save_icon("ui_icon_back.png", ic_back)
    save_icon("ui_icon_close.png", ic_close)
    print("Generated mobile touch controls & UI navigation icons.")


if __name__ == "__main__":
    heart_src, spirit_src = process_ui_sheet()
    build_animated_collectibles(heart_src, spirit_src)
    build_mobile_controls_and_icons()
