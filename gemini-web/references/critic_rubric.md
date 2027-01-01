# Blind Visual Critic Rubric & Evidence Gate

LLMs suffer from **self-evaluation bias**: the same agent that just wrote a scene almost always declares it "clean" and "non-slop." Use this rubric to separate the **builder** from the **critic** and require measured evidence before declaring a video done.

---

## 1. Blind Visual Critic Prompt (Run in a Fresh Subagent / Session)

Pass **ONLY** `qa_sheet.jpg` (or **all** segmented sheets `qa_sheet_p1.jpg .. qa_sheet_pK.jpg` for videos `> 180s`!) plus format `16:9` / `9:16` / `1:1` to a separate reviewer agent. Do **NOT** pass your creative rationale, self-praise, or source code. Never rely on 1 sparse sheet for videos longer than 3 minutes.

```text
You are a ruthless, independent motion-design critic reviewing an adaptive timeline filmstrip (`qa_sheet.jpg`, 9-24 frames scaled by duration, format: <16:9|9:16|1:1>).
Treat this as a **continuous living filmstrip, NOT standalone poster slides**. Check motion-delta badges (`d=` / `LIVE` vs `HOLD`) if present, and judge continuity BETWEEN adjacent panels. Do NOT be polite or assume intent.

Inspect EVERY panel (1..N) and return:
1. Per-panel verdict: PASS or FAIL + 1 concrete visual reason.
2. Negative Trigger scan: YES/NO for each trigger below (any YES = overall FAIL):
   - Text clipped, overlapping, or unreadable at thumbnail size?
   - Critical text inside 9:16 dead zones (top 220px, bottom 360px, right 150px)?
   - Dead-center headline inside a rounded frosted/glowing card?
   - Three identical horizontal icon+title+text cards?
   - Default dark-slate (#0F172A) or purple/blue neon void glow?
   - Two consecutive panels using the exact same layout or background?
   - Weak/empty frame 0.00s (no clear focal anchor)?
   - System fallback font (ugly plain Arial/DejaVu) instead of intentional display/mono type?
   - Mute Test FAIL: with audio muted, is the story/pivot unreadable from the visual sequence?
   - Orphan Props: decorative icons/blobs/shapes that do not explain, compare, point, or frame?
   - PPT / Static Paragraph Trap: panels look like disconnected slides with zero anchor continuity, or multiple panels barely change state (wobble-only)?
   - PPT Text Wall / Double-Reading: canvas carries full sentences, bullet lists, or `8+` word sub-lines duplicating the bottom subtitle instead of `0 - 3` last-resort keywords?
   - Wireframe Minimalism / Empty-Box Syndrome: video cheats with thin `1px` outline boxes, flowchart arrows (`[A] <-> [B]`), flat un-textured fills, identical top-bar/frame chrome across every act, or a `90%` empty outro card instead of rich visual mass, textures, and real/editorial assets?
   - PPT Appear-Stack / Zero-Reaction Beat: consecutive panels merely drop new boxes/stamps into empty slots without kicking, swapping, morphing, splitting, or re-framing existing elements (no cause-and-effect motion)?
   - Slow PPT Motion-In: headlines, ribbons, or cards drift/fade in sluggishly (`>= 0.45s` soft `opacity` fade or identical slow left-to-right bullet slide) instead of snappy `0.08-0.30s` mask wipes, slams, or scale punches?
   - Stacked Ribbon/Badge Bullets: 2-4 slanted pills, tags, or label bars stacked vertically on one side like disguised PPT bullets instead of 1 recycled slot or diegetic text on props?
   - Slide-Master Chrome & Same-Scale Trap: identical corner header/grid/progress-bar locked across acts, monotone background polarity (`>= 5` consecutive tiles), OR zero shot-scale jumps (`WS/EWS` <-> `CU/ECU`) / broken eye-trace (`> 20%` jump)?
   - Flat Group-Tween / Zero Exit or Contact: sub-parts start/stop on the exact same frame without `40-120ms` follow-through, exit via slow fade instead of fast `0.06-0.16s` `easeInExpo`, or land with zero shadow/shake/squash contact?
3. Name the TWO weakest visual elements across the entire sheet and the exact pixel-level fix required.
4. Overall verdict: SHIP or REVISE.
```

---

## 2. Negative Visual FAIL Triggers (5 Faces of AI Motion Slop)

AI slop is **not** just neon dark-glow; **PPT-as-Video, bare wireframes, cliché metaphors, and text walls are equally slop.** If ANY trigger appears in `qa_sheet.jpg`, the video **cannot** proceed to full MP4 render until fixed and re-inspected:

### A. Surface Slop
- **Default AI Slop Surface:** Frosted glass blur, purple-blue radial glow, `#0F172A` slate background, soft floating card shadows, or plastic default 3D PBR.

### B. PPT-as-Video Slop
- **Slide-Deck Syndrome:** 2+ consecutive panels sharing identical centered card grids, identical background values, or uniform reset cadence with zero visual anchor continuity.
- **PPT Appear-Stack / Zero-Reaction Beat:** Treating `L01 - L36` as empty parking lots filled one-by-one (*appear -> pause -> appear -> wipe*) with zero *Kick, Swap, Morph, Split, Absorb, Dive,* or *Strike/Peel* reactions.
- **Entrance-Then-Freeze / Missing Secondary Action:** Elements animate only during the first `< 1.0s`, then freeze dead `>= 2.0s` (`[FREEZECHECK]` WARN/FAIL) with zero secondary action (sway, drift, boil, parallax, camera push-in).
- **Static Paragraph / Wobble-Only Hold:** A long narration segment sitting on 1 visual state with only subtle floating/wobble instead of keyword-triggered `B01 - B12` beats.
- **Sticker-Box / PPT Shape Layout:** Repeating floating rectangular image/illustration/screenshot boxes centered inside solid color backgrounds instead of *Full-Bleed Worlds*, *Cutout Silhouettes*, *2.5D Text-Subject Overlap*, or *Irregular/Torn/Iris Masks*.
- **Flat-2D Poster (Zero Depth / Camera):** Zero parallax, zero virtual camera re-framing, and zero dynamic lighting/shadow hierarchy across multiple consecutive shots.

### C. Wireframe Minimalism Slop
- **Wireframe Minimalism / Flowchart Slop:** Thin `1px` outlined boxes + bare `[A] <-> [B]` flowchart arrows + flat untextured voids pretending to be "minimalist motion graphics", repeated rigid header-bar chrome across every act, or an anti-climactic `90%` blank outro card. On videos `> 90s`, failing to mix in rich assets (archival photos, screenshots, illustrations, 2.5D depth, or bold textured shapes) is an immediate **REVISE**.

### D. Storytelling & Metaphor Slop
- **Mute Test Failure / Orphan Props:** Unmotivated literal cliché icons (lightbulb, rocket, padlock, glowing brain, magnifying glass), fake retyped journal/news boxes, or visuals that make no sense without reading the VO transcript.
- **Dead Opening Frame (`t = 0.00s`):** Blank screen, slow fade-in from black, or tiny unreadable logo hold.

### E. Copy, Framing & Legibility Slop
- **Karaoke Subtitle Wall / PPT Text Wall:** Giant word-by-word text slabs repeating the VO sentence, OR `> 6-8` word canvas sentences/bullets when subtitles already carry the spoken explanation (double-reading fatigue).
- **Clipped / Colliding Text:** Even 1 letter cropped by the viewport or touching another element.
- **9:16 UI Collision:** Subtitles, badges, or punchlines sitting inside bottom `360px` or right `150px`.

### Quick DO vs DON'T Gate (Zero-Ambiguity Audit)

| Area | DON'T (Immediate FAIL) | DO (Required for SHIP) |
|---|---|---|
| **Surface** | `#0F172A`, neon/purple glow, glass blur, plastic PBR | Matte/print grounds, hard zero-blur shadows, `60-30-10` palette |
| **Motion** | Entrance `< 1s` then dead freeze `>= 2.0s`; slow `>= 0.45s` fade/slide-in; group-tween; no exit | `0.08-0.30s` entry + `0.06-0.16s` `easeInExpo` exit, `40-120ms` overlap, contact shake/squash, `0` dead freezes (`--freeze-check`) |
| **Beats** | Appear-only stacking (*A muncul, B muncul, wipe*) or 2-4 stacked ribbon bullets | `>= 75%` reactive verbs (*Kick, Swap, Morph, Split, Absorb, Dive, Peel*); 1 active slot or diegetic prop text |
| **Layout** | Floating square sticker boxes; persistent Slide-Master header/progress chrome; monotone BG or locked `MS` shot | Full-bleed worlds, 2.5D parallax, polarity shifts, `WS <-> CU/ECU` scale jumps, eye-trace `<= 20%` (`--chrome-check`) |
| **Assets (`> 90s`)** | 100% bare `1px` wireframes or fake retyped news/paper cards | Mix `2-3` channels: coded + archival photos + real cropped screenshots |
| **Metaphor** | Lightbulb, rocket, padlock, glowing brain, magnifying glass | Medium-native visual metaphor + Mute Test PASS + zero orphan props |
| **Text** | `8+` word PPT sentences on canvas while subtitles run | 3-Channel Separation: Visual `80-90%`, Canvas `0-3` keywords, Subtitles carry sentence |
| **Outro** | Tiny logo/URL floating in a `90%` empty void | Bold graphic lockup or callback visual anchor |
| **Audio** | Flat robotic gaps, uncarved BGM masking VO, clipping | `-14 LUFS / -1.0 dBTP`, vocal pocket `1.5-3 kHz`, room tone `-45..-50 dB` |

