#!/usr/bin/env python3
"""
Mode 1 (Simplified Native PPTX) Pillow image craftsmanship CLI.
Pre-processes photos into transparent rounded cards, gradient scrims, feathered overlays,
solid-white background cutouts, sepia archival frames, or graph-paper slide backgrounds.

Examples:
  python prep_images_pillow.py rounded in.jpg out.png --w 960 --h 1140 --radius 64
  python prep_images_pillow.py scrim-card in.jpg out.png --w 680 --h 1480 --radius 56 --color 0D1320
  python prep_images_pillow.py feather-left in.jpg out.png --w 1200 --h 1080
  python prep_images_pillow.py feather-radial in.jpg out.png --w 1160 --h 1080
  python prep_images_pillow.py cutout-white in.jpg out.png --bw --silhouette sil.png --color 8E101A
  python prep_images_pillow.py sepia in.jpg out.jpg
  python prep_images_pillow.py grid-bg out.jpg --w 1920 --h 1080 --step 36
"""
import argparse
import math
from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def cover_crop(im: Image.Image, tw: int, th: int, y_bias: float = 0.30) -> Image.Image:
    sw, sh = im.size
    sc = max(tw / sw, th / sh)
    nw, nh = int(sw * sc), int(sh * sc)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    l = (nw - tw) // 2
    t = int((nh - th) * y_bias)
    return im.crop((l, t, l + tw, t + th))


def rounded_mask(w: int, h: int, r: int) -> Image.Image:
    m = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w * 2 - 1, h * 2 - 1], radius=r * 2, fill=255)
    return m.resize((w, h), Image.Resampling.LANCZOS)


def cmd_rounded(args):
    im = cover_crop(Image.open(args.src).convert("RGBA"), args.w, args.h, args.y_bias)
    im.putalpha(rounded_mask(args.w, args.h, args.radius))
    im.save(args.dst)


def cmd_scrim_card(args):
    im = cover_crop(Image.open(args.src).convert("RGBA"), args.w, args.h, args.y_bias)
    cr, cg, cb = hex_to_rgb(args.color)
    grad = Image.new("RGBA", (args.w, args.h), (cr, cg, cb, 0))
    px = grad.load()
    for y in range(args.h):
        t = y / args.h
        if t < 0.35:
            a = int(255 * (0.05 + 0.15 * (t / 0.35)))
        elif t < 0.65:
            a = int(255 * (0.20 + 0.72 * ((t - 0.35) / 0.30)))
        else:
            a = int(255 * min(1.0, 0.92 + 0.08 * ((t - 0.65) / 0.20)))
        for x in range(args.w):
            px[x, y] = (cr, cg, cb, a)
    comp = Image.alpha_composite(im, grad)
    comp.putalpha(rounded_mask(args.w, args.h, args.radius))
    comp.save(args.dst)


def cmd_feather_left(args):
    im = cover_crop(Image.open(args.src).convert("RGBA"), args.w, args.h, args.y_bias)
    alpha = Image.new("L", (args.w, args.h), 255)
    apx = alpha.load()
    fade_end = int(args.w * 0.45)
    for x in range(fade_end):
        a = int(255 * ((x / fade_end) ** 1.3))
        for y in range(args.h):
            apx[x, y] = a
    im.putalpha(alpha)
    im.save(args.dst)


def cmd_feather_radial(args):
    im = cover_crop(Image.open(args.src).convert("RGBA"), args.w, args.h, args.y_bias)
    alpha = Image.new("L", (args.w, args.h), 255)
    apx = alpha.load()
    cx, cy = args.w * 0.58, args.h * 0.52
    rx, ry = args.w * 0.52, args.h * 0.50
    for y in range(args.h):
        dy = (y - cy) / ry
        for x in range(args.w):
            d = math.hypot((x - cx) / rx, dy)
            if d > 0.65:
                apx[x, y] = int(255 * max(0.0, 1.0 - (d - 0.65) / 0.40))
    im.putalpha(alpha)
    im.save(args.dst)


