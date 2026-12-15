"""Batch TEXT-TO-IMAGE (SDXL) untuk 20 aset bamboo_forest — dari nol, tanpa sumber img2img.

Jalankan di VM Colab (sesi GPU):  python gen_bamboo_t2i.py
Output: /content/out/bamboo/*.png + /content/out/tilesets/tileset_forest_terrain.png

Model: Juggernaut XL v9 (SDXL, painterly) — menggantikan DreamShaper 8/SD1.5.
Fix OOM yang sama: AttnProcessor2_0 di UNet + enable_model_cpu_offload + VAE slicing/tiling.
Sprite digenerate di atas latar putih polos lalu alpha-nya diambil dari luminance
(jauh) di VM ini; pemotongan alpha final yang presisi dilakukan lokal memakai
sprite_pipeline.remove_solid_bg_exterior. Ukuran output akhir = ukuran _source.
"""
import os

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

import hashlib
import traceback

import numpy as np
import torch
from diffusers import DiffusionPipeline
from diffusers.models.attention_processor import AttnProcessor2_0
from PIL import Image

MODEL_ID = "RunDiffusion/Juggernaut-XL-v9"
OUT_BAMBOO = "/content/out/bamboo"
OUT_TILE = "/content/out/tilesets/tileset_forest_terrain.png"
os.makedirs(OUT_BAMBOO, exist_ok=True)
os.makedirs(os.path.dirname(OUT_TILE), exist_ok=True)

STYLE = ("2D hand-painted game asset, Indonesian misty bamboo forest at night, "
         "moonlit teal and deep green palette, soft painterly texture, detailed foliage, "
         "stylized flat illustration with clean dark outlines, no text, no watermark")
NEG = ("photorealistic, photograph, 3D render, CGI, blurry, low quality, deformed, noisy, "
       "oversaturated, text, watermark, logo, bright daylight, modern objects, background scenery")

# name -> (prompt khusus, ukuran target _source (W,H))
JOBS = {
    "bg_forest_sky.png": ("moonlit night sky gradient deep indigo to teal, soft clouds, "
                          "faint stars, large pale glowing moon, empty sky background layer, no trees", (1920, 1080)),
    "bg_forest_distant_bamboo.png": ("layers of distant tall bamboo stalks silhouettes receding into mist, "
                                     "segmented joints, deep teal night tones, atmospheric depth", (1920, 1080)),
    "bg_forest_dense_silhouettes.png": ("dense dark bamboo silhouettes and foliage masses, thick undergrowth, "
                                        "layered leaves, deep shadow teal, night forest depth layer", (1920, 1080)),
    "bg_forest_fog.png": ("soft drifting mist bands and fog wisps between bamboo trees, "
                          "ethereal pale teal fog, translucent layered clouds", (1920, 1080)),
    "bg_forest_foreground_leaves.png": ("foreground bamboo leaves and branches framing the top corners only, "
                                        "large detailed leaves in deep green, night vignette layer, transparent center", (1920, 1080)),
    "bg_forest_moonlight_rays.png": ("soft god rays of moonlight slanting through bamboo canopy, "
                                     "pale luminous beams in misty air, dark background", (1920, 1080)),
    "env_forest_bamboo_01.png": ("tall green bamboo stalks with clear segmented nodes and fresh leaves, "
                                 "slender upright culms, moss at the base, full-height plant sprite, centered, "
                                 "isolated on plain solid white background, game sprite", (256, 768)),
    "env_forest_bamboo_02.png": ("tall mature bamboo stalks with segmented nodes, denser leaves at top, "
                                 "slender upright culms, full-height plant sprite, centered, "
                                 "isolated on plain solid white background, game sprite", (256, 768)),
    "env_forest_root_platform.png": ("horizontal exposed forest root platform covered in moss, twisted roots "
                                     "and earthy wood top surface a character can stand on, side view, centered, "
                                     "isolated on plain solid white background, game sprite", (384, 128)),
    "env_forest_shallow_water_sheet.png": ("shallow clear stream water surface, gentle ripples and sparkles, "
                                           "animated water strip, side view, wide horizontal strip", (532, 72)),
    "env_forest_shrine.png": ("small ancient mossy stone forest shrine with a tiny pitched roof, carved stone "
                              "details, incense offering, sacred spirit shrine, front view, centered, "
                              "isolated on plain solid white background, game sprite", (448, 512)),
    "env_forest_waterfall_sheet.png": ("vertical waterfall streams cascading down rocks, white foam and spray, "
                                       "animated waterfall sheet, front view", (532, 264)),
    "env_forest_ancient_stones.png": ("stack of mossy ancient carved stones with faint glowing runes, "
                                      "weathered stone ruins, centered, isolated on plain solid white background, game sprite", (320, 384)),
    "env_forest_fallen_bamboo.png": ("fallen bamboo logs lying horizontally on forest floor, cut stalks with leaves, "
                                     "side view, centered, isolated on plain solid white background, game sprite", (512, 192)),
    "env_forest_firefly_cluster.png": ("cluster of glowing fireflies over small plants, soft luminous dots with trails, "
                                       "centered, isolated on plain solid white background, game sprite", (256, 256)),
    "env_forest_glowing_mushrooms.png": ("cluster of glowing teal mushrooms on mossy stump, bioluminescent caps, "
                                         "centered, isolated on plain solid white background, game sprite", (256, 256)),
    "env_forest_hanging_vines.png": ("long hanging vines with leaves dangling from above, tropical forest vines, "
                                     "centered, isolated on plain solid white background, game sprite", (256, 512)),
    "env_forest_small_flowers.png": ("small patch of wild forest flowers and grass blades, tiny blossoms, "
                                     "centered, isolated on plain solid white background, game sprite", (256, 192)),
    "env_forest_tree_roots.png": ("exposed tree roots spreading over mossy ground, tangled root system, "
                                  "centered, isolated on plain solid white background, game sprite", (512, 256)),
    "tileset_forest_terrain.png": ("forest terrain tileset sheet, grass dirt stone root and bamboo platform tiles, "
                                   "clean 4x3 tile grid, flat top-down side-view platform tiles, game tileset", (1024, 768)),
}


