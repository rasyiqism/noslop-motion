---
name: noslop-motion
description: Code-native anti-slop motion graphics and animation cooking engine for 2D and 3D explainers, vertical reels and shorts (9x16), widescreen videos (16x9), kinetic typography, interactive HTML/SVG/Canvas previews, and Python Pillow/FFmpeg MP4 rendering without generic dark-glow, glassmorphism, or fade-up templates.
---

# Anti-Slop Motion Direction & Cooking Engine (Gemini Web & Python Sandbox Edition)

## Overview

A portable, engine-agnostic **art direction & cooking engine** packaged specifically for **Gemini Web (`gemini.google.com`)** and Chrome-less Python sandboxes. Its **13-shelf pantry** contains all 160 visual art styles, 50 master artists, 56 character systems, 12 motion choreography schools, 16 layout blueprints, 16 transitions, 12 intra-scene keyword beats, 5-plane 2.5D depth stack, 12 lighting setups, 12 surface finishes, and 279 verified visual plates consolidated into **34 crisp contact-sheet boards (`assets/boards/*.jpg`)**.

**Core principle:** Typography, silhouette, and geometry are the structure; surfaces are physical or hard-edged; pacing breathes (`Fast-Fast-Hold`); and motion is mechanical or stepped (never floating glass cards, plastic PBR sheen, aimless 360 orbits, or `opacity` fade-ups).

## The 13-Shelf Ingredient Pantry (Load Only What You Need)

| Shelf | File | What You Pick From It |
|---|---|---|
| **1. Visual Art Styles (160)** | `references/160_art_styles.md` + `assets/boards/` | 1 Structural Base + 1 Surface Flavor + 1 Motion Spice (max 3 across all 160 styles; `#56`/`#57` are `MIX-ONLY`, never used solo); 18 labeled style boards (`styles_board_01..18.jpg`) |
| **2. Motion & Transitions** | `references/motion_and_transitions.md` + `assets/boards/motion_mg01_mg12.jpg` | **12 Motion Choreography Schools (`MG01 - MG12`)**, physics (`easeOutExpo`, `hardSnap`, `12fps`), **16 transitions (`T01 - T16`)** (Heavy vs Light split) + **12 intra-scene keyword beats (`B01 - B12`)** + Anti-Monotony Rotation Rule, 2D `#camera` grammar |
| **3. Pacing, Editing & Story** | `references/pacing_and_story.md` + `references/visual_storytelling.md` + `references/cinematography_and_editing.md` + `assets/boards/camera_shot_scales.jpg` + `assets/boards/density_curve_film_ppt_mg.jpg` + `assets/boards/visual_metaphor_map.jpg` | `Fast-Fast-Hold` rhythm, **3-Tier Motion Hierarchy** (Not Film, Not PPT), Density Budgets, Keyword-to-Beat decomposition, Mute Test, 6 Shot Scales (`ECU - EWS`), Rule of 6 |
| **4. Framing, Captions & Cover** | `references/framing_and_formats.md` + `assets/boards/layouts_l01_l16.jpg` + `references/captions_and_thumbnails.md` | **16 Anti-Slop Layout Blueprints (`L01 - L16`)**, Anti-Slop Layout Gate (`No-Repeat`, `>= 30%` whitespace), safe zones (`16:9` / `9:16` / `1:1`), editorial captions & `160px` thumbnail anatomy |
| **5. Explainer Primitives & Asset Sourcing** | `references/explainer_primitives.md` + `references/asset_sourcing.md` | Stepped charts, timelines, node-flow diagrams, before/after wipes, highlighters + **5-Channel Asset Sourcing Matrix** (Coded / AI-Gen / Archival / Screenshots / B-Roll) |
| **6. Audio, Sound & VO Sync** | `references/vo_directing.md` + `references/sound_architecture.md` + `scripts/vo_assemble.py` + `scripts/audio_synth.py` + `examples/vo_script_example.json` + `examples/cues_example.json` | Studio VO pacing (`2.2-2.8 wps`), BPM-to-mood arc, 3-layer SFX, `--check-script` linter, per-act EBU R128 (`-16 LUFS`) WAV assembly, 9 procedural SFX, `--vo` auto-ducking |
| **7. Typography Pantry** | `references/typography_pantry.md` | Resilient Linux/system + editorial font stacks, tight display leading (`0.88-0.95`) and negative tracking (`-0.04em`), automatic system TrueType loader in `scripts/render_py.py` |
| **8. Lighting, Surfaces & Palettes** | `references/color_palettes.md` + `references/lighting_and_atmosphere.md` + `references/surface_and_textures.md` + `assets/boards/lighting_lt01_lt12.jpg` + `assets/boards/textures_tx01_tx12.jpg` | 14 WCAG AA palettes (`P01-P14`, 60-30-10), **12 Lighting Setups (`LT01-LT12`)**, **12 Surface/Texture Recipes (`TX01-TX12`)** |
| **9. Video Copywriting** | `references/video_copywriting.md` | **3-Channel Separation Rule** (Visual 80-90% / Canvas `0-3` last-resort keywords / Subtitles carry full sentence), zero double-reading, zero AI buzzwords/emoji/em-dashes |
| **10. SVG & Code Primitives** | `references/svg_motif_bank.md` + `references/code_primitives.md` | Sharp geometric SVG motifs + 10 deterministic algorithms (plotter flow, Op Art, Girih, Bayer dither, ASCII, Risograph, Molnar grid, Tufte sparkline) |
| **11. Master Artists (50)** | `references/50_master_artists.md` + `assets/boards/` | 50 legendary motion directors, graphic designers & visual masters (`masters_board_01..04.jpg` + text recipes) |
| **12. Character Systems (56)** | `references/character_rigging.md` + `assets/boards/` | 22 code-native 2D rigs (`C01-C22`) + 10 3D/DCC archetypes (`C23-C32`) + 8 master styles (`C33-C40`) + 16 game/streaming/hybrid pipelines (`C41-C56`) (`characters_board_01..04.jpg`) |
| **13. Engine Adapters, 2.5D & Motion Bible** | `references/engine_adapters.md` + `references/depth_and_25d.md` + `assets/boards/depth_stack_25d.jpg` + `references/motion_bible.md` + `examples/motion_bible_example.json` | Backend playbooks across HTML/Canvas, Python Pillow (`scripts/render_py.py`), Remotion, Manim, Three.js, Babylon.js, Blender, Unreal, Godot 4, **5-Plane 2.5D Depth Stack**, + series `motion_bible.json` tokens |

