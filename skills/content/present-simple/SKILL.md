---
name: present-simple
description: Create a reference-faithful PowerPoint deck (Simplified Native or Studio Web-First Layered PPTX) and a companion read-aloud PDF with upfront approval of mode, sources, and visuals.
---

# Present Simple

Slides for the room. A script for the speaker.

Build an introductory PowerPoint presentation (`<topic>.pptx`) that faithfully matches the user's visual reference (or a chosen design system) alongside a companion read-aloud script (`<topic> читать.pdf`).

Always ask the user for explicit approval before major commitments (build mode, visual sourcing/spending tokens, visual demo lock, and final sources).

---

## 0. Capability Check (Run First)

Before asking the user anything, silently inspect what this environment and agent can do:
1. Run `python scripts/check_env.py` to detect `node`, `pptxgenjs`, `python`, `Pillow`, `playwright`, `chrome/chromium`, `soffice` (LibreOffice), and `PowerPoint`.
2. Check your own agent tools: can you **generate images**? Can you **search the web / fetch URLs**?

Only offer options to the user that you can actually execute cleanly.

---

## 1. Brief, Mode Choice & Visual Sourcing Gate

Collect or propose defaults for: **topic** (ask if missing), **audience** (default: general), **language** (default: request language), **slide count** / speaking time, and any **visual reference** (Pinterest screenshots, slides, or written brief).

In a single clear approval message, ask the user to confirm:

1. **Build Mode** (choose layout & rendering engine — both modes use real images):
   - **Simplified Mode (`1.0×` token/limit baseline)** — Native editable PowerPoint (`PptxGenJS` + `Pillow` image masking/scrims/feathering/cutouts). No browser required; ~78–86% reference fidelity; 100% native PowerPoint objects. See [references/mode-simplified.md](references/mode-simplified.md).
   - **Studio Mode (`~1.4×–1.7×` average, up to `~2.2×` on complex multi-effect styles)** — Web-first `1920×1080` HTML/CSS + **Visual Demo Gate (2–3 key slides)** + Visual Diff Polish → **Layered Component PPTX** (every text block and photo/cutout is independently clickable & deletable in PowerPoint with `z-index` depth; Pixel-Exact 4K PPTX also available if 100% web-font lock is preferred). Requires Playwright + Chrome/Chromium. See [references/mode-studio.md](references/mode-studio.md).

2. **Visual Asset Sourcing** (strict rule: **inline SVG is ONLY for small UI icons 16–48 px, thin lines/dividers, and clean data charts — never cheap SVG illustrations in place of real imagery**):
   - If you have an **image generator**, offer AI image generation and **explicitly ask whether the user is willing to spend tokens/quota on it**.
   - If you have **no image generator** (or the user declines), ask permission to **search and visually vet real open-license images** (`scripts/fetch_open_images.py` via Wikimedia Commons Featured/Quality Pictures, recording licenses/credits for the Reading PDF).
   - If neither is available (or the user prefers their own media), propose building the **outline + visual demo with labeled slots first**, then giving the user an exact list of needed images (subject, aspect ratio, mood/background) so they can drop files or links.

3. **Candidate Sources & Outline**:
   - Present factual sources (links, intended use) and proposed slide count/structure. Wait for explicit approval before drafting or building final files. Use only approved materials; ask approval for additions or replacements.

---

## 2. Reference DNA Extraction

When the user supplies one or more visual references (e.g., Pinterest screenshots), read [references/reference-dna.md](references/reference-dna.md) and run the two-pass extraction:
1. **Pass 1 (Deterministic):** Run `python scripts/extract_reference_dna.py <image_path>` to extract exact HEX colors (including high-saturation `<5%` accents via HSV filter), light/dark polarity, and surface tones.
2. **Pass 2 (VLM Micro-Anatomy):** Map typography character, exact grid proportions, card/pill/highlight/divider geometry, photo framing/cutouts, and recurring motifs.

**Rule:** `Reference DNA > Anti-AI-Slop`. Never remove pills, highlight markers, `01/02/03` steppers, cards, or gradients that are part of the user's reference. Apply Anti-AI-Slop defaults only when no reference is supplied.

---

## 3. Visual Demo Gate (Mandatory in Studio, Optional in Simplified)

Before building the entire deck in **Studio Mode**:
1. Build **2–3 representative archetype slides** (e.g., Cover + Content/Visual + Data/KPI) using the extracted Reference DNA.
2. Render them with `python scripts/render_layered_studio.py`, fix any DOM overflow or `LOW_CONTRAST_P0` issues, and visually compare the renders side-by-side with the user's reference (1 targeted **Visual Diff Polish** pass).
3. Present the demo renders to the user (and, if waiting on user-supplied images, list exact image slots needed). Proceed to the full deck only after visual approval.

---

## 4. Build the PowerPoint Deck

Follow the selected mode guide:
- **Simplified Mode:** [references/mode-simplified.md](references/mode-simplified.md) (`scripts/prep_images_pillow.py` + `PptxGenJS`).
- **Studio Mode:** [references/mode-studio.md](references/mode-studio.md) (`assets/studio_icons.js` + `scripts/render_layered_studio.py` + `scripts/pack_layered_pptx.js`).

If Anthropic's upstream `pptx` / `pdf` skills are installed locally, apply their OOXML/PDF hygiene rules where they do not conflict with the reference fidelity rules here.

**PowerPoint hygiene (both modes):**
- Give each content slide one clear main idea and short, readable text.
- Keep citations and source lists out of the slides (put them in the Reading PDF).
- Remove speaker notes, comments, fabricated quotes, and decorative pull quotes.
- Clear file properties (`author`, `lastModifiedBy`, `company`, `subject`, AI tool traces) while preserving valid OOXML package structure.

---

## 5. Build the Companion Reading PDF

Read [references/reading-pdf.md](references/reading-pdf.md) and generate `<topic> читать.pdf` with selectable text:
- One reading section per slide in presentation order (`Slide N · Title`), max **5 sentences** and **80 words** per section (target average **~4.6 sentences**, **~65.3 words**, typical **51–80 words**).
- End with **5 questions and answers** grounded in approved sources (~80% indirect — connecting causes, consequences, or applications), followed by the **sources actually used** and **required visual credits**.
- Apply Blader's Humanizer (`npx skills add blader/humanizer`) if available; otherwise edit manually so the script sounds natural when read aloud.

---

## 6. Final Verification & Delivery

1. **Render and visually inspect the ACTUAL final `.pptx` and `.pdf`** (via Microsoft PowerPoint or LibreOffice → PNG, not only browser previews!).
2. Verify:
   - Both files open cleanly; zero clipping, zero text-over-icon overlaps, zero unreadable low-contrast text, zero semi-transparent color bleed over photos;
   - All images/text are clickable and editable as expected for the chosen mode;
   - PDF sections match slide order and word/sentence limits, followed by Q&A and sources/credits;
   - `.pptx` has no speaker notes, comments, source list, or unwanted metadata.
3. Deliver `<topic>.pptx` and `<topic> читать.pdf` using consistent capitalization across both filenames (preserving standard spelling of proper names and acronyms). Disclose any tooling fallback clearly.
