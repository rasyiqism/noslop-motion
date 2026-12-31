# Framing, Composition & Multi-Format Safe Zones

Break the **Centered-Text Syndrome** (putting every headline dead-center inside a box). Alternate deliberate compositions across scenes and respect platform safe zones.

---

## 1. 16 Anti-Slop Layout Blueprints (`L01 - L16`)

Inspect only the chosen wireframe JPGs in `assets/layouts/` (`640x360`) before coding. Alternate blueprints across scenes so no two cuts share the same structural silhouette.

> **Keyframe Snapshot Rule (NOT Static Parking Lots):** Each `L01 - L16` blueprint represents **one peak composition snapshot**, NOT a PowerPoint template of empty boxes to fill one-by-one (*appear -> pause -> appear -> pause -> wipe*). Inside a scene, recycle slots (`Swap`), push old elements out (`Kick`), divide one hero block into two (`Split`), morph geometry (`Morph`), or fly the camera through (`Dive`). See the **8 Beat-to-Beat Kinetic Verbs** in `references/motion_and_transitions.md`.

| Code | Layout Blueprint | Structure & Grid Proportions | 9:16 Vertical Adaptation | Asset |
|---|---|---|---|---|
| `L01` | **Asymmetric 6-Col Swiss** | Giant index or stat pinned in cols 1-2 (`left: 4%`, `width: 28%`), editorial copy in cols 3-5 (`left: 37%`, `width: 44%`), col 6 kept open as breathing rail with `1px` hairline rules | Stack into 2 vertical zones: upper index band (`top: 220px`, `22%` height) over lower left-aligned copy block (`left: 64px`, right `150px` clear) | `assets/layouts/l01_swiss_6col.jpg` |
| `L02` | **Hard Split 50/50** | Two equal halves split by a `4px - 6px` solid ink divider (`left: 50%`); dark vs light contrast for Problem vs Solution, Old vs New, or Code vs Visual | Flip vertical seam into a horizontal `50/50` split (`top: 50%`), keeping text strictly below `220px` top and above `360px` bottom dead zones | `assets/layouts/l02_split_50_50.jpg` |
| `L03` | **Asymmetric Split 70/30** | Dominant visual or diagram canvas on `70%` paired with a narrow `30%` editorial caption rail separated by a crisp `3px - 4px` ink rule | Flip to top `62%` hero visual over bottom `38%` editorial rail anchored cleanly above the `360px` bottom dead zone | `assets/layouts/l03_split_70_30.jpg` |
| `L04` | **Extreme Scale Contrast** | Monumental `280px - 420px` hero word, glyph, or number dominating center-left paired with `22px - 28px` monospace metadata pinned to opposite corners | Scale hero glyph to `220px - 320px` at mid-frame (`top: 32%`) with crisp `28px - 34px` corner metadata inside top-left (`y: 230px`) and lower-left (`y: 1500px`) safe bounds | `assets/layouts/l04_scale_contrast.jpg` |
| `L05` | **Negative Space `Ma` > 60%** | Single stark focal anchor positioned off-center (`25% - 35%` footprint) inside vast uncluttered paper or ink ground (`#11 Sumi-e`, `#28 Suprematism`, `#42 Minimalism`) | Place compact focal anchor in the upper-middle third (`top: 28% - 48%`) surrounded by `>= 65%` open ground, clearing the bottom `360px` zone | `assets/layouts/l05_negative_space.jpg` |
| `L06` | **Diagonal Axis Tension** | Frame sliced along an `18deg - 28deg` diagonal axis (`clip-path: polygon(...)`) with opposing grounds and intersecting kinetic bars (`#27 Futurism`, `#29 Constructivism`, `#37 Hard-Edge`) | Steepen diagonal cut to `25deg - 35deg` through vertical midpoint so upper-left and lower-right blocks clear platform HUD zones | `assets/layouts/l06_diagonal_tension.jpg` |
| `L07` | **Frame-Within-Frame** | Primary visual or copy nested inside a crisp inner border (retro OS window, blueprint frame, architectural arch, or newspaper column) set within a `10% - 14%` outer margin | Tall vertical inner window (`width: 82%`, `top: 240px` to `bottom: 390px`) with explicit titlebar or rule border and clear outer margin | `assets/layouts/l07_frame_in_frame.jpg` |
| `L08` | **Full-Bleed Poster Edge** | Oversized display typography or graphic bars intentionally bleeding/cropping across left, right, or top viewport edges (`105% - 115%` width) for Swiss poster tension | Stack 3-4 edge-bleeding display lines (`140px - 200px`, tight `0.88` leading) spanning full `1080px` width between `y: 240px` and `y: 1480px` | `assets/layouts/l08_poster_bleed.jpg` |
| `L09` | **Editorial Z-Flow** | Three-point eye path: hook/kicker top-left (`cols 1-3`), connecting diagram or vector arrow across diagonal midpoint, thesis/payoff anchored bottom-right (`cols 4-6`) | Compress Z-path into tall S-flow: top-left hook (`y: 240px`), central visual bridge (`y: 680px`), lower-left/center payoff (`y: 1280px`, right `150px` clear) | `assets/layouts/l09_editorial_zflow.jpg` |
| `L10` | **Stacked Monumental Bands** | Three asymmetric full-bleed horizontal bands (`22% / 48% / 30%` height) divided by `3px - 5px` ink rules, alternating ground polarity and type scale | Keep 3 full-width bands with asymmetric heights (`24% / 44% / 32%`) and pad top band (`+220px`) and bottom band (`+360px`) safe offsets | `assets/layouts/l10_stacked_bands.jpg` |
| `L11` | **Full-Bleed Data Band** | Concise 1-line upper thesis (`top: 8% - 22%`) above a wide edge-to-edge stepped chart, sparkline, or metric band (`height: 55%`) with crisp axis callouts | Place 2-line thesis header (`y: 230px - 440px`), expand chart into horizontal bars or stepped data band (`y: 500px - 1380px`, keeping right `150px` clear for labels) | `assets/layouts/l11_data_band.jpg` |
| `L12` | **Archival Pinboard Collage** | Layered slightly angled clippings (`-3deg` to `+4deg`), archival photos, and index cards pinned to paper ground, unified by 1 high-contrast anchor strip (`MG06`, `#48 Grunge`) | Cascade 2-3 slightly angled clippings vertically along left/center (`x: 64px - 900px`) anchored by a solid high-contrast caption bar across the middle third | `assets/layouts/l12_archival_pinboard.jpg` |
| `L13` | **L-Frame Caption Anchor** | Large upper-right hero media viewport (`width: 72%`, `height: 74%`) framed by a continuous L-shaped left metadata rail and bottom editorial caption bar | Place hero media across top safe width (`y: 220px - 1080px`) paired with a left vertical accent rail and lower caption shelf (`y: 1120px - 1500px`) | `assets/layouts/l13_l_frame.jpg` |
| `L14` | **Comic Gutter Multi-Panel** | Three asymmetric framed story panels (e.g., 1 tall left `42%` + 2 stacked right `58%`) separated by thick `8px - 12px` solid ink gutters for sequential beats (`MG02`, `#40 Pop Art`) | Stack 3 unequal horizontal strips (`34% / 26% / 40%` inside safe height) divided by `10px` black gutters, revealing panels in staggered `12fps` beats | `assets/layouts/l14_comic_panels.jpg` |
| `L15` | **Rule-of-Thirds Hero** | Implicit `3x3` grid placing the primary hero silhouette or object on a `(33%, 33%)` or `(67%, 33%)` power intersection, balanced by offset copy in the opposite third | Lock hero focal point to upper-left or upper-right third intersection (`y: 540px - 760px`) and anchor headline directly below on the lower third (`y: 1100px - 1440px`) | `assets/layouts/l15_rule_of_thirds.jpg` |
| `L16` | **Offset Corner Index** | Oversized chapter index (`01`, `02`, `A1` at `160px - 240px`) anchored hard top-left (`left: 4%`, `top: 6%`) paired with crisp lower-right thesis copy and hairline divider | Anchor oversized index top-left (`x: 64px`, `y: 230px`) with a horizontal hairline separating it from a clean lower-left/center thesis block (`y: 920px - 1480px`) | `assets/layouts/l16_corner_index.jpg` |

