---
name: noslop-motion
description: Use when creating code-based or agent-driven motion graphics, 2D/3D explainer videos, vertical reels/shorts (9:16), kinetic typography, or headless animation pipelines (HTML/SVG/FFmpeg, Python/Pillow, Remotion, Motion Canvas, Manim, Three.js, Blender bpy/MCP, Godot, Unreal Engine MRQ/MCP).
---

# noslop-motion (Anti-Slop Motion Direction Router)

This file is a **router only**, NOT the rulebook. `references/` holds **mandatory specifications** (kept under `references/` per the Agent Skills standard), **NOT optional reading**.

## Mandatory Specification Gate (Proof-of-Read Before Coding)

Do **not** guess codes, limits, or rules from memory. Before declaring a Recipe or writing scene code, **open and read** the mandatory specs and inspect the chosen JPG plates:

1. **Always required (every video):**
   - `references/160_art_styles.md` (+ inspect ONLY the 2-3 chosen JPGs in `assets/art_styles/`)
   - `references/50_master_artists.md` (compare up to 2 JPGs in `assets/art_styles/m*.jpg`, lock 1 anchor)
   - `references/motion_and_transitions.md` (+ chosen `mgNN` JPG in `assets/motion_styles/`)
   - `references/framing_and_formats.md` (+ rotated `lNN` camera diagrams in `references/staging/`)
   - `references/color_palettes.md`, `references/typography_pantry.md`, `references/lighting_and_atmosphere.md`, `references/surface_and_textures.md`
   - `references/pacing_and_story.md`, `references/visual_storytelling.md`, `references/cinematography_and_editing.md`, `references/video_copywriting.md`, `references/asset_sourcing.md`
   - `references/critic_rubric.md` (read before reviewing `qa_sheet.jpg`)
2. **IF/THEN mandatory specs:** Read `character_rigging.md` IF characters are used; read `depth_and_25d.md`, `cinematography_and_editing.md`, `explainer_primitives.md`, `svg_motif_bank.md`, `code_primitives.md`, `vo_directing.md`, `sound_architecture.md`, `captions_and_thumbnails.md`, `engine_adapters.md`, or `motion_bible.md` IF your task uses them.

Before writing code, output ALL THREE lines (a bare filename list without exact values fails the gate):
> `Receipt: [cite 1 exact value per opened spec: e.g. MGNN easing curve | PNN hexes | LNN ratio | TXNN blend/opacity | LTNN contrast]`
> `Recipe: Base [#XX] + Flavor [#YY] + Spice [#ZZ] | Master: [MNN] | Motion: [MGNN] | Staging: [LNN...] | Transitions: [TNN...] | Light/Tex: [LTNN/TXNN] | Backend: [Tier/Engine] | Format: [16:9/9:16/1:1] | Palette: [PNN/hex]`
> `Assets: [list sourced photos/screenshots/AI plates/charts OR explicit pure-code justification if <=60s]`

## The 13-Shelf Pantry Index

| Shelf | Qty | Mandatory Specs (`references/`) | Trigger (MUST READ) |
|---|---|---|---|
| **1. Art Styles (160)** | `2-3` mix | `references/160_art_styles.md` + `assets/art_styles/` | 1 Base + 1 Flavor + optional Spice (`#56`/`#57` mix-only) |
| **2. Motion & Transitions** | `1` MG + `2-4` T | `references/motion_and_transitions.md` + `assets/motion_styles/` | Lock 1 school, rotate 2-4 transitions, beat verbs, easing |
| **3. Pacing & Storytelling** | Required | `references/pacing_and_story.md`, `references/visual_storytelling.md`, `references/cinematography_and_editing.md` + `references/diagrams/` | Structure, script-driven density, metaphors, shot scales |
| **4. Staging & Captions** | Rotate `LNN` | `references/framing_and_formats.md` + `references/staging/` + `references/captions_and_thumbnails.md` | Rotated camera-stage grammar (NOT recipe asset / page template), no repeats; safe zones, covers |
| **5. Explainers & Asset Sourcing** | As needed | `references/explainer_primitives.md`, `references/asset_sourcing.md` | Charts/diagrams; mixing coded, archival, screenshot, AI, B-roll |
| **6. Audio & VO Sync** | As needed | `references/vo_directing.md`, `references/sound_architecture.md`, `scripts/vo_assemble.py`, `scripts/audio_synth.py`, `examples/*` | VO, TTS/BGM mastering, ducking, SFX cues, SRT/VTT |
| **7. Typography** | `1` pair (`2`, max `3`) | `references/typography_pantry.md` + `assets/fonts/fonts.css` | 1 Display + 1 Body/Tech OFL pairing, type ratios |
| **8. Palettes, Lighting & Surface** | `1` P + `1` LT/act + `1-2` TX | `references/color_palettes.md`, `references/lighting_and_atmosphere.md` + `assets/lighting/`, `references/surface_and_textures.md` + `assets/textures/` | Palette polarity, 1 locked light per video/act (`LT12` if flat; NOT rotated per beat), surface finish |
| **9. Video Copywriting** | Required | `references/video_copywriting.md` | What belongs on canvas vs VO vs subtitles |
| **10. SVG & Code Primitives** | As needed | `references/svg_motif_bank.md`, `references/code_primitives.md` | Deterministic geometric motifs and Canvas/JS algorithms |
| **11. Master Artists (50)** | `1` anchor | `references/50_master_artists.md` + `assets/art_styles/` (`m*.jpg`) | Compare up to 2, lock 1 master grammar |
| **12. Character Systems (56)** | `0` or `1` | `references/character_rigging.md` + `assets/characters/` | Only if story needs a character; lock 1 consistent rig |
| **13. Backends, 2.5D & Bible** | `1` backend | `references/engine_adapters.md`, `references/depth_and_25d.md` + `references/diagrams/depth_stack_25d.jpg`, `references/motion_bible.md` | Remotion/Manim/3D/DCC, 2.5D depth stacks, series tokens |

