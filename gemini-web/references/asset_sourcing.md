# 5-Channel Asset Sourcing & Real-Media Compositing Guide

Studio-grade motion graphics (Vox, Johnny Harris, Lemmino, editorial essays) rarely rely on 100% hand-coded shapes alone. Pick the **right asset source** for each beat's narrative job so proof looks trustworthy, illustrations feel intentional, and nothing looks pasted-on.

---

## 1. The 5-Channel Asset Sourcing Matrix

| Channel | Best For (Use Here) | Never Use For (Ban) | Mandatory Anti-Slop Treatment |
|---|---|---|---|
| **1. Coded / Procedural** (`SVG / Canvas / 3D`) | Charts, proportional bars, system diagrams, kinetic type, transitions (`T01-T16`), route maps, rigged characters (`C01-C22`) | Real-world portrait evidence, fake-retyped news/journal headlines pretending to be screenshots | Match `60-30-10` palette, shared grain tile, crisp hard-edged strokes |
| **2. AI-Generated** (image / video gen) | Editorial spot illustrations, abstract metaphors, tactile backgrounds, surreal concept scenes | **Factual proof, breaking news, real named people, exact charts/text/UI screenshots** | Crop to `LNN` frame, lock 1 consistent style prompt across the whole video, color-grade into the video palette (duotone / halftone / paper multiply) |
| **3. Sourced Real Images / Archives** (Wikimedia, Openverse, NASA, public domain, licensed stock) | Historical figures, documentary photos, museum prints, authentic maps, real hardware/objects | Watermarked previews, blurry low-res thumbnails, generic corporate stock clichés (handshakes, glowing laptops) | Strip distracting backgrounds for 2.5D Ken Burns (`depth_and_25d.md`), apply `TX01` grain + consistent print offset shadow |
| **4. Primary-Source Screenshots** (news headlines, peer-reviewed papers, PDFs, official posts, charts) | **Core evidence (`FACTS.md`)**: proving a study, date, quote, policy, or real number exists | Retyping real journals/news as flat fake CSS cards stamped `VERIFIED` | Tight crop to the exact headline/sentence, keep original typography authentic, animate **`#camera` push-in** + **`B02` highlighter sweep** on the key phrase |
| **5. Real Video / B-Roll Footage** | Brief atmospheric texture (`1.5 - 4.0s`), documentary proof clips, real motion demonstrations | Raw ungraded full-screen stock clips breaking the video's art direction | Grade to match palette (desaturate/duotone), optional `12fps` stepped playback for tactile/zine styles, frame inside `clip-path` or `LNN` cutout |

---

## 2. The Golden Rule: Proof vs Concept

- **Factual Proof & Citations** -> MUST use **Channel 4 (Primary-Source Screenshot)** or **Channel 3 (Real Archival Photo / Video)**, logged with source URL and date in `FACTS.md`.
- **Structure, Data, Relationships & Motion** -> MUST use **Channel 1 (Coded / Procedural)**.
- **Concept, Mood & Custom Illustration** -> May use **Channel 2 (AI-Generated)**, always color-graded and framed to match the chosen recipe.

Never substitute AI-generated fakes when real evidence exists, and never hand-code a flat mock box pretending to be a famous paper or news article when a real cropped screenshot conveys instant authority.

---

## 3. Compositing Real Screenshots, Photos & B-Roll So They Never Look Pasted-On

Drop every external asset (`Channels 2, 3, 4, 5`) through this **4-step integration pass**:

1. **Tight Crop & Frame Discipline:** Crop out browser chrome, cookie banners, ads, and sidebars. Place inside an intentional `LNN` frame or crisp `2px` inked border with hard offset shadow (`6px 6px 0 #141416`, zero blurred SaaS drop shadow).
2. **Palette & Paper Harmony:** On light paper palettes, blend white screenshots slightly using `mix-blend-mode: multiply` over the cotton paper ground (`#F4F0E8`) so they sit *inside* the paper instead of glaring pure `#FFFFFF`. On dark grounds, add a crisp `1-2px` warm-ink frame or low-opacity paper grain pass.
3. **Motion Motivation (`B01 - B12`):** Never park a static screenshot for `5s`. Drive attention immediately with:
   - **`B02` Highlighter Sweep:** Accent strip (`scaleX(0 -> 1)`) sliding behind the exact quoted phrase.
   - **`B07` / `#camera` Push-In:** Zoom smoothly from full header (`1.0x`) straight into the key sentence/stat (`1.6x - 2.2x`).
   - **`B08` Focus Dim:** Dim surrounding lines to `0.30` opacity while the active quote stays razor sharp.
4. **Depth Layering (Optional 2.5D):** For archival photos (`Channel 3`), split subject foreground (`P3`, `1.0x`) from background (`P1`, `0.3x`) for restrained documentary parallax (`references/depth_and_25d.md`).

---

## 4. Attribution, Resolution & Safety Checklist

- **Source Log (`FACTS.md` / `ATTRIBUTION.md`):** Record source title, creator/publication, license (Public Domain, CC0, CC BY, Editorial Fair Use), and URL for every external asset.
- **Zero Watermarks & Resolution Floor:** Reject any image with visible watermarks or `< 800px` wide when displayed full-bleed on `1080p`.
- **Single-Style Consistency for AI Assets:** When mixing multiple AI-generated plates in one video, keep identical lighting vector, palette hex codes, line weight, and medium keywords across every prompt so shots feel directed by one artist.
- **Consistent Credit Label (Subtle, Safe-Zone Safe):** Place source credit (`Sumber: Dai et al., Management Science, 2014`) in small crisp mono type *inside* safe zones (`>= 380px` above bottom edge on `9:16`).

---

## 5. Long-Video Richness Gate (`> 90s`, Anti-Wireframe Law)

LLMs often pass `--strict` preflight checks by taking the cheapest visual shortcut: drawing **100% thin `1px` outlined boxes, bare `[A] <-> [B]` flowchart arrows, and flat solid colors**. That looks like an unfinished HTML wireframe, not a finished video essay.

For any video longer than **`90 seconds`**:
- **Minimum 2 - 3 Asset Channels Required:** Combine `Channel 1 (Coded / Procedural)` with at least **1 - 2 richer visual channels**:
  - Named thinkers, historical figures, places, or events -> pull real public-domain **archival photos** (`Channel 3`, e.g., Wikimedia Commons / Openverse) with duotone grading + paper grain + 2.5D cutout parallax.
  - Studies, quotes, news claims -> crop real **primary-source screenshots** (`Channel 4`) with `B02` highlighter sweep + `#camera` push-in.
  - Abstract concepts without archival photography -> generate **consistent editorial spot illustrations** (`Channel 2`) or bold multi-plane 2.5D layered compositions (`references/depth_and_25d.md`).
- **Ban Flowchart Boxes & Bare 1px Wireframes:** Replace `[Word A] <-> [Word B]` box diagrams and stick-thin scales with **solid geometric mass, expressive scale contrast, real data curves/axes, and kinetic type acting out meaning (`MG02`, `MG05`)**.
- **Break Identical Chrome Across Acts:** Do not stamp the exact same tiny header bar + outlined center box + dark subtitle strip across every chapter for 6 minutes. Vary framing (`L01 - L16`), visual density, and outro punch.
- **No Anti-Climactic Empty Outro:** Never end a multi-minute video with a tiny icon and URL floating in a `90%` blank void. Land on a bold graphic lockup or callback visual anchor.
