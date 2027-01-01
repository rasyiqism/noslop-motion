#!/usr/bin/env python3
"""
Anti-Slop Motion Preflight Checker (Python 3 stdlib only).

Validates a deterministic motion HTML scene (and optional cues.json) before
spending CPU time rendering frames in headless Chrome.

Usage:
  python3 scripts/preflight_check.py <motion.html> [--cues cues.json] [--duration 60]
"""

import sys

sys.dont_write_bytecode = True

import argparse
import json
import os
import re
from pathlib import Path

_CSS_LEN_RE = re.compile(
    r"^([+-]?(?:\d+\.?\d*|\.\d+))(?:px|em|rem|vh|vw|vmin|vmax|pt|pc|cm|mm|in|ch|ex)?$",
    re.IGNORECASE,
)


def strip_html_comments(text: str) -> str:
    """Replace HTML comments with same-line-count spaces to preserve line numbers."""
    def _repl(m: re.Match) -> str:
        return re.sub(r"[^\n]", " ", m.group(0))
    return re.sub(r"<!--.*?-->", _repl, text, flags=re.DOTALL)


def strip_css_comments(text: str) -> str:
    def _repl(m: re.Match) -> str:
        return re.sub(r"[^\n]", " ", m.group(0))
    return re.sub(r"/\*.*?\*/", _repl, text, flags=re.DOTALL)


