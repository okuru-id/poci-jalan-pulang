"""Batch 2 background World 2: sky berbulan + layer siluet terisolasi di latar putih."""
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
STYLE = "2D painterly game art, teal night palette, clean shapes, no text"
NEG = ("photorealistic, 3D render, blurry, low quality, text, watermark, logo, characters, people, "
       "multiple moons, two moons, sun, daylight, frame, border, collage")

JOBS = {
    "bg_forest_sky.png": (
        "empty night sky background, deep indigo blending to teal at horizon, stars, "
        "one large glowing pale full moon in the upper right, no trees, no landscape, no ground, no mountains"),
    "bg_forest_distant_bamboo.png": (
        "distant tall bamboo stalks and soft leafy bamboo silhouettes, hazy deep teal shapes, "
        "bamboo band covering the lower half of the image, upper area completely empty flat pure white, "
        "isolated on plain solid pure white background, no moon, no sky, no ground, no gradient"),
    "bg_forest_dense_silhouettes.png": (
        "dark bamboo forest silhouette layer, nearly black navy teal bamboo stalks with leafy branches "
        "and undergrowth bushes growing from the bottom edge, upper area empty, "
        "isolated on plain solid pure white background, no moon, no sky, no ground, no gradient"),
    "bg_forest_foreground_leaves.png": (
        "bamboo leaves and branches hanging from the top edge and top corners only, dark green leaf clusters, "
        "center and bottom completely empty, isolated on plain solid pure white background, "
        "no sky, no moon, no tree trunks, no ground"),
}

def seed_for(name):
    return int(hashlib.md5(("world2bg2:" + name).encode()).hexdigest()[:10], 16) % 2_000_000_000

def main():
    print("loading", MODEL_ID, flush=True)
    pipe = DiffusionPipeline.from_pretrained(
        MODEL_ID, torch_dtype=torch.float16, variant="fp16",
        safety_checker=None, requires_safety_checker=False)
    try:
        pipe.unet.set_attn_processor(AttnProcessor2_0())
    except Exception as e:
        print("attn skip:", e, flush=True)
    try:
        pipe.enable_model_cpu_offload()
    except Exception as e:
        pipe = pipe.to("cuda")
    for fn in ("enable_slicing", "enable_tiling"):
        try:
            getattr(pipe.vae, fn)()
        except Exception:
            pass
    pipe.set_progress_bar_config(disable=True)
    torch.cuda.empty_cache()
    print("ready", flush=True)
    ok = 0; fail = []
    for name, prompt in JOBS.items():
        try:
            gen = torch.Generator(device="cuda").manual_seed(seed_for(name))
            img = pipe(prompt=f"{prompt}, {STYLE}", negative_prompt=NEG,
                       width=1344, height=768, num_inference_steps=34, guidance_scale=7.5,
                       generator=gen, output_type="pil").images[0]
            img = img.resize((1920, 1080), Image.LANCZOS).convert("RGBA")
            img.save(os.path.join(OUT, name.replace(".png", "_v2.png")))
            torch.cuda.empty_cache(); ok += 1
            print("DONE", name, flush=True)
        except Exception as e:
            torch.cuda.empty_cache(); fail.append(name)
            print("FAIL", name, e, flush=True)
            traceback.print_exc()
    print(f"ALL2 DONE ok={ok} fail={fail}", flush=True)

if __name__ == "__main__":
    main()
