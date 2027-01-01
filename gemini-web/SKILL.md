---
name: noslop-motion
description: Code-native anti-slop motion graphics and animation direction router for 2D and 3D explainers, vertical reels and shorts (9x16), widescreen videos (16x9), kinetic typography, HTML/SVG/Canvas previews, and Python Pillow/FFmpeg MP4 rendering.
---

# noslop-motion (Gemini Web Edition Router)

This file is a **router only**, NOT the rulebook. `references/` holds **mandatory specifications** (kept under `references/` per the Agent Skills standard), **NOT optional reading**; all 323 visual plates are consolidated into 37 labeled boards under `assets/boards/*.jpg`.

## Mandatory Specification Gate (Proof-of-Read Before Coding)

Do **not** guess codes, limits, or rules from memory. Before declaring a Recipe or writing scene code, **open and read** the mandatory specs and inspect the relevant boards in `assets/boards/`:

1. **Always required (every video):**
   - `references/160_art_styles.md` (+ inspect chosen boards `styles_board_01..18.jpg`)
   - `references/50_master_artists.md` (+ inspect chosen board in `masters_board_01..04.jpg`, lock 1 anchor)
   - `references/motion_and_transitions.md` (+ `assets/boards/motion_mg01_mg12.jpg` / `motion_mg13_mg24.jpg`)
   - `references/framing_and_formats.md` (+ `assets/boards/staging_l01_l18.jpg` / `staging_l19_l36.jpg`)
   - `references/color_palettes.md`, `references/typography_pantry.md`, `references/lighting_and_atmosphere.md`, `references/surface_and_textures.md`
   - `references/pacing_and_story.md`, `references/visual_storytelling.md`, `references/cinematography_and_editing.md`, `references/video_copywriting.md`, `references/asset_sourcing.md`
   - `references/critic_rubric.md` (read before reviewing `qa_sheet.jpg`)
2. **IF/THEN mandatory specs:** Read `character_rigging.md` IF characters are used; read `depth_and_25d.md`, `cinematography_and_editing.md`, `explainer_primitives.md`, `svg_motif_bank.md`, `code_primitives.md`, `vo_directing.md`, `sound_architecture.md`, `captions_and_thumbnails.md`, `engine_adapters.md`, or `motion_bible.md` IF your task uses them.

Before writing code, output ALL THREE lines (a bare filename list without exact values fails the gate):
> `Receipt: [cite 1 exact value per opened spec: e.g. MGNN easing curve | PNN hexes | LNN ratio | TXNN blend/opacity | LTNN contrast]`
> `Recipe: Base [#XX] + Flavor [#YY] + Spice [#ZZ] | Master: [MNN] | Motion: [MGNN] | Staging: [LNN...] | Transitions: [TNN...] | Light/Tex: [LTNN/TXNN] | Backend: [Python-Pillow | HTML-Canvas | Three.js] | Format: [16:9/9:16/1:1] | Palette: [PNN/hex]`
> `Assets: [list sourced photos/screenshots/AI plates/charts OR explicit pure-code justification if <=60s]`

## The 13-Shelf Pantry Index

| Shelf | Qty | Mandatory Specs (`references/`) | Trigger (MUST READ) |
|---|---|---|---|
| **1. Art Styles (160)** | `2-3` mix | `references/160_art_styles.md` + `assets/boards/` (`styles_board_01` to `18`) | 1 Base + 1 Flavor + optional Spice (`#56`/`#57` mix-only) |
| **2. Motion & Transitions** | `1` MG + `2-4` T | `references/motion_and_transitions.md` + `assets/boards/motion_mg01_mg12.jpg` / `motion_mg13_mg24.jpg` | Lock 1 school, rotate 2-4 transitions, beat verbs, easing |
| **3. Pacing & Storytelling** | Required | `references/pacing_and_story.md`, `references/visual_storytelling.md`, `references/cinematography_and_editing.md` + `assets/boards/` | Structure, script-driven density, metaphors, shot scales |
| **4. Staging & Captions** | Rotate `LNN` | `references/framing_and_formats.md` + `assets/boards/staging_l01_l18.jpg` / `staging_l19_l36.jpg` + `references/captions_and_thumbnails.md` | Rotated camera-stage grammar (NOT recipe asset / page template), no repeats; safe zones, covers |
| **5. Explainers & Asset Sourcing** | As needed | `references/explainer_primitives.md`, `references/asset_sourcing.md` | Charts/diagrams; mixing coded, archival, screenshot, AI, B-roll |
| **6. Audio & VO Sync** | As needed | `references/vo_directing.md`, `references/sound_architecture.md`, `scripts/vo_assemble.py`, `scripts/audio_synth.py`, `examples/*` | VO, TTS/BGM mastering, ducking, SFX cues, SRT/VTT |
| **7. Typography** | `1` pair (`2`, max `3`) | `references/typography_pantry.md` | 1 Display + 1 Body/Tech pairing, type ratios |
| **8. Palettes, Lighting & Surface** | `1` P + `1` LT/act + `1-2` TX | `references/color_palettes.md`, `references/lighting_and_atmosphere.md`, `references/surface_and_textures.md` + `assets/boards/` | Palette polarity, 1 locked light per video/act (`LT12` if flat; NOT rotated per beat), surface finish |
| **9. Video Copywriting** | Required | `references/video_copywriting.md` | What belongs on canvas vs VO vs subtitles |
| **10. SVG & Code Primitives** | As needed | `references/svg_motif_bank.md`, `references/code_primitives.md` | Deterministic geometric motifs and Canvas/JS algorithms |
| **11. Master Artists (50)** | `1` anchor | `references/50_master_artists.md` + `assets/boards/` (`masters_board_01` to `04`) | Compare up to 2, lock 1 master grammar |
| **12. Character Systems (56)** | `0` or `1` | `references/character_rigging.md` + `assets/boards/` (`characters_board_01` to `04`) | Only if story needs a character; lock 1 consistent rig |
| **13. Backends, 2.5D & Bible** | `1` backend | `references/engine_adapters.md`, `references/depth_and_25d.md` + `assets/boards/depth_stack_25d.jpg`, `references/motion_bible.md` | Python Pillow/HTML/3D/DCC, 2.5D depth stacks, series tokens |

