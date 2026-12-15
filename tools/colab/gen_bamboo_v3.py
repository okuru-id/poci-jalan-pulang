"""Batch img2img DreamShaper 8 HIRES untuk 20 aset bamboo_forest — perbaikan detail.

Jalankan di VM Colab (sesi GPU):  python gen_bamboo_v3.py
Input : /content/in/bamboo/*.png + /content/in/tilesets/tileset_forest_terrain.png
        (sumber = backup pra-AI: tools/colab/backup_pre_v2/assets/_source/**)
Output: /content/out/bamboo/*.png + /content/out/tilesets/tileset_forest_terrain.png

v3 vs v2 (keluhan: W2 kurang hires/kurang detail dibanding W1):
- Ukuran kerja bg 512px -> 1024px (sebelumnya di-upscale 3,75x dari 512px).
- Sprite kecil di-upscale 2x SEBELUM img2img (256px -> 512px, dst.) supaya
  model menggambar detail pada resolusi itu, bukan menghaluskan gambar kecil.
- Strength naik (bg 0.32->0.45, sprite 0.42->0.55, sheets 0.30->0.40,
  tileset 0.40->0.50) agar tekstur baru benar-benar terbentuk.
- Steps 24 -> 30. Fix OOM v2 tetap dipakai (SDPA di UNet + cpu offload + VAE slicing/tiling).
Blend di atas gambar asal menjaga alpha & komposisi; ukuran output = ukuran asal.
"""
import os

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

import hashlib
import traceback

import numpy as np
import torch
from diffusers import AutoPipelineForImage2Image
from diffusers.models.attention_processor import AttnProcessor2_0
from PIL import Image

IN_BAMBOO = "/content/in/bamboo"
OUT_BAMBOO = "/content/out/bamboo"
IN_TILE = "/content/in/tilesets/tileset_forest_terrain.png"
OUT_TILE = "/content/out/tilesets/tileset_forest_terrain.png"
os.makedirs(OUT_BAMBOO, exist_ok=True)
os.makedirs(os.path.dirname(OUT_TILE), exist_ok=True)

STYLE = ("2D hand-painted game asset, Indonesian misty bamboo forest at night, "
         "moonlit teal and deep green palette, soft painterly texture, detailed foliage, "
         "stylized village game illustration, no text, no watermark")
NEG = ("photorealistic, 3D render, CGI, blurry, low quality, deformed, noisy, oversaturated, "
       "text, watermark, logo, bright daylight, modern objects")

PROMPTS = {
    "bg_forest_sky.png": ("moonlit night sky gradient, deep indigo to teal, soft clouds, "
                          "faint stars, large pale moon glow, empty sky background layer"),
    "bg_forest_distant_bamboo.png": ("layers of distant tall bamboo stalks silhouettes receding into mist, "
                                     "segmented joints, deep teal night tones, atmospheric depth"),
    "bg_forest_dense_silhouettes.png": ("dense dark bamboo silhouettes and foliage masses, thick undergrowth, "
                                        "layered leaves, deep shadow teal, night forest depth layer"),
    "bg_forest_fog.png": ("soft drifting mist bands and fog wisps between bamboo trees, ethereal pale teal fog"),
    "bg_forest_foreground_leaves.png": ("foreground bamboo leaves and branches framing the edges, "
                                        "large detailed leaves in deep green, night vignette layer"),
    "bg_forest_moonlight_rays.png": ("soft god rays of moonlight slanting through bamboo canopy, "
                                     "pale luminous beams in misty air"),
    "env_forest_bamboo_01.png": ("tall green bamboo stalks with clear segmented nodes and fresh leaves, "
                                 "slender upright culms, moss at the base, full-height plant sprite"),
    "env_forest_bamboo_02.png": ("tall mature bamboo stalks with segmented nodes, denser leaves at top, "
                                 "slender upright culms, full-height plant sprite"),
    "env_forest_root_platform.png": ("horizontal exposed forest root platform covered in moss, "
                                     "twisted roots and earthy wood top surface a character can stand on"),
    "env_forest_shallow_water_sheet.png": ("shallow clear stream water surface, gentle ripples and sparkles, "
                                           "animated water strip"),
    "env_forest_shrine.png": ("small ancient mossy stone forest shrine with a tiny pitched roof, "
                              "carved stone details, incense offering, sacred spirit shrine"),
    "env_forest_waterfall_sheet.png": ("vertical waterfall streams cascading down rocks, white foam and spray, "
                                       "animated waterfall sheet"),
    "env_forest_ancient_stones.png": ("stack of mossy ancient carved stones with faint glowing runes, "
                                      "weathered stone ruins"),
    "env_forest_fallen_bamboo.png": ("fallen bamboo logs lying horizontally on forest floor, cut stalks with leaves"),
    "env_forest_firefly_cluster.png": ("cluster of glowing fireflies over small plants, soft luminous dots with trails"),
    "env_forest_glowing_mushrooms.png": ("cluster of glowing teal mushrooms on mossy stump, bioluminescent caps"),
    "env_forest_hanging_vines.png": ("long hanging vines with leaves dangling from above, tropical forest vines"),
    "env_forest_small_flowers.png": ("small patch of wild forest flowers and grass blades, tiny blossoms"),
    "env_forest_tree_roots.png": ("exposed tree roots spreading over mossy ground, tangled root system"),
    "tileset_forest_terrain.png": ("forest terrain tileset sheet, grass dirt stone root and bamboo platform tiles, "
                                   "clean tile grid, top-down side-view platform tiles"),
}


