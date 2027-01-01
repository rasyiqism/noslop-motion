# Motion Choreography, Easing & Transition Pantry

Motion is 50% of a video's personality. Treat the entire screen as **one continuous living canvas**, never a deck of poster pages flipping one by one. Pick **1 Choreography School (`MG01 - MG24`)** + **1 Physics Profile** + **2-4 Rotating Transitions (`T01 - T16`)** + **1 Camera Move** that match your chosen art ingredients.

### Five-Pillar Motion Graphic vs PPT-as-Video Compass

| Visual Pillar | True Motion Graphics (Target) | PPT-as-Video (FAIL) |
|---|---|---|
| **1. Physics & Momentum** | Weight, acceleration, deliberate overshoot/follow-through (`0.08s - 0.30s` snappy entries; `easeOutExpo`, `easeOutBack`, `12fps`) | Robotic linear A->B presets or slow `0.5s - 1.0s` PPT fade/slide-in |
| **2. Seamless Continuity** | Morphing, masking, camera dives through icons/letters (zero page flips) | Slide exits completely before next page fades or slides in |
| **3. Kinetic Hierarchy** | `0 - 3` kinetic keywords fused with visual metaphor | Static document layout (title top, bullets below, image box side) |
| **4. Screen State (Secondary Action)** | Always alive (micro-sway, blink, floating dust, `12fps` ink boil, subtle push-in) | **Entrance-Then-Freeze**: dead still after `< 1.0s` entrance finishes |
| **5. Spatial Depth (2.5D Camera)** | Multi-plane parallax, virtual camera move, dynamic shadows, haze/DOF (`references/depth_and_25d.md`) | Flat 2D sticker planes stacked on one solid sheet |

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

// 6. Snappy Whip Launch (exponential kick-in, crisp stop) & Impact Punch
const easeInExpo = (x) => (x === 0 ? 0 : Math.pow(2, 10 * x - 10));
const snapEntry = (t, t0, dur = 0.16) => easeOutExpo(prog(t, t0, t0 + dur));
const snapExit = (t, t0, dur = 0.11) => 1 - easeInExpo(prog(t, t0, t0 + dur));
const impactPunch = (t, t0, dur = 0.18, s0 = 1.32) => {
  const p = prog(t, t0, t0 + dur);
  return lerp(s0, 1.0, easeOutBack(p, 1.9));
};
const impactShake = (t, tHit, dur = 0.14, amp = 4) => {
  const p = prog(t, tHit, tHit + dur);
  if (p <= 0 || p >= 1) return [0, 0];
  const d = (1 - p) * (1 - p);
  return [Math.sin(p * 42) * amp * d, Math.cos(p * 31) * amp * 0.6 * d];
};
const squashStretch = (p, amt = 0.10) => {
  const sx = 1 + Math.sin(clamp(p) * Math.PI) * amt;
  return [sx, 1 / sx];
};
```

### Snappy Entrance Physics & Anti-"PPT Motion-In" Law

Even rich illustrations look like PowerPoint if labels, ribbons, or cards drift in slowly one by one:

| Entry Duration (`@24fps`) | Role | Verdict |
|---|---|---|
| `0.00s - 0.08s` (`0 - 2f`) | Hard snap, stamp slam, 2-frame pop (`hardSnap`, `T16`) | Target (high energy / impact) |
| `0.10s - 0.22s` (`3 - 5f`) | Default beat/text/ribbon entry (`snapEntry`, `impactPunch`) | Target (**default**) |
| `0.22s - 0.35s` (`5 - 8f`) | Heavy hero plate or camera-driven mask wipe | Allowed (needs recoil/overshoot) |
| **`>= 0.45s` (`11f+`)** | Single element entering screen (`opacity` fade-in or gentle slide) | **FAIL (Slow PPT Motion-In)** |

- **3-Phase Physical Entry (never one sluggish `0 -> 1` drift):** Anticipation (`1-2f` tiny recoil opposite direction) -> Whip Launch (`3-4f` fast peak velocity via `easeOutExpo`) -> Impact Settle (`2-3f` overshoot `1.04 -> 1.0` or hard zero-bounce stop).
- **Ban Soft Opacity Fade-In & Stacked Ribbon Bullets:** Keep entering headlines, badges, and slanted ribbons at **`opacity: 1`** behind a **clip-path/mask wipe, scale-punch (`1.32 -> 1.0`), off-screen directional slam, or 1-frame shear snap**. Do **not** stack 2-4 slanted pills/ribbons vertically on one side like disguised PPT bullets; recycle **1 active slot** (kick/swap at the same coordinate) OR bind text diegetically onto props (stamp, clipping, plate). When staggering related parts, keep offsets at **`0.04s - 0.09s`** with **varied entry vectors**.
- **Exit Choreography (`0.06s - 0.16s` `easeInExpo`):** Elements exit **faster than they enter** (`snapExit`) via kick-out, gravity drop, absorption, or mask chop. Never reverse-fade gently or leave old ribbons parked until a wipe erases everything.
- **Overlapping Action / Follow-Through (`40 - 120ms`):** Never start and stop a group's body, shadow, accent rule, and label on the exact same frame (*PPT group tween*). Land the core mass first; trail secondary parts `1 - 3f` (`40 - 120ms`) behind with independent settle.
- **Contact, Weight & Smear:** Couple slamming elements with grounded shadow scale/opacity, `2-frame` **`squashStretch`** (`1.08 x 0.92` area-preserving), **`impactShake`** (`2 - 5px` micro-recoil), or a 1-frame directional smear streak on rapid whips (`apply_smear_x` in Python).
- **Keep `>= 0.50s` strictly for continuous motion** (slow `#camera` push-in, multi-plane parallax drift, or live data sweeps), **never** for element entrances.

