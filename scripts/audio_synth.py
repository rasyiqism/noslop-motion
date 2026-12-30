#!/usr/bin/env python3
"""Procedural 48kHz stereo WAV sound-design synthesizer (v3) with melodic sequencer,
Karplus-Strong plucked strings, low-end balance guard, VO auto-ducking, and --cue-check.

Supported grooves:
  editorial, pulse, percussive, minimal, none

Supported fx:
  slam, click, swish, retro_click, chime, snare, riser, tape_stop, paper_tear

Supported note instruments ("notes" list):
  pluck (Karplus-Strong physical string), marimba, bell, bass, pad

Supported JSON cue formats:
  1. Dict: {"duration": 30, "groove": "editorial", "bpm": 120, "hits": [...], "notes": [...]}
  2. List: [{"t": 0.0, "text": "...", "hit": "slam"}, ...] (auto-computes duration, defaults groove="minimal")

Usage:
  python3 audio_synth.py --cues cues.json --out audio.wav [--duration 30] [--vo voiceover.mp3]
  python3 audio_synth.py --cues cues.json --out audio.wav --cue-check events.json
"""
import sys

sys.dont_write_bytecode = True

import argparse
import json
import math
import re
import subprocess
import wave
from pathlib import Path
import numpy as np

SR = 48000
MAX_SYNC_DRIFT_MS = 45.0

VALID_GROOVES = ("editorial", "pulse", "percussive", "minimal", "none")
VALID_INSTRUMENTS = ("pluck", "marimba", "bell", "bass", "pad")
_GROOVE_COMPAT = {
    "digital": "pulse",
    "acid-os": "pulse",
    "zine-kinetic": "percussive",
    "swiss-cut": "editorial",
}

_NOTE_SEMITONES = {
    "c": 0,
    "c#": 1,
    "db": 1,
    "d": 2,
    "d#": 3,
    "eb": 3,
    "e": 4,
    "fb": 4,
    "e#": 5,
    "f": 5,
    "f#": 6,
    "gb": 6,
    "g": 7,
    "g#": 8,
    "ab": 8,
    "a": 9,
    "a#": 10,
    "bb": 10,
    "b": 11,
    "cb": 11,
    "b#": 0,
}
_NOTE_RE = re.compile(r"^\s*([A-Ga-g][#b]?)(-?\d+)\s*$")
_HZ_STR_RE = re.compile(r"^\s*([0-9]+(?:\.[0-9]+)?)\s*(?:hz)?\s*$", re.IGNORECASE)


def parse_pitch(pitch) -> float:
    """Convert note name ('A4', 'C#3', 'Bb2'), MIDI int (0..127), or Hz float to frequency in Hz."""
    if isinstance(pitch, bool):
        raise ValueError(f"Invalid pitch value: {pitch!r}")

    if isinstance(pitch, int):
        if 0 <= pitch <= 127:
            freq = 440.0 * (2.0 ** ((pitch - 69.0) / 12.0))
        else:
            freq = float(pitch)
        return float(np.clip(freq, 20.0, 16000.0))

    if isinstance(pitch, float):
        if not math.isfinite(pitch) or pitch <= 0:
            raise ValueError(f"Invalid frequency pitch: {pitch!r}")
        return float(np.clip(pitch, 20.0, 16000.0))

    if isinstance(pitch, str):
        m = _NOTE_RE.match(pitch)
        if m:
            note_key = m.group(1).lower()
            octave = int(m.group(2))
            if note_key not in _NOTE_SEMITONES:
                raise ValueError(f"Unknown note name: {pitch!r}")
            midi = (octave + 1) * 12 + _NOTE_SEMITONES[note_key]
            freq = 440.0 * (2.0 ** ((midi - 69.0) / 12.0))
            return float(np.clip(freq, 20.0, 16000.0))

        mh = _HZ_STR_RE.match(pitch)
        if mh:
            raw_num = mh.group(1)
            if "hz" not in pitch.lower() and "." not in raw_num:
                ival = int(raw_num)
                if 0 <= ival <= 127:
                    freq = 440.0 * (2.0 ** ((ival - 69.0) / 12.0))
                    return float(np.clip(freq, 20.0, 16000.0))
            freq = float(raw_num)
            return float(np.clip(freq, 20.0, 16000.0))

    raise ValueError(f"Unsupported pitch format: {pitch!r}")


