#!/usr/bin/env python3
"""Generate 2D platformer backgrounds with cached Juggernaut XL v9 on Colab."""
import argparse
import json
import os
import re
import time
from pathlib import Path

MODEL = 'RunDiffusion/Juggernaut-XL-v9'
STYLE = ('2D side-scrolling platformer game background, hand-painted stylized fantasy '
         'illustration, Indonesian tropical landscape, painterly textures, atmospheric '
         'perspective, cohesive muted jade and teal palette, warm amber highlights, '
         'wide side-on composition, readable silhouette, low contrast lower third, '
         'environment only, no characters')
NEGATIVE = ('people, human, character, creature, animal, sprite sheet, grid, collage, '
            'multiple panels, text, letters, watermark, logo, UI, photorealistic, '
            '3d render, extreme perspective, close-up, blurry, noisy, oversaturated')
PRESETS = {
    'bg_forest_sky': 'distant tropical forest canopy below a vast misty dawn sky, soft clouds, distant mountain silhouettes, open sky',
    'env_forest_shrine': 'abandoned small Javanese stone shrine among bamboo, moss-covered rocks, soft shafts of sunlight, quiet magical atmosphere',
    'env_forest_waterfall': 'tropical forest waterfall cascading down layered mossy cliffs in the distance, drifting mist, calm pool, fern silhouettes',
    'env_forest_path': 'ancient bamboo grove with layered trees, soft ground fog, winding distant forest trail, subtle sunlight filtering through leaves',
    'bg_bamboo_night': 'moonlit bamboo grove, indigo night sky, silver mist between tall bamboo stalks, faint amber lantern glow, calm mysterious atmosphere',
    'bg_village_dusk': 'distant traditional Indonesian village with tiled roofs, palm trees, soft twilight, warm windows, layered forest silhouettes',
}


def log(message):
    print(f'[{time.strftime("%H:%M:%S")}] {message}', flush=True)


def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    source = p.add_mutually_exclusive_group()
    source.add_argument('--prompt', help='Custom scene description')
    source.add_argument('--scene', choices=PRESETS, help='Generate just one preset')
    source.add_argument('--prompts-json', type=Path, help='JSON array of name/prompt objects')
    p.add_argument('--name', default='background', help='Output base name for --prompt')
    p.add_argument('--negative', default=NEGATIVE)
    p.add_argument('--no-style', action='store_true', help='Use prompt without common style suffix')
    p.add_argument('--out', type=Path, default=Path('/content/out/backgrounds'))
    p.add_argument('--width', type=int, default=1024)
    p.add_argument('--height', type=int, default=576)
    p.add_argument('--steps', type=int, default=30)
    p.add_argument('--guidance', type=float, default=7.0)
    p.add_argument('--seed', type=int, default=42)
    p.add_argument('--count', type=int, default=1, help='Variations per scene')
    device = p.add_mutually_exclusive_group()
    device.add_argument('--device', choices=['gpu','offload'], default='gpu')
    device.add_argument('--cpu-offload', action='store_true', help='Alias for --device offload')
    network = p.add_mutually_exclusive_group()
    network.add_argument('--offline', action='store_true', help='Cache only (already the default)')
    network.add_argument('--allow-download', action='store_true', help='Allow fetching missing model files')
    p.add_argument('--cache-dir', default=None, help='Override Hugging Face hub cache directory')
    p.add_argument('--vae-tiling', action='store_true', help='Reduce VAE peak memory (may affect detail)')
    p.add_argument('--vae-slicing', action='store_true')
    p.add_argument('--overwrite', action='store_true', help='Replace existing PNG files')
    p.add_argument('--list-scenes', action='store_true')
    p.add_argument('--dry-run', action='store_true', help='Print planned jobs without loading model')
    a = p.parse_args()
    if min(a.width,a.height) < 256 or a.width % 8 or a.height % 8:
        p.error('width and height must be >= 256 and multiples of 8')
    if a.steps < 1 or a.count < 1 or a.seed < 0 or a.seed + a.count > 2**63:
        p.error('invalid steps, count or seed')
    if not 0 <= a.guidance <= 30:
        p.error('guidance must be between 0 and 30')
    if a.cpu_offload:
        a.device = 'offload'
    return a


def scenes(a):
    if a.prompts_json:
        data = json.loads(a.prompts_json.read_text(encoding='utf-8'))
    elif a.prompt is not None:
        data = [{'name': a.name, 'prompt': a.prompt}]
    elif a.scene:
        data = [{'name': a.scene, 'prompt': PRESETS[a.scene]}]
    else:
        data = [{'name': k, 'prompt': v} for k,v in PRESETS.items()]
    if not isinstance(data,list) or not data:
        raise ValueError('Expected a nonempty JSON array of name/prompt objects')
    seen = set()
    for item in data:
        if not isinstance(item,dict):
            raise ValueError('Each scene must be an object')
        name, prompt = item.get('name'), item.get('prompt')
        if not isinstance(name,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,99}',name):
            raise ValueError(f'Invalid scene filename: {name!r}')
        if name in seen or not isinstance(prompt,str) or not prompt.strip():
            raise ValueError(f'Duplicate scene or missing prompt: {name}')
        seen.add(name)
        yield name, prompt.strip() if a.no_style else f'{prompt.strip()}, {STYLE}'