| Profile | Best Paired With | Feel |
|---|---|---|
| **Mechanical Snap** (`easeOutExpo`) | `#39 Swiss`, `#29 Constructivism`, `#65 Blueprint` | Precision, authority, zero mushiness |
| **Hard-Snap** (`hardSnap`) | `#49 Retro OS`, `#58 Neo-Brutalism`, `#30 Dadaism` | Raw, abrupt, digital-machine energy |
| **On-Twos / On-Threes** (`stepTime(t, 12/8)`) | `#38 Saul Bass`, `#44 Risograph`, `#48 Grunge`, `#10 Ukiyo-e` | Handcrafted stop-motion / physical print |
| **Damped Overshoot** (`easeOutBack`) | `#46 Memphis`, `#40 Pop Art`, `#64 Maximalism` | Playful punch without generic float |

---

## 2. 16 Cinematic & Editorial Transitions (`T01 - T16`, Zero Cross-Dissolve Slop)

| Code | Transition | Code / Mechanic | Duration | Best For |
|---|---|---|---|---|
| `T01` | **Solid Shutter Wipe** | Full-stage opaque `div` translating `-100% -> 0% -> 100%` along X or Y with `easeInOutQuart`; swap underlying scene at midpoint `p = 0.5` | `0.30s - 0.40s` | Clean act breaks (`MG03`, `MG04`, `#39 Swiss`, `#65 Blueprint`) |
| `T02` | **2-Frame Inversion Flash** | Full-stage `#FFFFFF` overlay with `mix-blend-mode: difference` switched ON via `hardSnap` for exactly 2 frames @ 24fps at the cut boundary | `0.08s` (2 frames) | Beat hits, OS clicks (`MG12`, `#58 Neo-Brutalism / Acid`, `#48 Grunge`) |
| `T03` | **Match-Cut Anchor Morph** | Hold 1 geometric anchor (circle, square, bar) at exact `(x, y)` across the cut; scale, rotate, or recolor it via `lerp` into the next scene's hero | `0.35s - 0.55s` | Continuous narrative handoffs (`MG02`, `MG08`, `MG09`, `#28 Suprematism`, `#33 Bauhaus`) |
| `T04` | **Split-Curtain Open** | Two half-width solid panels sliding outward (`-100%` left, `+100%` right) or top/bottom from a center seam using `easeOutExpo` | `0.30s - 0.45s` | Theatrical reveals, chapter titles (`MG02`, `#34 Art Deco`, `#59 Kinetic Type`) |
| `T05` | **Geometric Iris / Diagonal Clip Wipe** | Animate `clip-path: circle(0% -> 150% at 50% 50%)` or diagonal `polygon(...)` sweep revealing the incoming scene layer | `0.25s - 0.40s` | Bold tonal or palette shifts (`MG01`, `#37 Hard-Edge`, `#38 Saul Bass`, `#40 Pop Art`) |
| `T06` | **Whip-Pan** | Outgoing stage slides `0% -> -100%` X while incoming slides `100% -> 0%` X on the same `easeInOutQuart` curve (optional 1-frame directional smear bar) | `0.22s - 0.30s` | High-energy lists, before/after comparisons (`MG03`, `MG10`, `#27 Futurism`) |
| `T07` | **Frame-Freeze Impact** | Hold all transforms and stepped animations completely static right after a kinetic slam before cutting or starting the next beat | `0.25s - 0.40s` | Emphasis on punchlines, big metrics, logo lockups (`MG02`, `MG03`, `MG12`) |
| `T08` | **Type-Through Zoom** | Pin `#camera` `transform-origin` inside a giant display letter counter (`O`, `A`, `0`, `D`) and scale `1.0 -> 28.0` (`easeInOutQuart`) until the counter fills the frame and reveals the incoming scene | `0.40s - 0.60s` | Title-to-body entries, chapter dives (`MG02`, `MG05`, `#59 Kinetic Type`) |
| `T09` | **J-Cut / L-Cut** | Offset audio and visual cuts: incoming VO or SFX leads the hard visual cut (J-Cut) or outgoing ambience/VO trails past the cut (L-Cut) via `cues.json` / `vo_assemble.py` | `0.20s - 0.50s` audio lead/trail | Editorial explainers, narration flow (`MG06`, `MG08`, `MG10`) |
| `T10` | **Paper-Tear / Ripped Edge Wipe** | Slide the incoming scene clipped by a pre-baked jagged SVG `<clipPath>` edge plus a `4px` off-white paper deckle highlight strip at `stepTime(t, 12)` | `0.25s - 0.42s` (12fps) | Physical collage and zine cuts (`MG06`, `MG07`, `#44 Risograph`, `#48 Grunge`) |
| `T11` | **Mask-Slice Venetian Blind** | Partition the incoming layer into `6 - 10` parallel vertical or horizontal strips (`clip-path: inset(...)`) expanding `0% -> 100%` with `0.03s` per-strip stagger | `0.30s - 0.45s` | Architectural grids, Swiss type reveals (`MG04`, `MG05`, `#39 Swiss`) |
| `T12` | **Liquid / Ink Bleed Matte** | Expand an organic SVG `<mask>` or multi-circle Canvas ink-blot silhouette (deterministic seeded radii) from `0% -> 140%` stage coverage at `12fps` or `24fps` | `0.35s - 0.55s` | Brushwork, print, and cel transitions (`MG07`, `#11 Sumi-e`, `#10 Ukiyo-e`, `#44 Risograph`) |
| `T13` | **Glitch Horizontal Slice Shift** | Split outgoing/incoming layers into `4 - 8` horizontal bands shifted abruptly (`+-40px` to `+-180px` X via `hardSnap` and deterministic hash) with 1-frame RGB channel offset before locking | `0.12s - 0.25s` | Telemetry resets, digital jolts (`MG11`, `MG12`, `#49 Retro OS`, `#58 Neo-Brutalism`) |
| `T14` | **Strobe Match-Cut** | Alternate 3 high-contrast silhouettes or visual states on exact 1-frame or 2-frame intervals (3-frame rhythmic swap) centered on a locked anchor point before landing on the new scene | `0.12s - 0.25s` (3-6 frames) | High-tempo hooks, montage escalations (`MG01`, `MG03`, `MG12`, `#30 Dadaism`) |
| `T15` | **Foreground Pass-By Wipe** | Sweep an oversized opaque foreground silhouette (pillar, card edge, vehicle, bold bar) across `100%` of the stage, cutting the background behind its trailing edge | `0.20s - 0.35s` | Spatial camera-motivated transitions (`MG02`, `MG07`, `MG09`, `#38 Saul Bass`) |
| `T16` | **Hard Cut on Action / Beat** | Zero-frame instant swap timed precisely to peak motion velocity (mid-swing, mid-pan) or a downbeat / SFX `slam` onset in `cues.json` | `0.00s` (instant) | Tight rhythmic pacing, beat-locked edits (`MG01`, `MG04`, `MG06`, `MG11`) |