def _pitch_semitone_curve(n_samples: int, dur: float, vibrato=None, bend=None) -> np.ndarray:
    """Build per-sample pitch offset curve (in semitones) for optional bend and vibrato."""
    semi = np.zeros(n_samples, dtype=np.float64)
    if n_samples <= 0:
        return semi
    t = np.arange(n_samples, dtype=np.float64) / SR

    if bend is not None and bend is not False:
        b_semi = 0.0
        b_delay = min(0.03, dur * 0.08)
        b_dur = max(0.02, min(0.25, dur * 0.40))
        if isinstance(bend, (int, float)) and not isinstance(bend, bool):
            b_semi = float(bend)
        elif isinstance(bend, dict):
            if "semitones" in bend:
                b_semi = float(bend["semitones"])
            elif "cents" in bend:
                b_semi = float(bend["cents"]) / 100.0
            if "delay" in bend:
                b_delay = max(0.0, float(bend["delay"]))
            if "dur" in bend or "time" in bend:
                b_dur = max(0.005, float(bend.get("dur", bend.get("time"))))
        if abs(b_semi) > 1e-6:
            p = np.clip((t - b_delay) / b_dur, 0.0, 1.0)
            # Smooth ease-out pitch glide
            semi += b_semi * (1.0 - (1.0 - p) ** 2.5)

    if vibrato is not None and vibrato is not False:
        v_depth = 0.0
        v_rate = 5.5
        v_delay = min(0.10, dur * 0.20)
        if vibrato is True:
            v_depth = 0.20
        elif isinstance(vibrato, (int, float)):
            v_depth = max(0.0, float(vibrato))
        elif isinstance(vibrato, dict):
            if "depth" in vibrato:
                v_depth = max(0.0, float(vibrato["depth"]))
            elif "cents" in vibrato:
                v_depth = max(0.0, float(vibrato["cents"]) / 100.0)
            else:
                v_depth = 0.20
            v_rate = max(0.1, float(vibrato.get("rate", 5.5)))
            v_delay = max(0.0, float(vibrato.get("delay", v_delay)))
        if v_depth > 1e-6:
            onset = np.clip((t - v_delay) / max(0.04, min(0.15, dur * 0.25)), 0.0, 1.0)
            semi += v_depth * onset * np.sin(2.0 * np.pi * v_rate * np.maximum(0.0, t - v_delay))

    return semi


