# Changelog

All notable changes to `noslop-motion` are documented in this file.

## [1.37.0] - 2027-01-01

Closed the remaining Anti-PPT creative and mechanical gaps across physics, chrome detection, shot scales, and cues:
- **`references/motion_and_transitions.md`:** Added **Exit Choreography (`0.06-0.16s` `easeInExpo`)**, **Overlapping Action / Follow-Through (`40-120ms` offset)**, **Contact, Weight & Smear** rules, **Stacked Ribbon/Badge Bullet** ban, and JS helpers (`snapExit`, `impactShake`, `squashStretch`).
- **`scripts/render_py.py`:**
  - Added pure-Python physics helpers: `whip_out`, `follow_through`, `impact_shake`, `squash_stretch`, and `apply_smear_x`.
  - Added **`--chrome-check`** (`duration > 30s`, ignores blank solid edges `stddev < 6.0`): flags persistent Slide-Master top/bottom `10%` chrome (`>= 75%` static transitions) and monotone outer-edge background polarity streaks (`>= 5` consecutive samples / `>= 20s`); exits `1` under `--strict`.
- **`scripts/preflight_check.py`:** Added **`SLOP_ROUND_TIMERS`** warning in `check_cues` (`>= 5` cues and `>= 80%` falling on exact `0.5s` multiples).
- **`references/critic_rubric.md`:** Added 3 Negative Triggers (*Stacked Ribbon/Badge Bullets*, *Slide-Master Chrome & Same-Scale Trap*, *Flat Group-Tween / Zero Exit or Contact*), updated DO/DON'T rows, and documented `--chrome-check`.
- **`SKILL.md` & `gemini-web/SKILL.md`:** Promoted `cinematography_and_editing.md` into Always-Required bullet 1 (shot-scale jumps + eye-trace continuity), wired `--chrome-check` into Execution / Mode B, and updated Hard Bans 3 & 4 (still `69` / `63` lines).
- **`.github/scripts/verify_repo.py`:** Added regression tests for `round_cues.json`, `slide_master_scene.py` (fail), and `clean_world_scene.py` (pass).

## [1.36.0] - 2027-01-01

Added **Anti-"PPT Motion-In" Snappy Entrance Physics** to eliminate slow `0.5s-1.0s` fade/slide-in element entrances:
- **`references/motion_and_transitions.md`:** Added **Snappy Entrance Physics & Anti-"PPT Motion-In" Law** table (`0.00-0.08s` snap, `0.10-0.22s` default beat/ribbon entry, `0.22-0.35s` heavy hero max, `>= 0.45s` = FAIL), 3-phase physical entry (*Anticipation -> Whip -> Settle*), ban on soft `opacity` fade-in and uniform ribbon stacks (`0.04-0.09s` tight stagger with varied vectors), plus JS helpers (`easeInExpo`, `snapEntry`, `impactPunch`).
- **`scripts/preflight_check.py`:** Added **`SLOP_SLOW_ENTRANCE`** warning (fails under `--strict`) catching `0.50s-1.50s` `easeOutExpo`/`easeOutBack` entrance calls in `<script>` blocks (leaving `>1.50s` camera drifts untouched).
- **`scripts/render_py.py`:** Added `ease_in_expo`, `hard_snap`, `whip_in`, and `snap_slam` helpers and tightened built-in `--demo` entrances from `0.45-0.75s` down to snappy `0.18-0.24s` (`0.06-0.08s` tight stagger).
- **`examples/reference_engine.html`:** Tightened `0.50-0.70s` entrance windows to `0.25-0.30s` (same start beats) so the reference harness models crisp motion-graphic snap.
- **`SKILL.md`, `gemini-web/SKILL.md`, `references/critic_rubric.md`:** Added Slow PPT Motion-In trigger and updated Hard Ban item 3 (still `69` / `63` lines).
- **`.github/scripts/verify_repo.py`:** Added `slow_entrance.html` regression test asserting both `prog(...)` and `(t - t0) / dur` trigger `SLOP_SLOW_ENTRANCE`.

## [1.35.3] - 2027-01-01

Fixed Gemini Web Skills upload rejection (`Couldn't upload "render.mjs". Try a different file type.`):
- Renamed `gemini-web/scripts/render.mjs` -> **`gemini-web/scripts/render_mjs.txt`** (`.txt` is accepted by Gemini Web Skills uploader while preserving full Node + headless Chrome rendering in Task mode via `cp scripts/render_mjs.txt /tmp/render.mjs && node /tmp/render.mjs ...`).
- Reverted `ALLOWED_GW_EXT` in `.github/scripts/verify_repo.py` and the Gemini Web builder to strictly `{".md", ".py", ".html", ".json", ".txt", ".jpg"}` (zero `.mjs` in `gemini-web/`).
- Kept native `scripts/render.mjs` untouched in the main repository for local CLI workflows.

## [1.35.2] - 2027-01-01

Clarified `assets/lighting/` (`LT01`-`LT12`) as a **locked recipe ingredient** (NOT rotated per beat) and tidied docs/attribution:
- **`SKILL.md`, `gemini-web/SKILL.md`, `references/lighting_and_atmosphere.md`:** Clarified `LT01`-`LT12` is locked as `1` dominant lighting setup per video (switch only on motivated act/location changes, `LT12` if flat; sphere renders serve as neutral contrast/direction studies).
- **`README.md`:** Listed `+ assets/lighting/` and `+ assets/textures/` explicitly so all 6 ingredient folders under `assets/` are visible in the table.
- **`gemini-web/assets/ATTRIBUTION.md`:** Cleaned duplicate rewritten board strings (`X through X` -> `X`, and duplicate `references/typography_pantry.md` wording).

## [1.35.1] - 2027-01-01

Moved `assets/staging/` (`L01`-`L36`) to **`references/staging/`** to separate **recipe ingredients** from **rotated camera grammar**:
- **`assets/`** now contains strictly the **6 recipe-ingredient folders** (`art_styles/`, `motion_styles/`, `fonts/`, `lighting/`, `textures/`, `characters/`).
- **`references/staging/`** joins `references/diagrams/` as rotated cinematography/composition grammar (NOT locked as 1 ingredient or page template).
- Updated all paths in `SKILL.md`, `references/framing_and_formats.md`, `assets/ATTRIBUTION.md`, `README.md`, and the Gemini Web builder (`323` visual plates across `37` boards, `76` files `< 100`).
- Synced stale `279` / `71` / `34` counts in `README.md` to `323` / `76` / `37`.

## [1.35.0] - 2027-01-01

Added runtime **`--text-audit`**, **`--asset-audit`**, and mandatory **`Assets:`** declaration gate to block Python PPT text-walls and zero-asset long videos:
- **`scripts/render_py.py`:**
  - Added `--text-audit` (`--max-frame-words 10`, `--max-call-words 6`): intercepts `ImageDraw.text` / `multiline_text` per frame with re-entrancy guard (ignores tiny `< 14px` text and bottom subtitle band `y > 86%`), stamps `w=<N>` on every filmstrip tile (amber highlight on violations), and warns (exits `1` under `--strict`) on text-wall frames.
  - Added `--asset-audit`: tracks unique non-font `Image.open` paths across `setup` and sampled frames; warns (exits `1` under `--strict`) when videos `> 60s` load `0` external raster assets.
  - Updated filmstrip tile formatting so compact portrait/6-column tiles (`tile_w < 340`) stay readable with `w=<N>` and zero clipping.
- **`SKILL.md` & `gemini-web/SKILL.md`:** Added mandatory **`Assets:`** line right below `Recipe:` (plus User Preview Gate), wired `--text-audit --asset-audit` into Execution / Mode B, and added compact 8th Hard Ban (*No 100% Rectangle+Text Long Videos (`>60s`)*).
- **`references/critic_rubric.md`:** Documented `--text-audit`, `--asset-audit`, and the center-crop anti-cheat `--freeze-check` in Section 5.
- **`.github/scripts/verify_repo.py`:** Added unit tests for `text_wall_scene.py`, `text_ml_scene.py` (multiline double-count guard, `words=12`), `subtitle_only_scene.py` (`y > 86%` pass), `no_assets_long_scene.py` (`65s`, fail), and `with_asset_long_scene.py` (`65s`, pass).

## [1.34.0] - 2027-01-01

