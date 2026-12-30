# Generative & Structural Code Primitives (10 Core Patterns)

Reusable, deterministic (`t`-driven), zero-dependency HTML/SVG/Canvas snippets covering the hardest visual math across the 140 art styles and 50 masters. Never use `Math.random()` inside `renderAt(t)`; always use the seeded PRNG below so parallel workers render identical frames.

```js
// Seeded PRNG (deterministic across parallel Chrome workers)
function mulberry32(seed) {
  return () => {
    seed |= 0; seed = (seed + 0x6D2B79F5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
```

---

## 1. Algorithmic Plotter / Flow-Field (`#62 Plotter`, `#20 Post-Impressionism`, `M29 Affandi`)
```js
function drawPlotterFlow(ctx, w, h, progress, ink = '#141414') {
  ctx.strokeStyle = ink; ctx.lineWidth = 1.6;
  const maxSteps = Math.floor(progress * 90);
  for (let row = 0; row < 28; row++) {
    let x = 80, y = 90 + row * 32;
    ctx.beginPath(); ctx.moveTo(x, y);
    for (let s = 0; s < maxSteps; s++) {
      const a = Math.sin(x * 0.004 + row * 0.18) * Math.cos(y * 0.005) * 1.4;
      x += Math.cos(a) * 18; y += Math.sin(a) * 18;
      ctx.lineTo(x, y);
    }
    ctx.stroke();
  }
}
```

## 2. Op Art Sine-Wave Stripes (`#41 Op Art`, `M21 Bridget Riley`)
```js
function drawOpArtWaves(ctx, w, h, t) {
  ctx.fillStyle = '#FFF'; ctx.fillRect(0, 0, w, h);
  ctx.fillStyle = '#000';
  const bands = 32;
  for (let i = 0; i < bands; i++) {
    ctx.beginPath();
    for (let y = 0; y <= h; y += 12) {
      const wave = Math.sin(y * 0.012 + t * 2.5 + i * 0.35) * 34;
      const x = (i / bands) * w + wave;
      if (y === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.lineWidth = (w / bands) * 0.5;
    ctx.strokeStyle = '#000'; ctx.stroke();
  }
}
```

## 3. Radial Symmetry / Islamic Girih & Mandala (`#12 Girih`, `#69 Thangka`)
```js
function drawRadialStar(ctx, cx, cy, outerR, innerR, points, rotRad, stroke = '#E0A422') {
  ctx.save(); ctx.translate(cx, cy); ctx.rotate(rotRad);
  ctx.beginPath();
  for (let i = 0; i < points * 2; i++) {
    const r = i % 2 === 0 ? outerR : innerR;
    const a = (i * Math.PI) / points;
    const x = Math.cos(a) * r, y = Math.sin(a) * r;
    if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
  }
  ctx.closePath(); ctx.strokeStyle = stroke; ctx.lineWidth = 3; ctx.stroke();
  ctx.restore();
}
```

## 4. Concentric Dot / Pointillism Contours (`#77 Aboriginal Dot`, `#21 Pointillism`)
```js
function drawDotRings(ctx, cx, cy, maxRings, progress, palette = ['#F4EFE6', '#D9531E', '#E0A422']) {
  const activeRings = Math.floor(progress * maxRings);
  for (let rIdx = 1; rIdx <= activeRings; rIdx++) {
    const r = rIdx * 20;
    const count = Math.max(8, Math.floor((2 * Math.PI * r) / 14));
    ctx.fillStyle = palette[rIdx % palette.length];
    for (let i = 0; i < count; i++) {
      const a = (i / count) * Math.PI * 2;
      ctx.beginPath(); ctx.arc(cx + Math.cos(a) * r, cy + Math.sin(a) * r, 4.2, 0, Math.PI * 2); ctx.fill();
    }
  }
}
```

## 5. Ordered 4x4 Bayer Dither & Game Boy 4-Shade (`#49 1-Bit`, `#88 PS1`, `#96 Game Boy`)
```js
const BAYER4 = [
  [0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]
];
const DMG_PAL = ['#0F380F', '#306230', '#8BAC0F', '#9BBC0F'];
function quantizeBayer(lum01, x, y, levels = 4) {
  const threshold = (BAYER4[y & 3][x & 3] + 0.5) / 16 - 0.5;
  const idx = Math.max(0, Math.min(levels - 1, Math.floor((lum01 + threshold / levels) * levels)));
  return DMG_PAL[idx];
}
```

## 6. ASCII Roguelike Grid Renderer (`#94 ASCII Roguelike`)
```js
function renderAsciiMap(el, cols, rows, t) {
  const chars = ' .,:;+*#%@';
  let out = '';
  for (let y = 0; y < rows; y++) {
    for (let x = 0; x < cols; x++) {
      const v = 0.5 + 0.5 * Math.sin(x * 0.25 + t * 3) * Math.cos(y * 0.3 - t * 2);
      out += chars[Math.floor(v * (chars.length - 1))];
    }
    out += '\n';
  }
  el.textContent = out;
}
```

## 7. Risograph Overprint Misregistration (`#44 Risograph`, `#60 Print-in-Motion`)
```css
/* Stack two solid ink layers with multiply blend and 5px intentional plate offset */
.riso-wrap { position: relative; isolation: isolate; }
.riso-ink-a { color: #0E4D64; mix-blend-mode: multiply; }
.riso-ink-b { position: absolute; inset: 0; color: #FF5A36; mix-blend-mode: multiply; transform: translate(5px, -4px); }
```

## 8. Progressive SVG Path Draw (`#67 Kintsugi`, `#23 Art Nouveau`, `#81 Celtic Knot`)
```js
function drawSvgPath(pathEl, p) {
  const len = pathEl.getTotalLength();
  pathEl.style.strokeDasharray = `${len}`;
  pathEl.style.strokeDashoffset = `${len * (1 - Math.max(0, Math.min(1, p)))}`;
}
```

## 9. Controlled-Random Geometric Grid (`M22 Vera Molnár`, `M19 Mondrian`)
```js
function drawMolnarGrid(ctx, cols, rows, cell, chaos01, seed = 7) {
  const rand = mulberry32(seed);
  ctx.strokeStyle = '#141414'; ctx.lineWidth = 2;
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const cx = 120 + c * cell, cy = 120 + r * cell;
      for (let k = 0; k < 4; k++) {
        const s = cell * (0.85 - k * 0.18);
        const rot = (rand() - 0.5) * chaos01 * 0.65;
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot);
        ctx.strokeRect(-s / 2, -s / 2, s, s);
        ctx.restore();
      }
    }
  }
}
```

## 10. Zero-Chartjunk Sparkline & Isotype Repeat (`M30 Edward Tufte`, `M12 Gerd Arntz`)
```js
// Tufte sparkline: single hairline path + end-point dot + direct label (no grid/box)
function sparklinePath(values, x0, y0, w, h) {
  const lo = Math.min(...values), hi = Math.max(...values) || 1;
  return values.map((v, i) => {
    const x = x0 + (i / (values.length - 1)) * w;
    const y = y0 + h - ((v - lo) / (hi - lo || 1)) * h;
    return `${i === 0 ? 'M' : 'L'}${x.toFixed(1)},${y.toFixed(1)}`;
  }).join(' ');
}
```
