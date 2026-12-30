# Explainer Visual Primitives & Diagrams (100% SVG/Canvas)

Explainers, business essays, and tech videos need **visualized ideas**, not just kinetic text. Build diagrams directly in crisp SVG/Canvas styled to your active art recipe (zero stock clipart, zero blurry chart screenshots).

---

## 1. Stepped Bar / Line Chart (Zero Smooth Plastic Curves)
- **Use for:** Real verified numbers, growth comparisons, latency spikes (never invent fake stats!).
- **Code recipe:** Draw crisp `2px` ink axes with `stroke-dashoffset` (`t = 0 -> 0.5s`), then snap solid ink/accent bars up sequentially (`easeOutExpo`, `0.08s` stagger) with tabular monospace value labels (`font-variant-numeric: tabular-nums`). Highlight ONLY the single deciding bar in your accent color.

## 2. Animated Horizontal / Vertical Timeline
- **Use for:** Historical evolution, step-by-step mechanisms, before/after milestones.
- **Code recipe:** Draw a primary `4px` axis line (`scaleX(0 -> 1)`), pop square/diamond node markers on exact ticks, and mask-reveal crisp year/step labels alternating above and below the line. Pan `#camera` smoothly along the timeline if >4 milestones.

## 3. Node & Signal Flow Diagram (Systems / Architecture)
- **Use for:** Explaining workflows, APIs, cause-and-effect chains, bottlenecks.
- **Code recipe:** Sharp rectangular nodes (`0px` radius, `3px` solid border, optional hard offset shadow) connected by orthogonal (`90deg`) SVG `<path>` elbows. Animate a crisp solid accent packet (`<rect>` or `<circle>`) traveling along `path.getPointAtLength(p * totalLen)` to show live data flow or failure blockage.

## 4. Before-vs-After Wipe Comparison
- **Use for:** Contrasting slop vs craft, old method vs new method, myth vs reality.
- **Code recipe:** Stack two full-stage layers (`#before` and `#after`) and animate `clip-path: inset(0 ${100 - p*100}% 0 0)` on `#after` with a bold `6px` vertical divider bar sweeping across the frame.

## 5. Hand-Drawn Highlighter & Callout Pointer
- **Use for:** Directing attention to a specific word, sentence, or chart inflection point (Vox / Editorial print feel).
- **Code recipe:**
  - **Highlighter sweep:** Place a semi-transparent accent block (`background: #C8FF00` or `#D92B2033`, `mix-blend-mode: multiply`) behind the target phrase and animate `scaleX(0 -> 1)` with `transform-origin: left center`.
  - **SVG Callout Arrow:** Draw a crisp 2-segment elbow line (`stroke-dasharray` / `stroke-dashoffset`) terminating in a sharp solid arrowhead + monospace annotation label.

## 6. Kinetic Stat Counter (Only With Real Data)
- **Code recipe:** Never use fake placeholder metrics (`99.9%`, `10K+`). When displaying a real sourced figure, count up with `Math.round(lerp(0, target, easeOutExpo(p)))` in `font-variant-numeric: tabular-nums` and always print the real source citation in `18px` monospace underneath.
