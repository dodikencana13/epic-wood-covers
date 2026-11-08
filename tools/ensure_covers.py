#!/usr/bin/env python3
"""Cron-safe watcher: every product posted on Gumroad must have a cover image.

- Reads tools/products.json plus any gumroad.com/l/<slug> links found in README.md
- Verifies each product has a valid source cover in store/ (or generates a
  branded one from the product metadata if missing)
- Verifies gumroad-ready/ has a fresh 1280x720 (16:9, 72 DPI) version
- Idempotent: safe to run every hour from cron

Usage:
    python3 tools/ensure_covers.py            # check + fix, print report
    python3 tools/ensure_covers.py --quiet    # only log problems
"""
import json
import os
import re
import sys
from datetime import datetime, timezone

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fix_covers import to_gumroad_cover  # reuse the 1280x720 converter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORE = os.path.join(ROOT, "store")
OUT = os.path.join(ROOT, "gumroad-ready")
REGISTRY = os.path.join(ROOT, "tools", "products.json")
README = os.path.join(ROOT, "README.md")

# Scroll Forge brand palette
CREAM = (243, 237, 227)
PAPER = (252, 250, 245)
INK = (33, 33, 33)
GREEN = (46, 94, 78)
TERRA = (196, 85, 59)
BADGE = (232, 93, 61)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def load_registry():
    with open(REGISTRY) as f:
        data = json.load(f)
    products = {p["slug"]: p for p in data["products"]}
    # Pick up any Gumroad links added to the README that are not yet registered
    if os.path.exists(README):
        text = open(README).read()
        for title, slug in re.findall(r"-\s*(.+?):\s*https://scrollforge\.gumroad\.com/l/([\w-]+)", text):
            if slug not in products:
                products[slug] = {"slug": slug, "title": title.strip(), "subtitle": "Instant download", "price": None, "cover": f"cover_{slug}.png"}
    return list(products.values())


def valid_png(path):
    try:
        im = Image.open(path)
        im.load()
        return im.format == "PNG"
    except Exception:
        return False


def spaced_text(draw, xy, text, font, fill, spacing=6):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + spacing
    return x


def wrap(draw, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def generate_cover(product, dst_path):
    """Branded Scroll Forge cover, 1600x1600 source (converted to 1280x720 later)."""
    S = 1600
    im = Image.new("RGB", (S, S), CREAM)
    d = ImageDraw.Draw(im)
    f_badge = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 44)
    f_brand = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 40)
    f_title = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 110)
    f_sub = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans.ttf", 52)

    # --- top illustration panel: a paper sheet with a bar chart ---
    px0, py0, px1, py1 = 200, 130, 1400, 1010
    d.rounded_rectangle([px0, py0, px1, py1], radius=24, fill=PAPER, outline=(210, 200, 185), width=4)
    # chart bars
    bars = [0.95, 0.78, 0.62, 0.48, 0.34, 0.22]
    bw = 130
    gap = 45
    x = px0 + 90
    base = py1 - 120
    for i, h in enumerate(bars):
        bh = int(h * (py1 - py0 - 260))
        color = TERRA if i == 0 else GREEN
        d.rounded_rectangle([x, base - bh, x + bw, base], radius=10, fill=color)
        x += bw + gap
    # pie accent
    d.pieslice([1050, py0 + 80, 1300, py0 + 330], start=90, end=90 + 250, fill=TERRA)
    d.pieslice([1050, py0 + 80, 1300, py0 + 330], start=90 + 250, end=90 + 360, fill=GREEN)

    # --- price badge ---
    price = product.get("price")
    label = "FREE" if not price else f"FROM ${price}"
    tw = d.textlength(label, font=f_badge)
    pad = 45
    bx0, by0 = S - int(tw) - 2 * pad - 60, 60
    d.rounded_rectangle([bx0, by0, S - 60, by0 + 92], radius=46, fill=BADGE)
    d.text((bx0 + pad, by0 + 20), label, font=f_badge, fill=(255, 255, 255))

    # --- bottom band ---
    band_top = 1060
    d.rectangle([0, band_top, S, S], fill=(247, 243, 235))
    d.rectangle([0, band_top, S, band_top + 10], fill=TERRA)
    spaced_text(d, (70, band_top + 45), "SCROLL FORGE STUDIO", f_brand, TERRA, spacing=10)
    ty = band_top + 130
    for line in wrap(d, product["title"].upper(), f_title, S - 140)[:2]:
        d.text((70, ty), line, font=f_title, fill=INK)
        ty += 125
    d.text((70, min(ty + 15, S - 80)), product.get("subtitle") or "Instant download", font=f_sub, fill=GREEN)

    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    im.save(dst_path, format="PNG", optimize=True, dpi=(72, 72))


def main():
    quiet = "--quiet" in sys.argv
    products = load_registry()
    created, fixed, ok, failed = [], [], [], []
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")

    for p in products:
        slug = p["slug"]
        cover_name = p.get("cover") or f"cover_{slug}.png"
        src = os.path.join(STORE, cover_name)
        dst = os.path.join(OUT, "store", cover_name)

        try:
            if not valid_png(src):
                generate_cover(p, src)
                created.append(slug)
            if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
                to_gumroad_cover(src, dst)
                fixed.append(slug)
            # final validation of the gumroad-ready file
            im = Image.open(dst)
            im.load()
            assert im.size == (1280, 720), f"bad size {im.size}"
            ok.append(slug)
        except Exception as e:
            failed.append((slug, str(e)))

    def log(msg):
        line = f"[{now}] {msg}"
        print(line)
        os.makedirs(os.path.join(ROOT, "logs"), exist_ok=True)
        with open(os.path.join(ROOT, "logs", "ensure_covers.log"), "a") as f:
            f.write(line + "\n")

    if not quiet or failed or created:
        log(f"ensure_covers run: {len(ok)} products with valid 1280x720 covers")
    for s in created:
        log(f"  GENERATED missing source cover for '{s}' -> store/cover_{s}.png")
    for s in fixed:
        if s not in created:
            log(f"  rebuilt gumroad-ready cover for '{s}'")
    for s, err in failed:
        log(f"  ERROR '{s}': {err}")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
