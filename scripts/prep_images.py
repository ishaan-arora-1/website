#!/usr/bin/env python3
"""Normalise the founder's product photographs into one consistent set.

The source photographs fall into two groups: some are shot on near-white, some
on a deep maroon ground. Mixed backgrounds read as patchy in a product grid, so
everything is brought onto the same ivory.

Two different techniques are needed, because the two groups are not equally
separable:

  * maroon ground  -> the white marble is far from the background in colour, so
    a distance threshold masks the subject cleanly.
  * near-white     -> subject and ground are both near-white, so masking tears
    holes through the figure (tried, discarded). Instead the whole image is
    scaled so the sampled background lands on the target ivory.

Every image also carries a NYOCHHAVAR watermark at the bottom. Its position
varies, so rather than cropping at a fixed fraction the script finds the band
of pure background that separates the subject from the watermark and cuts there.

Usage:
    python3 scripts/prep_images.py            # writes build/products/
    python3 scripts/prep_images.py --report   # measurements only, no output
"""

import argparse
import json
import math
import pathlib
import sys

from PIL import Image, ImageChops, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "build" / "drive"
OUT = ROOT / "build" / "products"
IVORY = (246, 242, 233)

# A background this far from white is treated as a coloured ground.
COLOURED_BG_DISTANCE = 90
# Colour distance from the sampled ground beyond which a pixel is the subject.
SUBJECT_DISTANCE = 70


def sample_bg(im):
    k = 40
    corners = [im.crop((0, 0, k, k)), im.crop((im.width - k, 0, im.width, k))]
    px = [q for c in corners for q in c.get_flattened_data()]
    return tuple(sum(c[i] for c in px) // len(px) for i in range(3))


def watermark_cut(im, bg):
    """Row at which to crop, taken as the top of the watermark band.

    Earlier this walked up from the bottom looking for a gap, but a single row
    of JPEG edge artefact at the very bottom set the "seen ink" flag on the
    first iteration and the crop collapsed to the full height. Finding the
    bands outright is both simpler and not fooled by stray edge pixels.
    """
    w, h = im.size
    step = max(1, w // 300)
    samples = len(range(0, w, step))
    ink_min = max(6, int(samples * 0.03))      # ignore specks and edge artefacts
    top = int(h * 0.55)

    profile = []
    for y in range(top, h - 3):                # skip the outermost rows
        line = [im.getpixel((x, y)) for x in range(0, w, step)]
        ink = sum(1 for p in line if math.dist(p, bg) > 40)
        profile.append((y, ink > ink_min))

    # contiguous runs of "has ink"
    bands, run_start = [], None
    for y, has in profile:
        if has and run_start is None:
            run_start = y
        elif not has and run_start is not None:
            if y - run_start >= 20:            # a real band, not a speck
                bands.append((run_start, y))
            run_start = None
    if run_start is not None and (h - 3) - run_start >= 20:
        bands.append((run_start, h - 3))

    # The watermark is a solid block of text, consistently ~160 rows tall and
    # always in the bottom quarter. Picking simply "the lowest band" was wrong:
    # some shots have a smaller artefact band beneath the watermark, and
    # cropping to that left the mark in the image.
    candidates = [b for b in bands[1:]
                  if b[0] > h * 0.72 and 80 <= (b[1] - b[0]) <= 320]
    if candidates:
        return max(0, candidates[0][0] - 8)
    if len(bands) >= 2:
        return max(0, bands[1][0] - 8)
    return int(h * 0.80)


def to_ivory(im, bg):
    """Scale channels so the sampled background becomes the target ivory."""
    lut = []
    for ch in range(3):
        f = IVORY[ch] / max(bg[ch], 1)
        lut += [min(255, int(v * f)) for v in range(256)]
    return im.point(lut)


def mask_subject(im, bg):
    """Lift the subject off a coloured ground onto ivory."""
    mask = Image.new("L", im.size)
    mask.putdata([255 if math.dist(p, bg) > SUBJECT_DISTANCE else 0
                  for p in im.get_flattened_data()])
    mask = mask.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
    out = Image.new("RGB", im.size, IVORY)
    out.paste(im, (0, 0), mask)
    return out


def square(im, pad_ratio=0.09):
    """Trim to the subject, then centre it on a square ivory canvas."""
    ref = Image.new("RGB", im.size, IVORY)
    diff = ImageChops.difference(im, ref).convert("L").point(lambda v: 255 if v > 16 else 0)
    box = diff.getbbox() or (0, 0, im.width, im.height)
    pad = int(max(box[2] - box[0], box[3] - box[1]) * pad_ratio)
    box = (max(0, box[0] - pad), max(0, box[1] - pad),
           min(im.width, box[2] + pad), min(im.height, box[3] + pad))
    sub = im.crop(box)
    side = max(sub.width, sub.height)
    canvas = Image.new("RGB", (side, side), IVORY)
    canvas.paste(sub, ((side - sub.width) // 2, (side - sub.height) // 2))
    return canvas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()

    if not SRC.exists():
        sys.exit(f"source folder not found: {SRC}")
    OUT.mkdir(parents=True, exist_ok=True)

    report = []
    for f in sorted(SRC.glob("*.jpg")):
        if f.name.startswith("_"):
            continue
        im = Image.open(f).convert("RGB")
        bg = sample_bg(im)
        cut = watermark_cut(im, bg)
        coloured = math.dist(bg, (255, 255, 255)) > COLOURED_BG_DISTANCE

        row = {"file": f.name, "bg": bg, "cut_pct": round(cut / im.height, 3),
               "mode": "mask" if coloured else "levels"}
        report.append(row)
        if args.report:
            print(f"{f.name:<36} bg={str(bg):<18} cut={row['cut_pct']:.0%}  {row['mode']}")
            continue

        body = im.crop((0, 0, im.width, cut))
        body = mask_subject(body, bg) if coloured else to_ivory(body, bg)
        square(body).resize((1400, 1400), Image.LANCZOS).save(
            OUT / f"{f.stem.strip().rstrip('_').strip()}.jpg", quality=90, optimize=True)
        print(f"{f.name:<36} -> {row['mode']:<7} cut at {row['cut_pct']:.0%}")

    if not args.report:
        (OUT / "_report.json").write_text(json.dumps(report, indent=1))
        print(f"\nwrote {len(report)} images to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
