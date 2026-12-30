#!/usr/bin/env python3
"""Anti-Slop VO Script Linter & Per-Act Broadcast Assembler.

Validates voiceover scripts before TTS synthesis (--check-script) and assembles
per-act clips (WAV/MP3/M4A or raw s16le PCM such as Gemini TTS 24kHz output)
into a broadcast-normalized 48kHz stereo WAV in locked or vo-first mode.

Dependencies: Python 3 stdlib + ffmpeg / ffprobe on PATH.

Usage:
  # Dry-run script lint (zero audio files required):
  python3 scripts/vo_assemble.py --script vo_script.json --check-script

  # Assemble into fixed visual act windows:
  python3 scripts/vo_assemble.py --script vo_script.json --mode locked --out vo_master.wav

  # Assemble VO-first and emit exact visual cut timestamps + SRT/VTT subtitles:
  python3 scripts/vo_assemble.py --script vo_script.json --mode vo-first --gap 0.45 \
    --out vo_master.wav --emit-timeline vo_timeline.json \
    --emit-srt captions.srt --emit-vtt captions.vtt [--caption-max-chars 42] [--verify-asr]
"""
import sys

sys.dont_write_bytecode = True

import argparse
import array
import importlib.util
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import wave
from collections import Counter
from pathlib import Path

SR = 48000
DEFAULT_LEAD_IN = 0.15
DEFAULT_BREATH = 0.35
DEFAULT_GAP = 0.45
DEFAULT_MAX_TEMPO = 1.15
DEFAULT_HIGHPASS_HZ = 75
DEFAULT_TARGET_LUFS = -16.0
DEFAULT_TARGET_TP = -2.0
DEFAULT_CAPTION_MAX_CHARS = 42
DEFAULT_ASR_MIN_OVERLAP = 0.70

WPS_LIMITS = {
    "id": (2.2, 2.6),
    "en": (2.4, 2.8),
}

FORBIDDEN_BUZZWORDS = [
    r"\brevolutionary\b",
    r"\brevolusioner\b",
    r"\bnext[- ]generation\b",
    r"\bseamless(?:ly)?\b",
    r"\bcutting[- ]edge\b",
    r"\bgame[- ]chang(?:er|ing)\b",
    r"\bunlock the power\b",
    r"\bunleash the power\b",
    r"\bleverage the power\b",
    r"\bin today'?s fast[- ]paced digital world\b",
    r"\bin today'?s digital world\b",
    r"\bdi era digital yang berkembang pesat\b",
    r"\bdi era digital saat ini\b",
    r"\bdi era digital modern\b",
    r"\bparadigm shift\b",
    r"\bsupercharge your\b",
    r"\belevate your\b",
    r"\bdelve into\b",
]
_BUZZWORD_PATTERNS = [(pat, re.compile(pat, re.IGNORECASE)) for pat in FORBIDDEN_BUZZWORDS]

_RAW_DIGIT_RE = re.compile(r"\d+(?:[.,:]\d+)*[a-zA-Z%]*")
_RAW_SYMBOL_RE = re.compile(r"[%$&@#+=\\<>|~^/°×€£¥]")
# Flag raw compact/lowercase unit abbreviations (e.g. "fps", "px", "ms", "khz", "db").
# Uppercase standalone acronyms like "FPS" (when paired with spelled numbers) are allowed.
_RAW_UNIT_RE = re.compile(
    r"(?<![A-Za-z])(?:[fF][pP][sS]|px|ms|kHz|khz|Hz|hz|dB|db|kB|kb|MB|mb|GB|gb|wpm|wps)(?![A-Za-z])"
)
_EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001F9FF"
    "\U0001FA00-\U0001FAFF"
    "\U00002600-\U000027BF"
    "]+"
)
_WORD_RE = re.compile(r"[A-Za-z0-9\u00C0-\u024F]+(?:'[A-Za-z]+)?")


def count_words(text: str) -> int:
    return len(_WORD_RE.findall(text))


def tokenize_norm(text: str) -> list[str]:
    return [w.lower() for w in _WORD_RE.findall(text)]


def find_unspelled_tokens(spoken_text: str) -> list[str]:
    hits: list[str] = []
    covered: list[tuple[int, int]] = []

    def _is_covered(s: int, e: int) -> bool:
        return any(cs <= s and e <= ce for cs, ce in covered)

    for m in _RAW_DIGIT_RE.finditer(spoken_text):
        covered.append((m.start(), m.end()))
        if m.group(0) not in hits:
            hits.append(m.group(0))
    for m in _RAW_SYMBOL_RE.finditer(spoken_text):
        if _is_covered(m.start(), m.end()):
            continue
        tok = m.group(0)
        if tok not in hits:
            hits.append(tok)
    for m in _RAW_UNIT_RE.finditer(spoken_text):
        if _is_covered(m.start(), m.end()):
            continue
        tok = m.group(0)
        # Allow standalone uppercase "FPS" (e.g., "dua belas FPS" / "twelve FPS")
        if tok == "FPS":
            continue
        if tok not in hits:
            hits.append(tok)
    return hits


