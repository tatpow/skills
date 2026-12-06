#!/usr/bin/env python3
"""
Open-license image sourcer via Wikimedia Commons API (Featured & Quality Pictures first).
Downloads high-res images and records exact license/author/URL in credits.json for the Reading PDF.
Always visually inspect every downloaded image before placing it on a slide!

Usage:
  python fetch_open_images.py --out ./assets "dome:Pantheon Rome dome interior" "prism:optical prism light dispersion"
"""
import argparse
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

HEADERS = {"User-Agent": "PresentSimpleSkill/2.0 (https://github.com/tatpow/present-simple)"}
CATEGORIES = [
    'incategory:"Featured_pictures_on_Wikimedia_Commons"',
    'incategory:"Quality_images"',
    "",
]


def strip_html(text: str) -> str:
    return re.sub(r"<[^>]+>", "", text or "").strip()


def fetch_one(slug: str, query: str, out_dir: Path, min_width: int = 1000) -> dict | None:
    for cat in CATEGORIES:
        params = urllib.parse.urlencode(
            {
                "action": "query",
                "generator": "search",
                "gsrsearch": f"filetype:bitmap {cat} {query}".strip(),
                "gsrnamespace": "6",
                "gsrlimit": "6",
                "prop": "imageinfo",
                "iiprop": "url|size|mime|extmetadata",
                "iiurlwidth": "1600",
                "format": "json",
            }
        )
        req = urllib.request.Request(
            f"https://commons.wikimedia.org/w/api.php?{params}", headers=HEADERS
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        pages = list(data.get("query", {}).get("pages", {}).values())
        for pg in pages:
            info = (pg.get("imageinfo") or [{}])[0]
            mime = info.get("mime", "")
            w = info.get("width", 0)
            h = info.get("height", 0)
            thumb = info.get("thumburl") or info.get("url")
            if mime in ("image/jpeg", "image/png") and w >= min_width and h >= 600 and thumb:
                ext = ".png" if mime == "image/png" else ".jpg"
                dest = out_dir / f"{slug}{ext}"
                img_req = urllib.request.Request(thumb, headers=HEADERS)
                with urllib.request.urlopen(img_req, timeout=25) as ir:
                    dest.write_bytes(ir.read())
                meta = info.get("extmetadata", {})
                tier = "featured" if "Featured" in cat else ("quality" if "Quality" in cat else "general")
                return {
                    "slug": slug,
                    "file": dest.name,
                    "tier": tier,
                    "title": pg.get("title", ""),
                    "author": strip_html(meta.get("Artist", {}).get("value", "Unknown")),
                    "license": strip_html(meta.get("LicenseShortName", {}).get("value", "Wikimedia Commons")),
                    "source_url": info.get("descriptionurl", thumb),
                }
    return None


def main():
    ap = argparse.ArgumentParser(description="Fetch curated open-license photos from Wikimedia Commons.")
    ap.add_argument("--out", default="./assets", help="Output directory for downloaded images and credits.json")
    ap.add_argument("queries", nargs="+", help='Pairs formatted as "slug:search query"')
    args = ap.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    credits = []

    for item in args.queries:
        if ":" not in item:
            print(f"[SKIP] Expected slug:query, got: {item}")
            continue
        slug, query = item.split(":", 1)
        try:
            res = fetch_one(slug.strip(), query.strip(), out_dir)
            if res:
                credits.append(res)
                print(f"[OK:{res['tier']}] {res['file']} ({res['license']})")
            else:
                print(f"[MISS] {slug}: no matching image found")
        except Exception as exc:
            print(f"[ERR] {slug}: {exc}")

    credits_path = out_dir / "credits.json"
    credits_path.write_text(json.dumps(credits, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(credits)} credits -> {credits_path}")


if __name__ == "__main__":
    main()
