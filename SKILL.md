---
name: noslop-motion
description: Use when creating code-based or agent-driven motion graphics, 2D/3D explainer videos, vertical reels/shorts (9:16), kinetic typography, or headless animation pipelines (HTML/SVG/FFmpeg, Chrome-less Python/Pillow fallback, Remotion, Motion Canvas, Manim, Three.js, Blender bpy/MCP, Godot, Unreal Engine MRQ/MCP) where generic AI dark-glow, glassmorphism, plastic PBR, and fade-up motion aesthetics must be avoided.
---

# Anti-Slop Motion Direction & Cooking Engine (Engine-Agnostic, 2D + 3D + DCC)

## Overview

A portable, engine-agnostic **art direction & cooking engine** for studio-grade motion graphics and animation. Its **13-shelf pantry** works identically whether you render via lightweight zero-dependency `HTML + SVG + Canvas -> Chrome CDP -> FFmpeg`, 2D frameworks (`Remotion`, `Motion Canvas`, `Manim`), Web 3D (`Three.js`, `Babylon.js`, `PlayCanvas`), or pro headless/MCP pipelines (**Blender `bpy`/MCP**, **Unreal Engine MRQ/MCP**, **Godot 4 Movie Maker**).

**Core principle:** Typography, silhouette, and geometry are the structure; surfaces are physical or hard-edged; pacing breathes (`Fast-Fast-Hold`); and motion is mechanical or stepped (never floating glass cards, plastic PBR sheen, aimless 360 orbits, or `opacity` fade-ups).

## When to Use

- Directing and generating motion graphics, explainers, social hooks (`9:16`), square feeds (`1:1`), or widescreen 2D/3D videos (`16:9`) via code or MCP agents.
- Pairing with a multi-engine scaffolder (such as `code-media-bundle`) where you need strict anti-slop taste, visual references, and motion discipline on top of Blender, Unreal, Godot, Three.js, or Remotion.
- Running in lightweight local or cloud sandboxes using the bundled zero-npm-dependency HTML -> Chrome CDP -> FFmpeg pipeline.

**When NOT to use:** Raw live-action documentary cutting with zero motion graphics or art direction.

## The 13-Shelf Ingredient Pantry (Load Only What You Need)

