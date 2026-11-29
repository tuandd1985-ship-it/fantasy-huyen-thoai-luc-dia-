"""Motions for Codex grassland rigs (goblin, wolf, goblinArcher, goblinShaman). + = clockwise on screen.
Humanoids face the viewer: right hand = viewer-left. Wolf faces right; leg rot - = foot forward.
One key per frame (frame i shows key i exactly), loops close on key 0 -> no easing pause, no seam.
z override -1e9 hides a part in that frame (arrow after release)."""
import json, math
from pathlib import Path

T = Path(__file__).parent
HIDE = -1e9


def frames(ms, poses, roots=None, hit=None, loop=False, z=None, event=None):
    keys, t = [], 0
    for i, p in enumerate(poses):
        k = {"t": t, "rot": p}
        if roots and roots[i]: k["root"] = roots[i]
        if z and z[i]: k["z"] = z[i]
        keys.append(k); t += ms[i]
    keys.append(dict(keys[0], t=t) if loop else {"t": t, "rot": {}})
    a = {"loop": loop, "frames_ms": ms, "hit_frame": hit, "keys": keys}
    if event is not None: a["event_frame"] = event
    return a


def cyc(n, f):
    return [f(2 * math.pi * i / n) for i in range(n)]


def r(d): return {k: round(v, 1) for k, v in d.items() if abs(v) > 0.05}


def walk(n, ms, tilt, kick, arm, bob, extra=lambda ph: {}):
    """Front-view waddle with whole-limb legs: torso tilt lifts one hip, that leg kicks out; stance leg stays vertical."""
    def pose(ph):
        s = math.sin(ph); T_ = -tilt * s           # s>0: torso tilts ccw -> viewer-right hip (leg_l) rises
        d = {"torso": T_, "head": -0.6 * T_, "leg_l": -T_ - kick * max(0, s), "leg_r": -T_ + kick * max(0, -s),
             "arm_r_upper": arm * s, "arm_l_upper": arm * s}
        d.update(extra(ph)); return r(d)
    return frames([ms] * n, cyc(n, pose), cyc(n, lambda ph: [0, round(-bob * abs(math.sin(ph)), 1)]), loop=True)


def hurt(p, ms=(80, 110, 110, 100)):
    half = {k: round(v * 0.45, 1) for k, v in p.items()}
    return frames(list(ms), [{}, p, half, {k: round(v * 0.15, 1) for k, v in p.items()}], [None, [-14, -4], [-7, 0], [-2, 0]])


M = {}
# ---------------- Goblin: kiem ngan tay phai ----------------
M["goblin"] = {"ground": ["leg_l", "leg_r"], "actions": {
    "idle": frames([260] * 4, cyc(4, lambda ph: r({"head": 2 * math.sin(ph), "scarf": 3 * math.sin(ph + 0.8), "arm_r_upper": 2 * math.sin(ph),
                                                    "arm_l_upper": -2 * math.sin(ph), "weapon": 1.5 * math.sin(ph)})),
                   cyc(4, lambda ph: [0, round(-1.5 + 1.5 * math.cos(ph), 1)]), loop=True),
    "move": walk(8, 95, 7, 8, 9, 5, lambda ph: {"scarf": 5 * math.sin(ph + 1), "weapon": -3 * math.sin(ph)}),
    # lay da (gio kiem) -> chem cheo xuong (hit 3) -> theo da -> thu
    "attack": frames([80, 110, 90, 60, 100, 110, 90],
                     [{}, {"arm_r_upper": 26, "arm_r_forearm": 10, "weapon": -16, "torso": -3, "head": -2, "scarf": 3},
                      {"arm_r_upper": 42, "arm_r_forearm": 14, "weapon": -26, "torso": -5, "head": -3, "arm_l_upper": -6, "scarf": 5},
                      {"arm_r_upper": -10, "arm_r_forearm": -8, "weapon": -8, "torso": 4, "head": 3, "scarf": -3},
                      {"arm_r_upper": -34, "arm_r_forearm": -24, "weapon": -18, "torso": 7, "head": 4, "arm_l_upper": 8, "scarf": -6},
                      {"arm_r_upper": -26, "arm_r_forearm": -16, "weapon": -12, "torso": 4, "head": 2, "scarf": -3},
                      {"arm_r_upper": -8, "arm_r_forearm": -4, "torso": 1}], hit=3),
    "hurt": hurt({"head": -12, "torso": -6, "arm_r_upper": 14, "arm_l_upper": -14, "scarf": 8})}}

# ---------------- Soi: chay 4 chan cheo, thu nguoi roi vo ----------------
def wolf_run(ph):
    c, s = math.cos(ph), math.sin(ph)
    return r({"front_r": -26 * c, "rear_l": -22 * c, "front_l": 26 * c, "rear_r": 22 * c,
              "body": 2.5 * math.sin(2 * ph), "head": -2 * math.sin(2 * ph), "tail": 10 * s})


