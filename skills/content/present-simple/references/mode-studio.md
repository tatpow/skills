# Mode 2 — Studio (Web-First HTML/CSS → Layered Component PPTX)

Use this mode when the user wants **~90–95% visual fidelity** to complex Pinterest references (bento grids, layered text-behind-cutouts, glassmorphism, rich gradients, serif+script typography, sidebar navigation, organic shapes) while still keeping **text and images clickable and deletable in PowerPoint**.

**Benchmarked Overhead vs Mode 1:** `~1.4×–1.7×` tokens/turns on average (up to `~2.2×` on complex multi-effect light+dark decks with 2 polish passes). Keep code compact by loading `assets/studio_icons.js` for small UI icons (0 LLM output tokens for icon paths).

---

## Step 1 — Mandatory Visual Demo Gate (2–3 Archetype Slides)

1. Build a standalone HTML deck containing **2–3 representative slides** (Cover + Main Content/Visual + Data/KPI or Timeline) at exact `1920×1080` (`overflow: hidden`) per `.slide`.
2. Tag interactive PowerPoint layers cleanly in HTML:
   - `data-pptx="text" data-z="<N>"` on **atomic text leaves only** (never wrap a sibling icon/logo mark inside `data-pptx="text"`, or text will overlap the icon in PowerPoint!).
   - `data-pptx="image" data-z="<N>"` on every independently clickable/deletable photo, card-photo, or transparent cutout.
   - `z-index` / `data-z` preserves overlap order in PowerPoint (e.g., giant title `data-z="1"` behind a transparent portrait cutout `data-z="2"`).
3. Run the renderer + automated QA linter:
   ```bash
   python scripts/render_layered_studio.py demo.html:demo
   ```
4. Fix every reported `TEXT_OOB_P0` (overflow) and `LOW_CONTRAST_P0` (actual pixel contrast `CR < 4.5` behind any text box).
5. **Visual Diff Polish Pass:** Compare the rendered demo PNGs side-by-side against the user's reference (proportions, density, typography scale, micro-details). Polish once, then show the demo to the user for approval before generating the remaining slides.

---

## Step 2 — Critical Engineering Rules (Preventing Layered PPTX Bugs)

1. **Font & Line-Height Parity (for Layered Editable PPTX):**
   - When targeting **Layered Editable PPTX**, use fonts available in the target PowerPoint environment (e.g., `Segoe UI`, `Georgia`, `Impact` — or embed the static `.ttf` used in CSS) so text widths and pill highlights match 1:1 between Chrome and PowerPoint with **zero awkward empty gaps or highlight overhang**.
   - If the reference depends on an exotic display/script webfont that cannot be embedded and the user prioritizes 100% pixel-identical typography over editing text in PowerPoint, offer **Pixel-Exact 4K PPTX** (`node scripts/pack_layered_pptx.js --pixel-exact`).
2. **Opaque Photo Framing Above Back Accent Plates:**
   - If decorative colored rectangles/blobs sit behind a photo (e.g., `z-index: 1`), the photo container (`z-index: 2`) MUST be **100% opaque** (rounded frame or solid cutout silhouette) — never put bright shapes behind a semi-transparent feathered gradient mask where they bleed through on top of the image.
3. **Block Children & Vertical Chrome:**
   - `scripts/render_layered_studio.py` automatically inserts PowerPoint line breaks before block-level child tags (`<small>`, `<div>`, `<p>`) and keeps decorative `writing-mode: vertical-rl` labels crisp on Layer 0 instead of erasing them.
   - Even better: give distinct elements (like a formula and its caption) their own separate `data-pptx="text"` containers so each is cleanly positioned and independently editable.
4. **Small SVG Icons Only:**
   - Use `<i data-icon="arrow-right" data-size="22"></i>` via `assets/studio_icons.js` for crisp 16–48 px UI icons. Never draw cheap full-slide SVG illustrations in place of real imagery.
5. **CSS Grid Safety:**
   - Always set `min-height: 0` on flex/grid containers and `minmax(0, 1fr)` on fixed-height slide grid rows so high-res `<img>` tags never push bottom rows outside `1080px`.

---

## Step 3 — Pack & Verify the ACTUAL PowerPoint Output

1. Pack the Layered Component PPTX (default) or Pixel-Exact PPTX:
   ```bash
   node scripts/pack_layered_pptx.js renders/deck_manifest.json "<topic>.pptx"
   ```
   *(Or `--pixel-exact renders/deck "<topic>.pptx"` for 4K flat slides.)*
2. **Mandatory Final PPTX Inspection:** Render `<topic>.pptx` through Microsoft PowerPoint or LibreOffice to PNGs and visually inspect the **actual PowerPoint render** (never trust only the Chrome preview!). Fix any text wrap, alignment, or layer ordering defect before delivery.