| Shelf | File | What You Pick From It |
|---|---|---|
| **1. Visual Art Styles (160)** | `references/160_art_styles.md` + `assets/styles/` | 1 Structural Base + 1 Surface Flavor + 1 Motion Spice (max 3; `#56`/`#57` are `MIX-ONLY`, never used solo); 158 verified JPGs (`#001-#102`, `#105-#160`) + 2 text recipes (`#103-#104`; inspect only the 2-3 chosen JPGs; see `assets/ATTRIBUTION.md`) |
| **2. Motion & Transitions** | `references/motion_and_transitions.md` + `assets/motion/` | **12 Motion Graphic Choreography Schools (`MG01 - MG12`)** with 12 verified 3-beat storyboard JPGs (`mg01..mg12`), physics (`easeOutExpo`, `hardSnap`, `12fps`), **16 transitions (`T01 - T16`)** (Heavy vs Light split) + **12 intra-scene keyword beats (`B01 - B12`)** + Anti-Monotony Rotation Rule, 2D `#camera` grammar |
| **3. Pacing, Editing & Story** | `references/pacing_and_story.md` + `references/visual_storytelling.md` + `references/cinematography_and_editing.md` + `assets/camera/` + `assets/diagrams/` | `Fast-Fast-Hold` rhythm, **3-Tier Motion Hierarchy** (Not Film, Not PPT), Density Budgets (`density_curve_film_ppt_mg.jpg`), **Narrative-to-Visual Metaphor Matrix**, Keyword-to-Beat decomposition, Mute Test (`visual_metaphor_map.jpg`), 6 Shot Scales (`shot_scales_ecu_ews.jpg`), Rule of 6 |
| **4. Framing, Captions & Cover** | `references/framing_and_formats.md` + `assets/layouts/` + `references/captions_and_thumbnails.md` | **16 Anti-Slop Layout Blueprints (`L01 - L16`)** with 16 verified wireframe JPGs (`l01..l16`), Anti-Slop Layout Gate, safe zones (`16:9` / `9:16` / `1:1`), editorial captions & `160px` thumbnail anatomy |
| **5. Explainer Primitives & Asset Sourcing** | `references/explainer_primitives.md` + `references/asset_sourcing.md` | Stepped charts, timelines, node-flow diagrams, before/after wipes, highlighters + **5-Channel Asset Sourcing Matrix** (Coded vs AI-Gen vs Archival vs Primary-Source Screenshots vs B-Roll) and compositing rules |
| **6. Audio, Sound & VO Sync** | `references/vo_directing.md` + `references/sound_architecture.md` + `scripts/vo_assemble.py` + `scripts/audio_synth.py` + `examples/vo_script_example.json` + `examples/cues_example.json` + `examples/vo_timestamps_example.json` | Studio VO pacing (`2.2-2.8 wps`), BPM-to-mood arc, 3-layer SFX, J/L-cut bridges, `--check-script` linter, per-act EBU R128 (`-16 LUFS`) WAV assembly, 9 procedural SFX, room-tone, `--vo` auto-ducking |
| **7. Typography Pantry** | `references/typography_pantry.md` + `assets/fonts/fonts.css` | Bundled offline OFL fonts (`Space Grotesk`, `Instrument Serif`, `Space Mono`), offline-safe system font pairings, tight display leading/tracking ratios, `fc-list` check |
| **8. Lighting, Surfaces & Palettes** | `references/color_palettes.md` + `references/lighting_and_atmosphere.md` + `assets/lighting/` + `references/surface_and_textures.md` + `assets/textures/` | 14 WCAG AA palettes (60-30-10), **12 Lighting Setups (`LT01-LT12`)** with 12 ray-cast JPGs, **12 Surface/Texture Recipes (`TX01-TX12`)** with 12 procedural swatch JPGs |
| **9. Video Copywriting** | `references/video_copywriting.md` | **3-Channel Separation Rule** (Visual 80-90% / Canvas `0-3` last-resort keywords / Subtitles carry full sentence), zero double-reading, zero AI buzzwords/emoji/em-dashes |
| **10. SVG & Code Primitives** | `references/svg_motif_bank.md` + `references/code_primitives.md` | Sharp geometric SVG motifs + 10 deterministic JS/Canvas algorithms (plotter flow, Op Art, Girih, Bayer dither, ASCII, Risograph, Molnár grid, Tufte sparkline) |
| **11. Master Artists (50)** | `references/50_master_artists.md` + `assets/masters/` | 50 legendary motion directors, graphic designers & visual masters (31 verified JPGs for `M01-M30` + `M47`, plus 19 text recipes) |
| **12. Character Systems (56)** | `references/character_rigging.md` + `assets/characters/` | 22 code-native 2D rigs (`C01-C22`) + 10 3D/DCC archetypes (`C23-C32`) + 8 master-signature styles (`C33-C40`) + 16 digital game, streaming & hybrid pipelines (`C41-C56`) + Style->Skeleton mapping matrix (34 verified JPGs on disk + 22 text recipes) |
| **13. Engine Adapters, 2.5D & Motion Bible** | `references/engine_adapters.md` + `references/depth_and_25d.md` + `references/motion_bible.md` + `assets/diagrams/depth_stack_25d.jpg` + `examples/motion_bible_example.json` | Backend playbooks for Tiers 1-4 (HTML/CDP, Remotion/Manim, Three.js/Babylon, Blender `bpy`/MCP, Unreal MRQ/MCP, Godot 4), **5-Plane 2.5D Depth Stack** (`zScaleComp`, parallax math, 6 recipes, isometric projection, grounding shadows), + multi-episode `motion_bible.json` tokens |

## Step 1: Cook a Fresh Recipe & Choose Backend Tier (Before Coding)

Never reuse a canned template. Cook every video fresh from the 13 shelves:

1. **Visual Ingredients (`references/160_art_styles.md` + `assets/styles/`):** Pick **1 Structural Base + 1 Surface Flavor + 1 Optional Motion Spice** (max 3 across all 160 styles; `#56` and `#57` are `MIX-ONLY` and must always be cross-mixed with a contrasting tactile/editorial style while stripping `#0F172A`/glass blur). Open ONLY those 2-3 individual JPGs (`#001-#102`, `#105-#160`; `#103-#104` are text recipes).
2. **Master Technique (`references/50_master_artists.md` + `assets/masters/`):** Pick **1 Master Technique** (`M01 - M50`) and inspect its individual JPG (`M01-M30`, `M47`; remaining 19 are text recipes).
3. **Motion Choreography School (`references/motion_and_transitions.md` + `assets/motion/`):** Pick **1 Choreography School (`MG01 - MG12`)** as raw motion direction (inspect its 3-beat storyboard JPG in `assets/motion/`, plus timing DNA, camera/cut mechanics, and code primitives), 1 Physics Profile, and 2-4 rotating transitions (`T01 - T16`).
4. **Layout, Palette, Fonts & Format:** Pick alternating **Layout Blueprints (`L01 - L16`)** from `references/framing_and_formats.md` (inspect chosen wireframes in `assets/layouts/`; never repeat consecutively), 1 palette (`references/color_palettes.md`, 60-30-10), 1 font pairing (`references/typography_pantry.md`), and 1 format (`16:9`, `9:16`, or `1:1`).
5. **Optional Character (`references/character_rigging.md` + `assets/characters/`):** Pick 1 skeleton/style and skin it fresh to match your recipe. Pure abstract styles use **NONE** (or `C08`).
   - **2D code & sprite pipelines:** `C01-C22`, `C33-C44`, `C47-C48`, `C54-C56`.
   - **3D / DCC-only engines (Tier 3/4: Blender, Unreal, Godot, Three.js):** `C23-C32`, `C45-C46`, `C49-C53` (never fake in SVG!).
