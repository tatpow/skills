# Mode 1 — Simplified (Native PPTX + Pillow, `1.0×` Cost)

Use this mode when the user prefers speed, lowest token/limit cost (`1.0×`), zero browser dependency, and 100% native PowerPoint editability (every shape, chart, text box, and image is a native PowerPoint object).

## Why Standard Native PPTX Fails — And How Mode 1 Fixes It

Plain `PptxGenJS` / `python-pptx` calls produce ~40% visual fidelity because PowerPoint cannot natively clip photos to smooth rounded corners with gradient scrims, feather photo edges, cut out backgrounds, or draw clean vector icons without emoji distortion.

**Mode 1 fixes this with `scripts/prep_images_pillow.py` before calling `PptxGenJS`:**

| Visual need from Reference DNA | Pillow pre-processing (`scripts/prep_images_pillow.py`) |
| :--- | :--- |
| Rounded photo card fading smoothly into dark text zone | `scrim-card` (2× supersampled rounded alpha mask + smooth vertical dark gradient scrim) |
| Rounded-corner architectural / editorial photo | `rounded` (crisp anti-aliased transparent rounded PNG) |
| Feathered photo blending into parchment/dark slide | `feather-left` or `feather-radial` (smooth alpha ramp, no hard rectangle seam!) |
| Cutout portrait / object on solid white background | `cutout-white` (flood-fill alpha transparency + soft edge feathering + optional monochrome/silhouette) |
| Vintage editorial archival photo | `sepia` (grayscale + warm archival colorize) |
| Engineering millimeter graph-paper slide background | `grid-bg` (crisp 1920×1080 grid canvas) |

## Authoring Rules for Native PPTX (`PptxGenJS`)

1. **Canvas:** `pptx.layout = 'LAYOUT_WIDE'` (`13.3333" × 7.5"`).
2. **Real Images First:** Use the approved images from the Visual Asset Sourcing cascade (AI-generated, Wikimedia Commons vetted via `scripts/fetch_open_images.py`, or user-supplied). Process them through `scripts/prep_images_pillow.py` so every image sits cleanly with matching corners/scrims/cutouts.
3. **Icons:** Never rely on OS-colored Unicode emoji (`⚡`, `🔥`, `💡`). Use crisp single-color PNG icons or minimal vector shapes matching the palette.
4. **Inline Highlight Markers:** PowerPoint's native text `highlight` creates sharp boxy rectangles. Instead, place a native `roundRect` shape (with `line: { type: 'none' }`) cleanly behind the target phrase and verify spacing after rendering.
5. **Preventing Blind Text Overflows:**
   - Leave ≥15% vertical breathing room below headlines and ≥8% horizontal width buffer on text boxes.
   - Set explicit `margin: 0`, `lineSpacingMultiple` (`1.08–1.18` for titles, `1.32–1.45` for body), and `valign`.
   - Use system-installed Cyrillic fonts (`Segoe UI`, `Georgia`, `Calibri`, `PT Sans`) unless custom static TTF fonts are installed/embedded.
6. **Charts & Tables:** Prefer native `slide.addChart()` and `slide.addTable()` with matching accent colors, subtle gridlines (`#E2E8F0`), direct data labels (`showValue: true`), and zero chartjunk.
7. **Visual QA Loop:** Always render the `.pptx` to PNGs (via Microsoft PowerPoint COM on Windows or LibreOffice + `pdftoppm`) and inspect every slide for text collisions, alignment, and contrast before delivery.
