#!/usr/bin/env python3
"""
Pure-Python Pillow + FFmpeg fallback video renderer for noslop-motion.
Designed for Chrome-less / offline sandboxes (e.g. Gemini Web, ChatGPT Code Interpreter).

Dependencies: Pillow (PIL) + ffmpeg (optional numpy for faster grain generation).

Usage:
  python3 scripts/render_py.py --demo --duration 2 --contact-sheet sheet.jpg
  python3 scripts/render_py.py --demo --duration 2 --out demo.mp4
  python3 scripts/render_py.py --scene my_scene.py --out out.mp4 \
      [--duration 10] [--fps 24] [--aspect 16:9|9:16|1:1] \
      [--audio audio.wav] [--contact-sheet sheet.jpg] [--frames auto|N] [--segment-sec auto|0|S]

Custom scene module interface:
  Optional:
    def setup(width, height, duration, fps, ctx): ...
  Required:
    def render_frame(t, duration, width, height, ctx) -> PIL.Image.Image
    (Also supports 3-arg render_frame(t, width, height) or 2-arg render_frame(t, ctx).)
"""

from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import argparse
import contextlib
import hashlib
import importlib.util
import inspect
import math
import os
import random
import re
import shutil
import subprocess
import time
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageStat

try:
    import numpy as np  # type: ignore
except ImportError:
    np = None  # Pure-Python fallback is used automatically


ASPECT_PRESETS: Dict[str, Tuple[int, int]] = {
    "16:9": (1280, 720),
    "9:16": (720, 1280),
    "1:1": (720, 720),
}

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_FONTS_DIR = (SCRIPT_DIR / ".." / "assets" / "fonts").resolve()


# ---------------------------------------------------------------------------
# Easing & Timing Helpers (importable by custom --scene modules)
# ---------------------------------------------------------------------------

def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if x < lo else (hi if x > hi else x)


def ease_out_expo(p: float) -> float:
    """Snappy exponential ease-out, clamped to [0, 1]."""
    p = clamp(p)
    return 1.0 if p >= 1.0 else 1.0 - math.pow(2.0, -10.0 * p)


def ease_out_back(p: float, overshoot: float = 1.70158) -> float:
    """Editorial spring-like ease-out with subtle overshoot."""
    p = clamp(p)
    c3 = overshoot + 1.0
    pm1 = p - 1.0
    return 1.0 + c3 * (pm1 ** 3) + overshoot * (pm1 ** 2)


def ease_in_expo(p: float) -> float:
    """Fast whip acceleration curve, clamped to [0, 1]."""
    p = clamp(p)
    return 0.0 if p <= 0.0 else math.pow(2.0, 10.0 * p - 10.0)


def hard_snap(p: float, threshold: float = 0.01) -> float:
    """Binary 1-frame hard cut/snap (zero soft fade)."""
    return 1.0 if p >= threshold else 0.0


def whip_in(t: float, t0: float, dur: float = 0.18) -> float:
    """Snappy exponential entrance helper (default 0.18s; avoids sluggish PPT 0.6s slides)."""
    return ease_out_expo((t - t0) / max(dur, 1e-4))


def snap_slam(t: float, t0: float, dur: float = 0.16, overshoot: float = 1.9, s0: float = 1.32) -> Tuple[float, float]:
    """Return (progress, scale) for a punchy stamp/ribbon slam with overshoot settle."""
    p = clamp((t - t0) / max(dur, 1e-4))
    e = ease_out_back(p, overshoot=overshoot)
    return p, s0 + (1.0 - s0) * e


def whip_out(t: float, t0: float, dur: float = 0.12) -> float:
    """Fast accelerating exit (1.0 -> 0.0 via ease_in_expo); exits leave faster than entries."""
    return 1.0 - ease_in_expo((t - t0) / max(dur, 1e-4))


def follow_through(t: float, t0: float, lag: float = 0.06, dur: float = 0.18) -> float:
    """Overlapping secondary-part motion lagged 40-120ms behind the hero mass."""
    return whip_in(t, t0 + lag, dur)


def impact_shake(t: float, t_hit: float, dur: float = 0.14, amp: float = 4.0) -> Tuple[float, float]:
    """Deterministic damped 2-frame camera recoil (dx, dy) after a slam impact."""
    p = clamp((t - t_hit) / max(dur, 1e-4))
    if p <= 0.0 or p >= 1.0:
        return 0.0, 0.0
    decay = (1.0 - p) * (1.0 - p)
    return math.sin(p * 42.0) * amp * decay, math.cos(p * 31.0) * amp * 0.6 * decay


def squash_stretch(p: float, amt: float = 0.10) -> Tuple[float, float]:
    """Area-preserving squash-stretch scale pair (sx, sy) for contact frames."""
    sx = 1.0 + math.sin(clamp(p) * math.pi) * amt
    return sx, 1.0 / max(sx, 1e-4)


def apply_smear_x(img: Image.Image, dx_px: float, samples: int = 3) -> Image.Image:
    """Lightweight horizontal directional smear for fast whip frames (skips |dx| < 4px)."""
    if abs(dx_px) < 4.0 or samples < 2:
        return img
    acc = img.convert("RGB")
    for i in range(1, samples):
        frac = i / float(samples)
        shift = int(round(dx_px * frac))
        if shift == 0:
            continue
        shifted = ImageChops.offset(img.convert("RGB"), shift, 0)
        acc = Image.blend(acc, shifted, 1.0 / float(i + 2))
    return acc


def stepped_t(t: float, fps: float = 12.0) -> float:
    """Quantize continuous time `t` to a stepped cadence (e.g. 12fps on-twos)."""
    if fps <= 0:
        return t
    return math.floor(t * fps) / fps


# ---------------------------------------------------------------------------
# Offline Font Loader (auto-loads ../assets/fonts/*.ttf)
# ---------------------------------------------------------------------------

class FontBank(dict):
    """
    Dict of {role: Path} with cached PIL ImageFont helpers.
    Supports both dict access (fonts['sans_bold']) and callable helpers (fonts.sans_bold(64)).
    """

    def __init__(self, mapping: Dict[str, Path]):
        super().__init__(mapping)
        self._cache: Dict[Tuple[str, int], ImageFont.FreeTypeFont] = {}

    def font(self, role: str, size: int) -> ImageFont.FreeTypeFont:
        size = max(6, int(round(size)))
        key = (role, size)
        if key not in self._cache:
            path = self.get(role) or self.get("sans") or self.get("sans_bold")
            if path and Path(path).exists():
                self._cache[key] = ImageFont.truetype(str(path), size)
            else:
                self._cache[key] = ImageFont.load_default()
        return self._cache[key]

    def sans(self, size: int) -> ImageFont.FreeTypeFont:
        return self.font("sans", size)

    def sans_bold(self, size: int) -> ImageFont.FreeTypeFont:
        return self.font("sans_bold", size)

    def serif(self, size: int) -> ImageFont.FreeTypeFont:
        return self.font("serif", size)

    def mono(self, size: int) -> ImageFont.FreeTypeFont:
        return self.font("mono", size)

    def mono_bold(self, size: int) -> ImageFont.FreeTypeFont:
        return self.font("mono_bold", size)


def _discover_system_ttfs() -> List[Path]:
    roots = [Path("/usr/share/fonts"), Path("/usr/local/share/fonts"), Path.home() / ".fonts"]
    found: List[Path] = []
    for r in roots:
        if r.exists():
            found.extend(sorted(r.rglob("*.ttf")))
    return found