6. **Execution Backend (`references/engine_adapters.md`):** Default to **Tier 1 (Zero-Dep HTML/SVG -> Chrome CDP -> FFmpeg)** unless the user explicitly asks for or has installed **Tier 2** (Remotion/Motion Canvas/Manim), **Tier 3** (Three.js/Babylon/PlayCanvas), or **Tier 4** (Blender `bpy`/MCP, Unreal MRQ/MCP, Godot 4).

Declare your recipe in 1 line before building:
> `Recipe: Base [#XX] + Flavor [#YY] + Spice [#ZZ] | Master: [MNN] | Motion: [MGNN] | Layout: [LNN/LNN...] | Transitions: [TNN/TNN...] | Light/Tex: [LTNN/TXNN] | Backend: [Tier/Engine] | Format: 16:9/9:16/1:1 | Palette: [name/hex].`

## Step 2: Execute on Chosen Backend

- **Apply Chosen Choreography (`MG01 - MG12`):** Drive every cut, camera move, and element entrance from your chosen `MG01 - MG12` school's timing DNA and code primitives in `references/motion_and_transitions.md` (raw ingredients only, never canned templates).
- **If Tier 1 (Default Zero-Dep HTML/SVG/Canvas):** Author a single `scene.html` (see `examples/reference_engine.html`) with `?render=1&w=<W>&h=<H>` scaling, pure deterministic `window.renderAt(t)` (never `requestAnimationFrame` or `@keyframes`), `12fps` stepped tactile elements, a **pre-baked 256x256 canvas grain tile** (NEVER full-screen SVG `<feTurbulence>`), and offline fonts from `assets/fonts/fonts.css` (`Space Grotesk`, `Instrument Serif`, `Space Mono` / `AntiSlop Sans`, `AntiSlop Serif`, `AntiSlop Mono`) so offline/headless renders never fall back to system DejaVu/Times. From a user workspace, either copy `assets/fonts/` beside `scene.html` (`<link rel="stylesheet" href="assets/fonts/fonts.css">`) or link the relative path from `scene.html` to this skill's `assets/fonts/fonts.css`.
- **If Tier 2 / Tier 3 / Tier 4 (Remotion, Manim, Three.js, Blender MCP, Unreal MCP, Godot 4):** Follow the exact shader, stepped-keyframe, lighting, and headless CLI playbooks in `references/engine_adapters.md`.

## Step 3: Mandatory Pre-Render QA, User Preview Gate & MP4 Render

Never render a full MP4 blind and never ship a silent motion graphic. Run the **mandatory 6-step Pre-Render QA, User Preview & Render Loop**:

```bash
# 1. Static preflight check (MUST exit 0; --strict treats warnings as errors)
python3 scripts/preflight_check.py scene.html --cues cues.json --duration 30 --strict

# 2. Fast contact-sheet + DOM readability/safe-zone check (~2-5s; match --aspect 16:9, 9:16, or 1:1)
node scripts/render.mjs --html scene.html --aspect 16:9 --duration 30 --contact-sheet qa_sheet.jpg --read-check

# 3. Blind Visual Critic QA (references/critic_rubric.md): inspect qa_sheet.jpg in a fresh reviewer context, fix the 2 weakest details, re-verify until SHIP

# 4. MANDATORY USER PREVIEW GATE: present verified qa_sheet.jpg + 1-line Recipe (+ VO draft & playable scene.html) to the user for approval BEFORE burning TTS quota or full render (skip pause ONLY if user explicitly asked for direct full render, in which case STILL attach qa_sheet.jpg with final MP4)

# 5. Generate synced 48kHz stereo WAV (add --vo vo_master.wav for auto-ducked narration)
python3 scripts/audio_synth.py --cues cues.json --out audio.wav [--vo vo_master.wav]

# 6. Tier 1 Full Render via 4 parallel headless Chrome CDP workers -> FFmpeg (0 npm packages)
node scripts/render.mjs --html scene.html --audio audio.wav --out video.mp4 --aspect 16:9 --duration 30 --fps 24 --workers 4
```

