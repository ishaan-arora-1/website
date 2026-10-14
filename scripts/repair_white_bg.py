#!/usr/bin/env python3
"""Repair the images a white-background pass damaged.

That pass selected the backdrop by colour, so any cream-coloured part of the
SCULPTURE matched it too and was painted out. Two things broke:

  Giridhar Lal Ji, front and left_45
      The recessed back panel inside the carved arch is cream. It was painted
      white, so the shrine now reads as a hole you can see straight through.

  Shri Nath Ji, zoom_in
      The crop is filled edge to edge by the carved slab, with only the cream
      inner recess reading as "backdrop". The pass deleted the entire slab -
      the cows, the Govardhan rock, the figures along the top - leaving the
      deity as a floating cut-out.

Rather than re-segment every image (the photos are warm-lit throughout, so no
global colour rule separates warm marble from a warm backdrop), this repairs
only what broke, using the untouched originals as the source of truth.

The panel repair keys on enclosure, not colour. A region of pure white that
cannot be reached from the frame edge without crossing the sculpture is inside
the object's outline, so it is part of the product and gets its original
pixels back. Background genuinely visible through a gap - between two standing
figures, say - does reach the edge, and is left white.

The slab case cannot be repaired that way because the slab touches the frame,
so it is not enclosed. There is no backdrop in that crop to remove at all, so
the original is simply used unchanged.

Usage:
  python3 scripts/repair_white_bg.py --dry-run
  python3 scripts/repair_white_bg.py
"""

import argparse
import pathlib
import shutil
import sys

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

HOME = pathlib.Path.home()
ORIG = HOME / "Desktop" / "kunal sharma arts"
WHITE = HOME / "Desktop" / "Kunal Sharma Arts - White Background"
OUT = HOME / "Desktop" / "Kunal Sharma Arts - White Background Fixed"

# (folder, filename, strategy)
REPAIRS = [
    # Both of these murtis are carved from a single block, so the niche the
    # deity stands in is a recessed back panel, not an opening. Painting it
    # white makes the block read as pierced straight through.
    ("Giridhar Lal Ji", "giridhar_lal_ji_01_front.jpg", "fill-enclosed"),
    ("Giridhar Lal Ji", "giridhar_lal_ji_02_left_45.jpg", "fill-enclosed"),
    ("Giridhar Lal Ji", "giridhar_lal_ji_03_zoom_in.jpg", "fill-enclosed"),
    ("Shri Nath Ji", "shri_nath_ji_01_front.jpg", "fill-enclosed"),
    ("Shri Nath Ji", "shri_nath_ji_02_left_45.jpg", "fill-enclosed"),
    ("Shri Nath Ji", "shri_nath_ji_03_zoom_in.jpg", "use-original"),
]

WHITE_LEVEL = 250      # a pixel this bright in every channel is painted backdrop
MIN_REGION = 0.0015    # ignore specks below this fraction of the frame
FEATHER = 1.0          # px, so the restored patch does not show a hard seam


def enclosed_white(after):
    """Pure-white regions that the frame edge cannot reach."""
    a = np.asarray(after.convert("RGB"))
    white = a.min(axis=2) >= WHITE_LEVEL

    lbl, n = ndimage.label(white)
    touching = set(lbl[0].tolist()) | set(lbl[-1].tolist()) \
        | set(lbl[:, 0].tolist()) | set(lbl[:, -1].tolist())
    touching.discard(0)

    inner = [i for i in range(1, n + 1) if i not in touching]
    if not inner:
        return None
    mask = np.isin(lbl, inner) & white

    lbl2, n2 = ndimage.label(mask)
    sizes = ndimage.sum(mask, lbl2, range(1, n2 + 1))
    keep = [i + 1 for i, s in enumerate(sizes) if s > mask.size * MIN_REGION]
    if not keep:
        return None
    return np.isin(lbl2, keep)


def fill_enclosed(orig_path, after_path, out_path):
    orig = Image.open(orig_path).convert("RGB")
    after = Image.open(after_path).convert("RGB")
    if orig.size != after.size:
        orig = orig.resize(after.size, Image.LANCZOS)

    mask = enclosed_white(after)
    if mask is None:
        shutil.copyfile(after_path, out_path)
        return 0, 0.0

    # grow slightly so the soft edge the pass left behind is covered too
    grown = ndimage.binary_dilation(mask, np.ones((3, 3)), iterations=2)
    alpha = Image.fromarray((grown * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(FEATHER))
    Image.composite(orig, after, alpha).save(out_path, quality=95, subsampling=0)

    n = ndimage.label(mask)[1]
    return n, 100.0 * grown.mean()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    for folder, name, how in REPAIRS:
        src_o, src_w = ORIG / folder / name, WHITE / folder / name
        for p in (src_o, src_w):
            if not p.exists():
                sys.exit(f"missing: {p}")

    if args.dry_run:
        for folder, name, how in REPAIRS:
            print(f"{folder}/{name}  <- {how}")
        print(f"\n{len(REPAIRS)} repairs; everything else copied unchanged")
        print(f"output: {OUT}")
        return

    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(WHITE, OUT)

    for folder, name, how in REPAIRS:
        dst = OUT / folder / name
        if how == "use-original":
            shutil.copyfile(ORIG / folder / name, dst)
            print(f"{folder}/{name}\n    restored the original "
                  f"(no backdrop in this crop to remove)")
        else:
            n, pct = fill_enclosed(ORIG / folder / name, WHITE / folder / name, dst)
            print(f"{folder}/{name}\n    restored {n} enclosed region(s), "
                  f"{pct:.2f}% of the frame")

    print(f"\nwritten to {OUT}")


if __name__ == "__main__":
    main()
