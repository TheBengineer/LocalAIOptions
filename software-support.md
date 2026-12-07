# Software support notes (Dec 2026)

The cheapest used cards are cheap partly because vendor support ended. Check this before
buying.

## CUDA

CUDA 13 dropped Maxwell, Pascal and Volta. Affected: P40, P100, V100.
- Pin CUDA 12.x builds of llama.cpp / PyTorch.
- vLLM requires compute capability 7.5+, so it refuses P40 (6.1), P100 (6.0) and V100 (7.0).
- Ollama still lists them (driver 570+).

## ROCm

- MI50/MI60 (gfx906): dropped. Use llama.cpp Vulkan backend, or old/community ROCm.
- MI210 (gfx90a): supported by current ROCm.
- R9700: current ROCm.

## Intel

- Arc Pro B60/B70: SYCL / Vulkan / vLLM-XPU. Fewer ready-made builds than CUDA.

## Apple / unified memory

- Mac: Metal/MLX.
- Strix Halo: ROCm/Vulkan.
- DGX Spark: CUDA on ARM (DGX OS).

## bf16 / precision

- No native bf16: P40, P100, V100 (fp16 only), MI50 (no bf16), 2080 Ti/Titan RTX (Turing
  fp16 only), 3060 Ti (fp16 only).
- Full bf16/fp8: Ampere+ (3090, A6000, A100, A40), Ada (4090, L40S, 6000 Ada), Blackwell.

## Practical rule

- Cheap and supported: 3090, 2080 Ti 22GB, A6000, MI210, Arc B60.
- Cheap with friction: V100, P40, P100, MI50, 4090 48GB mod (no warranty).
- Pay for support: L40S, A100, RTX 6000 Ada, RTX PRO 6000.
