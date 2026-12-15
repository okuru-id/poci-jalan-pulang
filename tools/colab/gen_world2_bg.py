"""Batch 6 background layer World 2 (Hutan Bambu) via txt2img SDXL Juggernaut XL v9.
Dijalankan di VM Colab: python /content/world2_bg/gen_world2_bg.py
Output: /content/world2_bg/out/*.png (1920x1080 RGBA mentah; alpha dirapikan lokal).
"""
import os
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
import hashlib, traceback
import torch
from diffusers import DiffusionPipeline
from diffusers.models.attention_processor import AttnProcessor2_0
from PIL import Image

MODEL_ID = "RunDiffusion/Juggernaut-XL-v9"
OUT = "/content/world2_bg/out"
os.makedirs(OUT, exist_ok=True)

STYLE = ("2D hand-painted video game parallax background art, Indonesian misty bamboo forest at night, "
         "teal emerald and deep navy palette, soft painterly brushwork, stylized illustration, "
         "clean shapes, high detail, no text, no watermark, no characters, no UI")
NEG = ("photorealistic, photograph, 3D render, CGI, blurry, low quality, deformed, noisy, oversaturated, "
       "text, watermark, logo, bright daylight, modern objects, characters, people, animals, "
       "multiple moons, two moons, several moons, sun, bright sun disc, lens flare, "
       "frame, border, split image, collage")

JOBS = {
    "bg_forest_sky.png": (
        "wide empty night sky background, deep indigo at the top transitioning to teal and emerald near the horizon, "
        "scattered tiny stars, soft thin wispy clouds low near the horizon, ONE single glowing pale full moon in the upper right, "
        "empty sky, no trees, no bamboo, no branches, no buildings, no mountains, no ground, single moon only"),
    "bg_forest_moonlight_rays.png": (
        "diagonal soft god rays of pale mint moonlight slanting down from the top right through mist, "
        "volumetric light beams, translucent luminous shafts fading into darkness, "
        "isolated on pure solid black background, light rays only, no moon disc, no trees, no leaves, no landscape, no ground"),
    "bg_forest_distant_bamboo.png": (
        "far background layer of distant tall bamboo stalks and soft leafy bamboo silhouettes receding into thick teal mist, "
        "low contrast deep teal and dark turquoise shapes, dense vertical bamboo forest band covering the lower two thirds, "
        "top area fading into flat solid dark teal background, no moon, no sun, no stars, no ground, no path"),
    "bg_forest_dense_silhouettes.png": (
        "midground layer of dense dark bamboo forest silhouettes, clusters of tall bamboo stalks with leafy branches and thick undergrowth bushes along the bottom, "
        "nearly black navy and deep teal flat layered shapes, isolated on flat solid medium teal background, "
        "no moon, no stars, no light beams, no sky detail, no characters"),
    "bg_forest_fog.png": (
        "soft drifting mist bands and wispy fog clouds floating horizontally, ethereal pale mint and teal translucent fog, "
        "isolated on pure solid black background, soft glowing haze only, no trees, no bamboo, no leaves, no moon, no sky, no ground, no objects"),
    "bg_forest_foreground_leaves.png": (
        "foreground bamboo leaves and branches framing only the top left and top right corners, "
        "large detailed dark green bamboo leaf clusters hanging down from the top edge, "
        "center and bottom completely empty flat solid medium teal background, no moon, no sky, no tree trunks, no ground, no characters"),
}

def seed_for(name):
    return int(hashlib.md5(("world2bg:" + name).encode()).hexdigest()[:10], 16) % 2_000_000_000

def main():
    print("loading", MODEL_ID, flush=True)
    pipe = DiffusionPipeline.from_pretrained(
        MODEL_ID, torch_dtype=torch.float16, variant="fp16",
        safety_checker=None, requires_safety_checker=False)
    try:
        pipe.unet.set_attn_processor(AttnProcessor2_0())
        print("attention SDPA on UNet", flush=True)
    except Exception as e:
        print("attn skip:", e, flush=True)
    try:
        pipe.enable_model_cpu_offload()
        print("cpu offload on", flush=True)
    except Exception as e:
        pipe = pipe.to("cuda")
        print("cpu offload skip:", e, flush=True)
    for fn in ("enable_slicing", "enable_tiling"):
        try:
            getattr(pipe.vae, fn)()
        except Exception as e:
            print("vae", fn, "skip:", e, flush=True)
    pipe.set_progress_bar_config(disable=True)
    torch.cuda.empty_cache()
    print("pipeline ready:", torch.cuda.get_device_name(0), flush=True)

    ok = 0
    fail = []
    for name, prompt in JOBS.items():
        try:
            gen = torch.Generator(device="cuda").manual_seed(seed_for(name))
            img = pipe(prompt=f"{prompt}, {STYLE}", negative_prompt=NEG,
                       width=1344, height=768, num_inference_steps=32, guidance_scale=7.0,
                       generator=gen, output_type="pil").images[0]
            img = img.resize((1920, 1080), Image.LANCZOS).convert("RGBA")
            dst = os.path.join(OUT, name)
            img.save(dst)
            torch.cuda.empty_cache()
            ok += 1
            print(f"DONE {name}", flush=True)
        except Exception as e:
            torch.cuda.empty_cache()
            fail.append(name)
            print(f"FAIL {name}: {e}", flush=True)
            traceback.print_exc()
    print(f"ALL DONE ok={ok} fail={fail}", flush=True)

if __name__ == "__main__":
    main()
