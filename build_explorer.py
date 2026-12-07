#!/usr/bin/env python3
"""Generate explorer3d.html from systems.csv + approximate compute figures.

Compute = dense FP16 tensor TFLOPS (FP32 for Pascal, whose FP16 is crippled),
per GPU, then summed across GPUs and multiplied by the same scaling used for
bandwidth. These are approximate vendor/estimate figures for visualisation.
"""
import csv, json

COMPUTE = {
    "Tesla P100 16G": 19,
    "Tesla T4 16G": 65,
    "RTX 2080 Ti 22G mod": 108,
    "MI50 32G": 27,
    "Titan RTX 24G": 130,
    "Radeon Pro W6800 32G": 27,
    "Arc Pro B60 24G": 98,
    "Tesla V100 32G SXM2": 125,
    "2x RTX 2080 Ti 22G": 194,
    "RTX 3090": 71,
    "Arc Pro B70 32G": 120,
    "4x Tesla P40": 34,
    "2x RTX 3090 (x16+x4)": 114,
    "Strix Halo 128G": 30,
    "2x RTX 3090 NVLink": 128,
    "NVIDIA A40 48G": 150,
    "MI210 64G": 181,
    "RTX A6000 48G": 155,
    "4x MI50 128G": 76,
    "Mac Studio M5 Max 36G": 35,
    "Mac Studio M5 Max 128G": 35,
    "Mac Studio M5 Ultra 96G": 70,
    "Mac Studio M5 Ultra 512G": 70,
    "RTX 4090 48G mod": 165,
    "A100 40G PCIe": 312,
    "4x V100 32G adapters": 314,
    "Tesla P40 24G": 12,
    "2x Tesla P40": 19,
    "2x Tesla V100 32G": 200,
    "2x MI50 32G": 43,
    "MI60 32G": 29,
    "MI100 32G": 184,
    "Radeon VII 16G": 27,
    "Radeon AI PRO R9700": 75,
    "RTX 2060 12G": 52,
    "RX 7900 XTX 24G": 123,
    "Tesla V100 16G PCIe": 112,
    "MI25 16G": 25,
    "RTX 5090": 210,
    "DGX Spark 128G": 125,
    "RTX 6000 Ada 48G": 366,
    "L40S 48G": 362,
    "4x RTX 3090": 227,
    "2x RTX A6000": 279,
    "2x RTX 4090 48G mod": 297,
    "8x V100 32G server": 762,
    "RTX PRO 6000 96G": 500,
    "8x RTX 3090": 409,
}

