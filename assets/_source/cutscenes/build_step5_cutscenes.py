#!/usr/bin/env python3
"""
Step 5: Builds all 16 Story & Cutscene illustrated scenes (6 Opening Story,
5 World Transitions, 5 Ending) at 1920x1080 with separate parallax-ready
layers (_bg.png, _char.png, _fx.png) plus full composited master (.png)
and zero embedded dialogue text per ASSET_LIST.md Section 19.
"""

import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path("/home/kurob/code/games/poci-jalan-pulang/assets")
CUT_DIR = ROOT / "cutscenes"
SRC_CUT = ROOT / "_source/cutscenes"

OUTLINE = (57, 53, 79, 255)
CYAN = (166, 237, 226)
LAVENDER = (186, 164, 235)
GOLD = (244, 206, 133)
PINK = (241, 165, 182)
CREAM = (247, 244, 238)


def save_cut(im: Image.Image, name: str) -> None:
    CUT_DIR.mkdir(parents=True, exist_ok=True)
    SRC_CUT.mkdir(parents=True, exist_ok=True)
    im.save(CUT_DIR / name, compress_level=6)
    im.save(SRC_CUT / name, compress_level=6)


def glow(size: tuple[int, int], bbox: tuple[int, int, int, int], rgb: tuple[int, int, int], alpha: int, blur: int = 36) -> Image.Image:
    gl = Image.new("RGBA", size, (*rgb, 0))
    ImageDraw.Draw(gl).ellipse(bbox, fill=(*rgb, alpha))
    return gl.filter(ImageFilter.GaussianBlur(blur))


def compose_world_bg(world: str) -> Image.Image:
    W, H = 1920, 1080
    bg = Image.new("RGBA", (W, H), (20, 24, 44, 255))
    layer_sets = {
        "village": [
            "backgrounds/village/bg_village_sky.png",
            "backgrounds/village/bg_village_clouds.png",
            "backgrounds/village/bg_village_mountains.png",
            "backgrounds/village/bg_village_distant_trees.png",
            "backgrounds/village/bg_village_far_houses.png",
            "backgrounds/village/bg_village_rice_fields.png",
            "backgrounds/village/bg_village_midground.png",
            "backgrounds/village/bg_village_fog.png",
        ],
        "bamboo_forest": [
            "backgrounds/bamboo_forest/bg_forest_sky.png",
            "backgrounds/bamboo_forest/bg_forest_distant_bamboo.png",
            "backgrounds/bamboo_forest/bg_forest_dense_silhouettes.png",
        ],
        "cemetery": [
            "backgrounds/cemetery/bg_cemetery_purple_sky.png",
            "backgrounds/cemetery/bg_cemetery_moonlight_clouds.png",
            "backgrounds/cemetery/bg_cemetery_distant.png",
        ],
        "ancient_temple": [
            "backgrounds/ancient_temple/bg_temple_mountains.png",
            "backgrounds/ancient_temple/bg_temple_moonlit_clouds.png",
            "backgrounds/ancient_temple/bg_temple_silhouettes.png",
            "backgrounds/ancient_temple/bg_temple_courtyard.png",
        ],
        "spirit_world": [
            "backgrounds/spirit_world/bg_spirit_celestial_sky.png",
            "backgrounds/spirit_world/bg_spirit_aurora.png",
            "backgrounds/spirit_world/bg_spirit_floating_islands.png",
            "backgrounds/spirit_world/bg_spirit_clouds.png",
        ],
    }
    for rel in layer_sets[world]:
        bg.alpha_composite(Image.open(ROOT / rel).convert("RGBA"))

    if world in ("village", "cemetery"):
        moon = Image.open(ROOT / "backgrounds/village/bg_village_moon.png").convert("RGBA").resize((360, 360), Image.Resampling.LANCZOS)
        bg.alpha_composite(moon, (1380, 48))

    # Story stage foreground hill (leaves lower 140px clean & readable for localized subtitle overlay!)
    d = ImageDraw.Draw(bg)
    ground_cols = {
        "village": (44, 82, 76, 255),
        "bamboo_forest": (42, 92, 80, 255),
        "cemetery": (62, 52, 92, 255),
        "ancient_temple": (112, 86, 72, 255),
        "spirit_world": (76, 138, 162, 255),
    }
    pts = [(0, 825), (560, 785), (1320, 815), (1920, 790), (1920, 1080), (0, 1080)]
    d.polygon(pts, fill=ground_cols[world])
    d.line(pts[:4], fill=OUTLINE, width=8)
    return bg


