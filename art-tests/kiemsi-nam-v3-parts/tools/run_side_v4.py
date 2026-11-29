"""run_side v4 on the new side rig (rig_side/, longer legs). Reuses the v3 cycle engine (compose / build / mirror /
side) from parts/kiemsi-nam/run-v3/tools/run_cycle.py unchanged; only the poses differ.
python run_side_v4.py <repo_root> <out_dir>"""
import sys, json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
R = Path(sys.argv[1]); OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(R / 'art-tests/parts/kiemsi-nam/anim/tools'))
from parts_rig import load_parts, qc_cell
src = open(R / 'art-tests/parts/kiemsi-nam/run-v3/tools/run_cycle.py', encoding='utf-8').read()
CW, CH, FEET, SCALE = 768, 640, 620, 0.95
exec(src[src.index('def compose('):src.index('T = 6')])          # compose, bbox, to_cell, build, mirror
T = 5
def side(rt, rs, rf, lt, ls, lf, arm, cape, tor=T, head=-2):
    return dict(rot={'torso': tor, 'head': head, 'cape': cape,
                     'leg_r_thigh': rt - tor, 'leg_r_shin': rs, 'leg_r_foot': rf,
                     'leg_l_thigh': lt - tor, 'leg_l_shin': ls, 'leg_l_foot': lf,
                     'arm_l_upper': arm, 'arm_l_forearm': -30, 'arm_r_upper': -arm * 0.3 - 12, 'arm_r_forearm': -28})
# R = near leg is the stance leg in 0-3; absolute thigh angle (deg from vertical, + = foot back)
half = [
    side(-40, 6, 30, 36, 62, -12, -30, 14),     # 0 contact: R heel lands far forward, L trailing and lifted
    side(-18, 38, -14, 8, 88, -22, -14, 18),     # 1 load: R under the hips, knee bent; L folds up
    side(12, 32, -36, -26, 72, -6, 6, 22),      # 2 pass: R behind the hips; L knee drives forward
    side(40, 10, -42, -42, 30, 14, 26, 18),     # 3 toe-off: R extended behind on the toe; L reaching to land
]
MIRROR_NEG = {'arm_l_upper': lambda v: -v, 'arm_r_upper': lambda v: -v}
poses = half + [mirror(p) for p in half]
res = build('run_side', R / 'art-tests/kiemsi-nam-v3-parts/rig_side', poses, ['r'] * 4 + ['l'] * 4, [0] * 8)
for f in ('kiemsi_nam_run_side_8f.png', 'preview_run_side.gif', 'contact_run_side.jpg'):
    p = OUT / f; p.replace(OUT / f.replace('run_side', 'v4_run_side'))
res['file'] = 'kiemsi_nam_v4_run_side_8f.png'
json.dump(dict(version='run-v4-side', rig='art-tests/kiemsi-nam-v3-parts/rig_side', cell=[CW, CH], feet_y=FEET, fit_scale=SCALE,
               actions={'run_side': res}), open(OUT / 'animations_run_v4.json', 'w', encoding='utf-8'), indent=1)
print(json.dumps(res['metrics']), [q['qc']['edge_alpha_pct'] for q in res['per_frame']], [q['qc']['opaque_components'] for q in res['per_frame']])
