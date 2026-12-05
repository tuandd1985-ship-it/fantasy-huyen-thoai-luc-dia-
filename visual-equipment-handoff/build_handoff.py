#!/usr/bin/env python3
"""Việc 41 — trích xuất + đóng gói bàn giao Visual Equipment Core (Kiếm Sĩ Nam).
Chỉ ĐỌC staging (snapshot trước), không sửa game. Chạy từ thư mục game."""
import re, os, sys, json, base64, shutil, hashlib
from io import BytesIO
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))          # visual-equipment-handoff/
GAME = os.path.dirname(ROOT)                                 # game-danh-quai-fantasy/
SNAP = "/tmp/v41-snap"
STG = os.path.join(GAME, "staging-videotest")

# ---------- 1. Snapshot các file staging cần đọc ----------
os.makedirs(SNAP, exist_ok=True)
need = ["index.html", "pack-hero_swordsman_male.js", "pack-hero_swordsman_female.js",
        "assets-data-1.js"]
for f in need:
    shutil.copy2(os.path.join(STG, f), os.path.join(SNAP, f))
idx = open(os.path.join(SNAP, "index.html"), encoding="utf-8").read()
build = re.search(r"BUILD = '(videotest[^']+)'", idx).group(1)
pack_md5 = hashlib.md5(open(os.path.join(SNAP, "pack-hero_swordsman_male.js"), "rb").read()).hexdigest()
print("BUILD:", build, "| pack-hero_swordsman_male.md5:", pack_md5)

# ---------- 2. Trích xuất strips Kiếm Sĩ Nam từ pack hiện hành ----------
CFG = {  # chép từ ASSETS.partsAnim['swordsman-male'] trong index.html bản hiện hành
 "idle":        dict(key="k34",  dur=[600, 600]),
 "run":         dict(key="k35",  dur=[35]*16),
 "idle_side":   dict(key="k36",  dur=[600, 600]),
 "run_side":    dict(key="k37",  dur=[70]*8),
 "run_left":    dict(key="k970", dur=[35]*16),
 "run_right":   dict(key="k47",  dur=[35]*16),
 "idle_back":   dict(key="k38",  dur=[600, 600]),
 "run_back":    dict(key="k39",  dur=[25]*16),
 "attack":      dict(key="k40",  dur=[70, 80, 60, 100, 90], hit=2),
 "hurt":        dict(key="k41",  dur=[80, 110, 110]),
 "skill1":      dict(key="k42",  dur=[60, 90, 90, 50, 110, 120, 90, 90], hit=4),
 "skill2":      dict(key="k43",  dur=[60, 80, 70, 70, 70, 70, 70, 70, 70, 100], hit=2),
 "skill3":      dict(key="k44",  dur=[80, 120, 90, 60, 160, 110, 100], hit=3, perFrame=True),
 "skill4":      dict(key="k45",  dur=[90, 100, 160, 200, 80, 140, 110], hit=4, perFrame=True),
 "attack_side": dict(key="k940", dur=[70, 80, 60, 100, 90], hit=2),
 "skill1_side": dict(key="k941", dur=[60, 90, 90, 50, 110, 120, 90, 90], hit=4),
 "skill2_side": dict(key="k942", dur=[60, 80, 70, 70, 70, 70, 70, 70, 70, 100], hit=2),
 "skill3_side": dict(key="k943", dur=[80, 120, 90, 60, 160, 110, 100], hit=3, perFrame=True),
 "skill4_side": dict(key="k944", dur=[90, 100, 160, 200, 80, 140, 110], hit=4, perFrame=True),
}
entries = {}
for f in need[1:]:
    src = open(os.path.join(SNAP, f), encoding="utf-8").read()
    for k, v in re.findall(r'__A\.(k\d+)\s*=\s*"(data:image/webp;base64,[^"]+)"', src):
        entries.setdefault(k, (v, f))

P02 = os.path.join(ROOT, "_pkg02", "extracted-current-build-" + build)
os.makedirs(P02, exist_ok=True)
report = {}
for anim, c in CFG.items():
    k = c["key"]
    if k not in entries:
        report[anim] = "MISSING " + k; continue
    data, srcfile = entries[k]
    raw = base64.b64decode(data.split(",", 1)[1])
    im = Image.open(BytesIO(raw))
    frames = im.size[0] // 768
    name = f"swordsman-male__{anim}__{k}.webp"
    open(os.path.join(P02, name), "wb").write(raw)
    report[anim] = dict(key=k, file=name, size=list(im.size), mode=im.mode,
                        frames_measured=frames, dur_frames=len(c["dur"]),
                        dur_match=(frames == len(c["dur"])), src_pack=srcfile,
                        bytes=len(raw))
    print(anim, k, im.size, "frames:", frames, "dur:", len(c["dur"]),
          "MATCH" if frames == len(c["dur"]) else "** MISMATCH **")

# ---------- 3. Dữ liệu rig: PD_HAT_ANCHOR + partsAnim JSON ----------
m = re.search(r"const PD_HAT_ANCHOR = (\{.*?\});", idx, re.S)
hat_anchor = json.loads(m.group(1))
P04 = os.path.join(ROOT, "_pkg04", "rig-data")
os.makedirs(P04, exist_ok=True)
json.dump(hat_anchor, open(os.path.join(P04, "PD_HAT_ANCHOR.json"), "w"),
          ensure_ascii=False, indent=1)
parts_json = {
  "hero": "swordsman-male", "build": build,
  "cell": {"w": 768, "h": 640, "foot_anchor_y": 620,
           "note": "Neo chân y=620 trong ô 768x640; tỉ lệ vẽ 640/476 (chiều cao ô / chiều cao hiển thị chuẩn). run/run_back/run_left/run_right chọn khung theo quãng đường (walkPh), không theo đồng hồ."},
  "directions": {
    "front": ["idle", "run", "attack", "hurt", "skill1", "skill2", "skill3", "skill4"],
    "side_right": ["idle_side", "run_side", "attack_side", "skill1_side", "skill2_side", "skill3_side", "skill4_side"],
    "side_left": "lật ngang (faceS=-1) từ dải bên phải — không có strip riêng, NGOẠI TRỪ run_left là strip thật từ video",
    "back": ["idle_back", "run_back"],
    "missing": ["attack_back", "hurt_back", "skill1-4_back", "hurt_side", "idle_left riêng"]},
  "anims": {a: dict(src_key=c["key"], dur_ms=c["dur"], frames=len(c["dur"]),
                    hit_frame=c.get("hit"), perFrame=bool(c.get("perFrame", False)),
                    total_ms=sum(c["dur"])) for a, c in CFG.items()},
  "strip_measurements": report,
}
json.dump(parts_json, open(os.path.join(P04, "partsAnim-swordsman-male.json"), "w"),
          ensure_ascii=False, indent=1)
json.dump(parts_json, open(os.path.join(P02, "animation-data.json"), "w"),
          ensure_ascii=False, indent=1)
print("rig JSON xong. Mismatch:", [a for a, r in report.items()
      if isinstance(r, dict) and not r["dur_match"]])