def strip_js_comments(text: str) -> str:
    """Strip /* ... */ and // ... comments while preserving newlines and preflight-allow markers."""
    out = []
    i = 0
    n = len(text)
    in_str = None
    while i < n:
        ch = text[i]
        if in_str:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            if ch == in_str:
                in_str = None
            i += 1
            continue
        if ch in ("'", '"', "`"):
            in_str = ch
            out.append(ch)
            i += 1
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "/":
            end = text.find("\n", i)
            if end == -1:
                end = n
            out.append(" " * (end - i))
            i = end
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "*":
            end = text.find("*/", i + 2)
            if end == -1:
                end = n
            else:
                end += 2
            chunk = text[i:end]
            out.append(re.sub(r"[^\n]", " ", chunk))
            i = end
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def line_number_at(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def line_text_at(lines: list[str], lineno: int) -> str:
    if 1 <= lineno <= len(lines):
        return lines[lineno - 1]
    return ""


def _split_top_level_commas(value: str) -> list[str]:
    parts: list[str] = []
    cur: list[str] = []
    depth = 0
    for ch in value:
        if ch == "(":
            depth += 1
            cur.append(ch)
        elif ch == ")":
            depth = max(0, depth - 1)
            cur.append(ch)
        elif ch == "," and depth == 0:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    if cur:
        parts.append("".join(cur))
    return parts


def _strip_parens(text: str) -> str:
    out: list[str] = []
    depth = 0
    for ch in text:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        elif depth == 0:
            out.append(ch)
    return "".join(out)


def find_blurred_box_shadows(css_text: str) -> list[tuple[int, str, bool, str]]:
    """
    Find box-shadow declarations whose blur-radius > 0.
    Allows `none` and hard zero-blur shadows like `10px 10px 0 #000` or `0 12px 0 rgba(...)`.
    Returns list of (char_offset, raw_layer, is_zero_offset_glow, blur_token).
    """
    findings: list[tuple[int, str, bool, str]] = []
    for m in re.finditer(r"(?<![a-zA-Z0-9_-])box-shadow\s*:\s*([^;}{]+)", css_text, flags=re.IGNORECASE):
        val = m.group(1).strip()
        val_clean = re.sub(r"\s*!important\s*$", "", val, flags=re.IGNORECASE).strip()
        if not val_clean or val_clean.lower() in ("none", "inherit", "initial", "unset", "revert"):
            continue
        for layer in _split_top_level_commas(val_clean):
            layer_s = layer.strip()
            if not layer_s:
                continue
            # Remove functional color args like rgba(0, 0, 0, 0.25) so numbers inside are ignored
            no_fn = _strip_parens(re.sub(r"[a-zA-Z_-]+\s*\(", "(", layer_s))
            lengths: list[tuple[float, str]] = []
            for tok in no_fn.split():
                lm = _CSS_LEN_RE.match(tok)
                if lm:
                    lengths.append((float(lm.group(1)), tok))
            if len(lengths) >= 3:
                ox, _ = lengths[0]
                oy, _ = lengths[1]
                blur_val, blur_tok = lengths[2]
                if blur_val > 0.0:
                    is_glow = (ox == 0.0 and oy == 0.0)
                    findings.append((m.start(), layer_s, is_glow, blur_tok))
                    break
    return findings


def check_html(html_path: Path, require_recipe: bool = False) -> tuple[list[dict], list[dict]]:
    errors: list[dict] = []
    warnings: list[dict] = []

    raw = html_path.read_text(encoding="utf-8", errors="replace")
    raw_lines = raw.splitlines()
    clean_html = strip_html_comments(raw)
    html_dir = html_path.resolve().parent

    def add_err(lineno: int, code: str, msg: str, hint: str):
        errors.append({"file": str(html_path), "line": lineno, "code": code, "msg": msg, "hint": hint})

    def add_warn(lineno: int, code: str, msg: str, hint: str):
        warnings.append({"file": str(html_path), "line": lineno, "code": code, "msg": msg, "hint": hint})

    # --- 1. Extract <script> blocks and check Determinism ---
    script_blocks = list(re.finditer(r"<script\b[^>]*>(.*?)</script>", clean_html, flags=re.DOTALL | re.IGNORECASE))
    has_render_at = False

    nondet_js_patterns = [
        (
            r"\bMath\.random\s*\(",
            "NONDET_MATH_RANDOM",
            "Non-deterministic Math.random() inside <script>",
            "Replace with a seeded deterministic hash/PRNG based on frame or time t (e.g. hash(seed)).",
        ),
        (
            r"\bDate\.now\s*\(",
            "NONDET_DATE_NOW",
            "Non-deterministic Date.now() inside <script>",
            "Drive all motion strictly from the t parameter passed to window.renderAt(t).",
        ),
        (
            r"\bperformance\.now\s*\(",
            "NONDET_PERF_NOW",
            "Non-deterministic performance.now() inside <script>",
            "Drive all motion strictly from the t parameter passed to window.renderAt(t).",
        ),
        (
            r"\brequestAnimationFrame\s*\(",
            "NONDET_RAF",
            "Non-deterministic requestAnimationFrame() inside <script>",
            "Remove rAF animation loops; headless Chrome seeks frames via window.renderAt(t). "
            "(For click-only browser preview controls, mark the line with `// preflight-allow`.)",
        ),
    ]

    for m in script_blocks:
        body_start = m.start(1)
        body_raw = m.group(1)
        body_clean = strip_js_comments(body_raw)

        if re.search(r"\bwindow\.renderAt\s*=", body_clean) or (
            re.search(r"\bfunction\s+renderAt\s*\(", body_clean) and "window.renderAt" in body_clean
        ):
            has_render_at = True

        for pat, code, msg, hint in nondet_js_patterns:
            for hit in re.finditer(pat, body_clean):
                lineno = line_number_at(raw, body_start + hit.start())
                orig_line = line_text_at(raw_lines, lineno)
                if "preflight-allow" in orig_line:
                    continue
                add_err(lineno, code, msg, hint)

    if not has_render_at:
        add_err(
            1,
            "MISSING_RENDER_AT",
            "Missing window.renderAt(t) entrypoint in <script>",
            "Expose `window.renderAt = function(t) { ... };` so render.mjs can seek every frame deterministically.",
        )

    # --- 2. Extract <style> blocks and check CSS Determinism & Anti-Slop ---
    style_blocks = list(re.finditer(r"<style\b[^>]*>(.*?)</style>", clean_html, flags=re.DOTALL | re.IGNORECASE))
    has_font_face = False

    for m in style_blocks:
        body_start = m.start(1)
        body_clean = strip_css_comments(m.group(1))

        if re.search(r"@font-face\b", body_clean, flags=re.IGNORECASE):
            has_font_face = True

        # CSS transition: (ignore transition: none)
        for hit in re.finditer(r"(?<![a-zA-Z0-9_-])transition\s*:\s*([^;}\n]+)", body_clean, flags=re.IGNORECASE):
            val = hit.group(1).strip().lower()
            if val in ("none", "none !important"):
                continue
            lineno = line_number_at(raw, body_start + hit.start())
            if "preflight-allow" in line_text_at(raw_lines, lineno):
                continue
            add_err(
                lineno,
                "NONDET_CSS_TRANSITION",
                f"CSS `transition: {hit.group(1).strip()}` is non-deterministic under frame-seeking",
                "Remove CSS transitions and compute all property interpolation inside window.renderAt(t).",
            )

        # CSS @keyframes
        for hit in re.finditer(r"@(?:-webkit-)?keyframes\b", body_clean, flags=re.IGNORECASE):
            lineno = line_number_at(raw, body_start + hit.start())
            if "preflight-allow" in line_text_at(raw_lines, lineno):
                continue
            add_err(
                lineno,
                "NONDET_CSS_KEYFRAMES",
                "CSS `@keyframes` is non-deterministic under frame-seeking",
                "Replace CSS @keyframes with deterministic time-based math inside window.renderAt(t).",
            )

        # Blurred box-shadow check (both 0 0 <blur> neon glow AND offset <x> <y> <blur> soft shadow)
        for offset, layer_s, is_glow, blur_tok in find_blurred_box_shadows(body_clean):
            lineno = line_number_at(raw, body_start + offset)
            if "preflight-allow" in line_text_at(raw_lines, lineno):
                continue
            if is_glow:
                add_warn(
                    lineno,
                    "SLOP_NEON_GLOW",
                    f"Soft neon box-shadow blur (`{layer_s}`) detected",
                    "Use hard zero-blur offset shadows (e.g. `10px 10px 0 #0A0A0A`) or flat high-contrast edges instead of soft glow.",
                )
            else:
                add_warn(
                    lineno,
                    "SLOP_SOFT_SHADOW",
                    f"Blurred box-shadow (`{layer_s}`, blur={blur_tok}) detected",
                    "Use hard zero-blur offset shadows (e.g. `4px 4px 0 #0A0A0A`) or `box-shadow: none` instead of blurred drop shadows.",
                )

    # --- 3. Performance & Anti-Slop across full HTML ---
    # <feTurbulence (CPU freeze trap)
    for hit in re.finditer(r"<feTurbulence\b", clean_html, flags=re.IGNORECASE):
        lineno = line_number_at(raw, hit.start())
        add_err(
            lineno,
            "PERF_FE_TURBULENCE",
            "SVG `<feTurbulence>` detected (CPU freeze trap in headless Chrome)",
            "Pre-bake a small 256x256 tiled noise canvas once at startup (makeNoiseDataURL) instead of SVG feTurbulence.",
        )

    # backdrop-filter: blur(...) anywhere (style block or inline style)
    for hit in re.finditer(r"(?:-webkit-)?backdrop-filter\s*:\s*[^;\"'}]*blur\s*\(", clean_html, flags=re.IGNORECASE):
        lineno = line_number_at(raw, hit.start())
        add_err(
            lineno,
            "SLOP_BACKDROP_BLUR",
            "Glassmorphism `backdrop-filter: blur(...)` detected",
            "Remove backdrop-filter blur; use opaque editorial paper, solid borders, or high-contrast ink blocks.",
        )

    # Default AI dark-slate background (#0F172A, #1E293B)
    for hit in re.finditer(r"#(?:0f172a|1e293b)\b", clean_html, flags=re.IGNORECASE):
        lineno = line_number_at(raw, hit.start())
        if "preflight-allow" in line_text_at(raw_lines, lineno):
            continue
        add_err(
            lineno,
            "SLOP_DEFAULT_BG",
            f"Default AI dark-slate color `{hit.group(0).upper()}` detected",
            "Pick an intentional palette from references/color_palettes.md (e.g. #F3EFE6 archival paper or #0A0A0B obsidian ink).",
        )

    # Literal em dash (U+2014) in HTML/JS content
    for hit in re.finditer("\u2014", clean_html):
        lineno = line_number_at(raw, hit.start())
        if "preflight-allow" in line_text_at(raw_lines, lineno):
            continue
        add_err(
            lineno,
            "SLOP_EM_DASH",
            "Em dash (U+2014) detected in scene file",
            "Replace em dashes with periods, colons, line breaks, or slashes (`//`).",
        )

    # Slow PPT Motion-In entrance detector inside <script> blocks (0.50s-1.50s easeOutExpo/easeOutBack)
    _slow_prog_re = re.compile(
        r"\beaseOut(?:Expo|Back)\s*\(\s*prog\s*\(\s*[a-zA-Z_]\w*\s*,\s*(\d+(?:\.\d+)?)(?:\s*\+\s*[^,]+)?\s*,\s*(\d+(?:\.\d+)?)(?:\s*\+\s*[^),]+)?\s*\)",
    )
    _slow_div_re = re.compile(
        r"\beaseOut(?:Expo|Back)\s*\(\s*(?:\([^)]*\)|[a-zA-Z_]\w*)\s*/\s*(\d+(?:\.\d+)?)\s*\)",
    )
    for sm in script_blocks:
        js_clean = strip_js_comments(sm.group(1))
        js_off = sm.start(1)
        for hm in _slow_prog_re.finditer(js_clean):
            dur_s = float(hm.group(2)) - float(hm.group(1))
            if 0.50 <= dur_s <= 1.50:
                lineno = line_number_at(raw, js_off + hm.start())
                if "preflight-allow" in line_text_at(raw_lines, lineno):
                    continue
                add_warn(
                    lineno,
                    "SLOP_SLOW_ENTRANCE",
                    f"Slow PPT-style entrance duration ({dur_s:.2f}s >= 0.50s) in `{hm.group(0)[:56]}`",
                    "Keep element entrances snappy at 0.08s-0.30s (`snapEntry` / `impactPunch` / mask wipe); reserve >= 0.50s for continuous camera drift only (references/motion_and_transitions.md).",
                )
        for hm in _slow_div_re.finditer(js_clean):
            dur_s = float(hm.group(1))
            if 0.50 <= dur_s <= 1.50:
                lineno = line_number_at(raw, js_off + hm.start())
                if "preflight-allow" in line_text_at(raw_lines, lineno):
                    continue
                add_warn(
                    lineno,
                    "SLOP_SLOW_ENTRANCE",
                    f"Slow PPT-style entrance duration ({dur_s:.2f}s >= 0.50s) in `{hm.group(0)[:56]}`",
                    "Keep element entrances snappy at 0.08s-0.30s (`snapEntry` / `impactPunch` / mask wipe); reserve >= 0.50s for continuous camera drift only (references/motion_and_transitions.md).",
                )

    # Forbidden AI copywriting buzzwords in visible markup/strings
    buzz_pat = re.compile(
        r"\b(?:revolutionary|game[- ]chang(?:er|ing)|next[- ]generation|cutting[- ]edge|unlock the power|seamless(?:ly)?)\b"
        r"|di era digital yang berkembang pesat",
        flags=re.IGNORECASE,
    )
    visible_only = re.sub(r"<style\b[^>]*>.*?</style>", "", clean_html, flags=re.DOTALL | re.IGNORECASE)
    for hit in buzz_pat.finditer(visible_only):
        lineno = line_number_at(raw, raw.find(hit.group(0)))
        if lineno > 0 and "preflight-allow" in line_text_at(raw_lines, lineno):
            continue
        add_err(
            max(1, lineno),
            "SLOP_BUZZWORD",
            f"Forbidden AI buzzword `{hit.group(0)}` detected",
            "Replace with concrete, verb-first copy (see references/video_copywriting.md).",
        )

    # Consecutive duplicate data-layout="LNN" / data-transition="TNN"
    prev_layout = None
    for hit in re.finditer(r'data-layout\s*=\s*["\']\s*(L\d{2})\s*["\']', clean_html, flags=re.IGNORECASE):
        cur = hit.group(1).upper()
        lineno = line_number_at(raw, hit.start())
        if prev_layout == cur and "preflight-allow" not in line_text_at(raw_lines, lineno):
            add_err(
                lineno,
                "LAYOUT_REPEAT",
                f"Consecutive duplicate `data-layout=\"{cur}\"` detected",
                "Alternate layout blueprints from references/framing_and_formats.md (No-Repeat Law).",
            )
        prev_layout = cur

    prev_trans = None
    trans_seq: list[tuple[str, int]] = []
    for hit in re.finditer(r'data-transition\s*=\s*["\']\s*(T\d{2})\s*["\']', clean_html, flags=re.IGNORECASE):
        cur = hit.group(1).upper()
        lineno = line_number_at(raw, hit.start())
        if prev_trans == cur and cur != "T16" and "preflight-allow" not in line_text_at(raw_lines, lineno):
            add_err(
                lineno,
                "TRANSITION_REPEAT",
                f"Consecutive duplicate `data-transition=\"{cur}\"` detected",
                "Rotate transitions from references/motion_and_transitions.md (Anti-Monotony Rotation Rule).",
            )
        prev_trans = cur
        if "preflight-allow" not in line_text_at(raw_lines, lineno):
            trans_seq.append((cur, lineno))

    # Optional PPT/density heuristics (backward-compatible; trigger only when data-duration / data-transition / data-beats are present)
    heavy_codes = {"T01", "T04", "T05", "T06", "T10", "T11", "T12", "T15"}
    scene_durs: list[tuple[float, int]] = []
    for hit in re.finditer(r'data-duration\s*=\s*["\']\s*(\d+(?:\.\d+)?)\s*["\']', clean_html, flags=re.IGNORECASE):
        lineno = line_number_at(raw, hit.start())
        if "preflight-allow" in line_text_at(raw_lines, lineno):
            continue
        dur_val = float(hit.group(1))
        if dur_val > 0:
            scene_durs.append((dur_val, lineno))

    if len(scene_durs) >= 4:
        vals = [v for v, _ in scene_durs]
        mean_d = sum(vals) / len(vals)
        spread = (max(vals) - min(vals)) / mean_d if mean_d > 0 else 0.0
        var = sum((v - mean_d) ** 2 for v in vals) / len(vals)
        cv = (var ** 0.5) / mean_d if mean_d > 0 else 0.0
        if cv < 0.12 or spread < 0.20:
            add_warn(
                scene_durs[0][1],
                "PPT_UNIFORM_CADENCE",
                f"Uniform scene durations detected ({', '.join(f'{v:.1f}s' for v in vals)}; spread={spread*100:.0f}%)",
                "Vary macro scene lengths (Fast-Fast-Hold) with >= 25% spread instead of uniform PPT slides (see references/pacing_and_story.md).",
            )

    # Heavy transition overload: 3 consecutive heavy wipes OR > 1 heavy wipe per 5s when total duration is known from data-duration
    heavy_streak = 0
    for code, lineno in trans_seq:
        if code in heavy_codes:
            heavy_streak += 1
            if heavy_streak == 3:
                add_warn(
                    lineno,
                    "TRANSITION_HEAVY_OVERLOAD",
                    f"3 consecutive heavy full-stage transitions ending with `{code}` detected",
                    "Mix in light continuity/beat moves (T03, T08, T09, T16 or B01-B12 in-place beats) to avoid PPT slide-wipe fatigue.",
                )
        else:
            heavy_streak = 0

    if scene_durs and trans_seq:
        total_d = sum(v for v, _ in scene_durs)
        heavy_count = sum(1 for c, _ in trans_seq if c in heavy_codes)
        if total_d > 0 and heavy_count > 1 and (total_d / heavy_count) < 5.0:
            add_warn(
                trans_seq[0][1],
                "TRANSITION_HEAVY_OVERLOAD",
                f"Heavy wipe density too high ({heavy_count} heavy wipes in {total_d:.1f}s = 1 every {total_d/heavy_count:.1f}s < 5.0s)",
                "Limit heavy wipes to major act breaks and evolve scenes in place using B01-B12 keyword beats.",
            )

    # Sparse scene beats: long scene (>= 6.0s) explicitly annotated with data-beats <= 1
    for tag_m in re.finditer(r"<[a-zA-Z0-9_-]+[^>]*>", clean_html):
        tag = tag_m.group(0)
        dm = re.search(r'data-duration\s*=\s*["\']\s*(\d+(?:\.\d+)?)\s*["\']', tag, flags=re.IGNORECASE)
        bm = re.search(r'data-beats\s*=\s*["\']\s*(\d+)\s*["\']', tag, flags=re.IGNORECASE)
        if dm and bm:
            lineno = line_number_at(raw, tag_m.start())
            if "preflight-allow" in line_text_at(raw_lines, lineno):
                continue
            d_val = float(dm.group(1))
            b_val = int(bm.group(1))
            sec_per_beat = d_val / max(b_val, 1)
            if d_val >= 6.0 and sec_per_beat > 5.0:
                add_warn(
                    lineno,
                    "SPARSE_SCENE_BEATS",
                    f"Long scene ({d_val:.1f}s) has sparse beats (`data-beats=\"{b_val}\"`, {sec_per_beat:.1f}s/beat > 5.0s/beat)",
                    "Map each sentence/keyword to a reactive B01-B12 beat (target 1 beat every 1.5s-4.0s, bursts 0.5s-1.2s; see references/pacing_and_story.md).",
                )

    # PPT Text-Wall detector: flag visible non-subtitle text blocks with > 8 words (double-reading risk when subtitles exist)
    body_m = re.search(r"<body\b[^>]*>(.*?)</body>", clean_html, flags=re.IGNORECASE | re.DOTALL)
    body_html = body_m.group(1) if body_m else clean_html
    body_offset = body_m.start(1) if body_m else 0
    body_no_scripts = re.sub(
        r"<(script|style|svg)\b[^>]*>.*?</\1>",
        lambda m: re.sub(r"[^\n]", " ", m.group(0)),
        body_html,
        flags=re.IGNORECASE | re.DOTALL,
    )
    for blk in re.finditer(r"<(h[1-4]|p|li)\b([^>]*)>(.*?)</\1>", body_no_scripts, flags=re.IGNORECASE | re.DOTALL):
        attrs = blk.group(2)
        inner = blk.group(3)
        lineno = line_number_at(raw, body_offset + blk.start())
        if "preflight-allow" in line_text_at(raw_lines, lineno):
            continue
        if re.search(r'(?:data-subtitle|data-caption|class\s*=\s*["\'][^"\']*\b(?:subtitle|caption|srt|vtt)\b)', attrs, flags=re.IGNORECASE):
            continue
        visible_text = re.sub(r"<[^>]+>", " ", inner)
        visible_text = re.sub(r"\s+", " ", visible_text).strip()
        words = re.findall(r"[A-Za-z0-9][A-Za-z0-9'%-]*", visible_text)
        if len(words) > 8:
            snippet = " ".join(words[:7]) + "..."
            add_warn(
                lineno,
                "SLOP_TEXT_WALL",
                f"Canvas `<{blk.group(1).lower()}>` has {len(words)} words (`{snippet}`), risking PPT double-reading with subtitles",
                "Compress to 0-3 last-resort keywords or a visual metaphor and keep full sentences in subtitles/VO (see references/video_copywriting.md).",
            )

    # Cumulative non-subtitle word count per <section> (catches 4 short labels = 16 words PPT screen)
    _sub_el_re = re.compile(
        r"<([a-z0-9]+)\b[^>]*(?:data-subtitle|data-caption|class\s*=\s*[\"'][^\"']*\b(?:subtitle|caption|srt|vtt)\b)[^>]*>.*?</\1>",
        flags=re.IGNORECASE | re.DOTALL,
    )
    for sec in re.finditer(r"<section\b([^>]*)>(.*?)</section>", body_no_scripts, flags=re.IGNORECASE | re.DOTALL):
        s_attrs, s_inner = sec.group(1), sec.group(2)
        s_line = line_number_at(raw, body_offset + sec.start())
        if "preflight-allow" in line_text_at(raw_lines, s_line):
            continue
        beats_m = re.search(r'\bdata-beats\s*=\s*["\']?(\d+)', s_attrs, flags=re.IGNORECASE)
        beats = max(1, int(beats_m.group(1))) if beats_m else 1
        stripped = _sub_el_re.sub(" ", s_inner)
        stripped = re.sub(r"<[^>]+>", " ", stripped)
        s_words = re.findall(r"[A-Za-z0-9][A-Za-z0-9'%-]*", stripped)
        w_count = len(s_words)
        w_per_beat = w_count / beats
        if w_count > 10 and (beats <= 2 or w_per_beat > 4.0):
            snippet = " ".join(s_words[:7]) + "..."
            add_warn(
                s_line,
                "SLOP_FRAME_WORD_COUNT",
                f"Cumulative `<section>` text has {w_count} non-subtitle words across {beats} beat(s) ({w_per_beat:.1f} words/beat: `{snippet}`)",
                "Keep <= 10 words total on static/2-beat screens or <= 4 canvas words per beat; move explanations into subtitles/VO (references/video_copywriting.md).",
            )

    # Inline style blurred box-shadow check
    for m in re.finditer(r'style\s*=\s*(["\'])(.*?)\1', clean_html, flags=re.DOTALL | re.IGNORECASE):
        for offset, layer_s, is_glow, blur_tok in find_blurred_box_shadows(m.group(2)):
            lineno = line_number_at(raw, m.start(2) + offset)
            if "preflight-allow" in line_text_at(raw_lines, lineno):
                continue
            if is_glow:
                add_warn(
                    lineno,
                    "SLOP_NEON_GLOW",
                    f"Inline soft neon box-shadow blur (`{layer_s}`) detected",
                    "Use hard zero-blur offset shadows (`Xpx Ypx 0 #color`) instead of soft neon blur.",
                )
            else:
                add_warn(
                    lineno,
                    "SLOP_SOFT_SHADOW",
                    f"Inline blurred box-shadow (`{layer_s}`, blur={blur_tok}) detected",
                    "Use hard zero-blur offset shadows (`Xpx Ypx 0 #color`) or `none` instead of blurred drop shadows.",
                )

    # Recognize local <link ... href="...fonts.css"> or local CSS with @font-face as valid local font fallback
    has_local_font_fallback = has_font_face
    if not has_local_font_fallback:
        for link_m in re.finditer(r"<link\b[^>]*>", clean_html, flags=re.IGNORECASE):
            tag = link_m.group(0)
            href_m = re.search(r"""href\s*=\s*(?:["']([^"']+)["']|([^\s>]+))""", tag, flags=re.IGNORECASE)
            if not href_m:
                continue
            href = (href_m.group(1) or href_m.group(2) or "").strip()
            if re.match(r"^(?:https?:)?//", href, flags=re.IGNORECASE):
                continue
            href_clean = href.split("?", 1)[0].split("#", 1)[0]
            if href_clean.lower().endswith("fonts.css"):
                has_local_font_fallback = True
                break
            if href_clean.lower().endswith(".css"):
                css_path = (html_dir / href_clean).resolve()
                if css_path.exists():
                    css_txt = css_path.read_text(encoding="utf-8", errors="replace")
                    if re.search(r"@font-face\b", css_txt, flags=re.IGNORECASE):
                        has_local_font_fallback = True
                        break

    # External external-webfonts-host without local @font-face / fonts.css fallback
    for hit in re.finditer(r"fonts\.googleapis\.com", clean_html, flags=re.IGNORECASE):
        if not has_local_font_fallback:
            lineno = line_number_at(raw, hit.start())
            add_warn(
                lineno,
                "FONT_EXTERNAL_NO_FALLBACK",
                "External `external-webfonts-host` referenced without local `@font-face` or `fonts.css` fallback",
                "Link local `assets/fonts/fonts.css` or embed `@font-face` so offline/headless renders never fall back to system Arial.",
            )

    # --- 4. Relative assets/... and ../assets/... path existence check ---
    seen_assets = set()
    for hit in re.finditer(r"""(?:['"(]|=\s*)((?:\.\./|\./)*assets/[A-Za-z0-9._/\-]+)""", clean_html):
        rel_asset = hit.group(1)
        if rel_asset in seen_assets:
            continue
        seen_assets.add(rel_asset)
        full_asset = (html_dir / rel_asset).resolve()
        if not full_asset.exists():
            lineno = line_number_at(raw, hit.start(1))
            add_err(
                lineno,
                "MISSING_ASSET",
                f"Referenced asset not found: `{rel_asset}` (looked at {full_asset})",
                "Ensure the asset file exists relative to the HTML file or fix the path.",
            )

    # --- 5. Mechanical Recipe catalog code validation ---
    def _split_tokens(val: str) -> list[str]:
        return [tok for tok in re.split(r"[,+\s|]+", val.strip()) if tok]

    def _find_attr_values(attr: str) -> list[tuple[int, str]]:
        hits: list[tuple[int, str]] = []
        pat = re.compile(rf"""\b{re.escape(attr)}\s*=\s*(?:["']([^"']+)["']|([^\s>"']+))""", re.IGNORECASE)
        for m in pat.finditer(clean_html):
            hits.append((line_number_at(raw, m.start()), (m.group(1) or m.group(2) or "").strip()))
        return hits

    required_attrs = ("data-styles", "data-master", "data-motion", "data-light", "data-tex", "data-palette")
    present_attrs: set[str] = set()

    for lineno, val in _find_attr_values("data-styles"):
        present_attrs.add("data-styles")
        ids: list[int] = []
        for tok in _split_tokens(val):
            m = re.fullmatch(r"#?(\d{1,3})", tok)
            if not m or not (1 <= int(m.group(1)) <= 160):
                add_err(lineno, "RECIPE_INVALID_CODE", f"Invalid style ID `{tok}` in `data-styles=\"{val}\"`", "Use valid IDs `#001`-`#160` from `references/160_art_styles.md`.")
            else:
                ids.append(int(m.group(1)))
        uniq = sorted(set(ids))
        if uniq and set(uniq).issubset({56, 57}):
            add_err(lineno, "SLOP_MIX_ONLY_SOLO", f"`data-styles=\"{val}\"` uses `#56`/`#57` without a contrasting style", "Cross-mix `#56` or `#57` with at least 1 tactile, historical, or typographic style.")
        elif uniq and not (2 <= len(uniq) <= 3):
            add_warn(lineno, "RECIPE_MIX_COUNT", f"`data-styles=\"{val}\"` picks {len(uniq)} style(s) (recommended: 2-3)", "Combine 1 Base + 1 Flavor + optional 1 Spice (2-3 styles max).")

    single_code_specs = [
        ("data-master", r"M(0[1-9]|[1-4]\d|50)", "M01-M50", "references/50_master_artists.md"),
        ("data-motion", r"MG(0[1-9]|1\d|2[0-4])", "MG01-MG24", "references/motion_and_transitions.md"),
        ("data-layout", r"L(0[1-9]|[12]\d|3[0-6])", "L01-L36", "references/framing_and_formats.md"),
        ("data-staging", r"L(0[1-9]|[12]\d|3[0-6])", "L01-L36", "references/framing_and_formats.md"),
        ("data-transition", r"T(0[1-9]|1[0-6])", "T01-T16", "references/motion_and_transitions.md"),
        ("data-light", r"LT(0[1-9]|1[0-2])", "LT01-LT12", "references/lighting_and_atmosphere.md"),
    ]
    for attr, regex, span, doc in single_code_specs:
        for lineno, val in _find_attr_values(attr):
            present_attrs.add(attr)
            toks = _split_tokens(val) if attr == "data-light" else [val]
            for tok in toks:
                if not re.fullmatch(regex, tok.upper()):
                    add_err(lineno, "RECIPE_INVALID_CODE", f"Invalid `{attr}` code `{tok}`", f"Use a real catalog code ({span}) from `{doc}`.")

    for lineno, val in _find_attr_values("data-tex"):
        present_attrs.add("data-tex")
        toks = _split_tokens(val)
        for tok in toks:
            if not re.fullmatch(r"TX(0[1-9]|1\d|2[0-4])", tok.upper()):
                add_err(lineno, "RECIPE_INVALID_CODE", f"Invalid `data-tex` code `{tok}`", "Use valid codes `TX01`-`TX24` from `references/surface_and_textures.md`.")
        if len(toks) > 2:
            add_warn(lineno, "RECIPE_TEX_COUNT", f"`data-tex=\"{val}\"` stacks {len(toks)} finishes (max 2)", "Use 1 primary finish + at most 1 subtle secondary accent.")

    for lineno, val in _find_attr_values("data-palette"):
        present_attrs.add("data-palette")
        for tok in _split_tokens(val):
            if not re.fullmatch(r"(?:P(0[1-9]|1[0-4])|#[0-9A-Fa-f]{6})", tok):
                add_err(lineno, "RECIPE_INVALID_CODE", f"Invalid `data-palette` token `{tok}`", "Use `P01`-`P14` from `references/color_palettes.md` or explicit `#RRGGBB` hex codes.")

    if require_recipe:
        missing = [a for a in required_attrs if a not in present_attrs]
        if missing:
            add_err(1, "RECIPE_MISSING_ATTR", f"Missing required recipe attribute(s): {', '.join(missing)}", "Stamp `data-styles`, `data-master`, `data-motion`, `data-light`, `data-tex`, and `data-palette` on `<html>` or `#stage`.")

    return errors, warnings


def check_cues(cues_path: Path, cli_duration: float | None) -> tuple[list[dict], list[dict]]:
    errors: list[dict] = []
    warnings: list[dict] = []

    def add_err(code: str, msg: str, hint: str):
        errors.append({"file": str(cues_path), "line": 0, "code": code, "msg": msg, "hint": hint})

    def add_warn(code: str, msg: str, hint: str):
        warnings.append({"file": str(cues_path), "line": 0, "code": code, "msg": msg, "hint": hint})

    if not cues_path.exists():
        add_err("CUES_NOT_FOUND", f"Cues file not found: {cues_path}", "Check the --cues path.")
        return errors, warnings

    try:
        data = json.loads(cues_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        add_err("CUES_INVALID_JSON", f"Invalid JSON in cues file: {exc}", "Fix JSON syntax errors in cues.json.")
        return errors, warnings

    has_known_duration = cli_duration is not None
    is_grooved_audio = False

    if isinstance(data, list):
        cues = data
        duration = cli_duration if cli_duration is not None else 60.0
    elif isinstance(data, dict):
        cues = data.get("cues") or data.get("hits") or data.get("events") or []
        file_dur = data.get("duration")
        if cli_duration is not None:
            duration = cli_duration
        elif isinstance(file_dur, (int, float)) and file_dur > 0:
            duration = float(file_dur)
            has_known_duration = True
        else:
            duration = 60.0
        if "groove" in data:
            groove_val = str(data["groove"]).strip().lower()
        elif "hits" in data and "cues" not in data:
            groove_val = "editorial"
        else:
            groove_val = "none"
        is_grooved_audio = groove_val != "none"
    else:
        add_err("CUES_BAD_SCHEMA", "Cues JSON must be an object or array", "Use {\"duration\": 30, \"hits\": [...]} or a list of cue objects.")
        return errors, warnings

    if not isinstance(cues, list):
        add_err("CUES_BAD_LIST", "Cues/hits field must be a JSON array", "Provide a list of objects with numeric `t` timestamps.")
        return errors, warnings

    max_gap = 6.5 if is_grooved_audio else 3.5

    timestamps: list[tuple[int, float, dict]] = []
    prev_t: float | None = None

    for idx, item in enumerate(cues):
        if not isinstance(item, dict):
            add_err("CUES_BAD_ITEM", f"Cue #{idx} is not a JSON object", "Each cue must be an object with a numeric `t` (or `start`) field.")
            continue
        t_val = item.get("t", item.get("time", item.get("start")))
        if not isinstance(t_val, (int, float)):
            add_err("CUES_MISSING_TIME", f"Cue #{idx} missing numeric timestamp (`t`/`start`)", "Add a numeric `t` in seconds.")
            continue
        t = float(t_val)
        if t < 0 or t > duration:
            add_err(
                "CUES_OUT_OF_RANGE",
                f"Cue #{idx} timestamp t={t:.2f}s is outside [0, {duration:.2f}s]",
                f"Clamp cue timestamps within [0, {duration:.2f}] or pass matching --duration.",
            )
        if prev_t is not None and t < prev_t:
            add_err(
                "CUES_NON_MONOTONIC",
                f"Cue #{idx} timestamp t={t:.2f}s is earlier than previous cue t={prev_t:.2f}s",
                "Sort cues in ascending chronological order.",
            )
        if prev_t is not None:
            gap = t - prev_t
            if gap > max_gap:
                add_warn(
                    "CUES_LONG_GAP",
                    f"Gap of {gap:.2f}s between cue #{idx - 1} ({prev_t:.2f}s) and cue #{idx} ({t:.2f}s) exceeds {max_gap:.1f}s",
                    f"Add a visual beat, camera cut, or audio hit to keep pacing tight (<={max_gap:.1f}s between cues).",
                )
        prev_t = t
        timestamps.append((idx, t, item))

    # Trailing dead-zone check (duration - last_t) when duration is known
    if timestamps and has_known_duration:
        last_idx, last_t, _ = timestamps[-1]
        trailing_gap = duration - last_t
        if trailing_gap > max_gap:
            add_warn(
                "CUES_TRAILING_DEAD_ZONE",
                f"Trailing dead zone of {trailing_gap:.2f}s after last cue #{last_idx} ({last_t:.2f}s to {duration:.2f}s) exceeds {max_gap:.1f}s",
                f"Add a closing audio hit/visual beat or tighten duration so the ending does not sit idle for >{max_gap:.1f}s.",
            )

    # Visible text cues words/sec check (> 3.5 words/sec)
    for pos, (idx, t, item) in enumerate(timestamps):
        text = item.get("text") or item.get("caption")
        if not isinstance(text, str) or not text.strip():
            continue
        words = len(re.findall(r"\S+", text.strip()))
        if "dur" in item and isinstance(item["dur"], (int, float)):
            seg_dur = float(item["dur"])
        elif "end" in item and isinstance(item["end"], (int, float)):
            seg_dur = float(item["end"]) - t
        elif pos + 1 < len(timestamps):
            seg_dur = timestamps[pos + 1][1] - t
        else:
            seg_dur = duration - t

        if seg_dur > 0:
            wps = words / seg_dur
            if wps > 3.5:
                add_warn(
                    "CUES_TEXT_TOO_FAST",
                    f"Cue #{idx} at t={t:.2f}s has {words} words in {seg_dur:.2f}s ({wps:.2f} words/sec > 3.5)",
                    "Trim on-screen copy or extend cue duration so viewers can read comfortably (<= 3.5 words/sec).",
                )

    # Round-number PPT timer detector (>= 5 cues and >= 80% landing on exact 0.5s multiples)
    if len(timestamps) >= 5:
        round_hits = sum(1 for _, t, _ in timestamps if abs((t * 2.0) - round(t * 2.0)) < 1e-3)
        ratio = round_hits / float(len(timestamps))
        if ratio >= 0.80:
            add_warn(
                "SLOP_ROUND_TIMERS",
                f"{round_hits}/{len(timestamps)} cue timestamps ({ratio * 100:.0f}%) fall on exact 0.5s multiples (robotic PPT timer cadence)",
                "Anchor hits and beats to actual VO syllable onsets or organic beat phrasing instead of uniform 0.5s/1.0s timers.",
            )

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Preflight determinism, performance, anti-slop, and cues checker for motion HTML."
    )
    parser.add_argument("html", help="Path to motion scene HTML file")
    parser.add_argument("--cues", help="Optional path to cues.json file")
    parser.add_argument("--duration", type=float, default=None, help="Scene duration in seconds (default: cues.json duration or 60)")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as errors (exit 1 if any warning exists)")
    parser.add_argument("--require-recipe", action="store_true", help="Fail if root/stage recipe attributes (data-styles/master/motion/light/tex/palette) are missing")
    args = parser.parse_args()

    html_path = Path(args.html)
    if not html_path.exists():
        print(f"[ERROR] HTML file not found: {html_path}", file=sys.stderr)
        return 1

    errors, warnings = check_html(html_path, require_recipe=args.require_recipe)

    if args.cues:
        c_err, c_warn = check_cues(Path(args.cues), args.duration)
        errors.extend(c_err)
        warnings.extend(c_warn)

    for w in warnings:
        loc = f"{w['file']}:{w['line']}" if w["line"] else w["file"]
        print(f"[WARN]  {loc} ({w['code']}): {w['msg']}")
        print(f"        Fix: {w['hint']}")

    for e in errors:
        loc = f"{e['file']}:{e['line']}" if e["line"] else e["file"]
        print(f"[ERROR] {loc} ({e['code']}): {e['msg']}")
        print(f"        Fix: {e['hint']}")

    if errors or (args.strict and warnings):
        mode = "STRICT " if (args.strict and not errors) else ""
        print(f"\nPREFLIGHT {mode}FAIL: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1

    print(f"\nPREFLIGHT PASS: 0 errors, {len(warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