def synth_pluck(freq: float, dur: float, vel: float, rng: np.random.Generator, vibrato=None, bend=None, damping: float = 0.46, pluck_pos: float = 0.22) -> np.ndarray:
    """Karplus-Strong physical string model with fractional delay ring buffer, low-pass damping, vibrato, and bend."""
    dur = max(0.04, float(dur))
    tail = min(0.18, max(0.05, dur * 0.25))
    total_dur = dur + tail
    total_n = max(16, int(round(total_dur * SR)))

    semi = _pitch_semitone_curve(total_n, dur, vibrato=vibrato, bend=bend)
    f_inst = np.clip(freq * (2.0 ** (semi / 12.0)), 25.0, SR * 0.40)

    # Slightly lighter lowpass factor on higher notes so upper register rings cleanly
    lp_alpha = float(np.clip(damping - 0.08 * max(0.0, math.log2(max(freq, 110.0) / 220.0)), 0.22, 0.50))
    l0 = max(4, int(round(SR / f_inst[0])))
    l_max = max(l0, int(math.ceil(SR / float(np.min(f_inst)))) + 2)
    hist_pad = l_max + 8

    # Plucked string excitation burst with pluck-position comb filtering and pick warmth
    exc = rng.standard_normal(l_max)
    comb_shift = max(1, min(l_max - 1, int(round(l0 * float(np.clip(pluck_pos, 0.05, 0.45))))))
    exc = exc - 0.62 * np.roll(exc, comb_shift)
    exc = 0.25 * np.roll(exc, 1) + 0.50 * exc + 0.25 * np.roll(exc, -1)
    exc -= np.mean(exc)
    exc_peak = float(np.max(np.abs(exc)))
    if exc_peak > 1e-9:
        exc /= exc_peak

    out = np.zeros(hist_pad + total_n, dtype=np.float64)
    out[hist_pad - l_max : hist_pad] = exc

    # Per-period decay calibrated to note duration
    cycles = max(1.0, freq * dur)
    g = float(np.clip(0.03 ** (1.0 / cycles), 0.960, 0.9985))

    pos = 0
    while pos < total_n:
        d_approx = SR / f_inst[pos] - lp_alpha
        win_end = min(total_n, pos + max(8, int(d_approx) - 3))
        d_win = SR / f_inst[pos:win_end] - lp_alpha
        min_d = float(np.min(d_win))
        step = min(win_end - pos, max(1, int(min_d) - 2))
        idx_local = np.arange(pos, pos + step, dtype=np.int64)
        d_cur = np.maximum(2.0, SR / f_inst[idx_local] - lp_alpha)
        read_pos = (hist_pad + idx_local) - d_cur
        r0 = np.floor(read_pos).astype(np.int64)
        frac = read_pos - r0
        s0 = (1.0 - frac) * out[r0] + frac * out[r0 + 1]
        s1 = (1.0 - frac) * out[r0 - 1] + frac * out[r0]
        out[hist_pad + idx_local] = g * ((1.0 - lp_alpha) * s0 + lp_alpha * s1)
        pos += step

    sig = out[hist_pad : hist_pad + total_n].copy()
    sig -= np.mean(sig)

    # Smooth micro-attack and release tail
    atk_n = min(int(0.002 * SR), total_n // 4)
    if atk_n > 1:
        sig[:atk_n] *= np.linspace(0.0, 1.0, atk_n)
    rel_start = min(total_n, int(round(dur * SR)))
    rel_n = total_n - rel_start
    if rel_n > 1:
        sig[rel_start:] *= 0.5 * (1.0 + np.cos(np.linspace(0.0, np.pi, rel_n)))

    peak = float(np.max(np.abs(sig)))
    if peak > 1e-9:
        sig /= peak
    return sig * float(vel) * 0.46


def synth_marimba(freq: float, dur: float, vel: float, rng: np.random.Generator, vibrato=None, bend=None) -> np.ndarray:
    """Tuned wooden bar marimba: strong fundamental, fast-decaying 4th harmonic, and soft mallet knock."""
    dur = max(0.04, float(dur))
    tail = min(0.14, max(0.04, dur * 0.25))
    total_n = max(16, int(round((dur + tail) * SR)))
    t = np.arange(total_n, dtype=np.float64) / SR

    semi = _pitch_semitone_curve(total_n, dur, vibrato=vibrato, bend=bend)
    f_inst = np.clip(freq * (2.0 ** (semi / 12.0)), 25.0, SR * 0.42)
    phase = 2.0 * np.pi * np.cumsum(f_inst) / SR

    tau1 = max(0.06, dur * 0.48)
    tau4 = max(0.015, dur * 0.11)
    tau10 = 0.012
    atk = 1.0 - np.exp(-t / 0.0025)

    body = (
        0.78 * np.sin(phase) * np.exp(-t / tau1)
        + 0.22 * np.sin(4.0 * phase) * np.exp(-t / tau4)
        + 0.06 * np.sin(10.0 * phase) * np.exp(-t / tau10)
    )
    # Soft band-limited mallet click
    mallet_n = min(total_n, int(0.018 * SR))
    mallet = np.zeros(total_n, dtype=np.float64)
    if mallet_n > 8:
        noise = rng.standard_normal(mallet_n)
        smooth = np.convolve(noise, np.ones(11) / 11.0, mode="same")
        tm = t[:mallet_n]
        mallet[:mallet_n] = smooth * np.exp(-tm / 0.0035) * 0.18

    sig = (body + mallet) * atk
    rel_start = min(total_n, int(round(dur * SR)))
    rel_n = total_n - rel_start
    if rel_n > 1:
        sig[rel_start:] *= 0.5 * (1.0 + np.cos(np.linspace(0.0, np.pi, rel_n)))

    peak = float(np.max(np.abs(sig)))
    if peak > 1e-9:
        sig /= peak
    return sig * float(vel) * 0.44


def synth_bell(freq: float, dur: float, vel: float, rng: np.random.Generator, vibrato=None, bend=None) -> np.ndarray:
    """Metallic FM chime/bell with inharmonic overtones and crystalline decay."""
    del rng
    dur = max(0.05, float(dur))
    tail = min(0.35, max(0.08, dur * 0.40))
    total_n = max(16, int(round((dur + tail) * SR)))
    t = np.arange(total_n, dtype=np.float64) / SR

    semi = _pitch_semitone_curve(total_n, dur, vibrato=vibrato, bend=bend)
    f_inst = np.clip(freq * (2.0 ** (semi / 12.0)), 25.0, SR * 0.35)
    phase = 2.0 * np.pi * np.cumsum(f_inst) / SR

    mod_phase = 2.756 * phase
    mod_idx = 2.1 * np.exp(-t / max(0.05, dur * 0.25))
    atk = 1.0 - np.exp(-t / 0.0015)

    carrier = np.sin(phase + mod_idx * np.sin(mod_phase)) * np.exp(-t / max(0.08, dur * 0.65))
    shimmer = (
        0.30 * np.sin(2.0 * phase) * np.exp(-t / max(0.05, dur * 0.45))
        + 0.14 * np.sin(5.404 * phase) * np.exp(-t / max(0.02, dur * 0.18))
    )
    sig = (0.72 * carrier + shimmer) * atk

    rel_start = min(total_n, int(round(dur * SR)))
    rel_n = total_n - rel_start
    if rel_n > 1:
        sig[rel_start:] *= 0.5 * (1.0 + np.cos(np.linspace(0.0, np.pi, rel_n)))

    peak = float(np.max(np.abs(sig)))
    if peak > 1e-9:
        sig /= peak
    return sig * float(vel) * 0.38


def synth_bass(freq: float, dur: float, vel: float, rng: np.random.Generator, vibrato=None, bend=None) -> np.ndarray:
    """Warm punchy bass with strong 2nd and 3rd harmonics so laptop and phone speakers read the pitch."""
    del rng
    dur = max(0.05, float(dur))
    tail = min(0.08, max(0.03, dur * 0.15))
    total_n = max(16, int(round((dur + tail) * SR)))
    t = np.arange(total_n, dtype=np.float64) / SR

    semi = _pitch_semitone_curve(total_n, dur, vibrato=vibrato, bend=bend)
    f_inst = np.clip(freq * (2.0 ** (semi / 12.0)), 25.0, SR * 0.25)
    phase = 2.0 * np.pi * np.cumsum(f_inst) / SR

    # Prominent 2nd and 3rd harmonics give missing-fundamental clarity without muddying 20-120 Hz
    bright_env = 0.55 + 0.45 * np.exp(-t / max(0.04, dur * 0.22))
    raw = (
        0.58 * np.sin(phase)
        + 0.46 * np.sin(2.0 * phase)
        + 0.28 * np.sin(3.0 * phase) * bright_env
        + 0.11 * np.sin(4.0 * phase) * np.exp(-t / max(0.03, dur * 0.16))
    )
    body = np.tanh(raw * 1.25)

    atk = 1.0 - np.exp(-t / 0.006)
    sustain = np.exp(-t / max(0.35, dur * 1.65))
    sig = body * atk * sustain

    rel_start = min(total_n, int(round(dur * SR)))
    rel_n = total_n - rel_start
    if rel_n > 1:
        sig[rel_start:] *= 0.5 * (1.0 + np.cos(np.linspace(0.0, np.pi, rel_n)))

    peak = float(np.max(np.abs(sig)))
    if peak > 1e-9:
        sig /= peak
    return sig * float(vel) * 0.44


def synth_pad(freq: float, dur: float, vel: float, rng: np.random.Generator, vibrato=None, bend=None) -> np.ndarray:
    """Lush detuned 3-voice warm synth pad with slow swell and smooth release."""
    del rng
    dur = max(0.08, float(dur))
    tail = min(0.45, max(0.10, dur * 0.35))
    total_n = max(16, int(round((dur + tail) * SR)))
    t = np.arange(total_n, dtype=np.float64) / SR

    semi = _pitch_semitone_curve(total_n, dur, vibrato=vibrato, bend=bend)
    f_base = np.clip(freq * (2.0 ** (semi / 12.0)), 25.0, SR * 0.35)

    sig = np.zeros(total_n, dtype=np.float64)
    for detune_cents, weight, ph0 in ((-7.0, 0.34, 0.0), (0.0, 0.42, 1.1), (7.0, 0.34, 2.3)):
        f_v = f_base * (2.0 ** (detune_cents / 1200.0))
        ph = ph0 + 2.0 * np.pi * np.cumsum(f_v) / SR
        sig += weight * (np.sin(ph) + 0.22 * np.sin(2.0 * ph) + 0.08 * np.sin(3.0 * ph))

    lfo = 0.92 + 0.08 * np.sin(2.0 * np.pi * 0.65 * t)
    atk_dur = min(0.32, dur * 0.35)
    atk = np.clip(t / max(0.02, atk_dur), 0.0, 1.0)
    atk = 0.5 * (1.0 - np.cos(np.pi * atk))

    sig = sig * lfo * atk
    rel_start = min(total_n, int(round(dur * SR)))
    rel_n = total_n - rel_start
    if rel_n > 1:
        sig[rel_start:] *= 0.5 * (1.0 + np.cos(np.linspace(0.0, np.pi, rel_n)))

    peak = float(np.max(np.abs(sig)))
    if peak > 1e-9:
        sig /= peak
    return sig * float(vel) * 0.30


def measure_band_balance_db(L: np.ndarray, R: np.ndarray, sr: int = SR) -> tuple[float, float, float]:
    """Measure 20-120 Hz RMS vs 120-8000 Hz RMS in dB via FFT Parseval energy."""
    n = len(L)
    if n < 64:
        return -99.0, 0.0, 0.0
    fl = np.fft.rfft(L)
    fr = np.fft.rfft(R)
    power = (np.abs(fl) ** 2) + (np.abs(fr) ** 2)
    freqs = np.fft.rfftfreq(n, d=1.0 / sr)
    low_mask = (freqs >= 20.0) & (freqs < 120.0)
    mid_mask = (freqs >= 120.0) & (freqs <= 8000.0)
    low_e = float(np.sum(power[low_mask]))
    mid_e = float(np.sum(power[mid_mask]))
    if low_e <= 1e-18 or mid_e <= 1e-18:
        return -99.0, math.sqrt(low_e), math.sqrt(mid_e)
    ratio_db = 10.0 * math.log10(low_e / mid_e)
    return ratio_db, math.sqrt(low_e), math.sqrt(mid_e)


def apply_low_end_mud_guard(L: np.ndarray, R: np.ndarray, sr: int = SR, max_low_db: float = -2.0) -> tuple[np.ndarray, np.ndarray, dict]:
    """Attenuate sub-bass gently if 20-120 Hz RMS exceeds max_low_db (-2 dB) relative to 120-8000 Hz."""
    n = len(L)
    before_db, low_rms, mid_rms = measure_band_balance_db(L, R, sr=sr)
    info = {
        "before_db": round(before_db, 2),
        "after_db": round(before_db, 2),
        "applied": False,
        "attenuation_db": 0.0,
    }
    if n < 64 or mid_rms <= 1e-9 or low_rms <= 1e-9 or before_db <= max_low_db:
        return L, R, info

    fl = np.fft.rfft(L)
    fr = np.fft.rfft(R)
    power = (np.abs(fl) ** 2) + (np.abs(fr) ** 2)
    freqs = np.fft.rfftfreq(n, d=1.0 / sr)

    # Smooth raised-cosine shelf transition 105..220 Hz: s=0 in low band, s=1 in mid/high band
    s = np.ones_like(freqs, dtype=np.float64)
    s[freqs <= 105.0] = 0.0
    xover = (freqs > 105.0) & (freqs < 220.0)
    u = (freqs[xover] - 105.0) / 115.0
    s[xover] = 0.5 * (1.0 - np.cos(np.pi * u))

    low_mask = (freqs >= 20.0) & (freqs < 120.0)
    mid_mask = (freqs >= 120.0) & (freqs <= 8000.0)
    target_ratio = 10.0 ** ((max_low_db - 0.1) / 10.0)

    # Closed-form quadratic coefficients for E(g) = sum(P * (g*(1-s) + s)^2)
    def _quad_coeffs(mask):
        p = power[mask]
        sm = s[mask]
        om = 1.0 - sm
        return float(np.sum(p * om * om)), float(np.sum(2.0 * p * om * sm)), float(np.sum(p * sm * sm))

    al, bl, cl = _quad_coeffs(low_mask)
    am, bm, cm = _quad_coeffs(mid_mask)

    lo_g = 10.0 ** (-24.0 / 20.0)
    hi_g = 1.0
    for _ in range(24):
        mid_g = 0.5 * (lo_g + hi_g)
        el = al * mid_g * mid_g + bl * mid_g + cl
        em = max(1e-18, am * mid_g * mid_g + bm * mid_g + cm)
        if (el / em) > target_ratio:
            hi_g = mid_g
        else:
            lo_g = mid_g
    g_low = lo_g

    filt = g_low + (1.0 - g_low) * s
    # Gentle subsonic taper below 20 Hz to prevent DC/rumble
    sub_mask = freqs < 20.0
    filt[sub_mask] = g_low * (0.5 * (1.0 - np.cos(np.pi * (freqs[sub_mask] / 20.0))))

    l_out = np.fft.irfft(fl * filt, n=n)
    r_out = np.fft.irfft(fr * filt, n=n)

    after_db, _, _ = measure_band_balance_db(l_out, r_out, sr=sr)
    info["after_db"] = round(after_db, 2)
    info["applied"] = True
    info["attenuation_db"] = round(max(0.0, before_db - after_db), 2)
    return l_out, r_out, info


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
            "notes": [],
        }
        return cfg

    if isinstance(raw_cfg, dict):
        cfg = dict(raw_cfg)
        if duration_override is not None:
            cfg["duration"] = float(duration_override)
        elif "duration" not in cfg:
            raw_hits = cfg.get("hits") or cfg.get("cues") or []
            raw_notes = cfg.get("notes") or []
            times = [
                float(h.get("t", h.get("start", 0.0)))
                for h in raw_hits
                if isinstance(h, dict) and isinstance(h.get("t", h.get("start")), (int, float))
            ]
            note_ends = [
                float(nt.get("t", nt.get("start", 0.0))) + float(nt.get("dur", 0.5))
                for nt in raw_notes
                if isinstance(nt, dict) and isinstance(nt.get("t", nt.get("start")), (int, float))
            ]
            all_t = times + note_ends
            cfg["duration"] = (max(all_t) + 2.5) if all_t else 30.0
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