def check_script_manifest(
    manifest: dict,
    mode: str = "locked",
    lead_in_override: float | None = None,
    breath_override: float | None = None,
) -> tuple[list[dict], list[dict]]:
    """Lint VO manifest without requiring audio files. Returns (errors, warnings)."""
    errors: list[dict] = []
    warnings: list[dict] = []

    def add_err(act: str, code: str, msg: str, hint: str) -> None:
        errors.append({"act": act, "code": code, "msg": msg, "hint": hint})

    def add_warn(act: str, code: str, msg: str, hint: str) -> None:
        warnings.append({"act": act, "code": code, "msg": msg, "hint": hint})

    if not isinstance(manifest, dict):
        add_err("manifest", "VO_INVALID_SCHEMA", "Manifest root must be a JSON object.", "Provide a dict with language, duration, and clips.")
        return errors, warnings

    lang = str(manifest.get("language", "")).strip().lower()
    if lang not in WPS_LIMITS:
        add_err(
            "manifest",
            "VO_INVALID_LANGUAGE",
            f"Unsupported or missing language '{lang}'.",
            f"Set \"language\" to one of: {', '.join(sorted(WPS_LIMITS.keys()))}.",
        )
        min_wps, max_wps = WPS_LIMITS["en"]
    else:
        min_wps, max_wps = WPS_LIMITS[lang]

    manifest_lead_in = (
        float(lead_in_override)
        if lead_in_override is not None
        else float(manifest.get("lead_in", DEFAULT_LEAD_IN))
    )
    manifest_breath = (
        float(breath_override)
        if breath_override is not None
        else float(manifest.get("breath", DEFAULT_BREATH))
    )

    if manifest_lead_in < 0:
        add_err("manifest", "VO_INVALID_LEAD_IN", f"lead_in must be >= 0 (got {manifest_lead_in}).", "Use a non-negative lead_in such as 0.15.")
    if manifest_breath < 0:
        add_err("manifest", "VO_INVALID_BREATH", f"breath must be >= 0 (got {manifest_breath}).", "Use pre-cut air between 0.25s and 0.80s.")

    total_dur = manifest.get("duration")
    if mode == "locked":
        if not isinstance(total_dur, (int, float)) or float(total_dur) <= 0:
            add_err("manifest", "VO_MISSING_DURATION", "Manifest 'duration' must be a positive number in locked mode.", "Set \"duration\" to total runtime in seconds (e.g., 30.0).")
            total_dur = None
        else:
            total_dur = float(total_dur)
    elif total_dur is not None:
        total_dur = float(total_dur)

    clips = manifest.get("clips")
    if not isinstance(clips, list) or not clips:
        add_err("manifest", "VO_NO_CLIPS", "Manifest must include a non-empty 'clips' list.", "Add at least one clip object with act, start, end, spoken_text, and audio_file.")
        return errors, warnings

    prev_end: float | None = None
    total_words = 0

    for idx, clip in enumerate(clips):
        if not isinstance(clip, dict):
            add_err(f"clip#{idx}", "VO_INVALID_CLIP", "Clip entry must be a JSON object.", "Use an object with act, start, end, role, spoken_text, screen_anchor, audio_file.")
            continue

        act = str(clip.get("act") or f"clip_{idx + 1:02d}")
        spoken_text = str(clip.get("spoken_text") or "").strip()
        screen_anchor = str(clip.get("screen_anchor") or "").strip()
        direction = str(clip.get("direction") or "").strip()
        clip_lead_in = float(lead_in_override) if lead_in_override is not None else float(clip.get("lead_in", manifest_lead_in))
        clip_breath = float(breath_override) if breath_override is not None else float(clip.get("breath", manifest_breath))

        if not spoken_text:
            add_err(act, "VO_EMPTY_TEXT", "Clip 'spoken_text' is empty.", "Write concise spoken narration for this act.")
            continue

        words = count_words(spoken_text)
        total_words += words

        # 1. Em dash & decorative emoji check
        caption_text = str(clip.get("caption_text") or "").strip()
        for field_name, field_val in (
            ("spoken_text", spoken_text),
            ("caption_text", caption_text),
            ("screen_anchor", screen_anchor),
            ("direction", direction),
        ):
            if "\u2014" in field_val:
                add_err(act, "VO_EM_DASH", f"Forbidden em dash (U+2014) found in {field_name}.", "Replace em dashes with periods, commas, colons, or hyphens.")
            if _EMOJI_RE.search(field_val):
                add_err(act, "VO_EMOJI", f"Forbidden decorative emoji found in {field_name}.", "Remove emoji from VO scripts and on-screen anchors.")

        # 2. Raw unspelled digits/symbols/units in spoken_text
        unspelled = find_unspelled_tokens(spoken_text)
        if unspelled:
            sample = ", ".join(repr(t) for t in unspelled[:6])
            add_err(
                act,
                "VO_UNSPELLED_TOKEN",
                f"Raw unspelled digit/symbol/unit in spoken_text: {sample}.",
                "Spell out numbers and units for TTS (e.g., 140 -> seratus empat puluh / one hundred forty, 12fps -> dua belas FPS / twelve FPS, 100% -> seratus persen / one hundred percent).",
            )

        # 3. Forbidden AI buzzwords
        for field_name, field_val in (("spoken_text", spoken_text), ("screen_anchor", screen_anchor)):
            if not field_val:
                continue
            for _, rx in _BUZZWORD_PATTERNS:
                m = rx.search(field_val)
                if m:
                    add_err(
                        act,
                        "VO_FORBIDDEN_BUZZWORD",
                        f"Forbidden AI buzzword '{m.group(0)}' in {field_name}.",
                        "Replace generic hype with concrete, visual, plain-spoken language.",
                    )

        # 4. Karaoke duplication check (> 70% of spoken_text repeated in screen_anchor)
        if screen_anchor:
            spoken_toks = tokenize_norm(spoken_text)
            anchor_toks = tokenize_norm(screen_anchor)
            if spoken_toks and anchor_toks:
                overlap = sum((Counter(spoken_toks) & Counter(anchor_toks)).values())
                ratio = overlap / len(spoken_toks)
                if ratio > 0.70:
                    add_err(
                        act,
                        "VO_KARAOKE_DUPLICATION",
                        f"screen_anchor repeats {ratio * 100:.0f}% ({overlap}/{len(spoken_toks)} words) of spoken_text (> 70% limit).",
                        "Let VO explain nuance while screen_anchor punches 2-4 distinct anchor words (never karaoke).",
                    )
                elif len(anchor_toks) > 7:
                    add_warn(
                        act,
                        "VO_ANCHOR_DENSE",
                        f"screen_anchor has {len(anchor_toks)} words (recommended 2-4 punchy anchor words, max 7).",
                        "Tighten screen_anchor to 2-4 visual anchor words.",
                    )

        # 5. Window & WPM budget validation
        start_val = clip.get("start")
        end_val = clip.get("end")
        has_window = isinstance(start_val, (int, float)) and isinstance(end_val, (int, float))

        if mode == "locked" and not has_window:
            add_err(act, "VO_MISSING_WINDOW", "Clip must define numeric 'start' and 'end' in locked mode.", "Add start and end timestamps in seconds.")
            continue

        if has_window:
            start_f = float(start_val)
            end_f = float(end_val)
            if start_f < 0 or end_f <= start_f:
                add_err(act, "VO_INVALID_WINDOW", f"Invalid window [{start_f:.2f}s, {end_f:.2f}s].", "Ensure 0 <= start < end.")
                continue
            if prev_end is not None and start_f < prev_end - 1e-6:
                add_err(act, "VO_WINDOW_OVERLAP", f"Clip starts at {start_f:.2f}s before previous act ends at {prev_end:.2f}s.", "Order acts sequentially with non-overlapping [start, end] windows.")
            if total_dur is not None and end_f > total_dur + 1e-6:
                add_err(act, "VO_EXCEEDS_DURATION", f"Clip ends at {end_f:.2f}s beyond manifest duration {total_dur:.2f}s.", "Extend manifest duration or shorten the final act window.")
            prev_end = end_f

            if clip_breath < 0.25:
                add_warn(act, "VO_BREATH_SHORT", f"Pre-cut breath air {clip_breath:.2f}s is below 0.25s studio floor.", "Use 0.25s - 0.80s pre-cut air so edits breathe.")

            avail = (end_f - start_f) - clip_lead_in - clip_breath
            if avail <= 0:
                add_err(
                    act,
                    "VO_WINDOW_TOO_SMALL",
                    f"Available speaking window is {avail:.2f}s (end - start - lead_in - breath <= 0).",
                    "Widen [start, end] or reduce lead_in/breath.",
                )
                continue

            wps = words / avail
            if wps > max_wps:
                max_words = max(1, math.floor(avail * max_wps))
                cut_words = max(1, words - max_words)
                extra_sec = (words / max_wps) - avail
                add_err(
                    act,
                    "VO_WPM_OVERFLOW",
                    f"{words} words in {avail:.2f}s speaking window = {wps:.2f} wps (cap {max_wps:.1f} wps for '{lang}').",
                    f"Cut at least {cut_words} word(s) (target <= {max_words} words) or widen act window by +{extra_sec:.2f}s.",
                )

    # Check overall runtime breath ratio in locked mode
    if mode == "locked" and total_dur and total_words > 0:
        nominal_wps = max_wps
        est_spoken = total_words / nominal_wps
        est_silence_ratio = (total_dur - est_spoken) / total_dur
        if est_silence_ratio < 0.12:
            pct_str = f"{max(0.0, est_silence_ratio) * 100:.1f}%" if est_silence_ratio >= 0 else "0.0% (over-packed)"
            add_warn(
                "manifest",
                "VO_LOW_BREATH_RATIO",
                f"Estimated breath/silence across {total_dur:.1f}s runtime is {pct_str} (studio target: 15% - 25%).",
                "Trim a few words across acts so the mix has 15% - 25% breathing room.",
            )

    return errors, warnings


