# Pacing, Rhythm & Story Blueprints

AI motion graphics usually fail because every scene lasts the exact same duration (e.g., 5s, 5s, 5s) with zero tension or breathing room. Use these rhythm and story structures before coding timelines.

---

## 1. The Golden Rhythm Rule: Fast-Fast-Hold

Alternate rapid kinetic hits with deliberate holds so the viewer's brain can absorb meaning:

```text
[HIT 0.8s] -> [HIT 0.8s] -> [HOLD & READ 3.2s] -> [TRANSITION 0.3s] -> [HIT 1.0s] -> [HOLD 3.5s]
```

- **Reading Speed Budget:** Never flash a sentence longer than 6 words for less than `2.2s`. Giant 1-2 word kinetic hits can land in `0.7s - 1.2s`.
- **0-3s Hook Rule:** Something bold MUST move within the first `0.25s` (frame 6). Never open with a slow fade-in from black or a quiet logo hold.
- **Micro-Silence / Freeze:** Right before a major reveal or twist, drop background percussion for `0.3s - 0.5s` (use a `riser` or `tape_stop` cue), then slam in.

---

## 2. Story Blueprints by Video Format

### A. 60-Second Explainer / Essay (16:9 or 9:16)
| Segment | Time | Goal | Pacing |
|---|---|---|---|
| **1. Pattern-Interrupt Hook** | `00s - 05s` | State the sharpest contradiction or question visually | Fast slam + bold headline |
| **2. The Broken Assumption** | `05s - 15s` | Show why the common view fails (visual metaphor / diagram) | Medium, stepped reveal |
| **3. The Mechanism (Core)** | `15s - 38s` | Break into 2-3 clear beats (never identical layouts!) | Fast-Fast-Hold cycles |
| **4. Concrete Proof / Example** | `38s - 50s` | Real data point, before/after comparison, or system demo | Clean hold for readability |
| **5. Punchline & Lockup** | `50s - 60s` | 1 memorable takeaway sentence + clean visual end-hold | Punch-zoom hit -> 2.5s hold |

### B. 15-30s Social Hook / Opinion / Reels (9:16)
| Segment | Time | Goal |
|---|---|---|
| **1. Visual Shock / Claim** | `00s - 03s` | Giant 3-word claim + inversion flash or torn-paper slam |
| **2. Rapid Proof Beats (x3)** | `03s - 18s` | 3 escalating visual arguments (4-5s each, contrasting layouts) |
| **3. Twist / Verdict** | `18s - 26s` | Hard cut + color inversion + single crisp verdict |
| **4. Seamless Loop End** | `26s - 30s` | Match-cut or shutter wipe that visually connects back to frame 0 |

### C. Vox-Style Data Story (45-60s)
1. **Context Anchor (0-8s):** Establish one real number or historical year in massive scale.
2. **Zoom Out to System (8-25s):** Animated timeline or stepped bar chart showing change over time.
3. **Annotate the Inflection Point (25-42s):** Camera push-in + hand-drawn highlighter / callout pointer circling the exact spike or turning point.
4. **Human Meaning (42-60s):** Strip away the chart; leave one stark editorial takeaway sentence.

---

## 3. 3-Tier Motion Hierarchy & Density Budgets (Not Film, Not PPT)

True motion graphics is **neither** slow cinema cuts **nor** choppy slide-by-slide PPT decks. It is a **continuous evolving visual system** where the stage and anchor persist while information morphs on every keyword. See `references/diagrams/density_curve_film_ppt_mg.jpg`.

| Tier | What Happens | Narrative Job | Failure Mode |
|---|---|---|---|
| **Tier 1: Macro Scene Cut** (Heavy Reset) | Full canvas, palette, and `LNN` layout reset via heavy transition (`T01`, `T04`, `T05`, `T06`, `T10`, `T11`, `T12`, `T15`) | New **chapter / major premise** only | Too frequent = **PPT Slide Deck**. Too sparse without Tier 2 = **dead static slide**. |
| **Tier 2: Intra-Scene Beat** (In-Place Evolution) | Persistent world & **1 visual anchor** stay on screen while elements morph, slide, annotate, scale, or rack-pan (`B01 - B12`) | **Every anchor keyword / clause** (`1.5s - 4.0s` avg; rapid `0.5s - 1.2s` bursts on hooks & lists) | Below `65%` = loses motion-graphic soul and becomes a slideshow. |
| **Tier 3: Micro-Motion** (Alive Layer) | Subtle deterministic ticks, `12fps` ink boil, tabular counters, blinking rigs, slow `1.0 -> 1.06` push-in | Keeps reading `HOLD` frames alive | Too busy = drains attention from core copy. |

