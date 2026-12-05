#!/usr/bin/env python3
"""Remove flat near-white enclosed-background components from sprite strips.

A component is removed when ALL hold (per cell, 768x640 grid):
  - pixels: min(r,g,b) >= 240, saturation <= 20, alpha > 200
  - size >= min_size (default 500)
  - pure fraction (all channels >= 250) >= 0.55
  - mean saturation <= 6
After removal, near-white semi-transparent fringe within 2px of a removed
pixel is also cleared (alpha -> 0) to avoid white edge residue.

Usage:
  clean_white.py <strip.webp> <out.webp> [--min-size 500] [--report-only]
Prints per-strip removal stats. Original file is never modified.
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

def clean(path, out, min_size=500, report_only=False):
    im = Image.open(path).convert("RGBA")
    W, H = im.size
    cw, ch = 768, 640
    arr = np.asarray(im).astype(np.int32)
    alpha = arr[:, :, 3].copy()
    removed_total = 0
    details = []
    for ci in range(W // cw):
        x0 = ci * cw
        cell = arr[:, x0:x0 + cw]
        rgb = cell[:, :, :3]
        sat = rgb.max(axis=2) - rgb.min(axis=2)
        nw = (rgb.min(axis=2) >= 240) & (sat <= 20) & (cell[:, :, 3] > 200)
        if nw.sum() < min_size:
            continue
        lab, n = ndimage.label(nw)
        sizes = ndimage.sum(nw, lab, range(1, n + 1))
        pure = rgb.min(axis=2) >= 250
        kill = np.zeros(nw.shape, dtype=bool)
        for j in range(1, n + 1):
            if sizes[j - 1] < min_size:
                continue
            mask = lab == j
            pf = float((pure & mask).sum() / mask.sum())
            ms = float(sat[mask].mean())
            if pf >= 0.55 and ms <= 6:
                kill |= mask
                details.append((ci, int(sizes[j - 1]), round(pf, 2), round(ms, 1)))
        if kill.any():
            # fringe: semi-transparent near-white within 2px of killed pixels
            near = ndimage.binary_dilation(kill, iterations=2)
            fringe = near & ~kill & (rgb.min(axis=2) >= 235) & (sat <= 26) & (cell[:, :, 3] > 0) & (cell[:, :, 3] <= 235)
            gone = kill | fringe
            alpha[:, x0:x0 + cw][gone] = 0
            removed_total += int(gone.sum())
    if removed_total and not report_only:
        out_arr = arr.copy()
        out_arr[:, :, 3] = alpha
        Image.fromarray(out_arr.astype(np.uint8), "RGBA").save(out, "WEBP", quality=92, method=6)
    return removed_total, details

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    ms = 500
    if "--min-size" in sys.argv:
        ms = int(sys.argv[sys.argv.index("--min-size") + 1])
    total, det = clean(args[0], args[1] if len(args) > 1 else None, ms, "--report-only" in sys.argv)
    print(f"{args[0]}: removed={total} components={det}")
