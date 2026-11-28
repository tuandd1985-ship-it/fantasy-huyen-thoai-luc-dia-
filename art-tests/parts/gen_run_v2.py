"""Run cycle v2 for the 6 hero part rigs: 8 evenly spaced frames per cycle (one key per frame, so no easing pauses).
Poses come from the existing A/B run keys: v(phi) = mid + amp*cos(phi); the swinging leg's shin tucks at the passing
pose; body bobs once per STEP (twice per cycle); cape flutters at step rate. Female sets add hair lag.
Usage: python gen_run_v2.py   -> tools/motions_run2_<hero>.json
"""
import json, math, copy
from pathlib import Path
from gen_hero_motions import with_hair, HAIR

T = Path(__file__).parent
N, MS, LIFT, BOB = 8, 70, 22, 7


def cycle(A, B):
    keys = []
    for i in range(N):
        ph = 2 * math.pi * i / N; c, s = math.cos(ph), math.sin(ph)
        rot = {n: round((A.get(n, 0) + B.get(n, 0)) / 2 + (A.get(n, 0) - B.get(n, 0)) / 2 * c, 1) for n in set(A) | set(B)}
        rot["leg_l_shin"] = round(rot.get("leg_l_shin", 0) + LIFT * max(0, s), 1)    # left leg swings forward in 0..pi
        rot["leg_r_shin"] = round(rot.get("leg_r_shin", 0) + LIFT * max(0, -s), 1)   # right leg swings forward in pi..2pi
        rot["cape"] = round(rot.get("cape", 0) + 4 * math.sin(2 * ph), 1)
        keys.append({"t": i * MS, "rot": rot, "root": [0, round(-BOB * abs(s), 1)]})
    keys.append(copy.deepcopy(keys[0]) | {"t": N * MS})
    return {"loop": True, "frames_ms": [MS] * N, "hit_frame": None, "keys": keys}


if __name__ == "__main__":
    for c in ("kiemsi", "phapsu", "cungthu"):
        for sfx, hero in (("_codex", f"{c}-nam"), ("_codex_nu", f"{c}-nu")):
            m = json.loads((T / f"motions_{c}{sfx}.json").read_text())
            k = m["actions"]["run"]["keys"]
            m["actions"] = {"run": cycle(k[0]["rot"], k[1]["rot"])}
            if sfx == "_codex_nu" and c in HAIR: m = with_hair(m, HAIR[c])
            (T / f"motions_run2_{hero}.json").write_text(json.dumps(m, indent=1))
    print("ok")