Expanded Camera Staging & Framing diagrams from `24` to **`36` (`L01`-`L36`)** with 12 new cinematography & optical depth compositions (`640x360` JPEG q88, 2x Retina HTML/SVG, zero PPT boxes):
- Added `L25 Over-the-Shoulder (OTS)`, `L26 Dutch Angle Tilt`, `L27 Worm's-Eye Monumental`, `L28 Top-Down Flatlay`, `L29 Rack-Focus DOF Pull`, `L30 Cast-Shadow Hero`, `L31 Leading-Line Convergence`, `L32 Frame-Edge Peep`, `L33 Mirror Reflection`, `L34 Z-Whip Depth Flip`, `L35 Kinetic Cluster Swarm`, `L36 Pull-Back Reveal`.
- Updated `scripts/preflight_check.py` regex (`L01-L36` on both `data-layout` and `data-staging`), `.github/scripts/verify_repo.py` (`data-staging="L36"` test), `SKILL.md`, `README.md`, `references/framing_and_formats.md`, `references/critic_rubric.md`, `references/pacing_and_story.md`, `references/motion_bible.md`, `references/asset_sourcing.md`, and `assets/ATTRIBUTION.md`.
- Split Gemini Web staging references into 2 crisp `6x3` boards (`staging_l01_l18.jpg` + `staging_l19_l36.jpg`; `323` visual plates across `37` boards, `76` files `< 100`).

## [1.33.0] - 2027-01-01

Shifted terminology from page-centric `"layouts"` to camera-centric **`staging`** and hardened **`render_py.py` anti-cheat freeze detection**:
- Renamed `assets/layouts/` -> **`assets/staging/`** (`24` Camera Staging & Framing JPGs, `L01`-`L24`; `gemini-web/` board renamed to `staging_l01_l24.jpg`).
- Updated `SKILL.md`, `gemini-web/SKILL.md`, `README.md`, `references/framing_and_formats.md`, and `assets/ATTRIBUTION.md` to use `Staging / Framing` (choreographed camera space, NOT page templates). Added backward-compatible `data-staging` support alongside `data-layout` in `scripts/preflight_check.py`.
- **`scripts/render_py.py` (anti-cheat freeze detection):** Replaced full-frame mean-luma delta (`0.35`) with center-crop (`8%..92%` X, `12%..86%` Y) + Gaussian blur (`1.2`) + changed-pixel percentage (`|d| >= 20`, `HOLD` if `< 2.0%` or `mean_diff < 1.2`). Stops blinking corner equalizers, progress bars, and fine grid/grain shimmer from faking `LIVE` over frozen slides.
- **`.github/scripts/verify_repo.py`:** Added `cheat_scene.py` unit test (frozen PPT center + blinking corner bar must fail `--freeze-check --strict`).

## [1.32.0] - 2027-01-01

Replaced the last **5 PPT-box-shaped layout diagrams** (`L01`, `L02`, `L03`, `L13`, `L14`) with **Camera-Stage compositions** (zero sidebars, zero footer rails, zero 2-column or bento boxes; filenames kept stable for backward compatibility):
- `L01` -> **Foreground Occluder Pass** (giant dark silhouette sweeping across the lens over a full-bleed world).
- `L02` -> **Depth Scale Clash** (macro foreground curve vs tiny distant depth subject, no 50/50 split line).
- `L03` -> **Off-Axis Parallax World** (full-bleed 3-speed drifting layers, no 70/30 sidebar rail).
- `L13` -> **Text-Behind-Cutout 2.5D** (giant display type gliding behind a foreground cutout, no L-rail/footer).
- `L14` -> **Diagonal Sliver Cuts** (3 steep slanted film slivers moving across full-bleed frame, no 3-box bento grid).
- Updated `references/framing_and_formats.md`, `assets/ATTRIBUTION.md`, and rebuilt `gemini-web/assets/boards/layouts_l01_l24.jpg` (`75` files `< 100`).

## [1.31.2] - 2027-01-01

Added a compact 7-item **`Hard Bans Checklist (Any Hit = FAIL)`** to `SKILL.md` (`67` lines) and `gemini-web/SKILL.md` (`61` lines) summarizing the non-negotiable anti-slop bans without re-bloating the router.

## [1.31.1] - 2027-01-01

Added cumulative per-`<section>` non-subtitle word-count check **`SLOP_FRAME_WORD_COUNT`** to close the multi-label PPT loophole:
- **`scripts/preflight_check.py`:** Strips `data-subtitle`/`data-caption`/subtitle-class elements inside each `<section>`, counts remaining words, and warns (fails under `--strict`) if `> 10` words on `1-2` beat sections or `> 4.0` words/beat on multi-beat sections.
- **`references/video_copywriting.md`:** Documented the cumulative section cap alongside single-tag `SLOP_TEXT_WALL`.
- **`.github/scripts/verify_repo.py`:** Added unit test confirming 4 short `<div>` labels (`16` words total) trigger `SLOP_FRAME_WORD_COUNT`.

## [1.31.0] - 2027-01-01

Bundled **`scripts/render.mjs`** directly inside `gemini-web/` to unlock headless Chrome + HTML/SVG/Canvas/Three.js rendering in Gemini Web Task mode:
- Added `gemini-web/scripts/render.mjs` (exact copy of `scripts/render.mjs`, `75` files `< 100`) and removed the blind `render.mjs -> render_py.py` rewrite from the Gemini Web builder.
- Updated `gemini-web/SKILL.md`: **Mode A** now runs `node scripts/render.mjs` for HTML/Canvas/standalone Three.js when headless Chrome is available, while **Mode B** retains `scripts/render_py.py` as the Chrome-less fallback.
- Updated `ALLOWED_GW_EXT` in `.github/scripts/verify_repo.py` to permit `.mjs`.

## [1.30.1] - 2027-01-01

Updated stale visual count in `gemini-web/SKILL.md` from `279 visual plates / 34 labeled boards` to **`311 visual plates / 36 labeled boards`** (matching `189` art styles & masters + `24` motion schools + `24` kinetic flows + `12` lighting + `24` textures + `34` characters + `4` diagrams).

## [1.30.0] - 2027-01-01

Added **automatic multi-sheet segmented QA filmstrips** so long videos (`> 3 min`) never rely on 1 sparse contact sheet:
- **`scripts/render.mjs` & `scripts/render_py.py`:** Added `--segment-sec auto|0|S` (`auto` splits videos `> 180s` into `~120s` segments named `qa_sheet_p1.jpg .. qa_sheet_pK.jpg`, with per-segment adaptive tile density and `PART i/K` header stamps; `0` forces a single sheet).
- **`references/critic_rubric.md`, `SKILL.md`, `gemini-web/SKILL.md`:** Mandated passing **all** segmented sheets to the Blind Visual Critic and User Preview Gate on videos `> 180s`.
- **`.github/scripts/verify_repo.py`:** Added unit test asserting `--segment-sec 5` on `10s` generates `cs_seg_p1.jpg` and `cs_seg_p2.jpg` (`Generated 2 sheets`).

## [1.29.1] - 2027-01-01

Clarified universal vs backend-specific QA steps across all engines (`HTML/SVG/Three.js`, `Python/Pillow`, `Remotion/R3F`, `Manim`, `Blender`, `Godot`, `Unreal`):
- Updated `SKILL.md` (`Execution & Mandatory QA Loop`) and `gemini-web/SKILL.md` (added **Mode C** for non-HTML frameworks, separating universal gates from HTML-only `preflight_check.py`).
- Updated stale `3x3 contact sheet` line in `references/engine_adapters.md` to adaptive `9-24` frame filmstrip with a copy-paste FFmpeg command for non-HTML draft renders.

## [1.29.0] - 2027-01-01

Expanded surface & texture finish swatches from `12` to **`24` (`TX01`-`TX24`)** with 12 new procedural Pillow/NumPy swatches (`640x420` JPEG q88, 2x downsampled):
- Added `TX13 35mm Film Grain + Dust`, `TX14 Watercolor Bloom`, `TX15 Woven Linen Canvas`, `TX16 Engraving Crosshatch`, `TX17 Charcoal / Crayon Tooth`, `TX18 Matte Foil Stamp`, `TX19 Torn Deckle Paper`, `TX20 Brushed Metal`, `TX21 Tracing Vellum / Acetate`, `TX22 Newsprint Dot Screen`, `TX23 Chalkboard Slate Dust`, `TX24 16mm Optical Halation`.
- Updated `scripts/preflight_check.py` regex (`TX01-TX24`), `.github/scripts/verify_repo.py` (`data-tex="TX13,TX24"` test), `references/surface_and_textures.md`, `README.md`, and `assets/ATTRIBUTION.md`.
- Added second Gemini Web board `textures_tx13_tx24.jpg` (`74` files `< 100`).