## Step 1: Cook a Fresh Recipe (Before Writing Code)

Never reuse a canned template. Cook every video fresh from the 13 shelves:
1. Pick **1 Structural Base + 1 Surface Flavor + 1 Optional Motion Spice** (max 3 across `160_art_styles.md`; `#56` and `#57` are `MIX-ONLY` and must be cross-mixed with tactile/editorial styles while stripping `#0F172A`/glass blur). Inspect only the 1-3 relevant boards in `assets/boards/`.
2. Pick **1 Master (`M01-M50`)**, **1 Motion School (`MG01-MG12`)**, alternating **Layouts (`L01-L16`, zero consecutive repeats)**, rotating **Transitions (`T01-T16`)**, **1 Palette (`P01-P14`, 60-30-10)**, **1 Lighting/Texture pair (`LTNN/TXNN`)**, and an optional **Character (`C01-C56`)**.
3. Declare your 1-line recipe before coding:
   > `Recipe: Base [#XX] + Flavor [#YY] + Spice [#ZZ] | Master: [MNN] | Motion: [MGNN] | Layout: [LNN/LNN...] | Transitions: [TNN/TNN...] | Light/Tex: [LTNN/TXNN] | Backend: [Python-Pillow | HTML-Canvas | Three.js | Remotion | Blender] | Format: 16:9/9:16/1:1 | Palette: [PNN/hex].`

## Step 2: Execute in Gemini Web (Two Native Modes)

- **Mode A: Direct MP4 Video Export in Gemini Web Python Sandbox (`scripts/render_py.py`):**
  Write a deterministic `scene.py` module exposing `render_frame(t, duration, width, height, ctx) -> PIL.Image.Image` (import `load_fonts`, `ease_out_expo`, `ease_out_back`, `stepped_t`, `make_grain_tile`, `apply_grain`, `draw_text_fit` from `scripts/render_py.py`).
- **Mode B: Interactive Live Preview Artifact (`HTML + SVG + Canvas` or `Three.js`):**
  Author a single self-contained `scene.html` (see `examples/reference_engine.html`) with deterministic `window.renderAt(t)`, interactive Play/Scrub controls, pre-baked 256x256 canvas grain tile (never `<feTurbulence>`), and lint it with `python3 scripts/preflight_check.py scene.html --strict`.

## Step 3: Mandatory Pre-Render QA, User Preview Gate & Render Loop

Never render a full MP4 blind and never ship a silent video. Follow all 5 steps:

```bash
# 1. Fast 9-frame contact-sheet preview (< 2s; match --aspect 16:9, 9:16, or 1:1)
python3 scripts/render_py.py --scene scene.py --aspect 16:9 --duration 30 --contact-sheet qa_sheet.jpg
# (If authoring HTML/SVG/Canvas instead, run: python3 scripts/preflight_check.py scene.html --strict)

# 2. Visual Critic Self-Audit (references/critic_rubric.md): inspect qa_sheet.jpg, fix the 2 weakest details (clipping, overlap, 9:16 safe zones, contrast), and re-render qa_sheet.jpg

# 3. MANDATORY USER PREVIEW GATE: show verified qa_sheet.jpg + 1-line Recipe (+ VO draft or interactive HTML preview) to the user for approval BEFORE full MP4 render (in direct-render mode, still deliver qa_sheet.jpg alongside the final MP4)

# 4. Synthesize synced 48kHz stereo WAV (optional: lint & assemble VO via scripts/vo_assemble.py first)
python3 scripts/audio_synth.py --cues cues.json --out audio.wav

# 5. Render final H.264 MP4 (+ muxed AAC stereo audio)
python3 scripts/render_py.py --scene scene.py --aspect 16:9 --duration 30 --fps 24 --audio audio.wav --out video.mp4
```

## Step 4: Mandatory Anti-Slop Motion Gate (2D & 3D)

- **Zero 2D Slop Surfaces:** No `#0F172A` slate default, no blue/purple radial glow, no `backdrop-filter` glassmorphism, no soft floating `box-shadow`, no 40px tech background grid.
- **Zero 3D/DCC Slop:** No default glossy plastic PBR, no aimless 360 camera orbit, no dark-void cyan/purple rim lights, `BloomIntensity = 0.0` default.
- **Zero Slop Copy, Layout & Motion:** Max 4-7 words per headline, zero AI buzzwords/emoji/em-dashes, no `opacity` fade-ups or cross-dissolves, no consecutive `LNN` layout or `TNN` transition repeats (`>= 30%` whitespace floor), motion starts within `0.25s`.
- **Safe-Zone & Evidence Discipline:** Respect `9:16` dead zones (clear top `220px`, bottom `360px`, right `150px`), honor the **User Preview Gate**, and report measured delivery numbers (`Recipe`, layout sequence, audio specs, resolution/duration) instead of hollow `[x]` checkboxes.