def require_binary(name: str) -> str:
    found = shutil.which(name)
    if not found:
        raise RuntimeError(f"Required binary '{name}' not found on PATH.")
    return found


def run_cmd(cmd: list[str], capture_stderr: bool = False) -> subprocess.CompletedProcess:
    proc = subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        err_tail = (proc.stderr or proc.stdout or "").strip()[-800:]
        raise RuntimeError(f"Command failed (exit {proc.returncode}): {' '.join(cmd[:6])} ...\n{err_tail}")
    return proc


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def resolve_audio_path(raw_path: str, script_dir: Path) -> Path:
    p = Path(raw_path)
    if p.is_absolute():
        return p
    rel_to_manifest = script_dir / p
    if rel_to_manifest.exists():
        return rel_to_manifest
    return p


def build_input_args(audio_path: Path, raw_pcm_rate: int | None, raw_pcm_channels: int = 1) -> list[str]:
    if raw_pcm_rate is not None:
        return [
            "-f", "s16le",
            "-ar", str(int(raw_pcm_rate)),
            "-ac", str(int(raw_pcm_channels)),
            "-i", str(audio_path),
        ]
    return ["-i", str(audio_path)]


def build_atempo_chain(tempo: float) -> str:
    """Chain FFmpeg atempo filters safely within [0.5, 2.0] per stage."""
    parts: list[str] = []
    remaining = tempo
    while remaining > 2.0:
        parts.append("atempo=2.0")
        remaining /= 2.0
    while remaining < 0.5:
        parts.append("atempo=0.5")
        remaining /= 0.5
    parts.append(f"atempo={remaining:.6f}")
    return ",".join(parts)


def parse_loudnorm_json(stderr_text: str) -> dict | None:
    matches = list(re.finditer(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr_text, flags=re.DOTALL))
    if not matches:
        return None
    try:
        return json.loads(matches[-1].group(0))
    except json.JSONDecodeError:
        return None


