#!/usr/bin/env python3
"""
Step 1: Completes Poci character concept views (back, three-quarter, turnaround)
and all remaining World 1 (Kampung Sunyi) parallax backgrounds, buildings,
vegetation, and decorative props per ASSET_LIST.md Sections 3.2 & 8.1.
"""

import math
import random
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


def draw_seamless(canvas: Image.Image, fn, x: float, *args) -> None:
    W = canvas.size[0]
    for shift in (-W, 0, W):
        fn(canvas, x + shift, *args)


def build_village_missing_backgrounds() -> None:
    W, H = 1920, 1080

    # 1. Rice field silhouettes (terraced sawah reflecting pale moonlight & spirit cyan)
    rice = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(rice)
    terraces = [
        (765, 24, (33, 40, 70, 255), (120, 146, 182, 95)),
        (802, 20, (29, 36, 63, 255), (138, 182, 198, 105)),
        (842, 16, (25, 31, 56, 255), (166, 237, 226, 90)),
    ]
    for base_y, amp, earth_col, water_col in terraces:
        pts = []
        for x in range(0, W + 8, 8):
            th = 2.0 * math.pi * x / W
            y = base_y - amp * math.sin(th * 2.0 + base_y * 0.02) - (amp * 0.45) * math.cos(th * 4.0)
            pts.append((x, y))
        # Shimmering moonlit paddy water strips
        water_pts = [(x, y + 7) for x, y in pts] + [(W, H), (0, H)]
        d.polygon(pts + [(W, H), (0, H)], fill=earth_col)
        for k in range(8, len(pts) - 8, 22):
            x0, y0 = pts[k]
            x1, y1 = pts[min(len(pts) - 1, k + 12)]
            d.ellipse((x0, y0 + 5, x1, y0 + 18), fill=water_col)
        d.line(pts, fill=(64, 78, 114, 180), width=4)

    save_asset(rice, BG_DIR / "bg_village_rice_fields.png", SRC_BG_DIR / "bg_village_rice_fields.png")

    # 2. Distant trees silhouette layer
    trees = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def draw_banyan_silhouette(c: Image.Image, cx: float, by: float, sc: float) -> None:
        dd = ImageDraw.Draw(c)
        col = (27, 34, 60, 245)
        hi = (46, 58, 92, 180)
        dd.polygon([(cx - 18 * sc, by), (cx - 10 * sc, by - 110 * sc), (cx + 12 * sc, by - 110 * sc), (cx + 22 * sc, by)], fill=col)
        for ox, oy, rx, ry in [(-56, -120, 66, 46), (54, -116, 64, 44), (0, -152, 82, 56)]:
            dd.ellipse((cx + (ox - rx) * sc, by + (oy - ry) * sc, cx + (ox + rx) * sc, by + (oy + ry) * sc), fill=col)
            dd.arc((cx + (ox - rx) * sc, by + (oy - ry) * sc, cx + (ox + rx) * sc, by + (oy + ry) * sc), start=200, end=335, fill=hi, width=3)

    rng = random.Random(108)
    for tx in range(80, W, 190):
        draw_seamless(trees, draw_banyan_silhouette, tx + rng.randint(-24, 24), 855, rng.uniform(0.75, 1.15))
    save_asset(trees, BG_DIR / "bg_village_distant_trees.png", SRC_BG_DIR / "bg_village_distant_trees.png")

    # 3. Foreground overhanging leaves (upper corners framing, never blocking gameplay center!)
    fg_leaves = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fg_leaves)
    leaf_col = (16, 22, 38, 235)
    rim_col = (54, 86, 94, 165)
    fronds = [
        # Top-left canopy fronds
        [(0, 0), (240, 18), (310, 82), (160, 92), (0, 56)],
        [(0, 40), (190, 96), (235, 168), (95, 148), (0, 110)],
        [(60, 0), (390, 0), (430, 52), (260, 58)],
        # Top-right canopy fronds
        [(W, 0), (W - 250, 22), (W - 325, 88), (W - 165, 96), (W, 58)],
        [(W, 46), (W - 195, 104), (W - 240, 174), (W - 96, 152), (W, 118)],
        [(W - 60, 0), (W - 400, 0), (W - 440, 54), (W - 265, 60)],
    ]
    for poly in fronds:
        fd.polygon(poly, fill=leaf_col)
        fd.line(poly[1:4], fill=rim_col, width=3)
    fg_leaves = fg_leaves.filter(ImageFilter.GaussianBlur(1.2))
    save_asset(fg_leaves, BG_DIR / "bg_village_foreground_leaves.png", SRC_BG_DIR / "bg_village_foreground_leaves.png")
    print("Built 3 missing Kampung Sunyi parallax background layers.")


