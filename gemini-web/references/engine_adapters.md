# Multi-Engine Backend Adapters & Anti-Slop 3D/DCC Rules

All **13 Creative Shelves** (160 Art Styles, 50 Masters, 56 Character Systems, 24 Motion Schools, Framing, Pacing, Explainer Primitives, Typography, Palettes, Copywriting, SVG Motifs, Code Primitives, Audio Sync) are **100% engine-agnostic**. Choose the execution backend that matches the user's tools, PC specs, and fidelity target (or pair with `code-media-bundle` for automated spec detection and scaffolding).

---

## Backend Tier Selection

| Tier | Engines / Tools | Best For | Key Anti-Slop Translation |
|---|---|---|---|
| **Tier 1: Zero-Dep Web (Default)** | `HTML + SVG + Canvas` -> `scripts/render_mjs.txt` + `FFmpeg` | Cloud sandboxes, low-spec PCs, fast 2D motion, typography, diagrams | Pre-baked 256x256 grain tile, `window.renderAt(t)`, 4-worker Chrome CDP |
| **Tier 2: 2D Code Frameworks** | `Remotion`, `Motion Canvas`, `HyperFrames`, `Manim`, `p5.js` | Component-heavy pipelines, math/code explainers, interactive preview | Replace default spring/fade templates with `easeOutExpo` mask-slices, `Math.floor(frame/2)*2` for 12fps tactile elements |
| **Tier 3: Web 3D** | `Three.js`, `R3F`, `Babylon.js`, `PlayCanvas` | Lightweight 3D product/diagram/isometric scenes (`#54`, `#93`, `#99`) | Use `MeshToonMaterial` or `flatShading: true`, disable generic bloom, step animation on twos (`12fps`) when emulating print/stop-motion |
| **Tier 4: Pro DCC & AAA (Headless / MCP)** | `Blender (bpy / MCP)`, `Unreal Engine (MRQ / MCP)`, `Godot 4 Movie Maker` | Cinematic 3D, Grease Pencil 2.5D, claymation, painterly 3D, rigged characters (`C23-C32`) + 3D game pipelines (`C45-C46`, `C49-C53`) | Custom toon/halftone/ink shaders, stepped keyframe interpolation, disciplined motivated lighting |

---

## Tier 4 Playbooks (Pro DCC & MCP Workflows)

### 1. Blender Headless (`bpy`) & Blender MCP
- **Cel / Print / Ukiyo-e / Ligne Claire Shader (Eevee):**
  - Pipe `Diffuse BSDF` -> `Shader to RGB` -> `ColorRamp` set to **`CONSTANT`** interpolation (2-3 hard ink bands, zero smooth plastic falloff).
  - Add a **Grease Pencil `Line Art` modifier** (or `Freestyle`) for crisp uniform black ink contours (`#84 Ligne Claire`, `#10 Ukiyo-e`, `#89 Cel-Shading`).
- **Tactile 12fps / Stop-Motion Timing:**
  - Set scene to `24fps` and apply a **Stepped Interpolation F-Curve modifier (`frame_step = 2`)** on character/cutout rigs (`C24 Claymation`, `C25 Painterly 3D`), while keeping camera cuts or subtle parallax smooth when desired.
- **Claymation / Tactile Surface (`C24`):**
  - Drive subtle procedural bump/displacement (fingerprint/clay noise) whose UV seed steps every 2 frames (`#frame // 2`) so the surface feels physically sculpted.
- **Headless CLI Render:**
  ```bash
  blender -b scene.blend -P animate_and_render.py -- --out frames/ --fps 24
  ffmpeg -y -framerate 24 -i frames/%04d.png -i audio.wav -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -shortest out.mp4
  ```

### 2. Unreal Engine Headless (Movie Render Queue / Sequencer / Unreal MCP)
- **Anti-Slop Post-Process Material:**
  - Disable default **Auto-Exposure** (lock manual EV100) and set **`BloomIntensity = 0.0`** unless a single deliberate focal accent demands it.
  - For graphic/comic/print styles (`#89`, `#90`, `#100`, `C25`): apply a Post-Process Material combining **Sobel Depth/Normal Edge Detection** (ink outlines) + **Posterized Cel LUT** + screen-space **Halftone/Bayer Dither** in shadow zones only.
- **Sequencer Motion Discipline:**
  - Use **Constant** or **Stepped** keyframe tangents for mechanical snaps and 12fps character poses; avoid floaty auto-bezier camera drift.
  - Lock camera lenses to intentional focal lengths (`35mm` editorial, `85mm` graphic compression, or `Orthographic` for Swiss/Isometric/Monument Valley `#93`).
- **Headless Render:** Drive Sequencer via Unreal MCP or Python `unreal.MoviePipelineQueueEngineSubsystem` -> export image sequence -> mux with `scripts/audio_synth.py` via FFmpeg.

### 3. Godot 4 Movie Maker (Headless / CLI)
- Use `godot --headless --write-movie out.avi --fixed-fps 24` with a deterministic `_physics_process` timeline.
- Apply a lightweight canvas-item/spatial **2-tone toon + Bayer dither shader** for `#49`, `#88 PS1`, `#95 Isometric Tactics`, or `#96 Game Boy`.

---

## Mandatory Anti-Slop 3D / DCC Gate (Applies to Tiers 3 & 4)

Before rendering final 3D frames, verify ALL items pass:
- **Zero Plastic Default PBR:** Never leave default grey/glossy metallic PBR with uniform `roughness: 0.5`. Every material must serve the chosen art style (matte clay, flat toon, paper ink, anodized metal, or chiaroscuro stone).
- **Zero Aimless 360-Degree Orbit:** Every camera move must serve a beat (`Fast-Fast-Hold`, rack-focus, match-cut, or deliberate push-in). Never spin the camera continuously around a floating logo.
- **Zero Default Neon-Void Lighting:** No pitch-black void with generic cyan-left / purple-right rim lights unless explicitly cooking `#50 Cyberpunk` or `#87 Vector CRT`.
- **Zero Unmotivated Bloom / Chromatic Aberration:** Keep bloom at `0` by default; reserve glow strictly for 1 focal accent.
- **Audio & Verification:** Always mux synced stereo audio (`scripts/audio_synth.py` with optional `--vo` auto-ducking, or Remotion `<Audio />` / FFmpeg) and inspect an **adaptive `9-24` frame filmstrip** (`<=30s: 3x3`, `31-90s: 4x3`, `91-180s: 4x4`, `181-300s: 5x4`, `>300s: 6x4`) before delivery:
  ```bash
  # Example for Remotion/Manim/Blender/Godot/Unreal draft MP4 (adjust fps & tile to match duration)
  ffmpeg -y -i draft.mp4 -vf "fps=12/45,scale=420:-1,tile=4x3:padding=8:margin=8:color=0x111111" -frames:v 1 -q:v 2 qa_sheet.jpg
  ```
