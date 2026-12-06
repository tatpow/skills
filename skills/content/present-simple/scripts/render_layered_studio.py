#!/usr/bin/env python3
"""
Mode 2 (Studio) Playwright 4K Renderer, Layered Component Extractor & WCAG Pixel-Contrast QA Linter.

Features:
- Auto-detects Chrome/Edge/Chromium cross-platform (Windows/macOS/Linux) or Playwright bundled Chromium
- Renders crisp 2x (3840x2160) slide previews for Visual Demo & Diff Polish
- Decomposes slides into clickable/deletable PowerPoint layers:
    * Layer 0: clean background + cards + small UI chrome (preserving vertical-rl labels)
    * Image layers ([data-pptx="image"]): individual transparent PNGs with z-index
    * Text layers ([data-pptx="text"]): exact padding-subtracted rects, multi-color runs,
      automatic block-child line breaks (<small>/<p>/<div>), and CSS lineSpacingMultiple
- Runs Zero-LLM Pillow WCAG Pixel-Contrast QA Linter (flags CR < 4.5 / 3.0 as LOW_CONTRAST_P0)

Usage:
  python render_layered_studio.py deck.html --out ./renders --name deck
  python render_layered_studio.py demo.html --out ./renders --name demo --preview-only
"""
import argparse
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright


def find_browser() -> str | None:
    for c in [
        shutil.which("chromium"),
        shutil.which("google-chrome"),
        shutil.which("chrome"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
    ]:
        if c and Path(c).exists():
            return str(c)
    return None


def parse_rgb(css_color: str) -> tuple[int, int, int]:
    m = re.search(r"rgba?\((\d+),\s*(\d+),\s*(\d+)", css_color or "")
    return tuple(int(m.group(i)) for i in (1, 2, 3)) if m else (20, 20, 20)


def rel_lum(rgb: tuple[int, int, int]) -> float:
    def ch(v: int) -> float:
        s = v / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(rgb[0]) + 0.7152 * ch(rgb[1]) + 0.0722 * ch(rgb[2])


def contrast_ratio(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> float:
    l1, l2 = rel_lum(c1), rel_lum(c2)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def check_pixel_contrast(bg_plate_path: Path, items: list) -> list:
    im = Image.open(bg_plate_path).convert("RGB")
    iw, ih = im.size
    issues = []
    for it in items:
        if it["kind"] != "text" or not it.get("runs"):
            continue
        x0 = max(0, min(iw - 1, int(it["x"] * iw)))
        y0 = max(0, min(ih - 1, int(it["y"] * ih)))
        x1 = max(x0 + 1, min(iw - 1, int((it["x"] + it["w"]) * iw)))
        y1 = max(y0 + 1, min(ih - 1, int((it["y"] + it["h"]) * ih)))
        pts = [
            (x0 + (x1 - x0) // 4, y0 + (y1 - y0) // 2),
            (x0 + (x1 - x0) // 2, y0 + (y1 - y0) // 2),
            (x0 + 3 * (x1 - x0) // 4, y0 + (y1 - y0) // 2),
        ]
        samples = [im.getpixel(pt) for pt in pts]
        avg_bg = tuple(sum(s[k] for s in samples) // len(samples) for k in range(3))
        first = next((r for r in it["runs"] if not r.get("isBreak") and r.get("text", "").strip()), None)
        if not first:
            continue
        fg = parse_rgb(first["color"])
        cr = contrast_ratio(fg, avg_bg)
        min_req = 3.0 if first.get("fontSizePx", 20) >= 36 else 4.5
        if cr < min_req:
            issues.append(
                {
                    "type": "LOW_CONTRAST_P0",
                    "text": first["text"][:40],
                    "fg": fg,
                    "bg": avg_bg,
                    "contrast": round(cr, 2),
                    "required": min_req,
                }
            )
    return issues


def render_deck(html_path: Path, out_dir: Path, name: str, extract_layers: bool = True):
    t0 = time.time()
    full_dir = out_dir / name
    full_dir.mkdir(parents=True, exist_ok=True)
    layer_dir = out_dir / f"{name}_layers"
    if extract_layers:
        layer_dir.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        launch_args = {"headless": True}
        browser_bin = find_browser()
        if browser_bin:
            launch_args["executable_path"] = browser_bin
        browser = p.chromium.launch(**launch_args)
        page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=2)
        page.goto(html_path.resolve().as_uri(), wait_until="networkidle")
        page.evaluate("() => document.fonts.ready")

        slides = page.locator(".slide")
        count = slides.count()
        manifest = []
        all_qa = []

        for i in range(count):
            sl = slides.nth(i)
            sn = f"{i+1:02d}"
            sl.screenshot(path=str(full_dir / f"slide_{sn}.png"))

            meta = sl.evaluate("""(el) => {
                const sRect = el.getBoundingClientRect();
                const issues = [];
                const items = [];
                const BLOCK_DISPLAYS = new Set(['block', 'flex', 'grid', 'list-item', 'table']);

                el.querySelectorAll('[data-pptx="text"]').forEach((node) => {
                    const cs = getComputedStyle(node);
                    if (cs.writingMode && cs.writingMode.includes('vertical')) return;

                    const r = node.getBoundingClientRect();
                    const pL = parseFloat(cs.paddingLeft) || 0;
                    const pR = parseFloat(cs.paddingRight) || 0;
                    const pT = parseFloat(cs.paddingTop) || 0;
                    const pB = parseFloat(cs.paddingBottom) || 0;
                    const ix = r.left + pL, iy = r.top + pT;
                    const iw = Math.max(4, r.width - pL - pR);
                    const ih = Math.max(4, r.height - pT - pB);

                    if (r.right > sRect.right + 6 || r.bottom > sRect.bottom + 6) {
                        issues.push({type: 'TEXT_OOB_P0', text: node.innerText.slice(0, 40)});
                    }

                    const fontSizePx = parseFloat(cs.fontSize) || 20;
                    const lhRaw = parseFloat(cs.lineHeight);
                    const lineSpacingMultiple = (!isNaN(lhRaw) && fontSizePx > 0)
                        ? +(lhRaw / fontSizePx).toFixed(2) : 1.25;

                    const runs = [];
                    let hasContent = false;
                    const walk = (cur) => {
                        for (const ch of cur.childNodes) {
                            if (ch.nodeType === 3) {
                                const val = ch.nodeValue.replace(/\\s+/g, ' ');
                                if (val.trim().length > 0 || (hasContent && val === ' ')) {
                                    const pcs = getComputedStyle(cur);
                                    runs.push({
                                        text: val,
                                        color: pcs.color,
                                        strokeColor: pcs.webkitTextStrokeColor,
                                        strokeWidth: parseFloat(pcs.webkitTextStrokeWidth) || 0,
                                        bold: (parseInt(pcs.fontWeight, 10) || 400) >= 600,
                                        italic: pcs.fontStyle === 'italic',
                                        fontSizePx: parseFloat(pcs.fontSize) || fontSizePx,
                                        fontFamily: pcs.fontFamily
                                    });
                                    if (val.trim().length > 0) hasContent = true;
                                }
                            } else if (ch.nodeType === 1) {
                                if (ch.tagName === 'BR') {
                                    runs.push({text: '\\n', isBreak: true});
                                } else {
                                    const ccs = getComputedStyle(ch);
                                    if (BLOCK_DISPLAYS.has(ccs.display) && hasContent) {
                                        runs.push({text: '\\n', isBreak: true});
                                    }
                                    walk(ch);
                                }
                            }
                        }
                    };
                    walk(node);
                    if (runs.length && !runs[0].isBreak) runs[0].text = runs[0].text.replace(/^\\s+/, '');
                    if (runs.length && !runs[runs.length-1].isBreak) runs[runs.length-1].text = runs[runs.length-1].text.replace(/\\s+$/, '');

                    const isFlexCenterY = (cs.display.includes('flex') && cs.alignItems === 'center');
                    const align = (cs.textAlign === 'center' || (cs.display.includes('flex') && cs.justifyContent === 'center'))
                        ? 'center' : (cs.textAlign === 'right' ? 'right' : 'left');

                    items.push({
                        kind: 'text',
                        z: parseInt(node.getAttribute('data-z') || '2', 10),
                        x: (ix - sRect.left) / sRect.width,
                        y: (iy - sRect.top) / sRect.height,
                        w: iw / sRect.width,
                        h: ih / sRect.height,
                        align,
                        valign: isFlexCenterY ? 'middle' : 'top',
                        lineSpacingMultiple,
                        runs: runs.filter(rn => rn.isBreak || rn.text.length > 0)
                    });
                });

                el.querySelectorAll('[data-pptx="image"]').forEach((node, idx) => {
                    const r = node.getBoundingClientRect();
                    const cl = Math.max(sRect.left, r.left), ct = Math.max(sRect.top, r.top);
                    const cr = Math.min(sRect.right, r.right), cb = Math.min(sRect.bottom, r.bottom);
                    items.push({
                        kind: 'image',
                        imgIdx: idx,
                        z: parseInt(node.getAttribute('data-z') || '2', 10),
                        x: (cl - sRect.left) / sRect.width,
                        y: (ct - sRect.top) / sRect.height,
                        w: Math.max(1, cr - cl) / sRect.width,
                        h: Math.max(1, cb - ct) / sRect.height,
                        clipX: cl - sRect.left,
                        clipY: ct - sRect.top,
                        clipW: Math.max(1, cr - cl),
                        clipH: Math.max(1, cb - ct)
                    });
                });
                return {issues, items};
            }""")

            slide_record = {"slide": i + 1, "items": meta["items"]}

            if extract_layers:
                img_loc = sl.locator('[data-pptx="image"]')
                for im_i in range(img_loc.count()):
                    sl.evaluate("""(root, keepIdx) => {
                        document.documentElement.dataset.origBg = document.documentElement.style.background;
                        document.body.dataset.origBg = document.body.style.background;
                        document.documentElement.style.setProperty('background', 'transparent', 'important');
                        document.body.style.setProperty('background', 'transparent', 'important');
                        root.dataset.origBg = root.style.background;
                        root.style.setProperty('background', 'transparent', 'important');
                        root.style.setProperty('background-image', 'none', 'important');
                        const target = root.querySelectorAll('[data-pptx="image"]')[keepIdx];
                        root.querySelectorAll('*').forEach(n => {
                            n.dataset.origVis2 = n.style.visibility;
                            if (n === target || target.contains(n)) n.style.setProperty('visibility', 'visible', 'important');
                            else if (!n.contains(target)) n.style.setProperty('visibility', 'hidden', 'important');
                        });
                    }""", im_i)
                    item = next(x for x in meta["items"] if x["kind"] == "image" and x["imgIdx"] == im_i)
                    sbox = sl.bounding_box()
                    out_img = layer_dir / f"s{sn}_img_{im_i}.png"
                    page.screenshot(
                        path=str(out_img),
                        omit_background=True,
                        clip={
                            "x": sbox["x"] + item["clipX"],
                            "y": sbox["y"] + item["clipY"],
                            "width": item["clipW"],
                            "height": item["clipH"],
                        },
                    )
                    item["file"] = str(out_img)
                    sl.evaluate("""(root) => {
                        document.documentElement.style.background = document.documentElement.dataset.origBg || '';
                        document.body.style.background = document.body.dataset.origBg || '';
                        root.style.background = root.dataset.origBg || '';
                        root.style.removeProperty('background-image');
                        root.querySelectorAll('*').forEach(n => { n.style.visibility = n.dataset.origVis2 || ''; });
                    }""")

                sl.evaluate("""(root) => {
                    root.querySelectorAll('[data-pptx="image"]').forEach(n => {
                        n.dataset.origOp = n.style.opacity;
                        n.style.setProperty('opacity', '0', 'important');
                    });
                    root.querySelectorAll('[data-pptx="text"]').forEach(n => {
                        const cs = getComputedStyle(n);
                        if (cs.writingMode && cs.writingMode.includes('vertical')) return;
                        n.style.setProperty('color', 'transparent', 'important');
                        n.style.setProperty('-webkit-text-fill-color', 'transparent', 'important');
                        n.style.setProperty('-webkit-text-stroke-color', 'transparent', 'important');
                        n.querySelectorAll('*').forEach(c => {
                            c.style.setProperty('color', 'transparent', 'important');
                            c.style.setProperty('-webkit-text-fill-color', 'transparent', 'important');
                        });
                    });
                }""")
                bg_path = layer_dir / f"s{sn}_bg.png"
                sl.screenshot(path=str(bg_path))
                slide_record["bg_file"] = str(bg_path)
                sl.evaluate("""(root) => {
                    root.querySelectorAll('[data-pptx="image"]').forEach(n => { n.style.opacity = n.dataset.origOp || ''; });
                    root.querySelectorAll('[data-pptx="text"]').forEach(n => {
                        n.style.removeProperty('color');
                        n.style.removeProperty('-webkit-text-fill-color');
                        n.style.removeProperty('-webkit-text-stroke-color');
                        n.querySelectorAll('*').forEach(c => {
                            c.style.removeProperty('color');
                            c.style.removeProperty('-webkit-text-fill-color');
                        });
                    });
                }""")

                c_issues = check_pixel_contrast(bg_path, meta["items"])
                slide_issues = meta["issues"] + c_issues
            else:
                slide_issues = meta["issues"]

            if slide_issues:
                all_qa.append({"slide": i + 1, "issues": slide_issues})
            manifest.append(slide_record)

        browser.close()

    if extract_layers:
        mpath = out_dir / f"{name}_manifest.json"
        mpath.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    p0_count = sum(len(x["issues"]) for x in all_qa)
    print(f"[{name}] Rendered {count} slides in {time.time() - t0:.2f}s | QA P0 issues: {p0_count}")
    if all_qa:
        print(json.dumps(all_qa, ensure_ascii=False, indent=2))
        sys.exit(2)


def main():
    ap = argparse.ArgumentParser(description="Render Studio HTML deck and extract Layered PPTX components.")
    ap.add_argument("html", help="Path to HTML slide deck")
    ap.add_argument("--out", default="./renders", help="Output directory")
    ap.add_argument("--name", default="deck", help="Prefix name for outputs and manifest")
    ap.add_argument("--preview-only", action="store_true", help="Skip layered extraction (fast demo preview)")
    args = ap.parse_args()
    render_deck(Path(args.html), Path(args.out), args.name, extract_layers=not args.preview_only)


if __name__ == "__main__":
    main()