def _is_finite_num(val: object) -> bool:
    try:
        f = float(str(val))
        return math.isfinite(f)
    except (TypeError, ValueError):
        return False


def preprocess_clip(
    audio_path: Path,
    raw_pcm_rate: int | None,
    raw_pcm_channels: int,
    out_clean_wav: Path,
    highpass_hz: int = DEFAULT_HIGHPASS_HZ,
) -> float:
    """Decode audio (or raw s16le PCM), resample to 48kHz mono, apply 75Hz HPF, trim head/tail silence."""
    in_args = build_input_args(audio_path, raw_pcm_rate, raw_pcm_channels)
    trim_filter = (
        f"aresample={SR},"
        "aformat=channel_layouts=mono,"
        f"highpass=f={highpass_hz},"
        "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-45dB:detection=peak,"
        "areverse,"
        "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-45dB:detection=peak,"
        "areverse,"
        "afade=t=in:st=0:d=0.005,"
        "areverse,afade=t=in:st=0:d=0.005,areverse"
    )
    cmd = ["ffmpeg", "-y", "-v", "error", *in_args, "-af", trim_filter, "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(out_clean_wav)]
    run_cmd(cmd)
    dur = wav_duration(out_clean_wav)

    # Safety fallback if clip was near-silent and silenceremove trimmed almost everything
    if dur < 0.05:
        fallback_filter = f"aresample={SR},aformat=channel_layouts=mono,highpass=f={highpass_hz}"
        cmd_fb = ["ffmpeg", "-y", "-v", "error", *in_args, "-af", fallback_filter, "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(out_clean_wav)]
        run_cmd(cmd_fb)
        dur = wav_duration(out_clean_wav)
    return dur


def apply_tempo(in_wav: Path, out_wav: Path, tempo: float) -> float:
    af = f"{build_atempo_chain(tempo)},aresample={SR}"
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(in_wav), "-af", af, "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(out_wav)]
    run_cmd(cmd)
    return wav_duration(out_wav)


def normalize_ebu_r128_2pass(
    in_wav: Path,
    out_wav: Path,
    target_lufs: float = DEFAULT_TARGET_LUFS,
    target_tp: float = DEFAULT_TARGET_TP,
) -> dict:
    """2-pass EBU R128 loudness normalization (-16 LUFS, -2 dBTP) at 48kHz mono."""
    pass1_af = f"loudnorm=I={target_lufs}:TP={target_tp}:LRA=11:print_format=json"
    p1 = run_cmd(["ffmpeg", "-hide_banner", "-i", str(in_wav), "-af", pass1_af, "-f", "null", "-"], capture_stderr=True)
    stats = parse_loudnorm_json(p1.stderr)

    valid_stats = (
        stats is not None
        and all(_is_finite_num(stats.get(k)) for k in ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset"))
    )

    if valid_stats:
        pass2_af = (
            f"loudnorm=I={target_lufs}:TP={target_tp}:LRA=11:"
            f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
            f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
            f"offset={stats['target_offset']}:linear=true,"
            f"aresample={SR}"
        )
        run_cmd(["ffmpeg", "-y", "-v", "error", "-i", str(in_wav), "-af", pass2_af, "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(out_wav)])
        return stats

    # Fallback for ultra-short or digital-silence clips where R128 returns -inf
    shutil.copyfile(in_wav, out_wav)
    return {"input_i": "-inf", "fallback": True}


def mix_mono_clips_to_stereo_wav(placements: list[tuple[float, Path]], total_duration: float, out_wav: Path, tmp_dir: Path) -> None:
    """Place 48kHz s16le mono clips at exact timestamps and write 48kHz stereo WAV."""
    total_frames = max(1, int(round(total_duration * SR)))
    mono_buf = array.array("h", [0]) * total_frames

    for start_sec, clip_wav in placements:
        with wave.open(str(clip_wav), "rb") as wf:
            if wf.getframerate() != SR or wf.getnchannels() != 1 or wf.getsampwidth() != 2:
                raise RuntimeError(f"Internal error: expected 48kHz mono s16le clip at {clip_wav}")
            raw = wf.readframes(wf.getnframes())
        samples = array.array("h")
        samples.frombytes(raw)

        i0 = max(0, int(round(start_sec * SR)))
        if i0 >= total_frames:
            continue
        copy_len = min(len(samples), total_frames - i0)
        i1 = i0 + copy_len

        # Fast path when target slice is silent (normal non-overlapping VO)
        target_slice = mono_buf[i0:i1]
        if not any(target_slice):
            mono_buf[i0:i1] = samples[:copy_len]
        else:
            for k in range(copy_len):
                val = mono_buf[i0 + k] + samples[k]
                if val > 32767:
                    val = 32767
                elif val < -32768:
                    val = -32768
                mono_buf[i0 + k] = val

    mono_path = tmp_dir / "assembled_mono.wav"
    with wave.open(str(mono_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(mono_buf.tobytes())

    out_wav.parent.mkdir(parents=True, exist_ok=True)
    run_cmd([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(mono_path),
        "-ac", "2", "-ar", str(SR), "-c:a", "pcm_s16le",
        str(out_wav),
    ])


def format_subtitle_timestamp(sec: float, vtt: bool = False) -> str:
    """Format seconds into frame-accurate HH:MM:SS,mmm (SRT) or HH:MM:SS.mmm (WebVTT)."""
    total_ms = max(0, int(round(float(sec) * 1000.0)))
    ms = total_ms % 1000
    total_s = total_ms // 1000
    s = total_s % 60
    m = (total_s // 60) % 60
    h = total_s // 3600
    sep = "." if vtt else ","
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"


def _balance_two_lines(words: list[str], max_chars: int) -> list[str] | None:
    """Fit words into 1 or 2 balanced lines each <= max_chars, or return None if > 2 lines needed."""
    joined = " ".join(words)
    if len(joined) <= max_chars:
        return [joined]
    best_pair: list[str] | None = None
    best_score = float("inf")
    for k in range(1, len(words)):
        l1 = " ".join(words[:k])
        l2 = " ".join(words[k:])
        if len(l1) <= max_chars and len(l2) <= max_chars:
            score = float(abs(len(l1) - len(l2)))
            if l1[-1:] in (",", ".", ";", ":", "!", "?"):
                score -= 4.0
            if score < best_score:
                best_score = score
                best_pair = [l1, l2]
    return best_pair


def wrap_caption_cues(
    text: str,
    start_sec: float,
    end_sec: float,
    max_chars: int = DEFAULT_CAPTION_MAX_CHARS,
) -> list[tuple[float, float, list[str]]]:
    """Wrap caption text cleanly into max 2-line cues (<= max_chars/line) spanning [start_sec, end_sec]."""
    max_chars = max(8, int(max_chars))
    clean = " ".join(str(text or "").strip().split())
    if not clean:
        return []

    start_f = max(0.0, float(start_sec))
    end_f = max(start_f + 0.05, float(end_sec))
    words = clean.split(" ")

    single = _balance_two_lines(words, max_chars)
    if single is not None:
        return [(start_f, end_f, single)]

    # Wrap greedily into <= max_chars lines, then group into 2-line cues with balanced splits
    raw_lines: list[str] = []
    cur = ""
    for w in words:
        trial = w if not cur else f"{cur} {w}"
        if len(trial) <= max_chars or not cur:
            cur = trial
        else:
            raw_lines.append(cur)
            cur = w
    if cur:
        raw_lines.append(cur)

    chunks: list[list[str]] = []
    for i in range(0, len(raw_lines), 2):
        pair = raw_lines[i : i + 2]
        pair_words = " ".join(pair).split(" ")
        rebalanced = _balance_two_lines(pair_words, max_chars)
        chunks.append(rebalanced if rebalanced is not None else pair)

    weights = [max(1, sum(len(ln) for ln in ch)) for ch in chunks]
    total_w = float(sum(weights))
    span = end_f - start_f
    out: list[tuple[float, float, list[str]]] = []
    acc = 0.0
    for idx, (ch, w) in enumerate(zip(chunks, weights)):
        c_start = start_f + span * (acc / total_w)
        acc += w
        c_end = end_f if idx == len(chunks) - 1 else (start_f + span * (acc / total_w))
        if c_end <= c_start:
            c_end = c_start + 0.01
        out.append((c_start, c_end, ch))
    return out


def build_subtitle_cues(timeline_clips: list[dict], max_chars: int = DEFAULT_CAPTION_MAX_CHARS) -> list[tuple[float, float, list[str]]]:
    cues: list[tuple[float, float, list[str]]] = []
    for clip in timeline_clips:
        text = str(clip.get("caption_text") or clip.get("spoken_text") or "").strip()
        if not text:
            continue
        cues.extend(wrap_caption_cues(text, clip["vo_start"], clip["vo_end"], max_chars=max_chars))
    return cues


def write_srt(cues: list[tuple[float, float, list[str]]], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    blocks: list[str] = []
    for idx, (st, en, lines) in enumerate(cues, start=1):
        ts_start = format_subtitle_timestamp(st, vtt=False)
        ts_end = format_subtitle_timestamp(en, vtt=False)
        if ts_end == ts_start:
            ts_end = format_subtitle_timestamp(st + 0.001, vtt=False)
        blocks.append(f"{idx}\n{ts_start} --> {ts_end}\n" + "\n".join(lines))
    content = ("\n\n".join(blocks) + "\n") if blocks else ""
    out_path.write_text(content, encoding="utf-8", newline="\n")


def write_vtt(cues: list[tuple[float, float, list[str]]], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    blocks: list[str] = ["WEBVTT"]
    for st, en, lines in cues:
        ts_start = format_subtitle_timestamp(st, vtt=True)
        ts_end = format_subtitle_timestamp(en, vtt=True)
        if ts_end == ts_start:
            ts_end = format_subtitle_timestamp(st + 0.001, vtt=True)
        blocks.append(f"{ts_start} --> {ts_end}\n" + "\n".join(lines))
    content = "\n\n".join(blocks) + "\n"
    out_path.write_text(content, encoding="utf-8", newline="\n")


def detect_asr_engine() -> str | None:
    """Detect optional installed ASR backend: 'faster_whisper', 'whisper', 'whisper_cli', or None."""
    if importlib.util.find_spec("faster_whisper") is not None:
        return "faster_whisper"
    if importlib.util.find_spec("whisper") is not None:
        return "whisper"
    if shutil.which("whisper") is not None:
        return "whisper_cli"
    return None


def compute_asr_overlap(expected_text: str, transcribed_text: str) -> tuple[float, int, int]:
    """Compute normalized token overlap ratio (matched_ref_tokens / total_ref_tokens)."""
    ref_toks = tokenize_norm(expected_text)
    hyp_toks = tokenize_norm(transcribed_text)
    if not ref_toks:
        return 1.0, 0, 0
    matched = sum((Counter(ref_toks) & Counter(hyp_toks)).values())
    return matched / float(len(ref_toks)), matched, len(ref_toks)


def verify_clips_asr(
    clip_records: list[tuple[str, Path, str]],
    lang: str,
    tmp_dir: Path,
    min_overlap: float = DEFAULT_ASR_MIN_OVERLAP,
) -> tuple[bool, list[str]]:
    """Run optional Whisper / faster-whisper ASR verification across assembled clips."""
    engine = detect_asr_engine()
    if engine is None:
        print("[INFO] Optional ASR engine (faster-whisper / whisper) not installed; skipping --verify-asr")
        return True, []

    model_name = os.environ.get("NOSLOP_WHISPER_MODEL", "base")
    whisper_lang = lang if lang in WPS_LIMITS else None
    fw_model = None
    ow_model = None

    if engine == "faster_whisper":
        from faster_whisper import WhisperModel  # type: ignore
        fw_model = WhisperModel(model_name, device="cpu", compute_type="int8")
    elif engine == "whisper":
        import whisper  # type: ignore
        ow_model = whisper.load_model(model_name)

    print(f"[ASR] Verifying {len(clip_records)} clip(s) using {engine} (model={model_name}, min_overlap={min_overlap:.2f})...")
    failures: list[str] = []
    asr_dir = tmp_dir / "asr_cli"
    if engine == "whisper_cli":
        asr_dir.mkdir(parents=True, exist_ok=True)

    for act, wav_path, expected_text in clip_records:
        if engine == "faster_whisper":
            assert fw_model is not None
            segments, _ = fw_model.transcribe(str(wav_path), language=whisper_lang, beam_size=1)
            hyp_text = " ".join(seg.text.strip() for seg in segments).strip()
        elif engine == "whisper":
            assert ow_model is not None
            res = ow_model.transcribe(str(wav_path), language=whisper_lang, fp16=False)
            hyp_text = str(res.get("text") or "").strip()
        else:
            cmd = [
                "whisper",
                str(wav_path),
                "--model", model_name,
                "--output_format", "txt",
                "--output_dir", str(asr_dir),
                "--fp16", "False",
            ]
            if whisper_lang:
                cmd += ["--language", whisper_lang]
            run_cmd(cmd)
            txt_file = asr_dir / f"{wav_path.stem}.txt"
            hyp_text = txt_file.read_text(encoding="utf-8", errors="replace").strip() if txt_file.exists() else ""

        ratio, matched, total_ref = compute_asr_overlap(expected_text, hyp_text)
        status = "PASS" if ratio >= min_overlap else "FAIL"
        print(f"  [ASR {status}] {act}: overlap={ratio * 100:.1f}% ({matched}/{total_ref} tokens)")
        if ratio < min_overlap:
            failures.append(
                f"[ERROR] {act} (VO_ASR_MISMATCH): normalized token overlap {ratio * 100:.1f}% "
                f"({matched}/{total_ref}) < {min_overlap * 100:.0f}%.\n"
                f"        Expected:    {expected_text}\n"
                f"        Transcribed: {hyp_text or '(empty)'}"
            )

    return len(failures) == 0, failures


def assemble_vo(
    manifest: dict,
    script_path: Path,
    out_path: Path,
    mode: str,
    max_tempo: float,
    gap: float,
    emit_timeline: Path | None,
    lead_in_override: float | None,
    breath_override: float | None,
    highpass_hz: int,
    target_lufs: float,
    target_tp: float,
    emit_srt: Path | None = None,
    emit_vtt: Path | None = None,
    caption_max_chars: int = DEFAULT_CAPTION_MAX_CHARS,
    verify_asr: bool = False,
) -> int:
    require_binary("ffmpeg")
    require_binary("ffprobe")

    clips = manifest.get("clips")
    if not isinstance(clips, list) or not clips:
        print("[ERROR] Manifest has no clips to assemble.", file=sys.stderr)
        return 1

    lang = str(manifest.get("language", "en")).strip().lower()
    manifest_lead_in = float(lead_in_override) if lead_in_override is not None else float(manifest.get("lead_in", DEFAULT_LEAD_IN))
    manifest_breath = float(breath_override) if breath_override is not None else float(manifest.get("breath", DEFAULT_BREATH))
    script_dir = script_path.parent

    if mode == "locked":
        dur_val = manifest.get("duration")
        if not isinstance(dur_val, (int, float)) or float(dur_val) <= 0:
            print("[ERROR] Manifest 'duration' must be a positive number in locked mode.", file=sys.stderr)
            return 1
        total_duration = float(dur_val)
    else:
        total_duration = 0.0

    overflow_errors: list[str] = []
    timeline_clips: list[dict] = []
    placements: list[tuple[float, Path]] = []
    asr_records: list[tuple[str, Path, str]] = []

    with tempfile.TemporaryDirectory(prefix="vo_assemble_") as tmp_str:
        tmp_dir = Path(tmp_str)
        cursor = 0.0

        for idx, clip in enumerate(clips):
            act = str(clip.get("act") or f"clip_{idx + 1:02d}")
            audio_raw = clip.get("audio_file")
            if not audio_raw:
                print(f"[ERROR] {act}: missing 'audio_file' path.", file=sys.stderr)
                return 1
            audio_path = resolve_audio_path(str(audio_raw), script_dir)
            if not audio_path.exists():
                print(f"[ERROR] {act}: audio file not found: {audio_path}", file=sys.stderr)
                return 1

            raw_pcm_rate = clip.get("raw_pcm_rate")
            raw_pcm_channels = int(clip.get("raw_pcm_channels", 1))
            clip_lead_in = float(lead_in_override) if lead_in_override is not None else float(clip.get("lead_in", manifest_lead_in))
            clip_breath = float(breath_override) if breath_override is not None else float(clip.get("breath", manifest_breath))
            spoken_text = str(clip.get("spoken_text") or "").strip()

            clean_wav = tmp_dir / f"{idx:03d}_clean.wav"
            trimmed_dur = preprocess_clip(
                audio_path=audio_path,
                raw_pcm_rate=int(raw_pcm_rate) if raw_pcm_rate is not None else None,
                raw_pcm_channels=raw_pcm_channels,
                out_clean_wav=clean_wav,
                highpass_hz=highpass_hz,
            )

            working_wav = clean_wav
            applied_tempo = 1.0

            if mode == "locked":
                start_val = clip.get("start")
                end_val = clip.get("end")
                if not isinstance(start_val, (int, float)) or not isinstance(end_val, (int, float)):
                    print(f"[ERROR] {act}: locked mode requires numeric 'start' and 'end'.", file=sys.stderr)
                    return 1
                act_start = float(start_val)
                act_end = float(end_val)
                avail = (act_end - act_start) - clip_lead_in - clip_breath
                if avail <= 0:
                    print(f"[ERROR] {act}: available window <= 0 ({avail:.2f}s).", file=sys.stderr)
                    return 1

                if trimmed_dur > avail:
                    needed_tempo = trimmed_dur / avail
                    if needed_tempo > max_tempo:
                        words = count_words(spoken_text)
                        extra_sec = trimmed_dur - (avail * max_tempo)
                        if words > 0:
                            eff_wps = words / trimmed_dur
                            fit_words = max(1, math.floor(avail * eff_wps))
                            cut_words = max(1, words - fit_words)
                            guidance = (
                                f"Cut ~{cut_words} word(s) (from {words} to <= {fit_words} words) "
                                f"or widen act window by +{trimmed_dur - avail:.2f}s (or +{extra_sec:.2f}s at {max_tempo:.2f}x)."
                            )
                        else:
                            guidance = f"Shorten clip by {trimmed_dur - avail:.2f}s or widen act window."
                        overflow_errors.append(
                            f"[ERROR] {act} (VO_CLIP_OVERFLOW): trimmed clip is {trimmed_dur:.2f}s vs {avail:.2f}s window "
                            f"(needs {needed_tempo:.2f}x > --max-tempo {max_tempo:.2f}x).\n"
                            f"        Fix: {guidance}"
                        )
                        continue
                    # Apply slight 0.5% margin capped at max_tempo so rounding never spills past avail
                    applied_tempo = min(max_tempo, needed_tempo * 1.005)
                    tempo_wav = tmp_dir / f"{idx:03d}_tempo.wav"
                    trimmed_dur = apply_tempo(clean_wav, tempo_wav, applied_tempo)
                    working_wav = tempo_wav

            norm_wav = tmp_dir / f"{idx:03d}_norm.wav"
            normalize_ebu_r128_2pass(working_wav, norm_wav, target_lufs=target_lufs, target_tp=target_tp)
            final_dur = wav_duration(norm_wav)

            if mode == "locked":
                act_start = float(clip["start"])
                act_end = float(clip["end"])
                vo_start = act_start + clip_lead_in
                vo_end = vo_start + final_dur
            else:
                clip_gap = float(clip.get("gap", gap))
                act_start = cursor
                vo_start = act_start + clip_lead_in
                vo_end = vo_start + final_dur
                act_end = vo_end + clip_gap
                cursor = act_end

            placements.append((vo_start, norm_wav))
            asr_records.append((act, norm_wav, spoken_text))
            caption_text = str(clip.get("caption_text") or "").strip()
            clip_entry = {
                "act": act,
                "role": str(clip.get("role") or "editorial"),
                "start": round(act_start, 3),
                "vo_start": round(vo_start, 3),
                "vo_end": round(vo_end, 3),
                "end": round(act_end, 3),
                "vo_duration": round(final_dur, 3),
                "act_duration": round(act_end - act_start, 3),
                "tempo": round(applied_tempo, 3),
                "screen_anchor": str(clip.get("screen_anchor") or ""),
                "spoken_text": spoken_text,
            }
            if caption_text:
                clip_entry["caption_text"] = caption_text
            timeline_clips.append(clip_entry)

            tempo_note = f", atempo={applied_tempo:.2f}x" if applied_tempo > 1.001 else ""
            pcm_note = f" [raw s16le {raw_pcm_rate}Hz]" if raw_pcm_rate else ""
            print(
                f"  [{act}] {vo_start:6.2f}s -> {vo_end:6.2f}s (dur {final_dur:.2f}s, act {act_start:.2f}-{act_end:.2f}s{tempo_note}){pcm_note}"
            )

        if overflow_errors:
            for line in overflow_errors:
                print(line, file=sys.stderr)
            print(f"\nVO ASSEMBLE FAIL: {len(overflow_errors)} clip(s) exceeded --max-tempo {max_tempo:.2f}x.", file=sys.stderr)
            return 1

        if verify_asr:
            asr_ok, asr_failures = verify_clips_asr(asr_records, lang=lang, tmp_dir=tmp_dir)
            if not asr_ok:
                for line in asr_failures:
                    print(line, file=sys.stderr)
                print(f"\nVO ASR FAIL: {len(asr_failures)} clip(s) failed ASR token overlap check (>= {DEFAULT_ASR_MIN_OVERLAP:.2f}).", file=sys.stderr)
                return 1

        if mode == "vo-first":
            total_duration = round(cursor, 3)

        mix_mono_clips_to_stereo_wav(placements, total_duration, out_path, tmp_dir)

    if emit_timeline is not None:
        emit_timeline.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "mode": mode,
            "language": lang,
            "sample_rate": SR,
            "lead_in": round(manifest_lead_in, 3),
            "gap": round(gap, 3) if mode == "vo-first" else None,
            "total_duration": round(total_duration, 3),
            "clips": timeline_clips,
        }
        emit_timeline.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Timeline written: {emit_timeline} (total_duration={total_duration:.3f}s, clips={len(timeline_clips)})")

    if emit_srt is not None or emit_vtt is not None:
        sub_cues = build_subtitle_cues(timeline_clips, max_chars=caption_max_chars)
        if emit_srt is not None:
            write_srt(sub_cues, emit_srt)
            print(f"SRT written: {emit_srt} (cues={len(sub_cues)}, max_chars={caption_max_chars})")
        if emit_vtt is not None:
            write_vtt(sub_cues, emit_vtt)
            print(f"VTT written: {emit_vtt} (cues={len(sub_cues)}, max_chars={caption_max_chars})")

    print(
        f"VO master written: {out_path} ({total_duration:.3f}s, {SR}Hz stereo, mode={mode}, "
        f"target={target_lufs:.1f} LUFS / {target_tp:.1f} dBTP)"
    )
    return 0


def main() -> int:
    p = argparse.ArgumentParser(
        description="Anti-Slop VO script linter (--check-script) and per-act broadcast WAV assembler (locked / vo-first)."
    )
    p.add_argument("--script", required=True, help="Path to vo_script.json manifest")
    p.add_argument("--check-script", action="store_true", help="Dry-run script linter (WPM budget, raw digits/symbols/fps, buzzwords, karaoke); needs zero audio files")
    p.add_argument("--mode", choices=("locked", "vo-first"), default="locked", help="Assembly mode: locked (fit fixed visual act windows) or vo-first (VO drives cut timestamps)")
    p.add_argument("--out", default=None, help="Output 48kHz stereo WAV path (required unless --check-script)")
    p.add_argument("--emit-timeline", default=None, help="Optional JSON path to write exact act cut timestamps (start, vo_start, vo_end, end, total_duration)")
    p.add_argument("--emit-srt", default=None, help="Optional SRT subtitle output path (uses clip caption_text or spoken_text)")
    p.add_argument("--emit-vtt", default=None, help="Optional WebVTT subtitle output path (uses clip caption_text or spoken_text)")
    p.add_argument("--caption-max-chars", type=int, default=DEFAULT_CAPTION_MAX_CHARS, help="Max characters per subtitle line, max 2 lines per cue (default: 42; use 24 for 9:16)")
    p.add_argument("--verify-asr", action="store_true", help="Verify assembled clips with optional faster-whisper/whisper ASR (token overlap >= 0.70; skips cleanly if uninstalled)")
    p.add_argument("--max-tempo", type=float, default=DEFAULT_MAX_TEMPO, help="Max pitch-preserving atempo speed-up in locked mode (default: 1.15)")
    p.add_argument("--gap", type=float, default=DEFAULT_GAP, help="Breath gap after each clip in vo-first mode in seconds (default: 0.45)")
    p.add_argument("--lead-in", type=float, default=None, help="Optional override for clip lead-in seconds (default: manifest lead_in or 0.15)")
    p.add_argument("--breath", type=float, default=None, help="Optional override for pre-cut breath air seconds (default: manifest breath or 0.35)")
    p.add_argument("--highpass", type=int, default=DEFAULT_HIGHPASS_HZ, help="High-pass filter cutoff Hz (default: 75)")
    p.add_argument("--target-lufs", type=float, default=DEFAULT_TARGET_LUFS, help="Per-clip EBU R128 loudness target in LUFS (default: -16.0)")
    p.add_argument("--target-tp", type=float, default=DEFAULT_TARGET_TP, help="Per-clip EBU R128 true-peak limit in dBTP (default: -2.0)")
    args = p.parse_args()

    script_path = Path(args.script)
    if not script_path.exists():
        print(f"[ERROR] Script manifest not found: {script_path}", file=sys.stderr)
        return 1

    try:
        manifest = json.loads(script_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"[ERROR] Invalid JSON in {script_path}: {exc}", file=sys.stderr)
        return 1

    if args.check_script:
        errors, warnings = check_script_manifest(
            manifest,
            mode=args.mode,
            lead_in_override=args.lead_in,
            breath_override=args.breath,
        )
        for w in warnings:
            print(f"[WARN]  {w['act']} ({w['code']}): {w['msg']}")
            print(f"        Fix: {w['hint']}")
        for e in errors:
            print(f"[ERROR] {e['act']} ({e['code']}): {e['msg']}")
            print(f"        Fix: {e['hint']}")
        if errors:
            print(f"\nVO SCRIPT FAIL: {len(errors)} error(s), {len(warnings)} warning(s)")
            return 1
        print(f"\nVO SCRIPT PASS: 0 errors, {len(warnings)} warning(s)")
        return 0

    if not args.out:
        print("[ERROR] --out <vo_master.wav> is required unless --check-script is set.", file=sys.stderr)
        return 1

    if args.max_tempo < 1.0:
        print(f"[ERROR] --max-tempo must be >= 1.0 (got {args.max_tempo}).", file=sys.stderr)
        return 1

    if args.caption_max_chars < 8:
        print(f"[ERROR] --caption-max-chars must be >= 8 (got {args.caption_max_chars}).", file=sys.stderr)
        return 1

    try:
        return assemble_vo(
            manifest=manifest,
            script_path=script_path,
            out_path=Path(args.out),
            mode=args.mode,
            max_tempo=args.max_tempo,
            gap=args.gap,
            emit_timeline=Path(args.emit_timeline) if args.emit_timeline else None,
            lead_in_override=args.lead_in,
            breath_override=args.breath,
            highpass_hz=args.highpass,
            target_lufs=args.target_lufs,
            target_tp=args.target_tp,
            emit_srt=Path(args.emit_srt) if args.emit_srt else None,
            emit_vtt=Path(args.emit_vtt) if args.emit_vtt else None,
            caption_max_chars=args.caption_max_chars,
            verify_asr=args.verify_asr,
        )
    except RuntimeError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
