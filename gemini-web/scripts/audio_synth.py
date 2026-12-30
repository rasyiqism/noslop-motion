#!/usr/bin/env python3
"""Procedural 48kHz stereo WAV sound-design synthesizer (v2) with VO auto-ducking.

Supported grooves:
  editorial, pulse, percussive, minimal, none

Supported fx:
  slam, click, swish, retro_click, chime, snare, riser, tape_stop, paper_tear

Supported JSON cue formats:
  1. Dict: {"duration": 30, "groove": "editorial", "bpm": 120, "hits": [{"t": 0.0, "fx": "slam"}]}
  2. List: [{"t": 0.0, "text": "...", "hit": "slam"}, ...] (auto-computes duration, defaults groove="minimal")

Usage:
  python3 audio_synth.py --cues cues.json --out audio.wav [--duration 30] [--vo voiceover.mp3]
"""
import sys

sys.dont_write_bytecode = True

import argparse
import json
import subprocess
import wave
from pathlib import Path
import numpy as np

SR = 48000

VALID_GROOVES = ("editorial", "pulse", "percussive", "minimal", "none")
_GROOVE_COMPAT = {
    "digital": "pulse",
    "acid-os": "pulse",
    "zine-kinetic": "percussive",
    "swiss-cut": "editorial",
}


def normalize_config(raw_cfg, duration_override=None):
    """Normalize dict or list cue JSON into a standard synth config dict."""
    if isinstance(raw_cfg, list):
        hits = []
        times = []
        ends = []
        for item in raw_cfg:
            if not isinstance(item, dict):
                continue
            t_val = item.get("t", item.get("time", item.get("start")))
            if isinstance(t_val, (int, float)):
                t_f = float(t_val)
                times.append(t_f)
            else:
                t_f = 0.0
            end_val = item.get("end")
            if isinstance(end_val, (int, float)):
                ends.append(float(end_val))
            fx_name = item.get("fx") if item.get("fx") is not None else item.get("hit")
            if fx_name is not None and str(fx_name).strip():
                hit_obj = {"t": t_f, "fx": str(fx_name).strip()}
                for extra in ("gain", "pan", "dur"):
                    if extra in item and item[extra] is not None:
                        hit_obj[extra] = item[extra]
                hits.append(hit_obj)

        auto_dur = (max(times) + 2.5) if times else 10.0
        if ends:
            auto_dur = max(auto_dur, max(ends))
        cfg = {
            "duration": float(duration_override) if duration_override is not None else auto_dur,
            "groove": "minimal",
            "bpm": 120.0,
            "hits": hits,
        }
        return cfg

    if isinstance(raw_cfg, dict):
        cfg = dict(raw_cfg)
        if duration_override is not None:
            cfg["duration"] = float(duration_override)
        elif "duration" not in cfg:
            raw_hits = cfg.get("hits") or cfg.get("cues") or []
            times = [
                float(h.get("t", h.get("start", 0.0)))
                for h in raw_hits
                if isinstance(h, dict) and isinstance(h.get("t", h.get("start")), (int, float))
            ]
            cfg["duration"] = (max(times) + 2.5) if times else 30.0
        return cfg

    raise ValueError("Cue JSON must be a dict or a list of cue objects")


def load_vo_pcm(vo_path, target_samples):
    """Decode any audio file (wav/mp3/m4a) to 48kHz stereo float64 via ffmpeg."""
    if not Path(vo_path).exists():
        raise FileNotFoundError(f"Voiceover file not found: {vo_path}")
    cmd = [
        "ffmpeg", "-v", "error", "-i", str(vo_path),
        "-f", "f32le", "-acodec", "pcm_f32le", "-ar", str(SR), "-ac", "2", "-"
    ]
    raw = subprocess.check_output(cmd)
    arr = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    out = np.zeros((target_samples, 2), dtype=np.float64)
    n = min(target_samples, len(arr))
    out[:n] = arr[:n]
    return out[:, 0], out[:, 1]


