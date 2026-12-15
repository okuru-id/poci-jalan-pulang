import os
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
import torch
from diffusers import DiffusionPipeline
from diffusers.models.attention_processor import AttnProcessor2_0
from PIL import Image
OUT="/content/world2_bg/out"; MODEL_ID="RunDiffusion/Juggernaut-XL-v9"
P=("huge glowing pale full moon high in the center of a starry night sky, deep indigo fading to teal, tiny stars, "
   "wispy clouds, sky only, no horizon, no hills, no mountains, no trees, 2D painterly game art, teal night palette")
NEG=("photorealistic, 3D render, blurry, low quality, text, watermark, logo, characters, multiple moons, sun, daylight, landscape, hills, mountains, trees, ground, horizon, buildings")
pipe=DiffusionPipeline.from_pretrained(MODEL_ID, torch_dtype=torch.float16, variant="fp16", safety_checker=None, requires_safety_checker=False)
try: pipe.unet.set_attn_processor(AttnProcessor2_0())
except Exception as e: print("attn skip", e, flush=True)
try: pipe.enable_model_cpu_offload()
except Exception: pipe=pipe.to("cuda")
for fn in ("enable_slicing","enable_tiling"):
    try: getattr(pipe.vae, fn)()
    except Exception: pass
pipe.set_progress_bar_config(disable=True)
for i,seed in enumerate([111222, 333444]):
    gen=torch.Generator(device="cuda").manual_seed(seed)
    img=pipe(prompt=P, negative_prompt=NEG, width=1344, height=768, num_inference_steps=34, guidance_scale=8.0, generator=gen, output_type="pil").images[0]
    img=img.resize((1920,1080), Image.LANCZOS).convert("RGBA")
    img.save(f"{OUT}/bg_forest_sky_n{i+1}.png")
    torch.cuda.empty_cache(); print("DONE n", i+1, flush=True)
print("ALL4 DONE", flush=True)
