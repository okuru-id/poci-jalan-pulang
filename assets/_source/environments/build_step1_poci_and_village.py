#!/usr/bin/env python3
"""
Step 1: Completes Poci character concept views (back, three-quarter, turnaround)
and all remaining World 1 (Kampung Sunyi) parallax backgrounds, buildings,
vegetation, and decorative props per ASSET_LIST.md Sections 3.2 & 8.1.
"""

import math
import shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageOps

ROOT = Path("/home/kurob/code/games/poci-jalan-pulang/assets")
POCI_CONCEPTS = ROOT / "characters/poci/concepts"
SRC_POCI_CONCEPTS = ROOT / "_source/characters/poci/concepts"

BG_DIR = ROOT / "backgrounds/village"
SRC_BG_DIR = ROOT / "_source/backgrounds/village"
ENV_DIR = ROOT / "environments/village"
SRC_ENV_DIR = ROOT / "_source/environments/village"
PROP_DIR = ROOT / "props/village"
SRC_PROP_DIR = ROOT / "_source/props/village"

OUTLINE = (57, 53, 79, 255)        # #39354F
POCI_OUTLINE = (43, 40, 58, 255)   # Exact outline sampled from char_poci_concept_front.png
CLOTH_MAIN = (245, 243, 230, 255)  # Exact shroud base sampled from char_poci_concept_front.png
CLOTH_SHAD = (214, 214, 228, 255)  # Soft lavender shroud shadow
CLOTH_HI = (255, 255, 250, 255)
FACE_COL = (199, 201, 216, 255)
FACE_SHAD = (172, 175, 196, 255)
EYE_DARK = (41, 38, 60, 255)
EYE_IRIS = (68, 62, 98, 255)
BLUSH_COL = (241, 165, 182, 230)

WOOD_DARK = (70, 54, 54, 255)
WOOD_MID = (98, 74, 68, 255)
WOOD_HI = (132, 100, 88, 255)
ROOF_DARK = (82, 48, 56, 255)
ROOF_MID = (108, 64, 70, 255)
ROOF_HI = (142, 88, 90, 255)
BAMBOO_DARK = (84, 114, 88, 255)
BAMBOO_MID = (122, 156, 114, 255)
BAMBOO_HI = (158, 190, 142, 255)
ROPE_COL = (217, 177, 118, 255)
LEAF_DARK = (46, 86, 78, 255)
LEAF_MID = (68, 122, 106, 255)
LEAF_HI = (102, 158, 134, 255)
STONE_DARK = (62, 66, 94, 255)
STONE_MID = (86, 92, 124, 255)
STONE_HI = (118, 124, 158, 255)
CLAY_DARK = (118, 68, 62, 255)
CLAY_MID = (156, 94, 80, 255)
CLAY_HI = (192, 124, 104, 255)
GOLD_GLOW = (244, 206, 133, 255)
CYAN_GLOW = (166, 237, 226, 255)
LAVENDER = (186, 164, 235, 255)


def save_asset(im: Image.Image, out_path: Path, src_path: Path, runtime_size: tuple[int, int] | None = None) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    src_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(src_path, optimize=True)
    if runtime_size and im.size != runtime_size:
        rt = im.resize(runtime_size, Image.Resampling.LANCZOS)
        rt.save(out_path, optimize=True)
    else:
        im.save(out_path, optimize=True)


