#!/usr/bin/env python3
"""Việc 41 — stage B: sao chép tài nguyên vào cây 5 gói + trích đoạn code + mapping."""
import os, re, json, glob, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(ROOT)
SNAP = "/tmp/v41-snap"

def cp(rel, pkg):
    src = os.path.join(GAME, rel)
    dst = os.path.join(ROOT, pkg, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
    return dst

def cpglob(pattern, pkg):
    out = []
    for p in sorted(glob.glob(os.path.join(GAME, pattern))):
        out.append(cp(os.path.relpath(p, GAME), pkg))
    return out

# ---------- GÓI 01: HERO BASE ----------
p1 = "_pkg01"
cp("staging-videotest/fx/fig-swordsman-male.webp", p1)
cp("charlayout-20261203/poses/pose-swordsman-male.png", p1)
cpglob("charlayout-20261203/raw/media-generation-hero-poses-grid-*.webp", p1)
cp("final-pack-20261203/paperdoll/hero-static/k34.webp", p1)
for f in ["swordsman-male-states.jpg", "swordsman-male-faces.jpg",
          "swordsman-male-faces2.jpg", "swordsman-male-ingame.jpg"]:
    p = os.path.join(GAME, "hero-check-20261204/sheets", f)
    if os.path.exists(p): cp("hero-check-20261204/sheets/" + f, p1)
cpglob("hero-check-20261204/faces/swordsman-male__idle__k34__*.png", p1)
cpglob("hero-check-20261204/faces/swordsman-male__idle_side__k36__*.png", p1)
cpglob("hero-check-20261204/faces/swordsman-male__idle_back__k38__*.png", p1)
cp("side-strips-check-002/identity-swordsman-male.png", p1)
print("pkg01:", sum(len(fs) for _, _, fs in os.walk(os.path.join(ROOT, p1))), "files")

# ---------- GÓI 03: EQUIPMENT ----------
p3 = "_pkg03"
cp("staging-videotest/fx/fig-swordsman-male.webp", p3)
cpglob("staging-videotest/fx/figov-swordsman-male__*.webp", p3)
cpglob("staging-videotest/fx/hat-swordsman-r*.webp", p3)
cpglob("staging-videotest/fx/icon-item-*.webp", p3)
cpglob("final-pack-20261203/paperdoll/overlays/swordsman-male__*.webp", p3)
cpglob("final-pack-20261203/paperdoll/items-raw/*swordsman*", p3)
cp("final-pack-20261203/icons-rarity/manifest.json", p3)
cpglob("final-pack-20261203/icons-rarity/out/icon-item-*.webp", p3)
mapping = {
 "build": "videotest69defringe",
 "rarities": [
   {"idx": 0, "id": "common", "name": "Thường", "mult": 1.0},
   {"idx": 1, "id": "rare", "name": "Hiếm", "mult": 1.35},
   {"idx": 2, "id": "epic", "name": "Sử thi", "mult": 1.85},
   {"idx": 3, "id": "legend", "name": "Huyền thoại", "mult": 2.7}],
 "itemSlots": {
   "weapon": "Vũ khí", "armor": "Áo giáp", "boots": "Giày", "ring": "Nhẫn",
   "hat": "Mũ", "gloves": "Găng Tay", "necklace": "Dây Chuyền", "talisman": "Bùa Hộ Mệnh"},
 "itemNames": {
   "weapon": [["Kiếm Sắt Thô", "Lưỡi Kiếm Cũ"], ["Kiếm Thép Lạnh", "Song Kiếm Gió"], ["Nguyệt Quang Kiếm", "Kiếm Hổ Phách"], ["Thánh Kiếm Rồng Thiêng", "Excalia Ánh Sáng"]],
   "armor": [["Áo Giáp Da", "Choàng Vải Dày"], ["Giáp Thép Chiến Binh", "Giáp Xích Bạc"], ["Giáp Vảy Rồng", "Giáp Ngọc Thạch"], ["Thiên Giáp Ánh Sáng", "Giáp Vương Giả"]],
   "boots": [["Giày Da Cũ", "Ủng Vải"], ["Giày Tốc Hành", "Ủng Thép Nhẹ"], ["Giày Bóng Gió", "Ủng Lông Vũ"], ["Thần Hành Ngoa", "Ủng Thiên Mã"]],
   "ring": [["Nhẫn Đồng", "Nhẫn Sắt"], ["Nhẫn Ngọc Lục", "Nhẫn Lam Ngọc"], ["Nhẫn Hổ Phách", "Nhẫn Ma Lực"], ["Nhẫn Vương Quyền", "Nhẫn Rồng Vàng"]],
   "hat": [["Mũ Vải Cũ", "Nón Da Thú"], ["Mũ Phù Thủy Học Việc", "Vương Miện Đồng"], ["Mũ Nguyệt Ảnh", "Mũ Lông Phượng"], ["Thiên Miện Ánh Sáng", "Mũ Rồng Thiêng"]],
   "gloves": [["Găng Vải Rách", "Găng Da Cũ"], ["Găng Thép Chiến Binh", "Găng Xích Bạc"], ["Găng Hổ Phách", "Găng Bóng Gió"], ["Thiên Thủ Găng", "Găng Vương Giả"]],
   "necklace": [["Dây Chuyền Vỏ Sò", "Vòng Cổ Đồng"], ["Dây Ngọc Lục Bảo", "Vòng Cổ Lam Ngọc"], ["Dây Chuyền Hổ Phách", "Vòng Cổ Ma Lực"], ["Dây Chuyền Rồng Vàng", "Vòng Cổ Vương Quyền"]],
   "talisman": [["Bùa Gỗ Đào", "Bùa Vải Đỏ"], ["Bùa Ngọc Thạch", "Linh Phù Bạc"], ["Bùa Hộ Mệnh Hổ Phách", "Thiên Phù Ngọc"], ["Ngự Thần Phù", "Bùa Rồng Thiêng"]]},
 "visualMapping": {
   "note": "Game KHÔNG có ảnh riêng theo từng item ID. Mọi item dùng chung ảnh theo (slot, rarity) — tên item chỉ là chữ. Đây là sự thật dữ liệu hiện hành.",
   "panel_worn2": {
     "appliesTo": "Màn Nhân Vật + Trang Bị (figure tĩnh), KHÔNG phải in-world",
     "base": "/fx/fig-<classId>-<gender>.webp (frame idle in-game)",
     "overlay": "/fx/figov-<classId>-<gender>__<slot>-r<rarityIdx>.webp",
     "slots": ["armor", "boots", "hat", "weapon"],
     "code": "pdPaintFigure() trong index.html (videotest44uiv2)"},
   "inworld_hat": {
     "appliesTo": "Trong thế giới game — lớp trang bị in-world DUY NHẤT hiện có",
     "image": "/fx/hat-<classId>-r<rarityIdx>.webp (theo PHÁI, không theo giới tính)",
     "anchor": "PD_HAT_ANCHOR[<classId>-<gender>][<animState>] = [cx, top, w] đo trong ô 768x640",
     "code": "khối FINALPACK-20261203 trong heroAnimDraw()"},
   "icons": {
     "image": "/fx/icon-item-<slot>-r<rarityIdx>.webp + bản không hậu tố (mặc định)",
     "slots": "cả 8 slot"},
   "noVisual": "gloves/ring/necklace/talisman: CHỈ có icon, không có lớp mặc (cả panel lẫn in-world). armor/boots/weapon: chỉ có lớp panel (worn2), KHÔNG có in-world."},
}
json.dump(mapping, open(os.path.join(ROOT, p3, "item-visual-mapping.json"), "w"),
          ensure_ascii=False, indent=1)
print("pkg03:", sum(len(fs) for _, _, fs in os.walk(os.path.join(ROOT, p3))), "files")

# ---------- GÓI 04: RIG + PIPELINE ----------
p4 = "_pkg04"
exdir = os.path.join(ROOT, p4, "code-excerpts-from-index.html")
os.makedirs(exdir, exist_ok=True)
idx = open(os.path.join(SNAP, "index.html"), encoding="utf-8").read()
lines = idx.split("\n")
def grab(start_anchor, end_anchor, fname, header):
    s = next(i for i, l in enumerate(lines) if start_anchor in l)
    e = next(i for i, l in enumerate(lines) if end_anchor in l and i > s)
    body = "\n".join(lines[s:e])
    open(os.path.join(exdir, fname), "w", encoding="utf-8").write(header + body + "\n")
    return len(body.split("\n"))
n1 = grab("partsAnim: {", "'swordsman-female': {", "partsAnim-swordsman-male.js",
          "/* TRÍCH từ staging-videotest/index.html (build videotest69defringe) — ASSETS.partsAnim của Kiếm Sĩ Nam. */\n")
n2 = grab("FINALPACK-20261203: mũ đang mặc", "v0.10.13: nhuộm của dải", "inworld-hat-draw.js",
          "/* TRÍCH từ index.html — khối vẽ MŨ in-world trong heroAnimDraw (lớp trang bị in-world duy nhất hiện có). */\n")
n3 = grab("PAPER-DOLL worn2", "function pdRefreshFigures", "paperdoll-worn2.js",
          "/* TRÍCH từ index.html — PAPER-DOLL worn2 (lớp mặc cho figure PANEL). */\n")
print("excerpts lines:", n1, n2, n3)
cpglob("final-pack-20261203/tools/*.py", p4)
cp("sideback-20261204/extract_pack.py", p4)
cp("final-pack-20261203/paperdoll/hat-anchors.json", p4)
for pat in ["defringe-20261205/**/*.py", "mapsplit-20261205/**/*.py"]:
    for p in glob.glob(os.path.join(GAME, pat), recursive=True):
        rel = os.path.relpath(p, GAME)
        if "node_modules" not in rel: cp(rel, p4)
cp("visual-equipment-handoff/build_handoff.py", p4)
cp("visual-equipment-handoff/build_handoff2.py", p4)
print("pkg04:", sum(len(fs) for _, _, fs in os.walk(os.path.join(ROOT, p4))), "files")

# ---------- GÓI 05: SOURCE VIDEO ----------
p5 = "_pkg05"
cp("hero-check-20261204/video-swordsman-male.mp4", p5)
cp("skill-showcase-20261130/kiem-si-nam.mp4", p5)
cp("skill-showcase-20261130/kiem-si-nam-v2.mp4", p5)
cpglob("hero-check-20261204/vframes/swordsman-male/*.jpg", p5)
print("pkg05:", sum(len(fs) for _, _, fs in os.walk(os.path.join(ROOT, p5))), "files")