## [1.28.0] - 2027-01-01

Expanded motion choreography schools from `12` to **`24` (`MG01`-`MG24`)** with 12 new `640x260` 3-beat (`F1 -> F2 -> F3`) storyboards (2x Retina HTML/SVG):
- Added `MG13 Stop-Motion & Claymation`, `MG14 Origami / Paper-Fold`, `MG15 Calligraphic Ink`, `MG16 Liquid / Gooey Morph`, `MG17 Scrollytelling Data`, `MG18 Sports Broadcast`, `MG19 Anime / Sakuga`, `MG20 Analog VHS / Archive`, `MG21 Generative Swarm`, `MG22 Map-Zoom / Cartography`, `MG23 Isometric Assembly`, `MG24 Silent-Film / Rubberhose Slapstick`.
- Updated `scripts/preflight_check.py` regex (`MG01-MG24`), `.github/scripts/verify_repo.py` (`data-motion="MG24"` test), `references/motion_and_transitions.md`, `references/engine_adapters.md`, `README.md`, and `assets/ATTRIBUTION.md`.
- Split Gemini Web motion references into 2 crisp `4x3` boards (`motion_mg01_mg12.jpg` + `motion_mg13_mg24.jpg`; `73` files `< 100`).

## [1.27.0] - 2027-01-01

Expanded neutral kinetic composition flow diagrams from `16` to **`24` (`L01`-`L24`)** to cover non-rectangular, radial, typographic-mask, and 2.5D/depth staging:
- Added 8 new `640x360` neutral monochrome + cobalt `t0 -> t1` diagrams in `assets/layouts/`: `L17 Radial / Orbital Hub`, `L18 Type-as-Portal Mask`, `L19 Perspective Tunnel`, `L20 Circular Iris Sweep`, `L21 Kinetic Marquee Ribbon`, `L22 Horizon World Split`, `L23 Exploded Isometric`, `L24 Golden Spiral Sweep`.
- Updated `scripts/preflight_check.py` regex (`L01-L24`), `.github/scripts/verify_repo.py` (`data-layout="L24"` test), `references/framing_and_formats.md`, `README.md`, `assets/ATTRIBUTION.md`, `references/critic_rubric.md`, `references/pacing_and_story.md`, `references/motion_bible.md`, and `references/asset_sourcing.md`.
- Rebuilt `gemini-web/` (`72` files `< 100`, single `6x4` board `assets/boards/layouts_l01_l24.jpg`).

## [1.26.0] - 2027-01-01

Redesigned all **16 `assets/layouts/` diagrams (`L01`-`L16`)** from PowerPoint-like cream/black/vermilion slide wireframes into **neutral monochrome kinetic composition & flow diagrams** (`640x360` JPEG q88, 2x Retina HTML/SVG via headless Chrome):
- Removed all cream/black/vermilion palette contamination, skeleton paragraph bars, red `[X]` placeholder boxes, `VS`/`01`/`84%`/`+42.8%` badges, and `//` corner chrome.
- Replaced static poster mockups with neutral graphite/slate silhouettes + cobalt `t0 -> t1` motion flow vectors (notably turning `L09` from 4 SmartArt boxes into a continuous S-spline morph path, `L07` from a browser mockup into a `Z+` camera dive portal, `L11` from a KPI dashboard into a live-drawing axis sweep, and `L16` from a chapter slide into an abstract corner counter-weight).
- Synced `references/framing_and_formats.md`, `assets/ATTRIBUTION.md`, and `gemini-web/` board header (`KINETIC COMPOSITION FLOWS`).

## [1.25.0] - 2027-01-01

Upgraded QA contact sheets from hardcoded `3x3` poster grids into **adaptive timeline filmstrips**:
- **`scripts/render.mjs` & `scripts/render_py.py`:** Default `--frames auto` now scales tile count by duration (`<=30s -> 9 / 3x3`, `31-90s -> 12 / 4x3`, `91-180s -> 16 / 4x4`, `181-300s -> 20 / 5x4`, `>300s -> 24 / 6x4`), with explicit `--frames N` (`1..36`) override.
- **`scripts/render_py.py`:** Header labeled `QA FILMSTRIP (NOT SLIDES)` with step interval, and each tile now probes `d0.5s` motion delta (`LIVE` vs amber-red `HOLD` badge) so frozen PPT holds jump out immediately.
- **`references/critic_rubric.md`, `SKILL.md`, `gemini-web/SKILL.md`:** Replaced hardcoded `3x3` / `1..9` wording with adaptive `9-24` continuous timeline filmstrip guidance.
- **`.github/scripts/verify_repo.py`:** Added unit tests for `45s` auto-scaling (`12 frames, 4x3`) and `--frames 6` override (`6 frames, 3x2`).

## [1.24.1] - 2027-01-01

Moved the 5 remaining every-video mandatory specs (`50_master_artists.md`, `color_palettes.md`, `typography_pantry.md`, `lighting_and_atmosphere.md`, `surface_and_textures.md`) out of bullet 2 into bullet 1 (`Always required`) in `SKILL.md` and `gemini-web/SKILL.md` so bullet 2 contains strictly conditional `IF/THEN` specs.

## [1.24.0] - 2027-01-01

Hardened anti-skip enforcement while preserving the standard Agent Skills `references/` directory name:
- **`SKILL.md` & `gemini-web/SKILL.md`:** Reframed `references/` explicitly as **mandatory specifications (NOT optional reading)**, changed passive `"Open When"` to `"Trigger (MUST READ)"`, replaced `"Open when applicable"` with **IF/THEN mandatory specs**, and upgraded `Read:` to a **Proof-of-Read `Receipt:`** gate requiring exact quoted values from opened specs (easing curves, hexes, ratios, blend/opacity, contrast).
- **`scripts/preflight_check.py`:** Added mechanical catalog code validation for `data-styles` (`#001`-`#160`, blocking solo `#56`/`#57` via `SLOP_MIX_ONLY_SOLO`, warning outside `2-3` via `RECIPE_MIX_COUNT`), `data-master` (`M01`-`M50`), `data-motion` (`MG01`-`MG12`), `data-layout` (`L01`-`L16`), `data-transition` (`T01`-`T16`), `data-light` (`LT01`-`LT12`), `data-tex` (`TX01`-`TX12`, warning `>2` via `RECIPE_TEX_COUNT`), and `data-palette` (`P01`-`P14` or `#RRGGBB`), plus `--require-recipe` (`RECIPE_MISSING_ATTR`).
- **`.github/scripts/verify_repo.py`:** Added unit tests covering `RECIPE_MISSING_ATTR`, `SLOP_MIX_ONLY_SOLO`, `RECIPE_INVALID_CODE`, `RECIPE_TEX_COUNT`, and a passing `--strict --require-recipe` fixture.
- Rebuilt `gemini-web/` (`72` files `< 100`) and distribution zips.

## [1.23.1] - 2027-01-01

Clarified exact mandatory mixing quantities across the 13-shelf pantry (without inflating `SKILL.md` line count):
- Added compact **`Qty`** column to the 13-Shelf Pantry table in `SKILL.md` and `gemini-web/SKILL.md` (`2-3` art styles, `1` master anchor, `1` `MGNN` + `2-4` `TNN`, rotate `LNN`, `1` `LTNN`/scene + `1-2` `TXNN`, `1` font pair max `3`, `0` or `1` character system).
- Made `1` master anchor (`50_master_artists.md`), `1` pairing / `2` fonts (`typography_pantry.md`), `1` explicit light per scene (`LT12` if flat in `lighting_and_atmosphere.md`), and `1-2` surface finishes (`surface_and_textures.md`) explicitly mandatory.
- Clarified `character_rigging.md` as `0 or 1` per video (use `1` consistent system only when the narrative requires a character).
- Rebuilt `gemini-web/` (`72` files `< 100`) and distribution zips.

## [1.23.0] - 2027-01-01