def load_fonts(fonts_dir: Optional[os.PathLike | str] = None) -> FontBank:
    """
    Auto-load bundled offline OFL .ttf fonts from ../assets/fonts/, with automatic
    fallback to installed Linux system TrueType fonts in Chrome-less/Gemini Web sandboxes.
    Returns a FontBank with keys: sans, sans_bold, serif, mono, mono_bold,
    plus every discovered stem name.
    """
    base = Path(fonts_dir).resolve() if fonts_dir else DEFAULT_FONTS_DIR
    ttfs = sorted(base.glob("*.ttf")) if base.exists() else []
    search_pool = ttfs if ttfs else _discover_system_ttfs()
    by_lower = {p.name.lower(): p for p in search_pool}

    def pick(*candidates: str) -> Optional[Path]:
        for c in candidates:
            cl = c.lower()
            if cl in by_lower:
                return by_lower[cl]
            for name, path in by_lower.items():
                if cl in name:
                    return path
        return search_pool[0] if search_pool else None

    mapping: Dict[str, Path] = {}
    role_picks = {
        "sans": pick(
            "SpaceGrotesk-Regular.ttf", "Inter-Regular.ttf", "LiberationSans-Regular.ttf",
            "NotoSans-Regular.ttf", "DejaVuSans.ttf", "FreeSans.ttf", "regular",
        ),
        "sans_bold": pick(
            "SpaceGrotesk-Bold.ttf", "Inter-Bold.ttf", "LiberationSans-Bold.ttf",
            "NotoSans-Bold.ttf", "DejaVuSans-Bold.ttf", "FreeSansBold.ttf", "bold",
        ),
        "serif": pick(
            "InstrumentSerif-Regular.ttf", "PlayfairDisplay-Bold.ttf", "LiberationSerif-Regular.ttf",
            "NotoSerif-Regular.ttf", "DejaVuSerif.ttf", "FreeSerif.ttf", "serif",
        ),
        "mono": pick(
            "SpaceMono-Regular.ttf", "JetBrainsMono-Regular.ttf", "LiberationMono-Regular.ttf",
            "NotoSansMono-Regular.ttf", "DejaVuSansMono.ttf", "FreeMono.ttf", "mono",
        ),
        "mono_bold": pick(
            "SpaceMono-Bold.ttf", "JetBrainsMono-Bold.ttf", "LiberationMono-Bold.ttf",
            "NotoSansMono-Bold.ttf", "DejaVuSansMono-Bold.ttf", "FreeMonoBold.ttf", "mono",
        ),
    }
    for k, v in role_picks.items():
        if v is not None:
            mapping[k] = v
    for p in ttfs:
        mapping[p.stem] = p

    return FontBank(mapping)


# ---------------------------------------------------------------------------
# Deterministic Pre-Baked Film Grain (numpy accelerated + pure-Python fallback)
# ---------------------------------------------------------------------------

def make_grain_tile(w: int, h: int, seed: int = 42, intensity: int = 12) -> Image.Image:
    """
    Generate a deterministic monochrome grain tile (RGB, centered at 128)
    suitable for soft-light / multiply-style subtle compositing via apply_grain().
    Pre-bake once at startup for fast per-frame rendering.
    """
    intensity = max(1, min(64, int(intensity)))
    if np is not None:
        rng = np.random.default_rng(seed)
        noise = rng.integers(-intensity, intensity + 1, size=(h, w), dtype=np.int16)
        val = np.clip(128 + noise, 0, 255).astype(np.uint8)
        rgb = np.stack([val, val, val], axis=-1)
        return Image.fromarray(rgb, mode="RGB")

    # Fast pure-Python fallback: tile a deterministic 128x128 patch across (w, h)
    tw, th = min(w, 128), min(h, 128)
    rng = random.Random(seed)
    patch_bytes = bytes(
        max(0, min(255, 128 + rng.randint(-intensity, intensity)))
        for _ in range(tw * th)
    )
    patch = Image.frombytes("L", (tw, th), patch_bytes).convert("RGB")
    if tw == w and th == h:
        return patch
    tile = Image.new("RGB", (w, h))
    for y in range(0, h, th):
        for x in range(0, w, tw):
            tile.paste(patch, (x, y))
    return tile


def apply_grain(
    img: Image.Image,
    grain_tile: Image.Image,
    offset: Tuple[int, int] = (0, 0),
    strength: float = 1.0,
) -> Image.Image:
    """Composite a pre-baked centered-128 grain tile onto an RGB image."""
    w, h = img.size
    gw, gh = grain_tile.size
    ox, oy = offset[0] % gw, offset[1] % gh
    if (gw, gh) == (w, h) and ox == 0 and oy == 0:
        shifted = grain_tile
    else:
        shifted = ImageChops.offset(grain_tile, ox, oy)
        if (gw, gh) != (w, h):
            shifted = shifted.resize((w, h), Image.Resampling.NEAREST)
    # Soft additive/subtractive film grain around neutral 128:
    # result = img + (shifted - 128) * strength
    if np is not None:
        a = np.asarray(img, dtype=np.int16)
        g = np.asarray(shifted, dtype=np.int16) - 128
        if strength != 1.0:
            g = (g * strength).astype(np.int16)
        out = np.clip(a + g, 0, 255).astype(np.uint8)
        return Image.fromarray(out, mode="RGB")

    # Pure-Python / PIL ImageChops fallback (zero per-pixel loops)
    light = ImageChops.subtract(shifted, Image.new("RGB", (w, h), (128, 128, 128)))
    dark = ImageChops.subtract(Image.new("RGB", (w, h), (128, 128, 128)), shifted)
    if strength < 1.0:
        light = light.point(lambda v: int(v * strength))
        dark = dark.point(lambda v: int(v * strength))
    return ImageChops.subtract(ImageChops.add(img, light), dark)


# ---------------------------------------------------------------------------
# Typography Helper: draw_text_fit
# ---------------------------------------------------------------------------

def _wrap_lines(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: int,
) -> List[str]:
    lines: List[str] = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for word in words:
            trial = word if not cur else f"{cur} {word}"
            bbox = draw.textbbox((0, 0), trial, font=font)
            if (bbox[2] - bbox[0]) <= max_width or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def draw_text_fit(
    draw: ImageDraw.ImageDraw,
    text: str,
    box: Tuple[int, int, int, int],
    font_path: os.PathLike | str,
    max_size: int = 120,
    min_size: int = 12,
    fill: Tuple[int, int, int] | str = (20, 20, 20),
    align: str = "left",
    valign: str = "top",
    line_spacing: float = 1.15,
    wrap: bool = True,
) -> Tuple[ImageFont.FreeTypeFont, Tuple[int, int, int, int]]:
    """
    Fit text cleanly inside `box = (x, y, w, h)` using binary search on font size,
    then draw it with zero clipping/overflow.
    Returns (chosen_font, drawn_bbox).
    """
    bx, by, bw, bh = box
    font_str = str(font_path)

    def measure(sz: int) -> Tuple[ImageFont.FreeTypeFont, List[str], int, int, int]:
        f = ImageFont.truetype(font_str, sz) if os.path.exists(font_str) else ImageFont.load_default()
        lines = _wrap_lines(draw, text, f, bw) if wrap else text.split("\n")
        ascent, descent = f.getmetrics() if hasattr(f, "getmetrics") else (sz, int(sz * 0.25))
        line_h = max(1, int(round((ascent + descent) * line_spacing)))
        max_w = 0
        for ln in lines:
            bb = draw.textbbox((0, 0), ln, font=f)
            max_w = max(max_w, bb[2] - bb[0])
        total_h = line_h * max(0, len(lines) - 1) + (ascent + descent)
        return f, lines, max_w, total_h, line_h

    lo, hi = min_size, max_size
    best = measure(min_size)
    while lo <= hi:
        mid = (lo + hi) // 2
        cand = measure(mid)
        if cand[2] <= bw and cand[3] <= bh:
            best = cand
            lo = mid + 1
        else:
            hi = mid - 1

    font, lines, max_w, total_h, line_h = best
    if valign == "center":
        y = by + (bh - total_h) // 2
    elif valign == "bottom":
        y = by + bh - total_h
    else:
        y = by

    start_y = y
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=font)
        lw = bb[2] - bb[0]
        if align == "center":
            x = bx + (bw - lw) // 2
        elif align == "right":
            x = bx + bw - lw
        else:
            x = bx
        draw.text((x, y), ln, font=font, fill=fill)
        y += line_h

    return font, (bx, start_y, bx + max_w, start_y + total_h)


