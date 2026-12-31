# Anti-Slop Voiceover (VO) & TTS Directing Guide

Great motion graphics fall apart when paired with rushed, monotonic, drift-prone TTS narration. Direct voiceover with the same studio discipline as typography and cuts: measured pace, deliberate breath room, beat-locked per-act synthesis, and broadcast loudness targets.

---

## 1. WPM Budget & Breath Room

AI voiceover sounds frantic when every second is packed wall-to-wall with syllables. Leave physical air around every visual cut.

| Language | Spoken Pace Cap | 5.0s Act Budget (after lead-in + breath) | Target Silence / Breath Across Runtime |
|---|---|---|---|
| **Indonesian (`id`)** | `2.2 - 2.6 wps` (`132 - 156 WPM`) | Max `10 - 11 words` | `15% - 25%` of total duration |
| **English (`en`)** | `2.4 - 2.8 wps` (`144 - 168 WPM`) | Max `11 - 12 words` | `15% - 25%` of total duration |

- **Act Window Formula:** `speaking_window = (end - start) - lead_in - breath`
  - Default `lead_in`: `0.15s` after the visual cut so the eye registers the new frame before speech starts.
  - Mandatory **pre-cut air (`breath`)**: `0.25s - 0.8s` (default `0.35s`) of clean silence before the next visual cut.
  - Example on a `5.0s` act (`0.15s` lead-in, `0.35s` pre-cut air): `4.5s` speaking window -> max `11` words (`id`) or `12` words (`en`).
- **Pre-Reveal Micro-Silence:** Before a major twist or punchline, hold `0.4s - 0.8s` of breath room while the bed dips or hits a `tape_stop`/`riser`.

---

## 2. Spoken-First Writing Rules

Write for the ear, never copy-paste visual slides into TTS.

- **Short-Long-Short Sentence Rhythm:** Open crisp (`4-6 words`), expand the nuance (`9-13 words`), then land hard (`3-6 words`). Avoid chains of identical 12-word clauses.
- **Spell Out Numbers, Symbols & Units for TTS:** Never feed raw digits or compact units into a TTS model (engines misread cadence, language, or unit pronunciation).
  - Indonesian: `160` -> `seratus enam puluh`, `12fps` -> `dua belas FPS` (or `dua belas frame per detik`), `100%` -> `seratus persen`, `9:16` -> `sembilan banding enam belas`.
  - English: `160` -> `one hundred sixty`, `12fps` -> `twelve FPS` (or `twelve frames per second`), `100%` -> `one hundred percent`.
  - Keep uppercase acronyms (`FPS`, `WAV`) spaced from spelled numbers; avoid raw symbols (`%`, `&`, `/`, `+`, `=`) and lowercase shorthand (`fps`, `px`, `ms`, `khz`).
- **Separate `spoken_text` from Optional `caption_text`:** Keep `spoken_text` fully spelled out for natural TTS delivery (`"one hundred sixty styles at twelve FPS"`), and provide compact viewer-facing digits in optional `"caption_text"` (`"160 styles at 12 fps"`) on the clip entry in `vo_script.json` for `.srt` / `.vtt` subtitle export (falls back to `spoken_text` when `caption_text` is omitted).
- **VO Explains Nuance, Screen Punches Anchor (Zero Karaoke):**
  - Screen displays `2 - 4` anchor words (raw digits like `160 STYLES` or `12 FPS` belong on screen, not in TTS input).
  - Never let `screen_anchor` repeat more than `70%` of `spoken_text`.
- **Zero Slop Copy & Punctuation:** No AI buzzwords (`revolutionary`, `game-changer`, `seamless`, `cutting-edge`, `next-generation`, `di era digital yang berkembang pesat`), zero decorative emoji, and zero em dashes (`U+2014`). Use periods for hard breath stops and commas for short phrasing pauses.

---

## 3. Beat-Locked Per-Act Synthesis (Anti Timing Drift)

**Never generate one 60-second monolithic TTS blob.** Single-pass long TTS audio drifts out of sync with visual cuts, accelerates inconsistently, forces full regeneration on one typo, and cannot hold exact pre-cut silence.

Instead, synthesize **1 clip per act/beat** using the same voice/speaker configuration, then assemble deterministically with `scripts/vo_assemble.py`:

### Workflow A: Visual-Locked Mode (`--mode locked`)
Use when visual act timestamps (`start`, `end`) are fixed first:
```bash
# 1. Dry-run script lint BEFORE spending TTS credits (zero audio files needed)
python3 scripts/vo_assemble.py --script vo_script.json --check-script

# 2. Synthesize 1 clip per act (WAV, MP3, M4A, or raw 24kHz s16le PCM from Gemini TTS)

# 3. Normalize, time-check (pitch-preserving atempo <= 1.15x), and place on exact timeline
python3 scripts/vo_assemble.py --script vo_script.json --mode locked --max-tempo 1.15 --out vo_master.wav
```
If any clip exceeds `--max-tempo` (default `1.15`), `vo_assemble.py` exits `1` and prints the exact number of words to cut or seconds to widen. Never crush speech past `1.15x`.

### Workflow B: VO-First Mode (`--mode vo-first`)
Use when natural spoken rhythm should drive exact visual cut timestamps:
```bash
# Assemble clips sequentially with configurable breath gap and emit exact act cut JSON
python3 scripts/vo_assemble.py \
  --script vo_script.json --mode vo-first --gap 0.45 \
  --out vo_master.wav --emit-timeline vo_timeline.json
```
Feed the emitted `start`, `vo_start`, `vo_end`, `end`, and `total_duration` values from `vo_timeline.json` directly into your scene timeline and `cues.json`.

### Raw PCM Input (Direct Gemini TTS Output)
Gemini TTS (`gemini-2.5-flash-preview-tts`) returns raw signed-16-bit little-endian PCM (`audio/L16;rate=24000`). Set `"raw_pcm_rate": 24000` on the clip entry in `vo_script.json` (see `examples/vo_script_example.json`) so `vo_assemble.py` ingests it directly with zero manual WAV header wrapping.

### Subtitle Export (`--emit-srt` / `--emit-vtt`) & Whisper Verification (`--verify-asr`)
Both `--mode locked` and `--mode vo-first` support automatic frame-accurate subtitle generation and optional ASR verification during assembly:
```bash
python3 scripts/vo_assemble.py \
  --script vo_script.json --mode vo-first --gap 0.45 \
  --out vo_master.wav --emit-timeline vo_timeline.json \
  --emit-srt captions.srt --emit-vtt captions.vtt \
  --caption-max-chars 42 --verify-asr
```
- **`--emit-srt <out.srt>` & `--emit-vtt <out.vtt>`:** Reads each clip's optional `caption_text` (or `spoken_text` fallback), wraps text cleanly into at most `2` lines (`--caption-max-chars 42` default for `16:9`; pass `24` for `9:16` or `32` for `1:1`), and writes exact cue timestamps from each clip's assembled `vo_start` and `vo_end`.
- **`--verify-asr` (Optional Whisper Check):** When `faster_whisper` / `whisper` (Python module or `whisper` CLI) is installed locally, transcribes each assembled clip and checks normalized token overlap (`>= 0.70`) against `spoken_text`, exiting `1` on truncated or garbled TTS takes. If no Whisper engine is installed, `vo_assemble.py` prints an `[INFO]` notice and continues without error.

---

## 4. TTS Directing Prompts by Act Role

Pass an explicit directing cue for each act role so energy evolves across the video instead of flat-lining.

| Act Role | Directing Recipe | Cadence & Inflection Notes |
|---|---|---|
| **`hook`** | `crisp, slightly urgent; clean attack on the first word, zero melodrama` | Tight start, clear consonant energy, stop clean before cut |
| **`editorial`** | `calm, steady studio narrator; clear phrasing, dry editorial authority` | Even breath between clauses, conversational weight, zero hype |
| **`proof`** | `measured, clear emphasis on real numbers; grounded pace, brief beat before metrics` | Slight deliberate pause before spelled numbers so figures land |
| **`closer`** | `slightly slower final three words; decisive downward inflection, clean landing` | Unhurried takeaway, drop pitch cleanly on the final syllable |

### Provider Notes (Zero Hardcoded Keys)
- **Gemini TTS (`gemini-2.5-flash-preview-tts`):** Read the API key strictly from `GEMINI_API_KEY` environment variable. Prepend the act's `direction` as a style instruction (for example: `Read in a crisp, slightly urgent studio voice: <spoken_text>`), request `AUDIO` response modality, lock one voice name across all acts, and save raw `audio/L16;rate=24000` bytes per clip.
- **ElevenLabs / OpenAI TTS:** Lock one voice ID and consistent stability/style settings across every act clip; keep one text prompt per act rather than concatenating acts.
- **Human Mic Recording:** Record 1 clean take per act in a dry room (`48 kHz` WAV), leaving `0.3s` room tone before and after each read; `vo_assemble.py` trims head/tail air and normalizes each take automatically.