## Execution & Mandatory QA Loop (All Backends)

1. **Build deterministically** on your chosen backend (`references/engine_adapters.md`: Tier 1 HTML/SVG/Three.js `window.renderAt(t)` -> `scripts/render.mjs`, Python fallback `scripts/render_py.py`, OR native Tier 2-4 `Remotion`, `Motion Canvas`, `Manim`, `R3F`, `Blender`, `Godot`, `Unreal`).
2. **Static preflight / Gate:** For HTML scenes (incl. standalone Three.js `scene.html`), stamp `data-styles`, `data-master`, `data-motion`, `data-light`, `data-tex`, `data-palette` on `<html>` (or `#stage`) and pass `python3 scripts/preflight_check.py scene.html --cues cues.json --duration 30 --strict --require-recipe`. For non-HTML backends (Remotion/Manim/Blender/Godot/Unreal), skip HTML preflight and enforce the **Anti-Slop Gate** in `references/engine_adapters.md` (+ record recipe tokens in your project header/config).
3. **Adaptive Filmstrip (`qa_sheet.jpg`, multi-sheet if `>180s`):** On Tier 1/Python, run `node scripts/render.mjs --html scene.html --aspect 16:9 --duration 30 --contact-sheet qa_sheet.jpg --frames auto --segment-sec auto --read-check` (or `python3 scripts/render_py.py --scene scene.py --contact-sheet qa_sheet.jpg --frames auto --segment-sec auto --freeze-check --text-audit --asset-audit --chrome-check`). Videos `>180s` auto-split into `~120s` sheets (`qa_sheet_p1.jpg .. pK.jpg`) with `w=<N>` word counts per tile so every act stays dense and legible. On Tier 2-4, export stills or a draft MP4 and tile `9-24` frames per `~120s` segment with FFmpeg (`references/engine_adapters.md`). Treat tiles as a continuous timeline filmstrip, NOT poster slides.
4. **Blind Visual Critic (`references/critic_rubric.md`):** Universal across all engines. Run an independent review of `qa_sheet.jpg`, fix the weakest details, and repeat until `SHIP`.
5. **User Preview Gate:** Universal across all engines. Show verified `qa_sheet.jpg` + `Receipt:` + `Recipe:` + `Assets:` (+ VO draft / preview) before burning TTS quota or full render (in direct-render mode, still attach `qa_sheet.jpg` with the final MP4).
6. **Audio + Full Render:** Run `scripts/vo_assemble.py` (optional) -> `scripts/audio_synth.py --cues cues.json [--vo vo_master.wav] --out audio.wav` -> render natively (or via `--audio audio.wav` / FFmpeg mux / Remotion `<Audio />`) and report the Evidence-Before-Claim block from `references/critic_rubric.md`.

## Hard Bans Checklist (Any Hit = FAIL)

- [ ] **No Neon / Glass Slop:** Never default to `#0F172A`, purple/cyan glow, or frosted SaaS cards; never use `#56`/`#57` solo.
- [ ] **No PPT Text Wall:** Zero paragraphs, bullets, or `8+` word sub-lines duplicating subtitles (`0-3` keywords; `<=10` words / `<=4` per beat).
- [ ] **No Entrance-Then-Freeze / Slow Motion-In:** Enter `0.08-0.30s` / exit `0.06-0.16s` (`easeInExpo`), `40-120ms` overlap, contact reaction; sustain secondary action (`--freeze-check`).
- [ ] **No Sticker-Box / Ribbon-Stack / Slide-Master Chrome:** No 3 identical cards, SmartArt, stacked slanted badge bullets, or persistent header/grid/progress bars (`--chrome-check`); jump shot scales (`L01-L36`).
- [ ] **No Uniform Slide Cadence:** Never equal durations (`5s/5s/5s`), repeated consecutive `LNN`/`TNN`, or 1 paragraph parked on 1 static screen.
- [ ] **No Single-Sheet Long QA:** Videos `>180s` must audit all `qa_sheet_p1..pK.jpg` (`--segment-sec auto`) + `--freeze-check`.
- [ ] **No 100% Rectangle+Text Long Videos (`>60s`):** Source real screenshots, photos, archival clippings, or generated plates (`asset_sourcing.md`); declare in `Assets:` and pass `--text-audit --asset-audit`.
- [ ] **No Skipped Specs / Self-Pass:** Never guess codes; output `Receipt:` + `Recipe:` + `Assets:`, pass Blind Critic (`critic_rubric.md`), and show preview before full render.

## Examples (Technical Harnesses Only)

Showcase outputs (`showcase/*.mp4`) and example files (`examples/*`) are demonstrations, never reusable templates. Cook every video fresh from the 13 shelves.