---

## 2. Anti-Slop Layout Gate

Before rendering any multi-scene timeline, verify all 3 layout laws:

- **No-Repeat Law:** Never use the same `LNN` layout on 2 consecutive scenes. Alternate structural axes (for example, `L03 Split 70/30` -> `L05 Negative Space` -> `L11 Full-Bleed Data Band`) so every cut resets eye position and hierarchy.
- **Minimum Whitespace Floor:** Keep `>= 30%` uncluttered breathing area on every frame so type and silhouettes read instantly at 24fps. Explicit exceptions: `#64 Maximalism`, `#72 Madhubani`, and `L12 Archival Pinboard Collage` (which must still carry a solid high-contrast anchor band for legible copy).
- **Banned Slop Layouts:** Never ship a dead-center title trapped inside a rounded box, 3 identical horizontal `icon + title + text` cards, a centered bullet list, or uniform persistent navbar/header chrome repeated across every scene.
- **Break-the-Rectangle Law (Anti-Sticker-Box / Zero PPT Shapes):** Never paste illustrations, photos, or screenshots as floating square/rectangular sticker boxes centered on solid backgrounds across `>= 2` consecutive shots. Rotate at least these **4 non-box treatments**:
  1. **Full-Bleed World (`100%` canvas):** Edge-to-edge art/photo with `#camera` pan/zoom (zero floating card border).
  2. **Cutout / Masked Silhouette:** Isolate the subject onto textured paper/ink ground so it lives *inside* the world.
  3. **Text-and-Subject Overlap (2.5D Z-Depth):** Pass bold display type *behind* or across the foreground subject boundary (`references/depth_and_25d.md`).
  4. **Irregular / Torn-Edge / Diagonal / Iris Mask:** Use `polygon(...)`, circular iris, or `12fps` torn-paper deckle edges instead of plain centered rectangles.

