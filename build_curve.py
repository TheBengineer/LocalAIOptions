#!/usr/bin/env python3
"""Price/performance map of local-AI systems built from used parts (Dec 2026, USD).

Performance proxy: effective decode bandwidth = aggregate VRAM bandwidth x
multi-GPU scaling efficiency. Decode tok/s is bandwidth-bound, so this predicts
speed for any model that fits in the VRAM pool.
"""
import csv, math

# name, price(USD, build incl. platform/PSU/cooling), vram(GB), aggregate BW(GB/s),
# scaling eff, category, note
S = [
    ("RTX 2080 Ti 22G mod",      700,   22,  616, 1.00, "mod",     "resoldered 22GB, no bf16, $697 sold median"),
    ("2x RTX 2080 Ti 22G",      1650,   44, 1232, 0.90, "mod",     "NVLink pair, 2x platform"),
    ("Tesla V100 32G SXM2",     1230,   32,  900, 1.00, "server",  "$900 card + $130 adapter + cooling"),
    ("MI50 32G",                750,   32, 1024, 1.00, "server",  "Vulkan only, fan shroud needed"),
    ("4x Tesla P40",           2900,   96, 1388, 0.70, "server",  "Pascal, CUDA 12 only, cheap VRAM"),
    ("RTX 3090",               1750,   24,  936, 1.00, "consumer","reuse X570 + $150 PSU"),
    ("2x RTX 3090 NVLink",      3530,   48, 1872, 0.90, "consumer","$80 bridge + $250 PSU"),
    ("RTX A6000 48G",          4300,   48,  768, 1.00, "pro",     "48GB single card, $4.3k sold median"),
    ("RTX 4090 48G mod",       5200,   48, 1008, 1.00, "mod",     "reboard mod, std drivers, no warranty"),
    ("RTX 5090",              6500,   32, 1792, 1.00, "consumer","$6.2k street + PSU"),
    ("RTX 6000 Ada 48G",       7150,   48,  960, 1.00, "pro",     "used median $7.7k"),
    ("Strix Halo 128G",        3500,  128,  256, 1.00, "unified", "128GB LPDDR5X mini PC"),
    ("Mac Studio M5 Max 36G",   2499,   36,  614, 1.00, "unified", "base M5 Max, 614 GB/s"),
    ("Mac Studio M5 Max 128G",  5100,  128,  614, 1.00, "unified", "128GB config (est.), MLX"),
    ("Mac Studio M5 Ultra 96G", 5499,   96, 1200, 1.00, "unified", "base M5 Ultra, 1.2 TB/s"),
    ("Mac Studio M5 Ultra 512G",22299, 512, 1200, 1.00, "unified", "512GB + 36-core, 1.2 TB/s"),
    ("DGX Spark 128G",        6950,  128,  273, 1.00, "unified", "GB10, CUDA, 128GB unified"),
    ("4x MI50 128G",          4430,  128, 4096, 0.70, "server",  "EPYC platform + shrouds, Vulkan"),
    ("4x RTX 3090",           7900,   96, 3744, 0.80, "consumer","EPYC platform, 2 PSUs"),
    ("2x RTX A6000",         10100,   96, 1536, 0.90, "pro",     "EPYC platform"),
    ("2x RTX 4090 48G mod",  10900,   96, 2016, 0.90, "mod",     "x16/x4 split is fine"),
    ("8x RTX 3090",         14800,  192, 7488, 0.72, "consumer","mining frame, 3+ PSUs"),
    ("8x V100 32G server",   13879,  256, 7200, 0.85, "server",  "complete used server, NVLink boards"),
    ("RTX PRO 6000 96G",     14400,   96, 1792, 1.00, "pro",     "used $14.2k"),
    ("Tesla P100 16G",         290,   16,  732, 1.00, "server",  "$250 card + cooling, no tensor cores"),
    ("Tesla T4 16G",           490,   16,  320, 1.00, "server",  "70W, still software-supported"),
    ("Titan RTX 24G",          922,   24,  672, 1.00, "consumer","Turing, no bf16"),
    ("Radeon Pro W6800 32G",   950,   32,  512, 1.00, "pro",     "ROCm, cheap 32GB"),
    ("Arc Pro B60 24G",        950,   24,  456, 1.00, "pro",     "Intel, SYCL/Vulkan, 200W"),
    ("Arc Pro B70 32G",       2150,   32,  608, 1.00, "pro",     "Intel 32GB, street $1.3-2.1k"),
    ("NVIDIA A40 48G",        3900,   48,  696, 1.00, "pro",     "passive server card, needs airflow"),
    ("MI210 64G",             4160,   64, 1638, 1.00, "server",  "ROCm only, passive, $60 shroud"),
    ("A100 40G PCIe",         5300,   40, 1555, 1.00, "server",  "used $4.4-7k, NVLink pairs"),
    ("L40S 48G",              7800,   48,  864, 1.00, "pro",     "Ada, used $7.5-8.8k"),
    ("2x RTX 3090 (x16+x4)", 3450,   48, 1872, 0.80, "consumer","no NVLink, second card via chipset"),
    ("4x V100 32G adapters",  5720,  128, 3600, 0.70, "server",  "SXM2->PCIe adapters, no NVLink"),
    ("Tesla P40 24G",          350,   24,  346, 1.00, "server",  "$320 + fan shroud, Pascal"),
    ("2x Tesla P40",           700,   48,  692, 0.80, "server",  "two passive cards + fans"),
    ("2x Tesla V100 32G",     2312,   64, 1800, 0.80, "server",  "SXM2->PCIe adapters, no NVLink"),
    ("2x MI50 32G",           1570,   64, 2048, 0.80, "server",  "Vulkan, shrouds + PSU"),
    ("MI60 32G",               590,   32, 1024, 1.00, "server",  "gfx906, ROCm dropped"),
    ("MI100 32G",             1100,   32, 1229, 1.00, "server",  "ROCm supported, 2026 era"),
    ("Radeon VII 16G",         400,   16, 1024, 1.00, "consumer","gfx906, noisy but 1 TB/s"),
    ("Radeon AI PRO R9700",    2000,   32,  640, 1.00, "pro",     "current ROCm, warranty"),
    ("RTX 2060 12G",           275,   12,  336, 1.00, "consumer","cheapest 12GB CUDA (single card)"),
    ("RX 7900 XTX 24G",        1130,   24,  960, 1.00, "consumer","ROCm, used median $1,129"),
    ("Tesla V100 16G PCIe",      360,   16,  900, 1.00, "server",  "$300 card + shroud, CUDA 12 only"),
    ("MI25 16G",                115,   16,  484, 1.00, "server",  "$75 card + shroud, gfx900, ancient"),
]

