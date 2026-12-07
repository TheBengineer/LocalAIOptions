# GPU market notes (US, Dec 2026)

Last verified against live sold data: 2026-12-04.

Prices are used asking/sold medians unless marked new. The market is volatile: the 2026
memory shortage pushed many cards up 30-100% vs 2025.

## Consumer / workstation

| Card | VRAM | Bandwidth | Price | Notes |
|---|---|---|---|---|
| RTX 3060 Ti | 8 GB | 448 GB/s | ~$300 | already owned; 3060 12GB sold median $350 |
| RTX 2080 Ti 22GB (mod) | 22 GB | 616 GB/s | $697 sold median | resoldered, no warranty, no bf16 |
| Titan RTX | 24 GB | 672 GB/s | $922 | Turing, no bf16 |
| RTX 3090 | 24 GB | 936 GB/s | $1,598-1,690 sold median | 845 sales, Dec 4; asks ~$1,999; NVLink pairs |
| RTX 4090 | 24 GB | 1,008 GB/s | $3,066 | |
| RTX 4090 48GB (mod) | 48 GB | 1,008 GB/s | $5,100-5,700 | reboard mod, standard drivers, no warranty |
| RTX 5090 | 32 GB | 1,792 GB/s | $6,499 street / $5,886 used | Dec 1-4 check |
| RTX 2060 12GB | 12 GB | 336 GB/s | $273 | cheapest 12 GB CUDA |
| Radeon VII | 16 GB | 1,024 GB/s | $400 | gfx906, ROCm dropped |
| Radeon Pro W6800 | 32 GB | 512 GB/s | $909 | ROCm |
| RX 7900 XTX | 24 GB | 960 GB/s | $1,129 | ROCm |
| Radeon AI PRO R9700 | 32 GB | 640 GB/s | $2,000 | current ROCm |
| Arc Pro B60 | 24 GB | 456 GB/s | $825-1,000 | Intel, SYCL/Vulkan, 200 W |
| Arc Pro B70 | 32 GB | 608 GB/s | $1,300-2,150 | Intel 32GB |
| Radeon AI PRO R9700 | 32 GB | 640 GB/s | $1,800-2,160 | ROCm |

## Pro / datacenter

| Card | VRAM | Bandwidth | Price | Notes |
|---|---|---|---|---|
| Tesla P40 | 24 GB | 346 GB/s | $320 | Pascal, CUDA 12 only |
| Tesla P100 | 16 GB | 732 GB/s | $249 | Pascal |
| Tesla T4 | 16 GB | 320 GB/s | $490 | 70 W |
| Tesla V100 32GB SXM2 | 32 GB | 900 GB/s | $1,016 sold median + $60-130 adapter | Volta, CUDA 12 only; 8x server $13,879 |
| Tesla V100 16GB PCIe | 16 GB | 900 GB/s | $277-415 | cheapest high-bandwidth CUDA |
| MI25 16GB | 16 GB | ~484 GB/s | ~$75 | gfx900, ancient, passive |
| MI50 32GB | 32 GB | 1,024 GB/s | $695 sold median | gfx906 dropped by ROCm, Vulkan |
| MI60 32GB | 32 GB | 1,024 GB/s | $590 | gfx906, ROCm dropped |
| MI100 32GB | 32 GB | 1,229 GB/s | $1,100 | ROCm supported |
| MI210 64GB | 64 GB | 1,638 GB/s | $4,243 | ROCm, passive |
| RTX A6000 | 48 GB | 768 GB/s | $4,300 | sold median Dec 3 |
| A40 | 48 GB | 696 GB/s | $3,875-4,300 | passive |
| A100 40GB PCIe | 40 GB | 1,555 GB/s | $5,300-6,400 | NVLink pairs |
| A100 80GB PCIe | 80 GB | 2,039 GB/s | $11,899 | |
| L40S | 48 GB | 864 GB/s | $7,800-8,800 | Ada |
| RTX 6000 Ada | 48 GB | 960 GB/s | $7,150 sold median | Dec 4 |
| RTX PRO 6000 Blackwell | 96 GB | 1,792 GB/s | $14,200-16,300 | |

## Unified memory boxes

| System | Memory | Bandwidth | Price | Notes |
|---|---|---|---|---|
| Strix Halo (Ryzen AI Max+ 395) | 128 GB | 256 GB/s | $3,500 | best big-model value, weak dense speed |
| DGX Spark (GB10) | 128 GB | 273 GB/s | $6,950 | CUDA, good prefill |
| Mac Studio M5 Max | 36-128 GB | 614 GB/s | $2,499-5,100 | MLX |
| Mac Studio M5 Ultra | 96-512 GB | 1,200 GB/s | $5,499-22,299 | MLX, 1.2 TB/s |

## Exotic hacks (not on the curve)

- **CMP 170HX 40GB**: GA100 miner card unlocked via `cmpunlocker`, ~$1,500-3,200. Huge
  bandwidth for the money, but no display out, custom cooling, fragile tooling.
- **V100 SXM2 on 4-GPU NVLink baseboards**: the $13,879 8x server is the scaled-up version.
- **A100 SXM4 on PCIe adapter boards**: cheap SXM4 modules ($2,700-2,900) but converted
  boards are not NVIDIA products; treat as risky.
