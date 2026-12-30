# Motion Choreography, Easing & Transition Pantry

Motion is 50% of a video's personality. Never default to linear slides or `opacity: 0 -> 1` fade-ups. Pick **1 Choreography School (`MG01 - MG12`)** + **1 Physics Profile** + **2-3 Transitions** + **1 Camera Move** that match your chosen art ingredients.

---

## 1. Physics & Easing Profiles (Copy-Ready JS)

```js
const clamp = (v, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, v));
const prog = (t, t0, t1) => clamp((t - t0) / (t1 - t0));
const lerp = (a, b, p) => a + (b - a) * p;

// 1. Swiss / Mechanical Snap (fast launch, razor-sharp stop, zero bounce)
const easeOutExpo = (x) => (x === 1 ? 1 : 1 - Math.pow(2, -10 * x));

// 2. Editorial Smooth (deliberate acceleration + deceleration for camera moves)
const easeInOutQuart = (x) => (x < 0.5 ? 8 * x * x * x * x : 1 - Math.pow(-2 * x + 2, 4) / 2);

// 3. Tactile Overshoot / Spring (playful pop for #46 Memphis, #40 Pop Art, #58 Neo-Brutalism / Acid stamps)
const easeOutBack = (x, s = 1.70158) => 1 + (s + 1) * Math.pow(x - 1, 3) + s * Math.pow(x - 1, 2);

// 4. Hard-Snap Step (instantaneous retro OS pop or stop-motion jump)
const hardSnap = (x, threshold = 0.01) => (x >= threshold ? 1 : 0);

// 5. Stepped Framerate ("On-Twos" 12fps or "On-Threes" 8fps for analog/paper-cut feel)
const stepTime = (t, fps = 12) => Math.floor(t * fps) / fps;
```

| Profile | Best Paired With | Feel |
|---|---|---|
| **Mechanical Snap** (`easeOutExpo`) | `#39 Swiss`, `#29 Constructivism`, `#65 Blueprint` | Precision, authority, zero mushiness |
| **Hard-Snap** (`hardSnap`) | `#49 Retro OS`, `#58 Neo-Brutalism`, `#30 Dadaism` | Raw, abrupt, digital-machine energy |
| **On-Twos / On-Threes** (`stepTime(t, 12/8)`) | `#38 Saul Bass`, `#44 Risograph`, `#48 Grunge`, `#10 Ukiyo-e` | Handcrafted stop-motion / physical print |
| **Damped Overshoot** (`easeOutBack`) | `#46 Memphis`, `#40 Pop Art`, `#64 Maximalism` | Playful punch without generic float |

---

## 2. Scene Transitions (Zero Cross-Dissolve Slop)

| Transition | How to Code It | Best For |
|---|---|---|
| **Black/Accent Shutter Wipe** | Full-stage solid `div` translating `-100% -> 0% -> 100%` over `0.35s` with `easeInOutQuart` | Clean act breaks (`#39 Swiss + #38 Paper-Cut`, `#65 Blueprint`) |
| **2-Frame Inversion Flash** | Full-stage `#FFFFFF` overlay with `mix-blend-mode: difference` ON for `0.08s` (2 frames @ 24fps) | Beat hits, OS clicks (`#58 Neo-Brutalism / Acid`, `#48 Grunge + #59 Kinetic Type`) |
| **Match-Cut Morph** | Keep 1 geometric anchor (circle, square, bar) at the exact `(x, y)` across cut; scale/recolor it into the next scene's hero | Seamless storytelling (`Bauhaus`, `Suprematism`, `Explainers`) |
| **Split-Curtain Open** | Two half-width solid panels sliding left (`-100%`) and right (`+100%`) from center seam | Dramatic reveals (`Art Deco`, `Kinetic Type`) |
| **Geometric Iris / Clip Wipe** | `clip-path: circle(0% -> 150% at 50% 50%)` or diagonal `polygon(...)` sweep | Bold tonal shifts (`Hard-Edge`, `Saul Bass`, `Pop Art`) |
| **Whip-Pan** | Outgoing scene slides `-100%` X while incoming slides `100% -> 0%` X in `0.28s` `easeInOutQuart` | High-energy lists, before/after comparisons |
| **Frame-Freeze Impact** | Hold all motion static for `0.25s - 0.40s` right after a slam before the next beat | Emphasis on punchlines & key numbers |

---

## 3. 2D Camera Grammar (Wrap Scene Content in `#camera`)

Apply transforms to a single `#camera` container inside `#stage-wrap` so the whole world moves together:

- **Slow Push-In:** `scale(lerp(1.0, 1.06, p))` over 4-6 seconds to build quiet tension on a hold.
- **1-Frame Punch-Zoom:** Jump `scale(1.0 -> 1.08)` on a beat hit, then decay back to `1.0` over `0.25s` (`easeOutExpo`).
- **3-Layer Parallax:** Move background layer `0.25x`, midground `0.6x`, foreground `1.0x` along X/Y during pans (`Ukiyo-e`, `Saul Bass`, `Blueprint`).
- **Framing Shift (Rack-Pan):** Pan `#camera` cleanly from left column (`translateX(0)`) to right column (`translateX(-480px)`) to reveal an answer without cutting away.