rows = []
for i, (n, p, v, b, e, c, note) in enumerate(sorted(S, key=lambda x: x[1]), 1):
    rows.append(dict(n=i, name=n, price=p, vram=v, bw=b, eff=e, perf=b * e,
                     cat=c, note=note, gbps_per_k=round(b * e / p * 1000),
                     usd_per_gb=round(p / v, 1)))

# Pareto frontier: best effective bandwidth at or below each price
best = 0
for r in rows:
    r["frontier"] = r["perf"] > best
    best = max(best, r["perf"])

with open("systems.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "system", "price_usd", "vram_gb", "aggregate_bw", "scaling",
                "effective_bw", "gbps_per_1000usd", "usd_per_gb", "category", "note"])
    for r in rows:
        w.writerow([r["n"], r["name"], r["price"], r["vram"], r["bw"], r["eff"],
                    round(r["perf"]), r["gbps_per_k"], r["usd_per_gb"], r["cat"], r["note"]])

# ---------- ASCII scatter ----------
W, H = 72, 30
xmax, ymax = 15000, 6500
grid = [[" "] * W for _ in range(H)]
mark = "123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
for r in rows:
    cx = min(W - 1, round(r["price"] / xmax * (W - 1)))
    cy = min(H - 1, round((1 - r["perf"] / ymax) * (H - 1)))
    ch = mark[r["n"] - 1]
    grid[cy][cx] = ch if grid[cy][cx] in (" ", ch) else "*"

print(f"effective bandwidth GB/s (y) vs build cost USD (x)   [1 char = {xmax//(W-1):.0f} USD, {ymax//(H-1):.0f} GB/s]\n")
for yy in range(H):
    val = round((1 - yy / (H - 1)) * ymax / 500) * 500
    lab = f"{val:>5}" if yy % 3 == 0 or yy == H - 1 else "     "
    print(lab + " |" + "".join(grid[yy]))
print("      +" + "-" * W)
print("       " + "".join(("0" if x == 0 else ("$15k" if x == W - 1 else " ")) for x in range(W)))
print("\nlegend:")
for r in rows:
    star = "*" if r["frontier"] else " "
    print(f"{star}{mark[r['n']-1]:>2} {r['name']:<24} ${r['price']:>6,}  {r['vram']:>3}GB  {r['perf']:>5.0f} GB/s  "
          f"{r['gbps_per_k']:>4} GB/s per $1k  ${r['usd_per_gb']:>6}/GB")

# ---------- SVG chart ----------
PAL = {"consumer": "#2563eb", "pro": "#7c3aed", "server": "#dc2626",
       "mod": "#ea580c", "unified": "#16a34a"}