### Heavy vs Light Transition Classification (Anti-PPT Gate)

Not every sentence boundary deserves a full-screen wipe. Split `T01 - T16` into two roles:

- **Heavy Full-Stage Transitions (Macro Act Breaks Only, capped by Density Budget):** `T01`, `T04`, `T05`, `T06`, `T10`, `T11`, `T12`, `T15`. Use these only when the **chapter or premise resets completely** (max `1` heavy wipe per `5 - 9s` depending on format; never 3 heavy wipes back-to-back).
- **Light / Continuity / Impact Moves (Beat & Clause Flow):** `T02`, `T03`, `T07`, `T08`, `T09`, `T13`, `T14`, `T16`. Safe for fast rhythmic handoffs while preserving visual continuity.
- **When NOT to Use Any Transition:** Inside the same paragraph or concept, do **not** trigger a scene wipe at all. Mutate the persistent world in place using **`B01 - B12` Intra-Scene Beat Motions** below.

### Anti-Monotony Transition Rotation Rule

- **Zero default `opacity` cross-dissolves:** Never fall back to alpha cross-fades between scenes; they flatten rhythm and create muddy mid-transition frames. Reserve alpha fades strictly for intentional final-frame outro fades to black/paper.
- **No consecutive repeats & 2x cap per 30s:** Never use the same `TNN` transition on 2 consecutive cuts, and never use the same `TNN` transition more than twice in a 30-second video (exception: `T16 Hard Cut on Action / Beat` as the neutral structural cut).
- **Align cut duration to your `MGNN` school:** Pair snappy `0.00s - 0.25s` cuts (`T02`, `T06`, `T13`, `T14`, `T16`) with high-tempo schools (`MG01`, `MG03`, `MG11`, `MG12`), stepped `12fps` physical wipes (`T10`, `T12`, `T15`) with tactile schools (`MG02`, `MG07`), and deliberate `0.30s - 0.55s` spatial handoffs (`T01`, `T03`, `T08`, `T09`, `T11`) with editorial/explainer schools (`MG04`, `MG05`, `MG06`, `MG08`, `MG09`, `MG10`).