---

## 4. 12 Motion Graphic Choreography Schools (`MG01 - MG12`)

Treat these 12 schools strictly as **raw motion-direction ingredients** (never ready-made house presets). Pick **1 primary school** (or pair 1 primary timing DNA with 1 secondary cut mechanic) and combine it fresh with your chosen visual style (`references/140_art_styles.md`), palette, and typography.

| Code | Choreography School | Pioneers / Reference | Timing & Easing DNA | Signature Camera / Cut Mechanics | Code Primitives (CSS / SVG / Canvas / 3D) | Reference Asset |
|---|---|---|---|---|---|---|
| `MG01` | **Visual Music & Abstract Film** | Oskar Fischinger, Norman McLaren, John Whitney | Strict audio-beat geometric synesthesia; BPM-quantized grid (`t * bpm / 60`), zero-latency onset snaps, harmonic sine/phase ratios (`sin(2*PI*f*t + phase)`), frame-accurate percussive flashes | Locked symmetrical stage, radial scale pulses on downbeats, hard rhythmic cuts on bar boundaries, kaleidoscopic phase-lock transitions | SVG/Canvas polar arrays (`Math.cos/sin(theta + n*phase)`), Whitney differential-motion parametric trails, beat-indexed trigger arrays, Three.js `InstancedMesh` harmonic rings | `assets/motion/mg01_visual_music.jpg` |
| `MG02` | **Film Title Sequence Modernism** | Saul Bass, Pablo Ferro, Kyle Cooper | Deliberate theatrical cadence (`Fast-Fast-Hold`), stepped `12fps` paper-cut snaps or taut `easeOutExpo`, sharp beat holds (`0.4s-1.2s`) where typography physically acts out the noun or verb | Metaphorical graphic match-cuts, optical split-screen panels (2-way/3-way staggered entry), acting typography (letters sliding, slicing, tumbling, or revealing through mattes) | SVG `<clipPath>` / `<mask>` sliding mattes, `clip-path: inset(...)` split-screen grids, per-character `<tspan>` / `<span>` transform choreography, 2.5D Z-layered silhouette parallax | `assets/motion/mg02_title_modernism.jpg` |
| `MG03` | **Broadcast Design & Channel Ident** | MTV, The Designers Republic, MK12 | High-density 3-10s bumpers, aggressive `0.15s-0.25s` micro-transitions (`easeInOutQuart` / `hardSnap`), rapid-fire cadence resolving into an abrupt `0.3s` lockup freeze | Whip-pans, full-frame color-block shutter wipes, kinetic logo reveals, modular lower-third and corner-bug broadcast overlay systems | Staggered multi-stripe shutter `div` arrays, `clip-path: polygon(...)` diagonal sweeps, ticker/marquee `translateX` strips, SVG `stroke-dasharray` logo assembly, synced timecode HUD overlays | `assets/motion/mg03_broadcast_ident.jpg` |
| `MG04` | **Swiss / Editorial Grid-Reflow** | Ordinary Folk, Buck, Studio Dumbar | Crisp mechanical snap (`easeOutExpo`), zero bounce, tight track-to-track staggers (`0.04s-0.08s`), strict rhythmic alignment to mathematical grid divisions | Animated CSS/mathematical grid tracks expanding and collapsing to snap and reflow typography and imagery; rack-pans across hairline columns; edge-flush cell mask reveals | Interpolated CSS Grid (`grid-template-columns` / `grid-template-rows` fractional `fr` tracks per `t`), `overflow: hidden` cell masks, 1px hairline SVG/CSS dividers animated via `scaleX`/`scaleY`, deterministic FLIP bounding-box `lerp` | `assets/motion/mg04_swiss_grid_reflow.jpg` |
| `MG05` | **Variable-Type & Kinetic Typography** | Dia Studio, Kiel Mutschelknaus | Continuous phase-shifted waves (`sin(t*w - i*offset)`), elastic stretch-and-compress cycles, rhythmic pulse locks; zero icons or decorative filler (type is the entire visual engine) | Edge-to-edge full-bleed typographic walls, slit-scan horizontal/vertical slice offsets, ribbon/cylinder wrapping, hard scale inversions filling 100% of the viewport | CSS `font-variation-settings: "wght" W, "wdth" D` animated per character/line, Canvas `drawImage` slit-scan strip slicing (`sy, sh`), CSS `scaleX`/`skewX` wave transforms, Three.js `CanvasTexture` mapped onto twisting cylinders/ribbons | `assets/motion/mg05_variable_type.jpg` |
| `MG06` | **Documentary & Visual Journalism** | Vox, Johnny Harris, Lemmino | Measured editorial pacing (`easeInOutQuart`), legible reading holds (`1.5s-3.0s`), crisp `0.25s-0.4s` annotation pops synced directly to narration timestamps | Paper highlighter sweeps, archival photo/clip-in pinboards with subtle push-in (`1.0 -> 1.06`), multi-level map pan/zoom with animated route lines, live stepped data growth | `mix-blend-mode: multiply` highlighter `scaleX(0 -> 1)` sweeps, SVG `stroke-dashoffset` map routes and callout leaders, `#camera` matrix pan/zoom to `(x, y, scale)` map coordinates, deterministic stepped bar/line chart interpolation | `assets/motion/mg06_documentary_vox.jpg` |
| `MG07` | **Cel & Mixed-Media Tactile (12fps)** | Giant Ant, Golden Wolf, Ruff Mercy | Stepped `12fps` ("on-twos") or `8fps` ("on-threes") via `stepTime(t, 12)`, snappy anticipation/overshoot (`easeOutBack`), 1-2 frame smear arcs replacing smooth motion blur | Hand-drawn ink/scribble transition wipes, photo/paper cutout collage layered with 2D frame-by-frame cel strokes, slight stepped camera hand-hold micro-jitter | `stepTime(t, 12)` global clock, 3-frame cyclic SVG `<path>` line-boil swap (`frame % 3`), stretched Canvas/SVG smear-arc polygons on peak velocity frames, torn-paper `clip-path` cutouts + `multiply` ink overlays | `assets/motion/mg07_cel_tactile_12fps.jpg` |
| `MG08` | **Explainer & Visual Metaphor 2D** | Kurzgesagt, TED-Ed | Clean readable anticipation + follow-through (`easeInOutQuart` / damped `easeOutBack`), clear cause-and-effect staging with one hero transformation per beat | Seamless object-to-object vector morphing carrying narrative continuity (e.g., gear -> globe -> eye), concentric zoom-ins into micro/macro worlds, persistent hero anchor across cuts | Interpolated SVG path morphing (matched vertex count `lerp(pA, pB, p)`), shared-anchor coordinate handoff across cuts, nested SVG `<g>` transform hierarchies, flat-vector multi-plane parallax | `assets/motion/mg08_explainer_morph.jpg` |
| `MG09` | **3D Product & Abstract Satisfying Motion** | ManvsMachine, Tendril, Panoply | Tactile physics-driven loops (pendulum, elastic bounce, magnetic snap, cloth/rigid settling), slow-motion impact ramps (`timeScale` curve), seamless `t=0 == t=T` loop closure | Macro close-up framing with deliberate rack-focus, invisible material/silhouette match-cuts between objects, sculpted raking studio lighting (never aimless 360 orbits) | Three.js/Blender deterministic physics keyframes or spring-damper ODEs, `PerspectiveCamera` focal-length / DOF shifts, physical PBR roughness/clearcoat contrast maps, camera-locked match-cut proxy swaps | `assets/motion/mg09_3d_matchcut.jpg` |
| `MG10` | **UI / Product Choreography** | Apple, Linear, Stripe | Calibrated critically damped spring physics (`stiffness`, `damping`, `mass`), crisp `0.2s-0.35s` micro-interactions, deliberate `0.4s` focus settle before the next click/action | Cursor-driven UI focus zooms (`#camera` tracking pointer to target control), shared-element layout transitions (card -> detail view), staggered list and command-palette cascades | Deterministic damped-spring solver `spring(t, k, c)`, synthetic cursor path (`cubicBezier` + click press scale `0.96`), FLIP shared-element geometry interpolation, CSS 3D perspective tilt (`perspective(1200px) rotateX/Y`) | `assets/motion/mg10_ui_choreography.jpg` |
| `MG11` | **FUI & Telemetry Motion** | Territory Studio, GMUNK, Ash Thorp | Rapid staggered boot-up cascades (`0.02s-0.05s` per module), `hardSnap` / `easeOutExpo` lock-ons, continuous high-frequency telemetry ticks (`24fps` tabular numeric updates) | Reticle target-lock zooms, multi-pane diagnostic grid initialization, radial scanner sweeps, instant glitch/packet-refresh cuts | Monospace `font-variant-numeric: tabular-nums` live counters, SVG radial arc/gauge `stroke-dashoffset` sweeps, Canvas oscilloscopes/radar rings, 3D wireframe `EdgesGeometry` / `LineSegments` reticles with corner-bracket crosshairs | `assets/motion/mg11_fui_telemetry.jpg` |
| `MG12` | **Anti-Design / Acid & Brutalist Motion** | Brutalist Web, Acid Graphics, Raw Post-Internet | Zero smooth easing (`hardSnap` / `steps(1)` only), deliberate frame-skips, jarring asymmetric rhythm (rapid `0.08s` flashes colliding with dead-still holds) | Instant hard-cuts, 2-frame `#FFFFFF` `mix-blend-mode: difference` inversions, edge-colliding monumental typography, raw OS window/dialog pop-stacks with zero transition | `hardSnap(p)` binary state switches, full-stage `mix-blend-mode: difference` 2-frame flash overlay, unclipped oversized `vw/vh` type slamming viewport edges, raw Canvas pixel-stretch / Bayer dither / hard-threshold passes | `assets/motion/mg12_acid_brutalist.jpg` |
