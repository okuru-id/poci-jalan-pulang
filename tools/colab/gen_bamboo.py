{
  "nbformat": 4,
  "nbformat_minor": 5,
  "metadata": {
    "jupytext": {
      "notebook_metadata_filter": "-all",
      "cell_metadata_filter": "-all",
      "text_representation": {
        "extension": ".py",
        "format_name": "light"
      }
    },
    "kernelspec": {
      "name": "python3",
      "language": "python",
      "display_name": "Python 3 (ipykernel)"
    }
  },
  "cells": [
    {
      "id": "c6d2eee8",
      "cell_type": "code",
      "metadata": {},
      "execution_count": null,
      "source": "import os, hashlib, math, traceback\nfrom PIL import Image\nimport numpy as np\nimport torch\nfrom diffusers import AutoPipelineForImage2Image",
      "outputs": []
    },
    {
      "id": "9432d090",
      "cell_type": "code",
      "metadata": {},
      "execution_count": null,
      "source": "IN_BAMBOO = \"/content/in/bamboo\"\nOUT_BAMBOO = \"/content/out/bamboo\"\nIN_TILE = \"/content/in/tilesets/tileset_forest_terrain.png\"\nOUT_TILE = \"/content/out/tilesets/tileset_forest_terrain.png\"\nos.makedirs(OUT_BAMBOO, exist_ok=True)\nos.makedirs(os.path.dirname(OUT_TILE), exist_ok=True)",
      "outputs": []
    },
    {
      "id": "14a795f4",
      "cell_type": "code",
      "metadata": {},
      "execution_count": null,
      "source": "STYLE = (\"2D hand-painted game asset, Indonesian misty bamboo forest at night, \"\n         \"moonlit teal and deep green palette, soft painterly texture, detailed foliage, \"\n         \"stylized village game illustration, no text, no watermark\")\nNEG = (\"photorealistic, 3D render, CGI, blurry, low quality, deformed, noisy, oversaturated, \"\n       \"text, watermark, logo, bright daylight, modern objects\")",
      "outputs": []
    },
    {
      "id": "17f8698a",
      "cell_type": "code",
      "metadata": {
        "lines_to_next_cell": 1
      },
      "execution_count": null,
      "source": "PROMPTS = {\n \"bg_forest_sky.png\": (\"moonlit night sky gradient, deep indigo to teal, soft clouds, \"\n                       \"faint stars, large pale moon glow, empty sky background layer\"),\n \"bg_forest_distant_bamboo.png\": (\"layers of distant tall bamboo stalks silhouettes receding into mist, \"\n                                  \"segmented joints, deep teal night tones, atmospheric depth\"),\n \"bg_forest_dense_silhouettes.png\": (\"dense dark bamboo silhouettes and foliage masses, thick undergrowth, \"\n                                     \"layered leaves, deep shadow teal, night forest depth layer\"),\n \"bg_forest_fog.png\": (\"soft drifting mist bands and fog wisps between bamboo trees, ethereal pale teal fog\"),\n \"bg_forest_foreground_leaves.png\": (\"foreground bamboo leaves and branches framing the edges, \"\n                                     \"large detailed leaves in deep green, night vignette layer\"),\n \"bg_forest_moonlight_rays.png\": (\"soft god rays of moonlight slanting through bamboo canopy, \"\n                                   \"pale luminous beams in misty air\"),\n \"env_forest_bamboo_01.png\": (\"tall green bamboo stalks with clear segmented nodes and fresh leaves, \"\n                              \"slender upright culms, moss at the base, full-height plant sprite\"),\n \"env_forest_bamboo_02.png\": (\"tall mature bamboo stalks with segmented nodes, denser leaves at top, \"\n                              \"slender upright culms, full-height plant sprite\"),\n \"env_forest_root_platform.png\": (\"horizontal exposed forest root platform covered in moss, \"\n                                  \"twisted roots and earthy wood top surface a character can stand on\"),\n \"env_forest_shallow_water_sheet.png\": (\"shallow clear stream water surface, gentle ripples and sparkles, \"\n                                        \"animated water strip\"),\n \"env_forest_shrine.png\": (\"small ancient mossy stone forest shrine with a tiny pitched roof, \"\n                           \"carved stone details, incense offering, sacred spirit shrine\"),\n \"env_forest_waterfall_sheet.png\": (\"vertical waterfall streams cascading down rocks, white foam and spray, \"\n                                    \"animated waterfall sheet\"),\n \"env_forest_ancient_stones.png\": (\"stack of mossy ancient carved stones with faint glowing runes, \"\n                                   \"weathered stone ruins\"),\n \"env_forest_fallen_bamboo.png\": (\"fallen bamboo logs lying horizontally on forest floor, cut stalks with leaves\"),\n \"env_forest_firefly_cluster.png\": (\"cluster of glowing fireflies over small plants, soft luminous dots with trails\"),\n \"env_forest_glowing_mushrooms.png\": (\"cluster of glowing teal mushrooms on mossy stump, bioluminescent caps\"),\n \"env_forest_hanging_vines.png\": (\"long hanging vines with leaves dangling from above, tropical forest vines\"),\n \"env_forest_small_flowers.png\": (\"small patch of wild forest flowers and grass blades, tiny blossoms\"),\n \"env_forest_tree_roots.png\": (\"exposed tree roots spreading over mossy ground, tangled root system\"),\n \"tileset_forest_terrain.png\": (\"forest terrain tileset sheet, grass dirt stone root and bamboo platform tiles, \"\n                                \"clean tile grid, top-down side-view platform tiles\"),\n}",
      "outputs": []
    },
    {
      "id": "869b3ad4",
      "cell_type": "code",
      "metadata": {
        "lines_to_next_cell": 1
      },
      "execution_count": null,
      "source": "def round8(n):\n    return max(64, int(round(n / 8.0)) * 8)",
      "outputs": []
    },
    {
      "id": "c4cb1a36",
      "cell_type": "code",
      "metadata": {
        "lines_to_next_cell": 1
      },
      "execution_count": null,
      "source": "def work_size(w, h, is_bg):\n    if is_bg:\n        scale = 640 / max(w, h)\n    else:\n        scale = max(1.0, 384 / max(w, h))\n        if max(w, h) > 512:\n            scale = 512 / max(w, h)\n    return round8(w * scale), round8(h * scale)",
      "outputs": []
    },
    {
      "id": "ad1f5721",
      "cell_type": "code",
      "metadata": {
        "lines_to_next_cell": 1
      },
      "execution_count": null,
      "source": "def seed_for(name):\n    return int(hashlib.md5(name.encode()).hexdigest()[:8], 16) % 100000",
      "outputs": []
    },
    {
      "id": "9ceccda3",
      "cell_type": "code",
      "metadata": {
        "lines_to_next_cell": 1
      },
      "execution_count": null,
      "source": "def process(pipe, src, dst, prompt, strength, is_bg=False):\n    orig = Image.open(src).convert(\"RGBA\")\n    W, H = orig.size\n    ww, wh = work_size(W, H, is_bg)\n    inp = orig.resize((ww, wh), Image.LANCZOS)\n    gen = pipe(prompt=prompt, negative_prompt=NEG, image=inp,\n               strength=strength, num_inference_steps=24, guidance_scale=7.5,\n               seed=seed_for(os.path.basename(src)),\n               output_type=\"pil\").images[0]\n    gen = gen.resize((W, H), Image.LANCZOS).convert(\"RGB\")\n    o = np.asarray(orig).astype(np.float32)\n    g = np.asarray(gen).astype(np.float32)\n    blend = 0.70 if is_bg else 0.85\n    rgb = g * blend + o[:, :, :3] * (1 - blend)\n    out = np.dstack([rgb, o[:, :, 3]]).astype(np.uint8)\n    out[o[:, :, 3] == 0, :3] = 0\n    Image.fromarray(out, \"RGBA\").save(dst)\n    print(f\"DONE {os.path.basename(src)} {W}x{H} -> work {ww}x{wh} strength={strength}\", flush=True)",
      "outputs": []
    },
    {
      "id": "68d7344e",
      "cell_type": "code",
      "metadata": {},
      "execution_count": null,
      "source": "print(\"loading DreamShaper 8 ...\", flush=True)\npipe = AutoPipelineForImage2Image.from_pretrained(\n    \"Lykon/dreamshaper-8\", torch_dtype=torch.float16, variant=\"fp16\",\n    safety_checker=None, requires_safety_checker=False).to(\"cuda\")\npipe.set_progress_bar_config(disable=True)\ntry:\n    pipe.vae.enable_slicing()\nexcept Exception as e:\n    print(\"vae slicing skip:\", e, flush=True)\ntry:\n    pipe.vae.enable_tiling()\nexcept Exception as e:\n    print(\"vae tiling skip:\", e, flush=True)\ntry:\n    pipe.enable_attention_slicing(slice_size=1)\nexcept Exception as e:\n    print(\"attn slicing skip:\", e, flush=True)\ntorch.cuda.empty_cache()\nprint(\"pipeline ready:\", torch.cuda.get_device_name(0), flush=True)",
      "outputs": []
    },
    {
      "id": "61fcb3d7",
      "cell_type": "code",
      "metadata": {},
      "execution_count": null,
      "source": "jobs = []\nfor name, prompt in PROMPTS.items():\n    if name == \"tileset_forest_terrain.png\":\n        jobs.append((IN_TILE, OUT_TILE, prompt, 0.40, False))\n        continue\n    is_bg = name.startswith(\"bg_\")\n    strength = 0.32 if is_bg else (0.30 if \"sheet\" in name else 0.42)\n    jobs.append((os.path.join(IN_BAMBOO, name), os.path.join(OUT_BAMBOO, name), prompt, strength, is_bg))",
      "outputs": []
    },
    {
      "id": "203ac1f6",
      "cell_type": "code",
      "metadata": {},
      "execution_count": null,
      "source": "jobs.sort(key=lambda j: (j[1].startswith(\"/content/out/bamboo/bg_\"), j[1]))\nok, fail = 0, []\nfor src, dst, prompt, strength, is_bg in jobs:\n    try:\n        if not os.path.exists(src):\n            raise FileNotFoundError(src)\n        process(pipe, src, dst, f\"{prompt}, {STYLE}\", strength, is_bg)\n        torch.cuda.empty_cache()\n        ok += 1\n    except Exception as e:\n        torch.cuda.empty_cache()\n        fail.append(os.path.basename(src))\n        print(f\"FAIL {src}: {e}\", flush=True)\n        traceback.print_exc()\nprint(f\"ALL DONE ok={ok} fail={fail}\", flush=True)",
      "outputs": []
    }
  ]
}