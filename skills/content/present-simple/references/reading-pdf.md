# Companion Reading PDF Rules

Create a separate PDF (`<topic> читать.pdf`) with clean, selectable text designed to be read aloud while presenting `<topic>.pptx`.

## Structure

1. **Slide-by-Slide Reading Sections (in exact presentation order):**
   - Identify every section by slide number and title (e.g., `Slide 3 · How a heat pump works` or `Слайд 3 · Как работает тепловой насос`).
   - Explain what the slide's visuals, charts, or diagrams show; for a text-only slide, expand clearly on its main point.
   - Include only facts and details supported by the slide or approved sources.
   - **Strict per-slide limits (excluding heading, counted after final editing):**
     - Maximum **5 sentences** and **80 words** per slide section.
     - Target deck average: approximately **4.6 sentences** and **65.3 words** per section.
     - Most sections should fall within **51–80 words** (flexible character guide: **505–575 characters** including spaces and punctuation).

2. **Questions & Answers (after all slide sections):**
   - Default to **5 questions** with concise answers supported by approved sources.
   - Approximately **80% (4 of 5)** should be **indirect** — connecting the topic to adjacent causes, consequences, trade-offs, or real-world applications rather than merely repeating a single bullet from the slides.

3. **Sources & Visual Credits (at the end of the PDF):**
   - List every factual source actually used (with clickable URLs).
   - Include required attributions/licenses for all externally sourced visuals (e.g., from `credits.json` produced by `scripts/fetch_open_images.py` or user-provided credits).

## Editing & Humanizing

- Apply [Blader's Humanizer](https://github.com/blader/humanizer) if installed (`npx skills add blader/humanizer` for a separately authorized install).
- If unavailable, edit manually for natural spoken cadence: remove robotic transitions, filler, inflated claims, and stiff written boilerplate while preserving every fact and technical term.
- Render the PDF pages and visually verify selectable text, clean page breaks, readable Cyrillic/Latin typography, and exact order match with `<topic>.pptx`.
