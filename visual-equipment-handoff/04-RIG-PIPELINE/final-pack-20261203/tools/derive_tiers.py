#!/usr/bin/env python3
"""Derive 4 rarity tiers of each paper-doll item from the 2 generated bases:
  r0 Thuong    = common base (as-is)
  r2 Su thi    = epic base (as-is)
  r1 Hiem      = epic base recolored purple->blue steel, gold->pale silver
  r3 Huyen thoai = epic base recolored purple->gold/orange + warm boost
Output: paperdoll/items-tier/<item>-r<tier>.webp
"""
import os
import numpy as np
from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ITEMS = os.path.join(BASE, "paperdoll", "items")
OUT = os.path.join(BASE, "paperdoll", "items-tier")
os.makedirs(OUT, exist_ok=True)

def recolor(img, mode):
    arr = np.asarray(img.convert("RGBA")).astype(np.float32)
    rgb = arr[:, :, :3]
    # PIL HSV via colorsys is slow; use matplotlib-free manual conversion
    mx = rgb.max(axis=2); mn = rgb.min(axis=2); d = mx - mn
    h = np.zeros_like(mx)
    mask = d > 0
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    idx = mask & (mx == r); h[idx] = ((g - b)[idx] / d[idx]) % 6
    idx = mask & (mx == g); h[idx] = (b - r)[idx] / d[idx] + 2
    idx = mask & (mx == b); h[idx] = (r - g)[idx] / d[idx] + 4
    h = h / 6.0  # 0..1
    s = np.where(mx > 0, d / np.maximum(mx, 1), 0)
    v = mx
    if mode == "rare":
        pur = (h > 0.68) & (h < 0.92) & (s > 0.15)
        h[pur] = h[pur] - 0.115  # purple -> blue
        s[pur] = s[pur] * 0.92
        gold = (h > 0.06) & (h < 0.17) & (s > 0.25)
        s[gold] = s[gold] * 0.45  # gold -> pale silver
        v[gold] = np.minimum(255, v[gold] * 1.07)
    elif mode == "legend":
        pur = (h > 0.68) & (h < 0.92) & (s > 0.15)
        h[pur] = 0.115 + (h[pur] - 0.68) * 0.12  # purple -> gold/orange
        s[pur] = np.minimum(1, s[pur] * 1.05)
        v[pur] = np.minimum(255, v[pur] * 1.06)
    # HSV -> RGB
    h6 = (h % 1.0) * 6
    i = np.floor(h6).astype(int)
    f = h6 - i
    p = v * (1 - s); q = v * (1 - s * f); t = v * (1 - s * (1 - f))
    out = np.zeros_like(rgb)
    for k, (rr, gg, bb) in enumerate([(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)]):
        m = i == k
        out[:, :, 0][m] = rr[m]; out[:, :, 1][m] = gg[m]; out[:, :, 2][m] = bb[m]
    out[s <= 0.001] = np.repeat(v[s <= 0.001], 3).reshape(-1, 3) if (s <= 0.001).any() else out[s <= 0.001]
    arr[:, :, :3] = out
    return Image.fromarray(arr.astype(np.uint8), "RGBA")

def main():
    names = sorted(f[:-5] for f in os.listdir(ITEMS) if f.endswith(".webp"))
    for name in names:
        base_kind = "common" if name.endswith("-common") else "epic"
        stem = name[: -len("-common")] if base_kind == "common" else name[: -len("-epic")]
        img = Image.open(os.path.join(ITEMS, name + ".webp")).convert("RGBA")
        if base_kind == "common":
            img.save(os.path.join(OUT, f"{stem}-r0.webp"), "WEBP", quality=92, method=6)
        else:
            img.save(os.path.join(OUT, f"{stem}-r2.webp"), "WEBP", quality=92, method=6)
            recolor(img, "rare").save(os.path.join(OUT, f"{stem}-r1.webp"), "WEBP", quality=92, method=6)
            recolor(img, "legend").save(os.path.join(OUT, f"{stem}-r3.webp"), "WEBP", quality=92, method=6)
        print("tiered", name)
    print("total files:", len(os.listdir(OUT)))

if __name__ == "__main__":
    main()