Moved conceptual teaching diagrams out of `assets/` so `assets/` contains strictly the 7 visual ingredient/runtime pantry folders (`art_styles`, `motion_styles`, `layouts`, `lighting`, `textures`, `characters`, `fonts`):
- Merged `assets/camera/` (`shot_scales_ecu_ews.jpg`) and `assets/diagrams/` (`density_curve_film_ppt_mg.jpg`, `depth_stack_25d.jpg`, `visual_metaphor_map.jpg`) into `references/diagrams/` (note for custom scripts: update hardcoded paths).
- Updated active references in `README.md`, `SKILL.md`, `references/cinematography_and_editing.md`, `references/depth_and_25d.md`, `references/pacing_and_story.md`, `references/visual_storytelling.md`, and `assets/ATTRIBUTION.md`.
- Rebuilt `gemini-web/` (`72` files `< 100`) and distribution zips.

## [1.22.0] - 2027-01-01

Renamed two visual reference directories to make art-direction vs choreography roles explicit (note for custom scripts: update hardcoded paths):
- `assets/styles/` -> `assets/art_styles/` (`189` JPGs: `158` art style plates + `31` master artist plates `m*.jpg`).
- `assets/motion/` -> `assets/motion_styles/` (`12` JPGs: `MG01`-`MG12` 3-beat choreography storyboards).
- Updated active references in `LICENSE`, `README.md`, `SKILL.md`, `references/160_art_styles.md`, `references/50_master_artists.md`, `references/motion_and_transitions.md`, and `assets/ATTRIBUTION.md` (earlier changelog entries remain untouched as historical record).
- Rebuilt `gemini-web/` (`72` files `< 100`) and distribution zips.

## [1.21.0] - 2027-01-01

Upgraded **10 organic/painted/collage master plates (Batch B)** in `assets/styles/` (`640x420` JPEG q88, visually inspected, zero text, zero borders, zero AI neon slop):
- **Single-plate AI generations (`4`):** `m01_saul_bass.jpg` (cut-paper silkscreen), `m04_pablo_ferro.jpg` (optical multi-panel split-screen with dry-brush slashes), `m05_kyle_cooper.jpg` (scratched 35mm emulsion & acetate collage), `m06_yuri_norstein.jpg` (multi-plane watercolor birch forest & vellum mist).
- **Symmetrical `2x2` grid crop (`4`, native ~`610x402` per tile):** `m07_satoshi_kon.jpg` (match-cut tram/stairwell anime frame), `m25_herge_ligne_claire.jpg` (uniform-outline flat coastal seaplane), `m26_keith_haring.jpg` (flat screenprint kinetic contour figures), `m27_jean_michel_basquiat.jpg` (oil-stick/kraft-paper neo-expressionist collage).
- **Symmetrical `2x1` diptych crop (`2`):** `m28_tadanori_yokoo.jpg` (silkscreen sunburst/wave/volcano/compass collage), `m29_affandi.jpg` (thick impasto oil coastal swirl landscape).
- Rebuilt `gemini-web/` (`72` files `< 100`) and distribution zips.

## [1.20.0] - 2026-12-31

Upgraded **10 code-native style and master plates** (`640x420` JPEG q88, rendered at 2x Retina HTML/SVG/Canvas using bundled OFL fonts):
- **Optional Style Plates (`3`):** `153_brick_toy_modular.jpg` (isometric studded brick harbor diorama), `156_pcb_circuit_trace.jpg` (emerald/gold octilinear QFP-64 PCB board), `158_transit_diagram_map.jpg` (Harry Beck 6-line metro map with halo-stroked labels).
- **Priority-2 Geometric/System Masters (`7`, upgraded from ~244px to `640x420`):** `m02_oskar_fischinger.jpg`, `m03_norman_mclaren.jpg`, `m09_josef_muller_brockmann.jpg`, `m10_massimo_vignelli.jpg`, `m21_bridget_riley.jpg`, `m22_vera_molnar.jpg`, `m23_sol_lewitt.jpg`.
- Rebuilt `gemini-web/` (`72` files `< 100`) and distribution zips.

## [1.19.2] - 2026-12-31

Completed all **14 of 14 Priority-1 style plate upgrades** in `assets/styles/` (`640x420` JPEG q88; `11` AI-generated + `3` 2x Retina HTML/SVG/Canvas):
- `136_hyperpop_plastic3d.jpg` (replaced generic pastel spheres with interlocking mirror-chrome torus, inflated candy-magenta starbursts, acid-lime ribbon, jet-black lacquer arches, electric-cyan acrylic, and holographic foil accents).
- `m08_hayao_miyazaki.jpg` (upgraded `244x344` sky strip to `640x420` hand-painted matte gouache countryside *Ma* background plate).
- Updated `assets/ATTRIBUTION.md` entry for `136_hyperpop_plastic3d.jpg`, rebuilt `gemini-web/` (`72` files `< 100`), and packaged release zips.

## [1.19.1] - 2026-12-31

Upgraded 3 more Priority-1 plates in `assets/styles/` (`640x420`, rendered at 2x Retina via headless Chrome HTML/SVG/Canvas using bundled offline OFL fonts):
- `042_minimalism.jpg` (Ellsworth Kelly / Donald Judd inspired gallery minimalism on cotton rag grain).
- `143_double_exposure.jpg` (smooth anatomical profile silhouette housing moonlit misty mountains & layered pine forest).
- `146_broadcast_news_pkg.jpg` (aerial container-port night canvas, crisp signal-red broadcast chyron, ticker, and Cape detour inset map).
- Only 2 Priority-1 plates remain pending image-generator quota reset (`04:18 WIB`): `136_hyperpop_plastic3d.jpg` and `m08_hayao_miyazaki.jpg`.

## [1.19.0] - 2026-12-31

Regenerated **9 of the 14 Priority-1 weak procedural plates** in `assets/styles/` (`640x420` JPEG q88, visually verified one-by-one) replacing primitive placeholder graphics with gallery/studio-grade references:
- `142_scratch_film_mclaren.jpg`, `145_archive_light_table.jpg`, `147_crayon_picture_book.jpg`, `148_colored_pencil_urbansketch.jpg`, `149_one_line_continuous.jpg`, `150_sketchnote_marker.jpg`, `151_paper_popup_book.jpg`, `154_tilt_shift_miniature.jpg`, `157_microscope_optics.jpg`.
- Rebuilt `gemini-web/` (`72` files `< 100`) and distribution zips. Remaining 5 Priority-1 plates (`146`, `143`, `136`, `m08`, `042`) paused pending image-generation quota reset.

## [1.18.4] - 2026-12-31

Merged `assets/masters/*.jpg` (31 master-artist technique plates, `m01..m47_*.jpg`) into `assets/styles/` (`158` styles + `31` masters = `189` plates in one unified folder; `assets/layouts/` stays separate as wireframe grids), updated all references (`SKILL.md`, `README.md`, `LICENSE`, `references/50_master_artists.md`, `assets/ATTRIBUTION.md`), and rebuilt `gemini-web/`.

## [1.18.3] - 2026-12-31

Moved `examples/showcase/` to top-level `showcase/` so `examples/` contains strictly technical harness templates and updated links in `README.md` and `SKILL.md`.

## [1.18.2] - 2026-12-31

Added **`examples/FACTS_example.md`** and clarified in `README.md` that `FACTS.md` is a per-project evidence log created beside each video project.

## [1.18.1] - 2026-12-31

Unified all anti-slop corrections under one crisp **5 Faces of AI Motion Slop** taxonomy (*Surface, PPT-as-Video, Wireframe Minimalism, Storytelling & Metaphor, Copy & Audio*), making explicit that PPT-style videos are AI slop just like neon dark-glow.

### Taxonomy Cleanup
- **`README.md`:** Replaced the narrow neon-only intro paragraph with a strict **DO vs DON'T** table covering the **5 Faces of AI Motion Slop**; updated `scripts/render_py.py` description to list `--freeze-check`, `--post-grain`, and `blackdetect`.
- **`references/critic_rubric.md`:** Reorganized Section 2 Negative Visual FAIL Triggers into those exact 5 categories (**A. Surface**, **B. PPT-as-Video**, **C. Wireframe Minimalism**, **D. Storytelling & Metaphor**, **E. Copy, Framing & Legibility**) plus a side-by-side **Quick DO vs DON'T Gate**. Zero rules removed; `SKILL.md` kept slim (`56` lines).

## [1.18.0] - 2026-12-31

Closed the **`Entrance-Then-Freeze`**, **Slide-Page Mindset**, and **Rectangular Sticker-Box Layout** gaps surfaced by auditing real multi-minute rendered MP4s (`33` dead freezes up to `13.04s` despite strong art direction).