---

## 3. Six-Dimension Balance Scorecard (`1 - 5` Each)

Pair the binary Negative Triggers above with a **numeric balance score** so frames cannot sneak through as lopsided, cramped, or hollow:

| Dimension | `1` (Fail) | `3` (Acceptable) | `5` (Balanced / Studio-Grade) |
|---|---|---|---|
| **1. Spatial Weight** (L/R & T/B) | Heavily lopsided or floating dead-center with awkward empty side | Readable anchor with minor counterweight gap | Deliberate asymmetric or symmetric counterweight across margins |
| **2. Scale Hierarchy** | Every object/word same medium size (flat visual priority) | Clear hero vs label, slight crowding | Unmistakable dominant hero (`35-60%`) + crisp secondary + quiet meta |
| **3. Whitespace vs Density** | Either `90%` empty dead void OR jammed wall-to-wall | Clears `>= 30%` breathing room on most panels | Purposeful negative space (`Ma`) alternating with rich focal density |
| **4. Color Balance (`60-30-10`)** | Muddy flat monotony or screaming multi-neon clash | Ground/ink/accent separation holds | Crisp polarity shifts across acts; accent reserved strictly for meaning |
| **5. Rhythm & Beat Balance** | Uniform `5/5/5` PPT cadence, `Entrance-Then-Freeze` dead hold `>= 2.0s`, or nonstop chaos | Varied scene lengths with basic beat shifts | `Fast-Fast-Hold` contrast, seamless continuity, alive secondary action, `0` dead freezes |
| **6. Audio & VO Balance** | Clipped, robotic dry silence, or BGM masking speech | Clean `-14 LUFS`, intelligible VO | `-14 LUFS / -1.0 dBTP`, carved vocal pocket, warm room tone, tight hit sync |

**Pass Threshold:** Overall average **`>= 4.0 / 5.0`** and **zero dimensions `< 3`**. Any score of `1` or `2` forces a targeted revision before `SHIP`.

---

## 4. Mandatory Minimum 1 Revision Rule & User Preview Gate

After inspecting the **first** `qa_sheet.jpg`:
1. List the **2 weakest visual details** (even if there are zero crashes or errors).
2. Fix them in code, re-run `scripts/preflight_check.py --strict`, and re-render `qa_sheet.jpg`.
3. Confirm the **Blind Visual Critic** returns `SHIP` (all Negative Triggers are `NO` with zero clipping).
4. **Mandatory User Preview Gate:**
   - **Default Interactive Mode:** Present the Critic-approved `qa_sheet.jpg`, 1-line `Recipe`, and draft VO script (plus playable `scene.html` link in Tier 1) to the user and ask for confirmation *before* synthesizing TTS VO or running the full MP4 / 3D render.
   - **Direct / Autonomous Mode (only when the user explicitly requests immediate full MP4 output):** You may proceed straight to full render without pausing, **but you MUST still present `qa_sheet.jpg`** alongside the final `.mp4` so the user can inspect every act at a glance.

---

## 5. Evidence-Before-Claim Checks & Delivery Block

Run automated DOM, grain, and dropout verification alongside the Blind Visual Critic before declaring any render complete:

- **Live DOM Readability & Clipping Check (`--read-check` in `scripts/render_mjs.txt`):** Samples timestamps across `[0, duration]` (`0.5s` step) to audit live `#stage` / `body` text elements for:
  1. **Viewport Clipping:** Any visible text element whose bounding rect extends outside `[0, width] x [0, height]` by `> 6px` (unless intentionally edge-bleeding with `data-bleed="1"`).
  2. **`9:16` Safe-Zone Collision:** On vertical renders (`height > width`), any critical text entering the bottom `360px` or right `150px` dead zones (unless marked `data-bleed="1"`).
  3. **Reading Speed Floor:** Any `>= 5`-word text block that disappears faster than **`4.2 words/sec`** (hard fail floor; keep comfortable reading speed at `<= 3.5 words/sec` per `preflight_check.py`).
  Prints `[READCHECK]` diagnostics (and exits `1` on violations when paired with `--strict`).