def round8(n):
    return max(64, int(round(n / 8.0)) * 8)


def gen_size(w, h, is_bg):
    """SDXL-native generation size: bg 1344x768 (16:9), sprite sisi terpanjang 1024."""
    if is_bg:
        return 1344, 768
    scale = min(1024 / max(w, h), 1024 / max(w, h)) if max(w, h) < 1024 else 1024 / max(w, h)
    scale = max(scale, 1.0) if max(w, h) <= 1024 else scale
    # naikkan sprite kecil ke ~1024 sisi terpanjang, batasi total piksel SDXL
    target = 1024
    s = target / max(w, h)
    if w * s * h * s > 1344 * 768 * 1.15:
        s = (1344 * 768 * 1.15 / (w * h)) ** 0.5
    return round8(w * s), round8(h * s)


def seed_for(name):
    return int(hashlib.md5(("t2i:" + name).encode()).hexdigest()[:10], 16) % 2_000_000_000


def white_to_alpha(img_rgb: Image.Image) -> Image.Image:
    """Latar putih polos -> alpha dari jarak ke putih (kasar, untuk VM).
    Pemotongan presisi dilakukan lokal dengan sprite_pipeline."""
    a = np.asarray(img_rgb.convert("RGB")).astype(np.float32)
    dist = 255.0 - a.mean(axis=2)  # 0 di putih murni, besar di subjek gelap
    alpha = np.clip(dist / 90.0, 0.0, 1.0)
    out = np.dstack([a, alpha * 255.0]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def main():
    print(f"loading {MODEL_ID} ...", flush=True)
    pipe = DiffusionPipeline.from_pretrained(
        MODEL_ID, torch_dtype=torch.float16, variant="fp16",
        safety_checker=None, requires_safety_checker=False)
    try:
        pipe.unet.set_attn_processor(AttnProcessor2_0())
        print("attention: AttnProcessor2_0 (SDPA) aktif di UNet", flush=True)
    except Exception as e:
        print("attn processor skip:", e, flush=True)
    try:
        pipe.enable_model_cpu_offload()
        print("cpu offload aktif", flush=True)
    except Exception as e:
        pipe = pipe.to("cuda")
        print("cpu offload skip, fallback .to(cuda):", e, flush=True)
    for fn in ("enable_slicing", "enable_tiling"):
        try:
            getattr(pipe.vae, fn)()
        except Exception as e:
            print(f"vae {fn} skip:", e, flush=True)
    pipe.set_progress_bar_config(disable=True)
    torch.cuda.empty_cache()
    print("pipeline ready:", torch.cuda.get_device_name(0), flush=True)

    jobs = []
    for name, (prompt, (tw, th)) in JOBS.items():
        is_bg = name.startswith("bg_")
        dst = OUT_TILE if name == "tileset_forest_terrain.png" else os.path.join(OUT_BAMBOO, name)
        jobs.append((name, prompt, (tw, th), dst, is_bg))
    jobs.sort(key=lambda j: (j[4] is False, j[0]))  # sprite dulu (cepat), bg terakhir

    ok, fail = 0, []
    for name, prompt, (tw, th), dst, is_bg in jobs:
        try:
            gw, gh = gen_size(tw, th, is_bg)
            gen = torch.Generator(device="cuda").manual_seed(seed_for(name))
            img = pipe(prompt=f"{prompt}, {STYLE}", negative_prompt=NEG,
                       width=gw, height=gh, num_inference_steps=32, guidance_scale=7.0,
                       generator=gen, output_type="pil").images[0]
            if is_bg or "sheet" in name or name.startswith("tileset"):
                out = img.resize((tw, th), Image.LANCZOS).convert("RGBA")
            else:
                rgba = white_to_alpha(img)
                # tempatkan subjek di kanvas target dengan pivot bawah-tengah
                bbox = rgba.getbbox()
                canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
                if bbox:
                    crop = rgba.crop(bbox)
                    scale = min(tw / crop.width, th / crop.height)
                    nw, nh = max(1, int(crop.width * scale)), max(1, int(crop.height * scale))
                    crop = crop.resize((nw, nh), Image.LANCZOS)
                    canvas.alpha_composite(crop, ((tw - nw) // 2, th - nh))
                out = canvas
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            out.save(dst)
            torch.cuda.empty_cache()
            ok += 1
            print(f"DONE {name} gen {gw}x{gh} -> {tw}x{th}", flush=True)
        except Exception as e:
            torch.cuda.empty_cache()
            fail.append(name)
            print(f"FAIL {name}: {e}", flush=True)
            traceback.print_exc()
    print(f"ALL DONE ok={ok} fail={fail}", flush=True)


if __name__ == "__main__":
    main()