### Anti-Freeze Automation & One-Living-Canvas Rules
- **`scripts/render_py.py`:** Added zero-dependency Pillow **`--freeze-check`** (samples every `0.5s` at `160x90` grayscale, flags static streaks `>= --max-freeze 2.0s` with `mean_pixel_diff < 0.35`, exits `1` under `--strict`).
- **`references/motion_and_transitions.md`:** Added the **Five-Pillar Motion Graphic vs PPT-as-Video Compass** (*Physics/Momentum, Seamless Continuity, Kinetic Hierarchy, Secondary Action, 2.5D Virtual Camera*) and the **No Entrance-Then-Freeze & Mandatory Secondary Action Rule**.
- **`references/framing_and_formats.md`:** Added the **Break-the-Rectangle Law** (bans repeated floating square/rectangular image sticker boxes; mandates rotating *Full-Bleed Worlds, Cutout Silhouettes, 2.5D Text-Subject Overlap,* and *Irregular/Torn/Diagonal/Iris Masks*).
- **`references/critic_rubric.md` & CI Suite:** Added **`Entrance-Then-Freeze`**, **`Sticker-Box / PPT Shape Layout`**, and **`Flat-2D Poster`** triggers, updated Scorecard row 5 and `[FREEZECHECK]` delivery line, and added `frozen_scene.py` vs `alive_scene.py` unit tests to `.github/scripts/verify_repo.py`.

## [1.17.0] - 2026-12-31

Added the **Six-Dimension Balance Scorecard (`1 - 5`)** to `references/critic_rubric.md` so visual, spatial, color, rhythm, and audio balance are scored numerically instead of binary `PASS/FAIL` alone.

### Balance Rubric Upgrade
- **`references/critic_rubric.md`:** Added Section 3 (**Six-Dimension Balance Scorecard**: Spatial Weight, Scale Hierarchy, Whitespace vs Density, Color `60-30-10`, Rhythm & Beat Balance, Audio & VO Balance) with pass threshold (`>= 4.0 / 5.0` avg, zero dimensions `< 3`) and a `Balance:` evidence line in the delivery block.

## [1.16.0] - 2026-12-31

Refactored both **`SKILL.md`** and **`gemini-web/SKILL.md`** into slim **progressive-disclosure routers** (~50-55 lines) with a **Mandatory Reading Gate** to eliminate *Premature Comprehension Bias* (where agents skipped reading `references/*.md` and JPG plates because `SKILL.md` leaked rules inline).

### Router Refactor
- **`SKILL.md` (`104` -> `56` lines) & `gemini-web/SKILL.md` (`72` -> `51` lines):** Stripped inline rule dumps, exact numeric leaks, and duplicated checklists (including stale `4-7 words` copy inside `gemini-web/SKILL.md`); replaced with a strict **Mandatory Reading Gate**, required `Read:` evidence declaration before `Recipe:`, concise `Open When` table, and direct pointers to `references/*.md` + `scripts/`.

## [1.15.1] - 2026-12-31

Consistency patch aligning 4 minor drifts caught during cross-document audit:
- **Audio True Peak & Ducking (`references/sound_architecture.md`, `references/vo_directing.md`):** Locked `-16 LUFS / -2 dBTP` strictly to per-clip pre-mix normalization (`vo_assemble.py`) and **`-14 LUFS / -1.0 dBTP`** strictly to the final delivery master.
- **Reading Speed (`references/critic_rubric.md`):** Distinguished comfortable target (`<= 3.5 wps` warning in `preflight_check.py`) from hard fail floor (`> 4.2 wps` in `--read-check`).
- **`README.md` Gemini Web Stats:** Updated stale `65 files / 3.19 MiB / 276 plates / 31 boards` to **`71 files / 3.56 MiB / 279 plates / 34 boards`**.
- **Beat Tempo Range (`references/pacing_and_story.md`, `references/visual_storytelling.md`):** Aligned Tier 2 and keyword-beat text with `v1.15.0` (`1.5s - 4.0s` avg, rapid `0.5s - 1.2s` bursts).

## [1.15.0] - 2026-12-31

Established **Script-Driven Motion Grammar**, **8 Beat-to-Beat Kinetic Verbs**, **Layout-as-Keyframe Snapshot Rule**, **Long-Video (`3 - 10 min`) Density Budgets**, and proportional **`SPARSE_SCENE_BEATS`** detection.

### Script-Driven Rhythm & Anti-Appear-Stack
- **`references/pacing_and_story.md`:** Added **Script-Driven Mapping Hierarchy** (`Chapter -> Paragraph -> Sentence -> Keyword -> Pause`), **`Long Essay / Documentary (3 - 10 min)`** budget (`18-30` scenes & `90-130` beats per `6 min`, rapid **`0.5s - 1.2s` per-second beat bursts** balanced by holds), and **Script Clock Rule**.
- **`references/motion_and_transitions.md`:** Added **Transformation & Reaction Law** + **8 Beat-to-Beat Kinetic Verbs** (*Additive/Reveal* capped `<= 25%`; `>= 75%` must use *Kick/Knock-Out, Swap/Slot Recycle, Morph, Split, Absorb/Merge, Dive/Portal,* or *Erode/Strike/Peel*).
- **`references/framing_and_formats.md`:** Clarified that `L01 - L16` wireframes are **keyframe snapshots, NOT static PPT parking lots**.
- **`references/critic_rubric.md` & `scripts/preflight_check.py`:** Added **`PPT Appear-Stack / Zero-Reaction Beat`** trigger + `Avg sec/beat` & `Script Map` evidence fields; upgraded `SPARSE_SCENE_BEATS` to proportional **`duration / max(beats, 1) > 5.0s`** (`20.0s/beat` test added to `.github/scripts/verify_repo.py`).

## [1.14.0] - 2026-12-31

Added the **Anti-Wireframe & Long-Video Richness Gate** so agents cannot game strict text/slop checks by outputting bare `1px` outlined boxes, `[A] <-> [B]` flowcharts, and flat untextured voids on multi-minute videos.

### Visual Richness & Anti-Wireframe Enforcement
- **`references/critic_rubric.md`:** Added **`Wireframe Minimalism / Empty-Box Syndrome`** trigger to the Blind Visual Critic prompt and Negative Visual FAIL Triggers (flags bare `1px` box-and-arrow flowcharts, repeated identical per-act chrome, and `90%` blank outros).
- **`references/asset_sourcing.md`:** Added Section 5 (**Long-Video Richness Gate `> 90s`**): mandates mixing `2 - 3` asset channels (`Coded` + archival public-domain photos / primary-source screenshots / graded editorial illustrations / 2.5D depth) and bans flowchart/wireframe shortcuts.
- **`SKILL.md` & Package Sync:** Wired `Zero Wireframe Minimalism` into Step 4 Anti-Slop Motion Gate, rebuilt `gemini-web/` (`71` files `< 100`).

## [1.13.0] - 2026-12-31

Added studio-grade **AI/TTS Voice Mastering**, **BGM Mixing & Sidechain Ducking**, NLE quick recipes (DaVinci Fairlight, Premiere Pro, CapCut), final mix level targets, and **Altered/Synthetic Content** upload compliance.

### Audio Mastering & Post-Production Playbook
- **`references/vo_directing.md`:** Added Section 6 (**Studio AI/TTS Voice Mastering Chain**: `Pitch Shift +-0.5..1.0 st Formant ON -> Parametric EQ -> De-Esser -> Compressor -> True Peak Limiter`, exact EQ table, `-45..-50 dB` room tone bed, manual breath rhythm).
- **`references/sound_architecture.md`:** Added Section 6 (**BGM Mixing Chain**, **Vocal Pocket `1.5-3.0 kHz` EQ**, `<120 Hz` mono + `115-125%` stereo width, Glue Compressor, **Sidechain Ducking table**, DaVinci/Premiere/CapCut recipes, and Final Mix Level Targets summary).
- **`references/captions_and_thumbnails.md`:** Added Section 3 (**Platform Upload Metadata & Compliance**: Altered/Synthetic Content disclosure, honest title/thumbnail alignment, cross-episode structural variation).

## [1.12.0] - 2026-12-31

Added **`references/asset_sourcing.md`**, establishing a clear **5-Channel Asset Sourcing Matrix** and compositing playbook for mixing coded graphics, AI-generated imagery, real archival photos, primary-source screenshots, and B-roll footage.

