# Blind Visual Critic Rubric & Evidence Gate

LLMs suffer from **self-evaluation bias**: the same agent that just wrote a scene almost always declares it "clean" and "non-slop." Use this rubric to separate the **builder** from the **critic** and require measured evidence before declaring a video done.

---

## 1. Blind Visual Critic Prompt (Run in a Fresh Subagent / Session)

Pass **ONLY** `qa_sheet.jpg` (plus format `16:9` / `9:16` / `1:1`) to a separate reviewer agent. Do **NOT** pass your creative rationale, self-praise, or source code.

```text
You are a ruthless, independent motion-design critic reviewing a 3x3 contact sheet (`qa_sheet.jpg`, format: <16:9|9:16|1:1>).
Judge strictly from the pixels you see. Do NOT be polite or assume intent.

Inspect EVERY panel (1..9) and return:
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
3. Name the TWO weakest visual elements across the entire sheet and the exact pixel-level fix required.
4. Overall verdict: SHIP or REVISE.
```

---

## 2. Negative Visual FAIL Triggers (Immediate Stop-and-Fix)

If ANY trigger appears in `qa_sheet.jpg`, the video **cannot** proceed to full MP4 render until fixed and re-inspected:

- **Clipped / Colliding Text:** Even 1 letter cropped by the viewport or touching another element.
- **9:16 UI Collision:** Subtitles, badges, or punchlines sitting inside bottom `360px` or right `150px`.
- **Slide-Deck Syndrome:** 2+ consecutive panels sharing identical centered card grids or identical background values.
- **Default AI Slop Surface:** Frosted glass blur, purple-blue radial glow, `#0F172A` slate background, soft floating card shadows, or plastic default 3D PBR.
- **Karaoke Subtitle Wall:** Giant word-by-word text slabs repeating the full VO sentence over the hero visual.
- **Dead Opening Frame (`t = 0.00s`):** Blank screen, slow fade-in from black, or tiny unreadable logo hold.

---

## 3. Mandatory Minimum 1 Revision Rule & User Preview Gate

After inspecting the **first** `qa_sheet.jpg`:
1. List the **2 weakest visual details** (even if there are zero crashes or errors).
2. Fix them in code, re-run `scripts/preflight_check.py --strict`, and re-render `qa_sheet.jpg`.
3. Confirm the **Blind Visual Critic** returns `SHIP` (all Negative Triggers are `NO` with zero clipping).
4. **Mandatory User Preview Gate:**
   - **Default Interactive Mode:** Present the Critic-approved `qa_sheet.jpg`, 1-line `Recipe`, and draft VO script (plus playable `scene.html` link in Tier 1) to the user and ask for confirmation *before* synthesizing TTS VO or running the full MP4 / 3D render.
   - **Direct / Autonomous Mode (only when the user explicitly requests immediate full MP4 output):** You may proceed straight to full render without pausing, **but you MUST still present `qa_sheet.jpg`** alongside the final `.mp4` so the user can inspect every act at a glance.

---

## 4. Evidence-Before-Claim Delivery Block

Never write hollow checkboxes like `[x] Zero slop`. Always report measured evidence in your final delivery note:

```text
Recipe: Base [#XX] + Flavor [#YY] | Master: [MNN] | Motion: [MGNN] | Layout: [L04->L01->L12->L02] | Transitions: [T02->T01->T06] | Light/Tex: [LT06/TX01]
Preflight: EXIT 0 (0 errors, 0 warnings, --strict)
Blind Critic: PASS (0 negative triggers, 1 revision applied: <what changed>)
Audio/VO: <LUFS> integrated, <dBTP> true peak, +<dB> VO headroom
Output: <WxH>, <fps>fps, <duration>s, <codec>, <size>
```
