#!/usr/bin/env python3
"""Compute in-world hat anchors per (hero, state) from the strip sheets and
generate the in-world hat fx images (crown crop + bottom fade).

Anchor per state (cell coords 768x640), median across frames:
  cx   = head-band centroid x
  top  = head top y (first sustained wide row)
  w    = head band max width
Boot idle strips (front idle) come from data-extract keys.
Output: paperdoll/hat-anchors.json + paperdoll/hat-fx/hat-<class>-r<t>.webp
"""
import json
import os
import statistics
import numpy as np
from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXTRACT = os.path.join(BASE, "alpha-clean", "extract")
DATA = os.path.join(BASE, "alpha-clean", "data-extract")
TIER = os.path.join(BASE, "paperdoll", "items-tier")
HATFX = os.path.join(BASE, "paperdoll", "hat-fx")
os.makedirs(HATFX, exist_ok=True)

GROUPS = {  # pack group -> heroKey
    "swordsman_male": "swordsman-male", "swordsman_female": "swordsman-female",
    "mage_male": "mage-male", "mage_female": "mage-female",
    "archer_male": "archer-male", "archer_female": "archer-female",
}
BOOT_IDLE = {  # heroKey -> (data dir, key) front idle strip
    "swordsman-male": ("data-1", "k34"), "swordsman-female": ("data-1", "k46"),
    "mage-male": ("data-2", "k54"), "mage-female": ("data-2", "k62"),
    "archer-male": ("data-2", "k70"), "archer-female": ("data-2", "k78"),
}
CROP_BOT = {"swordsman": 0.60, "mage": 0.30, "archer": 0.58}

def measure(img):
    a = np.asarray(img.convert("RGBA"))[:, :, 3] > 40
    H, W = a.shape
    n = max(1, W // 768)
    tops, cxs, ws = [], [], []
    for i in range(n):
        cell = a[:, i * 768:(i + 1) * 768]
        widths = cell.sum(axis=1)
        top = None
        for y in range(0, H - 16):
            if widths[y] >= 100 and widths[y:y + 16].mean() >= 90:
                top = y
                break
        if top is None:
            continue
        band = cell[top:top + 150]
        bw = band.sum(axis=1)
        w = int(bw.max())
        ys, xs = np.nonzero(band)
        cx = float(xs.mean()) if len(xs) else 384.0
        tops.append(top); cxs.append(cx); ws.append(w)
    if not tops:
        return None
    return {"cx": round(statistics.median(cxs)), "top": round(statistics.median(tops)),
            "w": round(statistics.median(ws)), "frames": len(tops)}

anchors = {}
for group, hero in GROUPS.items():
    anchors[hero] = {}
    d = os.path.join(EXTRACT, group, "named")
    for f in sorted(os.listdir(d)):
        if not f.endswith(".webp"):
            continue
        state = f[:-5].split("__", 1)[1]
        m = measure(Image.open(os.path.join(d, f)))
        if m:
            anchors[hero][state] = m
    dd, key = BOOT_IDLE[hero]
    m = measure(Image.open(os.path.join(DATA, dd, key + ".webp")))
    if m:
        anchors[hero]["idle"] = m
    print(hero, {k: (v["cx"], v["top"], v["w"]) for k, v in anchors[hero].items()})

with open(os.path.join(BASE, "paperdoll", "hat-anchors.json"), "w") as fh:
    json.dump(anchors, fh, indent=1)

# hat fx: crown crop + bottom fade, width 220
for cls, cb in CROP_BOT.items():
    for t in range(4):
        img = Image.open(os.path.join(TIER, f"hat-{cls}-r{t}.webp")).convert("RGBA")
        iw, ih = img.size
        img = img.crop((0, 0, iw, int(ih * (1 - cb))))
        w = 220
        img = img.resize((w, int(w * img.height / img.width)), Image.Resampling.LANCZOS)
        arr = np.asarray(img).astype(np.float32)
        H = arr.shape[0]
        grad = np.ones(H, dtype=np.float32)
        f0 = int(H * 0.62)
        grad[f0:] = np.linspace(1.0, 0.0, H - f0)
        arr[:, :, 3] *= grad[:, None]
        out = Image.fromarray(arr.astype("uint8"), "RGBA")
        dest = os.path.join(HATFX, f"hat-{cls}-r{t}.webp")
        out.save(dest, "WEBP", quality=90, method=6)
        print("hatfx", dest, os.path.getsize(dest))
print("DONE")