---

## 3. 12 Intra-Scene Beat & Keyword-Triggered Motions (`B01 - B12`)

Use these **in-place evolution mechanics** whenever a spoken paragraph contains multiple anchor keywords so the frame visibly transforms every `1.5s - 3.2s` without resetting into a PPT slide deck:

| Code | Beat Motion | Exact Mechanic (JS / SVG / CSS) | Best Keyword Trigger |
|---|---|---|---|
| `B01` | **Masked Text Line Wipe** | Wrap line in `overflow: hidden`; snap child `translateY(110% -> 0%)` via `easeOutExpo` over `0.25s - 0.35s` | Opening clause, label, verdict |
| `B02` | **Highlighter Sweep** | Solid accent strip (`mix-blend-mode: multiply` on light ground) scaling `scaleX(0 -> 1)` from left behind key phrase | Key stat, turning word, quote emphasis |
| `B03` | **Anchor Morph / Reflow** | Keep 1 hero shape/card on stage; `lerp` its `(x, y, w, h, color)` smoothly into the next role (badge -> bar -> monolith) | "turns into", "becomes", cause-to-effect |
| `B04` | **Strike-Through & Replace** | Animate horizontal `scaleX(0 -> 1)` bar striking old claim (`0.18s`), dim old ink to `35%`, stamp replacement beside/below | Myth-vs-truth, corrections, contradictions |
| `B05` | **Stepped Bar / Counter Snap** | Quantize bar width and `tabular-nums` counter on `12fps` or `easeOutExpo` to exact real-world value (`FACTS.md`) | Numbers, ratios, latency, growth |
| `B06` | **SVG Callout Leader Draw** | Draw crisp elbow connector line via `stroke-dashoffset: len -> 0` (`0.25s`), then hard-snap annotation box open | Pointing to a specific map/chart/object detail |
| `B07` | **Camera Rack-Pan (`#camera`)** | Slide single `#camera` world horizontally/vertically from focal zone A to zone B without cutting away | "meanwhile", "next step", spatial reveal |
| `B08` | **Focus Spotlight Dim** | Lower opacity of non-hero siblings to `0.25` (or desaturate) while scaling active item `1.0 -> 1.06` (`easeOutExpo`) | Isolating 1 item in a crowded diagram/grid |
| `B09` | **Cell Split / Expand** | Expand 1 selected grid cell or table row via interpolated CSS `fr` track or `clip-path: inset(...)` to become the new focal stage | Deep-diving into a single sub-component |
| `B10` | **Redaction Bar Reveal / Hide** | Hard-edged black ink bars slide across sensitive/hidden words or peel back (`translateX`) to expose hidden truth | Secrets, security, censored facts, twist |
| `B11` | **Kinetic Stamp / Bracket Lock** | Snap 4 corner brackets inward (`scale(1.6 -> 1.0)`) around a target word/object with optional 2-frame hold | Targeting, "this exact bug", proof lock-on |
| `B12` | **Layered Stack Push** | Push existing content slightly up/back (`scale(0.92), translateY(-32px)`) as new proof strip slides into the foreground band | Escalating list (Point 1 -> 2 -> 3) inside 1 world |

**Anti-Wobble Rule:** Gentle sine floating (`sin(t) * 4px`) does **not** count as an intra-scene beat. Every keyword beat must produce a **readable state change** that is obvious even when comparing two still frames in `qa_sheet.jpg`.

### Transformation & Reaction Law + 8 Beat-to-Beat Kinetic Verbs

Do **not** treat a scene like PowerPoint where you place Asset A -> pause -> place Asset B beside it -> pause -> wipe the slide. **PPT stacks; motion graphics transforms.**

At least **`75%` of beats** must use kinetic verbs **#2 - #8** (keep pure *Additive / Reveal* at `<= 25%`). Fast **`0.5s - 1.2s` rapid-fire beat bursts** are encouraged on hooks, escalating lists, and staccato clauses:

| # | Kinetic Verb | What Actually Happens to Existing Elements | Best Paired With |
|---|---|---|---|
| `1` | **Additive / Reveal** (`masuk-diam`, cap `<= 25%`) | Quietly adds 1 element into open space without moving siblings | Calm poetic holds, intentional checklist build |
| `2` | **Kick / Knock-Out** (`menendang`) | Incoming hero physically slams/pushes previous element off-stage or compresses it into a corner (momentum transfer) | Corrections, sharp pivots, rapid `0.6s - 1.0s` bursts |
| `3` | **Swap / Slot Recycle** (`berganti`) | Element A exits/flips/collapses while Element B immediately claims the **exact same coordinate** (zero pile-up!) | Escalating examples, `1 beat/sec` rhythmic lists |
| `4` | **Morph / Transform** (`berubah bentuk`) | Element A *becomes* Element B (circle -> lens -> eye; bar -> curve -> monolith) | Cause-to-effect, definitions, `B03` / `T03` |
| `5` | **Split / Divide** (`membelah`) | One hero block cracks or splits into two opposing forces born from the same anchor | Contrasts (`SAINS` vs `KEYAKINAN`), trade-offs |
| `6` | **Absorb / Merge** (`menyatu`) | Multiple fragments collapse/magnetize into 1 decisive symbol or verdict | Conclusions, synthesis, punchlines |
| `7` | **Dive / Portal** (`menembus`) | `#camera` zooms straight *through* a letter counter, photo frame, or lens into the next proof layer | Deep-dives, citations, `T08` |
| `8` | **Erode / Strike / Peel** (`mengikis`) | New meaning actively strikes through, redacts, or peels off the old claim underneath | Myth-vs-truth, fact-checks, `B04`, `B10`, `T10` |

