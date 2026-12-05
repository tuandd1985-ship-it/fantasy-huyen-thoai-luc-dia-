#!/usr/bin/env python3
"""Composite paper-doll overlays: place tiered items onto each hero's canvas
per PLACE config -> paperdoll/overlays/<hero>__<slot>-r<tier>.webp (full
canvas, transparent elsewhere). Also renders QC previews: hero + full epic
set and hero + full common set on panel background.

Placement: (cx, cy, w, rot_deg, crop_top_frac, crop_bottom_frac)
 - item is cropped (fractions of its height), scaled to width w (height
   follows aspect), rotated, centered at (cx, cy).
Gloves: item is a PAIR; config gives two placements (left/right hand),
each using one half of the pair image.
"""
import json
import os
from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIER = os.path.join(BASE, "paperdoll", "items-tier")
STATIC = os.path.join(BASE, "paperdoll", "hero-static")
OUT = os.path.join(BASE, "paperdoll", "overlays")
os.makedirs(OUT, exist_ok=True)

HERO_KEY = {
    "swordsman-male": "k11", "swordsman-female": "k13",
    "mage-male": "k14", "mage-female": "k15",
    "archer-male": "k16", "archer-female": "k17",
}
# slot -> item stem per class
ITEM = {
    "hat": {"swordsman": "hat-swordsman", "mage": "hat-mage", "archer": "hat-archer"},
    "weapon": {"swordsman": "weapon-swordsman", "mage": "weapon-mage", "archer": "weapon-archer"},
    "armor": {"swordsman": "armor-swordsman", "mage": "armor-mage", "archer": "armor-archer"},
    "boots": {"swordsman": "boots", "mage": "boots", "archer": "boots"},
    "gloves": {"swordsman": "gloves", "mage": "gloves", "archer": "gloves"},
}

# (cx, cy, w, rot, cropTop, cropBot) in hero canvas pixels
# HAT v2: only the CROWN part of each headgear item, placed small + high on
# the head with a bottom alpha fade (see FADE) so it melts into hair/hood
# instead of swallowing the face (v1 full-item placement failed QC).
PLACE = {
    "swordsman-male": {
        "hat": (258, 66, 302, 0, 0.0, 0.60),
        "weapon": (102, 250, 478, -19, 0, 0),
        "armor": (262, 458, 316, 0, 0, 0.14),
        "boots": (270, 602, 216, 0, 0.44, 0),
    },
    "swordsman-female": {
        "hat": (285, 60, 288, 0, 0.0, 0.60),
        "weapon": (96, 218, 436, -27, 0, 0),
        "armor": (300, 448, 302, 0, 0, 0.14),
        "boots": (305, 600, 202, 0, 0.44, 0),
    },
    "mage-male": {
        "hat": (262, 96, 322, 0, 0, 0.30),
        "weapon": (413, 330, 150, -8, 0, 0),
        "armor": (272, 486, 402, 0, 0, 0.06),
        "boots": (300, 616, 192, 0, 0.44, 0),
    },
    "mage-female": {
        "hat": (272, 92, 318, 0, 0, 0.30),
        "weapon": (443, 322, 148, -6, 0, 0),
        "armor": (275, 480, 392, 0, 0, 0.06),
        "boots": (282, 606, 186, 0, 0.44, 0),
    },
    "archer-male": {
        "hat": (250, 92, 306, 0, 0, 0.58),
        "weapon": (417, 416, 138, -4, 0, 0),
        "armor": (258, 502, 300, 0, 0, 0.10),
        "boots": (255, 610, 202, 0, 0.44, 0),
    },
    "archer-female": {
        "hat": (252, 88, 300, 0, 0, 0.58),
        "weapon": (417, 420, 136, -4, 0, 0),
        "armor": (255, 496, 296, 0, 0, 0.10),
        "boots": (245, 608, 196, 0, 0.44, 0),
    },
}
FADE = {"hat": 0.38}  # bottom fraction of the placed item that fades to 0 alpha

def load_item(stem, tier):
    return Image.open(os.path.join(TIER, f"{stem}-r{tier}.webp")).convert("RGBA")

def place(canvas_size, item, spec, fade=0.0):
    cx, cy, w, rot, ct, cb = spec
    iw, ih = item.size
    y0 = int(ih * ct); y1 = int(ih * (1 - cb))
    item = item.crop((0, y0, iw, y1))
    h = int(w * item.height / item.width)
    item = item.resize((w, h), Image.Resampling.LANCZOS)
    if rot:
        item = item.rotate(rot, resample=Image.Resampling.BICUBIC, expand=True)
    if fade > 0:
        import numpy as np
        arr = np.asarray(item).astype(np.float32)
        H = arr.shape[0]
        grad = np.ones(H, dtype=np.float32)
        f0 = int(H * (1 - fade))
        grad[f0:] = np.linspace(1.0, 0.0, H - f0)
        arr[:, :, 3] *= grad[:, None]
        item = Image.fromarray(arr.astype("uint8"), "RGBA")
    layer = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
    layer.alpha_composite(item, (int(cx - item.width / 2), int(cy - item.height / 2)))
    return layer

def gloves_layer(canvas_size, item, specs):
    layer = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
    iw, ih = item.size
    halves = [item.crop((0, 0, iw // 2, ih)), item.crop((iw // 2, 0, iw, ih))]
    for i, (cx, cy, h, rot) in enumerate(specs):
        g = halves[i % 2]
        w = int(h * g.width / g.height)
        g = g.resize((w, h), Image.Resampling.LANCZOS)
        if rot:
            g = g.rotate(rot, resample=Image.Resampling.BICUBIC, expand=True)
        layer.alpha_composite(g, (int(cx - g.width / 2), int(cy - g.height / 2)))
    return layer

def build():
    manifest = []
    for hero, key in HERO_KEY.items():
        cls = hero.split("-")[0]
        base = Image.open(os.path.join(STATIC, key + ".webp")).convert("RGBA")
        size = base.size
        for slot in ["hat", "weapon", "armor", "boots"]:
            stem = ITEM[slot][cls]
            for tier in range(4):
                item = load_item(stem, tier)
                layer = place(size, item, PLACE[hero][slot], fade=FADE.get(slot, 0.0))
                name = f"{hero}__{slot}-r{tier}.webp"
                dest = os.path.join(OUT, name)
                layer.save(dest, "WEBP", quality=90, method=6)
                manifest.append({"file": name, "bytes": os.path.getsize(dest)})
        # QC previews: full common + full epic sets
        for label, tier in [("common", 0), ("epic", 2)]:
            prev = Image.new("RGBA", size, (24, 28, 44, 255))
            prev.alpha_composite(base)
            for slot in ["armor", "boots", "hat", "weapon"]:
                ov = Image.open(os.path.join(OUT, f"{hero}__{slot}-r{tier}.webp"))
                prev.alpha_composite(ov)
            prev.convert("RGB").save(os.path.join(BASE, "paperdoll", f"qc-{hero}-{label}.png"))
        print("built", hero, size)
    with open(os.path.join(BASE, "paperdoll", "overlays-manifest.json"), "w") as fh:
        json.dump(manifest, fh, indent=2)
    print("overlays:", len(manifest), "total KB:", sum(m["bytes"] for m in manifest) // 1024)

if __name__ == "__main__":
    build()
