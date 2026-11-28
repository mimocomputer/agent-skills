#!/usr/bin/env python3
"""Crop a scanned signature sheet down to the ink, without a vision model.

Usage:
    python crop_signature.py scan.png [-o out.png] [--thr 160] [--min-px 50] [--margin 8]

Prints the component analysis used to decide, then writes the crop. The analysis
is the substitute for looking at the image: it reports the ink bounding box, the
handwriting-vs-printed-text signal, and the aspect ratio to size the placement.

Requires numpy, pillow, scipy. Run in a throwaway venv when the ambient
interpreter lacks them:
    uv venv .venv --python 3.12
    uv pip install --python .venv/bin/python numpy pillow scipy
"""

import argparse

import numpy as np
from PIL import Image
from scipy import ndimage


def analyse(path, thr, min_px):
    """Return (image, ink mask, kept-components mask, boxes, total component count)."""
    im = Image.open(path).convert("L")
    a = np.asarray(im)
    ink = a < thr
    lab, n = ndimage.label(ink, structure=np.ones((3, 3), dtype=int))
    keep = np.zeros_like(ink)
    boxes = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        px = int((lab[sl] == i).sum())
        if px >= min_px:
            keep[sl] |= lab[sl] == i
            ys, xs = sl
            boxes.append((xs.start, xs.stop - 1, ys.start, ys.stop - 1, px))
    return im, ink, keep, boxes, n


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("scan")
    ap.add_argument("-o", "--out", help="output crop (default <scan>-crop.png)")
    ap.add_argument("--thr", type=int, default=160, help="ink threshold on the greyscale value")
    ap.add_argument("--min-px", type=int, default=50, help="drop components smaller than this")
    ap.add_argument("--margin", type=int, default=8, help="padding around the ink, px")
    args = ap.parse_args()

    im, ink, keep, boxes, n = analyse(args.scan, args.thr, args.min_px)
    print(f"{args.scan}: {im.size[0]}x{im.size[1]} px, {n} components, {len(boxes)} >= {args.min_px} px")
    for x0, x1, y0, y1, px in sorted(boxes):
        print(f"  x {x0}-{x1}  y {y0}-{y1}  {px} px")
    if not boxes:
        raise SystemExit("no ink found — wrong threshold, or the scan is blank")

    bottoms = sorted(b[3] for b in boxes)
    spread = bottoms[-1] - bottoms[0]
    verdict = (
        "handwriting (components share no baseline)"
        if spread > 10
        else "PRINTED TEXT suspected (common baseline) — inspect before using this crop"
    )
    print(f"component bottoms: {bottoms}  spread {spread} px  -> {verdict}")
    if ink.mean(axis=1).max() > 0.40:
        print("WARNING: a row is >40% ink — a printed rule is inside the crop")

    rows = np.where(keep.any(axis=1))[0]
    cols = np.where(keep.any(axis=0))[0]
    x0 = max(0, int(cols[0]) - args.margin)
    x1 = min(im.size[0] - 1, int(cols[-1]) + args.margin)
    y0 = max(0, int(rows[0]) - args.margin)
    y1 = min(im.size[1] - 1, int(rows[-1]) + args.margin)
    crop = im.crop((x0, y0, x1 + 1, y1 + 1))
    out = args.out or args.scan.rsplit(".", 1)[0] + "-crop.png"
    crop.save(out)
    w, h = crop.size
    print(f"crop: {w}x{h} px, aspect {w / h:.2f} -> {out}")
    print("place it at height <= the free band above the signature rule, width = height * aspect")


if __name__ == "__main__":
    main()