X0, Y0, CW, CH = 80, 50, 800, 540
LEG_X, LEG_Y = 940, 60
SVG_H = max(680, LEG_Y + 24 + len(rows) * 26 + 90)
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1420" height="{SVG_H}" '
       f'viewBox="0 0 1420 {SVG_H}" font-family="DejaVu Sans, Arial, sans-serif">',
       f'<rect width="1420" height="{SVG_H}" fill="#fbfbfd"/>',
       '<text x="80" y="30" font-size="19" font-weight="bold" fill="#111">Local-AI build map: effective decode bandwidth vs cost (used parts, Dec 2026)</text>',
       '<text x="80" y="47" font-size="11" fill="#666">US prices, rough builds incl. platform/PSU/cooling. Bubble = VRAM. Ring = Pareto frontier. Estimates only.</text>']

# grid + axes
for i in range(7):
    v = i * 2500
    x = X0 + v / xmax * CW
    svg.append(f'<line x1="{x:.0f}" y1="{Y0}" x2="{x:.0f}" y2="{Y0+CH}" stroke="#e5e7eb"/>')
    svg.append(f'<text x="{x:.0f}" y="{Y0+CH+18}" font-size="11" fill="#555" text-anchor="middle">${v//1000}k</text>')
for i in range(8):
    v = i * 1000
    y = Y0 + CH - v / ymax * CH
    svg.append(f'<line x1="{X0}" y1="{y:.0f}" x2="{X0+CW}" y2="{y:.0f}" stroke="#e5e7eb"/>')
    svg.append(f'<text x="{X0-8}" y="{y+4:.0f}" font-size="11" fill="#555" text-anchor="end">{v}</text>')
svg.append(f'<line x1="{X0}" y1="{Y0+CH}" x2="{X0+CW}" y2="{Y0+CH}" stroke="#888"/>')
svg.append(f'<line x1="{X0}" y1="{Y0}" x2="{X0}" y2="{Y0+CH}" stroke="#888"/>')
svg.append(f'<text x="{X0+CW/2}" y="{Y0+CH+40}" font-size="12" fill="#333" text-anchor="middle">build cost (USD)</text>')
svg.append(f'<text x="18" y="{Y0+CH/2}" font-size="12" fill="#333" text-anchor="middle" transform="rotate(-90 18 {Y0+CH/2})">effective decode bandwidth (GB/s)</text>')

def pos(p, v):
    return X0 + p / xmax * CW, Y0 + CH - v / ymax * CH

# frontier line
fr = [r for r in rows if r["frontier"]]
pts = " ".join(f"{pos(r['price'], r['perf'])[0]:.0f},{pos(r['price'], r['perf'])[1]:.0f}" for r in fr)
svg.append(f'<polyline points="{pts}" fill="none" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="5 4"/>')

for r in rows:
    x, y = pos(r["price"], r["perf"])
    rad = min(16, 3 + math.sqrt(r["vram"]) * 0.9)
    col = PAL[r["cat"]]
    if r["frontier"]:
        svg.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rad+3:.0f}" fill="none" stroke="{col}" stroke-width="1.5"/>')
    svg.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rad:.0f}" fill="{col}" fill-opacity="0.75" stroke="#fff"/>')
    svg.append(f'<text x="{x:.0f}" y="{y+3.5:.0f}" font-size="10" font-weight="bold" fill="#fff" text-anchor="middle">{mark[r["n"]-1]}</text>')

# legend
svg.append(f'<text x="{LEG_X}" y="{LEG_Y}" font-size="14" font-weight="bold" fill="#111">Systems (sorted by cost)</text>')
for i, r in enumerate(rows):
    y = LEG_Y + 24 + i * 26
    col = PAL[r["cat"]]
    svg.append(f'<circle cx="{LEG_X+8}" cy="{y-4}" r="8" fill="{col}" fill-opacity="0.8"/>')
    svg.append(f'<text x="{LEG_X+8}" y="{y-0.5}" font-size="10" font-weight="bold" fill="#fff" text-anchor="middle">{mark[r["n"]-1]}</text>')
    star = " *" if r["frontier"] else ""
    svg.append(f'<text x="{LEG_X+24}" y="{y}" font-size="11.5" fill="#111">{r["name"]}{star}</text>')
    svg.append(f'<text x="{LEG_X+230}" y="{y}" font-size="11" fill="#666">${r["price"]:,} · {r["vram"]}GB · {r["perf"]:.0f} GB/s</text>')

# category legend
cy = LEG_Y + 24 + len(rows) * 26 + 14
for i, (cat, col) in enumerate(PAL.items()):
    x = LEG_X + (i % 3) * 130
    yy = cy + (i // 3) * 20
    svg.append(f'<rect x="{x}" y="{yy-9}" width="10" height="10" fill="{col}" fill-opacity="0.8"/>')
    svg.append(f'<text x="{x+15}" y="{yy}" font-size="11" fill="#333">{cat}</text>')
svg.append(f'<text x="{LEG_X}" y="{cy+34}" font-size="10.5" fill="#777">* = Pareto frontier (no system is cheaper and faster)</text>')
svg.append('</svg>')
open("price-performance.svg", "w").write("\n".join(svg))
print("\nwrote price-performance.svg and systems.csv")