M["wolf"] = {"ground": ["front_l", "front_r", "rear_l", "rear_r"], "actions": {
    "idle": frames([240] * 4, cyc(4, lambda ph: r({"head": 2 * math.sin(ph), "tail": 7 * math.sin(ph + 0.6)})),
                   cyc(4, lambda ph: [0, round(-1.5 + 1.5 * math.cos(ph), 1)]), loop=True),
    "move": frames([75] * 8, cyc(8, wolf_run), cyc(8, lambda ph: [0, round(-6 * abs(math.sin(ph)), 1)]), loop=True),
    # thu nguoi (chan chum, cui dau) -> bat nhay -> vo (hit 3, dau cui can) -> tiep dat -> ve
    "attack": frames([90, 130, 70, 90, 110, 100, 90],
                     [{}, {"front_r": -16, "front_l": -16, "rear_r": 18, "rear_l": 18, "head": 10, "tail": -10},
                      {"front_r": -40, "front_l": -34, "rear_r": 30, "rear_l": 28, "body": -8, "head": 4, "tail": 12},
                      {"front_r": -50, "front_l": -44, "rear_r": 36, "rear_l": 32, "body": -2, "head": 14, "tail": 16},
                      {"front_r": -12, "front_l": -8, "rear_r": 14, "rear_l": 12, "body": 3, "head": 12, "tail": 4},
                      {"front_r": -6, "front_l": -4, "rear_r": 6, "rear_l": 6, "head": 6, "tail": -4}, {"head": 2}],
                     [None, [-8, 0], [18, -34], [44, -26], [40, 0], [26, 0], [10, 0]], hit=3),
    "hurt": hurt({"head": -14, "body": -5, "tail": -14, "front_r": 10, "front_l": 8})}}

# ---------------- Cung thu: giu cung, nang cung, ngam, nha ten ----------------
AIM = {"arm_r_upper": 60, "arm_r_forearm": 30, "bow": -90, "head": -3}
M["goblinArcher"] = {"ground": ["leg_l", "leg_r"], "actions": {
    "idle": frames([260] * 4, cyc(4, lambda ph: r({"head": 1.5 * math.sin(ph), "cape": 3 * math.sin(ph + 0.7), "hood": -1 * math.sin(ph),
                                                    "bow": 1.5 * math.sin(ph), "arrow": -2 * math.sin(ph), "quiver": 1.5 * math.sin(ph + 1)})),
                   cyc(4, lambda ph: [0, round(-1.5 + 1.5 * math.cos(ph), 1)]), loop=True),
    "move": walk(8, 95, 6, 7, 5, 5, lambda ph: {"cape": 5 * math.sin(ph + 1), "quiver": 4 * math.sin(ph), "bow": -4 * math.sin(ph),
                                                 "arrow": 4 * math.sin(ph), "hood": -2 * math.sin(ph)}),
    # nang cung -> dat ten -> keo/ngam (giu) -> nha ten (event 4, ten an) -> thu cung
    "attack": frames([90, 110, 110, 160, 70, 120, 100],
                     [{}, dict(AIM), dict(AIM, arm_l_upper=50, arm_l_forearm=40, arrow=-20),
                      dict(AIM, arm_l_upper=70, arm_l_forearm=50, arrow=-30, head=-4, cape=3),
                      dict(AIM, arm_l_upper=40, arm_l_forearm=10, head=-2, cape=-3),
                      {"arm_r_upper": 30, "arm_r_forearm": 14, "bow": -44, "arm_l_upper": 14},
                      {"arm_r_upper": 8, "bow": -10}],
                     z=[None, None, None, None, {"arrow": HIDE}, {"arrow": HIDE}, None], hit=4, event=4),
    "hurt": hurt({"head": -12, "torso": -5, "arm_r_upper": 12, "arm_l_upper": -12, "cape": 8, "hood": -4})}}

# ---------------- Shaman: buoc cham, tu phep tay trai, dua truong ----------------
M["goblinShaman"] = {"ground": ["leg_l", "leg_r"], "actions": {
    "idle": frames([300] * 4, cyc(4, lambda ph: r({"head": 1.5 * math.sin(ph), "hat": -1 * math.sin(ph), "cape": 3 * math.sin(ph + 0.7),
                                                    "staff": 1.5 * math.sin(ph), "arm_l_forearm": -4 * math.sin(ph), "collar": 1.5 * math.sin(ph + 0.4)})),
                   cyc(4, lambda ph: [0, round(-1.5 + 1.5 * math.cos(ph), 1)]), loop=True),
    "move": walk(8, 120, 5, 6, 4, 4, lambda ph: {"cape": 4 * math.sin(ph + 1), "staff": -3 * math.sin(ph), "hat": -1.5 * math.sin(ph),
                                                  "collar": 2 * math.sin(ph + 0.5)}),
    # tay trai tu phep (giu) -> nghieng truong lay da -> dam truong ra trai (event 4 = phong phep) -> thu
    "attack": frames([100, 130, 140, 90, 130, 120, 110],
                     [{}, {"arm_l_upper": -40, "arm_l_forearm": -35, "head": -2},
                      {"arm_l_upper": -55, "arm_l_forearm": -45, "arm_r_upper": 6, "arm_r_forearm": 3, "staff": 8, "head": -3, "cape": 3},
                      {"arm_l_upper": -58, "arm_l_forearm": -48, "arm_r_upper": 10, "arm_r_forearm": 5, "staff": 12, "torso": -2, "head": -4, "cape": 4},
                      {"arm_l_upper": -30, "arm_l_forearm": -30, "arm_r_upper": 30, "arm_r_forearm": 10, "staff": -70, "torso": 4, "head": 3, "cape": -4},
                      {"arm_l_upper": -20, "arm_l_forearm": -20, "arm_r_upper": 24, "arm_r_forearm": 8, "staff": -54, "torso": 3, "head": 2, "cape": -3},
                      {"arm_r_upper": 8, "arm_r_forearm": 2, "staff": -16, "torso": 1}], hit=4, event=4),
    "hurt": hurt({"head": -12, "torso": -5, "arm_r_upper": 10, "arm_l_upper": -12, "cape": 8, "hat": -4})}}

if __name__ == "__main__":
    (T / "monsters").mkdir(exist_ok=True)
    for mid, m in M.items():
        out = {"prefix": mid, "native": True, "fit_scale": 0.95, "ground_parts": m["ground"], "actions": m["actions"]}
        (T / f"monsters/motions_{mid}.json").write_text(json.dumps(out, indent=1))
    print("ok", list(M))