### Script-Driven Mapping Hierarchy (The Script Is the Real Clock)

Do not guess scene counts from arbitrary timers alone. Derive every cut and beat straight from the **script structure**:

| Script Unit | Visual Unit | What Changes | Typical Action / Transition |
|---|---|---|---|
| **Chapter / New Topic** (paragraph group) | **Act** | World, palette polarity, asset series | Heavy Full-Stage Wipe (`T01, T04, T05, T06, T10, T11, T12, T15`) |
| **Paragraph** (1 complete idea) | **Macro Scene** | Composition (`LNN`), primary anchor, hero asset | Light Continuity Move (`T03, T08, T09, T16`) or Heavy on chapter break |
| **Sentence** | **State Transform / Re-Frame** | Mutate existing element or move `#camera` | Kinetic Verb (`Kick`, `Swap`, `Split`, `Morph`, `Dive`, `Peel`) |
| **Keyword / Staccato Phrase** | **Beat Action** | Crisp physical reaction right on the spoken word | `B01 - B12` (can fire rapidly at `0.5s - 1.2s/beat` in bursts!) |
| **Breath / Comma / Pause** | **Hold + Alive Layer** | Let eye read & brain absorb | `T07` Freeze or Tier 3 micro-motion (`12fps` boil, subtle push-in) |

### Transition & Scene Density Budget Table

| Format / Duration | Macro Scenes (Full Reset) | Intra-Scene Beats (`B01 - B12`) | Target Evolution Ratio | Heavy Wipe Cap | Example Non-Uniform Cadence |
|---|---|---|---|---|---|
| **Reels / Shorts / Hook (`15 - 30s`)** | `3 - 5` scenes | `10 - 18` beats (`1` per `1.5 - 2.5s`, bursts `0.5 - 1.2s`) | `>= 65%` intra-scene | Max `1` heavy wipe per `5 - 6s` | `2.8s / 6.2s / 4.0s / 8.5s / 3.5s` |
| **Explainer / Essay (`45 - 60s`)** | `5 - 7` scenes | `18 - 28` beats (`1` per `2.0 - 3.2s`, bursts `0.5 - 1.2s`) | `>= 70%` intra-scene | Max `1` heavy wipe per `7 - 9s` | `4.5s / 9.5s / 14.0s / 11.0s / 7.5s / 6.5s` |
| **Vox / Data Story (`45 - 60s`)** | `4 - 6` scenes | `14 - 22` beats (`1` per `2.5 - 3.8s`) | `>= 75%` intra-scene | Max `1` heavy wipe per `9 - 12s` | `6.0s / 16.5s / 17.0s / 10.5s` |
| **Long Essay / Documentary (`3 - 10 min`)** | `18 - 30` scenes per `6 min` (`12 - 22s` avg) | `90 - 130` beats per `6 min` (`2.5 - 4.0s` avg; **rapid `0.5 - 1.2s` bursts** on hooks & lists!) | `>= 75%` intra-scene | Max `1` heavy wipe per `15 - 25s` (chapter breaks only) | Driven by paragraph count; never lock 1 chapter to 1 static `40 - 70s` screen |

### Anti-PPT, Anti-Static-Paragraph & Anti-Overcut Laws

1. **No Uniform Slide Cadence:** Never assign identical durations to every scene (`5s / 5s / 5s / 5s`). Require visible short-long contrast (`>= 25%` spread between shortest and longest body scenes).
2. **1 Keyword = 1 Beat, Not 1 Wipe (Rapid Bursts Allowed):** Never park an entire spoken paragraph on 1 static scene with tiny wobble motion. Break each sentence into keyword beats (`B01 - B12` in `references/motion_and_transitions.md`), including **fast `0.5s - 1.2s` per-second beat bursts** on escalating lists, staccato phrases, and hooks, balanced by deliberate reading `HOLD`s (`2.0s - 3.5s`).
3. **Anti-Overcut Cap:** Never stack `> 2` consecutive *Heavy Macro Scene Resets* shorter than `2.0s` (exception: deliberate `0 - 3s` hook montage or `MG03` / `MG12` followed by a clear `HOLD`). Fast **intra-scene** beat swaps (`0.5s - 1.2s`) do *not* violate this cap because the anchor/world persists.
4. **Anchor Continuity:** When moving between related clauses without a chapter break, keep at least 1 visual anchor alive on screen (shared accent bar, geometric token, grid rail, or `#camera` coordinate).
5. **Script Clock Rule:** If a paragraph changes premise or subject, shift Macro Scene. If a sentence shifts focus, transform the active state or `#camera`. If a keyword lands, fire a physical beat action.

