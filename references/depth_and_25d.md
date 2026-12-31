# 2.5D Depth Stack, Multi-Plane Camera & Isometric Systems

True **2.5D** gives flat graphic ingredients (paper cutouts, SVG architecture, archival photos, typography, sprites) real spatial depth without turning the video into generic glossy 3D CGI.

Reference plate: `references/diagrams/depth_stack_25d.jpg` (5-plane Z-stack side view, parallax velocity ratios, atmospheric haze ladder, and isometric projection ratios).

---

## 1. The 5-Plane Depth Stack (Standard Architecture)

Organize every 2.5D shot into **5 distinct depth planes** rather than piling arbitrary `z-index` values:

| Plane | Z-Depth (CSS / World) | Parallax Ratio (Pan X/Y) | Scale / Haze Treatment | Typical Ingredients |
|---|---|---|---|---|
| **P0. Sky / Ground Plate** | `z = -600px` | `0.10x - 0.15x` | `100%` base ground; lowest contrast | Paper grain, horizon wash, matte sky gradient |
| **P1. Distant Background** | `z = -350px` | `0.25x - 0.35x` | `20-35%` atmospheric tint toward ground; zero hard border | Mountains, city skyline silhouettes, giant watermark type |
| **P2. Midground Context** | `z = -120px` | `0.55x - 0.65x` | `8-15%` atmospheric tint; secondary contrast | Secondary architecture, archival pins, faint grid rails |
| **P3. Hero Plane (Focal Lock)** | `z = 0px` | `1.00x` | **100% crisp ink & contrast**; focus locked here | Hero subject, kinetic typography, active diagram/character |
| **P4. Foreground Framing** | `z = +180px` | `1.35x - 1.55x` | Slightly larger, optional `2-4px` soft cutout edge or dark frame | Hanging foliage, arch rim, passing pillar (`T15` wipe) |

**Scale Compensation Formula (Keep True Visual Size When Pushing Back):**
When placing a plane at `z < 0` inside a CSS `perspective: P` container, compensate scale so it fills the exact intended viewport size at rest:

```js
// Exact perspective scale compensation (P = container perspective in px)
const zScaleComp = (z, perspective = 1200) => 1 + (-z / perspective);
// Example: plane at z = -600 with perspective 1200 -> scale(1.5)
```

---

## 2. Deterministic 2.5D Camera Math (Tier 1 Zero-Dep JS)

Use **one pure deterministic camera function** driven strictly by `t` (zero `requestAnimationFrame`, zero CSS `@keyframes`, zero `Math.random()`):

```js
// 2.5D Multi-Plane Camera Rig (works in HTML/SVG/Canvas, Remotion, or Python Pillow)
function apply25DCamera(planes, cam, perspective = 1200) {
  // cam = { x, y, zoom, rotX, rotY, focusZ }
  // Each plane = { el, z, factor, baseScale = 1 }
  for (const p of planes) {
    const f = p.factor; // 0.12, 0.30, 0.60, 1.00, 1.45
    const tx = -cam.x * f;
    const ty = -cam.y * f;
    const scale = p.baseScale * (1 + (cam.zoom - 1) * (0.35 + 0.65 * f));
    // Depth-based offset keeps crisp layering even without WebGL
    p.el.style.transform =
      `perspective(${perspective}px) ` +
      `translate3d(${tx.toFixed(2)}px, ${ty.toFixed(2)}px, ${p.z}px) ` +
      `rotateX(${(cam.rotX * f * 0.4).toFixed(2)}deg) ` +
      `rotateY(${(cam.rotY * f * 0.4).toFixed(2)}deg) ` +
      `scale(${scale.toFixed(4)})`;
  }
}
```

**Fast 2D Multi-Plane Fallback (Canvas / Python Pillow `render_py.py`):**
When CSS `preserve-3d` is unavailable (e.g., pure Pillow/Canvas), multiply translation by `factor`, draw strictly back-to-front (`P0 -> P1 -> P2 -> P3 -> P4`), and blend each background plane toward `groundRGB` by its haze percentage:

```python
def blend_haze(rgb, ground_rgb, amount):
    return tuple(int(c + (g - c) * amount) for c, g in zip(rgb, ground_rgb))
```

---

## 3. Six Production 2.5D Recipes (Engine-Agnostic)