### Asset Sourcing & Real-Media Integration
- **`references/asset_sourcing.md`:** Defines when to use and ban each channel (**Coded/Procedural**, **AI-Generated**, **Sourced Real Images/Archives**, **Primary-Source Screenshots** for `FACTS.md` evidence instead of fake retyped CSS boxes, and **Real Video/B-Roll**), plus a 4-step anti-slop compositing pass (`crop`, `multiply`/paper harmony, `B02`/`#camera`/`B08` motion motivation, optional 2.5D depth) and attribution/resolution safety rules (`24` docs in `references/`).
- **Docs & Package Sync:** Updated `SKILL.md`, `README.md`, `CHANGELOG.md`, and rebuilt `gemini-web/` (`71` files `< 100`).

## [1.11.0] - 2026-12-31

Tightened on-screen copy rules into a **Visual-First Zero-PPT Text Discipline** so narrated videos with subtitles never suffer from double-reading fatigue.

### Visual-First Copy & Text-Wall Gate
- **`references/video_copywriting.md`:** Added the **3-Channel Separation Rule** (Visual & Motion `80%-90%` / On-Screen Canvas Text = `0-3` last-resort keywords or single numbers / Subtitle & VO carry full spoken sentences), the **Last-Resort Text Test**, tightened caps (removed the old `8-14 words` sub-line loophole during VO + Subtitle mode), and Show-vs-Tell rewrite examples.
- **`references/critic_rubric.md`:** Added **`PPT Text Wall / Double-Reading`** check to the Blind Visual Critic prompt and Negative Visual FAIL Triggers.
- **`scripts/preflight_check.py`:** Added backward-compatible **`SLOP_TEXT_WALL`** `[WARN]` detector flagging non-subtitle `<h1-h4>`, `<p>`, and `<li>` canvas blocks with `> 8` words (ignores elements marked `data-subtitle`, `data-caption`, or `.subtitle`/`.caption` classes).
- **CI & Docs Sync:** Added `SLOP_TEXT_WALL` assertion (plus `data-subtitle` exclusion test) to `.github/scripts/verify_repo.py`, synced `SKILL.md`, `README.md`, and rebuilt `gemini-web/`.

## [1.10.0] - 2026-12-31

Added dedicated **2.5D Depth Stack, Multi-Plane Camera & Isometric Systems** documentation, deterministic JS/Python helpers, 6 engine-agnostic 2.5D production recipes, and a new procedural reference diagram (`assets/diagrams/depth_stack_25d.jpg`).

### 2.5D Architecture & Assets
- **`references/depth_and_25d.md`:** 5-Plane Depth Stack (`P0` to `P4`), perspective scale compensation (`zScaleComp`), deterministic `apply25DCamera()` multi-plane rig, pure-Python/Canvas haze blend fallback, 6 production 2.5D recipes (Paper-Cut Lightbox, 2.5D Photo Projection, Exploded Isometric/Axonometric, Editorial Card/UI Space, Pop-Up Cardstock Fold, Grease Pencil/HD-2D Hybrid), global cast-shadow grounding rules, Tier 3/4 engine notes, and Anti-Slop 2.5D Gate.
- **`assets/diagrams/depth_stack_25d.jpg` (`1600x960`, CC0):** Side-view 5-plane Z-stack frustum, parallax velocity bar chart, 30deg exploded isometric slabs, and grounding/anti-slop rules. Total verified assets: `278` -> **279 JPGs** (`23` docs in `references/`).
- **Cross-links & Gemini Web Build:** Synced `SKILL.md`, `README.md`, `references/motion_and_transitions.md`, `assets/ATTRIBUTION.md`, `gemini-web/`, and both distribution zips.

## [1.9.0] - 2026-12-31

Added **Narrative-to-Visual Alignment**, **Keyword-to-Beat Decomposition**, and **3-Tier Motion Hierarchy** (distinguishing continuous motion graphics from slow film cuts and choppy PPT slide decks), plus 2 new procedural reference diagrams and 3 backward-compatible `preflight_check.py` density warnings.

### Narrative Storytelling & Metaphors
- **`references/visual_storytelling.md`:** Added Narrative-to-Visual Mapping Matrix (8 clause types), Literal Cliché Ban List (lightbulb, rocket, padlock, glowing brain, handshake, stopwatch, magnifying glass, spinning globe), Keyword-to-Beat Decomposition walkthrough, No Orphan Props rule, Metaphor Consistency, and the Mute Test.
- **2 Procedural Reference Diagrams (`assets/diagrams/`, CC0):** Added `density_curve_film_ppt_mg.jpg` (30s timeline anatomy: Film vs PPT vs True Motion Graphics) and `visual_metaphor_map.jpg` (cliché vs metaphor pairs + 10.5s keyword-to-beat breakdown). Total verified assets: `276` -> **278 JPGs** (`22` docs in `references/`).

### Motion Density, Beats & Verification
- **`references/pacing_and_story.md`:** Added **3-Tier Motion Hierarchy** (Macro Scene Cut vs Intra-Scene Beat vs Micro-Motion Alive Layer), **Transition & Scene Density Budget Table** (`15-30s` Reels/Shorts, `45-60s` Explainer, `45-60s` Vox/Data Story), and Anti-PPT / Anti-Static-Paragraph / Anti-Overcut Laws.
- **`references/motion_and_transitions.md`:** Split `T01 - T16` into **Heavy Full-Stage Transitions** vs **Light/Continuity/Impact Moves**, added When NOT to Use a Transition, and added **`B01 - B12` Intra-Scene Beat & Keyword-Triggered Motions** (plus Anti-Wobble Rule).
- **`references/critic_rubric.md` & `scripts/preflight_check.py`:** Added Mute Test, Orphan Props, and PPT/Static Paragraph checks to the Blind Visual Critic and Evidence-Before-Claim block, plus 3 backward-compatible `[WARN]` checks (`PPT_UNIFORM_CADENCE`, `TRANSITION_HEAVY_OVERLOAD`, `SPARSE_SCENE_BEATS`).

## [1.8.0] - 2026-12-30

Expanded visual style coverage to **160 art styles** (`+20` new formats `#141 - #160` covering silent film, scratch film, double exposure, telestrator, light table, broadcast news, crayon/pen-wash/one-line/sketchnote, pop-up book, paper-cut lightbox, brick toy, tilt-shift, spreadsheet cinema, PCB traces, microscope, transit diagram, satellite briefing, and crowd simulation) and absorbed 5 high-impact pipeline features inspired by code-film workflows while staying lightweight and Gemini-Web compatible.

### Visual Expansion (`140` -> `160` Styles, `256` -> `276` JPGs)
- **`references/160_art_styles.md`:** Renamed from `140_art_styles.md`; added Board 17 (`#141 - #150`) and Board 18 (`#151 - #160`) plus 4 new pairing examples.
- **20 New Reference Plates (`assets/styles/141..160_*.jpg`, `640x420`, CC0):** Procedural high-craft plates visually inspected across 2 contact sheets (`158/160` JPGs + `#103-#104` text recipes; total verified assets: **276 JPGs**).
- **Gemini Web Edition Rebuilt (`gemini-web/` + `noslop-motion-gemini-web.zip`):** Updated to **31 labeled boards** covering all 276 plates (`65` files `< 100` limit, `3.19 MiB`).

### Pipeline & Directing Upgrades
- **Karplus-Strong Melody & Cue Check (`scripts/audio_synth.py`, `examples/melodic_cues_example.json`):** Added optional `notes` sequencer (`pluck`, `marimba`, `bell`, harmonic `bass`, `pad`), `20-120 Hz` low-end mud guard, and `--cue-check` (`<= 45ms` frame-sync check).
- **Subtitles & Optional ASR (`scripts/vo_assemble.py`):** Added `--emit-srt`, `--emit-vtt`, `--caption-max-chars`, optional `caption_text` (digits vs spelled TTS words), and optional `--verify-asr` (Whisper check when installed, clean skip otherwise).
- **DOM Readability, Fast Post-Grain & Blackdetect (`scripts/render.mjs`, `scripts/render_py.py`):** Added `--read-check` (clipping, `9:16` safe zones, reading speed), `--post-grain <0..25>` FFmpeg grain pass, and automatic post-render `blackdetect` verification.
- **Directing & Verifiable Facts (`references/pacing_and_story.md`, `sound_architecture.md`, `vo_directing.md`, `captions_and_thumbnails.md`, `critic_rubric.md`):** Added Anti-Cliche 3-Structure Treatment, Benchmark Discipline, Medium-Native Peak Move, and `FACTS.md` citation rule; synced `140` -> `160` mentions across all reference docs.

## [1.7.0] - 2026-12-30