def build_village_buildings_and_vegetation() -> None:
    # --- BUILDINGS (saved in assets/environments/village/) ---

    # 1. Traditional wooden house 02 (Joglo two-tier roof with hanging lantern, 512x512)
    im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Stone & wood stilts
    for sx in (240, 420, 604, 784):
        d.rounded_rectangle((sx - 24, 830, sx + 24, 956), radius=8, fill=WOOD_DARK, outline=OUTLINE, width=10)
        d.rounded_rectangle((sx - 32, 924, sx + 32, 962), radius=10, fill=STONE_MID, outline=OUTLINE, width=9)
    # Veranda deck & main walls
    d.rounded_rectangle((210, 520, 814, 840), radius=18, fill=WOOD_MID, outline=OUTLINE, width=12)
    d.rectangle((224, 760, 800, 828), fill=WOOD_DARK)
    for px in range(290, 780, 85):
        d.line([(px, 532), (px, 760)], fill=WOOD_DARK, width=6)
    # Glowing carved door + side windows
    d.rounded_rectangle((454, 596, 570, 764), radius=16, fill=WOOD_DARK, outline=OUTLINE, width=10)
    d.rounded_rectangle((476, 620, 548, 700), radius=10, fill=GOLD_GLOW, outline=OUTLINE, width=8)
    for wx in (306, 718):
        d.rounded_rectangle((wx - 44, 604, wx + 44, 694), radius=12, fill=GOLD_GLOW, outline=OUTLINE, width=9)
        d.line([(wx, 604), (wx, 694)], fill=OUTLINE, width=7)
        d.line([(wx - 44, 649), (wx + 44, 649)], fill=OUTLINE, width=7)
    # Joglo lower wide roof + steep upper crown
    low_roof = [(116, 546), (256, 396), (768, 396), (908, 546)]
    top_roof = [(256, 404), (416, 224), (608, 224), (768, 404)]
    d.polygon(low_roof, fill=ROOF_MID, outline=OUTLINE)
    d.line(low_roof + [low_roof[0]], fill=OUTLINE, width=12)
    d.polygon(top_roof, fill=ROOF_MID)
    d.polygon([(290, 390), (426, 238), (598, 238), (734, 390)], fill=ROOF_HI)
    d.line(top_roof + [top_roof[0]], fill=OUTLINE, width=12)
    # Hanging porch lantern
    d.line([(210, 546), (210, 604)], fill=OUTLINE, width=7)
    d.rounded_rectangle((184, 600, 236, 662), radius=14, fill=GOLD_GLOW, outline=OUTLINE, width=8)
    save_asset(im, ENV_DIR / "env_village_house_02.png", SRC_ENV_DIR / "env_village_house_02.png", (512, 512))

    # 2. Traditional wooden house 03 (Cozy woven-bamboo bilik cottage, 512x512)
    im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for sx in (280, 460, 640, 744):
        d.rounded_rectangle((sx - 20, 842, sx + 20, 956), radius=8, fill=WOOD_DARK, outline=OUTLINE, width=10)
    d.rounded_rectangle((246, 540, 778, 852), radius=20, fill=(142, 118, 94, 255), outline=OUTLINE, width=12)
    # Woven bamboo bilik cross-hatch Band
    d.rectangle((258, 680, 766, 838), fill=(116, 94, 76, 255))
    for gx in range(280, 760, 44):
        d.line([(gx, 680), (gx, 838)], fill=OUTLINE, width=5)
    d.line([(258, 680), (766, 680)], fill=OUTLINE, width=9)
    # Round-top cozy window & bamboo awning
    d.rounded_rectangle((350, 586, 462, 676), radius=16, fill=GOLD_GLOW, outline=OUTLINE, width=9)
    d.rounded_rectangle((566, 586, 678, 766), radius=16, fill=WOOD_MID, outline=OUTLINE, width=10)
    # Steep curved thatched/bamboo gable roof
    roof3 = [(146, 566), (512, 236), (878, 566)]
    d.polygon(roof3, fill=(114, 88, 72, 255))
    d.polygon([(220, 546), (512, 266), (512, 546)], fill=(138, 108, 86, 255))
    d.line(roof3 + [roof3[0]], fill=OUTLINE, width=12)
    save_asset(im, ENV_DIR / "env_village_house_03.png", SRC_ENV_DIR / "env_village_house_03.png", (512, 512))

    # 3. Abandoned house (Cute spooky tilted wooden house with boarded window, moss & cyan spirit wisp, 512x512)
    im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for sx in (260, 440, 620, 770):
        d.rounded_rectangle((sx - 20, 840, sx + 20, 956), radius=8, fill=(54, 46, 58, 255), outline=OUTLINE, width=10)
    wall_pts = [(236, 536), (792, 558), (776, 852), (252, 852)]
    d.polygon(wall_pts, fill=(72, 62, 78, 255))
    d.line(wall_pts + [wall_pts[0]], fill=OUTLINE, width=12)
    # Faint cyan spooky glow inside cracked window + wooden X boards
    d.rounded_rectangle((330, 608, 456, 718), radius=12, fill=(92, 158, 162, 235), outline=OUTLINE, width=9)
    d.line([(316, 620), (470, 704)], fill=WOOD_HI, width=18)
    d.line([(316, 620), (470, 704)], fill=OUTLINE, width=6)
    d.line([(320, 708), (466, 616)], fill=WOOD_MID, width=18)
    # Sagging mossy roof
    ab_roof = [(134, 560), (350, 344), (674, 362), (890, 582)]
    d.polygon(ab_roof, fill=(68, 52, 68, 255))
    d.line(ab_roof + [ab_roof[0]], fill=OUTLINE, width=12)
    # Moss patches on roof
    d.ellipse((280, 336, 470, 412), fill=LEAF_MID, outline=OUTLINE, width=8)
    d.ellipse((620, 456, 790, 530), fill=LEAF_DARK, outline=OUTLINE, width=8)
    save_asset(im, ENV_DIR / "env_village_abandoned_house.png", SRC_ENV_DIR / "env_village_abandoned_house.png", (512, 512))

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

    # 5. Small wooden hut (Saung sawah gazebo, 384x384)
    im = Image.new("RGBA", (768, 768), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for sx in (196, 572):
        d.rounded_rectangle((sx - 18, 360, sx + 18, 708), radius=10, fill=BAMBOO_MID, outline=OUTLINE, width=10)
    d.rounded_rectangle((156, 548, 612, 594), radius=14, fill=WOOD_MID, outline=OUTLINE, width=10)
    for sx in (236, 532):
        d.rounded_rectangle((sx - 16, 590, sx + 16, 716), radius=8, fill=WOOD_DARK, outline=OUTLINE, width=10)
    s_roof = [(96, 386), (384, 146), (672, 386)]
    d.polygon(s_roof, fill=(122, 92, 68, 255))
    d.polygon([(156, 372), (384, 174), (384, 372)], fill=(152, 118, 86, 255))
    d.line(s_roof + [s_roof[0]], fill=OUTLINE, width=12)
    save_asset(im, ENV_DIR / "env_village_small_hut.png", SRC_ENV_DIR / "env_village_small_hut.png", (384, 384))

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

    # --- LARGE TREES (saved in assets/environments/village/) ---

    # 9. Coconut tree (384x512)
    im = Image.new("RGBA", (768, 1024), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Gracefully curved ringed palm trunk
    trunk_l, trunk_r = [], []
    for k in range(21):
        t = k / 20.0
        cy = 956 - t * 670
        cx = 360 + math.sin(t * 1.4) * 76
        hw = 34 - t * 14
        trunk_l.append((cx - hw, cy))
        trunk_r.append((cx + hw, cy))
    d.polygon(trunk_l + trunk_r[::-1], fill=WOOD_MID)
    for k in range(3, 19, 3):
        d.line([trunk_l[k], trunk_r[k]], fill=WOOD_DARK, width=6)
    d.line(trunk_l, fill=OUTLINE, width=10)
    d.line(trunk_r, fill=OUTLINE, width=10)
    tx, ty = 360 + math.sin(1.4) * 76, 286
    # Palm fronds
    for dx, dy, flen, col in [
        (-240, 40, 1.0, LEAF_DARK), (235, 55, 1.0, LEAF_DARK),
        (-215, -75, 1.0, LEAF_MID), (210, -68, 1.0, LEAF_MID),
        (-95, -145, 0.9, LEAF_HI), (105, -138, 0.9, LEAF_HI),
    ]:
        mx, my = tx + dx * 0.5, ty + dy * 0.5 - 52
        ex, ey = tx + dx, ty + dy + 42
        poly = [(tx, ty), (mx - 18, my - 32), (ex, ey), (mx + 14, my + 18)]
        d.polygon(poly, fill=col)
        d.line(poly + [poly[0]], fill=OUTLINE, width=9)
    # Cute cluster of coconuts
    for cx_c, cy_c in [(tx - 24, ty + 20), (tx + 22, ty + 24), (tx, ty + 40)]:
        d.ellipse((cx_c - 22, cy_c - 22, cx_c + 22, cy_c + 22), fill=(116, 82, 54, 255), outline=OUTLINE, width=8)
    save_asset(im, ENV_DIR / "env_village_coconut_tree_01.png", SRC_ENV_DIR / "env_village_coconut_tree_01.png", (384, 512))

    # 10. Frangipani / Kamboja tree (384x448)
    im = Image.new("RGBA", (768, 896), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Expressive organic branching trunk
    d.polygon([(334, 836), (356, 510), (220, 350), (254, 326), (384, 468), (512, 336), (546, 364), (416, 520), (442, 836)], fill=(108, 92, 98, 255))
    d.line([(334, 836), (356, 510), (220, 350), (254, 326), (384, 468), (512, 336), (546, 364), (416, 520), (442, 836)], fill=OUTLINE, width=10)
    # Lush canopy clusters
    for cx, cy, rx, ry, col in [
        (220, 304, 138, 96, LEAF_DARK), (542, 316, 134, 92, LEAF_DARK),
        (384, 236, 172, 118, LEAF_MID), (240, 286, 108, 72, LEAF_MID),
        (526, 298, 106, 70, LEAF_MID), (384, 212, 134, 84, LEAF_HI),
    ]:
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=col, outline=OUTLINE if col != LEAF_HI else None, width=9)
    # Iconic 5-petal white-gold kamboja blossoms
    for fx, fy in [(210, 276), (320, 198), (446, 216), (548, 296), (378, 288)]:
        for k in range(5):
            ang = k * 2 * math.pi / 5
            px, py = fx + math.cos(ang) * 16, fy + math.sin(ang) * 16
            d.ellipse((px - 12, py - 12, px + 12, py + 12), fill=(252, 248, 236, 255), outline=OUTLINE, width=4)
        d.ellipse((fx - 8, fy - 8, fx + 8, fy + 8), fill=GOLD_GLOW)
    save_asset(im, ENV_DIR / "env_village_frangipani_tree_01.png", SRC_ENV_DIR / "env_village_frangipani_tree_01.png", (384, 448))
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
