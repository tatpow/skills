# Reference DNA Extraction & Visual Fidelity Rules

When a user provides Pinterest screenshots, slide decks, or posters as visual references, never settle for a loose "similar vibe". Extract exact visual grammar in two passes.

## Pass 1 — Deterministic Color & Polarity Extraction (Python/Pillow)

VLMs hallucinate exact HEX codes and miss small high-chroma accents (<5% of pixels). Always run:

```bash
python scripts/extract_reference_dna.py "<path/to/reference.jpg>"
```

Record from its JSON output:
- `bg_canvas` (dominant neutral canvas — check whether it is pure `#FFFFFF`, cool gray `#EFEFF2`, pale ice-blue `#EAF3FD`, warm cream `#EDE8E0`, or dark `#050608` / `#04153E`)
- `bg_surface` (card/panel tint)
- `text_primary` and `text_muted`
- `accents[]` (high-saturation HSV `S > 0.40` pass — catches acid lime, royal blue, cobalt, terracotta, crimson, violet, hot pink even at 1–3% area)
- `polarity` (`light`, `dark`, or `alternating` — many modern decks alternate light and pitch-black slides)

## Pass 2 — VLM Micro-Anatomy Checklist

Inspect the reference image and lock down every concrete trait before writing code:

1. **Typography Character & Cyrillic Pairing:**
   - Classify display & body families (geometric sans, condensed uppercase, high-contrast serif, calligraphic script accent, monospace).
   - Pick commercial-safe SIL OFL fonts with full Cyrillic coverage (`U+0400–U+04FF`):
     - Geometric Modern / Bento / Tech: `Manrope`, `Onest`, `Golos Text`
     - Condensed Poster / Constructivist / Swiss Science: `Oswald`
     - Classic Editorial / Vintage: `Cormorant Garamond`, `Source Serif 4`, `PT Serif`
     - Script Accent (sparingly, only if in reference): `Caveat`, `Marck Script`
     - System-parity fallback for editable PowerPoint without embedded TTF: `Segoe UI` (sans), `Georgia` (serif), `Impact` (condensed), `Segoe Script` (script).
2. **Header & Navigation Chrome:**
   - Top-left pill eyebrow + top-right breadcrumb? Thin top hairline with central V-notch? Persistent dark left sidebar with icons and active white tab? Right-edge vertical sidebar pill? Top-right black `Page 02` pill?
   - **Never silently drop recurring chrome** (e.g., sidebar icons, dot matrices, page pills, corner `+` / `↗` buttons).
3. **Inline Text Effects & Highlights:**
   - Rounded highlighter `<mark>` behind key headline words (lime, lavender, neon yellow)? Two-tone split headlines (black + blue, yellow + crimson)? Hollow outline numbers (`01/02/03`)?
4. **Photo & Visual Treatment:**
   - Rounded cards with bottom dark gradient scrim? Opaque rounded photos sitting *above* angled colored plates? Transparent subject cutout overlapping a giant headline (`z-index` layering)? High-contrast monochrome B&W mixed with bright KPI tiles? Vintage sepia collage?
   - **Strict SVG Rule:** Inline SVG is allowed **only for small UI icons (16–48 px), thin dividers/arrows, subtle geometric chrome (dot matrices, `+ + +` grids), and crisp data charts**. Never draw cheap SVG characters, atoms, or hero illustrations as substitutes for real photography/art.
5. **Layout Proportions:**
   - Estimate column split percentages (e.g., `32% / 68%`, `20% sidebar / 80% stage`, `4×2 bento grid`) and whitespace density so the slide does not develop awkward empty vertical holes.

## Reference Wins vs Anti-AI-Slop

- **With a user reference:** `Reference DNA > Anti-AI-Slop`. Keep pills, highlights, `01/02/03` steppers, cards, gradients, or rounded corners whenever the reference actually uses them. Only ban accidental clutter *absent* from the reference.
- **Without a user reference:** Apply clean Anti-AI-Slop defaults (no arbitrary purple gradients, no decorative underlines under every title, no emoji bullets, no repetitive 3-column card grids on consecutive slides, generous 30–40% negative space, WCAG AA/AAA contrast).