| Recipe | Visual Ingredients | Depth Mechanic | Signature Motion | Best Engine Tier |
|---|---|---|---|---|
| **A. Paper-Cut Multi-Plane Lightbox** | `#152`, `#85`, `M06 Yuri Norstein` | 4-6 concentric SVG cutouts separated by warm backlight + `2px 3px 0` hard drop offset | Slow `Z` push-in (`1.0 -> 1.12`) with stepped `12fps` sway on foliage | Tier 1 (SVG/HTML), Tier 2 (Remotion) |
| **B. Archival Photo Projection (2.5D Ken Burns)** | `#117`, `MG06 Vox`, `TX01` | Cut foreground subject out of photo onto `P3`, keep bg on `P1`, subtle dust/ink layer on `P4` | Slow lateral pan (`0.3x` vs `1.0x`) creating documentary parallax | Tier 1 (HTML/Canvas), Tier 2 (Pillow) |
| **C. Axonometric / Isometric Exploded View** | `#115`, `#95`, `#153`, `#99` | True orthographic projection (`30deg` / `2:1` pixel dimetric); separate stacked parts along vertical `Z` axis | Parts explode vertically with hairline SVG callout leaders (`B06`), then snap flush (`easeOutExpo`) | Tier 1 (SVG), Tier 3 (Three.js Orthographic) |
| **D. 2.5D Editorial Card & UI Space** | `#39 Swiss`, `M34 April Greiman`, `MG10` | Tilted document/UI planes (`rotateX(6deg) rotateY(-10deg)`) casting crisp flat shadow onto paper grid | Synthetic cursor moves across tilted plane; `#camera` zooms flat into active panel (`B09`) | Tier 1 (CSS `preserve-3d`), Tier 2 (Remotion) |
| **E. Pop-Up Book / Cardstock Fold** | `#151`, `C28`, `TX02` | Flat panels hinged along bottom baseline (`transform-origin: bottom center; rotateX(90deg -> 0deg)`) | Scenes fold upright like theater flats with `easeOutBack` and crisp crease shadow | Tier 1 (CSS `preserve-3d`), Tier 3 (Three.js) |
| **F. Grease Pencil / HD-2D Hybrid** | `C46`, `C45`, `#44`, `LT01` | Hand-drawn 2D strokes/pixel sprites placed as upright billboard cards inside real 3D lit dioramas | Real 3D raking light + shallow focus band + `12fps` stepped character boil | Tier 3 (Three.js), Tier 4 (Blender / Godot / Unreal) |

### Isometric Projection Quick Reference (Zero Distortion)

For clean mathematical isometric / dimetric coordinates in SVG or Canvas:

```js
// Standard 2:1 dimetric (pixel/tactical game feel) or true 30deg isometric
const iso = (x, y, z, angle = Math.PI / 6, tileW = 64) => ({
  sx: (x - y) * Math.cos(angle) * tileW,
  sy: (x + y) * Math.sin(angle) * tileW - z * tileW,
});
// Painter's algorithm sort key (draw ascending):
const depthKey = (x, y, z) => x + y + z * 0.001;
```

---

## 4. Cast Shadows & Grounding Rules (Why Cheap 2.5D Looks Fake)

Cheap 2.5D fails because layers look like flat stickers floating over unrelated wallpaper. Ground every layer with **3 physical cues**:

1. **One Global Light Vector:** Pick 1 light direction (e.g., upper-left `-0.7, -0.7`) and derive **all** cast shadow offsets from plane elevation `h`:
   - `offsetX = h * 0.45`, `offsetY = h * 0.65`.
   - Use crisp matte/hard shadows (`rgba(20, 20, 22, 0.22)` or `Xpx Ypx 0` print offset) instead of huge soft blurred drop-shadows.
2. **Atmospheric Value Separation:** Background planes (`P1`, `P2`) lose dark-point contrast and tint `10% - 35%` toward the ground color (`P0`). Only `P3` (Hero) gets pure `#141416` black ink and peak accent saturation.
3. **Overlap Crossing (Mandatory Cue):** At least **1 element** in `P3` or `P4` must physically cross in front of a boundary line or lower plane during camera movement so depth reads unmistakably even on still frames in `qa_sheet.jpg`.

---

## 5. Tier 3 & Tier 4 Engine Notes (2.5D Inside 3D Tools)

- **Three.js / Babylon.js (Tier 3):** Prefer `OrthographicCamera` for isometric/architectural explainers (`#115`, `#153`) and narrow `FOV 28 - 35` for miniature diorama / tilt-shift looks (`#154`). Disable default bloom; use flat/toon matte shading + subtle linear fog (`Fog(groundColor, near, far)`).
- **Blender `bpy` / MCP (Tier 4):** Place Grease Pencil strokes or `Images as Planes` sprites at real `Z` separations (`0.0m`, `-1.5m`, `-3.5m`, `+1.2m`). Lock camera to `Track To` constraint with subtle horizontal truck (`0.4m - 1.2m`), and apply stepped `frame_step = 2` (`12fps`) F-curves on cutout characters while keeping camera parallax smooth.
- **Godot 4 / Unreal MRQ (Tier 4):** Use `Sprite3D` (Godot) or unlit masked Paper2D flipbooks (Unreal) with `alpha-cutout` (zero soft translucent sorting artifacts), crisp directional raking light, and `PostProcessVolume` bloom set to `0.0`.

---

## 6. Anti-Slop 2.5D Gate (Immediate Fail Triggers)

- **NO** infinite aimless `rotateY(360deg)` floating card spins or SaaS glass-panel tilted decks.
- **NO** purple/blue neon floating UI grids with blurred glow halos behind angled cards.
- **NO** mixed shadow directions (Plane 1 shadows going left while Plane 3 shadows go right).
- **NO** identical parallax factor (`1.0x`) on every layer (zero perceived depth).
- **NO** illegible skewed typography (`rotateY > 18deg` or `rotateX > 14deg`) during reading holds.
- **NO** unmotivated wobble-only camera drift pretending to be a keyword beat (`B01 - B12`).