def round8(n):
    return max(64, int(round(n / 8.0)) * 8)


def work_size(w, h, is_bg):
    """Ukuran kerja HIRES v3 (target menyamai ketajaman W1 yang digambar di kanvas besar):
    bg 1920px -> 1024px; sprite di-upscale 2x (min 512px sisi terpanjang) agar model
    menggambar detail di resolusi itu; bila sudah >768px dibatasi 768px."""
    if is_bg:
        scale = 1024 / max(w, h)
    else:
        scale = max(2.0, 512 / max(w, h))
        if max(w, h) * scale > 768:
            scale = 768 / max(w, h) if w * 2 > 768 or h * 2 > 768 else scale
            if max(w, h) > 768:
                scale = 768 / max(w, h)
    return round8(w * scale), round8(h * scale)


def seed_for(name):
    return int(hashlib.md5(name.encode()).hexdigest()[:8], 16) % 100000


def process(pipe, src, dst, prompt, strength, is_bg=False):
    orig = Image.open(src).convert("RGBA")
    W, H = orig.size
    ww, wh = work_size(W, H, is_bg)
    inp = orig.resize((ww, wh), Image.LANCZOS).convert("RGB")
    gen = pipe(prompt=prompt, negative_prompt=NEG, image=inp,
               strength=strength, num_inference_steps=30, guidance_scale=7.5,
               generator=torch.Generator(device="cuda").manual_seed(seed_for(os.path.basename(src))),
               output_type="pil").images[0]
    gen = gen.resize((W, H), Image.LANCZOS).convert("RGB")
    o = np.asarray(orig).astype(np.float32)
    g = np.asarray(gen).astype(np.float32)
    blend = 0.70 if is_bg else 0.85
    rgb = g * blend + o[:, :, :3] * (1 - blend)
    out = np.dstack([rgb, o[:, :, 3]]).astype(np.uint8)
    out[o[:, :, 3] == 0, :3] = 0  # area transparan tetap bersih (menghindari halo)
    Image.fromarray(out, "RGBA").save(dst)
    print(f"DONE {os.path.basename(src)} {W}x{H} -> work {ww}x{wh} strength={strength}", flush=True)


def main():
    print("loading DreamShaper 8 ...", flush=True)
    pipe = AutoPipelineForImage2Image.from_pretrained(
        "Lykon/dreamshaper-8", torch_dtype=torch.float16, variant="fp16",
        safety_checker=None, requires_safety_checker=False)
    # --- perbaikan OOM yang sebenarnya ---
    # 1) SDPA/flash attention: tidak membangun matriks atensi [N,N] di memori.
    #    Di diffusers >=0.32 set_attn_processor ada di UNet, bukan di pipeline
    #    (pipeline 0.43 tidak punya method itu -> AttributeError).
    try:
        pipe.unet.set_attn_processor(AttnProcessor2_0())
        print("attention: AttnProcessor2_0 (SDPA) aktif di UNet", flush=True)
    except Exception as e:
        print("attn processor skip:", e, flush=True)
    # 2) CPU offload per-blok: hanya modul aktif yang di GPU.
    try:
        pipe.enable_model_cpu_offload()
        print("cpu offload aktif", flush=True)
    except Exception as e:
        pipe = pipe.to("cuda")
        print("cpu offload skip, fallback .to(cuda):", e, flush=True)
    # 3) VAE tetap hemat (slicing+tiling).
    for fn in ("enable_slicing", "enable_tiling"):
        try:
            getattr(pipe.vae, fn)()
        except Exception as e:
            print(f"vae {fn} skip:", e, flush=True)
    pipe.set_progress_bar_config(disable=True)
    torch.cuda.empty_cache()
    print("pipeline ready:", torch.cuda.get_device_name(0), flush=True)

    jobs = []
    for name, prompt in PROMPTS.items():
        if name == "tileset_forest_terrain.png":
            jobs.append((IN_TILE, OUT_TILE, prompt, 0.50, False))
            continue
        is_bg = name.startswith("bg_")
        strength = 0.45 if is_bg else (0.40 if "sheet" in name else 0.55)
        jobs.append((os.path.join(IN_BAMBOO, name), os.path.join(OUT_BAMBOO, name), prompt, strength, is_bg))

    jobs.sort(key=lambda j: (j[1].startswith("/content/out/bamboo/bg_"), j[1]))
    ok, fail = 0, []
    for src, dst, prompt, strength, is_bg in jobs:
        try:
            if not os.path.exists(src):
                raise FileNotFoundError(src)
            process(pipe, src, dst, f"{prompt}, {STYLE}", strength, is_bg)
            torch.cuda.empty_cache()
            ok += 1
        except Exception as e:
            torch.cuda.empty_cache()
            fail.append(os.path.basename(src))
            print(f"FAIL {src}: {e}", flush=True)
            traceback.print_exc()
    print(f"ALL DONE ok={ok} fail={fail}", flush=True)


if __name__ == "__main__":
    main()
