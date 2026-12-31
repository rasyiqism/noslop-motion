---
name: noslop-motion
description: Use when creating code-based or agent-driven motion graphics, 2D/3D explainer videos, vertical reels/shorts (9:16), kinetic typography, or headless animation pipelines (HTML/SVG/FFmpeg, Python/Pillow, Remotion, Motion Canvas, Manim, Three.js, Blender bpy/MCP, Godot, Unreal Engine MRQ/MCP).
---

# noslop-motion (Anti-Slop Motion Direction Router)

This file is an **index only**, NOT the rulebook. Every rule, catalog, formula, and failure trigger lives inside `references/` and `assets/`.

## Mandatory Reading Gate (STOP Before Designing or Coding)

Do **not** guess codes, limits, or rules from memory or from this summary. Before declaring a Recipe or writing scene code, **open and read** the required references for your task (and inspect the chosen JPG plates):

1. **Always required (every video):**
   - `references/160_art_styles.md` (+ inspect ONLY the 2-3 chosen JPGs in `assets/art_styles/`)
   - `references/motion_and_transitions.md` (+ chosen `mgNN` JPG in `assets/motion_styles/`)
   - `references/pacing_and_story.md` and `references/visual_storytelling.md`
   - `references/framing_and_formats.md` (+ chosen `lNN` JPGs in `assets/layouts/`)
   - `references/video_copywriting.md` and `references/asset_sourcing.md`
   - `references/critic_rubric.md` (read before reviewing `qa_sheet.jpg`)
2. **Open when applicable:** `references/50_master_artists.md`, `references/character_rigging.md`, `references/color_palettes.md`, `references/typography_pantry.md`, `references/lighting_and_atmosphere.md`, `references/surface_and_textures.md`, `references/depth_and_25d.md`, `references/cinematography_and_editing.md`, `references/explainer_primitives.md`, `references/svg_motif_bank.md`, `references/code_primitives.md`, `references/vo_directing.md`, `references/sound_architecture.md`, `references/captions_and_thumbnails.md`, `references/engine_adapters.md`, `references/motion_bible.md`.

Before writing code, declare both lines:
> `Read: [list exact references/*.md and JPGs you actually opened]`
> `Recipe: Base [#XX] + Flavor [#YY] + Spice [#ZZ] | Master: [MNN] | Motion: [MGNN] | Layout: [LNN...] | Transitions: [TNN...] | Light/Tex: [LTNN/TXNN] | Backend: [Tier/Engine] | Format: [16:9/9:16/1:1] | Palette: [PNN/hex]`

## The 13-Shelf Pantry Index

| Shelf | Files | Open When |
|---|---|---|
| **1. Art Styles (160)** | `references/160_art_styles.md` + `assets/art_styles/` | Picking visual base, flavor, and spice |
| **2. Motion & Transitions** | `references/motion_and_transitions.md` + `assets/motion_styles/` | Picking choreography, transitions, beat verbs, and easing |
| **3. Pacing & Storytelling** | `references/pacing_and_story.md`, `references/visual_storytelling.md`, `references/cinematography_and_editing.md` + `assets/camera/` + `assets/diagrams/` | Planning structure, script-driven density, metaphors, and shot scales |
| **4. Framing & Captions** | `references/framing_and_formats.md` + `assets/layouts/` + `references/captions_and_thumbnails.md` | Choosing layout keyframes, safe zones, captions, and cover/upload rules |
| **5. Explainers & Asset Sourcing** | `references/explainer_primitives.md`, `references/asset_sourcing.md` | Building charts/diagrams and mixing coded, archival, screenshot, AI, or B-roll assets |
| **6. Audio & VO Sync** | `references/vo_directing.md`, `references/sound_architecture.md`, `scripts/vo_assemble.py`, `scripts/audio_synth.py`, `examples/*` | Writing VO, mastering TTS/BGM, ducking, SFX cues, and SRT/VTT export |
| **7. Typography** | `references/typography_pantry.md` + `assets/fonts/fonts.css` | Choosing offline/system font pairings and type ratios |
| **8. Palettes, Lighting & Surface** | `references/color_palettes.md`, `references/lighting_and_atmosphere.md` + `assets/lighting/`, `references/surface_and_textures.md` + `assets/textures/` | Picking palette polarity, lighting setup, and tactile texture |
| **9. Video Copywriting** | `references/video_copywriting.md` | Deciding what belongs on canvas vs VO vs subtitles |
| **10. SVG & Code Primitives** | `references/svg_motif_bank.md`, `references/code_primitives.md` | Writing deterministic geometric motifs and Canvas/JS algorithms |
| **11. Master Artists (50)** | `references/50_master_artists.md` + `assets/art_styles/` (`m*.jpg`) | Adopting a master's composition/motion grammar |
| **12. Character Systems (56)** | `references/character_rigging.md` + `assets/characters/` | Adding a 2D, 2.5D, or 3D character pipeline |
| **13. Backends, 2.5D & Bible** | `references/engine_adapters.md`, `references/depth_and_25d.md` + `assets/diagrams/depth_stack_25d.jpg`, `references/motion_bible.md` | Targeting Remotion/Manim/3D/DCC, building 2.5D depth stacks, or series tokens |

## Execution & Mandatory QA Loop

1. **Build deterministically** on your chosen backend (`references/engine_adapters.md`; default Tier 1: `examples/reference_engine.html` -> `scripts/render.mjs`, or Chrome-less Python fallback `scripts/render_py.py`).
2. **Static preflight (Tier 1 HTML):** `python3 scripts/preflight_check.py scene.html --cues cues.json --duration 30 --strict` (must exit `0`).
3. **Contact-sheet + readability check:** `node scripts/render.mjs --html scene.html --aspect 16:9 --duration 30 --contact-sheet qa_sheet.jpg --read-check` (or `python3 scripts/render_py.py --scene scene.py --contact-sheet qa_sheet.jpg --read-check`).
4. **Blind Visual Critic (`references/critic_rubric.md`):** Run an independent review of `qa_sheet.jpg`, fix the weakest details, and repeat until `SHIP`.
5. **User Preview Gate:** Show the verified `qa_sheet.jpg` + `Read:` + `Recipe:` (+ VO draft / HTML preview) to the user for approval before burning TTS quota or full MP4 render (in direct-render mode, still attach `qa_sheet.jpg` with the final MP4).
6. **Audio + Full Render:** Run `scripts/vo_assemble.py` (optional) -> `scripts/audio_synth.py --cues cues.json [--vo vo_master.wav] --out audio.wav` -> full render with `--audio audio.wav` and report the Evidence-Before-Claim block from `references/critic_rubric.md`.

## Examples (Technical Harnesses Only)

Showcase outputs (`showcase/*.mp4`) and example files (`examples/*`) are demonstrations, never reusable templates. Cook every video fresh from the 13 shelves.
