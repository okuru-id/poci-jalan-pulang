#!/usr/bin/env python3
"""
Step 3: Builds complete UI Branding (logos, app icons, splash, 4K key art),
UI Design System (all buttons + 5 states, 10 panels, 14 form controls),
UI Icon Library (navigation, gameplay, abilities, settings),
Gameplay & Boss HUD, World Map + Level Selection, and Game Screen / Wardrobe /
Loading / Tutorial illustrations per ASSET_LIST.md Sections 14–18.
"""

import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path("/home/kurob/code/games/poci-jalan-pulang/assets")
sys.path.insert(0, str(ROOT / "_source"))
from sprite_pipeline import pack_spritesheet, place_on_canvas

UI = ROOT / "ui"
SRC_UI = ROOT / "_source/ui"
FONT_DISPLAY = ROOT / "fonts/fredoka_variable.ttf"

OUTLINE = (57, 53, 79, 255)        # #39354F
NAVY_DEEP = (23, 26, 44, 240)      # #171A2C
NAVY_SURF = (42, 46, 74, 238)      # Midnight navy surface
NAVY_HI = (62, 68, 106, 240)
LAV_DARK = (118, 102, 168, 255)
LAVENDER = (186, 164, 235, 255)    # #BAA4EB
CYAN = (166, 237, 226, 255)        # #A6EDE2
CYAN_DARK = (86, 168, 164, 255)
GOLD = (244, 206, 133, 255)        # #F4CE85
GOLD_DARK = (192, 144, 72, 255)
DANGER = (226, 106, 118, 255)
CREAM = (247, 244, 238, 255)


def save_ui(im: Image.Image, rel_path: str, rt_size: tuple[int, int] | None = None) -> Image.Image:
    out_p = UI / rel_path
    src_p = SRC_UI / rel_path
    out_p.parent.mkdir(parents=True, exist_ok=True)
    src_p.parent.mkdir(parents=True, exist_ok=True)
    im.save(src_p, optimize=True)
    rt = im.resize(rt_size, Image.Resampling.LANCZOS) if (rt_size and im.size != rt_size) else im
    rt.save(out_p, optimize=True)
    return rt


def glow_ellipse(size: tuple[int, int], bbox: tuple[int, int, int, int], rgb: tuple[int, int, int], alpha: int, blur: int = 24) -> Image.Image:
    gl = Image.new("RGBA", size, (*rgb, 0))
    ImageDraw.Draw(gl).ellipse(bbox, fill=(*rgb, alpha))
    return gl.filter(ImageFilter.GaussianBlur(blur))


def load_font(px: int) -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(str(FONT_DISPLAY), px)
    try:
        font.set_variation_by_name("Bold")
    except Exception:
        pass
    return font


