# Local AI build research

**Interactive explorer: [TheBengineer.github.io/LocalAIOptions](https://TheBengineer.github.io/LocalAIOptions/)**

Snapshot: **2026-12-04**, US used market, USD. All prices are asking/sold medians gathered
from the sources in `sources.md` unless noted. Treat them as a snapshot, not a quote.

![Effective decode bandwidth vs build cost](price-performance.svg)

## What's here

| File | Contents |
|---|---|
| `systems.csv` | 34 candidate systems: price, VRAM, aggregate bandwidth, scaling, effective bandwidth, $/GB |
| `build_curve.py` | Generates `systems.csv`, `price-performance.svg` and the ASCII chart |
| `build_explorer.py` | Generates `index.html` (3D explorer + sortable table; compute figures live here) |
| `index.html` | Self-contained 3D scatter (price / bandwidth / VRAM, bubble = compute), 3D Pareto frontier, sortable table. Served by GitHub Pages |
| `price-performance.svg` | Bubble chart: effective decode bandwidth vs build cost, bubble = VRAM, ring = Pareto frontier |
| `gpu-market.md` | Used/new GPU prices we collected |
| `platforms.md` | Platform options and the "x4 is enough" finding |
| `software-support.md` | Which cards run which stacks (CUDA version, ROCm, Vulkan) |
| `sources.md` | Where the numbers came from |

## Method

Performance proxy: **effective decode bandwidth** = aggregate VRAM bandwidth × multi-GPU
scaling efficiency (1.0 single GPU, 0.9 NVLink pair, 0.8-0.7 for multi-GPU over PCIe).
Token decode is memory-bandwidth-bound, so this predicts generation speed for any model
that fits in the VRAM pool. It does not capture prefill/compute speed (old cards are much
weaker there) or software compatibility.

Calibration anchor: measured Qwen3 32B Q4 on a 3090 is ~38.9 tok/s at 936 GB/s, i.e.
tok/s ≈ 0.8 × effective bandwidth / model size in GB.

Build cost includes GPU + platform + PSU + cooling where needed, assuming a build from
scratch. Reusing the existing X570 box removes ~$0-150 for single-GPU builds.

## Regenerate

```bash
python3 build_curve.py   # writes systems.csv, price-performance.svg, prints ASCII chart
```
