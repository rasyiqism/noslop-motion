# Video Copywriting & Visual-First Text Rules

Great motion graphics still look like PPT slides when the canvas carries sentences. When a video has **voiceover (VO) and subtitles**, putting explanatory text on screen forces **double-reading fatigue**: the viewer tries to read giant slide text AND bottom subtitles while listening at the same time.

---

## 1. The 3-Channel Separation Rule (Visual-First, Zero-PPT)

Every piece of meaning belongs to **exactly one** channel. Never duplicate the same sentence across channels:

| Channel | Share of Meaning | What Goes Here | Hard Rule |
|---|---|---|---|
| **1. Visual & Motion** | `80% - 90%` | Diagrams, silhouettes, metaphors, comparisons, camera zooms, state morphs (`B01 - B12`) | **Always try visual first.** If an idea can be drawn or transformed, write zero words. |
| **2. On-Screen Canvas Text** | **Last Resort** | `0 - 3` anchor keywords, 1 monumental stat (`80x`, `16.6 ms`), or short structural labels (`BEFORE` / `AFTER`) | Allowed **only** if the idea cannot be shown purely visually. |
| **3. Subtitle / Caption** | Full Spoken Flow | The narrator's complete sentences (quiet, small, fixed inside safe zone) | Carries nuance, grammar, and explanation so the canvas stays clean and visual. |

**The Last-Resort Text Test:** Before placing *any* word on the main canvas, ask:
1. Can I show this with a shape, bar, cutaway, arrow, highlight, or morph instead? -> **If yes, delete the text.**
2. Is this word already in the subtitle at the exact same second? -> **If yes, delete it or compress to 1 anchor keyword / number.**
3. Without subtitles, does this `1 - 3` word label sharpen the visual instantly? -> **Keep only those words.**

---

## 2. Hard Screen Density Caps

- **VO + Subtitle Mode (Default for Narrated Videos):**
  - **Canvas Keyword / Stamp:** `0 - 3 words` (or `1` number + unit: `80 ns`, `12 FPS`, `-16 LUFS`).
  - **Structural Label / Axis Tick:** `1 - 2 words` (`L1 CACHE`, `DRAM`, `MYTH`, `REALITY`).
  - **Zero Body Sentences / Zero Sub-Lines:** Never put `8 - 14 word` explanations or bullet lists on the canvas while subtitles are running.
  - **Cumulative Section Cap (`SLOP_FRAME_WORD_COUNT`):** Keep total visible non-subtitle canvas text at **`<= 10` words** on static/2-beat sections, or **`<= 4` words per `data-beat`** on multi-beat continuous sections (prevents sneaking 4 short 4-word labels = 16 PPT words past single-tag checks).
- **Silent / No-VO Mode Only (Text-Driven Reels / Bumper):**
  - **Kinetic Beat / Punchline:** `1 - 4 words` max (`STOP MAKING AI SLOP.`).
  - **Editorial Headline (no subtitles present):** `4 - 6 words` max, broken deliberately across 2 lines.
  - **Zero Paragraphs:** Never paste a multi-sentence paragraph onto a frame. Split it into sequential visual beats.

---

## 3. Show vs Tell (PPT Rewrite Examples)

| PPT Text-Wall Slop (Ban) | Subtitle Carries Sentence | Clean Canvas (Use) |
|---|---|---|
| *"Most teams assume main memory RAM is just as fast as CPU cache, but DRAM is 80x slower."* | Full sentence in bottom subtitle | Proportional `1 ns` vs `80 ns` bars + `80x` monolith |
| *"Step 1: Audit your audio levels. Step 2: Remove harsh glow. Step 3: Vary scene pacing."* | Spoken step-by-step in VO + subtitle | Animated waveform meter -> glow shutter cut -> varied timeline bars (`01`, `02`, `03`) |
| *"Why uniform 5-second slides ruin viewer retention and feel like a boring PowerPoint."* | Full sentence in bottom subtitle | `5s / 5s / 5s` uniform bar struck through -> replaced by varied `2.8s / 9.4s / 7.2s` |

---

## 4. Forbidden AI Copywriting Slop

- **Forbidden buzzwords:** `Revolutionary`, `Next-Generation`, `Seamless`, `Cutting-Edge`, `Game-Changer`, `Unlock the Power`, `In today's fast-paced digital world`, `Di era digital yang berkembang pesat`.
- **Forbidden punctuation:** No em dashes (`U+2014`) or en dashes (`U+2013`). Use periods, colons, line breaks, or slashes (`//`).
- **Forbidden fake evidence:** Never write invented stats (`99.9% uptime`, `10x faster`, `1M+ users`) without a real verified source (`FACTS.md`).
- **Forbidden decorative emoji:** Never scatter emoji across headlines or labels.
- **High-Impact Keyword Formulas:** Contrast (`MYTH` -> `REALITY`), Number + Unit (`80 ns`, `12 FPS`), Verb-First Stamp (`CUT THE GLOW.`, `SNAP.`).