def check_cue_sync(cfg: dict, events_path: Path, max_drift_ms: float = MAX_SYNC_DRIFT_MS) -> tuple[bool, dict]:
    """Compare visual event timestamps against audio hits and notes; fail if any require_sync event drifts > 45ms."""
    if not events_path.exists():
        raise FileNotFoundError(f"Cue-check file not found: {events_path}")

    with open(events_path, "r", encoding="utf-8") as f:
        raw_events = json.load(f)

    if isinstance(raw_events, list):
        events = raw_events
    elif isinstance(raw_events, dict):
        events = (
            raw_events.get("events")
            if isinstance(raw_events.get("events"), list)
            else raw_events.get("clips")
            if isinstance(raw_events.get("clips"), list)
            else raw_events.get("cues")
            if isinstance(raw_events.get("cues"), list)
            else raw_events.get("hits")
            if isinstance(raw_events.get("hits"), list)
            else None
        )
        if events is None:
            raise ValueError("Cue-check JSON object must contain an 'events' (or 'clips'/'cues'/'hits') list")
    else:
        raise ValueError("Cue-check JSON must be a list of event objects or an object with 'events'")

    audio_times: list[float] = []
    for h in (cfg.get("hits") if cfg.get("hits") is not None else (cfg.get("cues") or [])):
        if isinstance(h, dict):
            tv = h.get("t", h.get("start"))
            if isinstance(tv, (int, float)):
                audio_times.append(float(tv))
    for nt in (cfg.get("notes") or []):
        if isinstance(nt, dict):
            tv = nt.get("t", nt.get("start"))
            if isinstance(tv, (int, float)):
                audio_times.append(float(tv))
    audio_times.sort()

    checked = 0
    max_all_drift_ms = 0.0
    max_req_drift_ms = 0.0
    req_count = 0
    violations: list[dict] = []

    for idx, ev in enumerate(events):
        if not isinstance(ev, dict):
            continue
        t_val = ev.get("t", ev.get("time", ev.get("start", ev.get("vo_start"))))
        if not isinstance(t_val, (int, float)):
            continue
        ev_t = float(t_val)
        label = str(ev.get("label") or ev.get("name") or ev.get("act") or ev.get("beat") or f"event#{idx}")
        require_sync = bool(ev.get("require_sync", False))
        checked += 1

        if audio_times:
            nearest_t = min(audio_times, key=lambda a: abs(a - ev_t))
            drift_ms = abs(ev_t - nearest_t) * 1000.0
            signed_ms = (nearest_t - ev_t) * 1000.0
        else:
            nearest_t = None
            drift_ms = float("inf")
            signed_ms = float("inf")

        if math.isfinite(drift_ms):
            max_all_drift_ms = max(max_all_drift_ms, drift_ms)
        else:
            max_all_drift_ms = float("inf")

        if require_sync:
            req_count += 1
            if math.isfinite(drift_ms):
                max_req_drift_ms = max(max_req_drift_ms, drift_ms)
            else:
                max_req_drift_ms = float("inf")
            if drift_ms > max_drift_ms:
                violations.append({
                    "idx": idx,
                    "label": label,
                    "event_t": ev_t,
                    "nearest_audio_t": nearest_t,
                    "drift_ms": drift_ms,
                    "signed_ms": signed_ms,
                })

    report = {
        "checked": checked,
        "audio_anchors": len(audio_times),
        "require_sync_count": req_count,
        "max_drift_ms": max_all_drift_ms,
        "max_require_sync_drift_ms": max_req_drift_ms,
        "threshold_ms": max_drift_ms,
        "violations": violations,
    }
    return len(violations) == 0, report


