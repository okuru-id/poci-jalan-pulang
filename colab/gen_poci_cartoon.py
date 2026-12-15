#!/usr/bin/env python3
"""Generate single-character game sprite candidates with SDXL + CuteCartoon LoRA."""
import argparse
import json
import os
import time
from pathlib import Path

LORA_REPO = 'artificialguybr/CuteCartoonRedmond'
LORA_FILE = 'CuteCartoonRedmond-ExCRedmAF.safetensors'
BASES = {'juggernaut': 'RunDiffusion/Juggernaut-XL-v9',
         'sdxl': 'stabilityai/stable-diffusion-xl-base-1.0'}
DEFAULT_PROMPT = (
    'cute chibi Indonesian pocong ghost, single full body character, '
    'round head, tiny friendly dark face, large expressive black eyes, '
    'ivory burial shroud wrapped around body, tied cloth knot above head, '
    'no exposed arms or legs, three quarter side view facing right, '
    '2D mobile platformer game sprite, hand painted cartoon illustration, '
    'clean readable silhouette, soft shading, subtle cloth folds, '
    'centered composition, generous empty margin, solid bright green background'
)
NEGATIVE = (
    'photorealistic, realistic horror, gore, scary face, extra limbs, '
    'human legs, multiple characters, duplicate, sprite sheet, collage, '
    'cropped body, cropped head, background scenery, ground, cast shadow, '
    'text, watermark, logo, blurry, messy outline, green clothes'
)

# World 2 uses these animation names through FrameLoader. The resulting images
# are drafts: SDXL does not guarantee equal cells or consistent animation.
WORLD2_ANIMATIONS = {
    'poci': {
        'idle': 'gently breathing in place', 'hop': 'hopping forward',
        'jump_rise': 'rising in a jump', 'double_jump': 'jumping again in midair',
        'fall': 'falling through the air', 'land': 'landing softly',
        'ghost_dash': 'dashing forward', 'hurt': 'reacting to a hit',
        'death': 'fainting and disappearing', 'respawn': 'reappearing',
    },
    'tuyul': {'walk': 'walking in a loop', 'death': 'fainting and disappearing'},
}
TUYUL_PROMPT = (
    'cute small Indonesian tuyul spirit, bald round head, large expressive eyes, '
    'pale bluish skin, simple dark shorts, friendly mischievous face, '
    'full body, three quarter side view facing right, 2D mobile platformer sprite'
)

def log(message):
    print(f'[{time.strftime("%H:%M:%S")}] {message}', flush=True)


def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base', choices=BASES, default='juggernaut')
    p.add_argument('--allow-base-download', action='store_true',
                   help='Allow fetching missing SDXL base files; default is cache only.')
    p.add_argument('--offline', action='store_true', help='Require both base and LoRA in cache.')
    p.add_argument('--device', choices=['gpu', 'offload'], default='gpu',
                   help='gpu keeps model on CUDA; offload trades speed for lower VRAM.')
    p.add_argument('--cache-dir', default=None, help='Hugging Face hub cache directory.')
    p.add_argument('--out', type=Path, default=Path('/content/out/poci-cartoon'))
    p.add_argument('--prompt', default=DEFAULT_PROMPT)
    p.add_argument('--negative', default=NEGATIVE)
    p.add_argument('--width', type=int, default=768)
    p.add_argument('--height', type=int, default=768)
    p.add_argument('--steps', type=int, default=25)
    p.add_argument('--guidance', type=float, default=6.0)
    p.add_argument('--lora-scale', type=float, default=0.85)
    p.add_argument('--seed', type=int, default=42)
    p.add_argument('--count', type=int, default=4)
    p.add_argument('--world2-sheets', action='store_true',
                   help='Generate draft sheets for Poci and Tuyul animations used in World 2.')
    p.add_argument('--character', choices=['all', 'poci', 'tuyul'], default='all',
                   help='Select character for --world2-sheets.')
    p.add_argument('--overwrite', action='store_true')
    a = p.parse_args()
    if a.offline and a.allow_base_download:
        p.error('--offline and --allow-base-download cannot be combined')
    if min(a.width, a.height) < 256 or a.width % 8 or a.height % 8:
        p.error('width and height must be >=256 and multiples of 8')
    if a.steps < 1 or a.count < 1 or a.seed < 0 or a.seed + a.count > 2**63:
        p.error('invalid steps, count or seed')
    if not 0 <= a.lora_scale <= 2 or a.guidance < 0:
        p.error('invalid LoRA scale or guidance')
    return a


