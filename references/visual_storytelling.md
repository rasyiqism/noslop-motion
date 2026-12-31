# Visual Storytelling, Metaphor Mapping & Keyword-Beat Direction

Great art direction alone still fails when visuals act as **stylish wallpaper** behind a spoken script. Every element on screen must actively translate what the viewer hears into a concrete, memorable visual idea.

Reference plates:
- `references/diagrams/visual_metaphor_map.jpg`: Literal Cliché vs Medium-Native Metaphor + Keyword-to-Beat decomposition.
- `references/diagrams/density_curve_film_ppt_mg.jpg`: Film vs PPT Slide Deck vs True Motion Graphics pacing across a 30s timeline.

---

## 1. Narrative-to-Visual Mapping Matrix

Before drawing a frame or writing scene code, classify each narration clause by its **cognitive job** and pick a concrete visual mechanism instead of generic icons:

| Idea / Clause Type | Weak Slop Visual (Ban) | Strong Motion Visual (Use) | Signature Motion Mechanic |
|---|---|---|---|
| **Contradiction / Myth vs Truth** | Smiling face vs sad face; text in two boxes | Split-curtain strike-through, torn-paper layer peeling back to reveal underlying truth, flipped axis | Hard-snap cut or `T04` split-curtain reveal on the pivot word |
| **Cause & Effect** | Arrow pointing from Icon A to Icon B | Physical trigger: falling domino block, circuit trace energizing node, lever shifting a bar | Anticipated launch (`easeOutBack`) -> collision -> `T07` freeze |
| **Scale / Magnitude Comparison** | Two identical-looking numbers (`10` vs `800`) | True proportional area/length bars, camera zooming out `1x -> 20x` to expose disparity, single oversized monolith | Stepped growth or `#camera` pull-back zoom on the reveal noun |
| **Process / Mechanism** | 3 horizontal cards (`Step 1`, `Step 2`, `Step 3`) | One persistent machine/pipe/blueprint where a single packet or signal travels through 3 stations | Continuous `#camera` rack-pan + SVG `stroke-dashoffset` path trace |
| **Time / Evolution** | Static calendar icon | Moving timeline ruler with locked hero datum, morphing silhouette across dates, stacked archival strips | `T03` match-cut anchor morph + stepped date tick (`tabular-nums`) |
| **Hidden Structure / "How It Actually Works"** | Glowing brain or generic gear | Cross-section cutaway, X-ray scan bar sweeping across an object, wireframe peeling off solid fill | Diagonal `clip-path` scanline reveal + callout leader line |
| **Tension / Risk / Limit** | Red triangle warning icon | Shrinking remaining margin, gauge needle slamming redline, stacked weight bending a beam | Tightening `scale` push-in (`1.0 -> 1.06`) + percussion silence before impact |
| **Single Core Number / Fact** | Number floating in a glowing rounded card | Monumental full-bleed tabular digit + 1 short contextual hairline label (`FACTS.md` verified) | Hard stamp entry + `2.5s` reading hold with subtle micro-tick |

---

## 2. Literal Cliché Ban List

Never reach for first-thought stock-icon clichés when a noun appears in the voiceover:

| Concept in Script | Banned Cliché | Medium-Native Replacement |
|---|---|---|
| "Idea / Insight" | Lightbulb | Focused beam cutting a grid, highlighted line in a dense block, inverted focal cell |
| "Growth / Scale" | Rocket ship / upward zig-zag arrow | Proportional expanding column, multiplying grid cells, camera pull-back revealing full map |
| "Security / Privacy" | Padlock / shield | Redacted black marker bars, closed shutter mask, key/hole geometric fit |
| "AI / Intelligence" | Glowing brain / purple neural web | Tokenized matrix blocks, deterministic sorting sweep, crisp bounding-box lock-on |
| "Collaboration / Team" | Handshake / puzzle pieces | Interlocking modular grid tracks snapping flush, synchronized dual-cursor path |
| "Time / Speed" | Stopwatch / spinning clock | Shrinking frame-budget bar (`16.6ms`), stepped tick marks, motion-blur smear vs crisp freeze |
| "Data / Research" | Magnifying glass | Camera zoom into raw ledger row, highlighter sweep on exact figure, callout coordinate pin |
| "Global / Network" | Spinning wireframe globe | Flat stylized route map, node-to-node arc trace, hub-and-spoke schematic |

---

## 3. Keyword-to-Beat Decomposition (Never Leave 1 Paragraph on 1 Static Scene)

The #1 AI motion failure on narrated videos is placing **one paragraph on one scene** with only slight floating/wobble micro-motion while 4-5 key ideas pass by in the audio.

**Rule: Every anchor keyword in a long sentence gets its own visible beat.**

Break every narration paragraph into **keyword beats** BEFORE coding (`1 beat` every `1.5s - 4.0s` avg; rapid `0.5s - 1.2s` bursts allowed on hooks & lists) while keeping the **same persistent world/canvas** so it reads as continuous motion graphics instead of choppy PPT slides:

```text
Spoken sentence (10.5s, 1 macro scene, 5 intra-scene beats):
"Most teams think RAM is instant, until a single cache miss stalls the CPU for eighty nanoseconds."

  [0.0s - 1.8s] Beat 1 ("Most teams think") -> Baseline header stamps in left column (B01 Masked Text Wipe).
  [1.8s - 3.6s] Beat 2 ("RAM is instant")   -> Crisp green `1 ns` bar snaps full width (B05 Stepped Bar/Counter).
  [3.6s - 5.4s] Beat 3 ("until a single")   -> Amber strike-through + crosshair locks onto block #04 (B04 Strike-Through & Stamp).
  [5.4s - 8.0s] Beat 4 ("cache miss stalls")-> #camera rack-pans right; bar stretches 80x across rule (B07 Camera Rack-Pan + B03 Anchor Morph).
  [8.0s - 10.5s] Beat 5 ("eighty nanoseconds")-> Monolithic `80 ns` figure locks in; micro-tick hold (B02 Highlighter Sweep + T07 Freeze).
```

Notice the difference:
- **Bad PPT version:** 5 separate full-screen wipes (`T01`, `T04`, `T05`, `T06`, `T01`) resetting the entire world every 2 seconds.
- **Bad Static version:** 1 scene sitting motionless for `10.5s` with a tiny glowing blob slowly drifting.
- **True Motion Graphics version:** **1 macro scene**, **5 crisp keyword-triggered intra-scene beats**, **1 persistent visual anchor** (the latency bar).

---

## 4. No Orphan Props & Cross-Cutting Metaphor Consistency

- **No Orphan Props Rule:** Every shape, line, badge, grid tick, or character on screen must perform one of four narrative jobs: *explain*, *compare*, *point*, or *frame*. If removing an element changes zero meaning and zero visual hierarchy, **delete it**.
- **Metaphor Consistency:** Once you assign a visual identity to a concept (for example, "cache hit = solid lime square", "latency stall = hatched crimson bar"), keep that exact shape/color/behavior mapping consistent through the entire video. Never switch visual grammar randomly between acts.
- **Mute Test (Pass/Fail):** If a viewer watches `qa_sheet.jpg` (or the rendered MP4) **with audio muted**, they should still understand the core thesis, pivot, and conclusion from the progression of visual metaphors alone.