def synthesize(raw_cfg, vo_path=None, duration_override=None, stats_out=None):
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
    notes = cfg.get("notes") or []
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
        p_clamped = float(np.clip(pan, -1.0, 1.0))
        L[i0:i1] += s * np.sqrt(0.5 * (1.0 - p_clamped))
        R[i0:i1] += s * np.sqrt(0.5 * (1.0 + p_clamped))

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

    # Melodic note sequencer ("notes": [{"t", "pitch", "dur", "inst", "vel", "pan", "vibrato", "bend"}])
    inst_map = {
        "pluck": synth_pluck,
        "marimba": synth_marimba,
        "bell": synth_bell,
        "bass": synth_bass,
        "pad": synth_pad,
    }
    rendered_notes = 0
    for idx, note in enumerate(notes):
        if not isinstance(note, dict):
            continue
        t = float(note.get("t", note.get("start", 0.0)))
        raw_pitch = note.get("pitch")
        if raw_pitch is None:
            print(f"[audio_synth] Warning: note #{idx} at t={t:.2f}s missing 'pitch'; skipping.", file=sys.stderr)
            continue
        try:
            freq = parse_pitch(raw_pitch)
        except ValueError as exc:
            print(f"[audio_synth] Warning: note #{idx} invalid pitch {raw_pitch!r} ({exc}); skipping.", file=sys.stderr)
            continue

        inst = str(note.get("inst", "pluck")).strip().lower()
        if inst not in inst_map:
            print(
                f"[audio_synth] Warning: unknown inst '{inst}' at t={t:.2f}s (note #{idx}); "
                f"valid inst: {', '.join(VALID_INSTRUMENTS)}",
                file=sys.stderr,
            )
            continue

        note_dur = max(0.04, float(note.get("dur", 0.6)))
        vel = float(np.clip(float(note.get("vel", 0.8)), 0.0, 2.0))
        pan = float(note.get("pan", 0.0))
        vibrato = note.get("vibrato")
        bend = note.get("bend")

        if inst == "pluck":
            damping = float(note.get("damping", 0.46))
            pluck_pos = float(note.get("pluck_pos", 0.22))
            sig = synth_pluck(freq, note_dur, vel, rng, vibrato=vibrato, bend=bend, damping=damping, pluck_pos=pluck_pos)
        else:
            sig = inst_map[inst](freq, note_dur, vel, rng, vibrato=vibrato, bend=bend)

        add_mono(t, sig, gain=1.0, pan=pan)
        rendered_notes += 1

    # Low-end mud guard on the musical bed before final VO mix and soft limiting
    L, R, low_end_info = apply_low_end_mud_guard(L, R, sr=SR, max_low_db=-2.0)
    if isinstance(stats_out, dict):
        stats_out["notes_count"] = rendered_notes
        stats_out["low_end_guard"] = low_end_info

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
        description="Procedural 48kHz stereo WAV sound-design synthesizer with grooves, melodic instruments (Karplus-Strong pluck, marimba, bell, bass, pad), low-end guard, VO auto-ducking, and --cue-check."
    )
    p.add_argument("--cues", required=True, help="Path to JSON cue file (dict with hits/notes or list of {t, text, hit} cues)")
    p.add_argument("--out", default=None, help="Output WAV path (required unless only --cue-check is passed)")
    p.add_argument("--duration", type=float, default=None, help="Optional duration override in seconds")
    p.add_argument("--vo", default=None, help="Optional voiceover file (wav/mp3/m4a) with auto-ducking")
    p.add_argument(
        "--cue-check",
        default=None,
        help="Optional visual timeline/events JSON ([{t,...}] or {events:[{t,...}]}); checks max drift in ms and exits 1 if any require_sync event drifts > 45ms",
    )
    args = p.parse_args()

    if not args.out and not args.cue_check:
        p.error("--out is required unless --cue-check is specified")

    with open(args.cues, "r", encoding="utf-8") as f:
        raw_cfg = json.load(f)
    cfg = normalize_config(raw_cfg, duration_override=args.duration)

    if args.cue_check:
        ok, rep = check_cue_sync(cfg, Path(args.cue_check), max_drift_ms=MAX_SYNC_DRIFT_MS)
        max_all = f"{rep['max_drift_ms']:.1f}ms" if math.isfinite(rep["max_drift_ms"]) else "inf"
        max_req = f"{rep['max_require_sync_drift_ms']:.1f}ms" if math.isfinite(rep["max_require_sync_drift_ms"]) else "inf"
        print(
            f"[CUE-CHECK] events={rep['checked']} (require_sync={rep['require_sync_count']}), "
            f"audio_anchors={rep['audio_anchors']}, max_drift={max_all}, "
            f"max_require_sync_drift={max_req} (limit={rep['threshold_ms']:.0f}ms)"
        )
        for v in rep["violations"]:
            nearest_s = f"{v['nearest_audio_t']:.3f}s" if v["nearest_audio_t"] is not None else "none"
            drift_s = f"{v['drift_ms']:.1f}ms" if math.isfinite(v["drift_ms"]) else "inf"
            print(
                f"  [FAIL] {v['label']} at t={v['event_t']:.3f}s: nearest audio={nearest_s}, "
                f"drift={drift_s} > {rep['threshold_ms']:.0f}ms",
                file=sys.stderr,
            )
        if not ok:
            print(
                f"[CUE-CHECK] FAIL: {len(rep['violations'])} require_sync event(s) drifted > {rep['threshold_ms']:.0f}ms",
                file=sys.stderr,
            )
            sys.exit(1)
        print("[CUE-CHECK] PASS")

    if not args.out:
        return

    stats: dict = {}
    pcm = synthesize(cfg, vo_path=args.vo, stats_out=stats)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    lg = stats.get("low_end_guard") or {}
    guard_str = (
        f"low_end={lg['before_db']}dB->{lg['after_db']}dB (-{lg['attenuation_db']}dB guard)"
        if lg.get("applied")
        else f"low_end={lg.get('before_db', 'n/a')}dB (ok)"
    )
    print(
        f"Audio written: {out_path} ({cfg['duration']:.2f}s, groove={cfg.get('groove', 'editorial')}, "
        f"notes={stats.get('notes_count', 0)}, {guard_str}, {SR}Hz stereo, vo={'yes' if args.vo else 'no'})"
    )


if __name__ == "__main__":
    main()
