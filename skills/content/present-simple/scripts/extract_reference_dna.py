#!/usr/bin/env python3
"""
Pass-1 Deterministic Reference DNA Extractor.
Separates dominant lights/darks from small high-saturation accents (HSV S > 0.40)
so <5% brand highlights (lime, cobalt, terracotta, neon, lavender) are never lost.

Usage:
  python extract_reference_dna.py ref1.jpg [ref2.png ...]
"""
import colorsys
import json
import sys
from pathlib import Path
from PIL import Image


def analyze_image(path: Path) -> dict:
    im = Image.open(path).convert("RGB")
    w, h = im.size
    thumb = im.resize((260, max(1, int(260 * h / w))))
    pixels = (
        list(thumb.get_flattened_data())
        if hasattr(thumb, "get_flattened_data")
        else list(thumb.getdata())
    )
    total = len(pixels)

    accents, pastels, darks, lights = {}, {}, {}, {}
    dark_px = 0
    light_px = 0

    for r, g, b in pixels:
        _, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
        key = (r // 8 * 8, g // 8 * 8, b // 8 * 8)
        if v < 0.25:
            dark_px += 1
        elif v > 0.80:
            light_px += 1

        if s > 0.40 and v > 0.32:
            accents[key] = accents.get(key, 0) + 1
        elif 0.10 < s <= 0.40 and v > 0.76:
            pastels[key] = pastels.get(key, 0) + 1
        elif v < 0.24:
            darks[key] = darks.get(key, 0) + 1
        elif v > 0.86 and s <= 0.12:
            lights[key] = lights.get(key, 0) + 1

    def top_hex(bucket: dict, n: int):
        ranked = sorted(bucket.items(), key=lambda kv: -kv[1])[:n]
        return [
            {"hex": f"#{r:02X}{g:02X}{b:02X}", "share_pct": round(cnt / total * 100, 2)}
            for (r, g, b), cnt in ranked
        ]

    dark_ratio = dark_px / total
    light_ratio = light_px / total
    if dark_ratio > 0.45 and light_ratio > 0.25:
        polarity = "alternating_or_split"
    elif dark_ratio > 0.50:
        polarity = "dark"
    else:
        polarity = "light"

    return {
        "file": str(path),
        "dimensions": [w, h],
        "polarity": polarity,
        "light_ratio_pct": round(light_ratio * 100, 1),
        "dark_ratio_pct": round(dark_ratio * 100, 1),
        "accents": top_hex(accents, 6),
        "pastels_or_tints": top_hex(pastels, 5),
        "lights": top_hex(lights, 5),
        "darks": top_hex(darks, 5),
    }


def main():
    if len(sys.argv) < 2:
        print("Usage: python extract_reference_dna.py <image1> [image2 ...]", file=sys.stderr)
        sys.exit(1)
    results = [analyze_image(Path(p)) for p in sys.argv[1:]]
    print(json.dumps(results if len(results) > 1 else results[0], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