- **Optional VO Dry-Run & Per-Act Assembly (`references/vo_directing.md`):** Before synthesizing TTS, lint `vo_script.json` with `python3 scripts/vo_assemble.py --script vo_script.json --check-script`, then assemble per-act clips (`--mode locked` or `--mode vo-first --emit-timeline vo_timeline.json`) to `vo_master.wav` and pass `--vo vo_master.wav` into `scripts/audio_synth.py`.

- **Tier 1 `render.mjs` Resolution Defaults:** `--aspect 16:9` renders at `1280x720`, `--aspect 9:16` at `720x1280`, and `--aspect 1:1` at `720x720`. Pass explicit `--width 1920 --height 1080` (or `1080x1920` / `1080x1080`) for full 1080p delivery.
- **Chrome-less Web Sandboxes (Gemini Web / ChatGPT Code Interpreter):** Use the bundled Python/Pillow fallback (`scripts/render_py.py`; defaults: `--duration 10`, `--fps 24`, `--aspect 16:9` = `1280x720`, overridable via `--width`/`--height`). Your `scene.py` module must expose `render_frame(t, duration, width, height, ctx) -> PIL.Image.Image` (optional `setup(width, height, duration, fps, ctx)`). Run the same QA loop: `python3 scripts/render_py.py --scene scene.py --aspect 16:9 --duration 30 --contact-sheet qa.jpg` -> inspect `qa.jpg` with `read_file` -> `python3 scripts/render_py.py --scene scene.py --aspect 16:9 --duration 30 --audio audio.wav --out final.mp4`.
- **Tier 2-4 Backends:** Render deterministic image sequences (or MP4) using the chosen engine CLI/MCP and mux `audio.wav` with FFmpeg.

## Step 4: Mandatory Anti-Slop Motion Gate (2D & 3D)

Before delivering any video or scene code, verify ALL items pass:

- **Zero 2D Slop Surfaces:** No `#0F172A` slate dark default, no blue/purple radial glow, no `backdrop-filter` glassmorphism, no soft floating `box-shadow`, no 40px tech background grid.
- **Zero 3D/DCC Slop (Tiers 3-4):** No default plastic glossy PBR, no aimless 360-degree camera orbit, no generic dark-void cyan/purple rim lights, no unmotivated bloom (`BloomIntensity = 0.0` default).
- **Zero Slop Copy, Layout & Motion:** Visual-first **3-Channel Separation** (`0-3` last-resort canvas keywords when VO+subtitles are active, zero `8+` word PPT text walls), zero AI buzzwords/emoji/em-dashes, no `opacity` fade-ups or cross-dissolves, no consecutive `LNN` layout or `TNN` transition repeats (`>= 30%` whitespace floor), motion starts within `0.25s`, no uniform PPT scene durations, **Script-Driven beats** (including rapid `0.5-1.2s` bursts, `>= 75%` reactive *Kick/Swap/Morph/Split/Absorb/Dive/Peel* instead of *appear-only stack*, `LNN` = keyframe snapshot not parking lot, Mute Test PASS, zero orphan props).
- **Recipe & Safe-Zone Discipline:** Max 3 visual ingredients; 60-30-10 color balance; text stays strictly inside format safe zones (`9:16` avoids bottom `360px` and right `150px`).
- **Zero Wireframe Minimalism (Long Video `> 90s`):** Never cheat preflight by outputting only thin `1px` outlined boxes, `[A] <-> [B]` flowcharts, identical per-act chrome, or a `90%` blank outro. Mix **2 - 3 asset channels** (`references/asset_sourcing.md`: archival photos, primary-source screenshots, graded illustrations, 2.5D depth, bold solid mass).
- **Pre-Render QA, User Preview & Evidence-Before-Claim:** `scripts/preflight_check.py --strict` exits `0`, `qa_sheet.jpg` passed `references/critic_rubric.md`, **User Preview Gate** honored (show `qa_sheet.jpg` + `Recipe` before full render by default, and always deliver `qa_sheet.jpg` alongside final MP4), report measured numbers (layouts, contrast, LUFS, `ffprobe` stats) instead of hollow `[x]` checkboxes.

## Examples & Showcase

- **Flagship Showcase Demos (Not Templates):** [examples/showcase/noslop_motion_promo_16x9.mp4](examples/showcase/noslop_motion_promo_16x9.mp4) (`16:9`) and [examples/showcase/noslop_motion_promo_9x16.mp4](examples/showcase/noslop_motion_promo_9x16.mp4) (`9:16`) are demonstration outputs cooked 100% from raw pantry ingredients.
- **No Template Reuse:** Never treat showcase videos as fixed templates; always cook a fresh recipe from the 13 shelves (use `examples/reference_engine.html`, `examples/cues_example.json`, `examples/vo_script_example.json`, `examples/vo_timestamps_example.json`, and `examples/motion_bible_example.json` only as technical harnesses).