Added a dedicated **`gemini-web/`** edition and flat-root **`noslop-motion-gemini-web.zip`** engineered to pass all **Gemini Web Skills** (`gemini.google.com -> Customize -> Skills -> Upload`) validation gates.

### Gemini Web Native Edition (`gemini-web/` + `noslop-motion-gemini-web.zip`)
- **Strict Google Support `17094296` Compliance:** Placed `SKILL.md` directly at the package root (`name: noslop-motion` kebab-case, colon-free single-line `description`), removed disallowed extensions (`.mp4`, `.ttf`, `.mjs`, `.gitignore`, extensionless `LICENSE`), removed external URL strings from `.py` scripts, and kept total file count at **`62` files** (`< 100` limit) and **`2.97 MiB`** (`< 100 MB` limit; largest file `162.9 KiB`).
- **29 Labeled Contact-Sheet Boards (`gemini-web/assets/boards/*.jpg`):** Consolidated all `256` verified visual reference plates (`16` style boards, `4` master boards, `4` character boards, `1` motion board, `1` layout wireframe board, `1` lighting board, `1` texture board, `1` camera shot-scale diagram) with zero broken internal paths.
- **System TrueType Font Fallback (`scripts/render_py.py`):** Upgraded `load_fonts()` to auto-discover installed Linux system TrueType fonts (`Liberation`, `Noto`, `DejaVu`, `FreeFont`) whenever bundled `.ttf` binaries are omitted.

## [1.6.0] - 2026-12-30

Added the **Mandatory User Preview Gate** and converted `#56` / `#57` into `MIX-ONLY` active ingredients (`140/140` usable styles).

### User Preview Gate & Full 140-Style Pantry
- **Mandatory User Preview Gate (`SKILL.md`, `references/critic_rubric.md`, `README.md`):** Upgraded the pre-render workflow to a 6-step loop requiring agents to present the Critic-approved `qa_sheet.jpg`, 1-line `Recipe`, and draft VO script (plus playable `scene.html`) to the user *before* burning TTS quota or full MP4/3D renders (and still requiring `qa_sheet.jpg` alongside final MP4s in direct/autonomous mode).
- **`MIX-ONLY` Upgrade for `#56` & `#57` (`references/140_art_styles.md`, `references/character_rigging.md`):** Replaced `AVOID` bans on `#56 Corporate Memphis` and `#57 Dark Bento` with `MIX-ONLY` cross-mixing instructions so all 140 styles serve as active raw ingredients when stripped of lazy SaaS defaults.

## [1.5.0] - 2026-12-30

Added hard anti-slop enforcement gates and a **Blind Visual Critic** rubric to counter LLM self-evaluation bias.

### Strict Enforcement & Blind Critic
- **Hardened `scripts/preflight_check.py`:** Added `--strict` mode (warnings fail with `EXIT=1`) plus automatic error checks for default dark-slate slop (`SLOP_DEFAULT_BG`: `#0F172A`, `#1E293B`), em dashes (`SLOP_EM_DASH`), forbidden AI buzzwords (`SLOP_BUZZWORD`), and consecutive `data-layout="LNN"` / `data-transition="TNN"` repeats (`LAYOUT_REPEAT`, `TRANSITION_REPEAT`).
- **Blind Visual Critic Rubric (`references/critic_rubric.md`):** Added a copy-ready independent reviewer prompt (receives only `qa_sheet.jpg`), Negative Visual FAIL Triggers, the minimum 1-revision rule, and the Evidence-Before-Claim delivery block (21 total docs in `references/`).
- **Workflow Integration (`SKILL.md`, `README.md`):** Wired `--strict` preflight and `references/critic_rubric.md` into Step 3 and Step 4.

## [1.4.0] - 2026-12-30

Added **25 visually verified procedural reference JPGs** completing visual plates for Lighting, Surface Finishes, and Cinematography Shot Scales (total verified assets: `231` -> **256 JPGs**).

### New Procedural Visual Assets (CC0)
- **12 Lighting Setup Plates (`assets/lighting/lt01..lt12_*.jpg`, `640x420`):** Analytic ray-cast matte sphere studies for `LT01 Chiaroscuro Key-Only` through `LT12 Zero-Shadow Flat Print`, linked directly in `references/lighting_and_atmosphere.md`.
- **12 Surface & Texture Swatches (`assets/textures/tx01..tx12_*.jpg`, `640x420`):** Procedural close-up swatches rendered from exact numeric recipes (`TX01 Cotton Paper Grain` through `TX12 Bayer 4x4 Ordered Dither`), linked directly in `references/surface_and_textures.md`.
- **1 Shot-Scale Diagram (`assets/camera/shot_scales_ecu_ews.jpg`, `1280x420`):** Side-by-side comparison of `ECU`, `CU`, `MCU`, `MS`, `WS`, and `EWS`, linked in `references/cinematography_and_editing.md`.
- **Docs & Attribution Sync:** Updated `SKILL.md`, `README.md`, and `assets/ATTRIBUTION.md`.

## [1.3.0] - 2026-12-30

Completed the remaining 7 production anatomy pillars across **6 new reference docs** (20 total in `references/`) and a multi-episode design-token harness (`examples/motion_bible_example.json`).

### Complete Production Anatomy Additions
- **Lighting & Atmosphere (`references/lighting_and_atmosphere.md`):** Added 12 lighting setups (`LT01 Chiaroscuro Key-Only` through `LT12 Zero-Shadow Flat Print`) with contrast ratios, 2D CSS/SVG/Canvas translations, Tier 3/4 parameters, and the 4-rule Anti-Slop Lighting Gate.
- **Cinematography & Editing (`references/cinematography_and_editing.md`):** Added 6 shot scales (`ECU` - `EWS`) with `9:16` adaptations, 5 lens equivalents + camera angles, Walter Murch's Rule of 6, Eye-Trace Continuity, No Same-Scale Adjacent Cut, and 180-degree axis rules.
- **Surface & Texture Recipes (`references/surface_and_textures.md`):** Added 12 exact numeric copy-ready finishes (`TX01 Cotton Paper Grain` through `TX12 Bayer 4x4 Ordered Dither`) with tile sizes, blend modes, opacities, and the Texture Restraint Rule.
- **Sound Architecture (`references/sound_architecture.md`):** Added BPM-to-mood mapping (`72 - 144 BPM`), 5-stage energy arc, 3-layer sound design formula (`Sub + Transient + Air`), and J-cut / L-cut audio bridge targets.
- **Captions & Thumbnail Anatomy (`references/captions_and_thumbnails.md`):** Added editorial dynamic caption limits (`16:9` / `9:16` / `1:1`), SRT/VTT workflow from `vo_timeline.json`, `160px` thumbnail legibility test, `4:5` / `1:1` Reels cover safe crop, and banned thumbnail slop.
- **Motion Bible & Series Tokens (`references/motion_bible.md` + `examples/motion_bible_example.json`):** Added a reusable series-consistency schema locking palette, typography, physics, signature transitions, lighting, textures, VO targets, safe zones, and anti-slop locks across 10-50 episodes.
- **Skill & README Sync:** Updated `SKILL.md` (13 shelves, 1-line recipe includes `Light/Tex: [LTNN/TXNN]`) and `README.md` (`20 reference docs`).

## [1.2.0] - 2026-12-30

Expanded the composition and transition shelves with **16 Anti-Slop Layout Blueprints (`L01 - L16`)**, 16 Swiss-editorial layout wireframe JPGs, the **Anti-Slop Layout Gate**, and **16 Cinematic & Editorial Transitions (`T01 - T16`)**.

### Layout Blueprints & Visual Wireframes (`L01 - L16`)
- **16 Anti-Slop Layout Blueprints (`references/framing_and_formats.md`):** Replaced the 6-item list with a 16-entry blueprint table (`L01 Asymmetric 6-Col Swiss` through `L16 Offset Corner Index`) defining grid proportions, `9:16` vertical adaptation rules, and wireframe asset paths while keeping `16:9` / `9:16` / `1:1` platform safe-zone specs intact.
- **16 Layout Wireframe Assets (`assets/layouts/`):** Bundled 16 architectural wireframe reference JPGs (`l01_swiss_6col.jpg` through `l16_corner_index.jpg`, `640x360`), bringing verified visual assets from `215` to **231 JPGs** (`138` styles + `31` masters + `34` characters + `12` motion storyboards + `16` layout wireframes).
- **Anti-Slop Layout Gate:** Added three mandatory composition rules: **No-Repeat Law** (never repeat the same `LNN` layout on 2 consecutive scenes), **Minimum Whitespace Floor** (`>= 30%` uncluttered breathing area, with explicit exceptions for `#64 Maximalism`, `#72 Madhubani`, and `L12` paired with a high-contrast anchor band), and **Banned Slop Layouts** (dead-center rounded title boxes, 3 identical horizontal icon+title+text cards, centered bullet lists, uniform scene-wide navbar/header chrome).

