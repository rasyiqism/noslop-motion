# noslop-motion

Code-native, engine-agnostic anti-slop motion graphics skill for AI coding agents. Zero canned presets: 281 raw visual, master, character, choreography, 2.5D, sourcing, and narrative-density ingredients.

## Flagship Showcase

Both 32-second Full HD promo videos below were cooked 100% from raw pantry ingredients in this repository, paired with Indonesian Gemini TTS narration and auto-ducked procedural SFX from `scripts/audio_synth.py`. They are demonstration outputs rather than fixed templates.

| Widescreen (`16:9`, `1920x1080`, 24fps, 32s) | Vertical Shorts (`9:16`, `1080x1920`, 24fps, 32s) |
| :---: | :---: |
| [![noslop-motion 16:9 promo preview](showcase/promo_16x9_preview.gif)](https://youtu.be/DZ2tmOcLxhw) | [![noslop-motion 9:16 promo preview](showcase/promo_9x16_preview.gif)](https://youtube.com/shorts/9Hv6TdThTyk) |
| [Watch on YouTube](https://youtu.be/DZ2tmOcLxhw) \| [Download MP4](showcase/noslop_motion_promo_16x9.mp4) | [Watch on YouTube Shorts](https://youtube.com/shorts/9Hv6TdThTyk) \| [Download MP4](showcase/noslop_motion_promo_9x16.mp4) |

## Philosophy: Cooking Engine, Not Templates

Most agent-generated motion graphics fail because **AI slop is not just neon dark-glow**; a gorgeous-looking PowerPoint deck turned into video is still slop. `noslop-motion` explicitly guards against all **5 faces of AI motion slop**:

| Slop Category | DON'T (AI Slop) | DO (Studio Motion Graphics) | Where Enforced |
|---|---|---|---|
| **1. Surface Slop** | `#0F172A` dark slate, blue/purple radial glow, glassmorphism, glossy plastic PBR, unmotivated bloom | Tactile print/matte grounds, hard offset shadows, `60-30-10` WCAG AA palettes, purposeful raking light (`LT01-LT12`) | `color_palettes.md`, `lighting_and_atmosphere.md`, `surface_and_textures.md`, `preflight_check.py` |
| **2. PPT-as-Video Slop** | Slide-page flipping, uniform `5/5/5` cadence, rectangular sticker boxes, `Entrance-Then-Freeze` dead holds, appear-only stacking, flat 2D planes | One living canvas: continuous shots (`0` freezes `>= 2.0s`), `>= 75%` reactive beats (`Kick/Swap/Morph/Split/Dive/Peel`), secondary action, 2.5D parallax, full-bleed/cutout/overlap framing | `motion_and_transitions.md`, `framing_and_formats.md`, `depth_and_25d.md`, `render_py.py --freeze-check` |
| **3. Wireframe Minimalism Slop** | Bare `1px` outlined boxes, `[A] <-> [B]` flowcharts, identical per-act chrome, zero archival/real media on `> 90s` videos, `90%` blank outros | Bold solid mass, real data axes/units, `2-3` mixed asset channels on `> 90s` videos (archival photos, screenshots, illustrations), decisive outro lockup | `asset_sourcing.md`, `critic_rubric.md` |
| **4. Storytelling & Metaphor Slop** | Literal stock clichés (lightbulb, rocket, padlock, glowing brain, magnifying glass), orphan props, fake retyped paper/news boxes, failing Mute Test | Medium-native metaphors, real cropped primary-source screenshots logged in per-project `FACTS.md` (template: [examples/FACTS_example.md](examples/FACTS_example.md)) + `B02` highlighter sweep, every prop earns its place, Mute Test PASS | `visual_storytelling.md`, `asset_sourcing.md`, `critic_rubric.md` |
| **5. Copy & Audio Slop** | `8+` word canvas text walls duplicating subtitles, AI buzzwords, em dashes, invented stats, robotic TTS with flat gaps, uncarved BGM masking VO | 3-Channel Separation (Visual `80-90%`, Canvas `0-3` keywords, Subtitles carry full sentence), `-14 LUFS / -1.0 dBTP`, carved vocal pocket, `-45..-50 dB` room tone | `video_copywriting.md`, `vo_directing.md`, `sound_architecture.md`, `vo_assemble.py`, `preflight_check.py` |

`noslop-motion` ships zero canned scene presets. Before writing a line of animation code, the agent reads the required `references/*.md` files and cooks a fresh recipe from raw pantry ingredients:

```text
Recipe: Base [#XX] + Flavor [#YY] + Spice [#ZZ] | Master: [MNN] | Motion: [MGNN] | Layout: [LNN/LNN...] | Transitions: [TNN/TNN...] | Backend: [Tier/Engine] | Format: 16:9/9:16/1:1 | Palette: [name/hex]
```

- **2-3 Ingredient Mixing Law:** Pick 1 Structural Base, 1 Surface Flavor, and at most 1 Optional Motion Spice across all 160 styles in `references/160_art_styles.md` (maximum 3 visual styles; `#56` and `#57` are `MIX-ONLY` raw ingredients, never used solo with default SaaS surfaces). Open only those 2-3 individual JPG references instead of scanning the entire catalog. Combine them with 1 Master Technique (`M01`-`M50`), 1 Motion Choreography School (`MG01`-`MG24`), alternating Camera Staging & Framing Flows (`L01`-`L36`), rotating Transitions (`T01`-`T16`), 1 WCAG AA palette (`60-30-10` ground/ink/accent balance), 1 font pairing, and an optional Character System.
- **Anti-Slop Gate (2D):** Rejects `#0F172A` dark defaults, blue/purple radial glow, `backdrop-filter` glassmorphism, floating `box-shadow` cards, 40px tech grids, full-screen `<feTurbulence>`, and `opacity + translateY` fade-ups. Requires motion within `0.25s`, **3-Channel Separation** (`0-3` last-resort canvas keywords when VO + subtitles are active, zero PPT text walls), zero AI buzzwords, zero em dashes, and strict format safe zones (`9:16` clears the bottom `360px` and right `150px`).
- **Anti-Slop Gate (3D / DCC):** Rejects default glossy plastic PBR (`roughness: 0.5`), aimless 360-degree camera orbits, pitch-black cyan/purple rim lighting, and unmotivated bloom (`BloomIntensity = 0.0` by default). Favors toon/print/matte materials, motivated camera moves, and stepped 12fps keyframing on twos when matching tactile styles.
- **Why Zero Canned Presets Matters:** Because the agent composes structure, surface, typography, and choreography from separate shelves on every run, two videos built with this skill do not share the same layout, easing curve, or palette.

## What's Inside

13 creative pantry shelves (**24 reference docs** in `references/` plus bundled fonts, audio cues, and visual references), 5 deterministic pipeline scripts, and **323 verified visual reference JPGs** (`6` recipe-ingredient folders in `assets/` plus rotated camera grammar in `references/staging/` and `references/diagrams/`).

### Pantry Shelves & Verified Assets

| Component | Location | Contents |
|---|---|---|
| **160 Art Styles** | `references/160_art_styles.md` + `assets/art_styles/` | 158 verified JPGs (`#001`-`#102`, `#105`-`#160`, `<= 640px`) + 2 text recipes (`#103`-`#104`) |
| **50 Master Artists** | `references/50_master_artists.md` + `assets/art_styles/` (`m*.jpg`) | 31 verified JPGs (`M01`-`M30`, `M47`) + 19 text recipes covering film title, print, and motion masters |
| **56 Character Systems** | `references/character_rigging.md` + `assets/characters/` | 22 code-native 2D rigs (`C01`-`C22`), 10 3D/DCC archetypes (`C23`-`C32`), 8 master styles (`C33`-`C40`), 16 game/streaming/hybrid pipelines (`C41`-`C56`); 34 verified JPGs + 22 text recipes |
| **24 Motion Schools, 16 Transitions & 12 Beats** | `references/motion_and_transitions.md` + `assets/motion_styles/` | `MG01`-`MG24` choreography schools with 24 verified 3-beat storyboard JPGs, physics profiles, 16 transitions (`T01`-`T16`, Heavy vs Light split), 12 intra-scene keyword beats (`B01`-`B12`), and 2D `#camera` grammar |
| **Pacing, Visual Storytelling & Staging** | `references/pacing_and_story.md`, `visual_storytelling.md`, `cinematography_and_editing.md`, `framing_and_formats.md` + `references/staging/` + `references/diagrams/` | `Fast-Fast-Hold` rhythm, **3-Tier Motion Hierarchy** (Not Film, Not PPT), Density Budgets, Narrative-to-Visual Metaphor Matrix, Keyword-to-Beat decomposition, Mute Test, 36 Camera Staging & Framing Flows (`L01`-`L36`), safe zones, captions & `160px` thumbnail anatomy |
| **Explainer, Asset Sourcing, SVG & Code** | `references/explainer_primitives.md`, `asset_sourcing.md`, `svg_motif_bank.md`, `code_primitives.md` | Stepped charts, timelines, node-flow diagrams, **5-Channel Asset Sourcing Matrix** (Coded / AI / Archival / Screenshots / B-Roll), sharp SVG motifs, 10 deterministic Canvas/JS algorithms |
| **Typography & Offline Fonts** | `references/typography_pantry.md` + `assets/fonts/` | 3 bundled SIL OFL 1.1 offline font families (`Space Grotesk`, `Instrument Serif`, `Space Mono`) via `assets/fonts/fonts.css`, plus leading/tracking ratios |
| **Palettes, Lighting & Surface Finishes** | `references/color_palettes.md`, `lighting_and_atmosphere.md` + `assets/lighting/`, `surface_and_textures.md` + `assets/textures/` | 14 WCAG AA hex palettes (`P01`-`P14`, 60-30-10), 12 Lighting Setups (`LT01`-`LT12` locked per video/act) + Anti-Slop Lighting Gate, 24 Surface/Texture Recipes (`TX01`-`TX24`) |
| **Audio, VO, 2.5D, Adapters & Motion Bible** | `references/vo_directing.md`, `sound_architecture.md`, `depth_and_25d.md`, `engine_adapters.md`, `motion_bible.md`, `scripts/`, `examples/` | Anti-slop VO directing & assembler, BPM/energy arc sound design, **5-Plane 2.5D Depth Stack** + isometric & 6 recipes (`depth_stack_25d.jpg`), 4-tier engine playbooks, multi-episode `motion_bible_example.json`, 9 procedural SFX + 5 grooves + `--vo` auto-ducking |

Total verified visual assets: **323 JPGs** (`158` art styles + `31` masters + `34` characters + `24` motion storyboards + `36` camera staging diagrams + `12` lighting setups + `24` texture swatches + `1` camera shot-scale diagram + `3` narrative/density/2.5D diagrams) plus **3 bundled SIL OFL 1.1 font families** (5 `.ttf` files).

### Bundled Pipeline Scripts

| Script | Runtime | Role |
|---|---|---|
| `scripts/preflight_check.py` | Python 3 stdlib | Static HTML and cue JSON check: catches `Math.random()`, `requestAnimationFrame`, `<feTurbulence>`, `backdrop-filter: blur`, missing `window.renderAt(t)`, and pacing gaps |
| `scripts/render.mjs` | Node.js + Chrome CDP + FFmpeg | Zero-npm-dependency parallel headless renderer (`--workers 4`) and 9-frame `--contact-sheet` generator (`16:9`, `9:16`, `1:1`, or custom `--width`/`--height`) |
| `scripts/render_py.py` | Python + Pillow + FFmpeg | Pure-Python fallback renderer, `--contact-sheet` generator, `--post-grain`, `blackdetect`, and zero-dep **`--freeze-check`** dead-freeze detector for Chrome-less sandboxes |
| `scripts/vo_assemble.py` | Python 3 stdlib + FFmpeg | Dry-run VO script linter (`--check-script`: WPM budget, raw digits/symbols/`fps`, buzzwords, karaoke) and per-act EBU R128 (`-16 LUFS` / `-2 dBTP`) 48kHz stereo WAV assembler (`--mode locked` or `--mode vo-first --emit-timeline`, WAV/MP3/M4A + raw 24kHz PCM) |
| `scripts/audio_synth.py` | Python + NumPy + FFmpeg | Procedural 48kHz stereo WAV synthesizer with 9 SFX (`slam`, `click`, `swish`, `paper_tear`, `retro_click`, `chime`, `snare`, `riser`, `tape_stop`), 5 grooves, room tone, and `--vo` auto-ducking |

## Engine & Method Agnostic (Bring Any Tool)

`noslop-motion` is not locked to a single framework, renderer, or workflow. All 13 creative pantry shelves, Anti-Slop Gates (2D + 3D), and the audio/VO pipeline (`scripts/audio_synth.py`, `scripts/vo_assemble.py` outputting standard 48kHz stereo WAV) are decoupled from the rendering engine, so you can pair this skill with **any tool or method** that fits your setup:

| Tier | Engines / Tools | Best For |
|---|---|---|
| **Tier 1 (Default)** | Zero-Dep `HTML + SVG + Canvas` -> Chrome CDP (`scripts/render.mjs`) -> `FFmpeg` | Fast 2D motion graphics, kinetic type, explainers, diagrams, zero `npm install` overhead |
| **Tier 2** | `Remotion`, `Motion Canvas`, `HyperFrames`, `Manim`, `p5.js`, Python Pillow fallback (`scripts/render_py.py`) | Component pipelines, math/code explainers, generative sketches, or Chrome-less web sandboxes |
| **Tier 3** | `Three.js` (`R3F`), `Babylon.js`, `PlayCanvas`, custom WebGL/GLSL shaders | Web 3D diagrams, isometric scenes, procedural shaders, stylized toon/flat-shaded geometry |
| **Tier 4** | `Blender` (`bpy` / MCP), `Unreal Engine` (MRQ / Sequencer / MCP), `Godot 4` (Movie Maker) | Cinematic 3D, Grease Pencil 2.5D, stop-motion claymation, rigged 3D characters (`C23`-`C32`, `C45`-`C46`, `C49`-`C53`) |

You can also use any other method that produces frames or video (After Effects ExtendScript, Cinema 4D, Houdini, Unity, Cairo/Skia, Processing, or hybrid 2D+3D pipelines). Full adapter playbooks live in [references/engine_adapters.md](references/engine_adapters.md).

> **Scope note:** Automated linting (`scripts/preflight_check.py`) and Chrome rendering (`scripts/render.mjs`) target Tier 1 HTML/SVG/Canvas out of the box. For Tiers 2-4 or custom tools, the agent still applies the same 13 pantry shelves, Anti-Slop Gates, contact-sheet visual QA, and 48kHz stereo audio/VO scripts.

## Quick Start & Installation

### Antigravity

Clone or copy this repository into your Antigravity skills directory:

```bash
mkdir -p ~/.gemini/config/skills
git clone https://github.com/rasyiqism/noslop-motion.git ~/.gemini/config/skills/noslop-motion
```

### Claude Code, Cursor, or Codex

Clone into your project or global skills folder so the agent discovers `SKILL.md`:

```bash
# Claude Code (project-local; use ~/.claude/skills/noslop-motion for global)
mkdir -p .claude/skills
git clone https://github.com/rasyiqism/noslop-motion.git .claude/skills/noslop-motion
```

For Cursor or Codex, copy the same directory into your configured workspace skill folder (for example `.agents/skills/noslop-motion` or `.cursor/skills/noslop-motion`).

### Gemini Web (`gemini.google.com` -> Customize -> Skills)

Gemini Web Skills has strict upload rules: `SKILL.md` must sit directly in the root folder (not nested inside a wrapper directory), `name` must be lowercase kebab-case (`noslop-motion`), total files must stay under `100`, and `.mp4`, `.ttf`, `.mjs`, and dotfiles are disallowed.

Use the dedicated **`gemini-web/`** edition (`76` files, `4.02 MiB`, all `323` visual plates consolidated into `37` labeled boards in `gemini-web/assets/boards/`):

- **Option A (1-Click ZIP Upload):** Download [**`noslop-motion-gemini-web.zip`**](https://github.com/rasyiqism/noslop-motion/releases/latest/download/noslop-motion-gemini-web.zip) from the latest GitHub Release, then open `gemini.google.com -> Customize -> Skills -> Create -> Upload` and select the `.zip` file.
- **Option B (Direct Folder Upload):** Clone this repo, open `gemini.google.com -> Customize -> Skills -> Create -> Upload`, and select the **`gemini-web/`** folder directly (do **not** select the outer repo root).
- **Option C (Build Flat-Root ZIP Locally):**
  ```bash
  cd gemini-web && zip -r ../noslop-motion-gemini-web.zip .
  ```

### ChatGPT Code Interpreter / Other Browser Python Sandboxes

Upload `noslop-motion-gemini-web.zip` into your chat session and render via `scripts/render_py.py` (auto-discovers installed Linux system TrueType fonts when `.ttf` files are omitted):

```bash
python3 scripts/render_py.py --scene scene.py --aspect 16:9 --duration 30 --contact-sheet qa_sheet.jpg
# Inspect qa_sheet.jpg and confirm User Preview Gate before rendering the full MP4
python3 scripts/render_py.py --scene scene.py --aspect 16:9 --duration 30 --audio audio.wav --out video.mp4
```

### 6-Step Pre-Render QA, User Preview & Render Loop (Tier 1 Default)

Never render a full MP4 blind and never ship a silent video. Run all 6 steps in order:

```bash
# 1. Static preflight check (must exit 0; --strict treats warnings as errors)
python3 scripts/preflight_check.py scene.html --cues cues.json --duration 30 --strict

# 2. Render a 9-frame timestamped contact sheet (~2-5s; match --aspect 16:9, 9:16, or 1:1)
node scripts/render.mjs --html scene.html --aspect 16:9 --duration 30 --contact-sheet qa_sheet.jpg

# 3. Blind Visual Critic QA (references/critic_rubric.md)
# Fix any text clipping, overlap, safe-zone violation, or framing issue and re-verify qa_sheet.jpg.

# 4. Mandatory User Preview Gate
# Show Critic-approved qa_sheet.jpg + 1-line Recipe (+ VO draft & playable scene.html) to the user
# before burning TTS quota or full render (even in direct-render mode, always attach qa_sheet.jpg).

# 5. Synthesize synced 48kHz stereo WAV (omit --vo if rendering without narration)
python3 scripts/audio_synth.py --cues cues.json --out audio.wav --vo vo_master.wav

# 6. Full parallel MP4 render via headless Chrome CDP -> FFmpeg
# (--aspect 16:9 defaults to 1280x720; add --width 1920 --height 1080 for Full HD)
node scripts/render.mjs \
  --html scene.html --audio audio.wav --out video.mp4 \
  --aspect 16:9 --duration 30 --fps 24 --workers 4
```

### Voiceover (VO) Directing & Per-Act Assembly

Never generate one monolithic 60-second TTS clip that drifts out of sync. Lint your act-by-act script first (`references/vo_directing.md`), synthesize 1 clip per act (WAV/MP3/M4A or raw 24kHz s16le PCM), and assemble deterministically:

```bash
# 1. Dry-run script lint before TTS synthesis (zero audio files needed)
python3 scripts/vo_assemble.py --script examples/vo_script_example.json --check-script

# 2a. Assemble into fixed visual act windows (locked mode, pitch-preserving atempo <= 1.15x)
python3 scripts/vo_assemble.py --script vo_script.json --mode locked --out vo_master.wav

# 2b. Or let VO drive exact visual cut timestamps (vo-first mode)
python3 scripts/vo_assemble.py \
  --script vo_script.json --mode vo-first --gap 0.45 \
  --out vo_master.wav --emit-timeline vo_timeline.json

# 3. Mix normalized VO master with auto-ducked procedural groove & SFX
python3 scripts/audio_synth.py --cues cues.json --vo vo_master.wav --out audio.wav
```

## Requirements & Licenses

### Requirements

- **Node.js 18+** (Node 22+ recommended for `scripts/render.mjs`, which uses built-in `fetch` and `WebSocket` with zero npm dependencies)
- **Python 3.10+** (`scripts/preflight_check.py` uses stdlib only; `scripts/vo_assemble.py` uses stdlib + FFmpeg/ffprobe; `scripts/audio_synth.py` requires `numpy`; `scripts/render_py.py` requires `Pillow`)
- **FFmpeg** (for MP4 encoding, audio decoding, and muxing)
- **Chromium or Google Chrome** (required for Tier 1 `scripts/render.mjs`; optional when using `scripts/render_py.py` or Tier 2-4 engines)

### Licenses

- **Code, scripts, and documentation:** [LICENSE](LICENSE) (MIT License)
- **Visual reference JPGs (`assets/`):** [assets/ATTRIBUTION.md](assets/ATTRIBUTION.md) (CC0, Public Domain, CC BY, CC BY-SA, and open-license attributions)
- **Bundled offline fonts (`assets/fonts/`):** [assets/fonts/OFL_LICENSES.txt](assets/fonts/OFL_LICENSES.txt) (SIL Open Font License 1.1)
