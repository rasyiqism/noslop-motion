# Framing, Composition & Multi-Format Safe Zones

Break the **Centered-Text Syndrome** (putting every headline dead-center inside a box). Alternate deliberate compositions across scenes and respect platform safe zones.

---

## 1. Six Anti-Slop Composition Layouts

1. **Asymmetric 6-Column Grid (Swiss):** Pin a giant index/stat in columns 1-2 (`left: 4%`), place editorial copy in columns 3-6 (`left: 37%`), leave a full column empty as structural breathing room.
2. **Split-Screen 50/50 or 70/30:** Hard vertical or horizontal divider (`4px - 6px` solid ink) contrasting Problem vs Solution, Old vs New, or Code vs Visual.
3. **Extreme Scale Contrast:** Pair a massive `280px - 420px` hero word/number with crisp `22px - 28px` monospace metadata pinned to opposite corners.
4. **Negative Space (`Ma` > 60% Empty):** Place one stark element off-center on vast uncluttered paper/ink so the emptiness creates tension (`#11 Sumi-e`, `#28 Suprematism`, `#42 Minimalism`).
5. **Diagonal Tension:** Slice the frame along a `18deg - 28deg` diagonal axis with intersecting bars or split backgrounds (`#27 Futurism`, `#29 Constructivism`, `#37 Hard-Edge`).
6. **Framing-Within-Framing:** Nest content inside a retro OS window, editorial newspaper column, architectural arch, or technical blueprint border (`#49 Retro OS`, `#65 Blueprint`, `#05 Gothic`).

---

## 2. Aspect Ratio & Platform Safe-Zone Specs

Pass `--aspect 16:9`, `--aspect 9:16`, or `--aspect 1:1` to `scripts/render.mjs`. Your `scene.html` stage must read `?render=1&w=<W>&h=<H>` (or design natively for the target aspect ratio).

| Format | Native Stage (`px`) | Fast Render (`px`) | Safe Margins (Keep Critical Text Inside!) |
|---|---|---|---|
| **`16:9` Landscape** (YouTube, Presentation, Web) | `1920 x 1080` | `1280 x 720` | Top/Bottom: `64px`, Left/Right: `80px` |
| **`9:16` Vertical** (Reels, TikTok, Shorts) | `1080 x 1920` | `720 x 1280` | **Top: `220px`** (status/search bar), **Bottom: `360px`** (caption/username), **Right: `150px`** (like/comment/share icons), Left: `64px` |
| **`1:1` Square** (Instagram / LinkedIn Feed) | `1080 x 1080` | `720 x 720` | All sides: `72px` |

### Vertical (`9:16`) Adaptation Rules
- **Stack vertically, never shrink a 16:9 layout:** Turn horizontal 2-column splits into top/bottom splits.
- **Bigger relative typography:** Minimum body/subtitle size `38px` (on `1080x1920`), headlines `110px - 180px`, max 3-4 words per line so eyes never scan wide horizontally.
- **Respect the TikTok/Reels Dead Zone:** Never place subtitles, badges, or punchlines in the bottom `360px` or right `150px` strip of a `1080x1920` frame.