# ---------------------------------------------------------------------------
# Built-In --demo Scene (Swiss / Editorial Kinetic Typography)
# ---------------------------------------------------------------------------

def make_demo_scene() -> Tuple[Callable, Callable]:
    """
    Returns (setup_fn, render_fn) for a crisp 2-second Swiss/Editorial
    typographic demo exercising all 3 bundled offline fonts, stepped motion,
    ease_out_expo, ease_out_back, draw_text_fit, and pre-baked film grain.
    """
    state: Dict[str, Any] = {}

    def setup(width: int, height: int, duration: float, fps: int, ctx: Dict[str, Any]) -> None:
        state["grain"] = make_grain_tile(width, height, seed=42, intensity=9)

    def render_frame(
        t: float,
        duration: float,
        width: int,
        height: int,
        ctx: Dict[str, Any],
    ) -> Image.Image:
        fonts: FontBank = ctx["fonts"]
        # Editorial warm archival paper palette
        BG = (244, 241, 234)       # #F4F1EA warm stone paper
        INK = (20, 20, 20)         # #141414 deep ink
        MUTED = (108, 104, 96)     # #6C6860 archival slate
        RULE = (212, 206, 194)     # #D4CEC2 hairline rule
        ACCENT = (217, 56, 30)     # #D9381E Swiss vermilion

        img = Image.new("RGB", (width, height), BG)
        draw = ImageDraw.Draw(img)

        pad = max(36, int(min(width, height) * 0.065))
        progress = clamp(t / max(duration, 1e-6))
        t_step = stepped_t(t, fps=12.0)

        # Normalized phase curves (snappy 0.16s-0.28s entrances, tight 0.05s-0.08s stagger)
        p_grid = whip_in(t, 0.00, 0.24)
        p_title = whip_in(t, 0.06, 0.22)
        p_serif = whip_in(t, 0.14, 0.24)
        _, s_badge = snap_slam(t, 0.22, 0.18, overshoot=1.9, s0=1.35)
        p_badge = ease_out_back((t - 0.22) / 0.20)
        p_footer = whip_in(t, 0.28, 0.20)

        # Top & bottom Swiss hairline grid rules animating across width
        rule_w = int((width - 2 * pad) * p_grid)
        top_y = pad + int(height * 0.065)
        bot_y = height - pad - int(height * 0.075)
        draw.line([(pad, top_y), (pad + rule_w, top_y)], fill=INK, width=2)
        draw.line([(pad, bot_y), (pad + rule_w, bot_y)], fill=RULE, width=2)

        # Subtle vertical column guide (1/3 Swiss grid)
        col_x = pad + int((width - 2 * pad) * 0.68)
        if width >= height:
            col_h = int((bot_y - top_y) * p_grid)
            draw.line([(col_x, top_y), (col_x, top_y + col_h)], fill=RULE, width=1)

        # Header metadata (Space Mono Bold / Regular)
        meta_size = max(14, int(min(width, height) * 0.022))
        f_mono_b = fonts.mono_bold(meta_size)
        f_mono = fonts.mono(meta_size)
        draw.text((pad, pad), "NOSLOP // MOTION ENGINE", font=f_mono_b, fill=INK)
        tc_text = f"OFFLINE PY  {t:05.2f}s / {duration:04.1f}s"
        tc_bb = draw.textbbox((0, 0), tc_text, font=f_mono)
        draw.text((width - pad - (tc_bb[2] - tc_bb[0]), pad), tc_text, font=f_mono, fill=MUTED)

        # Vermilion kinetic index block (stepped pulse on 12fps)
        dot_r = max(6, int(min(width, height) * 0.012))
        pulse = 1.0 + 0.14 * math.sin(t_step * math.pi * 4.0)
        r = int(dot_r * pulse * clamp(p_badge, 0.0, 1.3))
        if r > 0:
            cx, cy = pad + dot_r, top_y + int((bot_y - top_y) * 0.11)
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ACCENT)
            draw.text(
                (cx + dot_r * 2 + 6, cy - meta_size // 2 - 2),
                "ISSUE 01  ·  PURE-PYTHON FALLBACK",
                font=f_mono_b,
                fill=ACCENT,
            )

        # Hero Display Headline (Space Grotesk Bold) with crisp vertical reveal
        hero_top = top_y + int((bot_y - top_y) * 0.21)
        hero_h = int((bot_y - top_y) * 0.36)
        hero_w = (col_x - pad - 28) if width >= height else (width - 2 * pad)
        slide_y = int((1.0 - p_title) * 42)
        draw_text_fit(
            draw,
            "ZERO-CHROME\nEDITORIAL MOTION",
            (pad, hero_top + slide_y, hero_w, hero_h),
            fonts["sans_bold"],
            max_size=110,
            min_size=24,
            fill=INK,
            align="left",
            valign="top",
            line_spacing=1.02,
            wrap=False,
        )

        # Editorial Serif Sub-statement (Instrument Serif)
        serif_top = hero_top + int(hero_h * 0.96) + int((1.0 - p_serif) * 28)
        serif_h = int((bot_y - top_y) * 0.26)
        if p_serif > 0.02:
            draw_text_fit(
                draw,
                "Crafted with bundled OFL typography, deterministic film grain, and direct FFmpeg piping.",
                (pad, serif_top, hero_w, serif_h),
                fonts["serif"],
                max_size=46,
                min_size=18,
                fill=MUTED,
                align="left",
                valign="top",
                line_spacing=1.18,
                wrap=True,
            )

        # Right-hand Swiss Spec Column (landscape) or Accent Bar (portrait/square)
        if width >= height:
            rx = col_x + 28
            rw = width - pad - rx
            ry = top_y + int((bot_y - top_y) * 0.10)
            specs = [
                ("SANS", "Space Grotesk 400/700"),
                ("SERIF", "Instrument Serif 400"),
                ("MONO", "Space Mono 400/700"),
                ("PIPE", f"{width}x{height} @ {ctx['fps']}fps"),
            ]
            row_h = int((bot_y - top_y) * 0.17)
            for idx, (label, val) in enumerate(specs):
                p_row = whip_in(t, 0.10 + idx * 0.06, 0.20)
                if p_row <= 0.01:
                    continue
                y_pos = ry + idx * row_h + int((1.0 - p_row) * 18)
                draw.text((rx, y_pos), label, font=fonts.mono_bold(max(12, meta_size - 2)), fill=ACCENT)
                draw_text_fit(
                    draw,
                    val,
                    (rx, y_pos + meta_size + 4, rw, row_h - meta_size),
                    fonts["sans"],
                    max_size=24,
                    min_size=13,
                    fill=INK,
                    wrap=True,
                )
                if idx < len(specs) - 1:
                    line_y = y_pos + row_h - 10
                    draw.line([(rx, line_y), (rx + int(rw * p_row), line_y)], fill=RULE, width=1)

        # Footer progress rail + kinetic counter
        rail_y = bot_y + int((height - pad - bot_y) * 0.45)
        rail_w = width - 2 * pad
        draw.rectangle([pad, rail_y, pad + rail_w, rail_y + 4], fill=RULE)
        fill_w = max(4, int(rail_w * progress))
        draw.rectangle([pad, rail_y, pad + fill_w, rail_y + 4], fill=ACCENT)

        if p_footer > 0.01:
            foot_y = rail_y + 12
            draw.text(
                (pad, foot_y),
                "PIL + FFMPEG  //  100% OFFLINE",
                font=fonts.mono(max(12, meta_size - 2)),
                fill=MUTED,
            )
            pct_str = f"{int(round(progress * 100)):03d}%"
            pbb = draw.textbbox((0, 0), pct_str, font=f_mono_b)
            draw.text((width - pad - (pbb[2] - pbb[0]), foot_y), pct_str, font=f_mono_b, fill=INK)

        # Apply subtle stepped deterministic grain (shifts at 12fps for organic celluloid feel)
        grain = state.get("grain")
        if grain is not None:
            step_idx = int(t_step * 12.0)
            img = apply_grain(img, grain, offset=((step_idx * 37) % width, (step_idx * 53) % height), strength=0.85)

        return img

    return setup, render_frame


# ---------------------------------------------------------------------------
# Scene Loader & Invocation Wrapper
# ---------------------------------------------------------------------------

def load_scene_module(scene_path: str) -> Tuple[Optional[Callable], Callable, str]:
    p = Path(scene_path).resolve()
    if not p.exists():
        raise FileNotFoundError(f"Scene file not found: {p}")
    spec = importlib.util.spec_from_file_location("noslop_user_scene", str(p))
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load scene module: {p}")
    mod = importlib.util.module_from_spec(spec)
    # Allow user scene to `import render_py` effortlessly
    if str(SCRIPT_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPT_DIR))
    spec.loader.exec_module(mod)
    if not hasattr(mod, "render_frame"):
        raise AttributeError(f"Scene {p.name} must define a render_frame(...) function")
    setup_fn = getattr(mod, "setup", None)
    return setup_fn, mod.render_frame, p.name


