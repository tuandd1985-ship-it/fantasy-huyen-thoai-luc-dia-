#!/usr/bin/env python3
"""Scan sprite strips (768x640 cells) for baked white background / white fringe.

For each cell reports:
  opWhite  = opaque (a>200) near-white pixels (r,g,b all >= 242)
  halo     = semi-transparent (10<a<=200) near-white pixels touching opaque content
  cornerOp = max alpha among the 4 corner 24x24 patches (white box detection)
Usage: scan_white.py <dir-of-named-strips> [--cw 768] [--ch 640]
"""
import os
import sys
import numpy as np
from PIL import Image

def scan(path, cw, ch):
    im = Image.open(path).convert("RGBA")
    W, H = im.size
    arr = np.asarray(im).astype(np.int32)
    n = W // cw
    rows = []
    for i in range(n):
        cell = arr[0:ch, i * cw:(i + 1) * cw]
        a = cell[:, :, 3]
        rgb = cell[:, :, :3]
        near_white = (rgb[:, :, 0] >= 242) & (rgb[:, :, 1] >= 242) & (rgb[:, :, 2] >= 242)
        op_white = int((near_white & (a > 200)).sum())
        content = a > 200
        # halo: semi-transparent near-white pixels within 2px of opaque content
        from scipy.ndimage import binary_dilation
        near = binary_dilation(content, iterations=2)
        halo = int((near_white & (a > 10) & (a <= 200) & near).sum())
        corners = []
        for (y0, x0) in [(0, 0), (0, cw - 24), (ch - 24, 0), (ch - 24, cw - 24)]:
            corners.append(int(a[y0:y0 + 24, x0:x0 + 24].max()))
        rows.append((i, op_white, halo, max(corners), int(content.sum())))
    return rows

def main():
    root = sys.argv[1]
    cw = int(sys.argv[sys.argv.index("--cw") + 1]) if "--cw" in sys.argv else 768
    ch = int(sys.argv[sys.argv.index("--ch") + 1]) if "--ch" in sys.argv else 640
    try:
        import scipy  # noqa
    except ImportError:
        print("NO_SCIPY")
        return
    for fn in sorted(os.listdir(root)):
        if not fn.endswith((".webp", ".png")):
            continue
        rows = scan(os.path.join(root, fn), cw, ch)
        bad = [r for r in rows if r[1] > 60 or r[2] > 120 or r[3] > 200]
        flag = "  <-- SUSPECT" if bad else ""
        tot_ow = sum(r[1] for r in rows)
        tot_halo = sum(r[2] for r in rows)
        print(f"{fn}: cells={len(rows)} opaqueWhite={tot_ow} halo={tot_halo}{flag}")
        for r in bad:
            print(f"    cell {r[0]}: opaqueWhite={r[1]} halo={r[2]} cornerMaxAlpha={r[3]} content={r[4]}")

if __name__ == "__main__":
    main()