def build_poci_missing_concepts() -> None:
    front = Image.open(POCI_CONCEPTS / "char_poci_concept_front.png").convert("RGBA")
    side = Image.open(POCI_CONCEPTS / "char_poci_concept_side.png").convert("RGBA")

    # 1. Back View (2048x2048) — mirrored front silhouette with closed shroud hood & natural cloth folds
    back = ImageOps.mirror(front.copy())
    bd = ImageDraw.Draw(back)
    # Paint closed back-of-head shroud over the oval hood opening (x=728..1320, y=622..1122)
    bd.ellipse((724, 616, 1324, 1122), fill=CLOTH_MAIN)

    # Soft cel-shaded lavender crescent along lower-left and lower rim of head shroud
    shade = Image.new("RGBA", (2048, 2048), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.ellipse((704, 580, 1344, 1134), fill=(214, 214, 228, 175))
    sd.ellipse((768, 540, 1356, 1076), fill=(0, 0, 0, 0))
    # Mask shade strictly to existing opaque head pixels above neck y=1132
    head_mask = Image.new("L", (2048, 2048), 0)
    hmd = ImageDraw.Draw(head_mask)
    hmd.ellipse((692, 520, 1356, 1132), fill=255)
    back_a = back.getchannel("A")
    shade_a = Image.composite(shade.getchannel("A"), Image.new("L", (2048, 2048), 0), head_mask)
    shade.putalpha(shade_a)
    back.alpha_composite(shade)

    # Gentle top-right cel highlight on back of head (init with white RGB + 0 alpha to avoid black fringe!)
    hi = Image.new("RGBA", (2048, 2048), (255, 255, 250, 0))
    hid = ImageDraw.Draw(hi)
    hid.ellipse((1050, 570, 1270, 780), fill=(255, 255, 250, 130))
    hi = hi.filter(ImageFilter.GaussianBlur(14))
    back.alpha_composite(hi)

    # Subtle hand-drawn cloth gather lines from top knot & neck gather matching side view
    bd = ImageDraw.Draw(back)
    bd.polygon([(995, 515), (945, 650), (975, 520)], fill=(214, 214, 228, 235))
    bd.polygon([(1052, 515), (1104, 645), (1074, 520)], fill=(214, 214, 228, 235))
    bd.arc((924, 504, 1028, 675), start=208, end=262, fill=POCI_OUTLINE, width=6)
    bd.arc((1020, 504, 1122, 675), start=278, end=332, fill=POCI_OUTLINE, width=6)
    bd.arc((830, 968, 1218, 1130), start=26, end=154, fill=(196, 196, 214, 220), width=9)

    save_asset(back, POCI_CONCEPTS / "char_poci_concept_back.png", SRC_POCI_CONCEPTS / "char_poci_concept_back.png")

    # 2. Three-Quarter View (2048x2048) — facing 45 deg right
    # Narrow back shroud slightly horizontally (0.95x) to match 3/4 turn volume, then carve 3/4 hood & face
    tq_base = back.crop((671, 267, 1376, 1864))
    bw, bh = tq_base.size
    nw = int(round(bw * 0.95))
    tq_resized = tq_base.resize((nw, bh), Image.Resampling.LANCZOS)
    tq = Image.new("RGBA", (2048, 2048), (0, 0, 0, 0))
    tq.alpha_composite(tq_resized, ((2048 - nw) // 2, 267))

    td = ImageDraw.Draw(tq)
    # 3/4 hood face opening shifted to right half of head
    hood_box = (878, 646, 1334, 1106)
    td.ellipse(hood_box, fill=FACE_COL, outline=POCI_OUTLINE, width=11)
    # Inner hood rim top/left cel shadow on face
    face_mask = Image.new("L", (2048, 2048), 0)
    ImageDraw.Draw(face_mask).ellipse((hood_box[0] + 8, hood_box[1] + 8, hood_box[2] - 8, hood_box[3] - 8), fill=255)
    rim_sh = Image.new("RGBA", (2048, 2048), (0, 0, 0, 0))
    rsd = ImageDraw.Draw(rim_sh)
    rsd.ellipse(hood_box, fill=FACE_SHAD)
    rsd.ellipse((hood_box[0] + 28, hood_box[1] + 34, hood_box[2] + 24, hood_box[3] + 16), fill=(0, 0, 0, 0))
    rim_sh.putalpha(Image.composite(rim_sh.getchannel("A"), Image.new("L", (2048, 2048), 0), face_mask))
    tq.alpha_composite(rim_sh)

    # Re-stroke crisp hood rim outline and outer shroud fold line
    td = ImageDraw.Draw(tq)
    td.ellipse(hood_box, outline=POCI_OUTLINE, width=11)
    td.arc((842, 620, 1344, 1128), start=125, end=245, fill=(204, 204, 220, 220), width=10)

    # Rosy cheeks in 3/4 perspective
    td.ellipse((916, 932, 998, 976), fill=BLUSH_COL)
    td.ellipse((1238, 926, 1304, 968), fill=BLUSH_COL)

    # Expressive chibi eyes (near left eye + foreshortened far right eye)
    def draw_poci_eye(cx: int, cy: int, rx: int, ry: int) -> None:
        td.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=EYE_DARK)
        # Soft lower iris glow
        td.ellipse((cx - int(rx * 0.68), cy - int(ry * 0.15), cx + int(rx * 0.68), cy + int(ry * 0.78)), fill=EYE_IRIS)
        td.ellipse((cx - int(rx * 0.45), cy - int(ry * 0.42), cx + int(rx * 0.45), cy + int(ry * 0.35)), fill=EYE_DARK)
        # Primary upper-left white specular highlight + secondary lower-right dot
        hx0, hy0 = cx - int(rx * 0.56), cy - int(ry * 0.62)
        td.ellipse((hx0, hy0, hx0 + int(rx * 0.58), hy0 + int(ry * 0.56)), fill=(255, 255, 255, 255))
        sx0, sy0 = cx + int(rx * 0.16), cy + int(ry * 0.22)
        td.ellipse((sx0, sy0, sx0 + int(rx * 0.28), sy0 + int(ry * 0.26)), fill=(255, 255, 255, 235))

    draw_poci_eye(1004, 864, 62, 72)
    draw_poci_eye(1224, 864, 48, 69)

    # Cute gentle 3/4 smile
    td.arc((1092, 948, 1168, 994), start=15, end=168, fill=POCI_OUTLINE, width=10)

    save_asset(tq, POCI_CONCEPTS / "char_poci_concept_three_quarter.png", SRC_POCI_CONCEPTS / "char_poci_concept_three_quarter.png")

    # 3. Character Turnaround Sheet (2048x2048 per Section 3.2 >= 2048x2048)
    turn = Image.new("RGBA", (2048, 2048), (0, 0, 0, 0))
    gd = ImageDraw.Draw(turn)
    # Subtle orthographic proportion guide lines (top knot, head top, eyes, neck, bottom knot)
    scale_f = 0.58
    y_offset = 460
    for ref_y in (267, 520, 864, 1126, 1864):
        gy = y_offset + int((ref_y - 267) * scale_f)
        gd.line([(72, gy), (1976, gy)], fill=(186, 164, 235, 95), width=3)

    poses = [front, tq, side, back]
    centers_x = [296, 782, 1266, 1752]
    for pose, cx in zip(poses, centers_x):
        bb = pose.getbbox()
        cr = pose.crop(bb)
        pw = int(round(cr.size[0] * scale_f))
        ph = int(round(cr.size[1] * scale_f))
        rs = cr.resize((pw, ph), Image.Resampling.LANCZOS)
        turn.alpha_composite(rs, (cx - pw // 2, y_offset))

    save_asset(turn, POCI_CONCEPTS / "char_poci_turnaround.png", SRC_POCI_CONCEPTS / "char_poci_turnaround.png")
    print("Built Poci back, three-quarter, and turnaround concept sheets.")


def build_village_missing_backgrounds() -> None:
    BG_DIR.mkdir(parents=True, exist_ok=True)
    for name in ("rice_fields", "distant_trees", "foreground_leaves"):
        filename = f"bg_village_{name}.png"
        shutil.copyfile(SRC_BG_DIR / filename, BG_DIR / filename)


def build_village_buildings_and_vegetation() -> None:
    # Export the illustrated 2x masters without modifying the originals.
    ENV_DIR.mkdir(parents=True, exist_ok=True)
    for stem in (
        "house_02", "house_03", "abandoned_house", "small_hut",
        "coconut_tree_01", "frangipani_tree_01",
    ):
        name = f"env_village_{stem}.png"
        with Image.open(SRC_ENV_DIR / name) as art:
            size = (art.width // 2, art.height // 2)
            art.resize(size, Image.Resampling.LANCZOS).save(ENV_DIR / name)

    # 4. Village gate (Gapura Kampung Sunyi with twin lanterns, 512x512)
    im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for px0, px1 in [(196, 326), (698, 828)]:
        d.rounded_rectangle((px0 - 24, 886, px1 + 24, 962), radius=14, fill=STONE_DARK, outline=OUTLINE, width=11)
        d.rounded_rectangle((px0, 340, px1, 896), radius=16, fill=CLAY_MID, outline=OUTLINE, width=11)
        d.rectangle((px0 + 16, 360, px0 + 42, 880), fill=CLAY_HI)
        for by in (470, 620, 770):
            d.rounded_rectangle((px0 - 16, by, px1 + 16, by + 34), radius=10, fill=STONE_MID, outline=OUTLINE, width=9)
    # Wooden crossbeam & pitched gapura roof crown
    d.rounded_rectangle((146, 294, 878, 354), radius=16, fill=WOOD_MID, outline=OUTLINE, width=11)
    g_roof = [(110, 306), (310, 168), (714, 168), (914, 306)]
    d.polygon(g_roof, fill=ROOF_MID)
    d.polygon([(180, 292), (330, 184), (694, 184), (844, 292)], fill=ROOF_HI)
    d.line(g_roof + [g_roof[0]], fill=OUTLINE, width=12)
    # Twin glowing hanging lanterns under gate
    for lx in (386, 638):
        d.line([(lx, 354), (lx, 412)], fill=OUTLINE, width=8)
        d.rounded_rectangle((lx - 30, 408, lx + 30, 482), radius=16, fill=GOLD_GLOW, outline=OUTLINE, width=9)
    save_asset(im, ENV_DIR / "env_village_gate.png", SRC_ENV_DIR / "env_village_gate.png", (512, 512))

    # 6. Wooden bridge (384x192)
    im = Image.new("RGBA", (768, 384), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for px in (96, 288, 480, 672):
        py_top = 116 - int(36 * math.sin(math.pi * (px - 96) / 576))
        d.rounded_rectangle((px - 16, py_top, px + 16, 340), radius=10, fill=WOOD_DARK, outline=OUTLINE, width=9)
    # Rope handrail
    rope_pts = [(96, 134 - int(36 * math.sin(math.pi * (x - 96) / 576))) for x in range(96, 680, 24)]
    d.line(rope_pts, fill=OUTLINE, width=16)
    d.line(rope_pts, fill=ROPE_COL, width=8)
    # Arched wooden deck planks
    for x in range(64, 704, 52):
        t = (x - 64) / 640.0
        ay = 250 - int(44 * math.sin(math.pi * t))
        d.rounded_rectangle((x, ay, x + 48, ay + 44), radius=10, fill=WOOD_MID, outline=OUTLINE, width=8)
        d.rectangle((x + 8, ay + 8, x + 40, ay + 18), fill=WOOD_HI)
    save_asset(im, ENV_DIR / "env_village_wooden_bridge.png", SRC_ENV_DIR / "env_village_wooden_bridge.png", (384, 192))

    # 7. Bamboo bridge (384x192)
    im = Image.new("RGBA", (768, 384), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for px in (104, 384, 664):
        d.rounded_rectangle((px - 16, 112, px + 16, 344), radius=12, fill=BAMBOO_DARK, outline=OUTLINE, width=9)
    d.line([(104, 136), (384, 114), (664, 136)], fill=OUTLINE, width=18)
    d.line([(104, 136), (384, 114), (664, 136)], fill=BAMBOO_HI, width=10)
    # Layered long horizontal bamboo culms + rattan ties
    for ry, col in [(232, BAMBOO_HI), (264, BAMBOO_MID)]:
        d.rounded_rectangle((56, ry, 712, ry + 34), radius=16, fill=col, outline=OUTLINE, width=9)
    for rx in range(136, 660, 124):
        d.rounded_rectangle((rx - 12, 224, rx + 12, 304), radius=8, fill=ROPE_COL, outline=OUTLINE, width=7)
    save_asset(im, ENV_DIR / "env_village_bamboo_bridge.png", SRC_ENV_DIR / "env_village_bamboo_bridge.png", (384, 192))

    # 8. Old well (256x320)
    im = Image.new("RGBA", (512, 640), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for px in (138, 374):
        d.rounded_rectangle((px - 14, 196, px + 14, 444), radius=8, fill=WOOD_DARK, outline=OUTLINE, width=9)
    # Cross winch & hanging bucket
    d.line([(138, 252), (374, 252)], fill=OUTLINE, width=16)
    d.line([(138, 252), (374, 252)], fill=WOOD_HI, width=8)
    d.line([(256, 252), (256, 356)], fill=ROPE_COL, width=7)
    d.polygon([(224, 356), (288, 356), (278, 412), (234, 412)], fill=WOOD_MID, outline=OUTLINE)
    d.line([(224, 356), (288, 356), (278, 412), (234, 412), (224, 356)], fill=OUTLINE, width=8)
    # Stone well base with moss
    d.rounded_rectangle((106, 424, 406, 588), radius=26, fill=STONE_MID, outline=OUTLINE, width=11)
    for sy in (476, 532):
        d.line([(114, sy), (398, sy)], fill=STONE_DARK, width=8)
    d.ellipse((126, 414, 240, 462), fill=LEAF_MID, outline=OUTLINE, width=8)
    # Small roof
    w_roof = [(78, 214), (256, 92), (434, 214)]
    d.polygon(w_roof, fill=ROOF_MID)
    d.polygon([(120, 204), (256, 110), (256, 204)], fill=ROOF_HI)
    d.line(w_roof + [w_roof[0]], fill=OUTLINE, width=11)
    save_asset(im, ENV_DIR / "env_village_old_well.png", SRC_ENV_DIR / "env_village_old_well.png", (256, 320))

    print("Built all Kampung Sunyi buildings and trees.")


def build_village_vegetation_and_props() -> None:
    # 1. Large bush (256x160)
    im = Image.new("RGBA", (512, 320), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for cx, cy, rx, ry in [(130, 224, 106, 74), (382, 224, 106, 74), (256, 178, 146, 108)]:
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=LEAF_DARK, outline=OUTLINE, width=10)
    for cx, cy, rx, ry in [(138, 212, 84, 56), (374, 212, 84, 56), (256, 162, 118, 82)]:
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=LEAF_MID)
    d.ellipse((196, 112, 316, 172), fill=LEAF_HI)
    for bx, by in [(126, 196), (222, 128), (308, 152), (386, 198)]:
        d.ellipse((bx - 12, by - 12, bx + 12, by + 12), fill=CYAN_GLOW, outline=OUTLINE, width=5)
    save_asset(im, PROP_DIR / "env_village_bush_large_01.png", SRC_PROP_DIR / "env_village_bush_large_01.png", (256, 160))

    # 2. Tall grass (128x128)
    im = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    blades = [(72, -32, 168, LEAF_DARK), (108, -14, 196, LEAF_MID), (144, 12, 188, LEAF_HI), (182, 34, 162, LEAF_MID)]
    for bx, tilt, bh, col in blades:
        pts = [(bx - 20, 236), (bx + tilt, 236 - bh), (bx + 20, 236)]
        d.polygon(pts, fill=col)
        d.line(pts + [pts[0]], fill=OUTLINE, width=8)
    save_asset(im, PROP_DIR / "env_village_tall_grass_01.png", SRC_PROP_DIR / "env_village_tall_grass_01.png", (128, 128))

    # 3. Small grass (128x96)
    im = Image.new("RGBA", (256, 192), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for bx, tilt, bh, col in [(84, -22, 98, LEAF_DARK), (128, 4, 118, LEAF_HI), (170, 26, 94, LEAF_MID)]:
        pts = [(bx - 18, 174), (bx + tilt, 174 - bh), (bx + 18, 174)]
        d.polygon(pts, fill=col)
        d.line(pts + [pts[0]], fill=OUTLINE, width=8)
    save_asset(im, PROP_DIR / "env_village_small_grass_01.png", SRC_PROP_DIR / "env_village_small_grass_01.png", (128, 96))

    # 4. Wild flowers (128x128)
    im = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for sx, tx, ty, col in [(86, 68, 108, CYAN_GLOW), (128, 128, 76, LAVENDER), (170, 188, 114, GOLD_GLOW)]:
        d.line([(sx, 232), (tx, ty)], fill=LEAF_MID, width=10)
        for k in range(5):
            ang = k * 2 * math.pi / 5
            px, py = tx + math.cos(ang) * 18, ty + math.sin(ang) * 18
            d.ellipse((px - 14, py - 14, px + 14, py + 14), fill=col, outline=OUTLINE, width=6)
        d.ellipse((tx - 10, ty - 10, tx + 10, ty + 10), fill=(255, 250, 235, 255), outline=OUTLINE, width=4)
    save_asset(im, PROP_DIR / "env_village_wild_flowers_01.png", SRC_PROP_DIR / "env_village_wild_flowers_01.png", (128, 128))

    # 5. Fallen leaves (160x96)
    im = Image.new("RGBA", (320, 192), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for lx, ly, rx, ry, col in [
        (92, 138, 44, 20, (148, 104, 72, 255)),
        (168, 146, 52, 22, (124, 84, 64, 255)),
        (228, 134, 42, 18, LEAF_MID),
        (142, 122, 46, 20, (176, 132, 82, 255)),
    ]:
        d.ellipse((lx - rx, ly - ry, lx + rx, ly + ry), fill=col, outline=OUTLINE, width=7)
        d.line([(lx - rx + 10, ly), (lx + rx - 10, ly)], fill=OUTLINE, width=4)
    save_asset(im, PROP_DIR / "env_village_fallen_leaves_01.png", SRC_PROP_DIR / "env_village_fallen_leaves_01.png", (160, 96))

    # 6. Oil lantern (Lampu teplok, 128x160)
    im = Image.new("RGBA", (256, 320), (0, 0, 0, 0))
    gl = Image.new("RGBA", (256, 320), (244, 206, 133, 0))
    ImageDraw.Draw(gl).ellipse((36, 48, 220, 232), fill=(244, 206, 133, 105))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(20)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((74, 236, 182, 294), radius=20, fill=CLAY_MID, outline=OUTLINE, width=9)
    d.ellipse((82, 106, 174, 244), fill=(248, 228, 168, 235), outline=OUTLINE, width=9)
    d.polygon([(128, 138), (146, 184), (128, 210), (110, 184)], fill=(255, 250, 230, 255))
    d.rounded_rectangle((96, 82, 160, 114), radius=10, fill=STONE_DARK, outline=OUTLINE, width=8)
    save_asset(im, PROP_DIR / "env_village_oil_lantern_01.png", SRC_PROP_DIR / "env_village_oil_lantern_01.png", (128, 160))

    # 7. Hanging lantern (128x192)
    im = Image.new("RGBA", (256, 384), (0, 0, 0, 0))
    gl = Image.new("RGBA", (256, 384), (166, 237, 226, 0))
    ImageDraw.Draw(gl).ellipse((30, 110, 226, 310), fill=(166, 237, 226, 95))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(20)))
    d = ImageDraw.Draw(im)
    d.line([(128, 16), (128, 108)], fill=OUTLINE, width=9)
    d.polygon([(64, 146), (128, 98), (192, 146)], fill=WOOD_DARK, outline=OUTLINE)
    d.line([(64, 146), (128, 98), (192, 146), (64, 146)], fill=OUTLINE, width=9)
    d.rounded_rectangle((78, 144, 178, 276), radius=24, fill=GOLD_GLOW, outline=OUTLINE, width=9)
    d.polygon([(128, 174), (148, 220), (128, 248), (108, 220)], fill=CYAN_GLOW)
    d.rounded_rectangle((84, 272, 172, 304), radius=10, fill=WOOD_DARK, outline=OUTLINE, width=8)
    save_asset(im, PROP_DIR / "env_village_hanging_lantern_01.png", SRC_PROP_DIR / "env_village_hanging_lantern_01.png", (128, 192))

    # 8. Wooden fence (256x128)
    im = Image.new("RGBA", (512, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for ry in (92, 176):
        d.rounded_rectangle((20, ry, 492, ry + 28), radius=10, fill=WOOD_DARK, outline=OUTLINE, width=8)
    for px in (68, 162, 256, 350, 444):
        pts = [(px - 22, 236), (px - 22, 58), (px, 32), (px + 22, 58), (px + 22, 236)]
        d.polygon(pts, fill=WOOD_MID)
        d.rectangle((px - 14, 62, px - 2, 228), fill=WOOD_HI)
        d.line(pts + [pts[0]], fill=OUTLINE, width=8)
    save_asset(im, PROP_DIR / "env_village_wooden_fence_01.png", SRC_PROP_DIR / "env_village_wooden_fence_01.png", (256, 128))

    # 9. Wooden crate (128x128)
    im = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((34, 38, 222, 226), radius=18, fill=WOOD_MID, outline=OUTLINE, width=10)
    for py in (98, 160):
        d.line([(44, py), (212, py)], fill=WOOD_DARK, width=7)
    d.polygon([(52, 198), (196, 54), (212, 70), (68, 214)], fill=WOOD_HI, outline=OUTLINE)
    d.line([(52, 198), (196, 54), (212, 70), (68, 214), (52, 198)], fill=OUTLINE, width=7)
    d.rounded_rectangle((34, 38, 222, 226), radius=18, outline=OUTLINE, width=10)
    save_asset(im, PROP_DIR / "env_village_wooden_crate_01.png", SRC_PROP_DIR / "env_village_wooden_crate_01.png", (128, 128))

    # 10. Clay pot (Gerabah kendi, 128x128)
    im = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((54, 88, 202, 228), fill=CLAY_MID, outline=OUTLINE, width=10)
    d.ellipse((74, 108, 134, 178), fill=CLAY_HI)
    d.rounded_rectangle((84, 52, 172, 98), radius=14, fill=CLAY_MID, outline=OUTLINE, width=10)
    d.rounded_rectangle((74, 42, 182, 68), radius=12, fill=CLAY_HI, outline=OUTLINE, width=9)
    d.line([(62, 156), (194, 156)], fill=GOLD_GLOW, width=8)
    save_asset(im, PROP_DIR / "env_village_clay_pot_01.png", SRC_PROP_DIR / "env_village_clay_pot_01.png", (128, 128))

    # 11. Water jar (Gentong air, 128x160)
    im = Image.new("RGBA", (256, 320), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((42, 96, 214, 296), fill=CLAY_DARK, outline=OUTLINE, width=10)
    d.ellipse((56, 108, 192, 274), fill=CLAY_MID)
    d.ellipse((72, 126, 128, 214), fill=CLAY_HI)
    # Wooden lid & bamboo dipper handle
    d.line([(162, 96), (206, 38)], fill=OUTLINE, width=16)
    d.line([(162, 96), (206, 38)], fill=BAMBOO_HI, width=8)
    d.rounded_rectangle((62, 80, 194, 112), radius=14, fill=WOOD_MID, outline=OUTLINE, width=9)
    save_asset(im, PROP_DIR / "env_village_water_jar_01.png", SRC_PROP_DIR / "env_village_water_jar_01.png", (128, 160))

    # 12. Wooden barrel (128x160)
    im = Image.new("RGBA", (256, 320), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((48, 56, 208, 292), radius=46, fill=WOOD_MID, outline=OUTLINE, width=10)
    for vx in (94, 128, 162):
        d.line([(vx, 64), (vx, 284)], fill=WOOD_DARK, width=6)
    for by in (104, 232):
        d.rounded_rectangle((44, by, 212, by + 24), radius=8, fill=STONE_MID, outline=OUTLINE, width=8)
    save_asset(im, PROP_DIR / "env_village_wooden_barrel_01.png", SRC_PROP_DIR / "env_village_wooden_barrel_01.png", (128, 160))

    # 13. Broken cart (Gerobak kayu tua, 256x192)
    im = Image.new("RGBA", (512, 384), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cart_pts = [(76, 146), (376, 174), (360, 276), (92, 254)]
    d.polygon(cart_pts, fill=WOOD_MID)
    d.line(cart_pts + [cart_pts[0]], fill=OUTLINE, width=10)
    d.line([(368, 240), (474, 316)], fill=OUTLINE, width=18)
    d.line([(368, 240), (474, 316)], fill=WOOD_HI, width=9)
    # Spoked wooden wheel
    wx, wy, wr = 216, 278, 72
    d.ellipse((wx - wr, wy - wr, wx + wr, wy + wr), fill=WOOD_DARK, outline=OUTLINE, width=10)
    d.ellipse((wx - 48, wy - 48, wx + 48, wy + 48), fill=(36, 34, 54, 0))
    for k in range(6):
        ang = k * math.pi / 3
        d.line([(wx - math.cos(ang) * wr, wy - math.sin(ang) * wr), (wx + math.cos(ang) * wr, wy + math.sin(ang) * wr)], fill=OUTLINE, width=8)
    d.ellipse((wx - 20, wy - 20, wx + 20, wy + 20), fill=STONE_MID, outline=OUTLINE, width=8)
    save_asset(im, PROP_DIR / "env_village_broken_cart_01.png", SRC_PROP_DIR / "env_village_broken_cart_01.png", (256, 192))

    # 14. Large rocks (256x192)
    im = Image.new("RGBA", (512, 384), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((46, 118, 368, 348), radius=88, fill=STONE_MID, outline=OUTLINE, width=11)
    d.rounded_rectangle((84, 134, 316, 206), radius=38, fill=STONE_HI)
    d.rounded_rectangle((276, 188, 468, 348), radius=64, fill=STONE_DARK, outline=OUTLINE, width=11)
    d.ellipse((116, 102, 294, 170), fill=LEAF_MID, outline=OUTLINE, width=9)
    save_asset(im, PROP_DIR / "env_village_rocks_large_01.png", SRC_PROP_DIR / "env_village_rocks_large_01.png", (256, 192))

    # 15. Tree stump (192x160)
    im = Image.new("RGBA", (384, 320), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(56, 286), (108, 128), (276, 128), (328, 286)]
    d.polygon(pts, fill=WOOD_MID)
    d.line(pts + [pts[0]], fill=OUTLINE, width=10)
    d.ellipse((106, 98, 278, 158), fill=ROPE_COL, outline=OUTLINE, width=10)
    d.ellipse((136, 110, 248, 146), fill=WOOD_HI, outline=OUTLINE, width=5)
    # Cute glowing cyan mushroom on side
    d.rounded_rectangle((280, 224, 304, 278), radius=8, fill=(245, 243, 230, 255), outline=OUTLINE, width=6)
    d.chord((254, 192, 330, 256), start=180, end=360, fill=CYAN_GLOW, outline=OUTLINE, width=7)
    save_asset(im, PROP_DIR / "env_village_tree_stump_01.png", SRC_PROP_DIR / "env_village_tree_stump_01.png", (192, 160))

    # 16. Broken roof prop (256x160)
    im = Image.new("RGBA", (512, 320), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(48, 276), (174, 104), (368, 134), (464, 276)]
    d.polygon(pts, fill=ROOF_MID)
    d.polygon([(94, 260), (186, 122), (342, 146), (296, 260)], fill=ROOF_HI)
    d.line(pts + [pts[0]], fill=OUTLINE, width=10)
    d.ellipse((160, 98, 290, 152), fill=LEAF_MID, outline=OUTLINE, width=8)
    save_asset(im, PROP_DIR / "env_village_broken_roof_01.png", SRC_PROP_DIR / "env_village_broken_roof_01.png", (256, 160))

    # 17. Cobweb (128x128)
    im = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    web_col = (226, 222, 244, 195)
    for ang_deg in (0, 22, 45, 68, 90):
        ang = math.radians(ang_deg)
        d.line([(16, 16), (16 + math.cos(ang) * 216, 16 + math.sin(ang) * 216)], fill=web_col, width=6)
    for r in (64, 118, 176):
        d.arc((16 - r, 16 - r, 16 + r, 16 + r), start=0, end=90, fill=web_col, width=5)
    save_asset(im, PROP_DIR / "env_village_cobweb_01.png", SRC_PROP_DIR / "env_village_cobweb_01.png", (128, 128))

    print("Built all 17 missing Kampung Sunyi vegetation & decorative props.")


if __name__ == "__main__":
    build_poci_missing_concepts()
    build_village_missing_backgrounds()
    build_village_buildings_and_vegetation()
    build_village_vegetation_and_props()
