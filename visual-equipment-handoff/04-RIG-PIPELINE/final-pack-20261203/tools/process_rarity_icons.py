#!/usr/bin/env python3
"""Crop rarity icon grids (4 cols x 2 rows) -> fx-style 192x192 WebP icons.
Row 0 = slot A rarities 0..3, row 1 = slot B rarities 0..3.
Output: icons-rarity/out/icon-item-<slot>-r<rarity>.webp + contact sheet + manifest.
"""
import glob
import json
import os
from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "icons-rarity", "raw")
OUT = os.path.join(BASE, "icons-rarity", "out")
os.makedirs(OUT, exist_ok=True)

GRIDS = [
    ("grid-r1-weapon-armor", "weapon", "armor"),
    ("grid-r2-boots-ring", "boots", "ring"),
    ("grid-r3-hat-gloves", "hat", "gloves"),
    ("grid-r4-necklace-talisman", "necklace", "talisman"),
]

manifest = []
for tag, slot_a, slot_b in GRIDS:
    files = glob.glob(os.path.join(RAW, f"media-generation-{tag}-0-*.webp"))
    assert files, tag
    im = Image.open(files[0]).convert("RGB")
    W, H = im.size
    cw, ch = W // 4, H // 2
    inset = max(6, int(min(cw, ch) * 0.045))
    for row, slot in enumerate([slot_a, slot_b]):
        for rar in range(4):
            cell = im.crop((rar * cw + inset, row * ch + inset,
                            (rar + 1) * cw - inset, (row + 1) * ch - inset))
            cell = cell.resize((192, 192), Image.Resampling.LANCZOS)
            name = f"icon-item-{slot}-r{rar}.webp"
            dest = os.path.join(OUT, name)
            cell.save(dest, "WEBP", quality=84, method=6)
            manifest.append({"id": f"item-{slot}-r{rar}", "file": name,
                             "bytes": os.path.getsize(dest)})
    print(tag, im.size, "cell", cw, ch)

# contact sheet: rows = slots, cols = rarities
slots = ["weapon", "armor", "boots", "ring", "hat", "gloves", "necklace", "talisman"]
sheet = Image.new("RGB", (4 * 192, 8 * 192), (10, 20, 35))
for r, slot in enumerate(slots):
    for c in range(4):
        img = Image.open(os.path.join(OUT, f"icon-item-{slot}-r{c}.webp"))
        sheet.paste(img, (c * 192, r * 192))
sheet.save(os.path.join(BASE, "icons-rarity", "contact-rarity.png"))
with open(os.path.join(BASE, "icons-rarity", "manifest.json"), "w") as fh:
    json.dump(manifest, fh, indent=2)
print("icons:", len(manifest), "total bytes:", sum(m["bytes"] for m in manifest))
