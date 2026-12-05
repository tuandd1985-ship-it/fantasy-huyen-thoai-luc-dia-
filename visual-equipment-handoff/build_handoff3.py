#!/usr/bin/env python3
"""Việc 41 — stage C: contact sheet từng gói + ZIP lossless + SHA256."""
import os, glob, hashlib, zipfile
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(ROOT)

def sheet(items, out, cols=4, tw=300, th=300, title=""):
    rows = (len(items) + cols - 1) // cols
    W, H = cols * tw, rows * (th + 22) + 34
    cv = Image.new("RGB", (W, H), (24, 30, 44))
    d = ImageDraw.Draw(cv)
    d.text((10, 10), title, fill=(255, 215, 130))
    for i, (label, path) in enumerate(items):
        x, y = (i % cols) * tw, 34 + (i // cols) * (th + 22)
        try:
            im = Image.open(path).convert("RGBA")
            im.thumbnail((tw - 12, th - 12))
            bg = Image.new("RGBA", (tw - 12, th - 12), (52, 66, 88, 255))
            bg.alpha_composite(im, ((tw - 12 - im.width) // 2, (th - 12 - im.height) // 2))
            cv.paste(bg.convert("RGB"), (x + 6, y))
        except Exception as e:
            d.text((x + 10, y + 20), "ERR " + str(e)[:30], fill=(255, 120, 120))
        d.text((x + 8, y + th - 8), label[:44], fill=(230, 238, 250))
    cv.save(out)
    return out

def frame0(strip):
    im = Image.open(strip).convert("RGBA")
    return im.crop((0, 0, 768, 640))

tmp = "/tmp/v41-frames"; os.makedirs(tmp, exist_ok=True)

# --- Contact sheet 01 ---
p1 = os.path.join(ROOT, "_pkg01")
sheet([
    ("fig-swordsman-male (base, no equip)", f"{p1}/staging-videotest/fx/fig-swordsman-male.webp"),
    ("pose-swordsman-male (original art)", f"{p1}/charlayout-20261203/poses/pose-swordsman-male.png"),
    ("hero-static k34 (paperdoll)", f"{p1}/final-pack-20261203/paperdoll/hero-static/k34.webp"),
    ("idle frame 0 (front)", f"{p1}/hero-check-20261204/faces/swordsman-male__idle__k34__f0.png"),
    ("idle_side frame 0", f"{p1}/hero-check-20261204/faces/swordsman-male__idle_side__k36__f0.png"),
    ("idle_back frame 0", f"{p1}/hero-check-20261204/faces/swordsman-male__idle_back__k38__f0.png"),
    ("states QC sheet", f"{p1}/hero-check-20261204/sheets/swordsman-male-states.jpg"),
    ("identity check", f"{p1}/side-strips-check-002/identity-swordsman-male.png"),
], os.path.join(ROOT, "contact-sheet-01-HERO-BASE.png"), title="01-HERO-BASE — contact sheet")

# --- Contact sheet 02: frame 0 của 19 strip ---
p2 = os.path.join(ROOT, "_pkg02")
items = []
for f in sorted(glob.glob(p2 + "/extracted-current-build-*/swordsman-male__*.webp")):
    name = os.path.basename(f).replace("swordsman-male__", "").replace(".webp", "")
    fp = os.path.join(tmp, name + ".png"); frame0(f).save(fp)
    items.append((name, fp))
sheet(items, os.path.join(ROOT, "contact-sheet-02-HERO-ANIMATION.png"),
      cols=5, tw=260, th=260, title="02-HERO-ANIMATION — frame 0 of each strip (build videotest69defringe)")

# --- Contact sheet 03 ---
p3 = os.path.join(ROOT, "_pkg03")
fx = f"{p3}/staging-videotest/fx"
items = [("figure base", f"{fx}/fig-swordsman-male.webp")]
for slot in ["armor", "boots", "hat", "weapon"]:
    items.append((f"worn2 {slot} r3 (panel)", f"{fx}/figov-swordsman-male__{slot}-r3.webp"))
for r in range(4):
    items.append((f"in-world hat r{r}", f"{fx}/hat-swordsman-r{r}.webp"))
for slot in ["weapon", "armor", "boots", "hat", "gloves", "ring", "necklace", "talisman"]:
    items.append((f"icon {slot} r3", f"{fx}/icon-item-{slot}-r3.webp"))
sheet(items, os.path.join(ROOT, "contact-sheet-03-EQUIPMENT.png"),
      cols=5, tw=240, th=240, title="03-EQUIPMENT — worn2 (panel) + in-world hat + icons")

# --- Contact sheet 04 (đại diện trực quan của rig) ---
items = [("figure base", f"{fx}/fig-swordsman-male.webp"),
         ("in-world hat r3", f"{fx}/hat-swordsman-r3.webp"),
         ("worn2 hat r3 (panel)", f"{fx}/figov-swordsman-male__hat-r3.webp"),
         ("idle strip f0", os.path.join(tmp, "idle__k34.png")),
         ("attack strip f0", os.path.join(tmp, "attack__k40.png")),
         ("run_back strip f0", os.path.join(tmp, "run_back__k39.png"))]
sheet(items, os.path.join(ROOT, "contact-sheet-04-RIG-PIPELINE.png"),
      cols=3, tw=300, th=300, title="04-RIG-PIPELINE — rig visuals (data + scripts in ZIP)")

# --- Contact sheet 05 ---
vf = sorted(glob.glob(os.path.join(ROOT, "_pkg05", "hero-check-20261204/vframes/swordsman-male/*.jpg")))
items = [(f"video frame {os.path.basename(f)}", f) for f in vf[:: max(1, len(vf)//6)][:6]]
sheet(items, os.path.join(ROOT, "contact-sheet-05-SOURCE-VIDEO.png"),
      cols=3, tw=320, th=240, title="05-SOURCE-VIDEO — frames from video-swordsman-male.mp4")
print("contact sheets xong")

# --- ZIP ---
PKGS = [("_pkg01", "01-HERO-BASE"), ("_pkg02", "02-HERO-ANIMATION"),
        ("_pkg03", "03-EQUIPMENT"), ("_pkg04", "04-RIG-PIPELINE"),
        ("_pkg05", "05-SOURCE-VIDEO")]
MEDIA = {".webp", ".png", ".jpg", ".jpeg", ".mp4", ".gif"}
for src, name in PKGS:
    zpath = os.path.join(ROOT, name + ".zip")
    with zipfile.ZipFile(zpath, "w") as z:
        for dirpath, _, files in os.walk(os.path.join(ROOT, src)):
            for f in sorted(files):
                full = os.path.join(dirpath, f)
                arc = os.path.relpath(full, os.path.join(ROOT, src))
                ext = os.path.splitext(f)[1].lower()
                z.write(full, arc, compress_type=zipfile.ZIP_STORED if ext in MEDIA else zipfile.ZIP_DEFLATED)
        # kèm MANIFEST + contact sheet của gói
        z.write(os.path.join(ROOT, "MANIFEST.md"), "MANIFEST.md", compress_type=zipfile.ZIP_DEFLATED)
        cs = os.path.join(ROOT, f"contact-sheet-{name}.png")
        if os.path.exists(cs):
            z.write(cs, f"contact-sheet-{name}.png", compress_type=zipfile.ZIP_STORED)
    h = hashlib.sha256(open(zpath, "rb").read()).hexdigest()
    open(zpath + ".sha256", "w").write(f"{h}  {name}.zip\n")
    print(name + ".zip", os.path.getsize(zpath), "sha256:", h)
