---
name: noslop-motion
description: Code-native anti-slop motion graphics and animation direction router for 2D and 3D explainers, vertical reels and shorts (9x16), widescreen videos (16x9), kinetic typography, HTML/SVG/Canvas previews, and Python Pillow/FFmpeg MP4 rendering.
---

# noslop-motion (Gemini Web Edition Router)

This file is an **index only**, NOT the rulebook. Every rule, catalog, formula, and failure trigger lives inside `references/` and `assets/boards/*.jpg` (all 279 visual plates consolidated into 34 labeled boards).

## Mandatory Reading Gate (STOP Before Designing or Coding)

Do **not** guess codes, limits, or rules from memory or from this summary. Before declaring a Recipe or writing scene code, **open and read** the required references for your task (and inspect the relevant boards in `assets/boards/`):

1. **Always required (every video):**
   - `references/160_art_styles.md` (+ inspect chosen boards `styles_board_01..18.jpg`)
   - `references/motion_and_transitions.md` (+ `assets/boards/motion_mg01_mg12.jpg`)
   - `references/pacing_and_story.md` and `references/visual_storytelling.md`
   - `references/framing_and_formats.md` (+ `assets/boards/layouts_l01_l16.jpg`)
   - `references/video_copywriting.md` and `references/asset_sourcing.md`
   - `references/critic_rubric.md` (read before reviewing `qa_sheet.jpg`)
2. **Open when applicable:** `references/50_master_artists.md`, `references/character_rigging.md`, `references/color_palettes.md`, `references/typography_pantry.md`, `references/lighting_and_atmosphere.md`, `references/surface_and_textures.md`, `references/depth_and_25d.md`, `references/cinematography_and_editing.md`, `references/explainer_primitives.md`, `references/svg_motif_bank.md`, `references/code_primitives.md`, `references/vo_directing.md`, `references/sound_architecture.md`, `references/captions_and_thumbnails.md`, `references/engine_adapters.md`, `references/motion_bible.md`.

Before writing code, declare both lines:
> `Read: [list exact references/*.md and assets/boards/*.jpg you actually opened]`
> `Recipe: Base [#XX] + Flavor [#YY] + Spice [#ZZ] | Master: [MNN] | Motion: [MGNN] | Layout: [LNN...] | Transitions: [TNN...] | Light/Tex: [LTNN/TXNN] | Backend: [Python-Pillow | HTML-Canvas | Three.js] | Format: [16:9/9:16/1:1] | Palette: [PNN/hex]`

## The 13-Shelf Pantry Index

| Shelf | Qty | Files | Open When |
|---|---|---|---|
| **1. Art Styles (160)** | `2-3` mix | `references/160_art_styles.md` + `assets/boards/` (`styles_board_01` to `18`) | 1 Base + 1 Flavor + optional Spice (`#56`/`#57` mix-only) |
| **2. Motion & Transitions** | `1` MG + `2-4` T | `references/motion_and_transitions.md` + `assets/boards/motion_mg01_mg12.jpg` | Lock 1 school, rotate 2-4 transitions, beat verbs, easing |
| **3. Pacing & Storytelling** | Required | `references/pacing_and_story.md`, `references/visual_storytelling.md`, `references/cinematography_and_editing.md` + `assets/boards/` | Structure, script-driven density, metaphors, shot scales |
| **4. Framing & Captions** | Rotate `LNN` | `references/framing_and_formats.md` + `assets/boards/layouts_l01_l16.jpg` + `references/captions_and_thumbnails.md` | No consecutive layout repeats; safe zones, captions, covers |
| **5. Explainers & Asset Sourcing** | As needed | `references/explainer_primitives.md`, `references/asset_sourcing.md` | Charts/diagrams; mixing coded, archival, screenshot, AI, B-roll |
| **6. Audio & VO Sync** | As needed | `references/vo_directing.md`, `references/sound_architecture.md`, `scripts/vo_assemble.py`, `scripts/audio_synth.py`, `examples/*` | VO, TTS/BGM mastering, ducking, SFX cues, SRT/VTT |
| **7. Typography** | `1` pair (`2`, max `3`) | `references/typography_pantry.md` | 1 Display + 1 Body/Tech pairing, type ratios |
| **8. Palettes, Lighting & Surface** | `1` P + `1` LT/sc + `1-2` TX | `references/color_palettes.md`, `references/lighting_and_atmosphere.md`, `references/surface_and_textures.md` + `assets/boards/` | Palette polarity, light per scene (`LT12` if flat), surface finish |
| **9. Video Copywriting** | Required | `references/video_copywriting.md` | What belongs on canvas vs VO vs subtitles |
| **10. SVG & Code Primitives** | As needed | `references/svg_motif_bank.md`, `references/code_primitives.md` | Deterministic geometric motifs and Canvas/JS algorithms |
| **11. Master Artists (50)** | `1` anchor | `references/50_master_artists.md` + `assets/boards/` (`masters_board_01` to `04`) | Compare up to 2, lock 1 master grammar |
| **12. Character Systems (56)** | `0` or `1` | `references/character_rigging.md` + `assets/boards/` (`characters_board_01` to `04`) | Only if story needs a character; lock 1 consistent rig |
| **13. Backends, 2.5D & Bible** | `1` backend | `references/engine_adapters.md`, `references/depth_and_25d.md` + `assets/boards/depth_stack_25d.jpg`, `references/motion_bible.md` | Python Pillow/HTML/3D/DCC, 2.5D depth stacks, series tokens |

## Execution & Mandatory QA Loop

- **Mode A (MP4 in Python Sandbox):** Write deterministic `scene.py` (`render_frame(t, duration, width, height, ctx) -> PIL.Image.Image`) and render with `scripts/render_py.py`.
- **Mode B (Interactive HTML Preview):** Write self-contained `scene.html` (`window.renderAt(t)`, see `examples/reference_engine.html`) and lint with `python3 scripts/preflight_check.py scene.html --strict`.
- **QA & User Preview Gate:** Render `qa_sheet.jpg` (`--contact-sheet qa_sheet.jpg`) -> audit strictly against `references/critic_rubric.md` -> fix weakest details -> show `qa_sheet.jpg` + `Read:` + `Recipe:` to user before final MP4 render (`scripts/audio_synth.py --cues cues.json --out audio.wav` -> `scripts/render_py.py --audio audio.wav --out video.mp4`).