# ---------------------------------------------------------------------------
# Runtime Text-Wall & External Raster Asset Auditors
# ---------------------------------------------------------------------------

_WORD_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9'%-]*")
_FONT_SUFFIXES = {".ttf", ".otf", ".ttc", ".woff", ".woff2"}


class _AssetTracker:
    """Tracks unique external raster image paths opened via PIL.Image.open."""

    def __init__(self) -> None:
        self.paths: set[str] = set()

    def record(self, fp: Any) -> None:
        if not isinstance(fp, (str, os.PathLike)):
            return
        try:
            p = Path(fp).resolve()
        except OSError:
            return
        if p.suffix.lower() in _FONT_SUFFIXES:
            return
        parts_lower = [part.lower() for part in p.parts]
        for i in range(len(parts_lower) - 1):
            if parts_lower[i] == "assets" and parts_lower[i + 1] == "fonts":
                return
        self.paths.add(str(p))


class _FrameTextTracker:
    """Counts non-tiny, non-subtitle words drawn onto a single canvas frame."""

    def __init__(self, height: int) -> None:
        self.height = height
        self.canvas_words = 0
        self.max_call_words = 0
        self.samples: List[str] = []

    def record(self, xy: Any, text: Any, font: Any = None) -> None:
        if text is None:
            return
        raw = text.decode("utf-8", errors="ignore") if isinstance(text, (bytes, bytearray)) else str(text)
        if not raw.strip():
            return
        font_sz = getattr(font, "size", 16) if font is not None else 16
        try:
            if float(font_sz) < 14.0:
                return
        except (TypeError, ValueError):
            pass
        try:
            if float(xy[1]) > self.height * 0.86:
                return
        except (TypeError, ValueError, IndexError):
            pass
        words = _WORD_RE.findall(raw)
        n = len(words)
        if n <= 0:
            return
        self.canvas_words += n
        if n > self.max_call_words:
            self.max_call_words = n
        if len(self.samples) < 3:
            compact = " ".join(raw.split())
            self.samples.append(compact[:48])


@contextlib.contextmanager
def _capture_assets(tracker: Optional[_AssetTracker]):
    if tracker is None:
        yield
        return
    orig_open = Image.open

    def wrapped_open(fp: Any, *args: Any, **kwargs: Any):
        tracker.record(fp)
        return orig_open(fp, *args, **kwargs)

    Image.open = wrapped_open  # type: ignore[assignment]
    try:
        yield
    finally:
        Image.open = orig_open  # type: ignore[assignment]


@contextlib.contextmanager
def _capture_frame_text(height: int):
    tracker = _FrameTextTracker(height)
    orig_text = ImageDraw.ImageDraw.text
    orig_mtext = ImageDraw.ImageDraw.multiline_text
    depth = 0

    def wrapped_text(self: Any, xy: Any, text: Any, *args: Any, **kwargs: Any):
        nonlocal depth
        if depth == 0:
            font = kwargs.get("font")
            if font is None and len(args) >= 2:
                font = args[1]
            tracker.record(xy, text, font=font)
        depth += 1
        try:
            return orig_text(self, xy, text, *args, **kwargs)
        finally:
            depth -= 1

    def wrapped_mtext(self: Any, xy: Any, text: Any, *args: Any, **kwargs: Any):
        nonlocal depth
        if depth == 0:
            font = kwargs.get("font")
            if font is None and len(args) >= 2:
                font = args[1]
            tracker.record(xy, text, font=font)
        depth += 1
        try:
            return orig_mtext(self, xy, text, *args, **kwargs)
        finally:
            depth -= 1

    ImageDraw.ImageDraw.text = wrapped_text  # type: ignore[assignment]
    ImageDraw.ImageDraw.multiline_text = wrapped_mtext  # type: ignore[assignment]
    try:
        yield tracker
    finally:
        ImageDraw.ImageDraw.text = orig_text  # type: ignore[assignment]
        ImageDraw.ImageDraw.multiline_text = orig_mtext  # type: ignore[assignment]


def invoke_render_frame(
    render_fn: Callable,
    t: float,
    duration: float,
    width: int,
    height: int,
    ctx: Dict[str, Any],
) -> Image.Image:
    sig = inspect.signature(render_fn)
    params = list(sig.parameters.values())
    has_varargs = any(p.kind == inspect.Parameter.VAR_POSITIONAL for p in params)
    n = 5 if has_varargs else len(params)
    if n >= 5:
        frame = render_fn(t, duration, width, height, ctx)
    elif n == 4:
        frame = render_fn(t, duration, width, height)
    elif n == 3:
        frame = render_fn(t, width, height)
    elif n == 2:
        frame = render_fn(t, ctx)
    else:
        frame = render_fn(t)

    if not isinstance(frame, Image.Image):
        raise TypeError(f"render_frame must return PIL.Image.Image, got {type(frame)}")
    if frame.mode != "RGB":
        frame = frame.convert("RGB")
    if frame.size != (width, height):
        frame = frame.resize((width, height), Image.Resampling.LANCZOS)
    return frame


# ---------------------------------------------------------------------------
# Adaptive Timeline Filmstrip QA Contact Sheet Renderer (with d0.5s delta)
# ---------------------------------------------------------------------------

def auto_frames_for_duration(duration: float) -> int:
    if duration <= 30.0:
        return 9
    if duration <= 90.0:
        return 12
    if duration <= 180.0:
        return 16
    if duration <= 300.0:
        return 20
    return 24


def choose_grid(n: int) -> Tuple[int, int]:
    presets = {9: (3, 3), 12: (4, 3), 16: (4, 4), 20: (5, 4), 24: (6, 4)}
    if n in presets:
        return presets[n]
    cols = math.ceil(math.sqrt(n))
    rows = math.ceil(n / cols)
    return cols, rows


