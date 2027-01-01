# Lighting, Shading & Atmosphere Grammar (`LT01 - LT12`)

Color palettes decide hue; lighting decides drama, depth, and surface honesty. Lock **1 dominant lighting setup (`LT01 - LT12`)** as a recipe ingredient for the video (switch only on motivated act/location changes, e.g. day `LT05` -> night `LT10`, **NOT** rotated per beat like `references/staging/`). Use `LT12 Zero-Shadow Flat Print` for flat ink/vector styles instead of leaving lighting undefined, and keep key light direction consistent inside each act.

> **Reference note:** The `LT01 - LT12` sphere renders in `assets/lighting/` are neutral contrast/direction studies (applicable to 2D masks/offset shadows as well as 3D rigs).

---

## 1. Twelve Lighting Setups (`LT01 - LT12`)

| Code | Setup | Contrast Ratio / Key Direction | 2D Code Translation (CSS / SVG / Canvas) | Tier 3/4 (Three.js / Blender / Unreal) | Asset |
|---|---|---|---|---|---|
| `LT01` | **Chiaroscuro Key-Only** | `16:1`, tight high-side beam (`45deg`), deep black shadow | Hard radial spotlight mask over `#070707` ground; zero ambient fill | Single `SpotLight` (sharp penumbra `0.15`), ambient `0.02`, `#08 Baroque` / `#100 Noir` | `assets/lighting/lt01_chiaroscuro.jpg` |
| `LT02` | **Rembrandt Triangle** | `8:1`, front-side `45deg` key + tiny cheek highlight | Asymmetric polygon shadow plane on hero portrait/card | Key `45deg` azimuth / `35deg` elevation, fill `-3 stops`, subtle matte roughness `0.7` | `assets/lighting/lt02_rembrandt.jpg` |
| `LT03` | **Split 90-Degree** | `12:1`, pure side key splitting subject 50/50 | Exact vertical 50/50 dark/light `clip-path` across hero silhouette | Orthogonal side `DirectionalLight` with zero fill; strong duality storytelling | `assets/lighting/lt03_split_90deg.jpg` |
| `LT04` | **Silhouette Backlight** | `20:1`, rear glow framing pure dark foreground | Pitch-black SVG cutout (`#0A0A0A`) on warm amber/mist radial ground (`#66 Wayang`, `#92 Noir`) | Rear `AreaLight` / emissive backdrop plane, foreground albedo `0.02`, rim silhouette only | `assets/lighting/lt04_silhouette_backlight.jpg` |
| `LT05` | **Hard Noon Graphic Shadow** | `6:1`, steep `75deg` overhead sun casting crisp block shadow | Solid zero-blur offset shadow (`12px 14px 0 #141413`) with hard edges | High-elevation `DirectionalLight`, `shadowMap` hard edge, minimal atmosphere | `assets/lighting/lt05_hard_noon.jpg` |
| `LT06` | **Overcast Editorial Flat** | `2:1`, wide diffused top light, whisper-soft depth | Subtle tone shift between foreground `#F3EFE6` and recessed `#E4DDD0` (`#105 Wabi-Sabi`) | Large soft overhead `AreaLight`, high roughness (`0.8 - 0.95`), zero specular glare | `assets/lighting/lt06_overcast_flat.jpg` |
| `LT07` | **Studio 3-Point Matte** | `4:1`, key `45deg` + cool fill + tight rear rim | Layered 2-tone cel highlight + thin `2px` edge rim stroke (`C23`, `C29`) | Key `1.0`, fill `0.25`, rim `0.45`; matte sculpted roughness `0.65 - 0.85` | `assets/lighting/lt07_studio_3point.jpg` |
| `LT08` | **Practical Warm Lamp** | `10:1`, localized amber pool (`2700K`) inside cool dusk | Soft `#F4A236` focal lantern glow over deep indigo `#0F1D3A` (`#101 Shin Hanga`) | Motivated emissive bulb/lantern with inverse-square falloff + cool ambient slate | `assets/lighting/lt08_practical_warm_lamp.jpg` |
| `LT09` | **Volumetric Shaft / Slats** | `12:1`, hard slatted shadow bands slicing subject | Repeating diagonal Venetian-blind SVG/CSS `clip-path` mask (`#103 Film Noir Blinds`) | Gobo/alpha-slat blocker in front of `SpotLight`; restrained dust haze only | `assets/lighting/lt09_volumetric_slats.jpg` |
| `LT10` | **Nocturnal Moonlight Rim** | `10:1`, cold silver-blue (`7500K`) top-rear rim | Deep slate `#0B1220` ground + thin `#B8D4F0` edge contour line | Low-intensity cool `DirectionalLight` from rear-high, crushed matte midtones | `assets/lighting/lt10_moonlight_rim.jpg` |
| `LT11` | **Single-Accent Practical Glow** | `8:1`, neutral base + ONE motivated focal color source | Single crisp vermilion/cyan indicator line; never wash whole frame | Local practical emissive accent ONLY; keep global `BloomIntensity = 0.0` | `assets/lighting/lt11_single_accent_glow.jpg` |
| `LT12` | **Zero-Shadow Flat Print** | `1:1`, pure unshaded ink planes | Flat solid SVG/CSS fills with uniform black ink contour (`#10 Ukiyo-e`, `#84 Ligne Claire`) | Unlit / `ColorRamp (CONSTANT)` 1-band toon shader; zero cast shadow | `assets/lighting/lt12_flat_print.jpg` |

---

## 2. Mandatory Anti-Slop Lighting Gate

- **Ban Dual Neon Void Rims:** Never default to pitch-black void with generic cyan-left and purple-right rim lights unless explicitly cooking `#50 Cyberpunk` or `#87 Vector CRT`.
- **Ban Flat Ambient Wash in 3D:** Never leave default uniform HDRI/ambient light flooding all faces equally (`contrast < 2:1`) on dramatic scenes.
- **Lock Manual Exposure:** In Unreal Engine / Blender, disable Auto-Exposure (lock EV100) and keep `BloomIntensity = 0.0` by default.
- **One Clear Key Direction:** Every scene states one light origin; cast shadows, specular highlights, and offset rims must agree on that angle.
