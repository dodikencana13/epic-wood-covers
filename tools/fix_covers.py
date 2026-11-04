#!/usr/bin/env python3
"""Standardize product covers to Gumroad's recommended 1280x720 (16:9, 72 DPI).

Square/tall covers are fit by height and placed on a 1280x720 canvas with a
blurred ambient background fill (no content is cropped away). Wide covers are
scaled to width and center-cropped vertically. Originals are left untouched;
output goes to gumroad-ready/ with the same relative paths.
"""
import os
import sys
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "gumroad-ready")
TARGET_W, TARGET_H = 1280, 720


def to_gumroad_cover(src_path, dst_path):
    im = Image.open(src_path).convert("RGB")
    w, h = im.size
    target_ratio = TARGET_W / TARGET_H
    src_ratio = w / h

    canvas = Image.new("RGB", (TARGET_W, TARGET_H))

    if abs(src_ratio - target_ratio) < 0.01:
        # Already 16:9 -> just resize
        out = im.resize((TARGET_W, TARGET_H), Image.LANCZOS)
        canvas = out
    elif src_ratio > target_ratio:
        # Wider than 16:9 -> scale to width, center-crop height
        nw = TARGET_W
        nh = round(h * TARGET_W / w)
        im2 = im.resize((nw, nh), Image.LANCZOS)
        top = (nh - TARGET_H) // 2
        canvas = im2.crop((0, top, TARGET_W, top + TARGET_H))
    else:
        # Narrower than 16:9 (e.g. square) -> fit by height, blur-fill the sides
        nh = TARGET_H
        nw = round(w * TARGET_H / h)
        sharp = im.resize((nw, nh), Image.LANCZOS)
        # ambient background: cover-crop the source to 16:9 and blur it heavily
        bg = im.resize((TARGET_W, TARGET_H), Image.LANCZOS)  # placeholder, replaced below
        # proper cover-crop for background
        s_ratio = w / h
        if s_ratio > target_ratio:
            bw = round(h * target_ratio)
            left = (w - bw) // 2
            bg = im.crop((left, 0, left + bw, h)).resize((TARGET_W, TARGET_H), Image.LANCZOS)
        else:
            bh = round(w / target_ratio)
            top = (h - bh) // 2
            bg = im.crop((0, top, w, top + bh)).resize((TARGET_W, TARGET_H), Image.LANCZOS)
        bg = bg.filter(ImageFilter.GaussianBlur(radius=40))
        canvas.paste(bg, (0, 0))
        canvas.paste(sharp, ((TARGET_W - nw) // 2, 0))

    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    canvas.save(dst_path, format="PNG", optimize=True, dpi=(72, 72))
    return canvas.size


def main():
    sources = []
    for base in (ROOT, os.path.join(ROOT, "store")):
        for f in sorted(os.listdir(base)):
            if f.lower().endswith(".png"):
                sources.append(os.path.join(base, f))
    report = []
    for src in sources:
        rel = os.path.relpath(src, ROOT)
        dst = os.path.join(OUT, rel)
        size = to_gumroad_cover(src, dst)
        kb = os.path.getsize(dst) // 1024
        report.append((rel, Image.open(src).size, size, kb))
        print(f"{rel}: {report[-1][1]} -> {size} ({kb} KB)")
    print(f"\nDone. {len(report)} covers written to {os.path.relpath(OUT, ROOT)}/")


if __name__ == "__main__":
    sys.exit(main())