### No Entrance-Then-Freeze & Mandatory Secondary Action Rule (Video-Editor Shot Mindset)

Think of every scene as a **continuous camera shot on a video timeline**, never a PowerPoint page:
- **Zero Dead Freezes (`>= 2.0s`):** Never finish an element's entrance in `< 1.0s` and leave the frame frozen dead for the rest of the shot (verify automatically via `python3 scripts/render_py.py --scene scene.py --duration <D> --contact-sheet qa_sheet.jpg --freeze-check --strict`).
- **Secondary Action Layer (Always Alive):** Every shot `> 2.5s` must carry at least **1 deterministic secondary-action layer** alongside its primary `B01 - B12` beats: slow `#camera` push-in (`1.0 -> 1.06`), multi-plane parallax drift, `12fps` ink boil, subtle dust/grain motion, blinking/swaying rig parts, or live `tabular-nums` counters. (Deliberate `T07` impact freezes stay strictly `0.25s - 0.40s`.)

---

## 4. 2D Camera Grammar (Wrap Scene Content in `#camera`)

Apply transforms to a single `#camera` container inside `#stage-wrap` so the whole world moves together:

- **Slow Push-In:** `scale(lerp(1.0, 1.06, p))` over 4-6 seconds to build quiet tension on a hold.
- **1-Frame Punch-Zoom:** Jump `scale(1.0 -> 1.08)` on a beat hit, then decay back to `1.0` over `0.25s` (`easeOutExpo`).
- **3-Layer Parallax:** Move background layer `0.25x`, midground `0.6x`, foreground `1.0x` along X/Y during pans (`Ukiyo-e`, `Saul Bass`, `Blueprint`). For full 5-plane `Z`-stack, isometric projection, and 2.5D photo/diorama recipes, see `references/depth_and_25d.md`.
- **Framing Shift (Rack-Pan):** Pan `#camera` cleanly from left column (`translateX(0)`) to right column (`translateX(-480px)`) to reveal an answer without cutting away.

---

## 5. 24 Motion Graphic Choreography Schools (`MG01 - MG24`)

Treat these 12 schools strictly as **raw motion-direction ingredients** (never ready-made house presets). Pick **1 primary school** (or pair 1 primary timing DNA with 1 secondary cut mechanic) and combine it fresh with your chosen visual style (`references/160_art_styles.md`), palette, and typography.

