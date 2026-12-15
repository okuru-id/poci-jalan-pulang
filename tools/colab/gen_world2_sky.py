import os
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
import torch
from diffusers import DiffusionPipeline
from diffusers.models.attention_processor import AttnProcessor2_0
from PIL import Image
OUT="/content/world2_bg/out"
MODEL_ID="RunDiffusion/Juggernaut-XL-v9"
P=("a large glowing pale full moon in a starry night sky, deep indigo blending to teal at the horizon, tiny stars, "
   "wispy clouds, empty sky, no trees, no mountains, no ground, 2D painterly game art, teal night palette")
NEG=("photorealistic, 3D render, blurry, low quality, text, watermark, logo, characters, multiple moons, two moons, sun, daylight, landscape, trees, mountains, ground")
pipe=DiffusionPipeline.from_pretrained(MODEL_ID, torch_dtype=torch.float16, variant="fp16", safety_checker=None, requires_safety_checker=False)
try: pipe.unet.set_attn_processor(AttnProcessor2_0())
except Exception as e: print("attn skip", e, flush=True)
try: pipe.enable_model_cpu_offload()
except Exception: pipe=pipe.to("cuda")
for fn in ("enable_slicing","enable_tiling"):
    try: getattr(pipe.vae, fn)()
    except Exception: pass
pipe.set_progress_bar_config(disable=True)
for i,seed in enumerate([1234567, 7654321]):
    gen=torch.Generator(device="cuda").manual_seed(seed)
    img=pipe(prompt=P, negative_prompt=NEG, width=1344, height=768, num_inference_steps=34, guidance_scale=7.5, generator=gen, output_type="pil").images[0]
    img=img.resize((1920,1080), Image.LANCZOS).convert("RGBA")
    img.save(f"{OUT}/bg_forest_sky_m{i+1}.png")
    torch.cuda.empty_cache()
    print("DONE moon", i+1, flush=True)
print("ALL3 DONE", flush=True)
