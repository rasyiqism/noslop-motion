#!/usr/bin/env python3
"""CI & Release verification script for noslop-motion (Python 3 stdlib only)."""
from __future__ import annotations

import pathlib
import py_compile
import re
import subprocess
import sys
import tempfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
ALLOWED_GW_EXT = {".md", ".py", ".html", ".json", ".txt", ".jpg"}


def check_hygiene() -> None:
    text_ext = {".md", ".py", ".mjs", ".js", ".css", ".html", ".json", ".txt", ".yml", ".yaml"}
    bad: list[str] = []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT)
        if ".git" in rel.parts or "__pycache__" in rel.parts:
            continue
        if p.suffix.lower() not in text_ext:
            continue
        # Only enforce em/en-dash ban on docs/scripts we control (skip bundled OFL legal text)
        if rel.name == "OFL_LICENSES.txt":
            continue
        raw = p.read_bytes()
        if b"\r\n" in raw:
            bad.append(f"CRLF line endings: {rel}")
        txt = raw.decode("utf-8", errors="replace")
        if "\u2014" in txt:
            bad.append(f"Em dash (U+2014): {rel}")
        if "\u2013" in txt:
            bad.append(f"En dash (U+2013): {rel}")
    if bad:
        raise AssertionError("Hygiene check failed:\n  " + "\n  ".join(bad))
    if list(ROOT.rglob("__pycache__")):
        raise AssertionError("Found __pycache__ directories inside repository.")
    print("[PASS] Hygiene: 0 CRLF, 0 em/en dashes, 0 __pycache__.")


def check_python_compile() -> None:
    scripts = sorted((ROOT / "scripts").glob("*.py")) + sorted((ROOT / "gemini-web/scripts").glob("*.py"))
    assert scripts, "No Python scripts found."
    with tempfile.TemporaryDirectory() as tmp:
        for s in scripts:
            out = pathlib.Path(tmp) / f"{s.stem}_{abs(hash(str(s)))}.pyc"
            py_compile.compile(str(s), cfile=str(out), doraise=True)
    print(f"[PASS] Python compile: {len(scripts)} scripts valid.")


