#!/usr/bin/env python3
"""Key out the magenta background of generated item images (flood fill from
borders with tolerance), feather the edge, despill magenta, and crop to the
item bbox. Output: paperdoll/items/<name>.webp (RGBA) + contact sheet.
"""
import glob
import os
import numpy as np
from PIL import Image
from scipy import ndimage

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "paperdoll", "items-raw")
OUT = os.path.join(BASE, "paperdoll", "items")
os.makedirs(OUT, exist_ok=True)

def key_out(path):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(np.int32)
    H, W = a.shape[:2]
    # magenta-ness: r high, b high, g low
    mag = (a[:, :, 0] > 150) & (a[:, :, 2] > 150) & (a[:, :, 1] < 140) & \
          ((a[:, :, 0] - a[:, :, 1]) > 70) & ((a[:, :, 2] - a[:, :, 1]) > 70)
    # background = magenta connected to any border
    lab, n = ndimage.label(mag)
    border_labels = set(np.unique(np.concatenate([lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border_labels))
    # enclosed magenta pockets (inside bow curve, armor arm-holes): tightened
    # test so violet gems (b >> r) survive; drop components >= 250px
    tight = (np.abs(a[:, :, 0] - a[:, :, 2]) < 35) & (a[:, :, 0] > 200) & \
            (a[:, :, 2] > 200) & (a[:, :, 1] < 90) & \
            ((a[:, :, 0] - a[:, :, 1]) > 150)
    lab2, n2 = ndimage.label(tight & ~bg)
    if n2:
        sizes = ndimage.sum(tight & ~bg, lab2, range(1, n2 + 1))
        big = [j + 1 for j, s in enumerate(sizes) if s >= 250]
        if big:
            bg = bg | np.isin(lab2, big)
    alpha = np.where(bg, 0, 255).astype(np.float32)
    # feather: soften alpha by distance to bg (1px)
    dist_in = ndimage.distance_transform_edt(~bg)
    alpha = np.clip(dist_in, 0, 1.6) / 1.6 * 255.0
    alpha[bg] = 0
    # despill: for semi edge pixels, pull magenta toward neutral
    out = a.astype(np.float32)
    edge = (alpha > 0) & (alpha < 255)
    spill = edge & (out[:, :, 0] > out[:, :, 1] + 30) & (out[:, :, 2] > out[:, :, 1] + 30)
    out[spill, 0] = out[spill, 1] + 20
    out[spill, 2] = out[spill, 1] + 20
    rgba = np.dstack([out, alpha]).astype(np.uint8)
    img = Image.fromarray(rgba, "RGBA")
    bbox = img.getbbox()
    return img.crop(bbox) if bbox else img

def main():
    thumbs = []
    for path in sorted(glob.glob(os.path.join(RAW, "media-generation-*.webp"))):
        stem = os.path.basename(path)
        name = stem[len("media-generation-"):].split("-0-")[0]
        img = key_out(path)
        dest = os.path.join(OUT, name + ".webp")
        img.save(dest, "WEBP", quality=92, method=6)
        print(name, img.size, os.path.getsize(dest))
        t = Image.new("RGBA", (300, 300), (22, 27, 44, 255))
        c = img.copy(); c.thumbnail((280, 280))
        t.alpha_composite(c, ((300 - c.width) // 2, (300 - c.height) // 2))
        thumbs.append(t.convert("RGB"))
    cols = 6
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 300, rows * 300), (0, 0, 0))
    for i, t in enumerate(thumbs):
        sheet.paste(t, ((i % cols) * 300, (i // cols) * 300))
    sheet.save(os.path.join(BASE, "paperdoll", "items-contact.png"))
    print("contact sheet saved,", len(thumbs), "items")

if __name__ == "__main__":
    main()