| Code | Choreography School | Pioneers / Reference | Timing & Easing DNA | Signature Camera / Cut Mechanics | Code Primitives (CSS / SVG / Canvas / 3D) | Reference Asset |
|---|---|---|---|---|---|---|
| `MG01` | **Visual Music & Abstract Film** | Oskar Fischinger, Norman McLaren, John Whitney | Strict audio-beat geometric synesthesia; BPM-quantized grid (`t * bpm / 60`), zero-latency onset snaps, harmonic sine/phase ratios (`sin(2*PI*f*t + phase)`), frame-accurate percussive flashes | Locked symmetrical stage, radial scale pulses on downbeats, hard rhythmic cuts on bar boundaries, kaleidoscopic phase-lock transitions | SVG/Canvas polar arrays (`Math.cos/sin(theta + n*phase)`), Whitney differential-motion parametric trails, beat-indexed trigger arrays, Three.js `InstancedMesh` harmonic rings | `assets/motion_styles/mg01_visual_music.jpg` |
| `MG02` | **Film Title Sequence Modernism** | Saul Bass, Pablo Ferro, Kyle Cooper | Deliberate theatrical cadence (`Fast-Fast-Hold`), stepped `12fps` paper-cut snaps or taut `easeOutExpo`, sharp beat holds (`0.4s-1.2s`) where typography physically acts out the noun or verb | Metaphorical graphic match-cuts, optical split-screen panels (2-way/3-way staggered entry), acting typography (letters sliding, slicing, tumbling, or revealing through mattes) | SVG `<clipPath>` / `<mask>` sliding mattes, `clip-path: inset(...)` split-screen grids, per-character `<tspan>` / `<span>` transform choreography, 2.5D Z-layered silhouette parallax | `assets/motion_styles/mg02_title_modernism.jpg` |
| `MG03` | **Broadcast Design & Channel Ident** | MTV, The Designers Republic, MK12 | High-density 3-10s bumpers, aggressive `0.15s-0.25s` micro-transitions (`easeInOutQuart` / `hardSnap`), rapid-fire cadence resolving into an abrupt `0.3s` lockup freeze | Whip-pans, full-frame color-block shutter wipes, kinetic logo reveals, modular lower-third and corner-bug broadcast overlay systems | Staggered multi-stripe shutter `div` arrays, `clip-path: polygon(...)` diagonal sweeps, ticker/marquee `translateX` strips, SVG `stroke-dasharray` logo assembly, synced timecode HUD overlays | `assets/motion_styles/mg03_broadcast_ident.jpg` |
| `MG04` | **Swiss / Editorial Grid-Reflow** | Ordinary Folk, Buck, Studio Dumbar | Crisp mechanical snap (`easeOutExpo`), zero bounce, tight track-to-track staggers (`0.04s-0.08s`), strict rhythmic alignment to mathematical grid divisions | Animated CSS/mathematical grid tracks expanding and collapsing to snap and reflow typography and imagery; rack-pans across hairline columns; edge-flush cell mask reveals | Interpolated CSS Grid (`grid-template-columns` / `grid-template-rows` fractional `fr` tracks per `t`), `overflow: hidden` cell masks, 1px hairline SVG/CSS dividers animated via `scaleX`/`scaleY`, deterministic FLIP bounding-box `lerp` | `assets/motion_styles/mg04_swiss_grid_reflow.jpg` |
| `MG05` | **Variable-Type & Kinetic Typography** | Dia Studio, Kiel Mutschelknaus | Continuous phase-shifted waves (`sin(t*w - i*offset)`), elastic stretch-and-compress cycles, rhythmic pulse locks; zero icons or decorative filler (type is the entire visual engine) | Edge-to-edge full-bleed typographic walls, slit-scan horizontal/vertical slice offsets, ribbon/cylinder wrapping, hard scale inversions filling 100% of the viewport | CSS `font-variation-settings: "wght" W, "wdth" D` animated per character/line, Canvas `drawImage` slit-scan strip slicing (`sy, sh`), CSS `scaleX`/`skewX` wave transforms, Three.js `CanvasTexture` mapped onto twisting cylinders/ribbons | `assets/motion_styles/mg05_variable_type.jpg` |
| `MG06` | **Documentary & Visual Journalism** | Vox, Johnny Harris, Lemmino | Measured editorial pacing (`easeInOutQuart`), legible reading holds (`1.5s-3.0s`), crisp `0.25s-0.4s` annotation pops synced directly to narration timestamps | Paper highlighter sweeps, archival photo/clip-in pinboards with subtle push-in (`1.0 -> 1.06`), multi-level map pan/zoom with animated route lines, live stepped data growth | `mix-blend-mode: multiply` highlighter `scaleX(0 -> 1)` sweeps, SVG `stroke-dashoffset` map routes and callout leaders, `#camera` matrix pan/zoom to `(x, y, scale)` map coordinates, deterministic stepped bar/line chart interpolation | `assets/motion_styles/mg06_documentary_vox.jpg` |
| `MG07` | **Cel & Mixed-Media Tactile (12fps)** | Giant Ant, Golden Wolf, Ruff Mercy | Stepped `12fps` ("on-twos") or `8fps` ("on-threes") via `stepTime(t, 12)`, snappy anticipation/overshoot (`easeOutBack`), 1-2 frame smear arcs replacing smooth motion blur | Hand-drawn ink/scribble transition wipes, photo/paper cutout collage layered with 2D frame-by-frame cel strokes, slight stepped camera hand-hold micro-jitter | `stepTime(t, 12)` global clock, 3-frame cyclic SVG `<path>` line-boil swap (`frame % 3`), stretched Canvas/SVG smear-arc polygons on peak velocity frames, torn-paper `clip-path` cutouts + `multiply` ink overlays | `assets/motion_styles/mg07_cel_tactile_12fps.jpg` |
| `MG08` | **Explainer & Visual Metaphor 2D** | Kurzgesagt, TED-Ed | Clean readable anticipation + follow-through (`easeInOutQuart` / damped `easeOutBack`), clear cause-and-effect staging with one hero transformation per beat | Seamless object-to-object vector morphing carrying narrative continuity (e.g., gear -> globe -> eye), concentric zoom-ins into micro/macro worlds, persistent hero anchor across cuts | Interpolated SVG path morphing (matched vertex count `lerp(pA, pB, p)`), shared-anchor coordinate handoff across cuts, nested SVG `<g>` transform hierarchies, flat-vector multi-plane parallax | `assets/motion_styles/mg08_explainer_morph.jpg` |
| `MG09` | **3D Product & Abstract Satisfying Motion** | ManvsMachine, Tendril, Panoply | Tactile physics-driven loops (pendulum, elastic bounce, magnetic snap, cloth/rigid settling), slow-motion impact ramps (`timeScale` curve), seamless `t=0 == t=T` loop closure | Macro close-up framing with deliberate rack-focus, invisible material/silhouette match-cuts between objects, sculpted raking studio lighting (never aimless 360 orbits) | Three.js/Blender deterministic physics keyframes or spring-damper ODEs, `PerspectiveCamera` focal-length / DOF shifts, physical PBR roughness/clearcoat contrast maps, camera-locked match-cut proxy swaps | `assets/motion_styles/mg09_3d_matchcut.jpg` |
| `MG10` | **UI / Product Choreography** | Apple, Linear, Stripe | Calibrated critically damped spring physics (`stiffness`, `damping`, `mass`), crisp `0.2s-0.35s` micro-interactions, deliberate `0.4s` focus settle before the next click/action | Cursor-driven UI focus zooms (`#camera` tracking pointer to target control), shared-element layout transitions (card -> detail view), staggered list and command-palette cascades | Deterministic damped-spring solver `spring(t, k, c)`, synthetic cursor path (`cubicBezier` + click press scale `0.96`), FLIP shared-element geometry interpolation, CSS 3D perspective tilt (`perspective(1200px) rotateX/Y`) | `assets/motion_styles/mg10_ui_choreography.jpg` |
| `MG11` | **FUI & Telemetry Motion** | Territory Studio, GMUNK, Ash Thorp | Rapid staggered boot-up cascades (`0.02s-0.05s` per module), `hardSnap` / `easeOutExpo` lock-ons, continuous high-frequency telemetry ticks (`24fps` tabular numeric updates) | Reticle target-lock zooms, multi-pane diagnostic grid initialization, radial scanner sweeps, instant glitch/packet-refresh cuts | Monospace `font-variant-numeric: tabular-nums` live counters, SVG radial arc/gauge `stroke-dashoffset` sweeps, Canvas oscilloscopes/radar rings, 3D wireframe `EdgesGeometry` / `LineSegments` reticles with corner-bracket crosshairs | `assets/motion_styles/mg11_fui_telemetry.jpg` |
| `MG12` | **Anti-Design / Acid & Brutalist Motion** | Brutalist Web, Acid Graphics, Raw Post-Internet | Zero smooth easing (`hardSnap` / `steps(1)` only), deliberate frame-skips, jarring asymmetric rhythm (rapid `0.08s` flashes colliding with dead-still holds) | Instant hard-cuts, 2-frame `#FFFFFF` `mix-blend-mode: difference` inversions, edge-colliding monumental typography, raw OS window/dialog pop-stacks with zero transition | `hardSnap(p)` binary state switches, full-stage `mix-blend-mode: difference` 2-frame flash overlay, unclipped oversized `vw/vh` type slamming viewport edges, raw Canvas pixel-stretch / Bayer dither / hard-threshold passes | `assets/motion_styles/mg12_acid_brutalist.jpg` |
| `MG13` | **Stop-Motion & Claymation (8-12fps)** | Aardman, Laika, Wes Anderson | Stepped `8-12fps` via `stepTime(t, 10)`, heavy physical settle, tactile micro-jitter ("thumbprint boil"), deliberate anticipation holds | Replacement-pose swaps, locked tabletop framing with subtle stepped push-ins, practical miniature depth-of-field shifts | `stepTime(t, 10)` quantized transforms, 2-3 frame SVG displacement/path boil, seeded +/-1px matte jitter, soft overhead tabletop shadow planes | `assets/motion_styles/mg13_stop_motion_clay.jpg` |
| `MG14` | **Origami / Paper-Fold & Shadow-Box** | Lotte Reiniger, Yuri Norstein, Pop-up books | Crisp hinged `easeInOutQuart` folds with subtle overshoot settle, rhythmic unfold-reveal cadence | `rotateX/rotateY` hinged planes unfolding along crease lines, multi-plane Z-depth shadow-box parallax, tear/turn wipes | CSS `perspective` + `transform-style: preserve-3d` with `transform-origin` on crease seams, dynamic opacity cast-shadow triangles synced to fold angle | `assets/motion_styles/mg14_origami_paperfold.jpg` |
| `MG15` | **Calligraphic / Ink-Stroke Reveal** | Sumi-e masters, Japanese title cinema | Variable-velocity brush sweeps (fast mid-stroke, slow tapered tail) punctuated by deliberate `Ma` silence holds | Continuous brush draw-on reveals, organic ink-bleed transitions, quiet stamp lockups | SVG `stroke-dashoffset` modulated by non-linear velocity curve + tapered stroke widths, seeded bleed mask circles, hanko/seal snap accent | `assets/motion_styles/mg15_calligraphic_ink.jpg` |
| `MG16` | **Liquid / Gooey Metamorphosis** | Buck, Giant Ant fluid sequences | Elastic tension-snap physics (`easeInOutQuart` -> `easeOutBack` droplet pop), zero sharp mechanical stops | Metaball merge-and-split transitions, stretching neck bridges turning one icon into the next | SVG `<filter>` threshold goo (moderate radius, never full-screen `<feTurbulence>`) OR Canvas implicit-surface contour / matched Bezier blob interpolation | `assets/motion_styles/mg16_liquid_metamorph.jpg` |
| `MG17` | **Scrollytelling / Data Journalism** | NYT Graphics, The Pudding, Bloomberg | Measured narrative scrub (`easeInOutQuart`), clear reading lock holds (`1.2s-2.5s`), smooth axis rescaling | Sticky background canvas with foreground story shifts, zoom-to-outlier callout transitions, bar-to-line-to-map continuity | Interpolated domain scales (`lerp(yMinA, yMinB, p)`), persistent SVG axes smoothly morphing ticks, synchronized focus spotlight dimming non-selected series | `assets/motion_styles/mg17_scrollytelling_data.jpg` |
| `MG18` | **Sports / High-Impact Broadcast** | Nike, ESPN, Formula 1 title packages | Extreme speed-ramps (`100% -> 15% -> 200%`), hard slams, subtle 2-3 frame camera impact shake | Diagonal slash wipes, freeze-frame stat labels popping directly over peak action, sharp wipe-and-lock telemetry | Piecewise `timeScale(t)` ramp integral, damped sinusoidal `shake(t)` decay, skewed `polygon(...)` shear masks, high-contrast tabular metric slaps | `assets/motion_styles/mg18_sports_broadcast.jpg` |
| `MG19` | **Anime / Sakuga Timing** | Satoshi Kon, Studio Trigger, Ghibli | Dynamic frame-rate contrast: quiet `on-threes` (`8fps`) holds exploding into `on-ones` (`24fps`) action bursts | 2-frame B&W impact flashes, radial speed lines, dramatic anticipation wind-up before instant match-cut | Adaptive `stepTime` (`8fps` calm vs `24fps` burst), radial SVG polygon starburst impact frames, seeded diagonal speed-line streak arrays | `assets/motion_styles/mg19_anime_sakuga.jpg` |
| `MG20` | **Analog Tape / VHS & Found-Footage** | A24 archival essays, 80s broadcast archives | Subtle continuous gate-weave drift, periodic horizontal tracking-tear glitches, hard timecode jumps | Static-band wipes, abrupt freeze-buzz holds, play/pause/rewind jump cuts across archival clips | Seeded low-amplitude sinusoidal `(dx, dy)` weave, horizontal band `clip-path` tear offsets on trigger beats, 1px RGB fringe + monospace `TC` overlay | `assets/motion_styles/mg20_analog_vhs_archive.jpg` |
| `MG21` | **Procedural / Generative Swarm** | Refik Anadol, Ryoji Ikeda, Vera Molnar | Continuous deterministic ODE/flow-field motion punctuated by crisp snap-to-grid alignments | Thousands of particles flowing organically along vector fields then locking instantaneously into a chart, glyph, or lattice | Seeded curl/angle-field advection (`mulberry32` + deterministic `t`), Canvas 2D / Three.js `InstancedMesh` interpolating swarm coords `(x,y)` <-> grid target | `assets/motion_styles/mg21_generative_swarm.jpg` |
| `MG22` | **Map-Zoom & Geo-Cartography** | Johnny Harris, Vox Maps, FlightRadar | Smooth logarithmic zoom curves (`exp(lerp(log(s0), log(s1), p))`), subtle bearing rotation | Continuous globe-to-street dives, live route line drawing, crisp pin-drop bounces with grounded shadow | Log-scale camera matrix pan/zoom/rotate, SVG `stroke-dashoffset` geodesic arcs, damped pin-drop bounce + subtle map label declutter fading | `assets/motion_styles/mg22_map_geo_zoom.jpg` |
| `MG23` | **Architectural / Isometric Assembly** | Monument Valley, industrial product teardowns | Crisp mechanical ease (`easeOutExpo`) along locked `30deg` isometric axes, zero wobble | Sequential bottom-up slab assembly, exploded Z-stack separation revealing interior parts, crisp snap-lock hits | `30deg` projected polygon slabs translating cleanly along Z/Y axis (`dy`), staggered layer timing (`0.06s-0.12s`), matched directional ground shadows | `assets/motion_styles/mg23_isometric_assembly.jpg` |
| `MG24` | **Silent-Film / Rubberhose Slapstick** | 1920s silent cinema, Fleischer Studios | Undercranked `16-18fps` cadence, exaggerated squash-and-stretch arcs (`scaleX * scaleY == 1`), subtle projector flicker | Hard circular iris-in/iris-out wipes, ornamental intertitle frames between beats, elastic anticipation snap | `stepTime(t, 16)`, volume-preserving squash-stretch springs, `clip-path: circle(...)` iris transitions, subtle `+/-3%` seeded exposure flicker + ornate border frame | `assets/motion_styles/mg24_silent_slapstick.jpg` |
