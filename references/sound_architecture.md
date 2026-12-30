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

---

## 5. Procedural Melodic Score & Plucked Strings (`notes` in `cues.json`)

In addition to `groove` beds and one-shot `hits`, `scripts/audio_synth.py` includes a deterministic `"notes"` sequencer in `cues.json` (see `examples/melodic_cues_example.json`) for scoring melodic motifs locked directly to visual timestamps.

```json
"notes": [
  { "t": 0.50, "pitch": "A4",  "dur": 0.60, "inst": "pluck",   "vel": 0.80, "pan": -0.15 },
  { "t": 1.00, "pitch": 69,    "dur": 0.45, "inst": "marimba", "vel": 0.72, "pan": 0.15 },
  { "t": 1.50, "pitch": 110.0, "dur": 0.90, "inst": "bass",    "vel": 0.85, "pan": 0.0 }
]
```

- **Sequencer Fields:** `t` (onset time in seconds), `pitch` (note name `"A4"`, MIDI note `69`, or frequency in Hz `440.0`), `dur` (duration in seconds), `inst` (instrument voice), `vel` (`0.0 - 1.0` velocity, default `0.8`), and `pan` (`-1.0` left to `1.0` right, default `0.0`).
- **Procedural Voices (`inst`):**
  - `pluck`: Karplus-Strong physical string model (delay-line ring buffer with low-pass damping, plus optional `"vibrato"` and `"bend"` parameters).
  - `marimba`: Woody tuned percussion bar with crisp attack and clean fundamental decay.
  - `bell`: Metallic inharmonic partial chime for chapter markers and reveal accents.
  - `bass`: Low-end foundation synthesized with 2nd and 3rd harmonics so laptop and phone speakers clearly reproduce the bass pitch.
  - `pad`: Warm sustained harmonic chord/drone layer for breathing holds.
- **Low-End Balance Rule (`20 - 120 Hz` Mud Guard):** `scripts/audio_synth.py` measures `20 - 120 Hz` RMS against `120 - 8000 Hz` midband RMS on the musical bed before final mixdown, gently attenuating sub-bass whenever `20 - 120 Hz` exceeds **`<= -2 dB`** relative to midband. Keep bass presence audible via upper harmonics (`120 - 360 Hz`) rather than sub buildup that muddies voiceover.
- **Frame-Accurate Hit Verification (`--cue-check`):** Run `python3 scripts/audio_synth.py --cues cues.json --cue-check timeline_events.json --out audio.wav` to verify visual beat timestamps (`[{"t": ...}]` or `{"events": [{"t": ..., "require_sync": true}]}`) against audio `hits` and `notes`. Reports max drift in `ms` and exits `1` if any `require_sync` event drifts beyond **`<= 45ms`** (1 frame at `24fps`).