def resolve_frame_count(raw_frames: str, duration: float) -> int:
    val = str(raw_frames).strip().lower()
    if val == "auto":
        return auto_frames_for_duration(duration)
    try:
        n = int(val)
    except ValueError as exc:
        raise ValueError(f"Invalid --frames value '{raw_frames}' (use 'auto' or integer >= 1)") from exc
    if n < 1:
        raise ValueError(f"Invalid --frames value '{raw_frames}' (must be >= 1)")
    return min(36, n)


def _content_motion_metrics(a: Image.Image, b: Image.Image) -> Tuple[float, float]:
    """Measure real subject motion inside the center content zone (ignoring headers/footers/corner equalizers & fine grain)."""
    def _prep(im: Image.Image) -> Image.Image:
        w, h = im.size
        box = (int(w * 0.08), int(h * 0.12), max(1, int(w * 0.92)), max(1, int(h * 0.86)))
        crop = im.crop(box) if (box[2] > box[0] + 4 and box[3] > box[1] + 4) else im
        return crop.convert("L").resize((160, 90), Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(1.2))

    sa = _prep(a)
    sb = _prep(b)
    diff = ImageChops.difference(sa, sb)
    mean_diff = float(ImageStat.Stat(diff).mean[0])
    hist = diff.histogram()
    total_px = max(1, sum(hist))
    changed_pct = 100.0 * sum(hist[20:]) / total_px
    return mean_diff, changed_pct


def resolve_segments(duration: float, raw_segment_sec: str) -> List[Tuple[float, float]]:
    val = str(raw_segment_sec).strip().lower()
    if val == "auto":
        seg_sec = 120.0 if duration > 180.0 else 0.0
    else:
        try:
            seg_sec = float(val)
        except ValueError as exc:
            raise ValueError(f"Invalid --segment-sec value '{raw_segment_sec}' (use 'auto', 0, or seconds > 0)") from exc
        if not math.isfinite(seg_sec) or seg_sec < 0:
            raise ValueError(f"Invalid --segment-sec value '{raw_segment_sec}' (must be >= 0)")
    if seg_sec <= 0 or duration <= seg_sec + 1e-6:
        return [(0.0, duration)]
    parts = max(2, int(math.ceil(duration / seg_sec)))
    return [((i * duration) / parts, ((i + 1) * duration) / parts) for i in range(parts)]


def sheet_path_for_part(out_path: str, part_idx: int, total_parts: int) -> str:
    if total_parts <= 1:
        return out_path
    p = Path(out_path)
    suffix = p.suffix if p.suffix else ".jpg"
    return str(p.with_name(f"{p.stem}_p{part_idx + 1}{suffix}"))


def render_contact_sheet(
    render_fn: Callable,
    out_path: str,
    duration: float,
    fps: int,
    width: int,
    height: int,
    ctx: Dict[str, Any],
    scene_label: str,
    frame_count: Optional[int] = None,
    t_start: float = 0.0,
    t_end: Optional[float] = None,
    sheet_tag: str = "",
    asset_tracker: Optional[_AssetTracker] = None,
    max_frame_words: int = 10,
    max_call_words: int = 6,
) -> Tuple[float, int, int, int, int, int]:
    t0 = time.perf_counter()
    seg_end = duration if t_end is None else min(duration, t_end)
    seg_start = max(0.0, min(seg_end, t_start))
    seg_dur = max(0.0, seg_end - seg_start)
    total_frames = max(1, int(round(duration * fps)))
    start_idx = min(total_frames - 1, max(0, int(round(seg_start * fps))))
    end_idx = min(total_frames - 1, max(start_idx, int(round(seg_end * fps))))
    n_tiles = frame_count if frame_count is not None else auto_frames_for_duration(seg_dur)
    n_tiles = max(1, int(n_tiles))
    cols, rows = choose_grid(n_tiles)

    # Evenly spaced timeline samples across [start_idx, end_idx]
    if end_idx == start_idx or n_tiles == 1:
        indices = [start_idx] * n_tiles
    else:
        indices = [int(round(start_idx + i * (end_idx - start_idx) / (n_tiles - 1))) for i in range(n_tiles)]

    step_s = (seg_dur / (n_tiles - 1)) if n_tiles > 1 else seg_dur

    # Tile dimensions keep multi-row filmstrips crisp and readable
    if width >= height:
        tile_w = 420 if cols <= 3 else (340 if cols <= 4 else 290)
    else:
        tile_w = 270 if cols <= 4 else 220
    tile_h = max(120, int(round(tile_w * (height / width))))
    label_h = 28
    gap = 12
    header_h = 44

    sheet_w = cols * tile_w + (cols + 1) * gap
    sheet_h = header_h + rows * (tile_h + label_h) + (rows + 1) * gap
    sheet = Image.new("RGB", (sheet_w, sheet_h), (18, 18, 20))
    draw = ImageDraw.Draw(sheet)

    fonts: FontBank = ctx["fonts"]
    f_hdr = fonts.mono_bold(14)
    f_lbl = fonts.mono(12)

    tag_part = f"  |  {sheet_tag}" if sheet_tag else ""
    header_txt = (
        f"QA FILMSTRIP (NOT SLIDES){tag_part}  |  {scene_label}  |  {width}x{height} @ {fps}fps  |  "
        f"{seg_start:.1f}-{seg_end:.1f}s / {duration:.1f}s  |  {n_tiles}f ({cols}x{rows}, ~{step_s:.1f}s step)"
    )
    draw.text((gap, 14), header_txt, font=f_hdr, fill=(238, 235, 228))

    hold_count = 0
    text_warn_count = 0
    dt = min(0.5, max(0.1, duration * 0.2)) if duration > 0 else 0.0
    for i, f_idx in enumerate(indices):
        t = f_idx / float(fps)
        with _capture_assets(asset_tracker), _capture_frame_text(height) as txt_stat:
            frame = invoke_render_frame(render_fn, t, duration, width, height, ctx)
        t_probe = min(duration, t + dt) if (t + dt <= duration + 1e-6) else max(0.0, t - dt)
        probe_frame = invoke_render_frame(render_fn, t_probe, duration, width, height, ctx)
        mean_diff, changed_pct = _content_motion_metrics(frame, probe_frame) if abs(t_probe - t) > 1e-4 else (0.0, 0.0)
        is_hold = (changed_pct < 2.0) or (mean_diff < 1.2)
        is_text_warn = (txt_stat.canvas_words > max_frame_words) or (txt_stat.max_call_words > max_call_words)
        if is_hold:
            hold_count += 1
        if is_text_warn:
            text_warn_count += 1

        thumb = frame.resize((tile_w, tile_h), Image.Resampling.BILINEAR)
        r, c = divmod(i, cols)
        x = gap + c * (tile_w + gap)
        y = header_h + gap + r * (tile_h + label_h + gap)
        sheet.paste(thumb, (x, y))

        # Tile label strip with live/hold motion indicator + canvas word count
        if is_hold:
            strip_bg = (68, 32, 24)
            txt_fg = (255, 198, 128)
        elif is_text_warn:
            strip_bg = (62, 42, 18)
            txt_fg = (255, 206, 118)
        else:
            strip_bg = (28, 32, 30)
            txt_fg = (206, 224, 206)
        state = "HOLD" if is_hold else "LIVE"
        draw.rectangle([x, y + tile_h, x + tile_w, y + tile_h + label_h], fill=strip_bg)
        if tile_w >= 340:
            lbl = f"#{i + 1:02d} t={t:05.2f}s d={changed_pct:4.1f}% {state} w={txt_stat.canvas_words}"
        else:
            lbl = f"#{i + 1:02d} {t:04.1f}s {changed_pct:3.0f}% {state} w={txt_stat.canvas_words}"
        draw.text((x + 6, y + tile_h + 7), lbl, font=f_lbl, fill=txt_fg)

    out_p = Path(out_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(str(out_p), format="JPEG", quality=92, optimize=True)
    return time.perf_counter() - t0, n_tiles, cols, rows, hold_count, text_warn_count


# ---------------------------------------------------------------------------
# Streaming RGB -> FFmpeg MP4 Pipe (zero temp PNG bloat)
# ---------------------------------------------------------------------------

def render_video_pipe(
    render_fn: Callable,
    out_path: str,
    duration: float,
    fps: int,
    width: int,
    height: int,
    ctx: Dict[str, Any],
    audio_path: Optional[str] = None,
    post_grain: int = 0,
) -> Tuple[int, float]:
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        raise RuntimeError("ffmpeg binary not found in PATH")

    out_p = Path(out_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        ffmpeg_bin,
        "-y",
        "-loglevel", "error",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{width}x{height}",
        "-r", str(fps),
        "-i", "-",
    ]

    if audio_path:
        ap = Path(audio_path)
        if not ap.exists():
            raise FileNotFoundError(f"Audio file not found: {ap}")
        cmd += ["-i", str(ap)]

    if post_grain > 0:
        cmd += ["-vf", f"noise=alls={int(post_grain)}:allf=t"]

    cmd += [
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-crf", "18",
        "-preset", "fast",
    ]

    if post_grain > 0:
        cmd += ["-tune", "grain"]

    cmd += ["-movflags", "+faststart"]

    if audio_path:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-ac", "2", "-shortest"]

    cmd += [str(out_p)]

    total_frames = max(1, int(round(duration * fps)))
    t0 = time.perf_counter()

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    try:
        for f_idx in range(total_frames):
            t = f_idx / float(fps)
            frame = invoke_render_frame(render_fn, t, duration, width, height, ctx)
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
    except BrokenPipeError:
        pass

    stderr_bytes = proc.stderr.read() if proc.stderr else b""
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg failed (code {ret}): {stderr_bytes.decode('utf-8', errors='replace')}")

    return total_frames, time.perf_counter() - t0


def run_blackdetect(mp4_path: str, allow_black: bool = False) -> List[Tuple[float, float, float]]:
    """Run post-render FFmpeg blackdetect audit (>= 0.25s) on an MP4 file."""
    if allow_black:
        print("[QA] blackdetect: skipped (--allow-black)")
        return []
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        return []
    cmd = [
        ffmpeg_bin,
        "-v", "info",
        "-i", str(mp4_path),
        "-vf", "blackdetect=d=0.25:pix_th=0.01",
        "-an",
        "-f", "null",
        "-",
    ]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False)
    if proc.returncode != 0:
        tail = (proc.stderr or "").strip()[-300:]
        raise RuntimeError(f"ffmpeg blackdetect failed (code {proc.returncode}): {tail}")

    segments: List[Tuple[float, float, float]] = []
    for m in re.finditer(r"black_start:([0-9.]+)\s+black_end:([0-9.]+)\s+black_duration:([0-9.]+)", proc.stderr):
        segments.append((float(m.group(1)), float(m.group(2)), float(m.group(3))))

    if not segments:
        print("[QA] blackdetect: 0 unintended black segments")
    else:
        print(
            f"[QA] WARN blackdetect: {len(segments)} black segment(s) >= 0.25s detected (pass --allow-black if intentional):",
            file=sys.stderr,
        )
        for st, en, dur in segments:
            print(f"  - black_start={st:.2f}s black_end={en:.2f}s duration={dur:.2f}s", file=sys.stderr)
    return segments


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------