# ==============================================================================
# SECTION 14: UI BRANDING
# ==============================================================================
def build_branding() -> None:
    poci_tq = Image.open(ROOT / "characters/poci/concepts/char_poci_concept_three_quarter.png").convert("RGBA")
    poci_front = Image.open(ROOT / "characters/poci/concepts/char_poci_concept_front.png").convert("RGBA")
    poci_hop = Image.open(ROOT / "characters/poci/animations/char_poci_hop_03.png").convert("RGBA")
    lantern = Image.open(ROOT / "interactables/checkpoint_lantern/interact_checkpoint_active_01.png").convert("RGBA")
    portal = Image.open(ROOT / "interactables/exit_portal/interact_portal_active_01.png").convert("RGBA")

    # 1. Primary, Secondary, Monochrome Game Logos (2048x1024)
    for variant in ("primary", "secondary", "monochrome"):
        im = Image.new("RGBA", (2048, 1024), (0, 0, 0, 0))
        if variant != "monochrome":
            im.alpha_composite(glow_ellipse((2048, 1024), (220, 140, 1828, 884), (166, 237, 226), 85, 55))
        d = ImageDraw.Draw(im)

        # Decorative fantasy Indonesian spirit plaque behind logo on primary
        if variant == "primary":
            d.rounded_rectangle((240, 210, 1808, 830), radius=190, fill=(28, 32, 58, 235), outline=GOLD, width=14)
            d.rounded_rectangle((264, 234, 1784, 806), radius=170, outline=OUTLINE, width=10)

        f_big = load_font(260)
        f_sub = load_font(104)
        main_fill = (255, 255, 255, 255) if variant == "monochrome" else GOLD
        sub_fill = (230, 230, 230, 255) if variant == "monochrome" else CYAN
        stroke_c = (30, 30, 38, 255) if variant == "monochrome" else OUTLINE

        d.text((1060, 440), "POCI", font=f_big, fill=main_fill, anchor="mm", stroke_width=22, stroke_fill=stroke_c)
        d.text((1060, 680), "JALAN PULANG", font=f_sub, fill=sub_fill, anchor="mm", stroke_width=14, stroke_fill=stroke_c)

        # Cute Poci peeking emblem on left of title (clipped inside inner rounded badge so zero hard bottom cut!)
        p_crop = poci_tq.crop(poci_tq.getbbox()).resize((280, 632), Image.Resampling.LANCZOS)
        if variant == "monochrome":
            p_crop = ImageEnhance.Color(p_crop).enhance(0.0)
        badge = Image.new("RGBA", (320, 380), (0, 0, 0, 0))
        badge.alpha_composite(p_crop.crop((0, 0, 280, 380)), (20, 0))
        b_mask = Image.new("L", (320, 380), 0)
        ImageDraw.Draw(b_mask).ellipse((8, 0, 312, 376), fill=255)
        b_mask = b_mask.filter(ImageFilter.GaussianBlur(4))
        badge.putalpha(Image.composite(badge.getchannel("A"), Image.new("L", (320, 380), 0), b_mask))
        im.alpha_composite(badge, (350, 278))

        # Small glowing spirit flame ornament on right
        fx, fy = 1585, 420
        fl_c = (255, 255, 255, 255) if variant == "monochrome" else CYAN
        d.polygon([(fx, fy - 76), (fx + 48, fy + 10), (fx, fy + 64), (fx - 48, fy + 10)], fill=fl_c, outline=stroke_c)

        save_ui(im, f"branding/ui_logo_{variant}.png")

    # 2. Studio Logo (1024x512)
    st_im = Image.new("RGBA", (1024, 512), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st_im)
    sd.rounded_rectangle((132, 116, 892, 396), radius=110, fill=NAVY_DEEP, outline=CYAN, width=8)
    sd.polygon([(256, 178), (294, 256), (256, 334), (218, 256)], fill=GOLD, outline=OUTLINE)
    sd.text((568, 256), "OKURU STUDIO", font=load_font(68), fill=CREAM, anchor="mm", stroke_width=8, stroke_fill=OUTLINE)
    save_ui(st_im, "branding/ui_studio_logo.png")

    # 3. Mascot Icon & Loading Mascot (512x512)
    mascot, _ = place_on_canvas(poci_tq.crop(poci_tq.getbbox()), (512, 512), 0.88, "center")
    save_ui(mascot, "branding/ui_poci_mascot_icon.png")

    load_m = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    load_m.alpha_composite(glow_ellipse((512, 512), (96, 96, 416, 416), (166, 237, 226), 95, 28))
    hop_s, _ = place_on_canvas(poci_hop.crop(poci_hop.getbbox()), (512, 512), 0.80, "center")
    load_m.alpha_composite(hop_s)
    save_ui(load_m, "branding/ui_loading_mascot.png")

    # 4. Application Icons: Master, Android Adaptive BG & FG, iOS (1024x1024)
    app_bg = Image.new("RGBA", (1024, 1024), (23, 26, 44, 255))
    abd = ImageDraw.Draw(app_bg)
    for y in range(1024):
        t = y / 1023.0
        col = (int(22 + 34 * t), int(26 + 38 * t), int(48 + 64 * t), 255)
        abd.line([(0, y), (1024, y)], fill=col)
    app_bg.alpha_composite(glow_ellipse((1024, 1024), (160, 120, 864, 824), (166, 237, 226), 120, 65))
    abd = ImageDraw.Draw(app_bg)
    abd.ellipse((640, 110, 890, 360), fill=(247, 242, 222, 245))
    save_ui(app_bg, "branding/ui_app_icon_android_bg.png")

    app_fg = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    # Full-body Poci framed comfortably inside safe zone (zero chest cutoff!)
    p_bb = poci_tq.crop(poci_tq.getbbox())
    fg_poci, _ = place_on_canvas(p_bb, (1024, 1024), 0.78, "center")
    app_fg.alpha_composite(fg_poci)
    save_ui(app_fg, "branding/ui_app_icon_android_fg.png")

    app_master = app_bg.copy()
    app_master.alpha_composite(app_fg)
    ImageDraw.Draw(app_master).rounded_rectangle((18, 18, 1006, 1006), radius=210, outline=GOLD, width=18)
    save_ui(app_master, "branding/ui_app_icon_master.png")

    ios_icon = app_bg.copy()
    ios_icon.alpha_composite(app_fg)
    save_ui(ios_icon.convert("RGB").convert("RGBA"), "branding/ui_app_icon_ios.png")

    # 5. Title Illustration & Splash Screen (1920x1080) + Promotional Key Art (3840x2160)
    def compose_hero_scene(W: int, H: int, with_logo: bool, splash_mode: bool = False) -> Image.Image:
        sc_x, sc_y = W / 1920.0, H / 1080.0
        canvas = Image.open(ROOT / "backgrounds/village/bg_village_sky.png").convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
        moon = Image.open(ROOT / "backgrounds/village/bg_village_moon.png").convert("RGBA")
        ms = int(460 * sc_x)
        canvas.alpha_composite(moon.resize((ms, ms), Image.Resampling.LANCZOS), (int(1280 * sc_x), int(48 * sc_y)))
        for lyr in (
            "bg_village_clouds.png", "bg_village_mountains.png", "bg_village_distant_trees.png",
            "bg_village_far_houses.png", "bg_village_rice_fields.png", "bg_village_midground.png",
            "bg_village_fog.png",
        ):
            im_l = Image.open(ROOT / "backgrounds/village" / lyr).convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
            canvas.alpha_composite(im_l)

        # Lush foreground stone/grass hill stage
        hd = ImageDraw.Draw(canvas)
        hill = [(0, int(860 * sc_y)), (int(560 * sc_x), int(790 * sc_y)), (int(1280 * sc_x), int(835 * sc_y)), (W, int(800 * sc_y)), (W, H), (0, H)]
        hd.polygon(hill, fill=(46, 86, 78, 255))
        hd.line(hill[:4], fill=OUTLINE, width=max(6, int(10 * sc_x)))

        # Glowing portal & checkpoint lantern + hero Poci
        pt_s = portal.resize((int(310 * sc_x), int(360 * sc_y)), Image.Resampling.LANCZOS)
        canvas.alpha_composite(pt_s, (int(1430 * sc_x), int(475 * sc_y)))
        ln_s = lantern.resize((int(210 * sc_x), int(315 * sc_y)), Image.Resampling.LANCZOS)
        canvas.alpha_composite(ln_s, (int(340 * sc_x), int(520 * sc_y)))

        p_hero = (poci_front if splash_mode else poci_tq).crop(poci_tq.getbbox())
        ph_h = int(500 * sc_y)
        ph_w = int(p_hero.size[0] * (ph_h / p_hero.size[1]))
        canvas.alpha_composite(glow_ellipse((W, H), (int(760 * sc_x), int(355 * sc_y), int(1220 * sc_x), int(895 * sc_y)), (166, 237, 226), 95, int(45 * sc_x)))
        canvas.alpha_composite(p_hero.resize((ph_w, ph_h), Image.Resampling.LANCZOS), (int(870 * sc_x), int(360 * sc_y)))

        fg_leaves = Image.open(ROOT / "backgrounds/village/bg_village_foreground_leaves.png").convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
        canvas.alpha_composite(fg_leaves)
        if with_logo:
            lg = Image.open(UI / "branding/ui_logo_primary.png").convert("RGBA")
            lw, lh = int(780 * sc_x), int(390 * sc_y)
            canvas.alpha_composite(lg.resize((lw, lh), Image.Resampling.LANCZOS), (int(64 * sc_x), int(36 * sc_y)))
        return canvas

    save_ui(compose_hero_scene(1920, 1080, with_logo=False, splash_mode=False), "branding/ui_title_illustration.png")
    save_ui(compose_hero_scene(1920, 1080, with_logo=True, splash_mode=True), "branding/ui_splash_illustration.png")
    save_ui(compose_hero_scene(3840, 2160, with_logo=True, splash_mode=False), "branding/ui_promo_key_art.png")
    print("Built all 13 UI Branding assets (including 4K key art, logos, and app icons).")


