#!/usr/bin/env python3
"""For each candidate strip: clean to temp, render sheet of frames on dark
background with REMOVED pixels painted red. Output one PNG per strip into
alpha-clean/adjudicate/. Visual pass/fail per strip is decided by a human.
"""
import os
import subprocess
import sys
import numpy as np
from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXTRACT = os.path.join(BASE, "alpha-clean", "extract")
OUTD = os.path.join(BASE, "alpha-clean", "adjudicate")
os.makedirs(OUTD, exist_ok=True)
CLEANER = os.path.join(BASE, "tools", "clean_white.py")

CANDIDATES = {
    "archer_female": ["run", "run_back", "run_left", "run_right", "run_side", "skill1", "skill1_side", "skill2", "skill2_side", "skill3", "skill4"],
    "archer_male": ["attack", "attack_side", "run", "run_back", "run_right", "run_side", "skill1", "skill1_side", "skill2", "skill2_side", "skill3_side"],
    "mage_female": ["attack", "run", "run_back", "run_left", "run_right", "run_side", "skill1_side", "skill2", "skill2_side", "skill3", "skill4_side"],
    "mage_male": ["run_back", "run_left", "skill1", "skill1_side", "skill2_side", "skill3_side"],
    "mon_bat": ["hurt"],
    "mon_fireDragon": ["attack", "hurt"],
    "mon_goblin": ["attack", "hurt", "move"],
    "mon_goblinArcher": ["attack", "hurt", "move"],
    "mon_goblinShaman": ["attack"],
    "mon_iceWolf": ["attack"],
}

def sheet_for(group, state):
    named = os.path.join(EXTRACT, group, "named")
    files = [f for f in os.listdir(named) if f.endswith(f"__{state}.webp")]
    if not files:
        print("MISSING", group, state); return
    src = os.path.join(named, files[0])
    tmp = "/tmp/cleaned.webp"
    r = subprocess.run([sys.executable, CLEANER, src, tmp], capture_output=True, text=True)
    orig = Image.open(src).convert("RGBA")
    cln = Image.open(tmp).convert("RGBA")
    oa = np.asarray(orig).astype(np.int32)[:, :, 3]
    ca = np.asarray(cln).astype(np.int32)[:, :, 3]
    removed = (oa - ca) > 0
    W, H = orig.size
    n = W // 768
    disp = np.asarray(orig).copy()
    disp[removed] = [255, 40, 40, 255]
    disp_img = Image.fromarray(disp.astype(np.uint8), "RGBA")
    thumbs = []
    for i in range(n):
        c = disp_img.crop((i * 768, 0, (i + 1) * 768, 640))
        b = Image.new("RGBA", (768, 640), (14, 18, 32, 255))
        b.alpha_composite(orig.crop((i * 768, 0, (i + 1) * 768, 640)))
        b.alpha_composite(Image.new("RGBA", (768, 640), (0, 0, 0, 0)))
        # red overlay: paste disp where removed
        red = Image.new("RGBA", (768, 640), (0, 0, 0, 0))
        rd = np.array(red)
        m = removed[:, i * 768:(i + 1) * 768]
        rd[m] = [255, 40, 40, 255]
        b.alpha_composite(Image.fromarray(rd.astype(np.uint8), "RGBA"))
        b = b.convert("RGB"); b.thumbnail((220, 183))
        thumbs.append(b)
    cols = min(n, 8)
    rows = (n + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 220, rows * 183), (0, 0, 0))
    for i, t in enumerate(thumbs):
        sheet.paste(t, ((i % cols) * 220, (i // cols) * 183))
    out = os.path.join(OUTD, f"{group}__{state}.png")
    sheet.save(out)
    print(out, r.stdout.strip().split(": removed=")[-1][:40])

if __name__ == "__main__":
    for group, states in CANDIDATES.items():
        for st in states:
            sheet_for(group, st)
