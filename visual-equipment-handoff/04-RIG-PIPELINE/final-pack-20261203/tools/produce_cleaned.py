#!/usr/bin/env python3
"""Production cleaning run: apply clean_white to the adjudicated strip list,
write cleaned strips to alpha-clean/cleaned/<group>/ and before/after dark
contact sheets to alpha-clean/qc/ for visual verification.
"""
import os
import subprocess
import sys
from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXTRACT = os.path.join(BASE, "alpha-clean", "extract")
DATA = os.path.join(BASE, "alpha-clean", "data-extract")
CLEANED = os.path.join(BASE, "alpha-clean", "cleaned")
QC = os.path.join(BASE, "alpha-clean", "qc")
os.makedirs(CLEANED, exist_ok=True)
os.makedirs(QC, exist_ok=True)
CLEANER = os.path.join(BASE, "tools", "clean_white.py")

JOBS = {
    "archer_male": ["attack", "attack_side", "run", "run_back", "run_right", "run_side",
                    "skill1", "skill1_side", "skill2", "skill2_side", "skill3_side"],
    "archer_female": ["run", "run_back", "run_left", "run_right", "run_side",
                      "skill1", "skill1_side", "skill2", "skill2_side", "skill3", "skill4"],
    "mage_female": ["run", "run_back", "run_left", "run_right", "run_side"],
    "mage_male": ["run_back", "run_left"],
    "mon_goblin": ["move", "attack", "hurt"],
}
BOOT_JOBS = [("data-2", "k70"), ("data-2", "k78"), ("data-2", "k62"), ("data-1", "k46")]

def dark_sheet(img, thumb_w=200):
    W, H = img.size
    n = max(1, W // 768)
    thumbs = []
    for i in range(n):
        c = img.crop((i * 768, 0, (i + 1) * 768, 640))
        b = Image.new("RGBA", (768, 640), (14, 18, 32, 255))
        b.alpha_composite(c)
        b = b.convert("RGB")
        b.thumbnail((thumb_w, int(thumb_w * 640 / 768)))
        thumbs.append(b)
    cols = min(n, 8)
    rows = (n + cols - 1) // cols
    th = thumbs[0].height
    sheet = Image.new("RGB", (cols * thumb_w, rows * th), (0, 0, 0))
    for i, t in enumerate(thumbs):
        sheet.paste(t, ((i % cols) * thumb_w, (i // cols) * th))
    return sheet

def run_one(src, dst):
    r = subprocess.run([sys.executable, CLEANER, src, dst], capture_output=True, text=True)
    print(r.stdout.strip())
    before = dark_sheet(Image.open(src).convert("RGBA"))
    after = dark_sheet(Image.open(dst).convert("RGBA"))
    pair = Image.new("RGB", (before.width, before.height + after.height + 6), (60, 60, 60))
    pair.paste(before, (0, 0))
    pair.paste(after, (0, before.height + 6))
    return pair

pairs = []
for group, states in JOBS.items():
    gdir = os.path.join(CLEANED, group)
    os.makedirs(gdir, exist_ok=True)
    for st in states:
        src = os.path.join(EXTRACT, group, "named", f"{group.replace('_', '-')}__{st}.webp")
        if not os.path.exists(src):
            # monster groups use type name without mon_ prefix in file names
        # find by suffix
            cands = [f for f in os.listdir(os.path.join(EXTRACT, group, "named")) if f.endswith(f"__{st}.webp")]
            src = os.path.join(EXTRACT, group, "named", cands[0])
        dst = os.path.join(gdir, os.path.basename(src))
        pairs.append((f"{group}/{st}", run_one(src, dst)))

for dname, key in BOOT_JOBS:
    src = os.path.join(DATA, dname, key + ".webp")
    gdir = os.path.join(CLEANED, "boot")
    os.makedirs(gdir, exist_ok=True)
    dst = os.path.join(gdir, f"{dname}_{key}.webp")
    pairs.append((f"boot/{key}", run_one(src, dst)))

# QC mega sheets: 3 pairs per sheet
for mi in range(0, len(pairs), 3):
    batch = pairs[mi:mi + 3]
    W = max(p.width for _, p in batch)
    H = sum(p.height for _, p in batch) + 20
    sheet = Image.new("RGB", (W, H), (25, 25, 25))
    y = 0
    for _, p in batch:
        sheet.paste(p, (0, y))
        y += p.height + 8
    out = os.path.join(QC, f"qc-{mi // 3}.png")
    sheet.save(out)
    print("QC sheet:", out, [n for n, _ in batch])
print("DONE", len(pairs), "strips cleaned")
