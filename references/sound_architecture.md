# Sound Architecture, BPM & Energy Arc

SFX hits alone do not carry a video. Structure audio energy intentionally so music, silence, and transitions reinforce the visual narrative instead of competing with the voiceover.

---

## 1. BPM-to-Mood Mapping (`scripts/audio_synth.py`)

| BPM Range | Mood / Genre | Best Pairing | Recommended Groove |
|---|---|---|---|
| `72 - 88` | Contemplative, poetic, quiet essay | `#11 Sumi-e`, `#101 Shin Hanga`, `#105 Wabi-Sabi`, `L05 Ma` | `minimal` or `none` (room tone + sparse hits) |
| `90 - 104` | Editorial documentary, journalism | `MG06 Vox`, `#39 Swiss`, `#60 Tactile Print`, `M30 Tufte` | `editorial` |
| `105 - 116` | Friendly explainer, product demo | `MG08 Metaphor`, `MG10 UI Choreography`, `C16` / `C19` | `editorial` or `pulse` |
| `118 - 126` | Crisp modern showcase, tech essay | `MG04 Grid-Reflow`, `MG11 FUI`, `L01 - L04` | `pulse` or `percussive` |
| `128 - 134` | High-energy social hook, launch promo | `MG03 Broadcast`, `MG12 Acid/Brutalist`, `#48 Grunge` | `percussive` |
| `135 - 144` | Urgent montage, kinetic typography wall | `MG05 Variable-Type`, `MG07 12fps Cel`, rapid `T14` strobe | `percussive` |

---

## 2. Five-Stage Energy Arc (Percent of Total Duration)

1. **Intro Hook (`0% - 12%`):** Immediate percussive onset within `0.15s` (never a slow 3s fade-in from silence). Drop `slam` or `click` right on frame 1-6.
2. **Build (`12% - 45%`):** Establish groove bed (`-12 dB` ducked under VO); layer crisp `swish` / `paper_tear` / `retro_click` on act changes.
3. **Core / Drop (`45% - 78%`):** Highest rhythmic density and visual scale contrast. Match peak animation beat (leap impact, chart inflection, reveal) with a `slam` or `chime`.
4. **Micro-Silence (`78% - 83%`):** Drop percussion completely for `0.3s - 0.5s` (or trigger `tape_stop` / `riser`) directly before the closing thesis. Contrast creates punch.
5. **Resolve (`83% - 100%`):** Single decisive impact (`slam` + warm `chime` decay) with `1.0s - 1.5s` clean audio tail so the ending feels deliberate, never abruptly chopped.

---

## 3. Three-Layer Sound Design Formula

Whenever designing a hero beat or custom SFX cue, combine up to 3 non-competing frequency bands:
- **Sub Weight (`40 - 90 Hz`):** Punch and physical mass (`slam` body, low kick pulse).
- **Transient Snap (`1 - 5 kHz`):** Timing sharpness that aligns with hard cuts (`click`, `snare`, `retro_click`).
- **Texture / Air (`6 - 14 kHz`):** Tactile realism (`paper_tear`, `swish`, subtle analog room tone at `0.01 - 0.02`).

---

## 4. Audio Bridge & Silence Discipline

- **J-Cut (`0.2s - 0.5s` audio lead):** Start the incoming act's SFX/riser or first spoken syllable slightly *before* the visual cut to pull the viewer forward smoothly.
- **L-Cut (`0.2s - 0.5s` audio tail):** Let the outgoing chime, reverb, or VO sentence finish gently *under* the opening frames of the next act.
- **Headroom Target:** Keep VO integrated loudness at **`-16 LUFS`** per clip, auto-duck groove/bed by **`-12 dB`** during speech (`+8` to `+10 dB` vocal separation), and master final mix near **`-14 LUFS` / `-2 dBTP`**.