def check_preflight_suite() -> None:
    pf = ROOT / "scripts/preflight_check.py"
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = pathlib.Path(tmp)
        head = '<!doctype html><html><head><style>@font-face{font-family:X;src:local(Arial);}body{background:#f4f0e8;color:#141416;}</style></head><body><div id="stage">'
        foot = '</div><script>window.renderAt=function(t){return t;};</script></body></html>'

        ppt = tmp_dir / "ppt_bad.html"
        ppt.write_text(
            head
            + '<section data-layout="L01" data-duration="5.0" data-transition="T01" data-beats="1">A</section>'
            + '<section data-layout="L02" data-duration="5.0" data-transition="T04" data-beats="1">B</section>'
            + '<section data-layout="L03" data-duration="5.0" data-transition="T05" data-beats="1">C</section>'
            + '<section data-layout="L04" data-duration="5.0" data-transition="T06" data-beats="1">D</section>'
            + '<section data-layout="L05" data-duration="6.5" data-transition="T01" data-beats="1"><p>This is a huge PowerPoint style paragraph sitting on the canvas duplicating subtitles.</p></section>'
            + foot,
            encoding="utf-8",
        )
        r1 = subprocess.run([sys.executable, str(pf), str(ppt), "--strict"], capture_output=True, text=True)
        assert r1.returncode == 1, f"PPT fixture should fail --strict:\n{r1.stdout}"
        for code in ("PPT_UNIFORM_CADENCE", "TRANSITION_HEAVY_OVERLOAD", "SPARSE_SCENE_BEATS", "SLOP_TEXT_WALL"):
            assert code in r1.stdout, f"Missing {code} in preflight output:\n{r1.stdout}"

        sparse_long = tmp_dir / "sparse_long.html"
        sparse_long.write_text(
            head
            + '<section data-layout="L06" data-duration="40.0" data-transition="T03" data-beats="2">Long sparse</section>'
            + foot,
            encoding="utf-8",
        )
        r_sp = subprocess.run([sys.executable, str(pf), str(sparse_long), "--strict"], capture_output=True, text=True)
        assert r_sp.returncode == 1 and "SPARSE_SCENE_BEATS" in r_sp.stdout and "20.0s/beat" in r_sp.stdout, (
            f"Expected proportional 20.0s/beat SPARSE_SCENE_BEATS warning in:\n{r_sp.stdout}"
        )

        mg = tmp_dir / "mg_good.html"
        mg.write_text(
            head
            + '<section data-layout="L01" data-duration="2.8" data-transition="T16" data-beats="2"><h1>80x</h1></section>'
            + '<section data-layout="L02" data-duration="9.4" data-transition="T03" data-beats="5"><p data-subtitle="1">This complete spoken sentence belongs safely inside the subtitle track without triggering a warning.</p></section>'
            + '<section data-layout="L04" data-duration="10.2" data-transition="T08" data-beats="5">C</section>'
            + '<section data-layout="L03" data-duration="7.2" data-transition="T01" data-beats="3">D</section>'
            + foot,
            encoding="utf-8",
        )
        r2 = subprocess.run([sys.executable, str(pf), str(mg), "--strict"], capture_output=True, text=True)
        assert r2.returncode == 0, f"MG fixture should pass --strict:\n{r2.stdout}\n{r2.stderr}"

        r3 = subprocess.run([sys.executable, str(pf), str(ROOT / "examples/reference_engine.html")], capture_output=True, text=True)
        assert r3.returncode == 0, f"reference_engine.html failed:\n{r3.stdout}\n{r3.stderr}"

        # Recipe validation & --require-recipe checks
        r_miss = subprocess.run([sys.executable, str(pf), str(mg), "--require-recipe"], capture_output=True, text=True)
        assert r_miss.returncode == 1 and "RECIPE_MISSING_ATTR" in r_miss.stdout, f"Expected RECIPE_MISSING_ATTR:\n{r_miss.stdout}"

        bad_recipe = tmp_dir / "bad_recipe.html"
        bad_recipe.write_text(
            '<!doctype html><html data-styles="56,57" data-master="M99" data-motion="MG42" data-light="LT08" data-tex="TX01,TX02,TX03" data-palette="P99">'
            '<head><style>@font-face{font-family:X;src:local(Arial);}body{background:#f4f0e8;color:#141416;}</style></head>'
            '<body><div id="stage"><section data-layout="L01" data-duration="3.0" data-transition="T16" data-beats="2">A</section></div>'
            '<script>window.renderAt=function(t){return t;};</script></body></html>',
            encoding="utf-8",
        )
        r_bad = subprocess.run([sys.executable, str(pf), str(bad_recipe), "--require-recipe"], capture_output=True, text=True)
        assert r_bad.returncode == 1, f"bad_recipe.html should fail:\n{r_bad.stdout}"
        for code in ("SLOP_MIX_ONLY_SOLO", "RECIPE_INVALID_CODE", "RECIPE_TEX_COUNT"):
            assert code in r_bad.stdout, f"Missing {code} in bad_recipe output:\n{r_bad.stdout}"

        multi_lbl = tmp_dir / "multi_lbl.html"
        multi_lbl.write_text(
            head
            + '<section data-layout="L01" data-duration="4.0" data-transition="T03" data-beats="1">'
            + '<div>Fast key metric one</div><div>Second card label here</div>'
            + '<div>Third box text line</div><div>Fourth panel note now</div></section>'
            + foot,
            encoding="utf-8",
        )
        r_ml = subprocess.run([sys.executable, str(pf), str(multi_lbl), "--strict"], capture_output=True, text=True)
        assert r_ml.returncode == 1 and "SLOP_FRAME_WORD_COUNT" in r_ml.stdout, (
            f"Expected SLOP_FRAME_WORD_COUNT on 4 short labels (16 words):\n{r_ml.stdout}"
        )

        good_recipe = tmp_dir / "good_recipe.html"
        good_recipe.write_text(
            '<!doctype html><html data-styles="39,44,38" data-master="M01" data-motion="MG24" data-light="LT02" data-tex="TX13,TX24" data-palette="P02">'
            '<head><style>@font-face{font-family:X;src:local(Arial);}body{background:#f4f0e8;color:#141416;}</style></head>'
            '<body><div id="stage"><section data-staging="L36" data-duration="3.0" data-transition="T16" data-beats="2">A</section></div>'
            '<script>window.renderAt=function(t){return t;};</script></body></html>',
            encoding="utf-8",
        )
        r_good = subprocess.run([sys.executable, str(pf), str(good_recipe), "--strict", "--require-recipe"], capture_output=True, text=True)
        assert r_good.returncode == 0, f"good_recipe.html should pass --strict --require-recipe:\n{r_good.stdout}\n{r_good.stderr}"

        slow_ent = tmp_dir / "slow_entrance.html"
        slow_ent.write_text(
            head
            + '<section data-staging="L01" data-duration="3.0" data-transition="T16" data-beats="2">A</section>'
            + '</div><script>'
            + 'const easeOutExpo=(x)=>x;'
            + 'const prog=(t,a,b)=>(t-a)/(b-a);'
            + 'window.renderAt=function(t){'
            + '  const p1=easeOutExpo(prog(t, 0.1, 0.75));'
            + '  const p2=easeOutExpo((t - 0.2) / 0.65);'
            + '  return p1+p2;'
            + '};</script></body></html>',
            encoding="utf-8",
        )
        r_slow = subprocess.run([sys.executable, str(pf), str(slow_ent), "--strict"], capture_output=True, text=True)
        assert r_slow.returncode == 1 and r_slow.stdout.count("SLOP_SLOW_ENTRANCE") == 2, (
            f"Expected 2 SLOP_SLOW_ENTRANCE warnings on slow_entrance.html:\n{r_slow.stdout}\n{r_slow.stderr}"
        )

        round_cues = tmp_dir / "round_cues.json"
        round_cues.write_text(
            '{"duration": 6, "groove": "editorial", "hits": ['
            '{"t": 0.5, "fx": "slam"}, {"t": 1.0, "fx": "click"}, '
            '{"t": 1.5, "fx": "click"}, {"t": 2.0, "fx": "slam"}, '
            '{"t": 3.0, "fx": "swish"}, {"t": 4.0, "fx": "chime"}]}',
            encoding="utf-8",
        )
        r_rc = subprocess.run([sys.executable, str(pf), str(good_recipe), "--cues", str(round_cues), "--strict"], capture_output=True, text=True)
        assert r_rc.returncode == 1 and "SLOP_ROUND_TIMERS" in r_rc.stdout, (
            f"Expected SLOP_ROUND_TIMERS on all-0.5s cues:\n{r_rc.stdout}\n{r_rc.stderr}"
        )

    print("[PASS] Preflight unit & regression suite.")


