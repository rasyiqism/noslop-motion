# Surface, Texture & Print-Finish Recipes (`TX01 - TX12`)

Digital vectors look sterile without restrained surface craft. Use these exact, numeric recipes so every finish stays fast, deterministic, and authentic across 2D Canvas/CSS and 3D shaders.

---

## 1. Twelve Copy-Ready Finish Recipes (`TX01 - TX12`)

| Code | Finish | Tile / Numeric Parameters | Opacity & Blend Mode | Implementation Note | Asset |
|---|---|---|---|---|---|
| `TX01` | **Cotton Paper Grain** | `256x256` pre-baked Canvas noise tile (seeded `mulberry32`), monochrome speck variance `+/- 18` | `0.06 - 0.11`, `multiply` (light ground) / `screen` (dark ground) | Generate once at init via `toDataURL()`, tile with `background-repeat: repeat`; NEVER use full-screen `<feTurbulence>` | `assets/textures/tx01_cotton_grain.jpg` |
| `TX02` | **Risograph Overprint Offset** | `2 - 3` flat spot color plates shifted `dx: 3-6px`, `dy: 2-4px` | `0.85 - 0.95`, `multiply` | Pair teal + coral-orange or indigo + vermilion on `#F3EFE6`; snap offset by `1px` at `12fps` | `assets/textures/tx02_risograph_offset.jpg` |
| `TX03` | **Ben-Day Halftone Dots** | SVG `<pattern>` `8x8` to `14x14px` tile, circle radius `1.6 - 3.6px` | `0.25 - 0.55`, `multiply` | Apply inside shadow clip zones or comic callouts only (`#40 Pop Art`, `C22`) | `assets/textures/tx03_benday_halftone.jpg` |
| `TX04` | **CRT Scanline + Grille** | `repeating-linear-gradient(0deg, rgba(0,0,0,0.28) 0 1px, transparent 1px 3px)` | `0.22 - 0.38`, `normal` | Optional subtle vertical RGB subpixel strip at `0.06` opacity (`#87`, `#119`) | `assets/textures/tx04_crt_scanline.jpg` |
| `TX05` | **VHS Chroma Bleed** | Duplicate layer with red `-2px` X and cyan `+2px` X; occasional `4-14px` horizontal warp bar | `0.35 - 0.55`, `screen` | Trigger warp bar strictly on transition beats or `t` modulo windows (`#119 VHS`) | `assets/textures/tx05_vhs_chroma.jpg` |
| `TX06` | **Xerox High-Contrast Grit** | Thresholded `256x256` Canvas grain (`luma > 180 ? 255 : 0`) + edge vignette | `0.12 - 0.22`, `multiply` | Pair with `#48 MTV Grunge` torn `clip-path` strips and `12fps` micro-jitter | `assets/textures/tx06_xerox_grit.jpg` |
| `TX07` | **12fps Hand-Inked Line Boil** | 3 pre-built SVG path variants differing by `+/- 0.8 - 1.6px` control-point jitter | `1.0`, `normal` | Swap variant deterministically via `Math.floor(t * 12) % 3` (`MG07`) | `assets/textures/tx07_line_boil.jpg` |
| `TX08` | **Restrained Print Vignette** | `radial-gradient(ellipse at center, transparent 58%, rgba(10,10,11,0.38) 100%)` | `0.35 - 0.60`, `multiply` | Subtle framing pull only; never crush corners to pure pitch black unless `#08 Baroque` | `assets/textures/tx08_print_vignette.jpg` |
| `TX09` | **Woodblock Fiber Lines** | Horizontal streaky Canvas grain (`256x128`, `alpha 0.08`, stretch X `4x`) | `0.08 - 0.14`, `multiply` | Grounds flat ink planes in `#10 Ukiyo-e`, `#83 Linocut`, `#101 Shin Hanga` | `assets/textures/tx09_woodblock_fiber.jpg` |
| `TX10` | **Letterpress Deboss** | Top inner shadow `0 1px 0 rgba(255,255,255,0.75)` + bottom bite `0 -1px 0 rgba(20,20,19,0.22)` | `1.0`, `normal` | Razor-crisp `1px` zero-blur CSS `text-shadow` on thick cotton stock `#F3EFE6` (`#108`) | `assets/textures/tx10_letterpress_deboss.jpg` |
| `TX11` | **Cyanotype UV Wash** | Deep `#123B72` ground + seeded cloudy wash (`+/- 14` blue variance, `256x256`) | `0.15 - 0.25`, `overlay` | Pair with `#F5F7FA` crisp white negative linework (`#107 Cyanotype`) | `assets/textures/tx11_cyanotype_wash.jpg` |
| `TX12` | **Bayer 4x4 Ordered Dither** | Classic 4x4 threshold matrix quantized to `2` or `4` colors on low-res Canvas (`320x180`) | `1.0`, `image-rendering: pixelated` | Authentic `#49 1-Bit OS`, `#88 PS1 3D`, `#96 Game Boy 4-Shade`, `C48` | `assets/textures/tx12_bayer_dither.jpg` |

---

## 2. Texture Restraint Rule

- **Mandatory `1-2` Finishes Per Video:** Pick **at least `1` primary surface finish** (`TX01 - TX12`, e.g., `TX01 Cotton Paper Grain`) so digital vectors never stay sterile, and at most `1` subtle secondary accent (e.g., `TX03 Halftone` inside shadows). Never exceed 2 finishes or stack grain + scanlines + VHS + xerox together.
- **Pre-Bake Once at Init:** Compute noise/grain/wash tiles once in memory using a seeded PRNG (`mulberry32`). Never compute per-pixel noise inside `window.renderAt(t)` for full 1080p frames.
- **Zero Live Full-Screen `<feTurbulence>`:** SVG turbulence filters stall headless Chrome CPU rendering; `preflight_check.py` blocks them by default.
