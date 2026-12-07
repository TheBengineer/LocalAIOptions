# Platform notes

## Current box: ASRock X570 Phantom Gaming 4 (owned)

| Slot | Electrical | Use |
|---|---|---|
| PCIE1 | Gen4 x16 (CPU) | 3060 Ti now |
| PCIE3 | Gen4 x4 (chipset) | free |
| PCIE2/4 | Gen4 x1 | free |

Good for 1-2 GPUs. The second x16-length slot is only x4 electrically.

## The x4 finding

For single-stream inference, x4 is enough: weights sit in VRAM and only activations cross
the link. Gen4 x4 ≈ 7 GB/s, far above what decode needs.
- x4 is fine: single GPU, pipeline-parallel (layer split), model already loaded.
- x4 costs you: tensor-parallel scaling with 4+ GPUs (all-reduce per layer), model load
  time, CPU-offload traffic.
- Conclusion: spend on VRAM/bandwidth, not lanes, unless you serve TP across many GPUs.

## Platform options

| Platform | CPU PCIe | x16 slots | Memory | Rough used cost | Verdict |
|---|---|---|---|---|---|
| X570 (owned) | Gen4 x16 + x4 | 1 real x16 | 4ch DDR4 | $0 | 1-2 GPUs |
| X99 (LGA2011-3) | PCIe 3.0, 40 lanes | 2-4 | 4ch DDR4 REG | cheap | budget 2-4 GPU |
| X399 (TR4) | PCIe 3.0, 60+ | 4 | 4ch DDR4 | low | cheap 4-GPU, old BIOS |
| TRX40 (sTRX4) | PCIe 4.0, 64 | 3-4 | 4ch DDR4, 256GB | mid | 3-4 GPUs |
| **WRX80 (sWRX8)** | **PCIe 4.0, 128** | **7 (ASUS Sage)** | **8ch DDR4 ECC RDIMM, up to 2TB** | **~$1,450** | **best multi-GPU** |
| EPYC 7002/7003 | PCIe 4.0, 128 | 4-7 | 8ch DDR4, up to 2TB | ~$1,300-2,000 | great, boards got pricey |
| AM5 (B650/X870) | Gen4/5, 24-28 | 1-2 | 4ch DDR5, 192GB | mid | daily driver, not multi-GPU |

## WRX80 build

- Board: ASUS Pro WS WRX80E-SAGE SE WIFI (~$900-1,200 used) or Gigabyte MC62-G40/41 (~$840).
- CPU: Threadripper Pro 3945WX (12C Zen2) **$45-125** used.
- RAM: 8ch DDR4 ECC RDIMM/LRDIMM, cheap server memory.
- Caveats: many cheap TR Pro CPUs are **vendor-locked** to Lenovo P620 etc. Ask the seller.
  sTR4/sWRX8 needs its own cooler bracket. 280 W CPU + multi-GPU power.

## EPYC comparison

- Supermicro H12SSL-i: $1,250-1,410 used (was much cheaper in 2025).
- Gigabyte MZ32-AR0: $516-575 used.
- EPYC 7302/7413: ~$200-400.
- Best when you want 128 lanes + 8 memory channels + IPMI.

## Power / cooling for hacked server cards

- Passive cards (V100, MI50, A100, L40S, A40) need a fan shroud or server airflow.
- 3D-printed shrouds + 92 mm blower/high-static-pressure fans are the usual fix.
- On MI50, capping power to 150-180 W loses almost no decode speed and drops temps 15 °C+.
- Multi-GPU: mining frame + server PSUs with breakout boards, or 2-3 ATX PSUs.
