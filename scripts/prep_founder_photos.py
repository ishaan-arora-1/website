#!/usr/bin/env python3
"""Normalise the founder's real murti photographs into the product frame.

Everything already on the store sits in one frame: 864x1152 (3:4), pure white
backdrop, the sculpture centred with a margin around it. The photographs the
founder sends come off a phone at whatever aspect ratio the shot happened to
be, and one of them is on a backdrop that photographed at 243 rather than 255
— which reads as a grey card next to the others in a grid.

So each photograph is:

  * lifted onto pure white, by scaling the whole image so the sampled backdrop
    lands on 255. The alternative — masking the backdrop by colour — tears
    holes through white marble, which is the same colour. (That failure is
    what scripts/repair_white_bg.py exists to undo.)
  * cut down to the sculpture's own bounding box, then placed into a 3:4 frame
    at a fixed margin, so a wide set and a tall single figure come out looking
    like they were shot the same way.

Usage:
    python3 scripts/prep_founder_photos.py --src <dir> --out build/founder
    python3 scripts/prep_founder_photos.py --src <dir> --report
"""

import argparse
import pathlib
import sys

import numpy as np
from PIL import Image

FRAME = (864, 1152)          # the frame every product image on the store uses
# The hero image sits beside the heading rather than in a product grid, so it
# is not held to the 3:4 product frame. A Ram Darbar set is wider than it is
# tall; in a 3:4 frame it would float in a band of white with the figures too
# small to read. 5:4 is close to the set's own proportions.
HERO = (1400, 1120)
MARGIN = 0.07                # smallest gap between sculpture and frame edge

# A pixel this far below white counts as sculpture rather than backdrop. The
# photographs carry JPEG noise in the backdrop of a few levels, so the
# threshold has to sit below white by more than the noise and well above the
# darkest marble highlight.
INK = 735                    # sum of R+G+B; 765 is pure white


def sample_bg(a):
    """The backdrop colour, taken from the four corners."""
    k = 24
    patches = [a[:k, :k], a[:k, -k:], a[-k:, :k], a[-k:, -k:]]
    return np.median(np.concatenate([p.reshape(-1, 3) for p in patches]), axis=0)


def to_white(a):
    """Scale the image so the sampled backdrop lands on pure white."""
    bg = sample_bg(a)
    gain = 255.0 / max(bg.max(), 1.0)
    if gain <= 1.002:
        return a
    return np.clip(a.astype(float) * gain, 0, 255).astype(np.uint8)


def subject_box(a):
    """Bounding box of the sculpture, ignoring stray single-pixel noise."""
    ink = a.astype(int).sum(2) < INK
    # A row or column is part of the subject only if it carries a real run of
    # ink; one noisy pixel at the frame edge should not widen the box.
    rows = np.where(ink.sum(1) > a.shape[1] * 0.004)[0]
    cols = np.where(ink.sum(0) > a.shape[0] * 0.004)[0]
    if not len(rows) or not len(cols):
        return 0, 0, a.shape[1], a.shape[0]
    return int(cols[0]), int(rows[0]), int(cols[-1]) + 1, int(rows[-1]) + 1


def place(im, box, size):
    """Put the cropped subject into a white frame of `size` at MARGIN."""
    sub = im.crop(box)
    fw, fh = size
    avail_w, avail_h = fw * (1 - 2 * MARGIN), fh * (1 - 2 * MARGIN)
    scale = min(avail_w / sub.width, avail_h / sub.height)
    new = (max(1, round(sub.width * scale)), max(1, round(sub.height * scale)))
    sub = sub.resize(new, Image.LANCZOS)
    canvas = Image.new("RGB", size, (255, 255, 255))
    canvas.paste(sub, ((fw - new[0]) // 2, (fh - new[1]) // 2))
    return canvas


def process(path, size):
    a = np.array(Image.open(path).convert("RGB"))
    a = to_white(a)
    im = Image.fromarray(a)
    return place(im, subject_box(a), size), subject_box(a), a.shape


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--hero", default=[], action="append",
                    help="stem of a photograph to also render at hero size")
    args = ap.parse_args()

    src = pathlib.Path(args.src)
    files = sorted(p for p in src.iterdir()
                   if p.suffix.lower() in (".jpg", ".jpeg", ".png"))
    if not files:
        sys.exit(f"no photographs in {src}")

    out = pathlib.Path(args.out) if args.out else None
    if out and not args.report:
        out.mkdir(parents=True, exist_ok=True)

    for f in files:
        img, box, shape = process(f, FRAME)
        print(f"{f.name}: {shape[1]}x{shape[0]} box={box} -> {FRAME[0]}x{FRAME[1]}")
        if args.report or not out:
            continue
        img.save(out / f"{f.stem}.jpg", quality=92, subsampling=0)
        if f.stem in args.hero:
            hero, _, _ = process(f, HERO)
            hero.save(out / f"{f.stem}-hero.jpg", quality=94, subsampling=0)


if __name__ == "__main__":
    main()