def main():
    a = parse_args()
    if a.offline:
        os.environ['HF_HUB_OFFLINE'] = '1'
    a.out.mkdir(parents=True, exist_ok=True)
    jobs = []
    if a.world2_sheets:
        for character, animations in WORLD2_ANIMATIONS.items():
            if a.character not in ('all', character):
                continue
            for animation, action in animations.items():
                for variant in range(a.count):
                    seed = a.seed + len(jobs)
                    path = a.out / f'{character}_{animation}_{variant + 1:02d}_sheet.png'
                    subject = ('cute Indonesian pocong ghost, ivory shroud, head knot, dark face' 
                               if character == 'poci' else
                               'cute Indonesian tuyul, bald head, pale blue skin, dark shorts')
                    prompt = (f'four frame sprite sheet, one row, {action}, {subject}, '
                              'same character and size in every frame, full body, facing right, '
                              'solid bright green background')
                    negative = ('photorealistic, multiple rows, overlapping poses, cropped body, '
                                'different characters, background scenery, text, watermark, logo, '
                                'blurry, green clothing')
                    jobs.append((seed, path, prompt, negative))
    else:
        jobs = [(a.seed+i, a.out / f'poci_{a.seed+i:06d}.png', a.prompt, a.negative)
                for i in range(a.count)]
    pending = [job for job in jobs if a.overwrite or not job[1].exists()]
    if not pending:
        log('All requested PNG files already exist; nothing to do. Use --overwrite to regenerate.')
        return
    for s, p, _, _ in jobs:
        if not a.overwrite and p.exists():
            log(f'SKIP {p.name} (already exists)')

    log('Importing PyTorch, Diffusers and Hugging Face libraries')
    import torch
    from diffusers import StableDiffusionXLPipeline, DPMSolverMultistepScheduler
    from diffusers.models.attention_processor import AttnProcessor2_0
    from huggingface_hub import hf_hub_download
    from huggingface_hub.errors import LocalEntryNotFoundError

    if not torch.cuda.is_available():
        raise SystemExit('CUDA not available. Use a Colab GPU runtime.')
    log(f'GPU: {torch.cuda.get_device_name(0)}')
    free, total = torch.cuda.mem_get_info()
    log(f'VRAM free: {free/2**30:.2f}/{total/2**30:.2f} GiB')
    if a.device == 'gpu' and free < 9 * 2**30:
        log('WARNING: low free VRAM; stop other GPU jobs or try --device offload.')

    # Resolve LoRA first; avoid holding the model in RAM during download.
    log('Checking LoRA cache')
    try:
        lora_path = hf_hub_download(LORA_REPO, filename=LORA_FILE,
                                    cache_dir=a.cache_dir, local_files_only=True)
        log('LoRA cache hit')
    except LocalEntryNotFoundError:
        if a.offline:
            raise SystemExit('LoRA not cached. Run once without --offline to download it.')
        log('Downloading CuteCartoon LoRA (~681 MB), first use only')
        lora_path = hf_hub_download(LORA_REPO, filename=LORA_FILE, cache_dir=a.cache_dir)

    log(f'Loading base: {BASES[a.base]} (cache only={not a.allow_base_download})')
    t = time.monotonic()
    pipe = StableDiffusionXLPipeline.from_pretrained(
        BASES[a.base], torch_dtype=torch.float16, variant='fp16',
        use_safetensors=True, low_cpu_mem_usage=True,
        local_files_only=not a.allow_base_download, cache_dir=a.cache_dir,
    )
    log(f'Base loaded in {time.monotonic()-t:.1f}s')
    pipe.scheduler = DPMSolverMultistepScheduler.from_config(
        pipe.scheduler.config, algorithm_type='dpmsolver++', use_karras_sigmas=True)
    pipe.unet.set_attn_processor(AttnProcessor2_0())
    log(f'Loading LoRA: scale={a.lora_scale}')
    pipe.load_lora_weights(str(Path(lora_path).parent),
                          weight_name=Path(lora_path).name,
                          adapter_name='cute', local_files_only=True)
    pipe.set_adapters(['cute'], adapter_weights=[a.lora_scale])
    if a.device == 'offload':
        pipe.enable_model_cpu_offload()
    else:
        pipe.to('cuda')
    pipe.vae.enable_slicing()
    pipe.vae.enable_tiling()
    pipe.set_progress_bar_config(disable=True)
    log(f'Pipeline ready: {a.device}, {a.width}x{a.height}, {a.steps} steps, {len(pending)} pending')

    for i, (seed, path, job_prompt, negative) in enumerate(pending, 1):
        prompt = 'ExCRedmAF, cute cartoon, ' + job_prompt
        start = time.monotonic()
        log(f'[{i}/{len(pending)}] GENERATING {path.name} | seed={seed}')
        def on_step(pipeline, step, timestep, kwargs):
            n = step + 1
            total = pipeline.num_timesteps
            elapsed = time.monotonic() - start
            eta = max(0, (elapsed/n)*(total-n))
            filled = min(24, int(n*24/total))
            log(f'  [{"#"*filled}{"-"*(24-filled)}] {n}/{total} '
                f'{100*n/total:5.1f}% | {elapsed/n:.2f}s/step | ETA ~{eta:.0f}s')
            return kwargs
        generator = torch.Generator(device='cpu').manual_seed(seed)
        try:
            with torch.inference_mode():
                image = pipe(prompt=prompt, negative_prompt=negative,
                             width=a.width, height=a.height,
                             num_inference_steps=a.steps, guidance_scale=a.guidance,
                             generator=generator, callback_on_step_end=on_step).images[0]
        except torch.cuda.OutOfMemoryError:
            log('ERROR: CUDA out of memory. Rerun with --device offload or smaller dimensions.')
            raise
        if image.getextrema() == ((0,0),(0,0),(0,0)):
            log('WARNING: image is fully black; inspect model/VAE precision.')
        tmp = path.with_suffix('.tmp')
        image.save(tmp, format='PNG')
        tmp.replace(path)
        metadata = dict(base=BASES[a.base], lora=LORA_REPO, lora_scale=a.lora_scale,
                        prompt=prompt, negative_prompt=negative, seed=seed,
                        width=a.width, height=a.height, steps=a.steps,
                        guidance=a.guidance, device=a.device)
        path.with_suffix('.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
        log(f'SAVED {path} | {time.monotonic()-start:.1f}s')
    log(f'DONE: {len(pending)} new image(s) in {a.out}')

if __name__ == '__main__':
    main()
