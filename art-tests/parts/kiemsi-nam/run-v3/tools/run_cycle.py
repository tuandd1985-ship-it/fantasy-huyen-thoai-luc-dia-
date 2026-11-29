"""Run cycle v3 for Kiem Si Nam from existing rig parts (rotate + small translate about pivots, no new drawing).
python run_cycle.py <repo_root> <out_dir>
Strips: run (front rig, parts/kiemsi-nam) and run_side (side rig, kiemsi-nam-side-sword-v1/side). 8 frames x 70 ms,
cell 768x640, feet baseline y 620, fit scale 0.95 (same as every other Kiem Si strip).
Per frame the STANCE foot is put exactly on the baseline (no sliding vertically); in flight frames the lowest foot is
lifted by `air`. Metrics use the same definitions Luna's audit asks for (world = hero height 105 px)."""
import sys, json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
R = Path(sys.argv[1]); OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(R / 'art-tests/parts/kiemsi-nam/anim/tools'))
from parts_rig import load_parts, qc_cell
CW, CH, FEET, SCALE = 768, 640, 620, 0.95

def compose(parts, rot, off, root=(0, 0), only=None, zover=None):
    by = {p['name']: p for p in parts}; M = {}
    def mat(n):
        if n in M: return M[n]
        p = by[n]; a = math.radians(rot.get(n, 0.0)); c, s = math.cos(a), math.sin(a); px, py = p['pivot']
        ox, oy = off.get(n, (0, 0))
        own = np.array([[c, -s, px - c * px + s * py + ox], [s, c, py - s * px - c * py + oy], [0, 0, 1]])
        par = mat(p['parent']) if p['parent'] in by else np.array([[1, 0, root[0]], [0, 1, root[1]], [0, 0, 1]], float)
        M[n] = par @ own; return M[n]
    out = Image.new('RGBA', (CW, CH)); zover = zover or {}
    for p in sorted(parts, key=lambda q: zover.get(q['name'], q['z'])):
        if only is not None and p['name'] not in only: continue
        m = mat(p['name']) @ np.array([[1, 0, p['pos'][0]], [0, 1, p['pos'][1]], [0, 0, 1]], float)
        inv = np.linalg.inv(m)
        out.alpha_composite(p['img'].transform((CW, CH), Image.AFFINE, tuple(inv[:2].ravel()), resample=Image.BICUBIC))
    return out