# ==============================================================================
# SECTION 15: UI DESIGN SYSTEM (Buttons + 5 states, 10 Panels, 14 Form Controls)
# ==============================================================================
def make_button_states(base_im: Image.Image, prefix: str) -> None:
    w, h = base_im.size
    save_ui(base_im, f"buttons/ui_btn_{prefix}_default.png")

    # Pressed
    dark = ImageEnhance.Brightness(base_im).enhance(0.84)
    nw, nh = max(1, int(w * 0.97)), max(1, int(h * 0.94))
    pr = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pr.alpha_composite(dark.resize((nw, nh), Image.Resampling.LANCZOS), ((w - nw) // 2, (h - nh) // 2 + 2))
    save_ui(pr, f"buttons/ui_btn_{prefix}_pressed.png")

    # Focused (spirit cyan outer halo rim)
    foc = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    foc.alpha_composite(glow_ellipse((w, h), (4, 4, w - 4, h - 4), (166, 237, 226), 145, 8))
    foc.alpha_composite(ImageEnhance.Brightness(base_im).enhance(1.08))
    save_ui(foc, f"buttons/ui_btn_{prefix}_focused.png")

    # Selected (warm golden highlight rim)
    sel = base_im.copy()
    ImageDraw.Draw(sel).rounded_rectangle((6, 6, w - 7, h - 7), radius=min(w, h) // 2 - 6, outline=GOLD, width=5)
    save_ui(sel, f"buttons/ui_btn_{prefix}_selected.png")

    # Disabled
    desat = ImageEnhance.Brightness(ImageEnhance.Color(base_im).enhance(0.22)).enhance(0.72)
    r, g, b, a = desat.split()
    save_ui(Image.merge("RGBA", (r, g, b, a.point(lambda p: int(p * 0.72)))), f"buttons/ui_btn_{prefix}_disabled.png")


def build_design_system() -> None:
    # Complete missing states on existing primary, secondary, icon_circle
    for existing in ("primary", "secondary", "icon_circle"):
        base = Image.open(UI / f"buttons/ui_btn_{existing}_default.png").convert("RGBA")
        make_button_states(base, existing)

    # New button families (2x supersampled -> crisp rounded fantasy pill/circle buttons)
    btn_specs = [
        ("tertiary", (320, 112), NAVY_SURF, LAVENDER),
        ("small", (200, 84), NAVY_HI, CYAN),
        ("navigation", (260, 96), NAVY_SURF, GOLD),
        ("danger", (320, 112), DANGER, CREAM),
        ("reward", (320, 112), GOLD, OUTLINE),
        ("locked", (320, 112), (74, 76, 98, 235), (140, 142, 168, 255)),
        ("back", (128, 128), NAVY_SURF, CREAM),
        ("close", (128, 128), DANGER, CREAM),
    ]
    for bname, (bw, bh), fill_c, rim_c in btn_specs:
        hi = Image.new("RGBA", (bw * 2, bh * 2), (0, 0, 0, 0))
        hd = ImageDraw.Draw(hi)
        rad = bh - 20
        hd.rounded_rectangle((20, 20, bw * 2 - 20, bh * 2 - 20), radius=rad, fill=fill_c, outline=OUTLINE, width=12)
        hd.rounded_rectangle((32, 30, bw * 2 - 32, bh * 2 - 32), radius=max(12, rad - 12), outline=rim_c, width=6)
        if bname == "back":
            pts = [(150, 86), (96, 128), (150, 170)]
            hd.line(pts, fill=CREAM, width=18)
        elif bname == "close":
            hd.line([(96, 96), (160, 160)], fill=CREAM, width=18)
            hd.line([(160, 96), (96, 160)], fill=CREAM, width=18)
        elif bname == "locked":
            hd.rounded_rectangle((bw - 24, bh - 8, bw + 24, bh + 32), radius=10, fill=rim_c, outline=OUTLINE, width=7)
            hd.arc((bw - 16, bh - 34, bw + 16, bh + 4), start=180, end=360, fill=rim_c, width=8)
        make_button_states(hi.resize((bw, bh), Image.Resampling.LANCZOS), bname)

    # 10 Missing Panels (NinePatch-friendly rounded fantasy frames with subtle corner ornaments)
    panel_specs = [
        ("floating", (560, 380), NAVY_SURF, CYAN, 38),
        ("dialogue", (960, 280), NAVY_DEEP, GOLD, 44),
        ("reward", (640, 520), (46, 38, 78, 245), GOLD, 44),
        ("inventory", (760, 560), NAVY_DEEP, LAVENDER, 36),
        ("confirmation", (580, 360), NAVY_DEEP, GOLD, 38),
        ("pause", (600, 640), NAVY_DEEP, CYAN, 42),
        ("tooltip", (360, 140), (20, 22, 38, 242), LAVENDER, 24),
        ("notification", (520, 120), NAVY_SURF, CYAN, 32),
        ("level_preview", (540, 420), NAVY_SURF, GOLD, 36),
        ("settings", (760, 580), NAVY_DEEP, CYAN, 40),
    ]
    for pname, (pw, ph), bg_c, border_c, rad in panel_specs:
        im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((8, 8, pw - 9, ph - 9), radius=rad, fill=bg_c, outline=OUTLINE, width=7)
        d.rounded_rectangle((16, 16, pw - 17, ph - 17), radius=max(10, rad - 8), outline=border_c, width=4)
        for cx, cy in [(28, 28), (pw - 29, 28), (28, ph - 29), (pw - 29, ph - 29)]:
            d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=border_c)
        save_ui(im, f"panels/ui_panel_{pname}.png")

    # 14 Form Controls + 3 Mobile Control Rings
    def mk_ctrl(name: str, w: int, h: int, fn) -> None:
        im = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
        fn(ImageDraw.Draw(im), w * 2, h * 2)
        save_ui(im, f"controls/{name}.png", (w, h))

    mk_ctrl("ui_form_toggle_on", 128, 68, lambda d, W, H: (
        d.rounded_rectangle((12, 16, W - 12, H - 16), radius=52, fill=CYAN_DARK, outline=OUTLINE, width=10),
        d.ellipse((W - 114, 24, W - 22, H - 24), fill=CREAM, outline=OUTLINE, width=9),
    ))
    mk_ctrl("ui_form_toggle_off", 128, 68, lambda d, W, H: (
        d.rounded_rectangle((12, 16, W - 12, H - 16), radius=52, fill=NAVY_SURF, outline=OUTLINE, width=10),
        d.ellipse((22, 24, 114, H - 24), fill=(154, 158, 184, 255), outline=OUTLINE, width=9),
    ))
    mk_ctrl("ui_form_slider_track", 360, 36, lambda d, W, H: d.rounded_rectangle((12, 20, W - 12, H - 20), radius=16, fill=NAVY_DEEP, outline=OUTLINE, width=8))
    mk_ctrl("ui_form_slider_fill", 360, 36, lambda d, W, H: d.rounded_rectangle((12, 20, W - 12, H - 20), radius=16, fill=CYAN, outline=OUTLINE, width=8))
    mk_ctrl("ui_form_slider_thumb", 64, 64, lambda d, W, H: (
        d.ellipse((14, 14, W - 14, H - 14), fill=GOLD, outline=OUTLINE, width=10),
        d.ellipse((38, 38, W - 38, H - 38), fill=CREAM),
    ))
    mk_ctrl("ui_form_checkbox_unchecked", 64, 64, lambda d, W, H: d.rounded_rectangle((16, 16, W - 16, H - 16), radius=20, fill=NAVY_DEEP, outline=OUTLINE, width=10))
    mk_ctrl("ui_form_checkbox_checked", 64, 64, lambda d, W, H: (
        d.rounded_rectangle((16, 16, W - 16, H - 16), radius=20, fill=CYAN, outline=OUTLINE, width=10),
        d.line([(36, 68), (58, 90), (94, 42)], fill=OUTLINE, width=14),
    ))
    mk_ctrl("ui_form_radio_unselected", 64, 64, lambda d, W, H: d.ellipse((16, 16, W - 16, H - 16), fill=NAVY_DEEP, outline=OUTLINE, width=10))
    mk_ctrl("ui_form_radio_selected", 64, 64, lambda d, W, H: (
        d.ellipse((16, 16, W - 16, H - 16), fill=NAVY_DEEP, outline=CYAN, width=10),
        d.ellipse((38, 38, W - 38, H - 38), fill=CYAN),
    ))
    mk_ctrl("ui_form_progress_frame", 420, 48, lambda d, W, H: d.rounded_rectangle((10, 14, W - 10, H - 14), radius=28, fill=NAVY_DEEP, outline=OUTLINE, width=10))
    mk_ctrl("ui_form_progress_fill", 408, 36, lambda d, W, H: d.rounded_rectangle((8, 8, W - 8, H - 8), radius=22, fill=GOLD, outline=OUTLINE, width=6))
    mk_ctrl("ui_form_scrollbar", 28, 180, lambda d, W, H: (
        d.rounded_rectangle((10, 10, W - 10, H - 10), radius=18, fill=NAVY_DEEP, outline=OUTLINE, width=7),
        d.rounded_rectangle((14, 36, W - 14, 156), radius=14, fill=LAVENDER),
    ))
    mk_ctrl("ui_form_tab_active", 220, 72, lambda d, W, H: d.rounded_rectangle((12, 12, W - 12, H + 16), radius=28, fill=NAVY_HI, outline=GOLD, width=9))
    mk_ctrl("ui_form_tab_inactive", 220, 72, lambda d, W, H: d.rounded_rectangle((12, 22, W - 12, H + 16), radius=26, fill=NAVY_DEEP, outline=OUTLINE, width=8))

    # Mobile control rings
    mk_ctrl("ui_ctrl_cooldown_ring", 160, 160, lambda d, W, H: d.arc((18, 18, W - 18, H - 18), start=-90, end=195, fill=CYAN, width=18))
    mk_ctrl("ui_ctrl_charge_ring", 160, 160, lambda d, W, H: d.arc((18, 18, W - 18, H - 18), start=-90, end=270, fill=GOLD, width=20))
    mk_ctrl("ui_ctrl_tutorial_highlight_ring", 192, 192, lambda d, W, H: (
        d.ellipse((16, 16, W - 16, H - 16), outline=GOLD, width=16),
        d.ellipse((36, 36, W - 36, H - 36), outline=CYAN, width=8),
    ))
    print("Built complete UI Design System (buttons, panels, form controls, mobile rings).")


# ==============================================================================
# SECTION 16: UI ICON LIBRARY (128x128 PNG, 2x supersampled at 256x256)
# ==============================================================================
def build_icons() -> None:
    def mk_icon(name: str, draw_fn) -> None:
        im = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        draw_fn(ImageDraw.Draw(im))
        save_ui(im, f"icons/ui_icon_{name}.png", (128, 128))

    # Navigation missing icons
    mk_icon("continue", lambda d: (d.polygon([(64, 56), (156, 128), (64, 200)], fill=CYAN, outline=OUTLINE), d.rounded_rectangle((168, 58, 196, 198), radius=10, fill=GOLD, outline=OUTLINE, width=9)))
    mk_icon("world_map", lambda d: (d.polygon([(36, 68), (98, 48), (158, 68), (220, 48), (220, 188), (158, 208), (98, 188), (36, 208)], fill=GOLD, outline=OUTLINE), d.line([(98, 52), (98, 186)], fill=OUTLINE, width=9), d.line([(158, 70), (158, 204)], fill=OUTLINE, width=9)))
    mk_icon("level_selection", lambda d: [d.rounded_rectangle((48 + (i % 3) * 58, 52 + (i // 3) * 58, 92 + (i % 3) * 58, 96 + (i // 3) * 58), radius=12, fill=CYAN if i < 4 else LAVENDER, outline=OUTLINE, width=8) for i in range(9)])
    mk_icon("wardrobe", lambda d: (d.arc((98, 38, 158, 94), start=180, end=30, fill=GOLD, width=12), d.polygon([(38, 168), (128, 94), (218, 168)], fill=LAVENDER, outline=OUTLINE), d.line([(38, 168), (128, 94), (218, 168), (38, 168)], fill=OUTLINE, width=11)))
    mk_icon("information", lambda d: (d.ellipse((38, 38, 218, 218), fill=CYAN, outline=OUTLINE, width=11), d.ellipse((116, 72, 140, 96), fill=OUTLINE), d.rounded_rectangle((116, 112, 140, 186), radius=10, fill=OUTLINE)))
    mk_icon("credits", lambda d: (d.polygon([(128, 38), (154, 98), (218, 104), (168, 148), (184, 212), (128, 178), (72, 212), (88, 148), (38, 104), (102, 98)], fill=GOLD, outline=OUTLINE), d.ellipse((104, 108, 152, 156), fill=CREAM)))
    mk_icon("exit", lambda d: (d.rounded_rectangle((44, 42, 154, 214), radius=18, fill=NAVY_HI, outline=OUTLINE, width=10), d.line([(114, 128), (214, 128)], fill=DANGER, width=16), d.polygon([(186, 94), (226, 128), (186, 162)], fill=DANGER, outline=OUTLINE)))

    # Gameplay missing icons
    hf = Image.open(UI / "icons/ui_icon_heart_full.png").convert("RGBA")
    he = Image.open(UI / "icons/ui_icon_heart_empty.png").convert("RGBA")
    hh = he.copy()
    hh.alpha_composite(hf.crop((0, 0, 64, 128)), (0, 0))
    save_ui(hh, "icons/ui_icon_heart_half.png")
    save_ui(hh, "hud/ui_icon_heart_half.png")

    for col_src, ic_name in [
        ("lantern_fragment", "lantern_fragment"),
        ("memory_fragment", "memory_fragment"),
        ("secret_soul", "secret_collectible"),
        ("ancient_key", "key"),
    ]:
        cim = Image.open(ROOT / f"_source/collectibles/collectible_{col_src}_01.png").convert("RGBA")
        save_ui(cim, f"icons/ui_icon_{ic_name}.png", (128, 128))

    mk_icon("checkpoint", lambda d: (d.rounded_rectangle((114, 46, 142, 214), radius=10, fill=GOLD_DARK, outline=OUTLINE, width=9), d.ellipse((86, 78, 170, 164), fill=CYAN, outline=OUTLINE, width=10)))
    mk_icon("timer", lambda d: (d.ellipse((44, 54, 212, 222), fill=CREAM, outline=OUTLINE, width=11), d.rounded_rectangle((102, 28, 154, 52), radius=8, fill=GOLD, outline=OUTLINE, width=8), d.line([(128, 138), (128, 86)], fill=OUTLINE, width=11), d.line([(128, 138), (168, 156)], fill=DANGER, width=10)))
    mk_icon("trophy", lambda d: (d.polygon([(68, 54), (188, 54), (166, 148), (90, 148)], fill=GOLD, outline=OUTLINE), d.rounded_rectangle((112, 146, 144, 192), radius=6, fill=GOLD_DARK, outline=OUTLINE, width=8), d.rounded_rectangle((82, 188, 174, 214), radius=10, fill=GOLD, outline=OUTLINE, width=9)))

    def draw_star(d: ImageDraw.ImageDraw, filled: bool) -> None:
        pts = [(128 + math.cos(k * math.pi / 5 - math.pi / 2) * (92 if k % 2 == 0 else 42),
                132 + math.sin(k * math.pi / 5 - math.pi / 2) * (92 if k % 2 == 0 else 42)) for k in range(10)]
        d.polygon(pts, fill=GOLD if filled else NAVY_SURF)
        d.line(pts + [pts[0]], fill=OUTLINE, width=11)

    mk_icon("star", lambda d: draw_star(d, True))
    mk_icon("empty_star", lambda d: draw_star(d, False))
    mk_icon("lock", lambda d: (d.arc((82, 42, 174, 134), start=180, end=360, fill=GOLD_DARK, width=16), d.rounded_rectangle((62, 106, 194, 214), radius=22, fill=GOLD, outline=OUTLINE, width=11), d.ellipse((114, 144, 142, 172), fill=OUTLINE)))
    mk_icon("unlock", lambda d: (d.arc((114, 38, 206, 130), start=180, end=340, fill=CYAN, width=16), d.rounded_rectangle((56, 106, 188, 214), radius=22, fill=CYAN, outline=OUTLINE, width=11), d.ellipse((108, 144, 136, 172), fill=OUTLINE)))
    mk_icon("warning", lambda d: (d.polygon([(128, 38), (222, 206), (34, 206)], fill=DANGER), d.line([(128, 38), (222, 206), (34, 206), (128, 38)], fill=OUTLINE, width=12), d.rounded_rectangle((118, 96, 138, 152), radius=8, fill=CREAM), d.ellipse((118, 166, 138, 186), fill=CREAM)))

    # 8 Ability Icons
    abilities = {
        "ability_hop": (CYAN, lambda d: (d.arc((48, 96, 208, 220), start=180, end=360, fill=CYAN, width=16), d.ellipse((104, 72, 152, 132), fill=CREAM, outline=OUTLINE, width=9))),
        "ability_jump": (CYAN, lambda d: (d.polygon([(128, 38), (186, 108), (148, 108), (148, 196), (108, 196), (108, 108), (70, 108)], fill=CYAN), d.line([(128, 38), (186, 108), (148, 108), (148, 196), (108, 196), (108, 108), (70, 108), (128, 38)], fill=OUTLINE, width=10))),
        "ability_double_jump": (CYAN, lambda d: (d.ellipse((54, 156, 202, 204), outline=CYAN, width=10), d.ellipse((72, 118, 184, 154), outline=GOLD, width=10), d.polygon([(128, 34), (170, 92), (86, 92)], fill=CREAM, outline=OUTLINE))),
        "ability_charged_jump": (GOLD, lambda d: (d.ellipse((52, 52, 204, 204), fill=(244, 206, 133, 95)), d.polygon([(128, 34), (182, 116), (146, 116), (146, 212), (110, 212), (110, 116), (74, 116)], fill=GOLD, outline=OUTLINE))),
        "ability_ghost_dash": (CYAN, lambda d: ([d.rounded_rectangle((36, 84 + k * 36, 128, 100 + k * 36), radius=8, fill=LAVENDER) for k in range(3)], d.ellipse((116, 76, 216, 180), fill=CYAN, outline=OUTLINE, width=10))),
        "ability_ground_slam": (GOLD, lambda d: (d.polygon([(128, 204), (184, 132), (148, 132), (148, 44), (108, 44), (108, 132), (72, 132)], fill=GOLD, outline=OUTLINE), d.arc((36, 172, 220, 226), start=180, end=360, fill=CYAN, width=12))),
        "ability_spirit_phase": (LAVENDER, lambda d: (d.ellipse((58, 54, 174, 198), fill=(186, 164, 235, 130), outline=LAVENDER, width=8), d.ellipse((86, 54, 202, 198), fill=CYAN, outline=OUTLINE, width=10))),
        "ability_interact": (GOLD, lambda d: (d.rounded_rectangle((54, 58, 202, 168), radius=36, fill=CREAM, outline=OUTLINE, width=10), d.ellipse((92, 104, 110, 122), fill=OUTLINE), d.ellipse((120, 104, 138, 122), fill=OUTLINE), d.ellipse((148, 104, 166, 122), fill=OUTLINE))),
    }
    for ab_name, (_, fn) in abilities.items():
        mk_icon(ab_name, fn)

    # 12 Settings Icons
    mk_icon("music", lambda d: (d.line([(96, 172), (96, 62), (186, 46), (186, 156)], fill=CYAN, width=16), d.ellipse((58, 148, 112, 196), fill=GOLD, outline=OUTLINE, width=9), d.ellipse((148, 132, 202, 180), fill=GOLD, outline=OUTLINE, width=9)))
    mk_icon("sound", lambda d: (d.polygon([(52, 98), (98, 98), (148, 56), (148, 200), (98, 158), (52, 158)], fill=CYAN, outline=OUTLINE), d.arc((134, 76, 206, 180), start=-55, end=55, fill=GOLD, width=14)))
    mk_icon("sound_muted", lambda d: (d.polygon([(52, 98), (98, 98), (148, 56), (148, 200), (98, 158), (52, 158)], fill=LAVENDER, outline=OUTLINE), d.line([(168, 98), (216, 158)], fill=DANGER, width=14), d.line([(216, 98), (168, 158)], fill=DANGER, width=14)))
    mk_icon("ambient_sound", lambda d: [d.arc((36, 56 + k * 44, 220, 112 + k * 44), start=190, end=350, fill=CYAN if k != 1 else LAVENDER, width=14) for k in range(3)])
    mk_icon("vibration", lambda d: (d.rounded_rectangle((84, 48, 172, 208), radius=20, fill=GOLD, outline=OUTLINE, width=10), d.line([(46, 84), (34, 128), (46, 172)], fill=CYAN, width=12), d.line([(210, 84), (222, 128), (210, 172)], fill=CYAN, width=12)))
    mk_icon("gamepad", lambda d: (d.rounded_rectangle((36, 78, 220, 186), radius=46, fill=LAVENDER, outline=OUTLINE, width=11), d.line([(72, 132), (108, 132)], fill=OUTLINE, width=12), d.line([(90, 114), (90, 150)], fill=OUTLINE, width=12), d.ellipse((156, 108, 178, 130), fill=GOLD), d.ellipse((178, 130, 200, 152), fill=CYAN)))
    mk_icon("touch_control", lambda d: (d.arc((74, 38, 182, 128), start=190, end=350, fill=CYAN, width=12), d.rounded_rectangle((106, 78, 150, 208), radius=22, fill=CREAM, outline=OUTLINE, width=10)))
    mk_icon("graphics", lambda d: (d.rounded_rectangle((38, 52, 218, 184), radius=20, fill=NAVY_HI, outline=OUTLINE, width=10), d.polygon([(54, 174), (112, 110), (160, 156), (186, 128), (206, 174)], fill=CYAN), d.ellipse((158, 74, 192, 108), fill=GOLD)))
    mk_icon("language", lambda d: (d.ellipse((44, 44, 212, 212), fill=CYAN, outline=OUTLINE, width=11), d.ellipse((88, 44, 168, 212), outline=OUTLINE, width=9), d.line([(46, 128), (210, 128)], fill=OUTLINE, width=9)))
    mk_icon("accessibility", lambda d: (d.ellipse((104, 42, 152, 90), fill=GOLD, outline=OUTLINE, width=9), d.line([(56, 112), (200, 112)], fill=CYAN, width=16), d.line([(128, 104), (128, 162)], fill=CYAN, width=18), d.line([(128, 158), (88, 214)], fill=CYAN, width=16), d.line([(128, 158), (168, 214)], fill=CYAN, width=16)))
    mk_icon("save", lambda d: (d.rounded_rectangle((46, 46, 210, 210), radius=22, fill=CYAN, outline=OUTLINE, width=11), d.rounded_rectangle((78, 48, 178, 112), radius=10, fill=CREAM, outline=OUTLINE, width=8), d.rounded_rectangle((74, 140, 182, 208), radius=10, fill=NAVY_HI, outline=OUTLINE, width=8)))
    mk_icon("reset", lambda d: (d.arc((48, 48, 208, 208), start=35, end=315, fill=GOLD, width=18), d.polygon([(176, 38), (218, 78), (166, 94)], fill=GOLD, outline=OUTLINE)))
    print("Built complete 50-icon UI Icon Library.")


# ==============================================================================
# SECTION 17: GAMEPLAY & BOSS HUD
# ==============================================================================
def build_hud() -> None:
    hf = Image.open(UI / "hud/ui_icon_heart_full.png").convert("RGBA")
    # Heart damage & heal 4-frame sheets
    dmg_f, heal_f = [], []
    for i in range(4):
        t = i / 3.0
        sc = 1.18 - 0.35 * t
        nw = max(8, int(128 * sc))
        f_d = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        tinted = ImageEnhance.Brightness(hf).enhance(1.5 - 0.6 * t)
        f_d.alpha_composite(tinted.resize((nw, nw), Image.Resampling.LANCZOS), ((128 - nw) // 2, (128 - nw) // 2))
        dmg_f.append(f_d)

        f_h = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        f_h.alpha_composite(glow_ellipse((128, 128), (14, 14, 114, 114), (166, 237, 226), int(150 * math.sin(math.pi * (i + 1) / 5)), 12))
        hsc = 0.78 + 0.26 * math.sin(math.pi * (i + 1) / 4.2)
        hw = max(8, int(128 * hsc))
        f_h.alpha_composite(hf.resize((hw, hw), Image.Resampling.LANCZOS), ((128 - hw) // 2, (128 - hw) // 2))
        heal_f.append(f_h)

    save_ui(pack_spritesheet(dmg_f), "hud/ui_hud_heart_damage_sheet.png")
    save_ui(pack_spritesheet(heal_f), "hud/ui_hud_heart_heal_sheet.png")

    # Low health pulse vignette (960x540 scalable screen edge overlay)
    vig = Image.new("RGBA", (960, 540), (226, 86, 104, 0))
    vd = ImageDraw.Draw(vig)
    vd.rectangle((0, 0, 959, 539), outline=(226, 86, 104, 140), width=42)
    vig = vig.filter(ImageFilter.GaussianBlur(24))
    save_ui(vig, "hud/ui_hud_low_health_pulse.png")

    save_ui(glow_ellipse((128, 128), (16, 16, 112, 112), (166, 237, 226), 195, 14), "hud/ui_hud_counter_gain.png")
    sec_im = Image.open(UI / "icons/ui_icon_secret_collectible.png").convert("RGBA")
    save_ui(sec_im, "hud/ui_hud_secret_indicator.png")

    # Boss Health Bar components
    bf = Image.new("RGBA", (720, 64), (0, 0, 0, 0))
    bfd = ImageDraw.Draw(bf)
    bfd.rounded_rectangle((8, 10, 712, 54), radius=22, fill=NAVY_DEEP, outline=GOLD, width=5)
    bfd.rounded_rectangle((4, 6, 716, 58), radius=25, outline=OUTLINE, width=4)
    save_ui(bf, "hud/ui_boss_hp_frame.png")

    bfill = Image.new("RGBA", (692, 32), (0, 0, 0, 0))
    ImageDraw.Draw(bfill).rounded_rectangle((2, 2, 690, 30), radius=14, fill=DANGER)
    save_ui(bfill, "hud/ui_boss_hp_fill.png")

    bdelay = Image.new("RGBA", (692, 32), (0, 0, 0, 0))
    ImageDraw.Draw(bdelay).rounded_rectangle((2, 2, 690, 30), radius=14, fill=GOLD)
    save_ui(bdelay, "hud/ui_boss_hp_delayed_fill.png")

    bpf = Image.new("RGBA", (144, 144), (0, 0, 0, 0))
    bpfd = ImageDraw.Draw(bpf)
    bpfd.ellipse((8, 8, 136, 136), fill=NAVY_DEEP, outline=GOLD, width=8)
    bpfd.ellipse((4, 4, 140, 140), outline=OUTLINE, width=5)
    save_ui(bpf, "hud/ui_boss_portrait_frame.png")

    bnd = Image.new("RGBA", (360, 36), (0, 0, 0, 0))
    bndd = ImageDraw.Draw(bnd)
    bndd.line([(16, 18), (344, 18)], fill=GOLD, width=4)
    bndd.polygon([(180, 4), (196, 18), (180, 32), (164, 18)], fill=CYAN, outline=OUTLINE)
    save_ui(bnd, "hud/ui_boss_name_deco.png")

    bpm = Image.new("RGBA", (24, 48), (0, 0, 0, 0))
    ImageDraw.Draw(bpm).polygon([(12, 2), (22, 24), (12, 46), (2, 24)], fill=GOLD, outline=OUTLINE)
    save_ui(bpm, "hud/ui_boss_phase_marker.png")
    print("Built complete Gameplay & Boss Health Bar HUD.")


# ==============================================================================
# SECTION 18: WORLD MAP, LEVEL SELECTION & SCREEN ILLUSTRATIONS
# ==============================================================================
def build_maps_and_screens() -> None:
    poci_front = Image.open(ROOT / "characters/poci/concepts/char_poci_concept_front.png").convert("RGBA")
    poci_sleep = Image.open(ROOT / "characters/poci/animations/char_poci_sleeping_01.png").convert("RGBA")

    # 1. Panoramic World Map (1920x1080) + 5 World Location Islands (256x256)
    wmap = Image.new("RGBA", (1920, 1080), (20, 24, 46, 255))
    wd = ImageDraw.Draw(wmap)
    for y in range(1080):
        t = y / 1079.0
        wd.line([(0, y), (1920, y)], fill=(int(18 + 26 * t), int(24 + 34 * t), int(48 + 52 * t), 255))
    # Winding mystical spirit river / cloud sea
    wmap.alpha_composite(glow_ellipse((1920, 1080), (120, 160, 1800, 920), (166, 237, 226), 55, 85))

    worlds = [
        ("kampung_sunyi", (290, 740), (70, 126, 108, 255), GOLD),
        ("hutan_bambu", (650, 560), (96, 154, 114, 255), CYAN),
        ("pemakaman_tua", (980, 720), (108, 88, 146, 255), LAVENDER),
        ("candi_terlarang", (1320, 520), (156, 118, 88, 255), GOLD),
        ("alam_arwah", (1640, 320), (124, 198, 212, 255), CYAN),
    ]
    wd = ImageDraw.Draw(wmap)
    # Dotted adventure path connecting the 5 worlds
    for i in range(len(worlds) - 1):
        x0, y0 = worlds[i][1]
        x1, y1 = worlds[i + 1][1]
        for s in range(1, 9):
            t = s / 9.0
            px = int(x0 + (x1 - x0) * t)
            py = int(y0 + (y1 - y0) * t - 22 * math.sin(math.pi * t))
            wd.ellipse((px - 10, py - 10, px + 10, py + 10), fill=GOLD, outline=OUTLINE, width=4)

    for wname, (wx, wy), col, acc in worlds:
        # Soft world halo painted directly on full panoramic map (zero 256x256 clipping!)
        wmap.alpha_composite(glow_ellipse((1920, 1080), (wx - 150, wy - 130, wx + 150, wy + 130), acc[:3], 95, 36))
        # Individual 256x256 location island asset with safe inner glow margin
        loc = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        loc.alpha_composite(glow_ellipse((256, 256), (56, 74, 200, 206), acc[:3], 85, 13))
        ld = ImageDraw.Draw(loc)
        ld.polygon([(36, 152), (220, 152), (182, 214), (128, 236), (74, 214)], fill=(62, 66, 96, 255), outline=OUTLINE)
        ld.ellipse((28, 108, 228, 178), fill=col, outline=OUTLINE, width=8)
        # Signature miniature landmark per world
        if wname == "kampung_sunyi":
            ld.rounded_rectangle((88, 72, 168, 134), radius=8, fill=(112, 82, 74, 255), outline=OUTLINE, width=6)
            ld.polygon([(68, 78), (128, 36), (188, 78)], fill=(138, 78, 82, 255), outline=OUTLINE)
        elif wname == "hutan_bambu":
            for bx in (96, 128, 160):
                ld.rounded_rectangle((bx - 8, 34, bx + 8, 136), radius=6, fill=(158, 190, 142, 255), outline=OUTLINE, width=5)
        elif wname == "pemakaman_tua":
            ld.rounded_rectangle((102, 54, 154, 136), radius=24, fill=(122, 128, 162, 255), outline=OUTLINE, width=6)
        elif wname == "candi_terlarang":
            for ty, hw in [(106, 54), (78, 38), (50, 22)]:
                ld.rounded_rectangle((128 - hw, ty, 128 + hw, ty + 28), radius=6, fill=acc, outline=OUTLINE, width=6)
        else:
            ld.ellipse((86, 36, 170, 136), outline=CYAN, width=10)
            ld.ellipse((106, 56, 150, 116), fill=CREAM)
        save_ui(loc, f"maps/ui_map_loc_{wname}.png")
        wmap.alpha_composite(loc, (wx - 128, wy - 136))

    save_ui(wmap, "maps/ui_world_map_panoramic.png")

    # Map markers & Level Selection nodes
    path_seg = Image.new("RGBA", (128, 32), (0, 0, 0, 0))
    for px in (20, 64, 108):
        ImageDraw.Draw(path_seg).ellipse((px - 10, 6, px + 10, 26), fill=GOLD, outline=OUTLINE, width=4)
    save_ui(path_seg, "maps/ui_map_adventure_path.png")
    save_ui(path_seg, "maps/ui_level_path_segment.png")

    cur_m = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    ImageDraw.Draw(cur_m).polygon([(64, 108), (102, 46), (64, 20), (26, 46)], fill=GOLD, outline=OUTLINE)
    save_ui(cur_m, "maps/ui_map_current_marker.png")

    pm = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    p_head = poci_front.crop(poci_front.getbbox())
    p_hcrop = p_head.crop((0, 0, p_head.size[0], int(p_head.size[1] * 0.65)))
    pm_c, _ = place_on_canvas(p_hcrop, (128, 128), 0.86, "center")
    ImageDraw.Draw(pm).ellipse((14, 14, 114, 114), fill=NAVY_SURF, outline=CYAN, width=6)
    pm.alpha_composite(pm_c)
    save_ui(pm, "maps/ui_map_poci_marker.png")

    save_ui(glow_ellipse((512, 320), (24, 24, 488, 296), (92, 84, 134), 215, 32), "maps/ui_map_locked_fog.png")
    wc = Image.open(UI / "icons/ui_icon_trophy.png").convert("RGBA")
    save_ui(wc, "maps/ui_map_world_complete.png")

    node_specs = [
        ("default", NAVY_SURF, LAVENDER),
        ("unlocked", NAVY_HI, CYAN),
        ("completed", (58, 124, 114, 255), GOLD),
        ("locked", (64, 66, 86, 255), (124, 126, 148, 255)),
        ("current", GOLD, CREAM),
        ("boss", DANGER, GOLD),
        ("secret", LAV_DARK, CYAN),
    ]
    for nname, fill_c, rim_c in node_specs:
        nd = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        d = ImageDraw.Draw(nd)
        d.ellipse((28, 36, 228, 220), fill=fill_c, outline=OUTLINE, width=12)
        d.ellipse((42, 48, 214, 206), outline=rim_c, width=7)
        if nname == "boss":
            d.polygon([(84, 118), (94, 78), (128, 102), (162, 78), (172, 118)], fill=GOLD, outline=OUTLINE)
        save_ui(nd, f"maps/ui_level_node_{nname}.png", (128, 128))

    tf = Image.new("RGBA", (360, 220), (0, 0, 0, 0))
    ImageDraw.Draw(tf).rounded_rectangle((8, 8, 352, 212), radius=24, fill=NAVY_DEEP, outline=GOLD, width=6)
    save_ui(tf, "maps/ui_level_thumbnail_frame.png")

    st_full = Image.open(UI / "icons/ui_icon_star.png").convert("RGBA").resize((56, 56), Image.Resampling.LANCZOS)
    st_emp = Image.open(UI / "icons/ui_icon_empty_star.png").convert("RGBA").resize((56, 56), Image.Resampling.LANCZOS)
    for stars in range(4):
        sr = Image.new("RGBA", (192, 64), (0, 0, 0, 0))
        for k in range(3):
            sr.alpha_composite(st_full if k < stars else st_emp, (8 + k * 60, 4))
        save_ui(sr, f"maps/ui_level_stars_{stars}.png")

    # 2. Screen Illustrations: Main Menu, Pause, Result, Wardrobe, Loading, Tutorial
    fg_veg = Image.open(ROOT / "backgrounds/village/bg_village_foreground.png").convert("RGBA").crop((0, 720, 1920, 1080))
    save_ui(fg_veg, "illustrations/ui_menu_fg_vegetation.png")

    deco = Image.new("RGBA", (256, 64), (0, 0, 0, 0))
    dd = ImageDraw.Draw(deco)
    dd.line([(16, 32), (240, 32)], fill=LAVENDER, width=4)
    dd.polygon([(128, 12), (148, 32), (128, 52), (108, 32)], fill=CYAN, outline=OUTLINE)
    save_ui(deco, "illustrations/ui_menu_button_deco.png")
    save_ui(deco, "illustrations/ui_pause_menu_deco.png")

    # Pause Menu Poci Sleeping on Crescent Pillow (512x512)
    sl_im = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    sl_im.alpha_composite(glow_ellipse((512, 512), (76, 120, 436, 436), (186, 164, 235), 95, 28))
    ImageDraw.Draw(sl_im).ellipse((96, 336, 416, 432), fill=LAV_DARK, outline=OUTLINE, width=7)
    ps_c, _ = place_on_canvas(poci_sleep.crop(poci_sleep.getbbox()), (512, 512), 0.66, "center")
    sl_im.alpha_composite(ps_c, (0, -10))
    save_ui(sl_im, "illustrations/ui_pause_poci_sleeping.png")

    # Level Complete & Wardrobe
    save_ui(glow_ellipse((512, 512), (32, 32, 480, 480), (244, 206, 133), 155, 36), "illustrations/ui_result_reward_bg.png")
    bt = Image.new("RGBA", (220, 64), (0, 0, 0, 0))
    ImageDraw.Draw(bt).rounded_rectangle((6, 6, 214, 58), radius=24, fill=GOLD, outline=OUTLINE, width=5)
    save_ui(bt, "illustrations/ui_result_best_time_badge.png")

    wprev = Image.new("RGBA", (640, 720), (0, 0, 0, 0))
    wprev.alpha_composite(glow_ellipse((640, 720), (80, 100, 560, 620), (166, 237, 226), 95, 38))
    wpd = ImageDraw.Draw(wprev)
    wpd.rounded_rectangle((24, 24, 616, 696), radius=42, fill=(28, 32, 58, 220), outline=LAVENDER, width=6)
    wpd.ellipse((150, 540, 490, 636), fill=NAVY_HI, outline=CYAN, width=5)
    save_ui(wprev, "illustrations/ui_wardrobe_preview_bg.png")

    for sname, rim in [("slot_default", LAVENDER), ("slot_selected", GOLD), ("slot_locked", (110, 112, 136, 255))]:
        sl = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(sl).rounded_rectangle((8, 8, 152, 152), radius=26, fill=NAVY_SURF, outline=rim, width=6)
        save_ui(sl, f"illustrations/ui_wardrobe_{sname}.png")

    eq = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    eqd = ImageDraw.Draw(eq)
    eqd.ellipse((6, 6, 58, 58), fill=CYAN, outline=OUTLINE, width=5)
    eqd.line([(18, 34), (28, 44), (46, 22)], fill=OUTLINE, width=6)
    save_ui(eq, "illustrations/ui_wardrobe_equipped_badge.png")

    for rname, col in [("common", CREAM), ("rare", CYAN), ("epic", GOLD)]:
        rb = Image.new("RGBA", (128, 32), (0, 0, 0, 0))
        ImageDraw.Draw(rb).rounded_rectangle((4, 4, 124, 28), radius=12, fill=col, outline=OUTLINE, width=4)
        save_ui(rb, f"illustrations/ui_wardrobe_rarity_{rname}.png")

    for cname, col in [("skin", CREAM), ("aura", CYAN), ("trail", LAVENDER)]:
        ci = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
        ImageDraw.Draw(ci).ellipse((14, 14, 82, 82), fill=col, outline=OUTLINE, width=6)
        save_ui(ci, f"illustrations/ui_wardrobe_cat_{cname}.png")

    # Loading Screen
    lbg = Image.open(ROOT / "backgrounds/village/bg_village_sky.png").convert("RGBA")
    lbg.alpha_composite(Image.open(ROOT / "backgrounds/village/bg_village_fog.png").convert("RGBA"))
    save_ui(lbg, "illustrations/ui_loading_bg.png")
    save_ui(Image.open(UI / "controls/ui_form_progress_frame.png"), "illustrations/ui_loading_progress_frame.png")
    save_ui(Image.open(UI / "controls/ui_form_progress_fill.png"), "illustrations/ui_loading_progress_fill.png")

    lan_base = Image.open(ROOT / "props/village/env_village_hanging_lantern_01.png").convert("RGBA")
    lf_list = []
    for i in range(6):
        dy = int(round(math.sin(2 * math.pi * i / 6) * 8))
        fr = Image.new("RGBA", (128, 208), (0, 0, 0, 0))
        fr.alpha_composite(lan_base, (0, 8 + dy))
        lf_list.append(fr)
    save_ui(pack_spritesheet(lf_list), "illustrations/ui_loading_floating_lantern_sheet.png")

    # Tutorial Assets
    arr = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    ImageDraw.Draw(arr).polygon([(24, 44), (78, 44), (78, 22), (116, 64), (78, 106), (78, 84), (24, 84)], fill=GOLD, outline=OUTLINE)
    save_ui(arr, "illustrations/ui_tut_direction_arrow.png")
    save_ui(Image.open(UI / "icons/ui_icon_touch_control.png"), "illustrations/ui_tut_touch_gesture.png")

    tap = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    ImageDraw.Draw(tap).ellipse((24, 24, 104, 104), outline=CYAN, width=8)
    ImageDraw.Draw(tap).ellipse((46, 46, 82, 82), fill=GOLD, outline=OUTLINE, width=5)
    save_ui(tap, "illustrations/ui_tut_tap_indicator.png")

    hold = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    ImageDraw.Draw(hold).ellipse((16, 16, 112, 112), outline=GOLD, width=10)
    ImageDraw.Draw(hold).ellipse((34, 34, 94, 94), fill=(166, 237, 226, 175), outline=CYAN, width=6)
    save_ui(hold, "illustrations/ui_tut_hold_indicator.png")

    traj = Image.new("RGBA", (320, 160), (0, 0, 0, 0))
    td = ImageDraw.Draw(traj)
    for k in range(9):
        t = k / 8.0
        px = int(24 + 272 * t)
        py = int(136 - 108 * math.sin(math.pi * t))
        td.ellipse((px - 7, py - 7, px + 7, py + 7), fill=CYAN if k < 8 else GOLD, outline=OUTLINE, width=3)
    save_ui(traj, "illustrations/ui_tut_jump_trajectory.png")

    bub = Image.new("RGBA", (360, 160), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bub)
    bd.rounded_rectangle((12, 12, 348, 124), radius=34, fill=CREAM, outline=OUTLINE, width=6)
    bd.polygon([(64, 120), (96, 120), (54, 152)], fill=CREAM, outline=OUTLINE)
    save_ui(bub, "illustrations/ui_tut_speech_bubble.png")

    hmask = Image.new("RGBA", (512, 512), (16, 18, 32, 200))
    ImageDraw.Draw(hmask).ellipse((156, 156, 356, 356), fill=(0, 0, 0, 0))
    save_ui(hmask, "illustrations/ui_tut_highlight_mask.png")
    print("Built World Map, Level Selection, Wardrobe, Loading, and Tutorial UI screens.")


if __name__ == "__main__":
    build_branding()
    build_design_system()
    build_icons()
    build_hud()
    build_maps_and_screens()
