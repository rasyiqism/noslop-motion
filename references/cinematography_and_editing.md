# Cinematography, Lens & Editing Grammar

Motion graphics feel like amateur slide decks when every shot stays at the exact same medium distance and cuts arbitrarily. Use shot scale, lens choice, and eye-trace editing rules before coding timelines.

---

## 1. Six Shot Scales

Visual comparison diagram: `references/diagrams/shot_scales_ecu_ews.jpg`.

| Code | Scale | Framing | Best Purpose | `9:16` Vertical Adaptation |
|---|---|---|---|---|
| `ECU` | **Extreme Close-Up** | Single glyph, eye, switch, or ink fiber fills `>= 70%` of frame | Hook tension, reveal texture, tactile craft | Stack macro detail full-width; crop edge-to-edge cleanly |
| `CU` | **Close-Up** | Face/bust, single chart peak, or focal icon | Emotion, key metric spike, voiceover punchline | Keep focal core inside middle `40%` vertical band |
| `MCU` | **Medium Close-Up** | Head-to-chest character or hero card + short label | Explanations, dialogue beats, UI focus states | Ideal default talking-head scale above bottom `360px` |
| `MS` | **Medium Shot** | Full torso/rig or main 2-object relationship | Show action, cause-and-effect, character gesture | Give generous headroom above `220px` top zone |
| `WS` | **Wide Shot** | Full environment, multi-column grid, or complete diagram | Context, system overview, spatial orientation | Stack components vertically instead of shrinking 16:9 |
| `EWS` | **Extreme Wide Shot** | Tiny subject inside vast `Ma` negative space or horizon | Scale contrast, quiet resolve, world-building | Use vertical sky/paper expanse to amplify isolation |

---

## 2. Camera Angles & Lens Equivalents

| Lens / Angle | Visual Character | When to Use |
|---|---|---|
| **`24mm` Wide** | Exaggerated depth, strong diagonal convergence | Energetic hooks, architectural sweeps, `#27 Futurism` |
| **`35mm` Editorial** | Natural documentary feel, balanced foreground/background | Default explainer, `MG06` Vox storytelling, `C26` cinema |
| **`50mm` Honest** | Neutral human perspective, zero distortion | Technical breakdowns, honest UI choreography (`MG10`) |
| **`85mm` Compressed** | Flattens depth layers cleanly, graphic poster compression | Hero product reveals, dramatic portraits, bold title lockups |
| **`Orthographic`** | Zero perspective distortion, parallel edges stay parallel | Isometric tactics (`#95`), Swiss grids (`#39`), cutaways (`#115`) |
| **Low-Angle** | Hero looms larger above horizon | Authority, monumental closers, villain/problem tension |
| **High-Angle / Bird's-Eye** | Viewer looks down at map/system | Data diagrams, geopolitics, `L12` archival pinboard |
| **Dutch Tilt (`8deg - 15deg`)** | Deliberate instability, urgent energy | Conflict beats, `#48 Grunge`, `#90 Slashed JRPG UI` |

---

## 3. Editing Grammar Rules

- **Rule of 6 (Walter Murch Priority):** When deciding where to cut, prioritize in strict order: `1. Emotion` -> `2. Story` -> `3. Rhythm` -> `4. Eye-Trace` -> `5. 2D Plane` -> `6. 3D Space`.
- **Eye-Trace Continuity:** Place the incoming scene's first focal anchor within roughly **`20%` of the previous scene's final eye position** so the viewer does not hunt blindly across the screen after a fast cut.
- **No Same-Scale Adjacent Cut:** Never cut from `MS` directly to another nearly identical `MS` from the same angle. Jump at least **2 scale steps** (e.g., `WS` -> `CU`) OR shift angle by `>= 30deg`.
- **180-Degree Axis Consistency:** Keep moving characters, arrows, and timelines traveling consistently left-to-right (progress/future) or right-to-left (rewind/opposition) unless intentionally flipping for conflict.
- **Cut on Action / Beat:** Trigger `T01 - T16` transitions at peak kinetic velocity or on exact audio onset timestamps (`cues.json` / `vo_timeline.json`), never after an element finishes coming to rest.