---

## 5. Broadcast Mixing & Mastering Targets

Every clip assembled by `scripts/vo_assemble.py` passes through a deterministic broadcast speech chain before mixing:

1. **Resample & Clean:** Resample to `48000 Hz` and apply a `75 Hz` high-pass filter to remove sub-rumble, desk thumps, and mic plosives.
2. **Boundary Silence Trim:** Trim dead air from the head and tail of each clip via FFmpeg `silenceremove` while preserving natural internal sentence pauses.
3. **2-Pass EBU R128 Normalization (Per Clip):** Normalize each clip to **`-16 LUFS`** integrated loudness and **`-2 dBTP`** true peak so every act sits at consistent vocal presence.
4. **Auto-Ducked Bed Mix (`scripts/audio_synth.py --vo`):** Set `"vo_duck_db": -12.0` in `cues.json` and mix `vo_master.wav` with `audio_synth.py`:
   ```bash
   python3 scripts/audio_synth.py --cues cues.json --vo vo_master.wav --out audio_mix.wav
   ```
   Target **`+8 to +10 dB` vocal headroom** above the ducked groove bed so speech stays effortless on phone speakers.
5. **Final Delivery Master (`-14 LUFS`):** Target **`-14 LUFS`** integrated loudness and **`-1.0 dBTP`** true peak ceiling on the final video master for YouTube, Reels, Shorts, and desktop playback.

---

## 6. Studio AI / TTS Voice Mastering Chain (Anti-Robotic)

When polishing AI/TTS narration in a DAW or FFmpeg post-pass, follow this exact signal order:

`Pitch Shift (Optional) -> Parametric EQ -> De-Esser -> Compressor -> True Peak Limiter`

### A. Pitch & Formant Adjustment (Optional)
- Shift **`-0.5` to `-1.0` semitone** for heavier editorial authority, or **`+0.5` semitone** for a lighter, relaxed read.
- **Hard cap:** never exceed `+-1.5` semitones (preserves natural consonant articulation).
- Always enable **Formant Preservation (ON)** so the voice does not turn muffled or chipmunk-like.

### B. Parametric EQ (Remove Boxy / Metallic AI Edge)

| Band / Filter | Frequency | Gain | Q / Slope | Purpose |
|---|---|---|---|---|
| **High-Pass Filter (HPF)** | `80 Hz` (male) / `100 Hz` (female) | - | `12 - 18 dB/oct` | Trim unneeded sub-rumble and low-end mud |
| **Low-Mid (Warmth)** | `180 - 250 Hz` | `+1.5` to `+2.5 dB` | `Q 1.2 - 1.5` | Add studio-mic vocal weight and chest warmth |
| **Mid (Boxy / Can Cut)** | `400 - 500 Hz` | `-2.0` to `-3.0 dB` | `Q 2.0 - 3.0` | Cut closed/tinny synthetic resonance |
| **Upper-Mid (Harshness)** | `2.5 - 3.5 kHz` | `-1.5` to `-2.5 dB` | `Q 2.5 - 3.5` | Soften piercing metallic AI sibilance |
| **High Shelf (Air)** | `10 - 12 kHz` | `+1.0` to `+1.5 dB` | `Q 0.7` | Add breath/clarity without harshness |

### C. Dynamics, Limiter & Room Tone
- **De-Esser:** Target **`5.5 - 7.5 kHz`**, `Split-Band` mode, **`-3` to `-6 dB`** gain reduction on harsh `s`/`sy`/`c` consonants.
- **Compressor:** Ratio **`2.5:1 - 3:1`**, **`-2` to `-4 dB`** gain reduction, Attack **`15 - 25 ms`**, Release **`80 - 120 ms`** (or Auto), Makeup Gain **`+2` to `+4 dB`**.
- **True Peak Limiter:** Ceiling **`-1.0 dBTP`**, integrated target **`-14 LUFS`** (keep peak reduction within `1 - 2 dB`).
- **Room Tone Bed:** Lay a quiet, constant room-tone ambience under narration at **`-45` to `-50 dB`** to eliminate sterile digital silence between sentences.
- **Manual Breath Rhythm:** Break uniform automated gaps; leave slightly longer breath pauses right before key reveals or numbers.
