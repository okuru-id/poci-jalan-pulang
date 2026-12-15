#!/usr/bin/env python3
"""Generate review candidates from existing World 2 character frames."""
import json
from pathlib import Path

import torch
from PIL import Image
from diffusers import StableDiffusionXLImg2ImgPipeline

ROOT = Path('/content/world2-reference')
OUT = Path('/content/out/world2-reference')
OUT.mkdir(parents=True, exist_ok=True)
pipe = StableDiffusionXLImg2ImgPipeline.from_pretrained(
    'RunDiffusion/Juggernaut-XL-v9', torch_dtype=torch.float16,
    variant='fp16', use_safetensors=True, local_files_only=True,
)
pipe.load_lora_weights('artificialguybr/CuteCartoonRedmond',
    weight_name='CuteCartoonRedmond-ExCRedmAF.safetensors', local_files_only=True)
pipe.set_adapters(['default_0'], adapter_weights=[0.45])
pipe.enable_model_cpu_offload()
pipe.vae.enable_slicing()
pipe.vae.enable_tiling()
for name, prompt in [
    ('poci', 'ExCRedmAF, cute chibi pocong, white tied shroud, side view facing right, simple clean 2D game sprite'),
    ('tuyul', 'ExCRedmAF, cute tiny tuyul, pale blue skin, green clothes, side view facing right, simple clean 2D game sprite'),
]:
    original = Image.open(ROOT / f'{name}.png').convert('RGBA')
    # Preserve the source canvas and its alpha instead of guessing a generated matte.
    ref = original.resize((768, 768), Image.Resampling.LANCZOS)
    background = Image.new('RGB', ref.size, (220, 220, 220))
    background.paste(ref, mask=ref.getchannel('A'))
    print(f'GENERATING {name}', flush=True)
    with torch.inference_mode():
        generated = pipe(prompt=prompt, negative_prompt='different character, text, watermark, extra limbs, scary',
            image=background, strength=0.20, num_inference_steps=25,
            guidance_scale=5.0, generator=torch.Generator('cpu').manual_seed(42)).images[0]
    generated = generated.resize(original.size, Image.Resampling.LANCZOS).convert('RGBA')
    generated.putalpha(original.getchannel('A'))
    generated.save(OUT / f'{name}.png')
    (OUT / f'{name}.json').write_text(json.dumps({'reference': name, 'strength': 0.20,
        'lora': 'artificialguybr/CuteCartoonRedmond', 'seed': 42}, indent=2))
    print(f'SAVED {name}', flush=True)