def run_freeze_check(
    render_fn: Callable,
    duration: float,
    width: int,
    height: int,
    ctx: Dict[str, Any],
    step: float = 0.5,
    max_freeze: float = 2.0,
    diff_thresh: float = 1.2,
    min_changed_pct: float = 2.0,
) -> List[Tuple[float, float, float]]:
    """Detect dead static streaks inside the center content zone (anti-cheat vs corner bars & fine grain).

    Tracks consecutive pairs where `changed_pct < min_changed_pct` OR `mean_diff < diff_thresh`.
    Returns a list of (start_s, end_s, length_s) streaks with length_s >= max_freeze.
    """
    sample_times: List[float] = []
    t = 0.0
    while t < duration - 1e-6:
        sample_times.append(round(t, 4))
        t += step
    if not sample_times or sample_times[-1] < duration - 0.05:
        sample_times.append(round(duration, 4))
    if len(sample_times) < 2:
        print(f"[FREEZECHECK] PASS: duration {duration:.2f}s too short for freeze streaks")
        return []

    prev_frame: Optional[Image.Image] = None
    prev_t = 0.0
    streak_start: Optional[float] = None
    streaks: List[Tuple[float, float, float]] = []

    for st in sample_times:
        frame = invoke_render_frame(render_fn, st, duration, width, height, ctx)
        if prev_frame is not None:
            mean_diff, changed_pct = _content_motion_metrics(prev_frame, frame)
            if (changed_pct < min_changed_pct) or (mean_diff < diff_thresh):
                if streak_start is None:
                    streak_start = prev_t
            else:
                if streak_start is not None:
                    dur_s = prev_t - streak_start
                    if dur_s >= max_freeze - 1e-6:
                        streaks.append((streak_start, prev_t, dur_s))
                    streak_start = None
        prev_frame = frame
        prev_t = st

    if streak_start is not None:
        dur_s = prev_t - streak_start
        if dur_s >= max_freeze - 1e-6:
            streaks.append((streak_start, prev_t, dur_s))

    if not streaks:
        print(f"[FREEZECHECK] PASS: 0 dead freezes >= {max_freeze:.1f}s (step={step:.1f}s, min_changed={min_changed_pct:.1f}%)")
    else:
        print(
            f"[FREEZECHECK] WARN: {len(streaks)} dead freeze streak(s) >= {max_freeze:.1f}s detected "
            f"(Entrance-Then-Freeze / static panel):",
            file=sys.stderr,
        )
        for s0, s1, sd in streaks:
            print(f"  - {s0:.2f}s -> {s1:.2f}s ({sd:.2f}s static)", file=sys.stderr)
    return streaks


def run_text_audit(
    render_fn: Callable,
    duration: float,
    width: int,
    height: int,
    ctx: Dict[str, Any],
    max_frame_words: int = 10,
    max_call_words: int = 6,
    asset_tracker: Optional[_AssetTracker] = None,
) -> List[Tuple[float, int, int, str]]:
    """Sample timeline frames and flag PPT text walls (>max_call_words in 1 draw call or >max_frame_words/frame)."""
    if duration <= 0:
        sample_times = [0.0]
    else:
        step = max(0.5, duration / 24.0)
        sample_times = []
        t = 0.0
        while t < duration - 1e-6:
            sample_times.append(round(t, 4))
            t += step
        if not sample_times or sample_times[-1] < duration - 0.05:
            sample_times.append(round(duration, 4))

    violations: List[Tuple[float, int, int, str]] = []
    peak_frame_w = 0
    peak_call_w = 0
    for st in sample_times:
        with _capture_assets(asset_tracker), _capture_frame_text(height) as stat:
            invoke_render_frame(render_fn, st, duration, width, height, ctx)
        peak_frame_w = max(peak_frame_w, stat.canvas_words)
        peak_call_w = max(peak_call_w, stat.max_call_words)
        if stat.canvas_words > max_frame_words or stat.max_call_words > max_call_words:
            snippet = " | ".join(stat.samples) if stat.samples else ""
            violations.append((st, stat.canvas_words, stat.max_call_words, snippet))

    if not violations:
        print(
            f"[TEXTCHECK] PASS: 0 text-wall frames across {len(sample_times)} samples "
            f"(peak={peak_frame_w}w/frame, max_call={peak_call_w}w; limits {max_frame_words}/{max_call_words})"
        )
    else:
        print(
            f"[TEXTCHECK] WARN: {len(violations)}/{len(sample_times)} sampled frame(s) exceed text limits "
            f"(>{max_frame_words}w/frame or >{max_call_words}w/call; peak={peak_frame_w}w, max_call={peak_call_w}w):",
            file=sys.stderr,
        )
        for st, cw, mcw, snip in violations[:8]:
            print(f"  - t={st:.2f}s words={cw} max_call={mcw} :: {snip}", file=sys.stderr)
    return violations


