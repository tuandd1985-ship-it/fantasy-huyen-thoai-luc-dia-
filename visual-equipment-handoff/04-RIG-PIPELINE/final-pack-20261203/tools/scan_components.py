#!/usr/bin/env python3
"""Component-level white scan: for each strip cell, find connected components
of opaque near-white pixels; report components >= THRESH px (candidate baked
background). Legit small whites (eyes/teeth) stay far below the threshold.

Usage: scan_components.py <dir> [--cw 768] [--ch 640] [--thresh 800]
Prints only strips with at least one suspect component.
"""
import os
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

def main():
    root = sys.argv[1]
    cw = int(sys.argv[sys.argv.index("--cw") + 1]) if "--cw" in sys.argv else 768
    ch = int(sys.argv[sys.argv.index("--ch") + 1]) if "--ch" in sys.argv else 640
    thresh = int(sys.argv[sys.argv.index("--thresh") + 1]) if "--thresh" in sys.argv else 800
    for fn in sorted(os.listdir(root)):
        if not fn.endswith((".webp", ".png")):
            continue
        im = Image.open(os.path.join(root, fn)).convert("RGBA")
        W, H = im.size
        if H != ch or W % cw:
            print(f"SKIP {fn}: size {W}x{H} not {cw}x{ch} grid")
            continue
        arr = np.asarray(im).astype(np.int32)
        hits = []
        for i in range(W // cw):
            cell = arr[:, i * cw:(i + 1) * cw]
            nw = (cell[:, :, 0] >= 242) & (cell[:, :, 1] >= 242) & (cell[:, :, 2] >= 242) & (cell[:, :, 3] > 200)
            if nw.sum() < thresh:
                continue
            lab, n = ndimage.label(nw)
            sizes = ndimage.sum(nw, lab, range(1, n + 1))
            big = [(j + 1, int(s)) for j, s in enumerate(sizes) if s >= thresh]
            for cid, s in big:
                ys, xs = np.where(lab == cid)
                hits.append((i, s, (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))))
        if hits:
            print(f"{fn}:")
            for h in hits:
                print(f"   cell {h[0]}: white-component {h[1]}px bbox x{h[2][0]}-{h[2][2]} y{h[2][1]}-{h[2][3]}")

if __name__ == "__main__":
    main()