def main():
    a = parse_args()
    if a.list_scenes:
        for name, prompt in PRESETS.items():
            print(f'{name}: {prompt}')
        return
    if not a.allow_download:
        os.environ['HF_HUB_OFFLINE'] = '1'
    jobs = []
    for name, prompt in scenes(a):
        for i in range(a.count):
            seed = a.seed+i
            path = a.out / (f'{name}_{seed}.png' if a.count>1 else f'{name}.png')
            if path.exists() and not a.overwrite:
                log(f'SKIP {path} (already exists)')
            else:
                jobs.append((name,prompt,seed,path))
    if not jobs:
        log('DONE: All requested files already exist. Use --overwrite to regenerate.')
        return
    log(f'PLAN: {len(jobs)} image(s) | {a.width}x{a.height} | {a.steps} steps | {a.device} | cache_only={not a.allow_download}')
    if a.dry_run:
        for _,prompt,seed,path in jobs:
            print(f'{path} | seed={seed} | {prompt}')
        return
    a.out.mkdir(parents=True,exist_ok=True)
    log('Importing PyTorch and Diffusers')
    import torch
    from diffusers import StableDiffusionXLPipeline, DPMSolverMultistepScheduler
    from diffusers.models.attention_processor import AttnProcessor2_0
    if not torch.cuda.is_available():
        raise SystemExit('CUDA unavailable: select a GPU Colab runtime.')
    free,total = torch.cuda.mem_get_info()
    log(f'GPU: {torch.cuda.get_device_name(0)} | VRAM free: {free/2**30:.2f}/{total/2**30:.2f} GiB')
    if a.device == 'gpu' and free < 10*2**30:
        log('WARNING: low free VRAM; stop other jobs or use --device offload.')
    try:
        with open('/proc/meminfo') as f:
            available = next(int(line.split()[1]) for line in f if line.startswith('MemAvailable:'))
        log(f'RAM available: {available/2**20:.2f} GiB')
        if available < 2*2**20:
            log('WARNING: low RAM; check other Python processes before continuing.')
    except (OSError, StopIteration):
        pass
    start = time.monotonic()
    log(f'Loading {MODEL} (FP16)')
    try:
        pipe = StableDiffusionXLPipeline.from_pretrained(
            MODEL, torch_dtype=torch.float16, variant='fp16', use_safetensors=True,
            low_cpu_mem_usage=True, local_files_only=not a.allow_download, cache_dir=a.cache_dir,
        )
    except OSError:
        log('ERROR: Model load failed. Check cache or use --allow-download if files are missing.')
        raise
    pipe.scheduler = DPMSolverMultistepScheduler.from_config(
        pipe.scheduler.config, algorithm_type='dpmsolver++', use_karras_sigmas=True)
    pipe.unet.set_attn_processor(AttnProcessor2_0())
    if a.device == 'offload':
        pipe.enable_model_cpu_offload()
    else:
        pipe.to('cuda')
    if a.vae_tiling:
        pipe.enable_vae_tiling()
    if a.vae_slicing:
        pipe.enable_vae_slicing()
    pipe.set_progress_bar_config(disable=True)
    log(f'PIPELINE READY | {time.monotonic()-start:.1f}s')
    batch_start = time.monotonic()
    for i,(name,prompt,seed,path) in enumerate(jobs,1):
        image_start = time.monotonic()
        log(f'[{i}/{len(jobs)}] GENERATING {path.name} | seed={seed}')
        def on_step(pipeline, step, timestep, kwargs):
            n = step+1
            total_steps = pipeline.num_timesteps
            elapsed = time.monotonic()-image_start
            filled = min(30, n*30//total_steps)
            eta = max(0, elapsed/n*(total_steps-n))
            log(f'  [{"█"*filled}{"░"*(30-filled)}] {100*n/total_steps:5.1f}% | '
                f'{n}/{total_steps} | {elapsed/n:.2f}s/step | ETA ~{eta:.0f}s')
            return kwargs
        try:
            with torch.inference_mode():
                image = pipe(prompt=prompt, negative_prompt=a.negative,
                             width=a.width, height=a.height,
                             num_inference_steps=a.steps, guidance_scale=a.guidance,
                             generator=torch.Generator(device='cpu').manual_seed(seed),
                             callback_on_step_end=on_step).images[0]
        except torch.cuda.OutOfMemoryError:
            log('ERROR: CUDA OOM. Try --device offload --vae-tiling or lower resolution.')
            raise
        if image.convert('RGB').getextrema() == ((0,0),(0,0),(0,0)):
            raise RuntimeError('Generated a fully black image; inspect VAE/model precision.')
        duration = round(time.monotonic()-image_start,2)
        metadata = dict(name=name, model=MODEL, prompt=prompt, negative_prompt=a.negative,
                        seed=seed, width=a.width, height=a.height, steps=a.steps,
                        guidance=a.guidance, device=a.device, scheduler='DPM++ 2M Karras',
                        duration_sec=duration)
        png_tmp = path.with_suffix('.png.tmp')
        meta_path = path.with_suffix('.json')
        meta_tmp = path.with_suffix('.json.tmp')
        image.save(png_tmp,format='PNG')
        meta_tmp.write_text(json.dumps(metadata,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        meta_tmp.replace(meta_path)
        png_tmp.replace(path)
        done = time.monotonic()-batch_start
        log(f'SAVED {path} | {duration:.1f}s | batch ETA ~{done/i*(len(jobs)-i):.0f}s')
    log(f'DONE: {len(jobs)} image(s) in {a.out} | {time.monotonic()-batch_start:.1f}s')


if __name__ == '__main__':
    main()