_POCI_FULL_FRONT: Image.Image | None = None


def fullbody_poci_with_expression(expr_path: Path) -> Image.Image:
    """Graft a 512x512 Poci expression's face smoothly onto full-body 2048x2048 Poci front sprite."""
    global _POCI_FULL_FRONT
    if _POCI_FULL_FRONT is None:
        _POCI_FULL_FRONT = Image.open(ROOT / "characters/poci/concepts/char_poci_concept_front.png").convert("RGBA")
    full = _POCI_FULL_FRONT.copy()
    expr = Image.open(expr_path).convert("RGBA")
    # Crop interior face oval from 512x512 expression (166, 238, 346, 378) -> 180x140
    face_crop = expr.crop((162, 234, 350, 382))
    # Resize ~2.82x to fit seamlessly inside 2048x2048 hood opening (center 1024, 882)
    fw, fh = 516, 406
    face_hi = face_crop.resize((fw, fh), Image.Resampling.LANCZOS)
    mask = Image.new("L", (fw, fh), 0)
    ImageDraw.Draw(mask).ellipse((10, 10, fw - 10, fh - 10), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(8))
    patch = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
    patch.paste(face_hi, (0, 0), mask)
    full.alpha_composite(patch, (1024 - fw // 2, 884 - fh // 2))
    return full


def paste_scaled(canvas: Image.Image, sprite_path: Path, cx: int, bottom_y: int, target_h: int, flip_x: bool = False) -> None:
    if "char_poci_expression_" in sprite_path.name:
        im = fullbody_poci_with_expression(sprite_path)
    else:
        im = Image.open(sprite_path).convert("RGBA")
    bb = im.getbbox()
    if not bb:
        return
    cr = im.crop(bb)
    if flip_x:
        cr = cr.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    sc = target_h / cr.size[1]
    nw, nh = max(1, int(cr.size[0] * sc)), max(1, int(cr.size[1] * sc))
    canvas.alpha_composite(cr.resize((nw, nh), Image.Resampling.LANCZOS), (cx - nw // 2, bottom_y - nh))


def make_fx_layer(seed: int, glow_rgb: tuple[int, int, int], gx: int = 960, gy: int = 560, burst: bool = False) -> Image.Image:
    W, H = 1920, 1080
    fx = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rad = 340 if burst else 230
    fx.alpha_composite(glow((W, H), (gx - rad, gy - rad, gx + rad, gy + rad), glow_rgb, 115 if burst else 75, 48))

    rng = random.Random(seed)
    d = ImageDraw.Draw(fx)
    for _ in range(32):
        px, py = rng.randint(80, W - 80), rng.randint(90, 860)
        r = rng.randint(3, 7)
        c = rng.choice([glow_rgb, CREAM, CYAN])
        d.ellipse((px - r, py - r, px + r, py + r), fill=(*c, rng.randint(120, 225)))

    # Subtle bottom atmospheric gradient band supporting clean localized subtitle readability
    sub_grad = Image.new("RGBA", (W, H), (14, 16, 30, 0))
    sd = ImageDraw.Draw(sub_grad)
    for y in range(900, H):
        t = (y - 900) / 179.0
        sd.line([(0, y), (W, y)], fill=(14, 16, 30, int(155 * (t ** 1.3))))
    fx.alpha_composite(sub_grad)
    return fx


def build_all_cutscenes() -> None:
    scenes = [
        # --- OPENING STORY (6 scenes, P1) ---
        ("cutscene_opening_01_night_cemetery", "cemetery", LAVENDER, 960, 560, False, [
            ("environments/cemetery/env_cemetery_frangipani_tree.png", 360, 815, 420, False),
            ("props/cemetery/env_cemetery_gravestone_01.png", 720, 815, 165, False),
            ("props/cemetery/env_cemetery_gravestone_02.png", 1220, 820, 165, False),
            ("environments/cemetery/env_cemetery_stone_gate.png", 1560, 815, 330, False),
        ]),
        ("cutscene_opening_02_poci_waking", "cemetery", CYAN, 920, 650, False, [
            ("environments/cemetery/env_cemetery_frangipani_tree.png", 340, 815, 410, False),
            ("characters/poci/animations/char_poci_sleeping_01.png", 920, 825, 310, False),
            ("props/cemetery/env_cemetery_wild_flowers.png", 1160, 825, 110, False),
        ]),
        ("cutscene_opening_03_poci_confused", "cemetery", LAVENDER, 940, 590, False, [
            ("characters/poci/expressions/char_poci_expression_confused.png", 940, 835, 430, False),
            ("interactables/objects/interact_dialogue_marker_01.png", 1140, 440, 96, False),
        ]),
        ("cutscene_opening_04_mysterious_lantern", "cemetery", GOLD, 1140, 540, True, [
            ("characters/poci/expressions/char_poci_expression_surprised.png", 760, 835, 410, False),
            ("props/village/env_village_hanging_lantern_01.png", 1140, 620, 260, False),
        ]),
        ("cutscene_opening_05_lantern_loses_light", "cemetery", LAVENDER, 1140, 560, False, [
            ("characters/poci/expressions/char_poci_expression_sad.png", 760, 835, 410, False),
            ("interactables/checkpoint_lantern/interact_checkpoint_inactive.png", 1140, 820, 290, False),
            ("collectibles/collectible_lantern_fragment_01.png", 1320, 460, 88, False),
            ("collectibles/collectible_lantern_fragment_03.png", 1490, 380, 76, False),
        ]),
        ("cutscene_opening_06_adventure_begins", "village", CYAN, 860, 600, True, [
            ("environments/village/env_village_gate.png", 420, 815, 440, False),
            ("characters/poci/expressions/char_poci_expression_determined.png", 880, 835, 410, False),
            ("characters/npcs/kakek_pocong/npc_kakek_pocong_idle_01.png", 1320, 825, 360, True),
        ]),

        # --- WORLD TRANSITIONS (5 scenes, P2) ---
        ("cutscene_transition_01_leaving_village", "village", GOLD, 1380, 590, False, [
            ("environments/village/env_village_house_02.png", 380, 815, 410, False),
            ("characters/npcs/nenek_arwah/npc_nenek_arwah_idle_01.png", 740, 825, 340, False),
            ("characters/poci/animations/char_poci_hop_03.png", 1060, 815, 320, False),
            ("interactables/exit_portal/interact_portal_active_01.png", 1460, 820, 360, False),
        ]),
        ("cutscene_transition_02_entering_bamboo_forest", "bamboo_forest", CYAN, 960, 580, False, [
            ("environments/bamboo_forest/env_forest_bamboo_02.png", 320, 815, 490, False),
            ("environments/bamboo_forest/env_forest_shrine.png", 1440, 815, 360, False),
            ("characters/poci/expressions/char_poci_expression_curious.png", 860, 835, 390, False),
            ("props/bamboo_forest/env_forest_glowing_mushrooms.png", 1120, 825, 135, False),
        ]),
        ("cutscene_transition_03_discovering_cemetery", "cemetery", LAVENDER, 980, 580, False, [
            ("environments/cemetery/env_cemetery_underground_arch.png", 1420, 815, 350, False),
            ("characters/npcs/kuntilanak_baik/npc_kuntilanak_baik_idle_01.png", 1120, 815, 370, True),
            ("characters/poci/concepts/char_poci_concept_three_quarter.png", 740, 830, 380, False),
        ]),
        ("cutscene_transition_04_discovering_temple", "ancient_temple", GOLD, 980, 560, False, [
            ("environments/ancient_temple/env_temple_stone_gate.png", 1420, 815, 430, False),
            ("environments/ancient_temple/env_temple_guardian_statue.png", 420, 815, 360, False),
            ("characters/npcs/penjaga_candi/npc_penjaga_candi_idle_01.png", 1120, 820, 370, True),
            ("characters/poci/expressions/char_poci_expression_excited.png", 760, 835, 390, False),
        ]),
        ("cutscene_transition_05_entering_spirit_world", "spirit_world", CYAN, 960, 520, True, [
            ("environments/spirit_world/env_spirit_tree.png", 420, 810, 450, False),
            ("environments/spirit_world/env_spirit_celestial_arch.png", 1440, 810, 390, False),
            ("characters/npcs/spirit_guide/npc_spirit_guide_idle_01.png", 1140, 810, 360, True),
            ("characters/poci/concepts/char_poci_concept_three_quarter.png", 780, 825, 390, False),
        ]),

        # --- ENDING (5 scenes, P2) ---
        ("cutscene_ending_01_lantern_restored", "spirit_world", GOLD, 960, 520, True, [
            ("interactables/checkpoint_lantern/interact_checkpoint_active_01.png", 980, 815, 390, False),
            ("characters/poci/expressions/char_poci_expression_excited.png", 680, 830, 390, False),
            ("characters/npcs/penjaga_lentera/npc_penjaga_lentera_idle_01.png", 1280, 820, 360, True),
        ]),
        ("cutscene_ending_02_spirit_portal_opens", "spirit_world", CYAN, 1180, 540, True, [
            ("interactables/exit_portal/interact_portal_active_01.png", 1220, 820, 460, False),
            ("characters/poci/concepts/char_poci_concept_three_quarter.png", 720, 825, 390, False),
        ]),
        ("cutscene_ending_03_poci_memories", "spirit_world", PINK, 960, 500, True, [
            ("collectibles/collectible_memory_fragment_01.png", 760, 430, 110, False),
            ("collectibles/collectible_memory_fragment_03.png", 1160, 430, 110, False),
            ("characters/poci/expressions/char_poci_expression_happy.png", 960, 835, 430, False),
        ]),
        ("cutscene_ending_04_emotional_farewell", "spirit_world", LAVENDER, 960, 580, False, [
            ("characters/npcs/kakek_pocong/npc_kakek_pocong_idle_01.png", 440, 825, 340, False),
            ("characters/npcs/nenek_arwah/npc_nenek_arwah_idle_01.png", 670, 825, 330, False),
            ("characters/poci/expressions/char_poci_expression_crying.png", 980, 835, 390, False),
            ("characters/npcs/arwah_kucing/npc_arwah_kucing_idle_01.png", 1220, 825, 230, True),
            ("interactables/exit_portal/interact_portal_active_01.png", 1540, 820, 420, False),
        ]),
        ("cutscene_ending_05_end_credits", "village", GOLD, 960, 580, False, [
            ("environments/village/env_village_house_02.png", 360, 815, 420, False),
            ("environments/village/env_village_frangipani_tree_01.png", 1540, 815, 420, False),
            ("characters/poci/animations/char_poci_victory_06.png", 960, 825, 360, False),
            ("props/village/env_village_oil_lantern_01.png", 740, 825, 150, False),
        ]),
    ]

    for idx, (sname, world, g_rgb, gx, gy, burst, placements) in enumerate(scenes, 1):
        bg = compose_world_bg(world)
        ch = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
        for rel_p, cx, by, th, flip in placements:
            paste_scaled(ch, ROOT / rel_p, cx, by, th, flip_x=flip)
        fx = make_fx_layer(700 + idx, g_rgb, gx, gy, burst=burst)

        full = bg.copy()
        full.alpha_composite(ch)
        full.alpha_composite(fx)

        save_cut(bg, f"{sname}_bg.png")
        save_cut(ch, f"{sname}_char.png")
        save_cut(fx, f"{sname}_fx.png")
        save_cut(full, f"{sname}.png")

    print(f"Built all {len(scenes)} Story & Cutscene scenes (64 layered + master 1920x1080 PNGs).")


if __name__ == "__main__":
    build_all_cutscenes()