def cmd_cutout_white(args):
    im = Image.open(args.src).convert("RGBA")
    w, h = im.size
    px = im.load()
    visited = [[False] * w for _ in range(h)]
    q = deque()
    for x in range(w):
        q.append((x, 0))
        q.append((x, h - 1))
    for y in range(h):
        q.append((0, y))
        q.append((w - 1, y))
    mask = Image.new("L", (w, h), 255)
    mpx = mask.load()
    thr = args.threshold
    while q:
        x, y = q.popleft()
        if x < 0 or x >= w or y < 0 or y >= h or visited[y][x]:
            continue
        r, g, b, _ = px[x, y]
        if r > thr and g > thr and b > thr:
            visited[y][x] = True
            mpx[x, y] = 0
            q.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    mask = mask.filter(ImageFilter.GaussianBlur(1.2))
    base = im
    if args.bw:
        g = ImageOps.grayscale(im.convert("RGB"))
        base = ImageEnhance.Contrast(g).enhance(1.2).convert("RGBA")
    base.putalpha(mask)
    bbox = base.getbbox()
    if bbox:
        base = base.crop(bbox)
    base.save(args.dst)
    if args.silhouette:
        cr, cg, cb = hex_to_rgb(args.color)
        sil = Image.new("RGBA", base.size, (cr, cg, cb, 255))
        sil.putalpha(base.split()[3])
        sil.save(args.silhouette)


def cmd_sepia(args):
    g = ImageOps.grayscale(Image.open(args.src).convert("RGB"))
    g = ImageEnhance.Contrast(g).enhance(1.12)
    sep = ImageOps.colorize(g, black="#2E241C", mid="#8B755E", white="#EDE6D8")
    sep.save(args.dst, quality=92)


def cmd_grid_bg(args):
    bg = hex_to_rgb(args.bg)
    line = hex_to_rgb(args.line)
    im = Image.new("RGB", (args.w, args.h), bg)
    d = ImageDraw.Draw(im)
    for x in range(0, args.w, args.step):
        d.line([(x, 0), (x, args.h)], fill=line, width=1)
    for y in range(0, args.h, args.step):
        d.line([(0, y), (args.w, y)], fill=line, width=1)
    im.save(args.dst, quality=92)


def main():
    ap = argparse.ArgumentParser(description="Pillow image processor for Present Simple.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("rounded")
    p1.add_argument("src"); p1.add_argument("dst")
    p1.add_argument("--w", type=int, default=960); p1.add_argument("--h", type=int, default=1080)
    p1.add_argument("--radius", type=int, default=48); p1.add_argument("--y-bias", type=float, default=0.30)

    p2 = sub.add_parser("scrim-card")
    p2.add_argument("src"); p2.add_argument("dst")
    p2.add_argument("--w", type=int, default=680); p2.add_argument("--h", type=int, default=1480)
    p2.add_argument("--radius", type=int, default=56); p2.add_argument("--color", default="0D1320")
    p2.add_argument("--y-bias", type=float, default=0.25)

    p3 = sub.add_parser("feather-left")
    p3.add_argument("src"); p3.add_argument("dst")
    p3.add_argument("--w", type=int, default=1200); p3.add_argument("--h", type=int, default=1080)
    p3.add_argument("--y-bias", type=float, default=0.30)

    p4 = sub.add_parser("feather-radial")
    p4.add_argument("src"); p4.add_argument("dst")
    p4.add_argument("--w", type=int, default=1160); p4.add_argument("--h", type=int, default=1080)
    p4.add_argument("--y-bias", type=float, default=0.45)

    p5 = sub.add_parser("cutout-white")
    p5.add_argument("src"); p5.add_argument("dst")
    p5.add_argument("--threshold", type=int, default=232)
    p5.add_argument("--bw", action="store_true")
    p5.add_argument("--silhouette", default="")
    p5.add_argument("--color", default="8E101A")

    p6 = sub.add_parser("sepia")
    p6.add_argument("src"); p6.add_argument("dst")

    p7 = sub.add_parser("grid-bg")
    p7.add_argument("dst")
    p7.add_argument("--w", type=int, default=1920); p7.add_argument("--h", type=int, default=1080)
    p7.add_argument("--step", type=int, default=36)
    p7.add_argument("--bg", default="F4F5F7"); p7.add_argument("--line", default="E0E3E8")

    args = ap.parse_args()
    Path(args.dst).parent.mkdir(parents=True, exist_ok=True)
    {
        "rounded": cmd_rounded,
        "scrim-card": cmd_scrim_card,
        "feather-left": cmd_feather_left,
        "feather-radial": cmd_feather_radial,
        "cutout-white": cmd_cutout_white,
        "sepia": cmd_sepia,
        "grid-bg": cmd_grid_bg,
    }[args.cmd](args)
    print(f"[OK] {args.cmd} -> {args.dst}")


if __name__ == "__main__":
    main()