def run_asset_audit(
    duration: float,
    asset_tracker: _AssetTracker,
    min_duration: float = 60.0,
) -> bool:
    """Flag long videos (>60s) that load 0 external raster images via Image.open."""
    count = len(asset_tracker.paths)
    if duration > min_duration and count == 0:
        print(
            f"[ASSETCHECK] WARN: duration={duration:.1f}s > {min_duration:.0f}s loaded 0 external raster assets "
            f"(risk of 100% rectangle+text PPT video; source screenshots/photos/plates or justify in Assets:).",
            file=sys.stderr,
        )
        return True
    print(f"[ASSETCHECK] PASS: {count} external raster asset(s) loaded (duration={duration:.1f}s, threshold>{min_duration:.0f}s)")
    return False


def _strip_stats(im: Image.Image, y0_frac: float, y1_frac: float) -> Image.Image:
    w, h = im.size
    y0 = max(0, min(h - 2, int(round(h * y0_frac))))
    y1 = max(y0 + 2, min(h, int(round(h * y1_frac))))
    return im.crop((0, y0, w, y1)).convert("L").resize((120, 18), Image.Resampling.BILINEAR)


def _edge_bg_luma(im: Image.Image) -> float:
    w, h = im.size
    g = im.convert("L")
    bw = max(2, int(round(w * 0.04)))
    bh = max(2, int(round(h * 0.04)))
    means = [
        ImageStat.Stat(g.crop((0, 0, w, bh))).mean[0],
        ImageStat.Stat(g.crop((0, h - bh, w, h))).mean[0],
        ImageStat.Stat(g.crop((0, 0, bw, h))).mean[0],
        ImageStat.Stat(g.crop((w - bw, 0, w, h))).mean[0],
    ]
    return sum(means) / 4.0


