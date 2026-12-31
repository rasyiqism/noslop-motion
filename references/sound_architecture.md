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
- **Headroom Target:** Keep VO integrated loudness at **`-16 LUFS` / `-2 dBTP`** per clip (pre-mix normalization in `vo_assemble.py`), auto-duck groove/bed by **`-12 dB`** during speech (`+8` to `+10 dB` vocal separation; `-4` to `-6 dB` GR in DAW sidechain), and master final delivery mix at **`-14 LUFS` / `-1.0 dBTP`**.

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

---

## 6. BGM Mixing, Sidechain Ducking & Final Level Targets

Use this signal order when mixing background music (BGM) under AI/TTS narration:

`BGM EQ (Mid/Side or Parametric) -> Stereo Width / Imaging -> Glue Compressor -> Sidechain Ducking`

### A. BGM Cleanup EQ (Carve the Vocal Pocket)

| Band / Filter | Frequency | Gain | Q / Slope | Mode | Purpose |
|---|---|---|---|---|---|
| **High-Pass Filter (HPF)** | `40 - 60 Hz` | - | `12 dB/oct` | Stereo | Cut wild sub-bass rumble |
| **Low-Mid Clean** | `200 - 300 Hz` | `-1.5` to `-2.5 dB` | `Q 1.5` | Mid / Stereo | Prevent low-mid buildup colliding with VO warmth |
| **Vocal Pocket (Key)** | `1.5 - 3.0 kHz` | `-2.5` to `-3.5 dB` | `Q 1.0 - 1.5` | **Mid** | Carve center space so VO articulation cuts through cleanly |
| **High Cut / Low-Pass** | `12 - 15 kHz` | - | `6 - 12 dB/oct` | Stereo | Reduce cymbal/hi-hat clash with VO air & de-esser |

### B. Stereo Imaging & Glue Compressor
- **Stereo Width / Imaging:** Lock **`< 120 Hz` to `0%` (Mono)** for rock-solid bass stability. Above **`> 300 Hz`**, widen stereo image gently to **`115% - 125%`** (`+15%` to `+25%`). Always check mono phase compatibility.
- **Glue Compressor:** Ratio **`2:1 - 3:1`**, **`-2` to `-3 dB`** gain reduction, Attack **`20 - 40 ms`**, Release **`150 - 250 ms`** (or Auto), Makeup Gain **`0 dB`**.

### C. Sidechain Ducking Parameters (Triggered by VO Track)

| Parameter | Target Range | Technical Reason |
|---|---|---|
| **Threshold** | `-24` to `-18 dB` | Consistent `-4` to `-6 dB` GR as soon as VO speaks |
| **Ratio** | `3:1 - 4:1` | Clear dip without burying the musical groove |
| **Attack** | `15 - 30 ms` | Drops instantly on first syllable |
| **Release** | `350 - 600 ms` | Returns smoothly in pauses (avoids pumping) |
| **Hold (optional)** | `150 - 250 ms` | Keeps bed tucked across short intra-phrase breaths |
| **Knee** | `Soft (4 - 6 dB)` | Natural volume transition curve |

### D. Quick NLE / DAW Implementation
- **DaVinci Resolve (Fairlight):** On A1 (VO) Dynamics, enable `Send`. On A2 (BGM) Dynamics Compressor, enable `Listen` (sidechain) and apply the table above.
- **Adobe Premiere Pro:** In Essential Sound, tag VO as `Dialogue` and BGM as `Music`. Enable `Ducking` -> `Duck against: Dialogue`, Sensitivity `5 - 6`, Reduce by `-12` to `-18 dB`, Fades `400 - 600 ms`, click `Generate Keyframes`.
- **CapCut Desktop:** Place manual volume keyframes at sentence boundaries with `0.4 - 0.6s` ramps, dipping from `-16 dB` baseline to **`-26 dB`** while VO is active.

### E. Final Mix Level Targets Summary
- **VO / Narration (post-limiter):** **`-14 LUFS`** integrated, **`-1.0 dBTP`** ceiling.
- **BGM (Intro / no VO):** **`-14` to `-18 dB`**.
- **BGM (under active VO):** **`-22` to `-26 dB`** (ducked via sidechain).
- **Room Tone / Ambience:** **`-45` to `-50 dB`** constant floor.