def check_gemini_web() -> None:
    gw = ROOT / "gemini-web"
    assert gw.is_dir(), "Missing gemini-web/ directory."
    skill_md = gw / "SKILL.md"
    assert skill_md.is_file(), "Missing gemini-web/SKILL.md at root."
    head = skill_md.read_text(encoding="utf-8")[:600]
    assert re.search(r"^name:\s*noslop-motion\s*$", head, flags=re.MULTILINE), "gemini-web/SKILL.md must have kebab-case name: noslop-motion."

    files = [p for p in sorted(gw.rglob("*")) if p.is_file()]
    assert len(files) < 100, f"gemini-web/ has {len(files)} files (must be < 100)."

    for p in files:
        if p.suffix.lower() not in ALLOWED_GW_EXT:
            raise AssertionError(f"Disallowed file extension in gemini-web/: {p.relative_to(gw)}")
        if p.suffix.lower() == ".py" and "scripts" in p.relative_to(gw).parts:
            txt = p.read_text(encoding="utf-8")
            if re.search(r"https?://", txt):
                raise AssertionError(f"External URL string found in gemini-web script: {p.relative_to(gw)}")

    print(f"[PASS] Gemini Web compliance: {len(files)} files (<100), root SKILL.md, allowed extensions only.")


def build_zips(out_dir: pathlib.Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    full_zip = out_dir / "noslop-motion.zip"
    gw_zip = out_dir / "noslop-motion-gemini-web.zip"

    full_cnt = 0
    with zipfile.ZipFile(full_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(ROOT.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(ROOT)
            if any(part in {".git", "__pycache__", "dist"} for part in rel.parts):
                continue
            z.write(p, f"noslop-motion/{rel}")
            full_cnt += 1

    gw = ROOT / "gemini-web"
    gw_cnt = 0
    with zipfile.ZipFile(gw_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(gw.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(gw)
            z.write(p, str(rel))
            gw_cnt += 1

    with zipfile.ZipFile(gw_zip, "r") as z:
        assert "SKILL.md" in z.namelist(), "Flat-root SKILL.md missing in noslop-motion-gemini-web.zip"

    print(f"[PASS] Built {full_zip.name} ({full_cnt} files, {full_zip.stat().st_size / (1024*1024):.2f} MiB)")
    print(f"[PASS] Built {gw_zip.name} ({gw_cnt} files, {gw_zip.stat().st_size / (1024*1024):.2f} MiB)")


def check_freeze_check_suite() -> None:
    rp = ROOT / "scripts/render_py.py"
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = pathlib.Path(tmp)
        frozen = tmp_dir / "frozen_scene.py"
        frozen.write_text(
            "from PIL import Image, ImageDraw\n"
            "def render_frame(t, duration, width, height, ctx):\n"
            "    im = Image.new('RGB', (width, height), (244, 240, 232))\n"
            "    d = ImageDraw.Draw(im)\n"
            "    x = int(min(t / 0.5, 1.0) * (width // 2))\n"
            "    d.rectangle((x, height // 4, x + width // 4, height * 3 // 4), fill=(214, 52, 42))\n"
            "    return im\n",
            encoding="utf-8",
        )
        r1 = subprocess.run(
            [sys.executable, str(rp), "--scene", str(frozen), "--duration", "4.0", "--width", "320", "--height", "180", "--freeze-check", "--strict"],
            capture_output=True,
            text=True,
        )
        assert r1.returncode == 1, f"frozen_scene.py should fail --freeze-check --strict:\n{r1.stdout}\n{r1.stderr}"
        assert "[FREEZECHECK] WARN" in r1.stderr, f"Expected [FREEZECHECK] WARN in stderr:\n{r1.stderr}"

        alive = tmp_dir / "alive_scene.py"
        alive.write_text(
            "from PIL import Image, ImageDraw\n"
            "def render_frame(t, duration, width, height, ctx):\n"
            "    im = Image.new('RGB', (width, height), (244, 240, 232))\n"
            "    d = ImageDraw.Draw(im)\n"
            "    x = int((t / max(duration, 0.1)) * (width - 80))\n"
            "    d.rectangle((x, height // 4, x + 80, height * 3 // 4), fill=(20, 128, 108))\n"
            "    return im\n",
            encoding="utf-8",
        )
        r2 = subprocess.run(
            [sys.executable, str(rp), "--scene", str(alive), "--duration", "4.0", "--width", "320", "--height", "180", "--freeze-check", "--strict"],
            capture_output=True,
            text=True,
        )
        assert r2.returncode == 0, f"alive_scene.py should pass --freeze-check --strict:\n{r2.stdout}\n{r2.stderr}"
        assert "[FREEZECHECK] PASS" in r2.stdout, f"Expected [FREEZECHECK] PASS in stdout:\n{r2.stdout}"

        cs_auto = tmp_dir / "cs_auto.jpg"
        r3 = subprocess.run(
            [sys.executable, str(rp), "--scene", str(alive), "--duration", "45.0", "--width", "320", "--height", "180", "--contact-sheet", str(cs_auto)],
            capture_output=True,
            text=True,
        )
        assert r3.returncode == 0 and cs_auto.exists() and "12 frames, 4x3" in r3.stdout, (
            f"Expected auto-scaled 12 frames (4x3) filmstrip for 45s:\n{r3.stdout}\n{r3.stderr}"
        )

        cs_override = tmp_dir / "cs_6.jpg"
        r4 = subprocess.run(
            [sys.executable, str(rp), "--scene", str(alive), "--duration", "10.0", "--width", "320", "--height", "180", "--frames", "6", "--contact-sheet", str(cs_override)],
            capture_output=True,
            text=True,
        )
        assert r4.returncode == 0 and cs_override.exists() and "6 frames, 3x2" in r4.stdout, (
            f"Expected 6 frames (3x2) override filmstrip:\n{r4.stdout}\n{r4.stderr}"
        )

        cs_seg = tmp_dir / "cs_seg.jpg"
        r5 = subprocess.run(
            [sys.executable, str(rp), "--scene", str(alive), "--duration", "10.0", "--width", "320", "--height", "180", "--segment-sec", "5", "--contact-sheet", str(cs_seg)],
            capture_output=True,
            text=True,
        )
        p1, p2 = tmp_dir / "cs_seg_p1.jpg", tmp_dir / "cs_seg_p2.jpg"
        assert r5.returncode == 0 and p1.exists() and p2.exists() and "Generated 2 sheets" in r5.stdout, (
            f"Expected 2 segmented filmstrip sheets:\n{r5.stdout}\n{r5.stderr}"
        )

        cheat = tmp_dir / "cheat_scene.py"
        cheat.write_text(
            "from PIL import Image, ImageDraw\n"
            "def render_frame(t, duration, width, height, ctx):\n"
            "    im = Image.new('RGB', (width, height), (24, 24, 28))\n"
            "    d = ImageDraw.Draw(im)\n"
            "    # Frozen PPT body in center\n"
            "    d.rectangle((width // 4, height // 4, width * 3 // 4, height * 3 // 4), fill=(244, 240, 232))\n"
            "    # Tiny blinking corner equalizer bar attempting to cheat freeze check\n"
            "    bar_h = 8 + int((t * 10) % 10)\n"
            "    d.rectangle((width - 20, height - bar_h, width - 6, height - 2), fill=(214, 52, 42))\n"
            "    return im\n",
            encoding="utf-8",
        )
        r_ch = subprocess.run(
            [sys.executable, str(rp), "--scene", str(cheat), "--duration", "4.0", "--width", "320", "--height", "180", "--freeze-check", "--strict"],
            capture_output=True,
            text=True,
        )
        assert r_ch.returncode == 1 and "[FREEZECHECK] WARN" in r_ch.stderr, (
            f"cheat_scene.py (frozen center + blinking corner bar) MUST fail --freeze-check --strict:\n{r_ch.stdout}\n{r_ch.stderr}"
        )

        # Runtime --text-audit & --asset-audit regression checks
        text_wall = tmp_dir / "text_wall_scene.py"
        text_wall.write_text(
            "from PIL import Image, ImageDraw\n"
            "def render_frame(t, duration, width, height, ctx):\n"
            "    im = Image.new('RGB', (width, height), (24, 24, 28))\n"
            "    d = ImageDraw.Draw(im)\n"
            "    f = ctx['fonts'].sans_bold(28)\n"
            "    quote = 'Pendidikan kita terlalu sibuk melindungi perasaan orang dewasa sambil membiarkan nalar anak mati pelan pelan di ruang kelas nyaman'\n"
            "    d.text((20, height // 3), quote, font=f, fill=(244, 240, 232))\n"
            "    return im\n",
            encoding="utf-8",
        )
        r_tw = subprocess.run(
            [sys.executable, str(rp), "--scene", str(text_wall), "--duration", "4.0", "--width", "640", "--height", "360", "--text-audit", "--strict"],
            capture_output=True,
            text=True,
        )
        assert r_tw.returncode == 1 and "[TEXTCHECK] WARN" in r_tw.stderr, (
            f"text_wall_scene.py MUST fail --text-audit --strict:\n{r_tw.stdout}\n{r_tw.stderr}"
        )

        text_ml = tmp_dir / "text_ml_scene.py"
        text_ml.write_text(
            "from PIL import Image, ImageDraw\n"
            "def render_frame(t, duration, width, height, ctx):\n"
            "    im = Image.new('RGB', (width, height), (24, 24, 28))\n"
            "    d = ImageDraw.Draw(im)\n"
            "    f = ctx['fonts'].sans_bold(24)\n"
            "    d.multiline_text((20, 60), 'Satu dua tiga empat\\nlima enam tujuh delapan\\nsembilan sepuluh sebelas dua belas', font=f, fill=(244, 240, 232))\n"
            "    return im\n",
            encoding="utf-8",
        )
        r_ml = subprocess.run(
            [sys.executable, str(rp), "--scene", str(text_ml), "--duration", "4.0", "--width", "640", "--height", "360", "--text-audit", "--strict"],
            capture_output=True,
            text=True,
        )
        assert r_ml.returncode == 1 and "[TEXTCHECK] WARN" in r_ml.stderr and "words=13" in r_ml.stderr, (
            f"text_ml_scene.py MUST count multiline_text once (words=13) and fail:\n{r_ml.stdout}\n{r_ml.stderr}"
        )

        sub_only = tmp_dir / "subtitle_only_scene.py"
        sub_only.write_text(
            "from PIL import Image, ImageDraw\n"
            "def render_frame(t, duration, width, height, ctx):\n"
            "    im = Image.new('RGB', (width, height), (24, 24, 28))\n"
            "    d = ImageDraw.Draw(im)\n"
            "    f = ctx['fonts'].sans_bold(20)\n"
            "    d.text((20, int(height * 0.90)), 'Ini kalimat subtitle panjang di bawah layar yang tidak boleh memicu peringatan teks', font=f, fill=(244, 240, 232))\n"
            "    return im\n",
            encoding="utf-8",
        )
        r_sub = subprocess.run(
            [sys.executable, str(rp), "--scene", str(sub_only), "--duration", "4.0", "--width", "640", "--height", "360", "--text-audit", "--strict"],
            capture_output=True,
            text=True,
        )
        assert r_sub.returncode == 0 and "[TEXTCHECK] PASS" in r_sub.stdout, (
            f"subtitle_only_scene.py (y > 86%) MUST pass --text-audit --strict:\n{r_sub.stdout}\n{r_sub.stderr}"
        )

        no_assets_long = tmp_dir / "no_assets_long_scene.py"
        no_assets_long.write_text(
            "from PIL import Image, ImageDraw\n"
            "def render_frame(t, duration, width, height, ctx):\n"
            "    im = Image.new('RGB', (width, height), (24, 24, 28))\n"
            "    d = ImageDraw.Draw(im)\n"
            "    d.rectangle((40, 40, width - 40, height - 40), outline=(214, 52, 42), width=3)\n"
            "    return im\n",
            encoding="utf-8",
        )
        r_na = subprocess.run(
            [sys.executable, str(rp), "--scene", str(no_assets_long), "--duration", "65.0", "--width", "320", "--height", "180", "--asset-audit", "--strict"],
            capture_output=True,
            text=True,
        )
        assert r_na.returncode == 1 and "[ASSETCHECK] WARN" in r_na.stderr, (
            f"no_assets_long_scene.py (65s, 0 raster assets) MUST fail --asset-audit --strict:\n{r_na.stdout}\n{r_na.stderr}"
        )

        sample_png = tmp_dir / "sample_plate.png"
        sample_png_code = (
            "from PIL import Image\n"
            "Image.new('RGB', (64, 64), (180, 120, 60)).save(" + repr(str(sample_png)) + ")\n"
        )
        subprocess.run([sys.executable, "-c", sample_png_code], check=True)
        with_asset = tmp_dir / "with_asset_long_scene.py"
        with_asset.write_text(
            "from PIL import Image\n"
            "def setup(width, height, duration, fps, ctx):\n"
            "    ctx['plate'] = Image.open(" + repr(str(sample_png)) + ").convert('RGB')\n"
            "def render_frame(t, duration, width, height, ctx):\n"
            "    im = Image.new('RGB', (width, height), (24, 24, 28))\n"
            "    im.paste(ctx['plate'], (20, 20))\n"
            "    return im\n",
            encoding="utf-8",
        )
        r_wa = subprocess.run(
            [sys.executable, str(rp), "--scene", str(with_asset), "--duration", "65.0", "--width", "320", "--height", "180", "--asset-audit", "--strict"],
            capture_output=True,
            text=True,
        )
        assert r_wa.returncode == 0 and "[ASSETCHECK] PASS: 1 external raster asset" in r_wa.stdout, (
            f"with_asset_long_scene.py (65s, 1 Image.open asset) MUST pass --asset-audit --strict:\n{r_wa.stdout}\n{r_wa.stderr}"
        )

        # Slide-Master persistent chrome & monotone BG checks
        slide_master = tmp_dir / "slide_master_scene.py"
        slide_master.write_text(
            "from PIL import Image, ImageDraw\n"
            "def render_frame(t, duration, width, height, ctx):\n"
            "    im = Image.new('RGB', (width, height), (24, 24, 28))\n"
            "    d = ImageDraw.Draw(im)\n"
            "    # Persistent Slide-Master header bar + ticks + bottom progress strip\n"
            "    d.rectangle((0, 0, width, int(height * 0.08)), fill=(214, 52, 42))\n"
            "    for gx in range(20, width - 20, 40):\n"
            "        d.rectangle((gx, 6, gx + 14, int(height * 0.06)), fill=(244, 240, 232))\n"
            "    # Moving center element\n"
            "    x = int((t / max(duration, 1.0)) * (width - 60))\n"
            "    d.rectangle((x, height // 3, x + 50, height * 2 // 3), fill=(244, 240, 232))\n"
            "    return im\n",
            encoding="utf-8",
        )
        r_sm = subprocess.run(
            [sys.executable, str(rp), "--scene", str(slide_master), "--duration", "40.0", "--width", "320", "--height", "180", "--chrome-check", "--strict"],
            capture_output=True,
            text=True,
        )
        assert r_sm.returncode == 1 and "[CHROMECHECK] WARN" in r_sm.stderr and "[BGCHECK] WARN" in r_sm.stderr, (
            f"slide_master_scene.py MUST fail --chrome-check --strict with both warnings:\n{r_sm.stdout}\n{r_sm.stderr}"
        )

        clean_world = tmp_dir / "clean_world_scene.py"
        clean_world.write_text(
            "from PIL import Image, ImageDraw\n"
            "def render_frame(t, duration, width, height, ctx):\n"
            "    pal = [(244, 240, 232), (24, 24, 28), (190, 56, 36), (34, 96, 130)]\n"
            "    bg = pal[int(t // 5.0) % len(pal)]\n"
            "    im = Image.new('RGB', (width, height), bg)\n"
            "    d = ImageDraw.Draw(im)\n"
            "    x = int((t / max(duration, 1.0)) * (width - 60))\n"
            "    d.rectangle((x, height // 3, x + 50, height * 2 // 3), fill=(250, 220, 120))\n"
            "    return im\n",
            encoding="utf-8",
        )
        r_cw = subprocess.run(
            [sys.executable, str(rp), "--scene", str(clean_world), "--duration", "40.0", "--width", "320", "--height", "180", "--chrome-check", "--strict"],
            capture_output=True,
            text=True,
        )
        assert r_cw.returncode == 0 and "[CHROMECHECK] PASS" in r_cw.stdout and "[BGCHECK] PASS" in r_cw.stdout, (
            f"clean_world_scene.py MUST pass --chrome-check --strict:\n{r_cw.stdout}\n{r_cw.stderr}"
        )

    print("[PASS] Freeze-check (incl. anti-cheat), text-audit, asset-audit, chrome-check & adaptive/segmented filmstrip unit suite.")


def main() -> int:
    check_hygiene()
    check_python_compile()
    check_preflight_suite()
    check_freeze_check_suite()
    check_gemini_web()
    if "--build-zips" in sys.argv:
        idx = sys.argv.index("--build-zips")
        out_dir = pathlib.Path(sys.argv[idx + 1]) if idx + 1 < len(sys.argv) else ROOT / "dist"
        build_zips(out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
