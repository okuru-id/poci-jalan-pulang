#!/usr/bin/env python3
"""
1. Renders a 1920x1080 in-game visual QA preview combining all P0 assets.
2. Audits every runtime asset in assets/ (PNG dimensions/alpha, WAV/OGG validity, TTF).
3. Generates schema-compliant assets/manifest.json per ASSET_LIST.md Section 24.
"""

import json
import os
import re
import wave
from pathlib import Path
from PIL import Image

ROOT = Path("/home/kurob/code/games/poci-jalan-pulang")
ASSETS = ROOT / "assets"
SCRATCH_PREVIEW = Path(
    "/home/kurob/.local/share/id.okuru.vanta/agy-accounts/orbitmodems771/"
    ".gemini/antigravity-cli/brain/4a8242c0-5ffe-49b1-a60e-e19f982acbf2/"
    "scratch/qa_scene_preview.png"
)
SCRATCH_CHAR_SHOWCASE = SCRATCH_PREVIEW.parent / "qa_characters_showcase.png"
SCRATCH_WORLDS_SHOWCASE = SCRATCH_PREVIEW.parent / "qa_worlds_2_to_5_showcase.png"


def render_qa_preview() -> None:
    SCRATCH_PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    bg = Image.open(ASSETS / "backgrounds/village/bg_village_sky.png").convert("RGBA")
    moon = Image.open(ASSETS / "backgrounds/village/bg_village_moon.png").convert("RGBA")
    bg.alpha_composite(moon.resize((307, 307), Image.Resampling.LANCZOS), (1230, 75))
    for layer in [
        "bg_village_clouds.png",
        "bg_village_mountains.png",
        "bg_village_distant_trees.png",
        "bg_village_far_houses.png",
        "bg_village_rice_fields.png",
        "bg_village_midground.png",
        "bg_village_fog.png",
    ]:
        bg.alpha_composite(Image.open(ASSETS / "backgrounds/village" / layer).convert("RGBA"))

    # Ground row of grass & dirt platforms
    plat_grass = Image.open(ASSETS / "platforms/platform_grass.png").convert("RGBA")
    plat_wood = Image.open(ASSETS / "platforms/platform_wooden.png").convert("RGBA")
    plat_bamboo = Image.open(ASSETS / "platforms/platform_bamboo.png").convert("RGBA")
    tile_sheet = Image.open(ASSETS / "tilesets/tileset_village_terrain.png").convert("RGBA")
    grass = [tile_sheet.crop((x, 0, x + 64, 64)) for x in (64, 256, 320)]
    soil = [tile_sheet.crop((x, y, x + 64, y + 64)) for x, y in ((64, 64), (256, 128), (320, 128))]
    # The foliage extends 10 px above the walking surface in level_world1.gd.
    ground_y = 824
    tile_y = ground_y - 10
    for gx in range(0, 1920, 64):
        col = gx // 64
        bg.alpha_composite(grass[col % len(grass)], (gx, tile_y))
        for row, gy in enumerate(range(tile_y + 64, 1080, 64)):
            bg.alpha_composite(soil[(col + row) % len(soil)], (gx, gy))

    # Floating platforms
    bg.alpha_composite(plat_wood, (580, 660))
    bg.alpha_composite(plat_bamboo, (920, 560))
    bg.alpha_composite(plat_grass, (1240, 640))

    # Props
    house = Image.open(ASSETS / "environments/village/env_village_house_01.png").convert("RGBA").resize((360, 360), Image.Resampling.LANCZOS)
    banana = Image.open(ASSETS / "environments/village/env_village_banana_tree_01.png").convert("RGBA").resize((240, 320), Image.Resampling.LANCZOS)
    fence = Image.open(ASSETS / "props/village/env_village_bamboo_fence_01.png").convert("RGBA")
    bg.alpha_composite(house, (60, ground_y - 315))
    bg.alpha_composite(banana, (380, ground_y - 295))
    bg.alpha_composite(fence, (460, ground_y - 104))

    # Checkpoint & Exit Portal
    cp = Image.open(ASSETS / "interactables/checkpoint_lantern/interact_checkpoint_active_01.png").convert("RGBA")
    portal = Image.open(ASSETS / "interactables/exit_portal/interact_portal_active_01.png").convert("RGBA")
    bg.alpha_composite(cp, (1060, ground_y - 182))
    bg.alpha_composite(portal, (1640, ground_y - 216))

    # Hazards & Collectibles
    thorn = Image.open(ASSETS / "hazards/hazard_thorn_bush.png").convert("RGBA")
    spikes = Image.open(ASSETS / "hazards/hazard_ground_spikes_active.png").convert("RGBA")
    spirit = Image.open(ASSETS / "collectibles/collectible_spirit_01.png").convert("RGBA")
    heart = Image.open(ASSETS / "collectibles/collectible_heart_01.png").convert("RGBA")
    bg.alpha_composite(thorn, (770, ground_y - 54))
    bg.alpha_composite(spikes, (1420, ground_y - 58))
    for sx, sy in [(610, 588), (680, 578), (970, 488), (1040, 488)]:
        bg.alpha_composite(spirit, (sx, sy))
    bg.alpha_composite(heart, (1304, 568))

    # Characters (Poci & Tuyul)
    poci = Image.open(ASSETS / "characters/poci/animations/char_poci_idle_01.png").convert("RGBA").resize((168, 168), Image.Resampling.LANCZOS)
    tuyul = Image.open(ASSETS / "characters/enemies/tuyul/enemy_tuyul_idle_01.png").convert("RGBA").resize((120, 120), Image.Resampling.LANCZOS)
    bg.alpha_composite(poci, (480, ground_y - 152))
    bg.alpha_composite(tuyul, (1240, ground_y - 110))

    # Foreground silhouettes
    bg.alpha_composite(Image.open(ASSETS / "backgrounds/village/bg_village_foreground.png").convert("RGBA"))
    bg.alpha_composite(Image.open(ASSETS / "backgrounds/village/bg_village_foreground_leaves.png").convert("RGBA"))

    # Gameplay HUD & Mobile controls overlay
    h_full = Image.open(ASSETS / "ui/hud/ui_icon_heart_full.png").convert("RGBA").resize((68, 68), Image.Resampling.LANCZOS)
    h_empty = Image.open(ASSETS / "ui/hud/ui_icon_heart_empty.png").convert("RGBA").resize((68, 68), Image.Resampling.LANCZOS)
    c_bg = Image.open(ASSETS / "ui/hud/ui_hud_counter_bg.png").convert("RGBA").resize((210, 74), Image.Resampling.LANCZOS)
    sp_ic = Image.open(ASSETS / "ui/hud/ui_icon_spirit_energy.png").convert("RGBA").resize((52, 52), Image.Resampling.LANCZOS)
    pause_btn = Image.open(ASSETS / "ui/buttons/ui_btn_icon_circle_default.png").convert("RGBA").resize((84, 84), Image.Resampling.LANCZOS)
    pause_ic = Image.open(ASSETS / "ui/icons/ui_icon_pause.png").convert("RGBA").resize((42, 42), Image.Resampling.LANCZOS)

    bg.alpha_composite(h_full, (48, 36))
    bg.alpha_composite(h_full, (122, 36))
    bg.alpha_composite(h_empty, (196, 36))
    bg.alpha_composite(c_bg, (48, 118))
    bg.alpha_composite(sp_ic, (66, 129))
    bg.alpha_composite(pause_btn, (1788, 36))
    bg.alpha_composite(pause_ic, (1809, 57))

    # Mobile touch controls
    ctrl_l = Image.open(ASSETS / "ui/controls/ui_ctrl_left.png").convert("RGBA").resize((136, 136), Image.Resampling.LANCZOS)
    ctrl_r = Image.open(ASSETS / "ui/controls/ui_ctrl_right.png").convert("RGBA").resize((136, 136), Image.Resampling.LANCZOS)
    ctrl_j = Image.open(ASSETS / "ui/controls/ui_ctrl_jump.png").convert("RGBA").resize((156, 156), Image.Resampling.LANCZOS)
    ctrl_a = Image.open(ASSETS / "ui/controls/ui_ctrl_ability.png").convert("RGBA").resize((124, 124), Image.Resampling.LANCZOS)
    bg.alpha_composite(ctrl_l, (64, 888))
    bg.alpha_composite(ctrl_r, (232, 888))
    bg.alpha_composite(ctrl_j, (1696, 868))
    bg.alpha_composite(ctrl_a, (1536, 900))

    bg.save(SCRATCH_PREVIEW)
    print("Saved visual QA scene preview:", SCRATCH_PREVIEW)

    # Render character lineup QA sheet (Poci, Enemies, Boss, NPCs)
    showcase = Image.new("RGBA", (1920, 1080), (24, 24, 42, 255))
    chars = [
        ("characters/poci/concepts/char_poci_concept_front.png", 140, 260, 220),
        ("characters/enemies/tuyul/enemy_tuyul_concept_front.png", 360, 290, 190),
        ("characters/enemies/shadow_spirit/enemy_shadow_spirit_concept_front.png", 560, 300, 180),
        ("characters/enemies/kuntilanak/enemy_kuntilanak_concept_front.png", 780, 210, 270),
        ("characters/enemies/genderuwo/enemy_genderuwo_concept_front.png", 1080, 150, 330),
        ("characters/bosses/raja_tuyul/boss_raja_tuyul_concept_front.png", 1460, 80, 400),
        ("characters/npcs/kakek_pocong/npc_kakek_pocong_portrait.png", 160, 660, 220),
        ("characters/npcs/nenek_arwah/npc_nenek_arwah_portrait.png", 380, 660, 220),
        ("characters/npcs/kuntilanak_baik/npc_kuntilanak_baik_portrait.png", 600, 660, 220),
        ("characters/npcs/pedagang_tuyul/npc_pedagang_tuyul_portrait.png", 820, 660, 220),
        ("characters/npcs/penjaga_lentera/npc_penjaga_lentera_portrait.png", 1040, 660, 220),
        ("characters/npcs/spirit_guide/npc_spirit_guide_portrait.png", 1260, 660, 220),
        ("characters/npcs/arwah_anak/npc_arwah_anak_portrait.png", 1480, 660, 220),
        ("characters/npcs/arwah_kucing/npc_arwah_kucing_portrait.png", 1690, 680, 190),
    ]
    for rel_p, cx, cy, th in chars:
        fp = ASSETS / rel_p
        if not fp.exists():
            continue
        im = Image.open(fp).convert("RGBA")
        bb = im.getbbox()
        if not bb:
            continue
        cr = im.crop(bb)
        sc = th / cr.size[1]
        nw = max(1, int(round(cr.size[0] * sc)))
        nh = max(1, int(round(cr.size[1] * sc)))
        showcase.alpha_composite(cr.resize((nw, nh), Image.Resampling.LANCZOS), (cx - nw // 2, cy))
    showcase.save(SCRATCH_CHAR_SHOWCASE)
    print("Saved character QA showcase:", SCRATCH_CHAR_SHOWCASE)

    # Render 4-quadrant Worlds 2-5 + Additional Bosses visual QA showcase
    w_show = Image.new("RGBA", (1920, 1080), (18, 20, 36, 255))
    quads = [
        (0, 0, "backgrounds/bamboo_forest/bg_forest_sky.png", "backgrounds/bamboo_forest/bg_forest_dense_silhouettes.png", "tilesets/tileset_forest_terrain.png", "characters/bosses/penjaga_hutan_bambu/boss_penjaga_hutan_bambu_idle_01.png"),
        (960, 0, "backgrounds/cemetery/bg_cemetery_purple_sky.png", "backgrounds/cemetery/bg_cemetery_distant.png", "tilesets/tileset_cemetery_terrain.png", "characters/bosses/ratu_kuntilanak/boss_ratu_kuntilanak_idle_01.png"),
        (0, 540, "backgrounds/ancient_temple/bg_temple_mountains.png", "backgrounds/ancient_temple/bg_temple_silhouettes.png", "tilesets/tileset_temple_terrain.png", "characters/bosses/penjaga_candi_boss/boss_penjaga_candi_boss_idle_01.png"),
        (960, 540, "backgrounds/spirit_world/bg_spirit_celestial_sky.png", "backgrounds/spirit_world/bg_spirit_floating_islands.png", "tilesets/tileset_spirit_terrain.png", "characters/bosses/raja_arwah/boss_raja_arwah_idle_01.png"),
    ]
    for qx, qy, bg1, bg2, ts_rel, boss_rel in quads:
        panel = Image.open(ASSETS / bg1).convert("RGBA").resize((960, 540), Image.Resampling.LANCZOS)
        panel.alpha_composite(Image.open(ASSETS / bg2).convert("RGBA").resize((960, 540), Image.Resampling.LANCZOS))
        ts = Image.open(ASSETS / ts_rel).convert("RGBA")
        top_tile = ts.crop((64, 0, 128, 64))
        for gx in range(0, 960, 64):
            panel.alpha_composite(top_tile, (gx, 476))
        bs = Image.open(ASSETS / boss_rel).convert("RGBA").resize((240, 240), Image.Resampling.LANCZOS)
        panel.alpha_composite(bs, (620, 250))
        p_sp = Image.open(ASSETS / "characters/poci/animations/char_poci_idle_01.png").convert("RGBA").resize((136, 136), Image.Resampling.LANCZOS)
        panel.alpha_composite(p_sp, (180, 352))
        w_show.alpha_composite(panel, (qx, qy))
    w_show.save(SCRATCH_WORLDS_SHOWCASE)
    print("Saved Worlds 2-5 QA showcase:", SCRATCH_WORLDS_SHOWCASE)


# Animation metadata hints from ASSET_LIST.md
ANIM_FPS_MAP = {
    "idle": (8, True),
    "blink": (12, False),
    "hop": (12, True),
    "jump_anticipation": (18, False),
    "jump_rise": (12, False),
    "jump_apex": (8, False),
    "fall": (10, True),
    "land": (18, False),
    "hurt": (14, False),
    "knockback": (12, False),
    "death": (14, False),
    "respawn": (14, False),
    "victory": (12, False),
    "sleeping": (6, True),
    "scared": (12, True),
    "walk": (12, True),
    "run": (14, True),
    "attack_anticipation": (14, False),
    "attack": (14, False),
    "steal_spirit": (12, False),
    "stunned": (10, True),
    "activate": (12, False),
    "active": (10, True),
    "open": (12, False),
    "spirit": (10, True),
    "heart": (10, True),
    "dust": (14, False),
    "spark": (16, False),
    "sparkle": (14, False),
    "floating_idle": (8, True),
    "floating_movement": (10, True),
    "chase": (12, True),
    "spawn": (12, False),
    "crawl": (12, True),
    "dissolve": (12, False),
    "charge": (14, True),
    "slam_attack": (14, False),
    "jump": (12, False),
    "landing": (16, False),
    "ground_slam": (16, False),
    "summon_minions": (12, False),
    "phase_transition": (12, False),
    "defeated": (12, False),
    "talk": (10, True),
    "double_jump": (14, False),
    "charged_jump": (12, True),
    "ghost_dash": (18, False),
    "spirit_phase": (12, True),
    "interact": (10, False),
    "celebrate": (14, False),
    "portal_enter": (14, False),
    "interaction_indicator": (8, True),
    "move": (12, True),
    "telegraph": (12, False),
    "attack_slam": (14, False),
    "attack_wave": (14, False),
    "attack_summon": (12, False),
    "ring": (16, False),
    "shockwave": (16, False),
    "aura": (12, True),
    "trail": (18, False),
    "burst": (16, False),
    "reveal": (14, False),
    "unlock": (14, False),
    "waterfall": (12, True),
    "water": (8, True),
    "lantern": (8, True),
}


def infer_anim_meta(stem: str, is_sheet: bool) -> tuple[int, int, bool]:
    if not is_sheet:
        return (1, 0, False)
    for key, (fps, loop) in ANIM_FPS_MAP.items():
        if key in stem:
            return (0, fps, loop)
    return (0, 12, True)


def build_manifest() -> None:
    entries = []
    # Pre-count frames per sprite sheet prefix
    frame_counts: dict[tuple[str, str], int] = {}
    all_files = sorted(
        p for p in ASSETS.rglob("*")
        if p.is_file()
        and "_source" not in p.parts
        and p.name != "manifest.json"
        and not p.name.endswith(".txt")
    )

    for p in all_files:
        m = re.match(r"(.+)_(\d{2})$", p.stem)
        if m:
            key = (str(p.parent), m.group(1))
            frame_counts[key] = frame_counts.get(key, 0) + 1

    errors = []
    # Verify zero empty leaf asset directories
    for d in sorted(p for p in ASSETS.rglob("*") if p.is_dir() and "_source" not in p.parts):
        has_child_or_file = any(True for _ in d.iterdir())
        if not has_child_or_file:
            errors.append(f"Empty asset directory: {d.relative_to(ASSETS).as_posix()}")
    for p in all_files:
        rel = p.relative_to(ASSETS).as_posix()
        parts = p.relative_to(ASSETS).parts
        category = parts[0]
        subcategory = parts[1] if len(parts) > 2 else category
        ext = p.suffix.lstrip(".").upper()
        stem = p.stem

        width, height = 0, 0
        if ext == "PNG":
            try:
                with Image.open(p) as im:
                    width, height = im.size
                    if im.mode != "RGBA" and category != "backgrounds":
                        errors.append(f"Non-RGBA sprite: {rel} ({im.mode})")
            except Exception as e:
                errors.append(f"Corrupt PNG {rel}: {e}")
        elif ext == "WAV":
            try:
                with wave.open(str(p), "rb") as wf:
                    assert wf.getframerate() in (44100, 48000)
                    assert wf.getnframes() > 0
            except Exception as e:
                errors.append(f"Corrupt WAV {rel}: {e}")
        elif ext in ("OGG", "TTF", "OTF"):
            if p.stat().st_size == 0:
                errors.append(f"Empty file: {rel}")

        # Determine source path if matching source exists
        src_candidate = ASSETS / "_source" / rel
        if src_candidate.exists():
            source_path = f"assets/_source/{rel}"
        elif ext == "OGG" and (ASSETS / "_source/audio/wav" / f"{stem}.wav").exists():
            source_path = f"assets/_source/audio/wav/{stem}.wav"
        elif ext == "WAV" and (ASSETS / "_source/audio/wav" / p.name).exists():
            source_path = f"assets/_source/audio/wav/{p.name}"
        else:
            source_path = ""

        is_sheet = stem.endswith("_sheet")
        frames, fps, loop = infer_anim_meta(stem, is_sheet)
        if is_sheet:
            base_prefix = stem[:-6]
            frames = frame_counts.get((str(p.parent), base_prefix), 1)
            if frames == 1 and "spikes" in stem:
                frames = 3

        # Pivot convention from ASSET_LIST.md
        if category == "characters" or (category == "interactables" and "flame" not in stem and "vortex" not in stem):
            pivot = "bottom_center"
        elif category in ("hazards", "environments", "props"):
            pivot = "bottom_center"
        else:
            pivot = "center"

        # Priority
        p3_hints = ("pumpkin", "cloud", "galaxy", "cyber", "bamboo_poci", "skin_bamboo")
        p2_hints = (
            "genderuwo", "pedagang_tuyul", "arwah_kucing", "arwah_anak", "penjaga_candi",
            "charged_jump", "ghost_dash", "ground_slam", "spirit_phase",
            "skin_batik", "skin_sakura", "skin_golden", "skin_shadow",
            "kelelawar_arwah", "api_biru", "jamur_hidup", "boneka_bambu", "patung_candi",
            "wewe_gombel", "leak_fantasy", "spirit_guardian", "corrupted_lantern",
            "penjaga_hutan_bambu", "ratu_kuntilanak", "raja_arwah",
            "forest", "bamboo_forest", "cemetery", "temple", "ancient_temple", "spirit_world",
            "golden_soul", "cosmetic_token", "transition_", "ending_", "credits",
            "rotating", "disappearing", "timed", "switch", "rolling_stone", "poison_mist",
            "swinging_log", "falling_bamboo", "spiritual_laser", "corrupted_ground", "energy_barrier", "fantasy_saw",
        )
        p1_hints = (
            "blink", "victory", "sleeping", "scared", "main_menu", "bamboo",
            "kuntilanak", "shadow_spirit", "raja_tuyul",
            "kakek_pocong", "nenek_arwah", "penjaga_lentera", "spirit_guide",
            "double_jump", "interact", "celebrate", "portal_enter",
            "moonlight", "pastel", "cloth_details", "scale_comparison",
            "concept_back", "three_quarter", "turnaround",
            "logo", "app_icon", "splash", "key_art", "mascot", "world_map", "level_", "wardrobe",
            "opening_", "lantern_fragment", "memory_fragment", "secret_soul", "ancient_key", "spirit_large",
            "moving", "falling", "breakable", "bounce", "deep_water", "ghost_flame", "boss_",
        )
        if any(h in stem for h in p3_hints):
            priority = "P3"
        elif any(h in stem for h in p2_hints):
            priority = "P2"
        elif any(h in stem for h in p1_hints):
            priority = "P1"
        else:
            priority = "P0"

        # License
        if category == "fonts":
            license_str = "SIL OFL 1.1"
            author = "Google Fonts"
        else:
            license_str = "Original Project Asset (All Rights Reserved)"
            author = "Poci: Jalan Pulang Production Pipeline"

        entries.append({
            "id": rel.replace("/", "__").replace(".", "_"),
            "name": stem,
            "category": category,
            "subcategory": subcategory,
            "file_path": f"assets/{rel}",
            "source_path": source_path,
            "priority": priority,
            "status": "generated",
            "width": width,
            "height": height,
            "format": ext,
            "animation_frames": frames,
            "animation_fps": fps,
            "loop": loop,
            "pivot": pivot,
            "license": license_str,
            "author": author,
            "description": f"{category.title()} ({subcategory}) asset: {stem.replace('_', ' ')}",
        })

    assert not errors, f"QA Errors found:\n" + "\n".join(errors)

    manifest = {
        "project": "Poci: Jalan Pulang",
        "version": "1.0.0-all-phases-complete",
        "engine": "Godot 4",
        "base_resolution": "1920x1080",
        "tile_size": 64,
        "total_assets": len(entries),
        "assets": entries,
    }
    out_path = ASSETS / "manifest.json"
    out_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # Summary by category
    by_cat: dict[str, int] = {}
    for e in entries:
        by_cat[e["category"]] = by_cat.get(e["category"], 0) + 1
    print(f"QA PASSED! Registered {len(entries)} runtime assets in {out_path}")
    for c in sorted(by_cat):
        print(f"  - {c}: {by_cat[c]}")


if __name__ == "__main__":
    render_qa_preview()
    build_manifest()