def synthesize(raw_cfg, vo_path=None, duration_override=None):
    cfg = normalize_config(raw_cfg, duration_override=duration_override)
    dur = float(cfg.get("duration", 30.0))
    raw_groove = str(cfg.get("groove", cfg.get("preset", "editorial"))).strip().lower()
    groove = _GROOVE_COMPAT.get(raw_groove, raw_groove)
    if groove not in VALID_GROOVES:
        print(
            f"[audio_synth] Warning: unknown groove '{raw_groove}', falling back to 'editorial' "
            f"(valid: {', '.join(VALID_GROOVES)})",
            file=sys.stderr,
        )
        groove = "editorial"
    bpm = float(cfg.get("bpm", 120.0))
    hits = cfg.get("hits") if cfg.get("hits") is not None else (cfg.get("cues") or [])
    room_tone_gain = float(cfg.get("room_tone", 0.018))
    duck_db = float(cfg.get("vo_duck_db", -10.0))

    n = max(1, int(SR * dur))
    rng = np.random.default_rng(int(cfg.get("seed", 42)))
    L = np.zeros(n, dtype=np.float64)
    R = np.zeros(n, dtype=np.float64)

    def add_mono(t_sec, sig, gain=1.0, pan=0.0):
        i0 = int(t_sec * SR)
        if i0 < 0 or i0 >= n:
            return
        i1 = min(n, i0 + len(sig))
        s = sig[: i1 - i0] * gain
        L[i0:i1] += s * np.sqrt(0.5 * (1.0 - pan))
        R[i0:i1] += s * np.sqrt(0.5 * (1.0 + pan))

    def sub_thump(d=0.28, f0=150.0, f1=42.0):
        t = np.arange(int(d * SR)) / SR
        freq = f1 + (f0 - f1) * np.exp(-t * 22.0)
        phase = 2 * np.pi * np.cumsum(freq) / SR
        env = np.exp(-t * 11.0) * (1.0 - np.exp(-t * 400.0))
        return np.tanh(np.sin(phase) * 1.4) * env

    def mech_click(d=0.035, freq=1800.0):
        t = np.arange(int(d * SR)) / SR
        return (0.55 * rng.standard_normal(len(t)) + 0.45 * np.sin(2 * np.pi * freq * t)) * np.exp(-t * 120.0)

    def paper_swish(d=0.22):
        t = np.arange(int(d * SR)) / SR
        noise = rng.standard_normal(len(t))
        smooth = np.convolve(noise, np.ones(9) / 9.0, mode="same")
        return (noise - smooth) * (np.sin(np.pi * t / d) ** 1.6) * 0.45

    def paper_tear(d=0.32):
        t = np.arange(int(d * SR)) / SR
        noise = rng.standard_normal(len(t))
        # Modulated rip texture
        rip = (0.5 + 0.5 * np.sin(2 * np.pi * (28.0 + 40.0 * t) * t)) * np.sin(np.pi * t / d)
        smooth = np.convolve(noise, np.ones(5) / 5.0, mode="same")
        return (noise - smooth) * rip * 0.55

    def retro_click(d=0.055, f=960.0):
        t = np.arange(int(d * SR)) / SR
        return np.sign(np.sin(2 * np.pi * f * t)) * np.exp(-t * 55.0) * 0.35

    def retro_chime(d=0.35):
        t = np.arange(int(d * SR)) / SR
        f = np.where(t < 0.09, 587.33, 880.0)
        phase = 2 * np.pi * np.cumsum(f) / SR
        return (0.6 * np.sin(phase) + 0.2 * np.sign(np.sin(phase))) * np.exp(-t * 9.0) * 0.42

    def snappy_snare(d=0.16):
        t = np.arange(int(d * SR)) / SR
        body = np.sin(2 * np.pi * 210 * t) * np.exp(-t * 32.0)
        snap = rng.standard_normal(len(t)) * np.exp(-t * 24.0)
        return (0.55 * body + 0.45 * snap) * 0.65

    def riser(d=1.2):
        t = np.arange(int(d * SR)) / SR
        p = t / d
        freq = 120.0 * np.exp(p * 2.5)
        phase = 2 * np.pi * np.cumsum(freq) / SR
        noise = rng.standard_normal(len(t)) * 0.35
        env = (p ** 2.4) * (1.0 - np.exp(-(d - t) * 80.0))
        return (0.55 * np.sin(phase) + noise) * env * 0.55

    def tape_stop(d=0.42):
        t = np.arange(int(d * SR)) / SR
        p = t / d
        freq = 320.0 * np.maximum(0.05, (1.0 - p) ** 2.2)
        phase = 2 * np.pi * np.cumsum(freq) / SR
        env = (1.0 - p) ** 0.7
        return np.tanh(np.sin(phase) * 1.5) * env * 0.52

    # Subtle analog room-tone warmth (prevents sterile digital silence)
    if room_tone_gain > 0:
        w = rng.standard_normal(n)
        lp = np.convolve(w, np.ones(41) / 41.0, mode="same")
        L += lp * room_tone_gain
        R += np.roll(lp, 17) * room_tone_gain

    # Subtle rhythmic bed tuned by groove ("editorial" | "pulse" | "percussive" | "minimal" | "none")
    if bpm > 0 and groove != "none":
        eighth = 60.0 / bpm / 2.0
        for idx, beat in enumerate(np.arange(0.0, max(0.0, dur - 0.3), eighth)):
            if groove == "pulse":
                if idx % 4 == 0:
                    add_mono(beat, sub_thump(0.22, 130, 46), 0.38)
                elif idx % 4 == 2:
                    add_mono(beat, retro_click(0.04, 1280 if idx % 8 == 2 else 960), 0.20, -0.25 if idx % 8 == 2 else 0.25)
            elif groove == "percussive":
                if idx % 4 == 0:
                    add_mono(beat, sub_thump(0.24, 155, 42), 0.46)
                elif idx % 4 == 2:
                    add_mono(beat, snappy_snare(0.14), 0.30)
                else:
                    add_mono(beat, mech_click(0.02, 3100), 0.11, 0.2 if idx % 2 else -0.2)
            elif groove == "minimal":
                if idx % 8 == 0:
                    add_mono(beat, sub_thump(0.18, 105, 42), 0.22)
                elif idx % 8 == 4:
                    add_mono(beat, mech_click(0.02, 2400), 0.09, 0.12 if (idx // 8) % 2 == 0 else -0.12)
            else:  # editorial
                if idx % 4 == 0:
                    add_mono(beat, sub_thump(0.20, 115, 44), 0.32)
                elif idx % 2 == 1:
                    add_mono(beat, mech_click(0.025, 2200), 0.13, 0.15 if idx % 4 == 1 else -0.15)

    fx_map = {
        "slam": lambda d: sub_thump(d or 0.32, 175, 40) * 0.68,
        "click": lambda d: mech_click(d or 0.035, 1900) * 0.35,
        "swish": lambda d: paper_swish(d or 0.24) * 0.65,
        "paper_tear": lambda d: paper_tear(d or 0.32) * 0.70,
        "retro_click": lambda d: retro_click(d or 0.06, 1350) * 0.55,
        "chime": lambda d: retro_chime(d or 0.36) * 0.72,
        "snare": lambda d: snappy_snare(d or 0.16) * 0.60,
        "riser": lambda d: riser(d or 1.2) * 0.75,
        "tape_stop": lambda d: tape_stop(d or 0.42) * 0.70,
    }
    for idx, hit in enumerate(hits):
        if not isinstance(hit, dict):
            continue
        t = float(hit.get("t", hit.get("start", 0.0)))
        raw_fx = hit.get("fx") if hit.get("fx") is not None else hit.get("hit")
        if raw_fx is None or not str(raw_fx).strip():
            continue
        fx = str(raw_fx).strip().lower()
        gain = float(hit.get("gain", 1.0))
        pan = float(hit.get("pan", 0.0))
        d = hit.get("dur", None)
        if fx in fx_map:
            add_mono(t, fx_map[fx](float(d) if d else None), gain, pan)
        else:
            valid_fx = ", ".join(sorted(fx_map.keys()))
            print(
                f"[audio_synth] Warning: unknown fx '{fx}' at t={t:.2f}s (cue #{idx}); valid fx: {valid_fx}",
                file=sys.stderr,
            )

    # Optional voiceover mixing with automatic sidechain ducking
    if vo_path:
        voL, voR = load_vo_pcm(vo_path, n)
        vo_mono = 0.5 * (np.abs(voL) + np.abs(voR))
        # Smooth 150ms RMS-like envelope for natural ducking
        win = int(0.15 * SR)
        env = np.convolve(vo_mono, np.ones(win) / win, mode="same")
        active = np.clip((env - 0.015) / 0.04, 0.0, 1.0)
        duck_factor = 10.0 ** (duck_db / 20.0)
        bed_gain = 1.0 - active * (1.0 - duck_factor)
        L = L * bed_gain + voL * 0.95
        R = R * bed_gain + voR * 0.95

    peak = max(np.max(np.abs(L)), np.max(np.abs(R)), 1e-6)
    scale = 0.78 / peak
    L = np.tanh(L * scale * 1.15) * 0.86
    R = np.tanh(R * scale * 1.15) * 0.86
    stereo = np.stack([L, R], axis=1)
    return (np.clip(stereo, -1.0, 1.0) * 32767.0).astype(np.int16)


def main():
    p = argparse.ArgumentParser(
        description="Procedural 48kHz stereo WAV sound-design synthesizer with grooves (editorial, pulse, percussive, minimal, none) and VO auto-ducking."
    )
    p.add_argument("--cues", required=True, help="Path to JSON cue file (dict with hits or list of {t, text, hit} cues)")
    p.add_argument("--out", required=True, help="Output WAV path")
    p.add_argument("--duration", type=float, default=None, help="Optional duration override in seconds")
    p.add_argument("--vo", default=None, help="Optional voiceover file (wav/mp3/m4a) with auto-ducking")
    args = p.parse_args()

    with open(args.cues, "r", encoding="utf-8") as f:
        raw_cfg = json.load(f)
    cfg = normalize_config(raw_cfg, duration_override=args.duration)
    pcm = synthesize(cfg, vo_path=args.vo)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    print(
        f"Audio written: {out_path} ({cfg['duration']:.2f}s, groove={cfg.get('groove', 'editorial')}, "
        f"{SR}Hz stereo, vo={'yes' if args.vo else 'no'})"
    )


if __name__ == "__main__":
    main()