def bbox(img):
    a = np.asarray(img)[..., 3] > 128; ys, xs = np.nonzero(a)
    return (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None

def to_cell(img):   # scale 0.95 about (384, 620)
    W, H = img.size; im = img.resize((round(W * SCALE), round(H * SCALE)), Image.LANCZOS)
    cell = Image.new('RGBA', (CW, CH)); cell.alpha_composite(im, (round(CW / 2 - CW / 2 * SCALE), round(FEET - FEET * SCALE))); return cell

def build(name, rig_dir, poses, stance, air, zover=None, fold_knee=True):
    parts, meta, canvas = load_parts(rig_dir)
    rest = compose(parts, {}, {}); hb = bbox(rest); hero_h = (hb[3] - hb[1]) * SCALE        # cell px for 105 world px
    W2C = hero_h / 105.0
    frames, met = [], []
    for i, P in enumerate(poses):
        rot, off = dict(P.get('rot', {})), dict(P.get('off', {}))
        st = stance[i]                                      # 'r', 'l' or None (flight)
        # swing-foot clearance: fold the swing knee (side) / raise the swing leg (front) until it clears the ground
        CLEAR = 3.5 * 5.519 / SCALE                        # 3.5 world px, in raw rig px
        if st in ('r', 'l'):
            sw = 'l' if st == 'r' else 'r'
            for _ in range(40):
                gs = bbox(compose(parts, rot, off, only={'leg_%s_foot' % st})); gw = bbox(compose(parts, rot, off, only={'leg_%s_foot' % sw}))
                if gs[3] - gw[3] >= CLEAR: break
                if fold_knee:
                    rot['leg_%s_shin' % sw] = rot.get('leg_%s_shin' % sw, 0) + 5
                    rot['leg_%s_foot' % sw] = rot.get('leg_%s_foot' % sw, 0) - 3
                else:
                    ox, oy = off.get('leg_%s_thigh' % sw, (0, 0)); off['leg_%s_thigh' % sw] = (ox, oy - 3)
            P = dict(P, rot=rot, off=off)
        ground_parts = {'r': ['leg_r_foot'], 'l': ['leg_l_foot'], None: ['leg_l_foot', 'leg_r_foot']}[st]
        g = bbox(compose(parts, rot, off, only=set(ground_parts)))
        P['_applied'] = {'rot': rot, 'off': {k_: list(v_) for k_, v_ in off.items()}}
        dy = FEET - g[3] - (air[i] / SCALE if st is None else 0)
        img = compose(parts, rot, off, (P.get('dx', 0), dy), zover=P.get('z', zover))
        rf = bbox(compose(parts, rot, off, (P.get('dx', 0), dy), only={'leg_r_foot'}))
        lf = bbox(compose(parts, rot, off, (P.get('dx', 0), dy), only={'leg_l_foot'}))
        tb = bbox(compose(parts, rot, off, (P.get('dx', 0), dy), only={'torso'}))
        cell = to_cell(img); frames.append(cell)
        c = lambda v: (v - FEET) * SCALE + FEET; cx = lambda v: (v - CW / 2) * SCALE + CW / 2
        met.append(dict(pose=P['_applied'], stance=st, r_foot_cx=round(cx((rf[0] + rf[2]) / 2), 1), r_foot_cy=round(c((rf[1] + rf[3]) / 2), 1), r_foot_bottom=round(c(rf[3]), 1),
                        l_foot_bottom=round(c(lf[3]), 1), torso_top=round(c(tb[1]), 1), qc=qc_cell(cell)))
    # metrics (world px)
    rx = [m['r_foot_cx'] for m in met]; ry = [m['r_foot_cy'] for m in met]
    st_idx = [i for i, m in enumerate(met) if m['stance'] == 'r']
    sweep_x = (max(rx[i] for i in st_idx) - min(rx[i] for i in st_idx)) if st_idx else 0
    sweep_y = (max(ry[i] for i in st_idx) - min(ry[i] for i in st_idx)) if st_idx else 0
    lift = max(FEET - m['r_foot_bottom'] for m in met)
    tt = [m['torso_top'] for m in met]; bob = (max(tt) - min(tt)) / hero_h * 100
    M = dict(hero_height_cell_px=round(hero_h, 1), cell_px_per_world_px=round(W2C, 3),
             r_foot_range_x_world=round((max(rx) - min(rx)) / W2C, 1), r_foot_range_y_world=round((max(ry) - min(ry)) / W2C, 1),
             r_foot_stance_sweep_x_world=round(sweep_x / W2C, 1), r_foot_stance_sweep_y_world=round(sweep_y / W2C, 1),
             r_foot_max_lift_world=round(lift / W2C, 1), body_bob_pct=round(bob, 2), stance_frames_r=st_idx)
    S = Image.new('RGBA', (CW * len(frames), CH))
    for i, f in enumerate(frames): S.alpha_composite(f, (i * CW, 0))
    fn = 'kiemsi_nam_%s_8f.png' % name; S.save(OUT / fn, optimize=True)
    gif = []
    for i, f in enumerate(frames):
        b = Image.new('RGBA', f.size, (78, 92, 64, 255)); b.alpha_composite(f); d = ImageDraw.Draw(b)
        d.line([(0, FEET), (CW, FEET)], fill=(255, 220, 0, 160), width=2)
        m = met[i]; x = m['r_foot_cx']; d.line([(x, FEET - 6), (x, FEET + 6)], fill=(255, 60, 60, 255), width=4)
        d.text((10, 10), '%s f%d  stance=%s' % (name, i, m['stance'] or 'bay'), fill=(255, 255, 255))
        gif.append(b.convert('RGB').resize((CW // 2, CH // 2)))
    gif[0].save(OUT / ('preview_%s.gif' % name), save_all=True, append_images=gif[1:], duration=70, loop=0)
    # contact sheet with foot trail
    sheet = Image.new('RGB', (CW // 2 * 4, CH // 2 * 2), (40, 40, 44))
    for i, g_ in enumerate(gif): sheet.paste(g_, ((i % 4) * CW // 2, (i // 4) * CH // 2))
    sheet.save(OUT / ('contact_%s.jpg' % name), quality=90)
    return dict(file=fn, frames=8, durations_ms=[70] * 8, hit_frame=None, loop=True, metrics=M, per_frame=met)

def mirror(p, neg=('arm_l_upper', 'arm_l_forearm', 'arm_r_upper', 'arm_r_forearm', 'torso', 'head')):
    """second half of the cycle: swap LEG chains left<->right; arms keep their side and swing the other way."""
    def sw(d):
        out = {}
        for k, v in d.items():
            if k.startswith('leg_'): out[k.replace('_r_', '_X_').replace('_l_', '_r_').replace('_X_', '_l_')] = v
            else: out[k] = v
        return out
    q = dict(p); r = sw(p.get('rot', {})); q['off'] = sw(p.get('off', {}))
    for k in neg:
        if k in r and k in MIRROR_NEG: r[k] = MIRROR_NEG[k](r[k])
    q['rot'] = r; return q

# ---------------------------------------------------------------- SIDE (faces right; +deg = foot swings back/left)
T = 6                      # forward lean of the torso (legs are its children -> thighs compensate)
def side(rt, rs, rf, lt, ls, lf, arm, cape, shr=0, shl=0, tor=T, head=-3):
    # shr/shl: slide the whole leg chain under the tunic (hip travel, hidden by the armour skirt), raw px
    return dict(rot={'torso': tor, 'head': head, 'cape': cape,
                     'leg_r_thigh': rt - tor, 'leg_r_shin': rs, 'leg_r_foot': rf,
                     'leg_l_thigh': lt - tor, 'leg_l_shin': ls, 'leg_l_foot': lf,
                     'arm_l_upper': arm, 'arm_l_forearm': -40, 'arm_r_upper': -arm * 0.6, 'arm_r_forearm': -25, 'hand_r_sword': 0},
                off={'leg_r_thigh': (shr, 0), 'leg_l_thigh': (shl, 0)})
# R leg is the stance leg in frames 0-3 (contact -> load -> pass -> toe-off), L swings through high (knee up, foot tucked)
half = [
    side(-60, 4, 56, 48, 75, -25, -34, 16, 17, -10),     # 0 contact R far forward (heel), L just left the ground behind
    side(-30, 27, 3, 14, 100, -36, -18, 22, 6, -6),      # 1 load: R under body, knee bent; L folds up behind (foot high)
    side(8, 18, -26, -30, 95, -16, 6, 26, -4, 4),         # 2 pass: R behind hip; L knee drives forward
    side(56, 8, -64, -56, 45, 12, 30, 22, -16, 10),     # 3 toe-off: R extended far behind on its toe; L reaching to land
]
MIRROR_NEG = {'arm_l_upper': lambda v: -v, 'arm_r_upper': lambda v: -v}
side_poses = half + [mirror(p) for p in half]
side_stance = ['r', 'r', 'r', 'r', 'l', 'l', 'l', 'l']
side_air = [0] * 8

# ---------------------------------------------------------------- FRONT (runs toward the viewer: steps read as knee lift + depth)
def front(lift_r, lift_l, push_r, push_l, sway, arm):
    # lift = knee up toward camera (whole leg translated up, shin tucked); push = planted foot drifting up-screen (going behind)
    return dict(rot={'torso': sway, 'head': -sway * 0.7, 'cape': -sway * 2,
                     'leg_r_thigh': -4 * (lift_r > 0), 'leg_r_shin': 10 * (lift_r > 0), 'leg_r_foot': -6 * (lift_r > 0),
                     'leg_l_thigh': 4 * (lift_l > 0), 'leg_l_shin': -10 * (lift_l > 0), 'leg_l_foot': 6 * (lift_l > 0),
                     'arm_l_upper': arm, 'arm_l_forearm': arm * 1.2, 'arm_r_upper': -arm * 0.2, 'arm_r_forearm': -arm * 0.15},
                off={'leg_r_thigh': (0, -lift_r - push_r), 'leg_l_thigh': (0, -lift_l - push_l)})
fhalf = [
    front(0, 26, 0, 0, -3, 18),       # 0 contact R (front foot down, closest), L knee up
    front(0, 16, 7, 0, -2, 10),       # 1 R loads and slides back (up-screen); L coming down
    front(0, 4, 14, 0, 0, 0),         # 2 pass: R far back, L passing
    front(24, 0, 0, 0, 2, -14),       # 3 toe-off: R knee lifts, L about to land
]
MIRROR_NEG = {'arm_l_upper': lambda v: -v, 'arm_l_forearm': lambda v: -v, 'arm_r_upper': lambda v: -v, 'arm_r_forearm': lambda v: -v, 'torso': lambda v: -v, 'head': lambda v: -v}
front_poses = fhalf + [mirror(p) for p in fhalf]
front_stance = ['r', 'r', 'r', None, 'l', 'l', 'l', None]
front_air = [0, 0, 0, 8, 0, 0, 0, 8]

res = {'run': build('run', R / 'art-tests/parts/kiemsi-nam', front_poses, front_stance, front_air, fold_knee=False),
       'run_side': build('run_side', R / 'art-tests/kiemsi-nam-side-sword-v1/side', side_poses, side_stance, side_air)}
json.dump(dict(version='run-v3', cell=[CW, CH], feet_y=FEET, fit_scale=SCALE, actions=res), open(OUT / 'animations_run_v3.json', 'w', encoding='utf-8'), indent=1)
for k, v in res.items(): print(k, json.dumps(v['metrics']), [q['qc']['edge_alpha_pct'] for q in v['per_frame']], [q['qc']['opaque_components'] for q in v['per_frame']])