rows = []
with open("systems.csv") as f:
    for r in csv.DictReader(f):
        name = r["system"]
        if name not in COMPUTE:
            raise SystemExit(f"missing compute for {name}")
        rows.append({
            "name": name,
            "cat": r["category"],
            "price": int(r["price_usd"]),
            "vram": int(r["vram_gb"]),
            "bw": int(r["effective_bw"]),
            "tflops": COMPUTE[name],
        })

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Local-AI build explorer (3D)</title>
<style>
:root{--bg:#fbfbfd;--ink:#111827;--mut:#6b7280;--line:#e5e7eb}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
header{padding:22px 24px 6px}
h1{margin:0 0 4px;font-size:20px}
header p{margin:0;color:var(--mut);font-size:12.5px}
#plot{position:relative;height:58vh;min-height:430px;margin:10px 24px;border:1px solid var(--line);border-radius:12px;background:#fff;overflow:hidden}
canvas{display:block;cursor:grab;touch-action:none}
canvas:active{cursor:grabbing}
#tip{position:absolute;display:none;pointer-events:none;background:rgba(17,24,39,.93);color:#fff;padding:8px 10px;border-radius:8px;font-size:12px;line-height:1.5;white-space:nowrap;z-index:5}
#bar{display:flex;flex-wrap:wrap;gap:16px;align-items:center;margin:10px 24px 0;font-size:12.5px;color:#374151}
#bar label{display:flex;gap:6px;align-items:center;cursor:pointer}
select{font:inherit}
.legend{display:flex;gap:12px;flex-wrap:wrap;margin-left:auto}
.legend span{display:inline-flex;align-items:center;gap:5px}
.dot{width:10px;height:10px;border-radius:50%;display:inline-block}
.note{margin:8px 24px 0;color:var(--mut);font-size:12px}
#tablewrap{margin:14px 24px 40px;overflow:auto;max-height:62vh;border:1px solid var(--line);border-radius:12px;background:#fff}
table{border-collapse:collapse;width:100%;font-size:12.5px}
th,td{padding:8px 10px;text-align:right;border-bottom:1px solid var(--line);white-space:nowrap}
th{position:sticky;top:0;background:#f3f4f6;cursor:pointer;user-select:none;font-weight:600;z-index:1}
th:hover{background:#e5e7eb}
td:first-child,th:first-child{text-align:left}
tr:hover td{background:#f9fafb}
.frontier-tag{color:#b45309}
.num{min-width:96px}
.cellbar{position:relative;height:16px;border-radius:3px;background:#f3f4f6;overflow:hidden}
.cellbar .fill{position:absolute;left:0;top:0;bottom:0;background:rgba(37,99,235,.22)}
.cellbar .txt{position:relative;display:block;padding:0 5px;line-height:16px}
</style>
</head>
<body>
<header>
  <h1>Local-AI build explorer</h1>
  <p>__N__ systems &middot; price vs effective bandwidth vs VRAM &middot; bubble = compute &middot; drag to rotate, scroll to zoom, hover a point &middot; hover a table row to highlight it in 3D &middot; gold ring = 3D Pareto frontier</p>
</header>
<div id="plot"><canvas id="c"></canvas><div id="tip"></div></div>
<div id="bar">
  <label>Class <select id="cat"></select></label>
  <label><input type="checkbox" id="front"> frontier only</label>
  <div class="legend" id="legend"></div>
</div>
<p class="note">Axes: price, effective aggregate bandwidth, VRAM. Bubble size = compute (approximate dense FP16 tensor TFLOPS; FP32 for Pascal; multi-GPU = sum &times; scaling). Estimates for orientation, not a benchmark.</p>
<div id="tablewrap"><table id="t"><thead></thead><tbody></tbody></table></div>
<script>
const DATA = __DATA__;
const CATS = {consumer:'#2563eb', pro:'#7c3aed', server:'#dc2626', mod:'#ea580c', unified:'#16a34a'};
const maxP = Math.max(...DATA.map(d=>d.price));
const maxB = Math.max(...DATA.map(d=>d.bw));
const maxT = Math.max(...DATA.map(d=>d.tflops));
const maxV = Math.max(...DATA.map(d=>d.vram));

DATA.forEach((p,i)=>{
  p.i = i;
  p.frontier = !DATA.some((q,j)=> i!==j && q.price<=p.price && q.bw>=p.bw && q.vram>=p.vram &&
                                      (q.price<p.price || q.bw>p.bw || q.vram>p.vram));
  p.bwpk = p.bw/p.price*1000;
  p.tfpk = p.tflops/p.price*1000;
  p.usdgb = p.price/p.vram;
});
const perfRaw = d => Math.sqrt((d.bw/maxB)*(d.tflops/maxT))/(d.price/maxP);
const maxPerf = Math.max(...DATA.map(perfRaw));
DATA.forEach(d=> d.perf = perfRaw(d)/maxPerf*100);

const canvas = document.getElementById('c'), ctx = canvas.getContext('2d'), tip = document.getElementById('tip');
let W=800, H=520, dpr = window.devicePixelRatio || 1;
let yaw=-0.65, pitch=0.32, dist=3.2;
let PROJ = [];
let hoverRow = null;

function project(x,y,z){
  const X=x-0.5, Y=y-0.5, Z=z-0.5;
  const cy=Math.cos(yaw), sy=Math.sin(yaw);
  const X1=cy*X+sy*Z, Z1=-sy*X+cy*Z;
  const cp=Math.cos(pitch), sp=Math.sin(pitch);
  const Y1=cp*Y-sp*Z1, Z2=sp*Y+cp*Z1;
  const f=2.0/(dist-Z2), s=Math.min(W,H)*0.8;
  return {x: W/2+X1*f*s, y: H/2-Y1*f*s, z: Z2, f};
}

function draw(){
  ctx.clearRect(0,0,W,H);
  const corners=[];
  for(const x of [0,1]) for(const y of [0,1]) for(const z of [0,1]) corners.push(project(x,y,z));
  const edges=[[0,1],[0,2],[0,4],[1,3],[1,5],[2,3],[2,6],[3,7],[4,5],[4,6],[5,7],[6,7]];
  ctx.strokeStyle='rgba(107,114,128,.22)'; ctx.lineWidth=1;
  for(const [a,b] of edges){ ctx.beginPath(); ctx.moveTo(corners[a].x,corners[a].y); ctx.lineTo(corners[b].x,corners[b].y); ctx.stroke(); }
  const o=corners[0];
  const ends=[
    {p:corners[4], label:'price $'+maxP.toLocaleString()},
    {p:corners[2], label:Math.round(maxB).toLocaleString()+' GB/s'},
    {p:corners[1], label:maxV+' GB VRAM'}
  ];
  ctx.strokeStyle='#9ca3af'; ctx.lineWidth=1.5; ctx.font='12px system-ui,sans-serif'; ctx.fillStyle='#4b5563';
  for(const e of ends){
    ctx.beginPath(); ctx.moveTo(o.x,o.y); ctx.lineTo(e.p.x,e.p.y); ctx.stroke();
    ctx.fillText(e.label, e.p.x+6, e.p.y+4);
  }
  PROJ = filtered().map(d=>({d, p:project(d.price/maxP, d.bw/maxB, d.vram/maxV)}))
                   .sort((a,b)=>a.p.z-b.p.z);
  for(const {d,p} of PROJ){
    const r = Math.min(16, 3.5+Math.sqrt(d.tflops)*0.42);
    if(d.frontier){
      ctx.beginPath(); ctx.arc(p.x,p.y,r+3,0,7);
      ctx.strokeStyle='#f59e0b'; ctx.lineWidth=2; ctx.stroke();
    }
    ctx.beginPath(); ctx.arc(p.x,p.y,r,0,7);
    ctx.fillStyle = CATS[d.cat] || '#888';
    ctx.globalAlpha = .82; ctx.fill(); ctx.globalAlpha = 1;
    ctx.strokeStyle = '#fff'; ctx.lineWidth = 1; ctx.stroke();
  }
  if(hoverRow!==null){
    const o = PROJ.find(p=>p.d.i===hoverRow);
    if(o){
      ctx.beginPath(); ctx.arc(o.p.x,o.p.y,13,0,7); ctx.strokeStyle='rgba(17,24,39,.3)'; ctx.lineWidth=1.5; ctx.stroke();
      ctx.beginPath(); ctx.arc(o.p.x,o.p.y,10,0,7); ctx.strokeStyle='#111827'; ctx.lineWidth=2.5; ctx.stroke();
      ctx.font='bold 12px system-ui,sans-serif'; ctx.fillStyle='#111827';
      ctx.fillText(o.d.name, o.p.x+16, o.p.y+4);
    }
  }
}

function resize(){
  const r = canvas.parentElement.getBoundingClientRect();
  W = Math.max(320, r.width); H = Math.max(320, r.height);
  canvas.width = Math.round(W*dpr); canvas.height = Math.round(H*dpr);
  canvas.style.width = W+'px'; canvas.style.height = H+'px';
  ctx.setTransform(dpr,0,0,dpr,0,0);
  draw();
}

function hover(e){
  const r = canvas.getBoundingClientRect();
  const mx = e.clientX-r.left, my = e.clientY-r.top;
  let best=null, bd=14;
  for(const o of PROJ){
    const dd = Math.hypot(o.p.x-mx, o.p.y-my);
    if(dd<bd){ bd=dd; best=o; }
  }
  if(!best){ tip.style.display='none'; return; }
  const d = best.d;
  tip.style.display='block';
  tip.style.left = Math.min(W-220, mx+14)+'px';
  tip.style.top = (my+14)+'px';
  tip.innerHTML = '<b>'+d.name+'</b><br>'+'$'+d.price.toLocaleString()+' &middot; '+d.vram+' GB &middot; '+d.cat+'<br>'+
    Math.round(d.bw)+' GB/s &middot; '+Math.round(d.tflops)+' TFLOPS<br>'+
    Math.round(d.bwpk)+' GB/s per $1k &middot; $'+Math.round(d.usdgb)+'/GB'+
    (d.frontier?'<br><span style="color:#fbbf24">Pareto frontier</span>':'');
}

let drag=null;
canvas.addEventListener('pointerdown', e=>{ drag={x:e.clientX,y:e.clientY}; canvas.setPointerCapture(e.pointerId); });
canvas.addEventListener('pointermove', e=>{
  if(drag){
    yaw += (e.clientX-drag.x)*0.008;
    pitch = Math.max(-1.25, Math.min(1.25, pitch+(e.clientY-drag.y)*0.008));
    drag = {x:e.clientX, y:e.clientY};
    draw();
  } else { hover(e); }
});
canvas.addEventListener('pointerup', ()=>{ drag=null; });
canvas.addEventListener('pointerleave', ()=>{ drag=null; tip.style.display='none'; });
canvas.addEventListener('wheel', e=>{
  e.preventDefault();
  dist = Math.max(2.2, Math.min(6, dist+e.deltaY*0.0012));
  draw();
}, {passive:false});

const COLS = [
  {k:'name', t:'System', f:d=>d.name},
  {k:'cat', t:'Class', f:d=>d.cat},
  {k:'price', t:'Price', v:d=>d.price, f:d=>'$'+d.price.toLocaleString()},
  {k:'vram', t:'VRAM', v:d=>d.vram, f:d=>d.vram+' GB'},
  {k:'bw', t:'Eff. GB/s', v:d=>d.bw, f:d=>Math.round(d.bw)},
  {k:'tflops', t:'TFLOPS', v:d=>d.tflops, f:d=>Math.round(d.tflops)},
  {k:'bwpk', t:'GB/s per $1k', v:d=>d.bwpk, f:d=>Math.round(d.bwpk)},
  {k:'tfpk', t:'TFLOPS per $1k', v:d=>d.tfpk, f:d=>Math.round(d.tfpk)},
  {k:'usdgb', t:'$/GB', v:d=>d.usdgb, f:d=>'$'+d.usdgb.toFixed(0)},
  {k:'perf', t:'Perf/$ (rel)', v:d=>d.perf, f:d=>d.perf.toFixed(0)}
];
let sortKey='perf', sortDir=-1, catFilter='all', frontierOnly=false;
const thead = document.querySelector('#t thead'), tbody = document.querySelector('#t tbody');

function filtered(){
  return DATA.filter(d => (catFilter==='all' || d.cat===catFilter) && (!frontierOnly || d.frontier));
}
function renderHead(){
  thead.innerHTML = '<tr>'+COLS.map(c=>'<th data-k="'+c.k+'">'+c.t+(c.k===sortKey?(sortDir<0?' \u25BC':' \u25B2'):'')+'</th>').join('')+'</tr>';
  thead.querySelectorAll('th').forEach(th=>th.onclick=()=>{
    const k=th.dataset.k;
    if(k===sortKey) sortDir*=-1;
    else { sortKey=k; sortDir=(k==='name'||k==='cat')?1:-1; }
    renderHead(); renderTable();
  });
}
function renderTable(){
  const rows = filtered();
  const col = COLS.find(c=>c.k===sortKey);
  rows.sort((a,b)=>{
    if(!col.v) return sortDir*col.f(a).localeCompare(col.f(b));
    return sortDir*(col.v(a)-col.v(b));
  });
  const colMax = {};
  rows.forEach(r=>COLS.forEach(c=>{ if(c.v) colMax[c.k]=Math.max(colMax[c.k]||0, c.v(r)); }));
  tbody.innerHTML = rows.map(d=>'<tr data-i="'+d.i+'">'+COLS.map(c=>{
    if(c.k==='name') return '<td>'+d.name+(d.frontier?' <span class="frontier-tag">\u2605</span>':'')+'</td>';
    if(!c.v) return '<td>'+c.f(d)+'</td>';
    const pct = colMax[c.k] ? Math.max(2, c.v(d)/colMax[c.k]*100) : 0;
    return '<td class="num"><div class="cellbar"><span class="fill" style="width:'+pct.toFixed(1)+'%"></span><span class="txt">'+c.f(d)+'</span></div></td>';
  }).join('')+'</tr>').join('');
  tbody.querySelectorAll('tr').forEach(tr=>{
    tr.addEventListener('mouseenter', ()=>{ hoverRow=+tr.dataset.i; draw(); });
    tr.addEventListener('mouseleave', ()=>{ hoverRow=null; draw(); });
  });
}

const catSel = document.getElementById('cat');
catSel.innerHTML = '<option value="all">all</option>'+Object.keys(CATS).map(c=>'<option>'+c+'</option>').join('');
catSel.onchange = e=>{ catFilter=e.target.value; draw(); renderTable(); };
document.getElementById('front').onchange = e=>{ frontierOnly=e.target.checked; draw(); renderTable(); };
document.getElementById('legend').innerHTML =
  Object.entries(CATS).map(([k,v])=>'<span><i class="dot" style="background:'+v+'"></i>'+k+'</span>').join('')+
  '<span><i class="dot" style="background:#fff;border:2px solid #f59e0b"></i>frontier</span>';

renderHead(); renderTable(); resize();
window.addEventListener('resize', resize);
</script>
</body>
</html>
"""

html = HTML.replace("__N__", str(len(rows))).replace("__DATA__", json.dumps(rows))
open("explorer3d.html", "w").write(html)
print(f"wrote explorer3d.html ({len(rows)} systems)")
