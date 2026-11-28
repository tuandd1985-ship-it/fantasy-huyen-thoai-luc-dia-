"""Kiếm Sĩ Nam v2: frames mixing rigs (front, front+overhead arm, front+backswing arm, side, side mirrored).
Every frame = Codex parts rotated about their pivots; no drawing. Output like parts_rig (cell 768x640, feet y 620).
Usage: python kiemsi_mixed.py <front_parts_dir> <side_pack_dir> <out_dir>
"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent))
import parts_rig as pr

FIT = 0.95
FEET = {"front": ["leg_l_foot", "leg_r_foot", "leg_l_shin", "leg_r_shin", "cape", "torso"],
        "side": ["leg_l_foot", "leg_r_foot", "leg_l_shin", "leg_r_shin", "cape", "torso"]}


BACK_DIR = None


def load(front_dir, side_dir):
    front, _, cv = pr.load_parts(front_dir)
    rigs = {"front": front, "side": pr.load_parts(side_dir / "side")[0]}
    if BACK_DIR: rigs["back"] = pr.load_parts(BACK_DIR)[0]
    for v in ("overhead", "backswing"):
        rep = pr.load_parts(side_dir / "front-variants" / v)[0]
        names = {p["name"] for p in rep}
        rigs[v] = [p for p in front if p["name"] not in names] + rep
    return rigs, cv


def frame(rigs, cv, rig, rot=None, root=(0, 0), flip=False):
    parts = rigs[rig]; rot = rot or {}
    img = pr.compose(parts, rot, (root[0], 0), cv)
    fa = np.asarray(pr.compose(parts, rot, (root[0], 0), cv, only=set(FEET["side" if rig == "side" else "front"])))[..., 3]
    yy = np.nonzero(fa.max(1) > 128)[0]
    dy = int(round(620 - yy.max() + root[1])) if len(yy) else int(root[1])
    sh = Image.new("RGBA", img.size)
    if dy >= 0: sh.alpha_composite(img, (0, dy))
    else: sh.alpha_composite(img.crop((0, -dy, img.width, img.height)), (0, 0))
    if flip: sh = sh.transpose(Image.FLIP_LEFT_RIGHT)
    return pr.to_cell(sh, (pr.CELL_W / 2, pr.FEET_Y), FIT)


SW = {"arm_r_upper": 34, "arm_r_forearm": 10, "hand_r_sword": 10}          # side: sword forward, horizontal
SWB = {"arm_r_upper": -70, "arm_r_forearm": -20, "hand_r_sword": -20}      # side: sword horizontal behind
FS = {"arm_r_upper": -42, "arm_r_forearm": -14, "hand_r_sword": -10, "torso": 6, "cape": -14}   # front horizontal sweep
SLASH = {"arm_r_upper": -40, "arm_r_forearm": -12, "hand_r_sword": -8, "torso": 7, "head": 4, "arm_l_upper": -16, "cape": -12}
BK = {"arm_r_upper": 30, "arm_r_forearm": 6, "hand_r_sword": 2, "cape": 8}   # back view: sword horizontal to the right
BRA = {"leg_l_thigh": 18, "leg_l_shin": -10, "leg_r_thigh": -18, "leg_r_shin": 10, "arm_l_upper": -18, "arm_r_upper": 8, "cape": 6}
BRB = {"leg_l_thigh": -18, "leg_l_shin": 10, "leg_r_thigh": 18, "leg_r_shin": -10, "arm_l_upper": 18, "arm_r_upper": -8, "cape": -6}
RUNA = {"leg_r_thigh": -38, "leg_r_shin": 30, "leg_l_thigh": 34, "leg_l_shin": 6, "arm_l_upper": 35, "arm_r_upper": -12, "torso": 8, "cape": -18}
RUNB = {"leg_r_thigh": 34, "leg_r_shin": 6, "leg_l_thigh": -38, "leg_l_shin": 30, "arm_l_upper": -30, "arm_r_upper": 12, "torso": 8, "cape": -24}
MID = {"torso": 8, "cape": -20}

ACTIONS = {
    "idle_side": ([600, 600], None, True, [("side", {}, (0, 0)), ("side", {"head": -1.5, "cape": 3, "arm_l_upper": 3}, (0, 2))]),
    "run_side": ([90] * 6, None, True, [("side", RUNA, (0, 0)), ("side", MID, (0, -8)), ("side", RUNB, (0, 0)),
                                         ("side", MID, (0, -8)), ("side", RUNA, (0, 0)), ("side", MID, (0, -8))]),
    "attack": ([70, 80, 60, 100, 90], 2, False, [("front", {}, (0, 0)), ("backswing", {"torso": -3, "arm_l_upper": 8}, (-4, 0)),
                                                 ("front", SLASH, (26, 0)), ("front", dict(SLASH, arm_r_upper=-34), (22, 0)),
                                                 ("front", {"arm_r_upper": -12}, (8, 0))]),
    "tram_kiem": ([60, 90, 90, 50, 110, 120, 90, 90], 4, False,
                  [("front", {}, (0, 0)), ("overhead", {"torso": -4, "head": -2, "arm_l_upper": 10}, (-4, 0)),
                   ("overhead", {"torso": -6, "head": -3, "arm_l_upper": 14, "cape": 6}, (-8, 0)),
                   ("front", dict(SLASH, arm_r_upper=-20), (20, 0)), ("front", SLASH, (46, 0)), ("front", dict(SLASH, arm_r_upper=-36), (48, 0)),
                   ("front", {"arm_r_upper": -16, "torso": 2}, (20, 0)), ("front", {}, (0, 0))]),
    "kiem_vu": ([60, 80, 70, 70, 70, 70, 70, 70, 70, 100], 2, False,
                [("front", {}, (0, 0)), ("backswing", {"torso": -3, "cape": 6}, (-6, 0)), ("side", dict(SW, torso=6, cape=-18), (10, 0)),
                 ("back", BK, (12, 0)), ("side", dict(SW, torso=6, cape=-18), (12, 0), True), ("front", FS, (14, 0)),
                 ("side", dict(SW, torso=6, cape=-18), (14, 0)), ("back", BK, (14, 0)), ("side", dict(SW, torso=6, cape=-18), (12, 0), True),
                 ("front", {"arm_r_upper": -14, "cape": -4}, (6, 0))]),
    "idle_back": ([600, 600], None, True, [("back", {}, (0, 0)), ("back", {"head": 1.5, "cape": 3, "arm_l_upper": -2, "arm_r_upper": 2}, (0, 2))]),
    "run_back": ([100] * 4, None, True, [("back", BRA, (0, 0)), ("back", {"cape": 0}, (0, -6)), ("back", BRB, (0, 0)), ("back", {}, (0, -6))]),
    "dia_chan": ([80, 120, 90, 60, 160, 110, 100], 3, False,
                 [("front", {}, (0, 0)), ("overhead", {"torso": -4}, (0, -6)), ("overhead", {"torso": -6, "cape": 8}, (0, -26)),
                  ("front", {"arm_r_upper": -64, "arm_r_forearm": -30, "hand_r_sword": -24, "torso": 9, "head": 6, "arm_l_upper": -20, "cape": -16}, (14, 0)),
                  ("front", {"arm_r_upper": -66, "arm_r_forearm": -32, "hand_r_sword": -26, "torso": 10, "head": 6, "arm_l_upper": -22, "cape": -12}, (16, 0)),
                  ("front", {"arm_r_upper": -40, "arm_r_forearm": -16, "torso": 5, "cape": -6}, (8, 0)), ("front", {"arm_r_upper": -10}, (0, 0))]),
    "thien_kiem": ([90, 100, 160, 200, 80, 140, 110], 4, False,
                   [("front", {"torso": -2}, (0, 0)), ("overhead", {"head": -4}, (0, -8)), ("overhead", {"head": -6, "cape": 10}, (0, -22)),
                    ("overhead", {"head": -6, "cape": 14}, (0, -24)),
                    ("front", {"arm_r_upper": -60, "arm_r_forearm": -20, "hand_r_sword": -16, "torso": 8, "head": 5, "arm_l_upper": -18, "cape": -16}, (16, 0)),
                    ("front", {"arm_r_upper": -50, "arm_r_forearm": -16, "hand_r_sword": -12, "torso": 6, "cape": -10}, (12, 0)), ("front", {"arm_r_upper": -14}, (0, 0))]),
}


def main():
    global BACK_DIR
    fdir, sdir, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
    BACK_DIR = Path(sys.argv[4]) if len(sys.argv) > 4 else None
    rigs, cv = load(fdir, sdir); report = {"rigs": list(rigs), "fit_scale": FIT, "actions": {}}
    # overlay check of the side rig
    side_rest = np.asarray(pr.compose(rigs["side"], {}, (0, 0), cv)).astype(int)
    asm = np.asarray(Image.open(sdir / "side" / "assembled.png").convert("RGBA")).astype(int)
    report["side_overlay_px_diff"] = int((np.abs(side_rest - asm).max(-1) > 0).sum())
    if BACK_DIR:
        br = np.asarray(pr.compose(rigs["back"], {}, (0, 0), cv)).astype(int); ba = np.asarray(Image.open(BACK_DIR / "assembled.png").convert("RGBA")).astype(int)
        report["back_overlay_px_diff"] = int((np.abs(br - ba).max(-1) > 0).sum())
    BG = (78, 92, 64)
    for name, (ms, hit, loop, spec) in ACTIONS.items():
        frames = [frame(rigs, cv, s[0], s[1], s[2], s[3] if len(s) > 3 else False) for s in spec]
        S = Image.new("RGBA", (pr.CELL_W * len(frames), pr.CELL_H))
        for i, f in enumerate(frames): S.alpha_composite(f, (i * pr.CELL_W, 0))
        fn = f"kiemsi_nam_v2_{name}_{len(frames)}f.png"; S.save(out / fn, optimize=True)
        gif = []
        for i, f in enumerate(frames):
            b = Image.new("RGBA", f.size, BG + (255,)); b.alpha_composite(f); d = ImageDraw.Draw(b)
            d.line([(0, 620), (768, 620)], fill=(255, 220, 0, 90))
            if hit == i: d.text((10, 10), "HIT", fill=(255, 80, 80))
            gif.append(b.convert("RGB").resize((384, 320)))
        gif[0].save(out / f"preview_v2_{name}.gif", save_all=True, append_images=gif[1:], duration=ms, loop=0)
        report["actions"][name] = {"file": fn, "frames": len(frames), "durations_ms": ms, "hit_frame": hit, "loop": loop,
                                   "rigs_per_frame": [("side_mirrored" if len(s) > 3 and s[3] else s[0]) for s in spec],
                                   "qc": [pr.qc_cell(f) for f in frames]}
    (out / "animations_v2.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(report["side_overlay_px_diff"], report.get("back_overlay_px_diff"), {k: (v["frames"], max(q["edge_alpha_pct"] for q in v["qc"]), [q["feet_y"] for q in v["qc"]]) for k, v in report["actions"].items()})


if __name__ == "__main__":
    main()
