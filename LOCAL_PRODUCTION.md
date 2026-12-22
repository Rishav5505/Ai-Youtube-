# Local production and animation review

The current workstation reports a Ryzen 7 5800H and an RTX 3050 with 4,096 MiB VRAM. The following decisions are specific to that hardware. No paid requests or external uploads are needed.

## Story planning

Run the following in PowerShell from the project root, choosing a new ID for each draft.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/local-story.ps1 -Key river-study
```

Portable Ollama lives in data/tools/ollama. Its loopback service reads data/models and runs with cloud access disabled. The fixed [Qwen 2.5 1.5B tag](https://ollama.com/library/qwen2.5:1.5b) is about 986 MB. Its [upstream license](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct) is Apache 2.0. Retain license and notices if redistributing weights. No automatic fallback to hosted models. The client releases weights after each request. Run writing and rendering sequentially.

The topic index ranks natural phenomena against the local episode catalogue. Its seed sources are [NPS](https://www.nps.gov/cong/learn/nature/synchronous-fireflies-at-congaree.htm), [USGS](https://www.usgs.gov/water-science-school/science/surface-tension-and-water) and [NOAA](https://www.nesdis.noaa.gov/about/k-12-education/optical-phenomena/what-causes-rainbow). Add UTF-8 files under data/research, one observation per line with an optional HTTPS source. This is offline research over supplied material. There is no live trend search. Model proposals require editorial fact checking. Title and script comparison combines word trigrams and sequence similarity. The 0.76 threshold is a heuristic against local history only.

The native SQLite database stores episodes and scenes. output/<id>/storyboard.json includes notes, dialogue, prompts and estimated timing. The dashboard displays the latest draft. The Compose mock queue is separate. Generated prompts do not execute Blender code or start paid tasks.

## 3D workflow

The motion study and the generated story are separate. Finn's study tests a head turn, ear motion, blink, scarf, paw reach, tail and camera move. The character rigs are hierarchical transforms with keyframes, not a complete deforming skeleton. Walking, expressive speech shapes, layered fur and multi-character acting need further work.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/moonwood.ps1
```

This uses the local Blender 4.5 LTS installation under data/tools. Rendering resumes from existing final PNGs. Use a separate output directory for a changed rig or camera to prevent mixing frames across revisions. The assembly step depends on the original pilot's locally synthesized score and effects. The three .blend reference files and Finn-acting.blend are editable. Open the acting file and render frames 1 through 72 for the keyed performance.

## Benchmark and model screening

| Option | Evidence | Decision |
|---|---|---|
| Blender Cycles | 1920 x 1080, 5 samples, OptiX. The first CPU-denoised frames took 10.7 to 12 seconds. GPU denoising averaged 1.45 seconds across 72 frames including initialization. | Use the shared 3D rigs, procedural surface detail and rendered shadows. |
| FFmpeg NVENC | H.264 with AAC at native 24 fps. Verified 72 distinct source frames. | Use for local review. |
| FFmpeg motion interpolation | Reducing the first cut to 12 fps and reconstructing at 24 fps took 20.1 seconds and produced 69 frames. | Keep native motion, especially around the eyes. |
| [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | GPL workflow software supports memory offloading. Each model still has independent requirements. | Screened only. No evidence of adequate throughput here for per-frame diffusion. |
| [SDXL](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/tree/main) and [ControlNet Canny](https://huggingface.co/diffusers/controlnet-canny-sdxl-1.0/tree/main) | Open RAIL++ conditions. Example weights 6.94 GB and 2.5 GB respectively, excluding activations. | Would require offload or lower precision. No installation. |
| [IP-Adapter](https://huggingface.co/h94/IP-Adapter/tree/main/sdxl_models) | Apache 2.0 adapter, some variants about 1 GB plus encoder and base. | Preserve identity via shared Blender assets instead. |
| [Wan](https://huggingface.co/Wan-AI/Wan2.1-T2V-1.3B) | Apache 2.0. Even the smaller text-to-video baseline lists 8.19 GB VRAM. The [14B image-to-video model](https://huggingface.co/Wan-AI/Wan2.1-I2V-14B-480P/tree/main) has multiple large shards. | No installation. |
| [Stable Video Diffusion XT](https://huggingface.co/stabilityai/stable-video-diffusion-img2vid-xt/tree/main) | About 9.5 GB for one checkpoint. Model-specific licensing requires commercial review. | No installation. |

Weight file sizes are storage figures, not VRAM measurements. The diffusion entries are desk assessments without runtime benchmarks. The three-second study cannot establish quality or throughput for a complete production episode.


## Editorial revision

The dashboard shows the latest version. The native model's first draft stays in storyboard.json. To edit an existing local draft, supply a UTF-8 JSON object with title, premise and four to eight shots. Each shot requires speaker, dialogue, action, camera, emotion and setting. The local production record is updated only for an unrendered draft. The following command reapplies the existing edited version.

```powershell
.\.venv\Scripts\python.exe -m packages.local_story grove-study-v4 --revision output/grove-study-v4/editorial.json
.\.venv\Scripts\python.exe scripts/check_moonwood.py
```