- **Fast FFmpeg Post-Encode Film Grain (`--post-grain <0..25>`):** Supported in both `scripts/render_mjs.txt` and `scripts/render_py.py` (default `0`; recommended tactile print range `4 - 10`). Applies temporal film grain (`noise=alls=<N>:allf=t` with `-tune grain`) inside FFmpeg during encode rather than slowing down browser frame capture.
- **Dead-Freeze / Entrance-Then-Freeze Check (`--freeze-check` in `scripts/render_py.py`):** Samples frames every `0.5s` inside the center content crop (`8%..92%` X, `12%..86%` Y) with Gaussian blur (`1.2`), reporting `[FREEZECHECK] WARN` on any consecutive static streak `>= 2.0s` (override via `--max-freeze <sec>`; exit `1` with `--strict`).
- **Runtime Canvas Text-Wall Audit (`--text-audit` in `scripts/render_py.py`):** Hooks `ImageDraw.text` / `multiline_text` per frame (ignoring tiny `< 14px` text and bottom subtitle band `y > 86%`), stamps `w=<N>` on every filmstrip tile (amber highlight on violations), and emits `[TEXTCHECK] WARN` when a single call exceeds `6` words or total canvas words exceed `10` per frame (override via `--max-call-words` / `--max-frame-words`; exit `1` with `--strict`).
- **External Raster Asset Audit (`--asset-audit` in `scripts/render_py.py`):** Tracks unique non-font `Image.open` calls across `setup` and sampled frames; emits `[ASSETCHECK] WARN` if videos `> 60s` load `0` external raster assets (exit `1` with `--strict` unless justified in `Assets:`).
- **Slide-Master Chrome & Polarity Check (`--chrome-check` in `scripts/render_py.py`):** Samples `12` frames (`duration > 30s`), ignoring blank solid-color edges (`stddev < 6.0`); emits `[CHROMECHECK] WARN` if non-blank top/bottom `10%` chrome persists across `>= 75%` of transitions, and `[BGCHECK] WARN` if outer-edge background polarity stays within `+-8` luma for `>= 5` consecutive samples (`>= 20s`). Exit `1` with `--strict`.
  ```bash
  python3 scripts/render_py.py --scene scene.py --duration 30 --contact-sheet qa_sheet.jpg --freeze-check --strict
  ```
- **Automatic Post-Render `blackdetect` Verification:** Both `scripts/render_mjs.txt` and `scripts/render_py.py` automatically scan every finished `.mp4` with FFmpeg `blackdetect` (`d=0.25:pix_th=0.01`), printing `[QA] blackdetect: 0 unintended black segments` or warning on any black dropout `>= 0.25s` (pass `--allow-black` only when a deliberate black hold is scripted).

```bash
cp scripts/render_mjs.txt /tmp/render.mjs && node /tmp/render.mjs \
  --in scene.html --out final.mp4 \
  --width 1920 --height 1080 --fps 24 --duration 30 \
  --audio audio_mix.wav --read-check --strict --post-grain 6
```

Never write hollow checkboxes like `[x] Zero slop`. Always report measured evidence in your final delivery note:

```text
Recipe: Base [#XX] + Flavor [#YY] | Master: [MNN] | Motion: [MGNN] | Layout: [L04->L01->L12->L02] | Transitions: [T02->T01->T06] | Light/Tex: [LT06/TX01]
Density: <N> macro scenes / <M> intra-scene beats (<X>% evolution, <S>s/beat avg) | Script Map: <Bab/Paragraf/Kalimat/Keyword> | Heavy wipes: <K> (<R>/30s) | Beats: [B01/B03/B05/B07...]
Preflight: EXIT 0 (0 errors, 0 warnings, --strict)
Render Audits: [READCHECK] 0 clipping / 0 safe-zone / 0 speed warnings | [FREEZECHECK] 0 dead freezes >= 2.0s | [QA] blackdetect: 0 unintended black segments
Blind Critic: PASS (0 negative triggers, Mute Test PASS, 1 revision applied: <what changed>)
Balance: <avg>/5.0 (Spatial: <n>, Scale: <n>, Space: <n>, Color: <n>, Rhythm: <n>, Audio: <n>)
Audio/VO: <LUFS> integrated, <dBTP> true peak, +<dB> VO headroom
Output: <WxH>, <fps>fps, <duration>s, <codec>, post-grain <N>, <size>
```