## Execution & Mandatory QA Loop (All Backends)

- **Mode A (HTML / Canvas / Standalone Three.js with Headless Chrome):** In Gemini Web Task mode (or local Node + Chrome), stamp `data-styles`, `data-master`, `data-motion`, `data-light`, `data-tex`, `data-palette` on `<html>` (`window.renderAt(t)`, see `examples/reference_engine.html`), lint with `python3 scripts/preflight_check.py scene.html --strict --require-recipe`, copy the bundled `.txt` carrier (`cp scripts/render_mjs.txt /tmp/render.mjs`, since Gemini Web blocks `.mjs` upload), and render via `node /tmp/render.mjs --html scene.html --contact-sheet qa_sheet.jpg --frames auto --segment-sec auto --read-check`.
- **Mode B (Chrome-less Python Sandbox Fallback):** Write deterministic `scene.py` (`render_frame(t, duration, width, height, ctx) -> PIL.Image.Image`) and render with `python3 scripts/render_py.py --scene scene.py --contact-sheet qa_sheet.jpg --frames auto --segment-sec auto --freeze-check --text-audit --asset-audit --chrome-check`.
- **Mode C (Remotion / R3F / Manim / Blender / Godot / Unreal):** Skip HTML preflight; enforce the **Anti-Slop Gate** in `references/engine_adapters.md`, record recipe tokens in project config/header, and build `qa_sheet.jpg` (`9-24` tiles) from draft MP4/stills via FFmpeg (`references/engine_adapters.md`).
- **QA & User Preview Gate (All Modes):** Render adaptive filmstrip `qa_sheet.jpg` (videos `>180s` auto-split via `--segment-sec auto` into `qa_sheet_p1.jpg .. pK.jpg` with `w=<N>` word counts per tile; NOT poster slides) -> audit ALL sheets strictly against `references/critic_rubric.md` -> fix weakest details -> show all sheets + `Receipt:` + `Recipe:` + `Assets:` to user before final render (`scripts/audio_synth.py --cues cues.json --out audio.wav` -> mux natively or via FFmpeg).

## Hard Bans Checklist (Any Hit = FAIL)

- [ ] **No Neon / Glass Slop:** Never default to `#0F172A`, purple/cyan glow, or frosted SaaS cards; never use `#56`/`#57` solo.
- [ ] **No PPT Text Wall:** Zero paragraphs, bullets, or `8+` word sub-lines duplicating subtitles (`0-3` keywords; `<=10` words / `<=4` per beat).
- [ ] **No Entrance-Then-Freeze / Slow Motion-In:** Enter `0.08-0.30s` / exit `0.06-0.16s` (`easeInExpo`), `40-120ms` overlap, contact reaction; sustain secondary action (`--freeze-check`).
- [ ] **No Sticker-Box / Ribbon-Stack / Slide-Master Chrome:** No 3 identical cards, SmartArt, stacked slanted badge bullets, or persistent header/grid/progress bars (`--chrome-check`); jump shot scales (`L01-L36`).
- [ ] **No Uniform Slide Cadence:** Never equal durations (`5s/5s/5s`), repeated consecutive `LNN`/`TNN`, or 1 paragraph parked on 1 static screen.
- [ ] **No Single-Sheet Long QA:** Videos `>180s` must audit all `qa_sheet_p1..pK.jpg` (`--segment-sec auto`) + `--freeze-check`.
- [ ] **No 100% Rectangle+Text Long Videos (`>60s`):** Source real screenshots, photos, archival clippings, or generated plates (`asset_sourcing.md`); declare in `Assets:` and pass `--text-audit --asset-audit`.
- [ ] **No Skipped Specs / Self-Pass:** Never guess codes; output `Receipt:` + `Recipe:` + `Assets:`, pass Blind Critic (`critic_rubric.md`), and show preview before full render.