### Cinematic & Editorial Transitions (`T01 - T16`)
- **16 Coded Transitions (`references/motion_and_transitions.md`):** Upgraded Section 2 from 7 transitions to 16 transitions (`T01 Solid Shutter Wipe` through `T16 Hard Cut on Action / Beat`) with deterministic code mechanics, duration ranges, and style/school pairings while preserving Physics & Easing, 2D Camera Grammar, and `MG01 - MG12`.
- **Anti-Monotony Transition Rotation Rule:** Added strict rotation discipline blocking default `opacity` cross-dissolves, disallowing consecutive `TNN` repeats or more than 2 uses of any non-hard-cut transition in a 30s video, and aligning transition durations to the active `MGNN` choreography school.

### Skill & Repository Documentation
- **Recipe & Pantry Updates (`SKILL.md`, `README.md`):** Updated Shelf 2 (`T01 - T16`), Shelf 4 (`L01 - L16` + `assets/layouts/`), Step 1 1-line recipe format (`Layout: [LNN/LNN...]` and `Transitions: [TNN/TNN...]`), Step 4 Anti-Slop Gate, and README asset totals (`231 verified JPGs`).

## [1.1.0] - 2026-12-30

Added the **Anti-Slop VO & TTS Directing System** for beat-locked, broadcast-normalized narration without timing drift or karaoke subtitles.

### Voiceover Directing & Assembly System
- **Studio VO Directing Guide (`references/vo_directing.md`):** Added practical direction covering Indonesian (`2.2 - 2.6 wps`) and English (`2.4 - 2.8 wps`) WPM budgets, `15% - 25%` runtime breath air (`0.25s - 0.8s` pre-cut air), Short-Long-Short spoken-first writing rules, TTS number/unit spelling, non-karaoke VO-vs-screen split, per-act synthesis workflows (`locked` vs `vo-first`), TTS directing recipes by act role (`hook`, `editorial`, `proof`, `closer`), and broadcast mixing targets (`75 Hz` HPF, 2-pass EBU R128 `-16 LUFS` / `-2 dBTP`, `-12 dB` auto-ducking, `-14 LUFS` master).
- **Deterministic VO Linter & Assembler (`scripts/vo_assemble.py`):** Added zero-third-party-dependency Python 3 stdlib + FFmpeg/ffprobe CLI supporting:
  - `--check-script`: dry-run script linter (zero audio files needed) catching WPM window overflows, raw unspelled digits/symbols/units (`\d`, `%`, `fps`), forbidden AI buzzwords, em dashes/emoji, and karaoke duplication (`screen_anchor` repeating `> 70%` of `spoken_text`).
  - `--mode locked` and `--mode vo-first`: ingests WAV/MP3/M4A or raw signed-16-bit PCM (`raw_pcm_rate: 24000`, e.g., Gemini TTS `audio/L16;rate=24000`), resamples to `48000 Hz`, applies `75 Hz` high-pass filter, trims head/tail silence, normalizes each clip via 2-pass EBU R128 (`-16 LUFS`, `-2 dBTP`), fits locked windows with pitch-preserving `atempo` (`<= --max-tempo 1.15`, or exits `1` with exact words-to-cut guidance), or arranges sequentially with `--gap 0.45` and emits exact act cut timestamps via `--emit-timeline`.
- **Example Manifest (`examples/vo_script_example.json`):** Added a 6-act `30s` reference VO manifest demonstrating both WAV and raw `24000 Hz` PCM clip entries and passing `--check-script` with zero errors and zero warnings.
- **Documentation Updates (`SKILL.md`, `README.md`):** Updated Shelf 6 (`Audio & VO Sync`), Step 3 optional VO lint/assembly workflow, script count (`5 scripts`), and reference doc count (`14 reference docs`).

## [1.0.0] - 2026-12-30

Initial public release of `noslop-motion`, a code-native, engine-agnostic art direction and motion graphics cooking skill for AI coding agents.

### Pantry Shelves & Raw Ingredients (13 Shelves, 258 Ingredients)
- **Visual Art Styles (140):** Added `references/140_art_styles.md` covering 140 distinct visual styles with the 2-3 ingredient mixing law (1 Structural Base + 1 Surface Flavor + 1 Optional Motion Spice; `#56` and `#57` reserved as anti-patterns).
- **Master Artists (50):** Added `references/50_master_artists.md` cataloging 50 film title, graphic design, print, and motion directors (`M01`-`M50`).
- **Character Systems (56):** Added `references/character_rigging.md` covering 22 code-native 2D rigs (`C01`-`C22`), 10 3D/DCC archetypes (`C23`-`C32`), 8 master-signature styles (`C33`-`C40`), and 16 game, streaming, and hybrid pipelines (`C41`-`C56`) with a Style-to-Skeleton mapping matrix.
- **Motion Choreography Schools (12):** Added `references/motion_and_transitions.md` defining 12 choreography schools (`MG01`-`MG12`), physics profiles (`easeOutExpo`, `hardSnap`, `12fps`), 7 non-slop transitions, and 2D `#camera` grammar.
- **Supporting Direction Shelves:** Added `references/pacing_and_story.md`, `references/framing_and_formats.md`, `references/explainer_primitives.md`, `references/typography_pantry.md`, `references/color_palettes.md` (14 WCAG AA hex palettes + 60-30-10 rule), `references/video_copywriting.md`, `references/svg_motif_bank.md`, `references/code_primitives.md` (10 deterministic Canvas/JS algorithms), and `references/engine_adapters.md` (4-tier backend playbooks and Anti-Slop 3D/DCC Gate).

### Verified Visual Assets & Offline Fonts
- **215 Audited Visual Reference JPGs (`<= 640px`):** Bundled `138` art style plates (`assets/styles/`), `31` master plates (`assets/masters/`), `34` character reference plates (`assets/characters/`), and `12` 3-beat motion choreography storyboards (`assets/motion/`), all documented in `assets/ATTRIBUTION.md`.
- **Bundled SIL OFL 1.1 Offline Fonts:** Bundled `Space Grotesk` (Regular, Bold), `Instrument Serif` (Regular), and `Space Mono` (Regular, Bold) in `assets/fonts/` with `assets/fonts/fonts.css` and `assets/fonts/OFL_LICENSES.txt` so headless and offline renders never fall back to system defaults.

### Pipeline Scripts & Mandatory Pre-Render QA Loop
- `scripts/preflight_check.py`: Python 3 stdlib static validator that blocks `Math.random()`, `requestAnimationFrame`, `<feTurbulence>`, `backdrop-filter: blur`, missing `window.renderAt(t)`, and pacing gaps.
- `scripts/render.mjs`: Zero-npm-dependency parallel headless Chrome CDP to FFmpeg renderer with `--aspect 16:9 | 9:16 | 1:1`, custom `--width`/`--height`, and 9-frame `--contact-sheet` preview generation.
- `scripts/render_py.py`: Pure-Python Pillow + FFmpeg fallback renderer and contact-sheet generator for Chrome-less environments (Gemini Web, ChatGPT Code Interpreter).
- `scripts/audio_synth.py`: 48kHz stereo WAV procedural sound-design synthesizer with 9 SFX (`slam`, `click`, `swish`, `paper_tear`, `retro_click`, `chime`, `snare`, `riser`, `tape_stop`), 5 grooves, room tone, and `--vo` auto-ducking.
- **Reference Harness & Cue Schemas:** Included `examples/reference_engine.html`, `examples/cues_example.json`, and `examples/vo_timestamps_example.json`.

### Flagship Showcase Promos
- Added `examples/showcase/noslop_motion_promo_16x9.mp4` (`1920x1080`, 24fps, 32s) and `examples/showcase/noslop_motion_promo_9x16.mp4` (`1080x1920`, 24fps, 32s), plus preview strips `examples/showcase/promo_16x9_preview.jpg` and `examples/showcase/promo_9x16_preview.jpg`, cooked from raw pantry ingredients with Indonesian Gemini TTS narration and auto-ducked procedural SFX.
