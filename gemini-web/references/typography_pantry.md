# Typography & Font Pairing Pantry

> **Bundled Offline OFL Fonts:** Link `references/typography_pantry.md` (copy `references/typography_pantry.md` beside `scene.html` or link the relative path from your workspace) to guarantee offline/headless access to **Space Grotesk** (`400`, `700`, alias `AntiSlop Sans` / `var(--font-sans)`), **Instrument Serif** (`400`, alias `AntiSlop Serif` / `var(--font-serif)`), and **Space Mono** (`400`, `700`, alias `AntiSlop Mono` / `var(--font-mono)`), licensed under SIL OFL 1.1 (`LICENSE.txt`). This prevents headless Chromium or offline renders from silently falling back to generic system DejaVu/Times.

Typography carries 60% of a motion graphic's perceived craft. In headless or offline environments, web fonts may fail to load and fall back to generic Arial. Always link `references/typography_pantry.md` first or check locally installed fonts (`fc-list : family | sort -u`) and declare resilient fallback stacks.

**Mandatory Pairing Rule:** Pick **1 pairing (`2` fonts)** per video (`1` Display/Headline + `1` Body/Technical). Cap at **max `3` font families** (for example, Serif + Sans + Mono) so hierarchy stays disciplined.

---

## 1. Curated Font Pairings (Bundled OFL + Offline-Safe System Stacks)

| Character | Display / Headline Stack | Body / Technical Stack | Best Paired Styles |
|---|---|---|---|
| **Swiss Editorial** | `'Space Grotesk', 'AntiSlop Sans', 'Inter Display', 'Nimbus Sans', 'Helvetica Neue', sans-serif` | `'Space Mono', 'AntiSlop Mono', 'Roboto Mono', 'Liberation Mono', monospace` | `#39 Swiss`, `#65 Blueprint`, `#28 Suprematism` |
| **Print & Book Editorial** | `'Instrument Serif', 'AntiSlop Serif', 'P052', 'Georgia', 'Liberation Serif', serif` | `'Space Grotesk', 'AntiSlop Sans', 'Inter', 'Nimbus Sans', sans-serif` | `#60 Print-in-Motion`, `#11 Sumi-e`, `#16 Neoclassicism` |
| **Brutalist / Acid / Tech** | `'Space Grotesk', 'AntiSlop Sans', 'Arial Black', 'Impact', sans-serif` | `'Space Mono', 'AntiSlop Mono', 'Roboto Mono', 'Ubuntu Mono', monospace` | `#58 Neo-Brutalism / Acid`, `#49 Retro OS`, `#50 Cyberpunk` |
| **Grunge / Stencil / Punk** | `'Capture it', 'Space Grotesk', 'Impact', 'Arial Black', sans-serif` | `'Space Mono', 'AntiSlop Mono', 'Roboto Mono', 'Liberation Mono', monospace` | `#48 MTV Grunge`, `#47 Street Art`, `#30 Dadaism` |
| **Constructivist / Poster** | `'Roboto Condensed', 'Space Grotesk', 'Liberation Sans Narrow', 'Impact', sans-serif` | `'Space Grotesk', 'AntiSlop Sans', 'Nimbus Sans', 'Liberation Sans', sans-serif` | `#29 Constructivism`, `#27 Futurism`, `#38 Saul Bass` |

---

## 2. Typographic Mechanics (Anti-Slop Ratios)

- **Giant Display Headlines (`110px - 260px` on 1080p):**
  - Tight `line-height: 0.88 - 0.95` (loose line-height makes big type look amateur).
  - Tight negative tracking `letter-spacing: -0.04em` to `-0.055em`.
  - Heavy weight (`700` - `900`, e.g., `Space Grotesk` Bold `700`) or ultra-light (`200`), never default sans `400` at hero scale (editorial display serifs like `Instrument Serif` `400` are the explicit exception).
- **Technical / Index Metadata (`18px - 26px`):**
  - Monospace, `font-weight: 700`, `letter-spacing: 0.10em - 0.16em`, `font-variant-numeric: tabular-nums` so ticking counters never jitter horizontally.
- **Optical Alignment:** Left-align massive headlines flush with a vertical grid rule; offset by `-0.06em` if a giant letter (`T`, `A`, `V`, `0`) visually indents from the edge.
- **Never Stretch Randomly:** Only apply `transform: scaleX()` / `scaleY()` deliberately for `#07 Mannerism` or `#58 Neo-Brutalism / Acid`.
