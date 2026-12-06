#!/usr/bin/env node
/**
 * Compile a Layered Component manifest (from render_layered_studio.py) or 4K PNG directory
 * into a clean .pptx with clickable/deletable images, multi-run editable text, z-index ordering,
 * and scrubbed document metadata.
 *
 * Usage:
 *   node pack_layered_pptx.js <manifest.json> <output.pptx>
 *   node pack_layered_pptx.js --pixel-exact <png_dir> <output.pptx>
 */
const path = require('path');
const fs = require('fs');
const PptxGenJS = require('pptxgenjs');

function rgbToHex(rgbStr, fallback = '181818') {
  if (!rgbStr || rgbStr.includes('rgba(0, 0, 0, 0)')) return fallback;
  const m = rgbStr.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/);
  if (!m) return fallback;
  return [1, 2, 3]
    .map((i) => parseInt(m[i], 10).toString(16).padStart(2, '0'))
    .join('')
    .toUpperCase();
}

function mapFont(cssFamily) {
  const f = (cssFamily || '').toLowerCase();
  if (f.includes('oswald') || f.includes('impact')) return 'Impact';
  if (f.includes('cormorant') || f.includes('serif') || f.includes('georgia')) return 'Georgia';
  if (f.includes('caveat') || f.includes('script')) return 'Segoe Script';
  if (f.includes('mono') || f.includes('consolas')) return 'Consolas';
  return 'Segoe UI';
}

function createCleanPptx() {
  const pptx = new PptxGenJS();
  pptx.layout = 'LAYOUT_WIDE'; // 13.3333 x 7.5 in
  // Scrub author/company/AI drafting properties per Present Simple hygiene rules
  pptx.author = '';
  pptx.company = '';
  pptx.subject = '';
  pptx.title = '';
  return pptx;
}

async function packPixelExact(pngDir, outFile) {
  const pptx = createCleanPptx();
  const files = fs.readdirSync(pngDir).filter((f) => f.toLowerCase().endsWith('.png')).sort();
  for (const f of files) {
    const s = pptx.addSlide();
    s.addImage({ path: path.join(pngDir, f), x: 0, y: 0, w: 13.3333, h: 7.5 });
  }
  await pptx.writeFile({ fileName: outFile });
  console.log(`[OK] Pixel-Exact 4K PPTX (${files.length} slides) -> ${outFile}`);
}

async function packLayered(manifestPath, outFile) {
  const pptx = createCleanPptx();
  const W = 13.3333;
  const H = 7.5;
  const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf-8'));

  for (const sl of manifest) {
    const s = pptx.addSlide();
    if (sl.bg_file && fs.existsSync(sl.bg_file)) {
      s.addImage({ path: sl.bg_file, x: 0, y: 0, w: W, h: H });
    }
    const sorted = [...(sl.items || [])].sort((a, b) => (a.z || 0) - (b.z || 0));

    for (const it of sorted) {
      if (it.kind === 'image' && it.file && fs.existsSync(it.file)) {
        s.addImage({
          path: it.file,
          x: it.x * W,
          y: it.y * H,
          w: it.w * W,
          h: it.h * H,
        });
      } else if (it.kind === 'text' && it.runs && it.runs.length) {
        const textRuns = [];
        for (const r of it.runs) {
          if (r.isBreak) {
            if (textRuns.length) textRuns[textRuns.length - 1].options.breakLine = true;
            continue;
          }
          const isHollow = r.strokeWidth > 0 && (r.color || '').includes('0)');
          const hex = isHollow
            ? rgbToHex(r.strokeColor, 'F0DA4C')
            : rgbToHex(r.color, '181818');
          textRuns.push({
            text: r.text,
            options: {
              fontFace: mapFont(r.fontFamily),
              fontSize: Math.max(9, +(r.fontSizePx * 0.5).toFixed(1)),
              bold: Boolean(r.bold),
              italic: Boolean(r.italic),
              color: hex,
            },
          });
        }
        if (!textRuns.length) continue;
        const bx = Math.max(0, it.x * W - 0.02);
        const by = Math.max(0, it.y * H - 0.02);
        const bw = Math.min(W - bx, it.w * W * 1.05 + 0.06);
        const bh = Math.max(0.24, it.h * H * 1.12);
        s.addText(textRuns, {
          x: bx,
          y: by,
          w: bw,
          h: bh,
          align: it.align || 'left',
          valign: it.valign || 'top',
          lineSpacingMultiple: it.lineSpacingMultiple || 1.25,
          margin: 0,
        });
      }
    }
  }
  await pptx.writeFile({ fileName: outFile });
  console.log(`[OK] Layered Component PPTX (${manifest.length} slides) -> ${outFile}`);
}

(async () => {
  const args = process.argv.slice(2);
  if (args[0] === '--pixel-exact' && args.length === 3) {
    await packPixelExact(args[1], args[2]);
  } else if (args.length === 2) {
    await packLayered(args[0], args[1]);
  } else {
    console.error('Usage: node pack_layered_pptx.js <manifest.json> <out.pptx> | --pixel-exact <png_dir> <out.pptx>');
    process.exit(1);
  }
})();