def run_chrome_check(
    render_fn: Callable,
    duration: float,
    width: int,
    height: int,
    ctx: Dict[str, Any],
    min_duration: float = 30.0,
    samples: int = 12,
    asset_tracker: Optional[_AssetTracker] = None,
) -> Tuple[bool, bool]:
    """Detect Slide-Master persistent header/footer chrome and monotone same-background streaks."""
    if duration <= min_duration:
        print(f"[CHROMECHECK] PASS: duration {duration:.1f}s <= {min_duration:.0f}s (skipped)")
        return False, False

    n = max(6, int(samples))
    times = [round(i * duration / (n - 1), 4) for i in range(n)]
    top_strips: List[Image.Image] = []
    bot_strips: List[Image.Image] = []
    bg_lumas: List[float] = []
    for st in times:
        with _capture_assets(asset_tracker):
            fr = invoke_render_frame(render_fn, st, duration, width, height, ctx)
        top_strips.append(_strip_stats(fr, 0.0, 0.10))
        bot_strips.append(_strip_stats(fr, 0.90, 1.0))
        bg_lumas.append(_edge_bg_luma(fr))

    # Ignore blank solid-color edges (stddev < 6.0) so clean grounds never false-positive
    def _static_ratio(strips: List[Image.Image]) -> float:
        non_blank = 0
        static_pairs = 0
        for a, b in zip(strips, strips[1:]):
            sd_a = float(ImageStat.Stat(a).stddev[0])
            sd_b = float(ImageStat.Stat(b).stddev[0])
            if max(sd_a, sd_b) < 6.0:
                continue
            non_blank += 1
            md = float(ImageStat.Stat(ImageChops.difference(a, b)).mean[0])
            if md < 1.5:
                static_pairs += 1
        return (static_pairs / float(len(strips) - 1)) if non_blank >= max(2, (len(strips) - 1) // 2) else 0.0

    top_ratio = _static_ratio(top_strips)
    bot_ratio = _static_ratio(bot_strips)
    chrome_warn = (top_ratio >= 0.75) or (bot_ratio >= 0.75)

    # Longest streak of identical outer-edge background polarity/luma (+-8 out of 255)
    longest_bg = 1
    cur_bg = 1
    for a, b in zip(bg_lumas, bg_lumas[1:]):
        if abs(a - b) <= 8.0:
            cur_bg += 1
            longest_bg = max(longest_bg, cur_bg)
        else:
            cur_bg = 1
    bg_span_s = ((longest_bg - 1) * duration / max(1, n - 1))
    bg_warn = (longest_bg >= 5) and (bg_span_s >= 20.0)

    if chrome_warn:
        which = "top" if top_ratio >= bot_ratio else "bottom"
        print(
            f"[CHROMECHECK] WARN: persistent Slide-Master {which} chrome across "
            f"top={top_ratio * 100:.0f}% / bottom={bot_ratio * 100:.0f}% of transitions "
            f"(drop or morph header/footer/progress bars across acts).",
            file=sys.stderr,
        )
    else:
        print(f"[CHROMECHECK] PASS: no persistent Slide-Master chrome (top={top_ratio * 100:.0f}%, bottom={bot_ratio * 100:.0f}%)")

    if bg_warn:
        print(
            f"[BGCHECK] WARN: monotone background polarity for {longest_bg}/{n} consecutive samples (~{bg_span_s:.1f}s); "
            f"shift light/dark ground across acts to break PPT slide-deck feel.",
            file=sys.stderr,
        )
    else:
        print(f"[BGCHECK] PASS: background polarity shifts properly (max streak={longest_bg}/{n}, ~{bg_span_s:.1f}s)")

    return chrome_warn, bg_warn


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Pure-Python Pillow + FFmpeg renderer for noslop-motion (Chrome-less fallback)."
    )
    parser.add_argument("--scene", type=str, default=None, help="Path to custom Python scene module (.py)")
    parser.add_argument("--demo", action="store_true", help="Render built-in Swiss/Editorial typographic demo scene")
    parser.add_argument("--out", type=str, default=None, help="Output MP4 file path")
    parser.add_argument("--duration", type=float, default=10.0, help="Duration in seconds (default: 10)")
    parser.add_argument("--fps", type=int, default=24, help="Frames per second (default: 24)")
    parser.add_argument("--aspect", choices=list(ASPECT_PRESETS.keys()), default="16:9", help="Aspect preset (default: 16:9)")
    parser.add_argument("--width", type=int, default=None, help="Override output width (even integer)")
    parser.add_argument("--height", type=int, default=None, help="Override output height (even integer)")
    parser.add_argument("--audio", type=str, default=None, help="Optional audio file (.wav/.mp3/.m4a) muxed as AAC stereo")
    parser.add_argument("--contact-sheet", type=str, default=None, help="Render an adaptive timeline filmstrip QA contact sheet (.jpg) with d0.5s motion delta")
    parser.add_argument("--frames", type=str, default="auto", help="Contact sheet tile count per sheet: 'auto' (scales 9..24 by span) or integer 1..36")
    parser.add_argument("--segment-sec", type=str, default="auto", help="Split long videos into multiple filmstrip sheets: 'auto' (splits >180s into ~120s sheets), 0 (single sheet), or seconds > 0")
    parser.add_argument("--fonts-dir", type=str, default=None, help="Override offline fonts directory")
    parser.add_argument("--post-grain", type=float, default=0.0, help="FFmpeg post-encode temporal film grain strength 0..25 (default: 0)")
    parser.add_argument("--allow-black", action="store_true", help="Suppress post-render blackdetect warning for intentional black segments")
    parser.add_argument("--freeze-check", action="store_true", help="Sample timeline and warn on dead static streaks (Entrance-Then-Freeze)")
    parser.add_argument("--max-freeze", type=float, default=2.0, help="Dead freeze threshold in seconds for --freeze-check (default: 2.0)")
    parser.add_argument("--text-audit", action="store_true", help="Audit drawn canvas word counts (ignores <14px labels and y>86% subtitle band)")
    parser.add_argument("--max-frame-words", type=int, default=10, help="Max non-subtitle words per frame for --text-audit (default: 10)")
    parser.add_argument("--max-call-words", type=int, default=6, help="Max words in a single draw.text call for --text-audit (default: 6)")
    parser.add_argument("--asset-audit", action="store_true", help="Warn when videos >60s load 0 external raster assets via Image.open")
    parser.add_argument("--chrome-check", action="store_true", help="Detect persistent Slide-Master top/bottom chrome and monotone same-background streaks (>30s)")
    parser.add_argument("--strict", action="store_true", help="Exit 1 when enabled checks (--freeze-check, --text-audit, --asset-audit, --chrome-check) fail")
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)

    if not args.demo and not args.scene:
        print("Error: specify either --scene <scene.py> or --demo", file=sys.stderr)
        return 2
    if not args.out and not args.contact_sheet and not args.freeze_check and not args.text_audit and not args.asset_audit and not args.chrome_check:
        print("Error: specify at least one of --out, --contact-sheet, --freeze-check, --text-audit, --asset-audit, or --chrome-check", file=sys.stderr)
        return 2
    if not math.isfinite(args.max_freeze) or args.max_freeze <= 0:
        print(f"Error: --max-freeze must be > 0 (got {args.max_freeze})", file=sys.stderr)
        return 2
    if args.max_frame_words < 1 or args.max_call_words < 1:
        print("Error: --max-frame-words and --max-call-words must be >= 1", file=sys.stderr)
        return 2
    if not math.isfinite(args.post_grain) or args.post_grain < 0 or args.post_grain > 25:
        print(f"Error: --post-grain must be in 0..25 (got {args.post_grain})", file=sys.stderr)
        return 2
    post_grain = int(round(args.post_grain))

    preset_w, preset_h = ASPECT_PRESETS[args.aspect]
    width = args.width or preset_w
    height = args.height or preset_h
    # Enforce even dimensions for H.264 yuv420p
    width -= width % 2
    height -= height % 2

    fonts = load_fonts(args.fonts_dir)
    ctx: Dict[str, Any] = {
        "fonts": fonts,
        "width": width,
        "height": height,
        "duration": args.duration,
        "fps": args.fps,
        "aspect": args.aspect,
        "numpy": np is not None,
    }

    if args.demo:
        setup_fn, render_fn = make_demo_scene()
        scene_label = "built-in --demo"
    else:
        setup_fn, render_fn, scene_label = load_scene_module(args.scene)

    asset_tracker = _AssetTracker()
    if setup_fn is not None:
        with _capture_assets(asset_tracker):
            setup_fn(width, height, args.duration, args.fps, ctx)

    freeze_streaks: List[Tuple[float, float, float]] = []
    if args.freeze_check:
        with _capture_assets(asset_tracker):
            freeze_streaks = run_freeze_check(
                render_fn, args.duration, width, height, ctx, max_freeze=args.max_freeze
            )

    text_violations: List[Tuple[float, int, int, str]] = []
    if args.text_audit:
        text_violations = run_text_audit(
            render_fn,
            args.duration,
            width,
            height,
            ctx,
            max_frame_words=args.max_frame_words,
            max_call_words=args.max_call_words,
            asset_tracker=asset_tracker,
        )

    sheet_text_warns = 0
    if args.contact_sheet:
        try:
            segs = resolve_segments(args.duration, args.segment_sec)
            for s_idx, (t0_s, t1_s) in enumerate(segs):
                seg_dur = max(0.0, t1_s - t0_s)
                frame_count = resolve_frame_count(args.frames, seg_dur)
                part_path = sheet_path_for_part(args.contact_sheet, s_idx, len(segs))
                sheet_tag = f"PART {s_idx + 1}/{len(segs)}" if len(segs) > 1 else ""
                elapsed, n_tiles, cols, rows, hold_count, tw = render_contact_sheet(
                    render_fn, part_path, args.duration, args.fps, width, height, ctx, scene_label,
                    frame_count=frame_count, t_start=t0_s, t_end=t1_s, sheet_tag=sheet_tag,
                    asset_tracker=asset_tracker,
                    max_frame_words=args.max_frame_words,
                    max_call_words=args.max_call_words,
                )
                sheet_text_warns += tw
                print(
                    f"[contact-sheet] {part_path} ({n_tiles} frames, {cols}x{rows}, "
                    f"{t0_s:.1f}-{t1_s:.1f}s, hold={hold_count}, text_warn={tw}) in {elapsed:.2f}s"
                )
            if len(segs) > 1:
                print(f"[contact-sheet] Generated {len(segs)} sheets covering 0.0-{args.duration:.1f}s.")
        except ValueError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2

    chrome_failed = False
    bg_failed = False
    if args.chrome_check:
        chrome_failed, bg_failed = run_chrome_check(
            render_fn, args.duration, width, height, ctx, asset_tracker=asset_tracker
        )

    if args.asset_audit and not (args.freeze_check or args.text_audit or args.contact_sheet or args.chrome_check):
        probe_times = [0.0] if args.duration <= 0 else [args.duration * f for f in (0.0, 0.25, 0.5, 0.75)]
        with _capture_assets(asset_tracker):
            for pt in probe_times:
                invoke_render_frame(render_fn, pt, args.duration, width, height, ctx)

    asset_failed = False
    if args.asset_audit:
        asset_failed = run_asset_audit(args.duration, asset_tracker)
    elif args.contact_sheet and args.duration > 60.0 and len(asset_tracker.paths) == 0:
        print(
            f"[ASSETCHECK] NOTE: duration={args.duration:.1f}s > 60s loaded 0 external raster assets "
            f"(pass --asset-audit to enforce).",
            file=sys.stderr,
        )

    if args.contact_sheet and not args.text_audit and sheet_text_warns > 0:
        print(
            f"[TEXTCHECK] NOTE: {sheet_text_warns} filmstrip tile(s) exceeded text limits "
            f"(>{args.max_frame_words}w/frame or >{args.max_call_words}w/call; pass --text-audit to enforce).",
            file=sys.stderr,
        )

    if args.strict and (
        freeze_streaks
        or (args.text_audit and text_violations)
        or (args.asset_audit and asset_failed)
        or (args.chrome_check and (chrome_failed or bg_failed))
    ):
        return 1

    if args.out:
        n_frames, elapsed = render_video_pipe(
            render_fn,
            args.out,
            args.duration,
            args.fps,
            width,
            height,
            ctx,
            audio_path=args.audio,
            post_grain=post_grain,
        )
        grain_note = f", post-grain={post_grain}" if post_grain > 0 else ""
        print(f"[video] {args.out} ({width}x{height} @ {args.fps}fps, {n_frames} frames{grain_note}) in {elapsed:.2f}s")
        run_blackdetect(args.out, allow_black=args.allow_black)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
