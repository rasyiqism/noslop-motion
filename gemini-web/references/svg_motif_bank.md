# Procedural SVG Motif & Symbol Bank

Never import thin generic icon libraries (Lucide/Feather) or draw wobbly hand-guessed SVG paths. Use these crisp, scalable, geometric motifs styled with your active palette's `ink` and `accent`.

---

## 1. Print Registration Mark (`+` in Circle)
Great for `#39 Swiss`, `#44 Risograph`, `#60 Print-in-Motion`, `#65 Blueprint`:
```svg
<svg width="44" height="44" viewBox="0 0 44 44">
  <circle cx="22" cy="22" r="12" fill="none" stroke="currentColor" stroke-width="2"/>
  <line x1="22" y1="2" x2="22" y2="42" stroke="currentColor" stroke-width="2"/>
  <line x1="2" y1="22" x2="42" y2="22" stroke="currentColor" stroke-width="2"/>
</svg>
```

## 2. Brutalist Thick Arrow
Great for `#58 Neo-Brutalism`, `#29 Constructivism`, `#65 Blueprint`:
```svg
<svg width="72" height="72" viewBox="0 0 72 72">
  <path d="M12 36 H56 M38 18 L56 36 L38 54" fill="none" stroke="currentColor" stroke-width="8" stroke-linecap="square" stroke-linejoin="miter"/>
</svg>
```

## 3. 12-Point Acid / Editorial Starburst
Great for `#58 Neo-Brutalism / Acid`, `#40 Pop Art`, `#46 Memphis`:
```svg
<svg width="160" height="160" viewBox="0 0 160 160">
  <polygon points="80,4 94,48 136,24 112,66 156,80 112,94 136,136 94,112 80,156 66,112 24,136 48,94 4,80 48,66 24,24 66,48" fill="currentColor" stroke="#0A0A0A" stroke-width="4"/>
</svg>
```

## 4. Pixel Retro Mouse Cursor
Great for `#49 Retro OS`, `#58 Neo-Brutalism / Acid`:
```svg
<svg width="48" height="48" viewBox="0 0 32 32">
  <polygon points="4,2 4,26 11,20 16,30 20,28 15,18 24,18" fill="#FFFFFF" stroke="#0A0A0A" stroke-width="2.6" stroke-linejoin="miter"/>
</svg>
```

## 5. Constructivist Mechanical Gear (Rotate at 12fps)
Great for `#29 Constructivism`, `#27 Futurism`, `#32 Bauhaus`:
```svg
<svg width="220" height="220" viewBox="-110 -110 220 220">
  <circle r="84" fill="none" stroke="currentColor" stroke-width="22" stroke-dasharray="28 16"/>
  <circle r="52" fill="none" stroke="#D92B20" stroke-width="10"/>
  <circle r="20" fill="currentColor"/>
</svg>
```

## 6. Technical Barcode / Index Strip (CSS)
Great for `#65 Blueprint`, `#58 Neo-Brutalism / Acid`, `#60 Print-in-Motion`:
```css
.barcode-strip {
  width: 140px;
  height: 36px;
  background: repeating-linear-gradient(
    to right,
    #111 0px, #111 3px, transparent 3px, transparent 6px,
    #111 6px, #111 11px, transparent 11px, transparent 14px,
    #111 14px, #111 16px, transparent 16px, transparent 21px
  );
}
```

## 7. Reusable SVG `<defs>` Patterns (Halftone & 1-Bit Dither)
```svg
<defs>
  <pattern id="halftoneDots" width="10" height="10" patternUnits="userSpaceOnUse">
    <circle cx="5" cy="5" r="2.2" fill="#0A0A0A"/>
  </pattern>
  <pattern id="dither1bit" width="6" height="6" patternUnits="userSpaceOnUse">
    <rect width="3" height="3" fill="#0A0A0A"/>
    <rect x="3" y="3" width="3" height="3" fill="#0A0A0A"/>
  </pattern>
</defs>
```
