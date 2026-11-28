#!/usr/bin/env python3
"""Verify a text-overlay fill by pixel-diffing two renders of the same page.

Renders of the blank original and of the filled page must be the same size.
Prints every block of ink that exists only in the filled page, with the row band
and the x-ranges of the added text, so each value can be checked against the
printed line it is meant to sit on without looking at the page. A value landing
in the wrong row band is the one-line-off failure; a value whose x-range runs
past its line end is the unleserlich failure.

Usage:
    pdftoppm -r 150 -png -f 1 -l 1 original.pdf orig
    pdftoppm -r 150 -png -f 1 -l 1 filled.pdf filled
    python check_overlay.py orig-1.png filled-1.png 150
"""
import sys

import numpy as np
from PIL import Image

THRESHOLD = 200      # grey below this counts as ink
BLOCK_GAP_PT = 3.0   # rows further apart than this start a new field block
RUN_GAP_PT = 6.0     # columns further apart than this are separate values


def ink(path):
    return np.asarray(Image.open(path).convert("L")) < THRESHOLD


def runs(mask, gap_px):
    """Contiguous True spans, tolerating gaps up to gap_px."""
    out, start, gap = [], None, 0
    for i, value in enumerate(mask):
        if value:
            if start is None:
                start = i
            gap = 0
        elif start is not None:
            gap += 1
            if gap > gap_px:
                out.append((start, i - gap))
                start = None
    if start is not None:
        out.append((start, len(mask) - 1))
    return out


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    orig, filled = sys.argv[1], sys.argv[2]
    dpi = float(sys.argv[3]) if len(sys.argv) > 3 else 150.0
    scale = dpi / 72.0

    o, f = ink(orig), ink(filled)
    if o.shape != f.shape:
        sys.exit(f"render sizes differ ({o.shape} vs {f.shape}) - render both at the same dpi")

    added = f & ~o
    print(f"added ink pixels: {int(added.sum())}")
    if not added.any():
        print("nothing added - the overlay did not render, or the wrong page pair was passed")
        return

    for r0, r1 in runs(added.any(axis=1), max(1, int(BLOCK_GAP_PT * scale))):
        cols = runs(added[r0:r1 + 1].any(axis=0), max(1, int(RUN_GAP_PT * scale)))
        x_ranges = " | ".join(f"{c0 / scale:.0f}-{c1 / scale:.0f}" for c0, c1 in cols)
        print(f"  rows {r0 / scale:.0f}-{r1 / scale:.0f} pt   x: {x_ranges}")

    print("\nCoordinates are top-origin pt. One row band can hold several fields - the")
    print("x-ranges separate them. Check each value's row against its field and its")
    print("x-range against the end of that field's printed line.")


if __name__ == "__main__":
    main()