---

## 4. Anti-Monotony Scene Checklist

Before finalizing your timeline, verify **no two consecutive scenes** share the same layout or background value:
- Alternate **Light ground -> Dark/Accent ground -> Split screen -> Diagram -> Pure Typography**.
- Never use 3 identical "Icon + Title + Description" slides in a row.

---

## 5. Anti-Cliche 3-Structure Treatment & Benchmark Discipline

The first narrative structure an LLM proposes is almost always a cliche explainer template. Draft a short pre-code treatment before opening any HTML, Python, or 3D scene file:

1. **Draft 3 Candidate Story Structures (2 lines each), Then Pick 1:**
   - Sketch three distinct narrative spines, such as *Single Journey* (follow one packet, coin, or document from origin to consequence), *Counter-Intuitive Reversal* (state the common belief, break it with hard proof at 35%, rebuild the real mechanism), *Forensic Timeline* (reconstruct an event beat-by-beat from exact timestamps), or *Scale Zoom* (open at `ECU` micro detail and pull back to system-wide scale).
   - Reject the two weaker candidates and commit to the sharpest structure before assigning `L01 - L24` kinetic flows.
2. **Pick 1 Benchmark Work (Grammar to Learn vs What NOT to Copy):**
   - Name one concrete film title sequence, documentary segment, or studio motion piece: write `1 line` on *what grammar to learn* (cut cadence, camera restraint, value contrast) and `1 line` on *what NOT to copy* (logos, copyrighted characters, literal text, or proprietary UI chrome).
3. **Plan 1 Medium-Native Peak Move at the Emotional Climax:**
   - Stage the climax (`65% - 80%` of runtime) around a transition or physical transformation that only your chosen visual ingredients can perform: for example, a cardstock crease folding open into the next room in `#151 3D Paper Pop-Up Book`, a copper PCB trace lighting up the final metric in `#156 PCB Copper Circuit Trace`, or an active spreadsheet cell expanding into a full chart in `#155 Spreadsheet Grid Cinema`.

```text
Candidate 1 (Single Journey): Follow 1 database read from keystroke to disk seek; expose cache miss penalty at 00:22.
Candidate 2 (Counter-Intuitive Reversal) [SELECTED]: Open on "RAM is fast" assumption -> hit L1-to-DRAM latency cliff -> rebuild contiguous layout.
Candidate 3 (Forensic Timeline): Reconstruct a dropped 16.6ms frame budget microsecond-by-microsecond across 4 subsystems.
Benchmark: Kyle Cooper Seven title sequence -> LEARN: abrupt flash-cut contrast & tactile scratch cadence | DO NOT COPY: distressed horror lettering or credits layout.
Peak Move: At 00:38, a 45deg copper PCB trace (#156) illuminates across a through-hole via and expands directly into the final latency bar.
```

---

## 6. `FACTS.md` Verifiable Claims Discipline

Whenever a video states real-world statistics, historical dates, scientific measurements, financial figures, or investigative claims, record every factual claim in a `FACTS.md` file beside the project before rendering:

- **Source Citation + Quoted Wording or Calculation:** Log each claim in `FACTS.md` with its exact source citation or URL and the verbatim quoted wording or arithmetic calculation behind the number.
- **Zero Invented Placeholder Numbers:** Never invent filler statistics (`10x faster`, `99.9%`, `500M users`). If a claim lacks a verifiable source, cut the number from both screen typography and voiceover rather than guessing.

```markdown
# FACTS.md
- **Claim 01 (`00:08` screen + VO):** Main memory DRAM read latency is ~80x slower than L1 data cache (`~80 ns` vs `~1 ns`).
  - **Source:** Hennessy & Patterson, *Computer Architecture: A Quantitative Approach* (6th ed., Ch. 2 memory hierarchy table).
  - **Quote / Calculation:** L1 cache hit `0.5 - 1.0 ns`; main memory access `60 - 100 ns` (`80 ns / 1.0 ns = 80x`).
```
