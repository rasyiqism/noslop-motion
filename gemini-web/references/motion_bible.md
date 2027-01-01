# Motion Bible & Series Design Tokens (`motion_bible.json`)

When producing a **series of 10-50 videos** for one channel, product, or brand, you need visual consistency without falling into a repetitive canned template. Lock **identity tokens** in a `motion_bible.json` file while allowing every episode to compose fresh scenes from the 13 pantry shelves.

---

## 1. What to Lock vs What Stays Fresh

| Lock Across All Episodes (Identity Tokens) | Vary Fresh Per Episode (Anti-Monotony) |
|---|---|
| `palette` (ground, ink, 1 signature accent hex) | Scene-to-scene kinetic flow sequence (`L01 - L24`) |
| `typography` (2-3 font families + scale ratio) | Transition order within your 2-3 allowed `TNN` choices |
| `motion_physics` (primary easing + optional `12fps` clock) | Explainer diagrams, charts, metaphors, and SVG motifs |
| `signature_transitions` (2-3 approved `TNN` codes) | Shot scales (`ECU` -> `WS` -> `CU`) matching story beats |
| `lighting` & `textures` (1 primary `LTNN` + 1 `TXNN`) | Specific visual specimen/reference art from `160_art_styles.md` |
| `audio_vo` (narrator voice, WPM cap, BPM range, LUFS) | Episode-specific SFX cues, copywriting, and pacing holds |

---

## 2. How Agents Use `motion_bible.json`

1. Copy `examples/motion_bible_example.json` into the user's series folder as `motion_bible.json` and customize the hex values, font stack, voice, and signature transitions once.
2. On every new episode, read `motion_bible.json` **first** before writing scene code or VO scripts.
3. Enforce `anti_slop_locks` (zero em dashes, zero blur glass, `bloom_intensity: 0.0`, no repeating `LNN` on adjacent scenes) across all episodes and pass the same `preflight_check.py` + `--contact-sheet` QA loop.
4. Version the bible (`"version": "1.0"`) when evolving the brand instead of silently drifting colors or fonts mid-series.