---

## 3. Aspect Ratio & Platform Safe-Zone Specs

Pass `--aspect 16:9`, `--aspect 9:16`, or `--aspect 1:1` to `scripts/render.mjs`. Your `scene.html` stage must read `?render=1&w=<W>&h=<H>` (or design natively for the target aspect ratio).

| Format | Native Stage (`px`) | Fast Render (`px`) | Safe Margins (Keep Critical Text Inside!) |
|---|---|---|---|
| **`16:9` Landscape** (YouTube, Presentation, Web) | `1920 x 1080` | `1280 x 720` | Top/Bottom: `64px`, Left/Right: `80px` |
| **`9:16` Vertical** (Reels, TikTok, Shorts) | `1080 x 1920` | `720 x 1280` | **Top: `220px`** (status/search bar), **Bottom: `360px`** (caption/username), **Right: `150px`** (like/comment/share icons), Left: `64px` |
| **`1:1` Square** (Instagram / LinkedIn Feed) | `1080 x 1080` | `720 x 720` | All sides: `72px` |

### Vertical (`9:16`) Adaptation Rules
- **Stack vertically, never shrink a 16:9 layout:** Turn horizontal 2-column splits into top/bottom splits.
- **Bigger relative typography:** Minimum body/subtitle size `38px` (on `1080x1920`), headlines `110px - 180px`, max 3-4 words per line so eyes never scan wide horizontally.
- **Respect the TikTok/Reels Dead Zone:** Never place subtitles, badges, or punchlines in the bottom `360px` or right `150px` strip of a `1080x1920` frame.
